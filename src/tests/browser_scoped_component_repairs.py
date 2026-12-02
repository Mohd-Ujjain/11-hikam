#!/usr/bin/env python3
"""Targeted real DOM and A4 verification for four component-only repairs."""
from io import BytesIO
import unicodedata
from pypdf import PdfReader
from playwright.sync_api import sync_playwright
from browser_quality import ARTIFACTS,context,launch,load,no_errors,site
from browser_html_architecture import measure_pages,letters

TARGETS=['ch3-2-2','ch3-2-3','ch3-2-5','ch3-6-4']
def screen(browser,url):
    for width in (390,1366):
        ctx=context(browser,width)
        page=load(ctx,url)
        assert page.evaluate("""()=>[...document.querySelectorAll('section.chapter')].every(c=>{
          const b=c.querySelector(':scope > .chapter-body');
          return b.firstElementChild.matches('.box.concept') &&
                 c.querySelectorAll('.chapter-frontmatter .in-this-chapter li').length &&
                 [...c.querySelectorAll('.chapter-frontmatter .in-this-chapter li')].every(p=>p.firstElementChild?.matches('b,strong'));
        })""")
        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+2')
        ch=page.locator('#ch3-6-4')
        assert ch.locator('.in-this-chapter li > b').count()==10
        assert ch.locator('.hikam-companion-trigger').count()==6
        for ident in TARGETS:
            c=page.locator('#'+ident)
            assert c.get_attribute('lang')=='ar'
            assert c.evaluate('(el)=>getComputedStyle(el).direction')=='rtl'
            el=c.locator('.in-this-chapter') if ident=='ch3-6-4' else c.locator('.keydefs') if ident=='ch3-2-5' else c.locator('.box.concept')
            el=el.first
            el.scroll_into_view_if_needed()
            el.screenshot(path=str(ARTIFACTS/(ident+'-component-'+str(width)+'.png')))
        no_errors(page,'component repairs')
        ctx.close()
        print(f'PASS real DOM opening and roadmaps at {width}px',flush=True)
