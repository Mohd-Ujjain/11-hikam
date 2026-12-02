#!/usr/bin/env python3
"""Targeted real-Chromium checks for 2.1.3 study-aid refinement: English tables, Source Depth and A4."""
from __future__ import annotations
from io import BytesIO
import unicodedata
from collections import Counter
from pypdf import PdfReader
from playwright.sync_api import sync_playwright
from browser_quality import ARTIFACTS, context, launch, load, no_errors, site

ID = "ch2-1-3"

def screen(browser, url):
    for width in (390,1366):
        ctx=context(browser,width)
        page=load(ctx,url)
        chapter=page.locator("#"+ID)
        assert chapter.count()==1
        assert chapter.get_attribute("lang") in (None, "en")
        assert "--hue:348" in (chapter.get_attribute("style") or "")
        assert chapter.evaluate("(e)=>getComputedStyle(e).direction")=="ltr"
        tables=chapter.locator(":scope > .chapter-body .tbl-wrap")
        assert tables.count()==5,(width,tables.count())
        for i,(cols,expected_rows) in enumerate([[3,3],[3,3],[3,7],[3,3],[3,4]]):
            wrap=tables.nth(i)
            table=wrap.locator("table.comparison")
            assert table.locator('thead th[scope="col"]').count()==cols
            assert table.locator('tbody th[scope="row"]').count()==expected_rows,(i,width)
            assert wrap.evaluate("(e)=>getComputedStyle(e).overflowX")=="auto"
            assert table.evaluate("(e)=>getComputedStyle(e).direction")=="ltr"
        for selector,n in ((".hierarchy",0),(".box.mistake",2),
                           (".box.definition",2),(".box.memory",6),(".box.concept",1),(".box.highyield",1),(".golden-quote",1),
                           (".box.tip",0),(".analogy",0),
                           (".concept-rel",1),(".checkpoint",0)):
            got=chapter.locator(":scope > .chapter-body "+selector).count()
            assert got==n,(selector,width,got)
        details=chapter.locator(":scope > .chapter-body details.hikam-source-depth-inline")
        assert details.count()==10
        assert all(details.nth(i).get_attribute("open") is None for i in range(10))
        assert chapter.locator(":scope > .end-block .endh").count()==6
        assert chapter.locator(":scope > .end-block .examq-cat").count()==5
        assert page.evaluate("document.documentElement.scrollWidth<=innerWidth+2"), width
        if width==390:
            tables.nth(4).scroll_into_view_if_needed()
            tables.nth(4).screenshot(path=str(ARTIFACTS/"war-213-tables-mobile-ltr.png"))
        assert chapter.locator(".hikam-companion-trigger").count()==19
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
            details.first.screenshot(path=str(ARTIFACTS/"war-213-source-depth-mobile.png"))
        details.first.locator("summary").click()
        assert details.first.get_attribute("open") is None
        no_errors(page,f"2.1.3 fine-tuning LTR {width}")
        ctx.close()
    print("PASS 2.1.3 scoped mobile/desktop LTR, 5 accessible comparisons and 10 optional Source Depth groups",flush=True)

