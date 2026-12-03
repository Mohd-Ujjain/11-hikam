#!/usr/bin/env python3
"""Targeted 3.4 prose/depth emphasis: actual browser, native detail and A4."""
from __future__ import annotations
from io import BytesIO
from pathlib import Path
import json
import re
import unicodedata
from playwright.sync_api import sync_playwright
from pypdf import PdfReader
from browser_quality import ARTIFACTS, context, launch, load, no_errors, site

ROOT=Path(__file__).resolve().parents[2]
LEDGER=json.loads((ROOT/"src/docs/editorial/data/PROSE_DEPTH_EMPHASIS_3_4_2026_12_03.json").read_text(encoding="utf-8"))
IDS=[x["chapter"] for x in LEDGER["statistics"]]
CUES=[5,6,7,6,7,6,5,6]
GROUPS=[11,9,9,8,9,10,12,9]

def screen(browser,url):
    for width in (390,1366):
        ctx=context(browser,width)
        page=load(ctx,url)
        page.wait_for_function("Boolean(window.__hikamReadingCompanions)",timeout=20000)
        for i,entry in enumerate(LEDGER["statistics"]):
            ident=entry["chapter"]
            ch=page.locator("#"+ident)
            direction="rtl" if i<2 else "ltr"
            assert ch.evaluate("(e)=>getComputedStyle(e).direction")==direction
            main=ch.locator(":scope > .chapter-body > p")
            depth=ch.locator(".hikam-source-depth-item > p:not(.hikam-source-depth-citation)")
            details=ch.locator("details.hikam-source-depth-inline")
            assert main.count()==entry["main"]["paragraphs"]
            assert depth.count()==entry["depth"]["paragraphs"]
            assert details.count()==GROUPS[i]
            assert details.evaluate_all("(els)=>els.every(e=>!e.open)")
            assert ch.locator(".hikam-companion-trigger").count()==CUES[i]
            assert main.locator("strong").count()==entry["main"]["runs"]
            assert depth.locator("strong").count()==entry["depth"]["runs"]
            assert main.evaluate_all("(els)=>els.map(e=>e.querySelectorAll('strong').length)")==[len(x["markupSpans"]) for x in LEDGER["paragraphs"][i]["main"]]
            assert main.evaluate_all("(els)=>els.every(e=>e.scrollWidth<=e.clientWidth+3)")
            assert main.locator("strong").evaluate_all("(els)=>els.every(e=>parseInt(getComputedStyle(e).fontWeight)>=600)")
            # Open all local records for actual paragraph/weight/wrapping checks.
            details.evaluate_all("(els)=>els.forEach(e=>e.open=true)")
            assert depth.evaluate_all("(els)=>els.map(e=>e.querySelectorAll('strong').length)")==[len(x["markupSpans"]) for x in LEDGER["paragraphs"][i]["depth"]]
            assert depth.evaluate_all("(els)=>els.every(e=>e.scrollWidth<=e.clientWidth+3)")
            assert depth.locator("strong").evaluate_all("(els)=>els.every(e=>parseInt(getComputedStyle(e).fontWeight)>=600)")
            if width==390:
                main.nth(min(1,main.count()-1)).scroll_into_view_if_needed()
                main.nth(min(1,main.count()-1)).screenshot(path=str(ARTIFACTS/(ident+"-main-mobile.png")))
                p=depth.locator("xpath=ancestor::section[contains(@class,'hikam-source-depth-item')]").first
                p.scroll_into_view_if_needed()
                p.screenshot(path=str(ARTIFACTS/(ident+"-depth-mobile.png")))
            details.evaluate_all("(els)=>els.forEach(e=>e.open=false)")
            cue=ch.locator(".hikam-companion-trigger").first
            cue.scroll_into_view_if_needed()
            cue.focus()
            page.keyboard.press("Enter")
            assert page.locator("#hikamCompanionPopup").is_visible()
            assert page.locator("#hikamCompanionPopup").get_attribute("dir")==direction
            page.keyboard.press("Escape")
            assert page.locator("#hikamCompanionPopup").is_hidden()
            assert cue.evaluate("(e)=>document.activeElement===e")
        assert page.evaluate("document.documentElement.scrollWidth<=innerWidth+2")
        no_errors(page,f"3.4 emphasis {width}")
        ctx.close()
        print(f"PASS {width}px: all 81 main and 413 opened depth paragraphs, 48 Companion triggers, LTR and RTL, rendered bold, wrapping and keyboard",flush=True)

