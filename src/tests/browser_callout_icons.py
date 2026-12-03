#!/usr/bin/env python3
"""Check all active callout icons in Chromium and representative selected A4 output."""
from io import BytesIO
from pypdf import PdfReader
from browser_quality import ARTIFACTS, context, launch, load, no_errors, site, sync_playwright

AUDIT = r"""(rootSelector) => {
  const failures=[], counts={en:0,ar:0}, rules={concept:['C','م'],definition:['D','ت'],memory:['M','ذ'],mistake:['✕','✕'],highyield:['★','★']};
  const boxes=[...document.querySelectorAll(rootSelector)].filter(el=>Object.keys(rules).some(k=>el.classList.contains(k)));
  for (const box of boxes) {
    const family=Object.keys(rules).find(k=>box.classList.contains(k));
    const chapter=box.closest('section.chapter');
    const ar=chapter.lang==='ar';
    const label=box.querySelector(':scope > .box-label');
    const icons=label ? [...label.querySelectorAll(':scope > .ico')] : [];
    const id=chapter.id+' '+family;
    counts[ar?'ar':'en']++;
    if (icons.length!==1) {failures.push(id+' icon count '+icons.length);continue;}
    const ico=icons[0], css=getComputedStyle(ico), r=ico.getBoundingClientRect(), l=label.getBoundingClientRect();
    if (ico.textContent!==rules[family][ar?1:0] || ico.getAttribute('aria-hidden')!=='true' || label.firstElementChild!==ico) failures.push(id+' markup/symbol');
    if (Math.abs(r.width-20)>.5 || Math.abs(r.height-20)>.5 || css.borderTopLeftRadius!=='50%' || css.flexShrink!=='0') failures.push(id+' circle size/shape '+r.width+'x'+r.height);
    if (ar && !css.fontFamily.startsWith('"Noto Sans Arabic"')) failures.push(id+' Arabic icon font '+css.fontFamily);
    if (css.backgroundColor!==getComputedStyle(label).color) failures.push(id+' existing semantic colour mismatch');
    if ((ar && Math.abs(r.right-l.right)>2) || (!ar && Math.abs(r.left-l.left)>2)) failures.push(id+' wrong leading side');
    if (label.scrollWidth>label.clientWidth+2) failures.push(id+' heading overflow '+label.scrollWidth+'/'+label.clientWidth);
  }
  return {counts,total:boxes.length,failures};
}"""

def screen(browser,url):
    for width in (390,1366):
        ctx=context(browser,width)
        page=load(ctx,url)
        report=page.evaluate(AUDIT,'section.chapter .box')
        print(f'{width}px: {report}',flush=True)
        assert report['counts']=={'en':336,'ar':483} and not report['failures'],report
        for ident in ('ch1-1-1','ch3-2-1','ch3-4-4','ch3-8-3'):
            box=page.locator(f'#{ident} .box.concept').first
            box.screenshot(path=str(ARTIFACTS/f'icon-{ident}-{width}.png'))
        no_errors(page,'semantic icons')
        ctx.close()

def selected_print(browser,url,baseline=False):
    ctx=context(browser,1024)
    page=load(ctx,url)
    ids=['ch1-1-1','ch2-2-1','ch3-4-4','ch3-8-3']
    page.evaluate("""ids => {
      window.__printControl.setFilter(ids);
      window.__printControl.includeRevision(true);
      window.dispatchEvent(new Event('beforeprint'));
    }""",ids)
    page.emulate_media(media='print')
    counts={ident:page.locator(f'#{ident} > .js-print-page').count() for ident in ids}
    assert all(n>=3 for n in counts.values()),counts
    if not baseline:
        report=page.evaluate(AUDIT,'section.chapter .js-print-page .box')
        assert report['total']>0 and not report['failures'],report
        for ident in ids:
            original=page.locator(f'#{ident} > .chapter-body .box').count()
            cloned=page.locator(f'#{ident} > .js-print-page .box').count()
            assert original==cloned,(ident,original,cloned)
    metrics=page.evaluate("""() => [...document.querySelectorAll('section.chapter > .js-print-page')].map(p=>{
      const c=p.querySelector('.js-page-content'), f=p.querySelector('.js-page-footer');
      const pr=p.getBoundingClientRect(), fr=f.getBoundingClientRect(), cr=c.getBoundingClientRect();
      return {id:p.closest('section.chapter').id,overflow:c.scrollWidth-c.clientWidth,
        bottom:Math.max(0,cr.bottom-fr.top,fr.bottom-pr.bottom)};
    })""")
    data=page.pdf(print_background=True,prefer_css_page_size=True)
    pdf=PdfReader(BytesIO(data))
    assert len(pdf.pages)>=sum(counts.values()), (len(pdf.pages),counts)
    for p in pdf.pages:
        assert abs(float(p.mediabox.width)-595.28)<2 and abs(float(p.mediabox.height)-841.89)<2, p.mediabox
    (ARTIFACTS/('icons-baseline-a4.pdf' if baseline else 'icons-standardized-a4.pdf')).write_bytes(data)
    page.evaluate("window.dispatchEvent(new Event('afterprint'))")
    assert page.locator('.js-print-page').count()==0
    no_errors(page,'selected A4')
    ctx.close()
    print(f'{"baseline" if baseline else "standardized"} A4: {counts}; actual PDF pages {len(pdf.pages)}; geometry {metrics}',flush=True)
    return counts,len(pdf.pages),metrics

if __name__=='__main__':
    with site() as url,sync_playwright() as p:
        browser=launch(p)
        try:
            screen(browser,url)
            before=selected_print(browser,url+'test-artifacts/icon-base-index.html',True)
            after=selected_print(browser,url)
            for ident in before[0]:
                b=[x for x in before[2] if x['id']==ident]
                a=[x for x in after[2] if x['id']==ident]
                # Don't change the page engine or hide a pre-existing layout issue.
                assert max(x['overflow'] for x in a)<=max(3,max(x['overflow'] for x in b))+1,(ident,b,a)
                assert max(x['bottom'] for x in a)<=max(3,max(x['bottom'] for x in b))+1,(ident,b,a)
            print('PASS four selected dossiers: complete callout clones, actual A4 and no worsened page overflow',flush=True)
        finally:
            browser.close()
