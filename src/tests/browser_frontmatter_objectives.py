#!/usr/bin/env python3
"""Real-reader frontmatter: all 62 dossiers in both directions, selected A4."""
from io import BytesIO
from browser_quality import ARTIFACTS, context, launch, load, no_errors, site, sync_playwright
from pypdf import PdfReader

IDS=['ch1-1-2','ch1-1-3','ch1-1-4','ch2-2-6','ch3-2-5','ch3-6-5','ch3-8-3']
AUDIT=r"""({mobile,printing})=>{
 const bad=[], count={chapters:0,ar:0,roadmaps:0,items:0,credits:0,objectives:0}, check=(ok,msg)=>{if(!ok)bad.push(msg);};
 const c=e=>getComputedStyle(e), r=e=>e.getBoundingClientRect(), near=(a,b,t=1.5)=>Math.abs(a-b)<=t;
 const colorProbe=document.createElement('span');colorProbe.style.color='var(--parchment)';document.body.append(colorProbe);const parchment=c(colorProbe).color;colorProbe.remove();
 for(const ch of document.querySelectorAll('section.chapter')){
    if(printing&&c(ch).display==='none')continue;
    const ar=ch.lang==='ar', id=ch.id, dir=ar?'rtl':'ltr', fm=ch.querySelector('.chapter-frontmatter'),banner=fm.querySelector('.chapter-banner'),inner=fm.querySelector('.chapter-banner-inner'),tab=fm.querySelector('.chapter-tabnum'),stamp=fm.querySelector('.chapter-stamp'),src=fm.querySelector('.chapter-source'),road=fm.querySelector('.in-this-chapter'),ol=road.querySelector('ol');
    count.chapters++;if(ar)count.ar++;count.roadmaps++;count.items+=ol.children.length;count.credits++;
    check(c(src).color===parchment&&!src.hasAttribute('style'),id+' source foreground');
    for(const b of src.querySelectorAll('strong'))check(c(b).color===c(src).color,id+' source emphasis');
    check(c(ol).direction===dir&&c(ol).paddingInlineStart==='20px'&&c(ol).paddingInlineEnd==='0px',id+' logical roadmap indent');
    check(c(road).borderInlineStartWidth==='4px'&&c(road).borderInlineEndWidth==='1px',id+' logical roadmap border');
    check(ol.scrollWidth<=ol.clientWidth+2&&road.scrollWidth<=road.clientWidth+2,id+' roadmap overflow');
    if(ar)check(c(road.querySelector('h3')).fontFamily.includes('Noto Sans Arabic')&&c(road.querySelector('h3')).letterSpacing==='normal',id+' Arabic roadmap heading');
    check(c(inner).marginInlineStart===(mobile?'0px':printing?'24px':'36px')&&c(inner).marginInlineEnd===(!mobile&&!printing?'124px':'0px'),id+' banner inset '+[c(inner).marginInlineStart,c(inner).marginInlineEnd]);
    check(src.scrollWidth<=src.clientWidth+2&&inner.scrollWidth<=inner.clientWidth+2,id+' credit/title overflow');
    if(mobile){check(c(tab).display==='none'&&c(stamp).display==='none',id+' hidden tab/stamp');}
    else{
      const t=r(tab),b=r(banner);
      check(ar?near(t.right,b.right):near(t.left,b.left),id+' tab side');
      check(c(tab).borderInlineEndWidth==='3px'&&c(tab).borderInlineStartWidth==='0px',id+' tab accent');
      if(!printing){const st=r(stamp),ir=r(inner);check(ar?ir.left>=st.right-1:ir.right<=st.left+1,id+' stamp clearance');}
    }
    if(!printing){
      const secs=[...ch.querySelectorAll('.chapter-body h2.sec')];count.objectives+=secs.length;
      for(const h of secs)check(h.nextElementSibling?.classList.contains('section-objective'),id+' missing objective '+h.textContent);
    }
 }
 return {count,bad};
}"""
def screen(browser,url):
    for width in (320,390,720,768,1366):
        ctx=context(browser,width)
        page=load(ctx,url)
        page.evaluate('document.fonts.ready')
        report=page.evaluate(AUDIT,dict(mobile=width<=720,printing=False))
        print(f'{width}px: {report}',flush=True)
        assert report['count']==dict(chapters=62,ar=36,roadmaps=62,items=444,credits=62,objectives=451) and not report['bad'],report
        if width in (390,768,1366):
            for ident in ('ch1-1-2','ch2-2-6','ch3-2-5','ch3-6-5','ch3-8-3'):
                page.locator(f'#{ident} .chapter-frontmatter').screenshot(path=str(ARTIFACTS/f'frontmatter-{ident}-{width}.png'))
        no_errors(page,'frontmatter')
        ctx.close()