def print_check(browser,url,ident):
    ctx=context(browser,1024)
    page=load(ctx,url)
    chapter=page.locator('#'+ident)
    before=chapter.locator(':scope > .chapter-body .box.concept').text_content()
    # Capture the actual screen revision definitions before pagination. Match
    # their exact term and definition strings, not Playwright's has_text engine.
    def collect_definitions(scope):
        return scope.evaluate_all("""nodes=>nodes.flatMap(root=>[...root.querySelectorAll('.kd-term')].map(t=>{
          const d=t.nextElementSibling,w=t.parentElement;
          const page=t.closest('.js-print-page');
          const pages=page?[...page.closest('section.chapter').querySelectorAll(':scope > .js-print-page')]:[];
          let clearance=null;
          if(page){
            const footer=page.querySelector('.js-page-footer');
            clearance=Math.min(footer.getBoundingClientRect().top,page.getBoundingClientRect().bottom)-w.getBoundingClientRect().bottom;
          }
          return {term:t.textContent,definition:d?.textContent,
                  pair:w.matches('.keydef-item')&&d?.matches('.kd-def')&&w.children.length===2,
                  page:pages.indexOf(page),clearance};
        }))""")
    original=collect_definitions(chapter.locator(':scope > .end-block'))
    assert original and all(x['pair'] for x in original),(ident,'invalid original definition pairs')
    if ident=='ch3-6-4':
        roadmap=chapter.locator('.in-this-chapter').text_content()
    page.evaluate("(id)=>{window.__printControl.setFilter([id]);window.__printControl.includeRevision(true);}",ident)
    page.emulate_media(media='print')
    page.evaluate("window.dispatchEvent(new Event('beforeprint'))")
    parts=chapter.locator(':scope > .js-print-page')
    n=parts.count()
    assert n>=3
    layout=measure_pages(parts)
    assert max(x['horizontal'] for x in layout)<=3,(ident,layout)
    first=chapter.locator(':scope > .js-print-page.js-light').first
    assert first.locator('.js-page-content').evaluate('(n)=>n.firstElementChild.matches(".box.concept")')
    assert first.locator('.box.concept').text_content()==before
    assert parts.locator('.hikam-source-depth-inline,.hikam-companion-trigger').count()==0
    dark=chapter.locator(':scope > .js-print-page.js-dark')
    assert dark.locator('.endh').count()==6
    cloned=collect_definitions(dark)
    assert all(x['pair'] for x in cloned),(ident,'invalid print definition pairs')
    assert [(x['term'],x['definition']) for x in cloned]==[(x['term'],x['definition']) for x in original],(ident,'missing or reordered print definitions')
    print(f'{ident}: {len(original)} original and {len(cloned)} exact cloned definition pairs',flush=True)
    pdf=page.pdf(print_background=True,prefer_css_page_size=True)
    (ARTIFACTS/(ident+'-component-a4.pdf')).write_bytes(pdf)
    reader=PdfReader(BytesIO(pdf))
    assert len(reader.pages)==n+1,(ident,len(reader.pages),n)
    assert all(abs(float(p.mediabox.width)-595.28)<2 and abs(float(p.mediabox.height)-841.89)<2 for p in reader.pages)
    # Verify the modified first concept in the physical first light sheet.
    assert not (letters(before)-letters(reader.pages[1].extract_text() or '')),(ident,'opening concept missing from actual PDF')
    if ident=='ch3-6-4':
        assert not (letters(roadmap)-letters(reader.pages[0].extract_text() or '')),(ident,'roadmap incomplete in actual frontmatter PDF')
    if ident=='ch3-2-5':
        # Exact screen-to-clone pair comparison above also detects missing
        # or split wrappers. Resolve the two modified bilingual definitions
        # by their original headword; verify each real destination PDF page.
        def norm(text): return ' '.join(unicodedata.normalize('NFC',text).split())
        for needle in ['القابلية والتأزم','المحكم والمتشابه الكوني']:
            matches=[i for i,x in enumerate(original) if norm(x['term']).startswith(needle+' ')]
            assert len(matches)==1,(needle,'original matches',matches)
            i=matches[0]
            entry=cloned[i]
            assert (entry['term'],entry['definition'])==(original[i]['term'],original[i]['definition'])
            index=entry['page']
            assert 0<=index<n,(needle,'no allocated print page',index)
            assert entry['clearance']>=-1,(needle,'definition intersects footer',entry['clearance'])
            actual=reader.pages[index+1].extract_text() or ''
            deficit=letters(entry['term']+' '+entry['definition'])-letters(actual)
            assert not deficit,(needle,'incomplete physical PDF entry',dict(deficit))
            # Retain the original selector count as diagnostic evidence only;
            # the exact DOM pairing and physical PDF tests above are the gate.
            legacy_count=dark.locator('.keydef-item').filter(has_text=needle).count()
            print(f'PASS {needle}: exact term and body on physical PDF page {index+2}, clearance {entry["clearance"]:.1f}px; old has_text count={legacy_count}',flush=True)
    # This pass preserves all existing page geometry. Report, rather than
    # hide, inherited unrelated print risks found in these selected chapters.
    print(f'PASS {ident}: {len(reader.pages)} A4 pages, opening and modified entries present; minimum content clearance {min(x["clearance"] for x in layout):.1f}px, minimum footer text clearance {min(x["footer_text_clearance"] for x in layout):.1f}px',flush=True)
    page.evaluate("window.dispatchEvent(new Event('afterprint'))")
    assert page.locator('.js-print-page').count()==0
    no_errors(page,ident)
    ctx.close()
def main():
    with site() as url,sync_playwright() as pw:
        browser=launch(pw)
        try:
            screen(browser,url)
            for ident in TARGETS:
                print_check(browser,url,ident)
        finally:
            browser.close()
if __name__=='__main__':
    main()
