#!/usr/bin/env python3
"""Exercise bilingual category/title headings and unchanged icon contract."""
from browser_quality import ARTIFACTS, context, launch, load, no_errors, site, sync_playwright
from browser_callout_icons import AUDIT as ICON_AUDIT, selected_print

AUDIT = r"""() => {
 const rules={concept:['Central Concept','الفكرة الجامعة المركزية'],definition:['Definition','تعريف المصطلح'],memory:['Memory Aid','مفتاح الاستذكار'],mistake:['Common Mistake','خطأ شائع'],highyield:['High-Yield','نقطة محورية']};
 const failures=[], counts={en:0,ar:0}, families={};
 for(const box of document.querySelectorAll('section.chapter .box')){
   const kind=Object.keys(rules).find(k=>box.classList.contains(k));
   if(!kind)continue;
   const chapter=box.closest('section.chapter'), ar=chapter.lang==='ar', id=chapter.id+' '+kind;
   const label=box.querySelector(':scope > .box-label'), heading=label.querySelector(':scope > .box-heading');
   const category=heading?.querySelector(':scope > .box-category'), title=heading?.querySelector(':scope > .box-title');
   counts[ar?'ar':'en']++;families[kind]=(families[kind]||0)+1;
   if(!heading||!category||!title||!title.textContent.trim()||category.textContent!==rules[kind][ar?1:0]||heading.textContent!==category.textContent+' — '+title.textContent){failures.push(id+' bad heading structure');continue;}
   if(getComputedStyle(title).textTransform!=='none'||getComputedStyle(title).letterSpacing!=='normal')failures.push(id+' title casing/tracking');
   if(heading.scrollWidth>heading.clientWidth+2||label.scrollWidth>label.clientWidth+2)failures.push(id+' horizontal overflow '+title.textContent);
   if(ar&&!getComputedStyle(heading).fontFamily.startsWith('"Noto Sans Arabic"'))failures.push(id+' Arabic heading font');
 }
 return {counts,families,failures};
}"""

def screen(browser,url):
    for width in (390,1366):
        ctx=context(browser,width)
        page=load(ctx,url)
        icons=page.evaluate(ICON_AUDIT,'section.chapter .box')
        assert icons['total']==819 and not icons['failures'],icons
        report=page.evaluate(AUDIT)
        print(f'{width}px heading audit: {report}',flush=True)
        assert report['counts']=={'en':336,'ar':483} and not report['failures'],report
        assert report['families']=={'concept':62,'definition':295,'memory':260,'mistake':105,'highyield':97},report
        for ident in ('ch1-1-1','ch3-2-1','ch3-4-4','ch3-8-3'):
            page.locator(f'#{ident} .box.concept').first.screenshot(path=str(ARTIFACTS/f'heading-{ident}-{width}.png'))
        for ident in ('ch3-4-5','ch3-6-4'):
            page.locator(f'#{ident} .box.definition').first.screenshot(path=str(ARTIFACTS/f'heading-definition-{ident}-{width}.png'))
        no_errors(page,'callout headings')
        ctx.close()

if __name__=='__main__':
    with site() as url,sync_playwright() as p:
        browser=launch(p)
        try:
            screen(browser,url)
            before=selected_print(browser,url+'test-artifacts/heading-base-index.html',True)
            after=selected_print(browser,url)
            for ident in before[0]:
                b=[x for x in before[2] if x['id']==ident]
                a=[x for x in after[2] if x['id']==ident]
                assert max(x['overflow'] for x in a)<=max(3,max(x['overflow'] for x in b))+1,(ident,b,a)
                assert max(x['bottom'] for x in a)<=max(3,max(x['bottom'] for x in b))+1,(ident,b,a)
            print('PASS four selected bilingual dossiers: complete callout clones, A4 geometry and no worsened overflow',flush=True)
        finally:
            browser.close()
