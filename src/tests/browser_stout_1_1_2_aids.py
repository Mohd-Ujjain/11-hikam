#!/usr/bin/env python3
"""Targeted real-Chromium checks for 1.1.2 study-aid refinement: English tables, Source Depth and A4."""
from __future__ import annotations
from io import BytesIO
import re
import unicodedata
from pypdf import PdfReader
from playwright.sync_api import sync_playwright
from browser_quality import ARTIFACTS, context, launch, load, no_errors, site

ID = "ch1-1-2"

def screen(browser, url):
    for width in (390,1366):
        ctx=context(browser,width)
        page=load(ctx,url)
        chapter=page.locator("#"+ID)
        assert chapter.count()==1
        assert chapter.get_attribute("lang") in (None, "en")
        assert "--hue:228" in (chapter.get_attribute("style") or "")
        assert chapter.evaluate("(e)=>getComputedStyle(e).direction")=="ltr"
        tables=chapter.locator(":scope > .chapter-body .tbl-wrap")
        assert tables.count()==9,(width,tables.count())
        for i,(cols,expected_rows) in enumerate([[2,5],[3,5],[3,4],[3,4],[3,5],[2,5],[3,3],[3,3],[3,7]]):
            wrap=tables.nth(i)
            table=wrap.locator("table.comparison")
            assert table.locator('thead th[scope="col"]').count()==cols
            assert table.locator('tbody th[scope="row"]').count()==expected_rows,(i,width)
            assert wrap.evaluate("(e)=>getComputedStyle(e).overflowX")=="auto"
            assert table.evaluate("(e)=>getComputedStyle(e).direction")=="ltr"
        for selector,n in ((".hierarchy",0),(".box.mistake",2),
                           (".box.definition",11),(".box.memory",3),(".box.concept",1),(".box.highyield",1),(".golden-quote",1),
                           (".box.tip",0),(".analogy",2),
                           (".concept-rel",0),(".checkpoint",0)):
            got=chapter.locator(":scope > .chapter-body "+selector).count()
            assert got==n,(selector,width,got)
        details=chapter.locator(":scope > .chapter-body details.hikam-source-depth-inline")
        assert details.count()==20
        assert all(details.nth(i).get_attribute("open") is None for i in range(20))
        assert chapter.locator(":scope > .end-block .endh").count()==6
        assert chapter.locator(":scope > .end-block .examq-cat").count()==5
        assert page.evaluate("document.documentElement.scrollWidth<=innerWidth+2"), width
        if width==390:
            tables.nth(7).scroll_into_view_if_needed()
            tables.nth(7).screenshot(path=str(ARTIFACTS/"stout-112-tables-mobile-ltr.png"))
        assert chapter.locator(".hikam-companion-trigger").count()==24, page.evaluate("window.__hikamReadingCompanions.failed()")
        assert chapter.locator('[data-companion-id="h112-ross-medicine"]').count()==1
        assert chapter.locator('[data-companion-id="h112-ross-duties"]').count()==1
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
            details.first.screenshot(path=str(ARTIFACTS/"stout-112-source-depth-mobile.png"))
        details.first.locator("summary").click()
        assert details.first.get_attribute("open") is None
        no_errors(page,f"1.1.2 fine-tuning LTR {width}")
        ctx.close()
    print("PASS 1.1.2 scoped mobile/desktop LTR, 9 accessible comparisons and 20 optional Source Depth groups",flush=True)

def print_a4(browser,url):
    ctx=context(browser,1024)
    page=load(ctx,url)
    ids=page.evaluate("Array.from(document.querySelectorAll('section.chapter')).map(e=>e.id)")
    revision=page.locator("#ch1-1-2 > .end-block")
    revision_entries=revision.locator(".rev-item span").all_text_contents()
    definition_entries=revision.locator(".kd-def").all_text_contents()
    examination_entries=revision.locator(".examq li").all_text_contents()
    assert len(examination_entries)==21
    assert revision.locator(".examq").count()==5
    assert len(revision_entries)==14
    assert len(definition_entries)==19
    groups=revision.locator(".keydefs")
    assert groups.count()==5
    assert all(groups.nth(i).locator(".keydef-item").count()<=4 for i in range(groups.count()))
    page.evaluate("""() => {
        window.__printControl.setFilter(['ch1-1-2']);
        window.__printControl.includeRevision(true);
        window.dispatchEvent(new Event('beforeprint'));
    }""")
    page.emulate_media(media="print")
    parts=page.locator("#ch1-1-2 > .js-print-page")
    n=parts.count()
    assert n>=3,n
    overflow=page.evaluate("""() =>
      [...document.querySelectorAll('#ch1-1-2 > .js-print-page .js-page-content')]
      .map(e=>e.scrollWidth-e.clientWidth)""")
    assert len(overflow)==n and max(overflow)<=3,overflow
    assert page.locator("#ch1-1-2 .js-print-page .end-block").count()>=1
    assert page.locator("#ch1-1-2 .js-print-page .hikam-source-depth-inline").count()==0
    assert page.locator("#ch1-1-2 .js-print-page .endh").count()==6
    data=page.pdf(print_background=True,prefer_css_page_size=True)
    assert data.startswith(b"%PDF") and len(data)>10000
    pages=PdfReader(BytesIO(data)).pages
    assert len(pages)==n+1,(len(pages),n)
    assert all(abs(float(p.mediabox.width)-595.28)<2 and abs(float(p.mediabox.height)-841.89)<2 for p in pages)
    (ARTIFACTS/"stout-112-fine-tuning-a4.pdf").write_bytes(data)
    # Horizontal overflow and cloned node counts cannot catch vertically clipped
    # atomic blocks. Verify complete revision content in the real PDF itself.
    def normalized(s):
        return re.sub(r"[\s\u00ad]+", "", unicodedata.normalize("NFKC", s)).casefold()
    revision_pages=[p.extract_text() for p in pages if "REVISION · DOSSIER 1.1.2" in p.extract_text()]
    sheet_pages=[p for p in revision_pages if "One-Page Revision Sheet" in p]
    assert len(sheet_pages)==1, len(sheet_pages)
    sheet_text=normalized(sheet_pages[0])
    missing_sheet=[s for s in revision_entries if normalized(s) not in sheet_text]
    assert not missing_sheet, ("clipped revision sheet",missing_sheet)
    printed_revision=normalized("\n".join(revision_pages))
    missing_definitions=[s for s in definition_entries if normalized(s) not in printed_revision]
    assert not missing_definitions, ("clipped definitions",missing_definitions)
    missing_examination=[s for s in examination_entries if normalized(s) not in printed_revision]
    assert not missing_examination, ("clipped examination questions",missing_examination)
    print("PASS 1.1.2 actual A4 PDF contains all 14 single-page revision cues, all 19 definitions and all 21 examination questions",flush=True)
    page.evaluate("window.dispatchEvent(new Event('afterprint'))")
    assert page.locator(".js-print-page").count()==0
    assert page.evaluate("Array.from(document.querySelectorAll('section.chapter')).map(e=>e.id)")==ids
    no_errors(page,"1.1.2 fine-tuning A4 print restoration")
    ctx.close()
    print(f"PASS 1.1.2 real Chromium LTR A4 ({len(pages)} pages), no overflow and no optional depth printed",flush=True)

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
    print("PASS 1.1.2 native no-JavaScript keyboard Source Depth",flush=True)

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
