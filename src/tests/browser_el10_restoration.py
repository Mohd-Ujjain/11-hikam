#!/usr/bin/env python3
"""Bounded rendered verification of restored EL10 and source-analogy presentation."""
from io import BytesIO
from pypdf import PdfReader
from playwright.sync_api import sync_playwright
from browser_quality import ARTIFACTS, context, launch, load, no_errors, site

SAMPLES = {
    "ch2-1-3": ("ltr", ["EL10 — Starting a fight and fighting fairly (Teaching analogy)"]),
    "ch2-2-2": ("rtl", ["تقريب تعليمي من صياغة الملاحظات: ما الخصائص؟ وكيف نعرفها؟"]),
    "ch3-2-7": ("rtl", ["تقريب تعليمي من صياغة الملاحظات: الكتاب بلا مؤلف"]),
    "ch1-1-3": ("ltr", ["Source Example — Sodium and Potassium (pp. 286–287)", "Source worked example — Papineau’s Dutch Book (p. 293)", "Source example — Papineau’s barometer and rain (pp. 307–308)"]),
    "ch3-2-3": ("rtl", ["مثال المصدر: حبة الرمل وتقدير بُعد الاحتمال (ص ٤٥٠–٤٥٢)", "مثال المصدر: القطعة النقدية الحمراء (ص ٤٥٠–٤٥٢)"]),
    "ch3-5-4": ("rtl", ["مثال المصدر: نور الشمس والظل (ص ١٤١)"]),
    "ch1-1-1": ("ltr", ["EL10 — One question, different tools (Teaching analogy)", "EL10 — Taking a toy apart (Teaching analogy)", "EL10 — Describing a flower (Teaching analogy)", "EL10 — Two names for Venus (Frege’s separate 1892 essay)"]),
    "ch2-1-7": ("rtl", ["تقريب تعليمي من صياغة الملاحظات: المجلس ووجوه النظر"]),
    "ch3-2-5": ("rtl", ["تقريب تعليمي من صياغة الملاحظات: الميزان المقلوب — EL10"]),
    "ch2-1-8": ("rtl", ["تمثيل أفلاطون من المصدر: ربابنة السفن (ص ٢)", "تمثيل أفلاطون من المصدر: النفس والدولة (ص ٦–٧)", "تمثيل أفلاطون كما أورده المصدر: ألم الإصبع والجسد الواحد (ص ٧–٨)"]),
    "ch3-4-3": ("rtl", ["تصوير المصدر: حروف الشفرة وتآزر التغيّرات (ص ٢٨٧)"]),
    "ch3-4-8": ("ltr", ["EL10 — Choosing paintings (Teaching analogy)", "EL10 — Ordering frames and establishing a sequence (Teaching analogy)"]),
}
def aid_locator(root,label):
    return root.locator(".analogy").filter(has_text=label)
def screen(browser,url):
    for width in (390,1366):
        ctx=context(browser,width)
        page=load(ctx,url)
        assert page.evaluate("document.documentElement.scrollWidth<=innerWidth+2"),width
        for key,(direction,labels) in SAMPLES.items():
            root=page.locator("#"+key+" > .chapter-body")
            assert root.evaluate("(e)=>getComputedStyle(e).direction")==direction,key
            for label in labels:
                aid=aid_locator(root,label)
                assert aid.count()==1,(key,label)
                assert aid.locator("p").count()==1
                aid.scroll_into_view_if_needed()
                assert aid.is_visible(),(key,label)
                assert aid.evaluate("(e)=>e.scrollWidth<=e.clientWidth+3"),(key,label,width)
                if width==390:
                    aid.screenshot(path=str(ARTIFACTS/f"el10-{key}-{labels.index(label)}-mobile.png"))
        no_errors(page,f"EL10 viewport {width}")
        ctx.close()
    print("PASS representative EL10/source analogy LTR and RTL, mobile and desktop",flush=True)
def print_a4(browser,url):
    for key,(direction,labels) in SAMPLES.items():
        ctx=context(browser,1024)
        page=load(ctx,url)
        page.evaluate("(key)=>{window.__printControl.setFilter([key]);window.__printControl.includeRevision(true);window.dispatchEvent(new Event('beforeprint'));}",key)
        page.emulate_media(media="print")
        root=page.locator("#"+key)
        parts=root.locator(":scope > .js-print-page")
        n=parts.count()
        assert n>=3,(key,n)
        over=root.locator(":scope > .js-print-page .js-page-content").evaluate_all("(es)=>es.map(e=>e.scrollWidth-e.clientWidth)")
        assert len(over)==n and max(over)<=3,(key,over)
        assert root.locator(".js-print-page .hikam-source-depth-inline").count()==0
        assert root.locator(".js-print-page .endh").count()==6
        for label in labels:
            aid=aid_locator(root.locator(".js-print-page"),label)
            assert aid.count()==1,(key,label)
            assert aid.locator("p").count()==1
        data=page.pdf(print_background=True,prefer_css_page_size=True)
        pages=PdfReader(BytesIO(data)).pages
        assert len(pages)==n+1,(key,len(pages),n)
        assert all(abs(float(p.mediabox.width)-595.28)<2 and abs(float(p.mediabox.height)-841.89)<2 for p in pages)
        (ARTIFACTS/f"el10-{key}-a4.pdf").write_bytes(data)
        page.evaluate("window.dispatchEvent(new Event('afterprint'))")
        assert page.locator(".js-print-page").count()==0
        assert page.locator("section.chapter").count()==62
        no_errors(page,key)
        ctx.close()
        print(f"PASS {key}: real Chromium {direction} A4, {len(pages)} pages, restored aids in print DOM and six revision headings",flush=True)
def main():
    with site() as url,sync_playwright() as playwright:
        browser=launch(playwright)
        try:
            screen(browser,url)
            print_a4(browser,url)
        finally:
            browser.close()
if __name__=="__main__":
    main()
