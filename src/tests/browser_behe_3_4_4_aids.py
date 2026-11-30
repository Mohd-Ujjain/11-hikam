#!/usr/bin/env python3
"""Targeted real-Chromium checks for 3.4.4 fine-tuning: English tables, Source Depth and A4."""
from __future__ import annotations
from io import BytesIO
from pypdf import PdfReader
from playwright.sync_api import sync_playwright
from browser_quality import ARTIFACTS, context, launch, load, no_errors, site

ID = "ch3-4-4"

def screen(browser, url):
    for width in (390,1366):
        ctx=context(browser,width)
        page=load(ctx,url)
        chapter=page.locator("#"+ID)
        assert chapter.count()==1
        assert chapter.get_attribute("lang") is None
        assert "--hue:148" in (chapter.get_attribute("style") or "")
        assert chapter.evaluate("(e)=>getComputedStyle(e).direction")=="ltr"
        tables=chapter.locator(":scope > .chapter-body .tbl-wrap")
        assert tables.count()==10,(width,tables.count())
        for i,(cols,expected_rows) in enumerate([[3,4],[2,4],[2,3],[3,5],[3,7],[2,5],[3,5],[3,8],[3,5],[3,4]]):
            wrap=tables.nth(i)
            table=wrap.locator("table.comparison")
            assert table.locator('thead th[scope="col"]').count()==cols
            assert table.locator('tbody th[scope="row"]').count()==expected_rows,(i,width)
            assert wrap.evaluate("(e)=>getComputedStyle(e).overflowX")=="auto"
            assert table.evaluate("(e)=>getComputedStyle(e).direction")=="ltr"
        for selector,n in ((".hierarchy",0),(".box.mistake",2),
                           (".box.definition",8),(".box.memory",3),(".box.concept",1),(".box.highyield",2),(".golden-quote",2),
                           (".box.tip",0),(".analogy",4),
                           (".concept-rel",0),(".checkpoint",0)):
            got=chapter.locator(":scope > .chapter-body "+selector).count()
            assert got==n,(selector,width,got)
        details=chapter.locator(":scope > .chapter-body details.hikam-source-depth-inline")
        assert details.count()==9
        assert all(details.nth(i).get_attribute("open") is None for i in range(9))
        assert chapter.locator(":scope > .end-block .endh").count()==6
        assert chapter.locator(":scope > .end-block .examq-cat").count()==5
        assert page.evaluate("document.documentElement.scrollWidth<=innerWidth+2"), width
        if width==390:
            tables.nth(4).scroll_into_view_if_needed()
            tables.nth(4).screenshot(path=str(ARTIFACTS/"behe-344-tables-mobile-ltr.png"))
        assert chapter.locator(".hikam-companion-trigger").count()==7
        cue=chapter.locator(".hikam-companion-trigger").first
        cue.scroll_into_view_if_needed()
        cue.focus()
        page.keyboard.press("Enter")
        popup=page.locator("#hikamCompanionPopup")
        assert popup.is_visible() and popup.get_attribute("dir")=="ltr"
        assert popup.locator(".hikam-companion-simple").is_visible()
        assert cue.get_attribute("aria-expanded")=="true"
        page.keyboard.press("Escape")
        assert popup.is_hidden() and cue.get_attribute("aria-expanded")=="false"
        assert cue.evaluate("(e)=>document.activeElement===e")
        details.first.locator("summary").click()
        assert details.first.get_attribute("open") is not None
        if width==390:
            details.first.screenshot(path=str(ARTIFACTS/"behe-344-source-depth-mobile.png"))
        details.first.locator("summary").click()
        assert details.first.get_attribute("open") is None
        no_errors(page,f"3.4.4 fine-tuning LTR {width}")
        ctx.close()
    print("PASS 3.4.4 scoped mobile/desktop LTR, 10 accessible tables and 9 optional Source Depth groups",flush=True)

def print_a4(browser,url):
    ctx=context(browser,1024)
    page=load(ctx,url)
    ids=page.evaluate("Array.from(document.querySelectorAll('section.chapter')).map(e=>e.id)")
    page.evaluate("""() => {
        window.__printControl.setFilter(['ch3-4-4']);
        window.__printControl.includeRevision(true);
        window.dispatchEvent(new Event('beforeprint'));
    }""")
    page.emulate_media(media="print")
    parts=page.locator("#ch3-4-4 > .js-print-page")
    n=parts.count()
    assert n>=3,n
    overflow=page.evaluate("""() =>
      [...document.querySelectorAll('#ch3-4-4 > .js-print-page .js-page-content')]
      .map(e=>e.scrollWidth-e.clientWidth)""")
    assert len(overflow)==n and max(overflow)<=3,overflow
    assert page.locator("#ch3-4-4 .js-print-page .end-block").count()>=1
    assert page.locator("#ch3-4-4 .js-print-page .hikam-source-depth-inline").count()==0
    data=page.pdf(print_background=True,prefer_css_page_size=True)
    assert data.startswith(b"%PDF") and len(data)>10000
    pages=PdfReader(BytesIO(data)).pages
    assert len(pages)>=n,(len(pages),n)
    import re
    text=re.sub(r'\s+', ' ', ' '.join(p.extract_text() or '' for p in pages))
    assert 'Possible Examination Questions' in text and 'Chapter Summary' in text
    assert 'The collection's editorial choices' not in text
    (ARTIFACTS/"behe-344-fine-tuning-a4.pdf").write_bytes(data)
    page.evaluate("window.dispatchEvent(new Event('afterprint'))")
    assert page.locator(".js-print-page").count()==0
    assert page.evaluate("Array.from(document.querySelectorAll('section.chapter')).map(e=>e.id)")==ids
    no_errors(page,"3.4.4 fine-tuning A4 print restoration")
    ctx.close()
    print(f"PASS 3.4.4 real Chromium LTR A4 ({len(pages)} pages), no overflow and no optional depth printed",flush=True)

def no_script(browser,url):
    ctx=browser.new_context(java_script_enabled=False,viewport={"width":390,"height":844})
    page=ctx.new_page()
    page.goto(url,wait_until="domcontentloaded",timeout=60000)
    chapter=page.locator("#"+ID)
    details=chapter.locator("details.hikam-source-depth-inline").first
    summary=details.locator("summary")
    assert details.get_attribute("open") is None
    summary.scroll_into_view_if_needed()
    summary.focus()
    page.keyboard.press("Enter")
    assert details.get_attribute("open") is not None
    assert details.locator(".hikam-source-depth-item").first.is_visible()
    page.keyboard.press("Enter")
    assert details.get_attribute("open") is None
    ctx.close()
    print("PASS 3.4.4 native no-JavaScript keyboard Source Depth",flush=True)

def main():
    with site() as url,sync_playwright() as playwright:
        browser=launch(playwright)
        try:
            screen(browser,url)
            print_a4(browser,url)
            no_script(browser,url)
        finally:
            browser.close()

if __name__=="__main__":
    main()