def print_a4(browser,url):
    ctx=context(browser,1024)
    page=load(ctx,url)
    ids=page.evaluate("Array.from(document.querySelectorAll('section.chapter')).map(e=>e.id)")
    original=page.locator("#ch2-1-3 > .end-block")
    selectors=".rev-item,.kd-term,.kd-def,.examq li"
    entries=original.locator(selectors).all_text_contents()
    assert original.locator(".rev-item").count()==14
    assert original.locator(".keydef-item").count()==11
    assert original.locator(".examq li").count()==12
    assert original.locator(".examq").count()==5
    assert len(entries)==48
    page.evaluate("""() => {
        window.__printControl.setFilter(['ch2-1-3']);
        window.__printControl.includeRevision(true);
    }""")
    # Measure the print flow with print media active, matching the browser's
    # physical print lifecycle and the existing architecture regression.
    page.emulate_media(media="print")
    page.evaluate("window.dispatchEvent(new Event('beforeprint'))")
    parts=page.locator("#ch2-1-3 > .js-print-page")
    n=parts.count()
    assert n>=3,n
    overflow=page.evaluate("""() =>
      [...document.querySelectorAll('#ch2-1-3 > .js-print-page .js-page-content')]
      .map(e=>e.scrollWidth-e.clientWidth)""")
    assert len(overflow)==n and max(overflow)<=3,overflow
    assert page.locator("#ch2-1-3 .js-print-page .end-block").count()>=1
    assert page.locator("#ch2-1-3 .js-print-page .hikam-source-depth-inline").count()==0
    assert page.locator("#ch2-1-3 .js-print-page .endh").count()==6
    dark=page.locator("#ch2-1-3 > .js-print-page.js-dark")
    assert dark.locator(selectors).all_text_contents()==entries
    allocation=dark.evaluate_all("(nodes,sel)=>nodes.map(p=>[...p.querySelectorAll(sel)].map(n=>n.textContent))",selectors)
    layout=parts.evaluate_all("""nodes=>nodes.map(p=>{
      const c=p.querySelector('.js-page-content'), f=p.querySelector('.js-page-footer');
      const cb=c.getBoundingClientRect(), fb=f.getBoundingClientRect(), pb=p.getBoundingClientRect();
      let bottom=cb.bottom;
      for(const n of c.querySelectorAll('*'))if(n.getClientRects().length)bottom=Math.max(bottom,n.getBoundingClientRect().bottom);
      const r=document.createRange(); r.selectNodeContents(f); const glyphs=[...r.getClientRects()];
      return {dark:p.classList.contains('js-dark'),clearance:Math.min(fb.top,pb.bottom)-bottom,footer:pb.bottom-fb.bottom,footer_text_clearance:glyphs.length?pb.bottom-Math.max(...glyphs.map(g=>g.bottom)):-10000};
    })""")
    for i, info in enumerate(layout):
        children=parts.nth(i).locator(".js-page-content").evaluate("""n=>[...n.children].map(x=>({tag:x.tagName,cls:x.className,head:x.textContent.trim().slice(0,90),height:Math.round(x.getBoundingClientRect().height)}))""")
        print("A4 allocation", i+1, info, children, flush=True)
    assert min(x['clearance'] for x in layout)>=-1,layout
    assert min(x['footer_text_clearance'] for x in layout)>=-1,layout
    assert all(x['footer']>=-1 for x in layout if x['dark']),layout
    sheet=dark.locator(".revision-sheet")
    assert sheet.count()==1 and sheet.locator(".rev-item").count()==14
    sheet_bodies=sheet.locator(".rev-item span").all_text_contents()
    data=page.pdf(print_background=True,prefer_css_page_size=True)
    assert data.startswith(b"%PDF") and len(data)>10000
    pages=PdfReader(BytesIO(data)).pages
    assert len(pages)==n+1,(len(pages),n)
    assert all(abs(float(p.mediabox.width)-595.28)<2 and abs(float(p.mediabox.height)-841.89)<2 for p in pages)
    pdf_path=ARTIFACTS/"war-213-fine-tuning-a4.pdf"
    pdf_path.write_bytes(data)
    # Chromium applies CSS text-transform to revision headings. pypdf also
    # drops all but the first word of some Arabic BDI labels in this LTR PDF.
    # Poppler preserves their complete text; compare normalized character
    # counts on each exact physical revision page, not the whole document.
    import subprocess
    extracted=subprocess.run(["pdftotext","-layout",str(pdf_path),"-"],check=True,capture_output=True,text=True).stdout.split("\f")
    if extracted and not extracted[-1].strip():
        extracted.pop()
    assert len(extracted)==len(pages),(len(extracted),len(pages))
    def letters(s):
        return Counter(c for c in unicodedata.normalize("NFKC",s).casefold() if c.isalnum())
    for i,(expected,actual) in enumerate(zip(allocation,extracted[-len(allocation):]),1):
        needed=letters(" ".join(expected)); available=letters(actual)
        assert not (needed-available),("physical revision PDF missing text",i,dict(needed-available))
    # The one-page retrieval sheet must actually occupy a single page and
    # all fourteen consolidated cue bodies must be physically present.
    # Capture actual PDF page containing the heading and compare the entire
    # set of cue text with that page (spacing and glyph normalization only).
    def normalized(s):
        return "".join(c for c in unicodedata.normalize("NFKC",s).casefold() if c.isalnum())
    sheet_pages=[p.extract_text() or "" for p in pages if "One-Page Revision Sheet" in (p.extract_text() or "")]
    assert len(sheet_pages)==1,len(sheet_pages)
    assert all(normalized(body) in normalized(sheet_pages[0]) for body in sheet_bodies),"incomplete one-page revision sheet"
    print("PASS actual A4 PDF contains all 14 consolidated revision cues on one sheet, 11 definitions and 12 examination questions",flush=True)
    page.evaluate("window.dispatchEvent(new Event('afterprint'))")
    assert page.locator(".js-print-page").count()==0
    assert page.evaluate("Array.from(document.querySelectorAll('section.chapter')).map(e=>e.id)")==ids
    no_errors(page,"2.1.3 fine-tuning A4 print restoration")
    ctx.close()
    print(f"PASS 2.1.3 real Chromium LTR A4 ({len(pages)} pages), no overflow and no optional depth printed",flush=True)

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
    print("PASS 2.1.3 native no-JavaScript keyboard Source Depth",flush=True)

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
