#!/usr/bin/env python3
"""Targeted bilingual Companion, table typography and selected A4 comparison."""
from io import BytesIO
from pypdf import PdfReader
from browser_quality import ARTIFACTS, context, launch, load, no_errors, site, sync_playwright

IDS=['ch1-1-1','ch3-5-4']
COMPANIONS=r"""() => {
 const p=document.getElementById('hikamCompanionPopup');
 const manifest=JSON.parse(document.getElementById('hikamReadingCompanionsData').textContent).companions;
 const bad=[], count={en:0,ar:0}, labels={en:['In simple words','Why this appears here','Remember'],ar:['بعبارة مبسطة','وجه وروده هنا','تذكّر']};
 const records=new Map(manifest.map(x=>[x.id,x]));
 const cues=[...document.querySelectorAll('.hikam-companion-trigger')];
 for(const cue of cues){
   const x=records.get(cue.dataset.companionId), ch=cue.closest('section.chapter'), lang=ch.lang==='ar'?'ar':'en';
   const ar=lang==='ar';count[lang]++;
   const expected=ar?'توضيح سياقي':'Contextual explanation';
   if(!x||x.kind!==expected||x.chapter!==ch.id)bad.push(cue.dataset.companionId+' metadata');
   if(cue.getAttribute('aria-label')!==cue.textContent+(ar?'، يتوفر توضيح سياقي':', reading companion available'))bad.push(cue.dataset.companionId+' accessibility label');
 }
 // Actual keyboard/tap-like click, repeatedly crossing languages on one popup.
 const en=cues.find(e=>e.closest('section.chapter').lang!=='ar'), ar=cues.find(e=>e.closest('section.chapter').lang==='ar');
 for(const cue of [en,ar,en,ar]){
   const x=records.get(cue.dataset.companionId), lang=cue.closest('section.chapter').lang==='ar'?'ar':'en';
   cue.scrollIntoView({block:'center',behavior:'instant'});
   cue.click();
   const r=p.getBoundingClientRect(), cs=getComputedStyle(p);
   if(p.hidden||p.lang!==lang||p.dir!==(lang==='ar'?'rtl':'ltr')||cs.direction!==p.dir)bad.push(x.id+' popup lang/dir');
   if(p.querySelector('.hikam-companion-kind').textContent!==x.kind)bad.push(x.id+' kind');
   if(p.querySelector('.hikam-companion-title').textContent!==x.title)bad.push(x.id+' title');
   if(JSON.stringify([...p.querySelectorAll('.hikam-companion-field-label')].map(e=>e.textContent))!==JSON.stringify(labels[lang]))bad.push(x.id+' labels');
   if(p.querySelector('.hikam-companion-close').getAttribute('aria-label')!==(lang==='ar'?'إغلاق التوضيح السياقي':'Close reading companion'))bad.push(x.id+' close label');
   if(r.left < -1 || r.right > innerWidth+1 || r.top< -1 || r.bottom>innerHeight+1)bad.push(x.id+' popup overflow');
   if(lang==='ar'&&(!getComputedStyle(p.querySelector('.hikam-companion-field-label')).fontFamily.includes('Amiri')||!getComputedStyle(p.querySelector('.hikam-companion-field-value')).fontFamily.includes('Amiri')))bad.push(x.id+' Arabic font');
   p.querySelector('.hikam-companion-close').click();
   if(!p.hidden||cue.getAttribute('aria-expanded')!=='false')bad.push(x.id+' close');
 }
 return {count,bad};
}"""
TABLES=r"""() => {
 const bad=[], counts={main:0,revision:0,ar:0,en:0};
 const cs=e=>getComputedStyle(e);
 for(const t of document.querySelectorAll('section.chapter table.comparison')){
   const ch=t.closest('section.chapter'),ar=ch.lang==='ar', main=!!t.closest('.chapter-body');
   counts[main?'main':'revision']++;counts[ar?'ar':'en']++;
   const caption=t.caption, row=t.querySelector('tbody th[scope="row"]'), col=t.querySelector('thead th');
   if(!caption||!row||!col||!t.closest('.tbl-wrap')){bad.push(ch.id+' structure');continue;}
   if(main){
     if(cs(row).backgroundColor===cs(col).backgroundColor||cs(row).borderBottomWidth==='2px')bad.push(ch.id+' row role');
     if(cs(caption).textAlign!=='center')bad.push(ch.id+' caption alignment');
     if(ar){
       if(!cs(caption).fontFamily.includes('Noto Sans Arabic')||cs(caption).fontSize!=='13px'||cs(caption).letterSpacing!=='normal'||cs(caption).textTransform!=='none')bad.push(ch.id+' Arabic caption');
       for(const th of t.querySelectorAll('th'))if(!cs(th).fontFamily.includes('Noto Sans Arabic')||cs(th).fontSize!=='14px'||cs(th).letterSpacing!=='normal'||cs(th).textTransform!=='none')bad.push(ch.id+' Arabic header');
     }
   }else if(cs(row).backgroundColor!==cs(col).backgroundColor)bad.push(ch.id+' revision table changed');
 }
 return {counts,bad,overflow:document.documentElement.scrollWidth-innerWidth};
}"""
def screen(browser,url):
    for width in (390,1366):
        ctx=context(browser,width)
        page=load(ctx,url)
        page.wait_for_function('window.__hikamReadingCompanions && window.__hikamReadingCompanions.attached()===526')
        assert page.evaluate('window.__hikamReadingCompanions.failed()')==[]
        page.evaluate('document.fonts.ready')
        r=page.evaluate(COMPANIONS)
        assert r['count']=={'en':275,'ar':251} and not r['bad'],r
        tables=page.evaluate(TABLES)
        assert tables['counts']=={'main':513,'revision':52,'ar':358,'en':207} and not tables['bad'],tables
        assert tables['overflow']<=2,tables
        for ident in IDS:
            t=page.locator('#'+ident+' .chapter-body table.comparison').first
            t.scroll_into_view_if_needed()
            t.locator('caption').screenshot(path=str(ARTIFACTS/f'companion-table-caption-{ident}-{width}.png'))
            cue=page.locator('#'+ident+' .hikam-companion-trigger').first
            cue.scroll_into_view_if_needed()
            cue.focus()
            page.keyboard.press('Enter')
            p=page.locator('#hikamCompanionPopup')
            assert p.is_visible()
            p.screenshot(path=str(ARTIFACTS/f'companion-popup-{ident}-{width}.png'))
            page.keyboard.press('Escape')
            assert p.is_hidden()
        no_errors(page,'Companion and tables')
        ctx.close()
        print(width,'PASS',r,tables,flush=True)