def selected_print(browser,url,baseline=False):
    ctx=context(browser,1024)
    page=load(ctx,url)
    page.evaluate('document.fonts.ready')
    page.evaluate("""ids=>{window.__printControl.setFilter(ids);window.__printControl.includeRevision(true);window.dispatchEvent(new Event('beforeprint'));}""",IDS)
    page.emulate_media(media='print')
    if not baseline:
        report=page.evaluate(AUDIT,dict(mobile=False,printing=True))
        assert not report['bad'],report
        for ident in IDS[:4]:
            old=page.locator(f'#{ident} > .chapter-body .section-objective').count()
            new=page.locator(f'#{ident} > .js-print-page .section-objective').count()
            assert old==new,(ident,old,new)
    metrics=page.evaluate("""()=>[...document.querySelectorAll('section.chapter > .js-print-page')].map(p=>{
      const c=p.querySelector('.js-page-content'),f=p.querySelector('.js-page-footer'),pr=p.getBoundingClientRect(),fr=f.getBoundingClientRect(),cr=c.getBoundingClientRect();
      return {id:p.closest('section.chapter').id,overflow:c.scrollWidth-c.clientWidth,bottom:Math.max(0,cr.bottom-fr.top,fr.bottom-pr.bottom),width:pr.width,height:pr.height};
    })""")
    data=page.pdf(print_background=True,prefer_css_page_size=True)
    pdf=PdfReader(BytesIO(data))
    assert len(pdf.pages)>=len(metrics)
    for p in pdf.pages:
        assert abs(float(p.mediabox.width)-595.28)<2 and abs(float(p.mediabox.height)-841.89)<2,p.mediabox
    (ARTIFACTS/('frontmatter-before-a4.pdf' if baseline else 'frontmatter-after-a4.pdf')).write_bytes(data)
    page.evaluate("window.dispatchEvent(new Event('afterprint'))")
    assert page.locator('.js-print-page').count()==0
    no_errors(page,'frontmatter selected A4')
    ctx.close()
    print(f'{"Baseline" if baseline else "Candidate"} A4: {len(pdf.pages)} pages',flush=True)
    return metrics

if __name__=='__main__':
    with site() as url,sync_playwright() as p:
        browser=launch(p)
        try:
            screen(browser,url)
            before=selected_print(browser,url+'test-artifacts/frontmatter-base-index.html',True)
            after=selected_print(browser,url)
            for ident in IDS:
                a=[x for x in after if x['id']==ident];b=[x for x in before if x['id']==ident]
                assert a and b,ident
                for metric in ('overflow','bottom'):
                    assert max(x[metric] for x in a)<=max(3,max(x[metric] for x in b))+1,(ident,metric,a,b)
                for metric in ('width','height'):
                    assert abs(a[0][metric]-b[0][metric])<1,(ident,metric)
            print('PASS all frontmatter at 5 screen widths and selected real A4 with identical page geometry; no worsened footer collision or overflow',flush=True)
        finally:
            browser.close()
