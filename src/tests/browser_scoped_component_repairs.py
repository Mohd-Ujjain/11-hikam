#!/usr/bin/env python3
"""Targeted real DOM and A4 verification for four component-only repairs."""
from io import BytesIO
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
    entries=chapter.locator(':scope > .end-block .kd-term,:scope > .end-block .kd-def').all_text_contents()
    dark=chapter.locator(':scope > .js-print-page.js-dark')
    assert dark.locator('.endh').count()==6
    assert dark.locator('.kd-term,.kd-def').all_text_contents()==entries
    pdf=page.pdf(print_background=True,prefer_css_page_size=True)
    (ARTIFACTS/(ident+'-component-a4.pdf')).write_bytes(pdf)
    reader=PdfReader(BytesIO(pdf))
    assert len(reader.pages)==n+1,(ident,len(reader.pages),n)
    assert all(abs(float(p.mediabox.width)-595.28)<2 and abs(float(p.mediabox.height)-841.89)<2 for p in reader.pages)
    # Verify the modified first concept in the physical first light sheet.
    assert not (letters(before)-letters(reader.pages[1].extract_text() or '')),(ident,'opening concept missing from actual PDF')
    if ident=='ch3-2-5':
        # Check each modified bilingual entry on the precise dark page that contains it.
        for needle in ['القابلية والتأزم','المحكم والمتشابه الكوني']:
            candidates=dark.locator('.keydef-item').filter(has_text=needle)
            assert candidates.count()==1,(needle,candidates.count())
            text=candidates.text_content()
            index=candidates.evaluate("(n)=>[...n.closest('section.chapter').querySelectorAll(':scope > .js-print-page')].indexOf(n.closest('.js-print-page'))")
            assert not (letters(text)-letters(reader.pages[index+1].extract_text() or '')),(needle,'incomplete physical PDF entry')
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
