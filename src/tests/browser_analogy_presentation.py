#!/usr/bin/env python3
"""Chromium checks of analogy fallback, meaningful overrides, RTL, and selected A4."""
from io import BytesIO
from pypdf import PdfReader
from browser_quality import ARTIFACTS, context, launch, load, no_errors, site, sync_playwright
from browser_callout_icons import AUDIT as ICON_AUDIT

AUDIT=r"""selector=>{
 const errors=[],counts={default:0,custom:0};
 for(const box of document.querySelectorAll(selector)){
   const id=box.closest('section.chapter').id;
   const icon=box.firstElementChild, text=box.children[1], rect=box.getBoundingClientRect();
   if(box.children.length!==2||!icon?.classList.contains('aico')||!text?.querySelector(':scope > .box-label')||!text.querySelector(':scope > p')||icon.getAttribute('aria-hidden')!=='true'){errors.push(id+' bad structure');continue;}
   const explicit=icon.textContent;
   counts[explicit?'custom':'default']++;
   const content=getComputedStyle(icon,'::before').content;
   if(explicit ? !['none','normal'].includes(content) : content!=='"💡"')errors.push(id+' incorrect fallback '+content);
   const a=icon.getBoundingClientRect(), t=text.getBoundingClientRect(), rtl=getComputedStyle(box).direction==='rtl';
   if(a.width<=0||a.height<=0||Math.abs(a.top-t.top)>2)errors.push(id+' icon invisible/misaligned');
   if(rtl ? a.left<t.right-1 : a.right>t.left+1)errors.push(id+' icon on incorrect side');
   if(box.scrollWidth>box.clientWidth+2||text.scrollWidth>text.clientWidth+2)errors.push(id+' horizontal overflow');
 }
 return {counts,errors};
}"""
IDS=['ch1-1-1','ch1-1-2','ch2-2-3','ch3-4-4','ch3-6-1','ch3-6-4']

def screen(browser,url):
    for width in (390,1366):
        ctx=context(browser,width)
        page=load(ctx,url)
        page.evaluate('document.fonts.ready')
        if width==390:
            term=page.locator('#ch3-6-4 .analogy').last.locator('bdi').last
            assert 'necessity' in term.text_content()
            override=page.add_style_tag(content='@media screen and (max-width:720px){.analogy > .aico + div bdi[lang]{white-space:nowrap !important;overflow-wrap:normal !important;}}')
            diagnostic=term.evaluate("""e=>{
              const panel=e.closest('.analogy'), column=panel.children[1];
              return {term:e.textContent, termWidth:e.getBoundingClientRect().width,
                      columnWidth:column.clientWidth, overflow:column.scrollWidth-column.clientWidth};
            }""")
            print('Narrow-screen prior constraint:',diagnostic,flush=True)
            assert diagnostic['overflow']>2,diagnostic
            override.evaluate('(e)=>e.remove()')
            corrected=term.evaluate("""e=>{const c=e.closest('.analogy').children[1];return c.scrollWidth-c.clientWidth}""")
            assert corrected<=2,corrected
            print('PASS 3.6.4 long technical gloss emergency wrap:',corrected,flush=True)
        report=page.evaluate(AUDIT,'section.chapter .analogy')
        assert report['counts']=={'default':88,'custom':80} and not report['errors'],report
        semantic=page.evaluate(ICON_AUDIT,'section.chapter .box')
        assert semantic['total']==819 and not semantic['failures'],semantic
        assert page.locator('.box.memory .aico').count()==0
        assert page.locator('#ch1-1-5 .analogy .aico').first.inner_text()=='🚗'
        assert page.locator('#ch3-2-5 .analogy .aico').first.inner_text()=='⏰'
        for ident,ordinal in [('ch1-1-1',4),('ch1-1-2',0),('ch2-2-3',1),('ch3-4-4',0),('ch3-6-1',1)]:
            page.locator(f'#{ident} .analogy').nth(ordinal).screenshot(path=str(ARTIFACTS/f'analogy-{ident}-{ordinal}-{width}.png'))
        no_errors(page,'analogy presentation')
        ctx.close()
        print(f'PASS {width}px {report["counts"]}: all 168 analogies and 819 semantic icons',flush=True)
    ctx=browser.new_context(java_script_enabled=False,viewport={'width':390,'height':844},service_workers='block')
    ctx.route('https://fonts.googleapis.com/**',lambda route:route.abort())
    ctx.route('https://fonts.gstatic.com/**',lambda route:route.abort())
    page=ctx.new_page()
    page.goto(url,wait_until='domcontentloaded',timeout=60000)
    assert page.locator('#ch2-2-3 .analogy').nth(1).locator('.aico').evaluate('(e)=>getComputedStyle(e,"::before").content')=='"💡"'
    ctx.close()
    print('PASS native CSS bulb without JavaScript',flush=True)