def key(s):
    return re.sub(r"[^a-z0-9]","",unicodedata.normalize("NFKD",s).casefold())

def print_a4(browser,url):
    ctx=context(browser,1024)
    page=load(ctx,url)
    expected=[]
    rtl_expected={}
    def tidy(s): return " ".join(s.split())
    for ident in IDS:
        main=page.locator("#"+ident+" > .chapter-body > p")
        for i,s in enumerate(main.evaluate_all("""els=>els.map(e=>{let c=e.cloneNode(true); c.querySelectorAll('bdi').forEach(b=>b.remove());return c.textContent})"""),1):
            if ident in IDS[:2]:
                rtl_expected.setdefault(ident,[]).append(tidy(s))
            else:
                expected.append((ident,i,key(s)))
    page.evaluate("""ids=>{window.__printControl.setFilter(ids);window.__printControl.includeRevision(true);window.dispatchEvent(new Event('beforeprint'));}""",IDS)
    page.emulate_media(media="print")
    parts=page.locator(".js-print-page")
    assert parts.count()>5
    assert page.locator(".js-print-page .hikam-source-depth-inline").count()==0
    assert page.locator(".js-print-page .hikam-companion-trigger").count()==0
    for ident in IDS:
        pages=page.locator("#"+ident+" > .js-print-page")
        assert pages.count()>0,ident
        assert pages.locator(".js-page-content").evaluate_all("(els)=>els.every(e=>e.scrollWidth<=e.clientWidth+3)")
        assert pages.locator("strong").count()>0,ident
        if ident in rtl_expected:
            text=pages.evaluate_all("""els=>els.map(e=>{let c=e.cloneNode(true);c.querySelectorAll(\'bdi\').forEach(b=>b.remove());return c.textContent})""")
            combined=tidy(" ".join(text))
            missing=[i for i,s in enumerate(rtl_expected[ident],1) if s not in combined]
            assert not missing,(ident,"RTL paragraph completeness in print DOM",missing)
    data=page.pdf(print_background=True,prefer_css_page_size=True)
    assert data.startswith(b"%PDF") and len(data)>10000
    (ARTIFACTS/"section-3-4-emphasis-a4.pdf").write_bytes(data)
    pdf=PdfReader(BytesIO(data))
    assert all(abs(float(p.mediabox.width)-595.28)<2 and abs(float(p.mediabox.height)-841.89)<2 for p in pdf.pages)
    extracted=[p.extract_text() or "" for p in pdf.pages]
    assert sum(len(re.findall(r"[\u0600-\u06ff]",s)) for s in extracted)>1000, "RTL glyph extraction absent"
    texts=[key(s) for s in extracted]
    # Main paragraph text excluding Arabic glosses should remain present in
    # actual PDF, not just the pre-print DOM. Page headers may separate blocks.
    missing=[(ident,i,txt[:100]) for ident,i,txt in expected if not any(txt in p for p in texts)]
    assert not missing,("main paragraph completeness",missing)
    page.evaluate("window.dispatchEvent(new Event('afterprint'))")
    assert page.locator(".js-print-page").count()==0
    no_errors(page,"3.4 A4")
    ctx.close()
    print(f"PASS actual A4 PDF, {len(pdf.pages)} pages, 59 complete English paragraphs in PDF, 22 complete Arabic paragraphs in print DOM, Arabic glyphs in PDF, depth excluded and reader restored",flush=True)

def native(browser,url):
    ctx=browser.new_context(java_script_enabled=False,viewport={"width":390,"height":844})
    page=ctx.new_page()
    page.goto(url,wait_until="domcontentloaded",timeout=60000)
    for ident in IDS:
        detail=page.locator("#"+ident+" details.hikam-source-depth-inline").first
        summary=detail.locator("summary")
        assert detail.get_attribute("open") is None
        summary.scroll_into_view_if_needed()
        summary.focus()
        page.keyboard.press("Enter")
        assert detail.get_attribute("open") is not None
        assert detail.locator(".hikam-source-depth-item > p strong").first.is_visible()
        page.keyboard.press("Enter")
        assert detail.get_attribute("open") is None
    ctx.close()
    print("PASS native keyboard Source Depth in all eight without JavaScript",flush=True)

def main():
    with site() as url,sync_playwright() as pw:
        browser=launch(pw)
        try:
            screen(browser,url)
            print_a4(browser,url)
            native(browser,url)
        finally:
            browser.close()

if __name__=="__main__":
    main()