def print_sample(browser,url,baseline):
    ctx=context(browser,1024)
    page=load(ctx,url)
    page.evaluate('document.fonts.ready')
    page.evaluate("""ids=>{window.__printControl.setFilter(ids);window.__printControl.includeRevision(true);window.dispatchEvent(new Event('beforeprint'));}""",IDS)
    page.emulate_media(media='print')
    assert page.locator('#hikamCompanionPopup').is_hidden()
    metrics=page.evaluate("""()=>[...document.querySelectorAll('section.chapter > .js-print-page')].map(p=>{
      const c=p.querySelector('.js-page-content'),f=p.querySelector('.js-page-footer'),pr=p.getBoundingClientRect(),fr=f.getBoundingClientRect(),cr=c.getBoundingClientRect();
      return {id:p.closest('section.chapter').id,overflow:c.scrollWidth-c.clientWidth,bottom:Math.max(0,cr.bottom-fr.top,fr.bottom-pr.bottom),width:pr.width,height:pr.height};
    })""")
    assert metrics and all(any(x['id']==i for x in metrics) for i in IDS)
    styles=page.evaluate("""()=>[...document.querySelectorAll('section.chapter > .js-print-page table.comparison')].map(t=>[...t.querySelectorAll('caption,th')].map(e=>{const c=getComputedStyle(e);return [c.fontFamily,c.fontSize,c.backgroundColor,c.borderBottomWidth,c.letterSpacing,c.textTransform,c.lineHeight]}))""")
    assert styles
    data=page.pdf(print_background=True,prefer_css_page_size=True)
    pdf=PdfReader(BytesIO(data))
    assert all(abs(float(p.mediabox.width)-595.28)<2 and abs(float(p.mediabox.height)-841.89)<2 for p in pdf.pages)
    (ARTIFACTS/('companion-before-a4.pdf' if baseline else 'companion-after-a4.pdf')).write_bytes(data)
    page.evaluate("window.dispatchEvent(new Event('afterprint'))")
    no_errors(page,'selected A4')
    ctx.close()
    print('A4',baseline,len(pdf.pages),len(metrics),flush=True)
    return len(pdf.pages),metrics,styles

if __name__=='__main__':
    with site() as url,sync_playwright() as p:
        browser=launch(p)
        try:
            screen(browser,url)
            n,b,s=print_sample(browser,url+'test-artifacts/companion-base-index.html',True)
            m,a,t=print_sample(browser,url,False)
            assert n==m and len(a)==len(b) and s==t,(n,m,len(a),len(b))
            for x,y in zip(a,b):
                assert x['id']==y['id']
                for k in ('width','height'):
                    assert abs(x[k]-y[k])<1,(k,x,y)
                for k in ('overflow','bottom'):
                    assert x[k]<=max(3,y[k])+1,(k,x,y)
            print('PASS selected real A4: page count, page geometry, header styles and overflow unchanged',flush=True)
        finally:
            browser.close()