def selected_print(browser,url,baseline=False):
    ctx=context(browser,1024)
    page=load(ctx,url)
    page.evaluate('document.fonts.ready')
    page.evaluate("""ids => {
       window.__printControl.setFilter(ids);
       window.__printControl.includeRevision(true);
       window.dispatchEvent(new Event('beforeprint'));
    }""",IDS)
    page.emulate_media(media='print')
    counts={ident:page.locator(f'#{ident} > .js-print-page').count() for ident in IDS}
    assert all(n>=3 for n in counts.values()),counts
    if not baseline:
        report=page.evaluate(AUDIT,'section.chapter > .js-print-page .analogy')
        assert sum(report['counts'].values())>0 and not report['errors'],report
        for ident in IDS:
            originals=page.locator(f'#{ident} > .chapter-body .analogy').all_text_contents()
            clones=page.locator(f'#{ident} > .js-print-page .analogy').all_text_contents()
            assert originals==clones,(ident,len(originals),len(clones))
    metrics=page.evaluate("""() => [...document.querySelectorAll('section.chapter > .js-print-page')].map(p=>{
      const c=p.querySelector('.js-page-content'), f=p.querySelector('.js-page-footer');
      const pr=p.getBoundingClientRect(), fr=f.getBoundingClientRect(), cr=c.getBoundingClientRect();
      return {id:p.closest('section.chapter').id,overflow:c.scrollWidth-c.clientWidth,bottom:Math.max(0,cr.bottom-fr.top,fr.bottom-pr.bottom)};
    })""")
    data=page.pdf(print_background=True,prefer_css_page_size=True)
    pdf=PdfReader(BytesIO(data))
    assert len(pdf.pages)>=sum(counts.values()),(len(pdf.pages),counts)
    assert all(abs(float(p.mediabox.width)-595.28)<2 and abs(float(p.mediabox.height)-841.89)<2 for p in pdf.pages)
    (ARTIFACTS/('analogy-baseline-a4.pdf' if baseline else 'analogy-standardized-a4.pdf')).write_bytes(data)
    page.evaluate("window.dispatchEvent(new Event('afterprint'))")
    assert page.locator('.js-print-page').count()==0
    no_errors(page,'selected analogy A4')
    ctx.close()
    summary={i:{'overflow':max(x['overflow'] for x in metrics if x['id']==i),'bottom':max(x['bottom'] for x in metrics if x['id']==i)} for i in IDS}
    print(f'{"baseline" if baseline else "standardized"} A4: {counts}; PDF pages={len(pdf.pages)}; max={summary}',flush=True)
    return summary

if __name__=='__main__':
    with site() as url,sync_playwright() as p:
        browser=launch(p)
        try:
            screen(browser,url)
            before=selected_print(browser,url+'test-artifacts/analogy-base-index.html',True)
            after=selected_print(browser,url)
            for ident in IDS:
                for k in ('overflow','bottom'):
                    assert after[ident][k]<=max(3,before[ident][k])+1,(ident,k,before[ident],after[ident])
            print('PASS representative A4, full analogy clones and no increased maximum overflow',flush=True)
        finally:
            browser.close()
