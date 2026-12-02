#!/usr/bin/env python3
"""Bounded architecture regression: all chapters in real DOM; actual selected Arabic PDFs."""
from io import BytesIO
from collections import Counter
import subprocess
from pathlib import Path
import unicodedata
from urllib.parse import urljoin
from pypdf import PdfReader
from playwright.sync_api import sync_playwright
from browser_quality import ARTIFACTS, context, launch, load, no_errors, site

TARGETS = {'ch3-5-1': (8,21,9,7), 'ch3-8-3': (10,18,11,8)}
CHANGED = ['ch2-1-3','ch3-1-4','ch3-2-2','ch3-2-3',*TARGETS]

def screen(browser,url):
    for width in (390,1366):
        ctx=context(browser,width)
        page=load(ctx,url)
        report=page.evaluate("""() => {
          const errors=[];
          for(const ch of document.querySelectorAll('section.chapter')){
            const fail=(why)=>errors.push([ch.id,why]);
            const rev=ch.querySelector(':scope > .end-block');
            if(!rev || !ch.querySelector(':scope > .chapter-body')) {fail('sibling flow');continue;}
            if(rev.querySelectorAll(':scope > .endh').length!==6)fail('revision heading nesting');
            for(const item of rev.querySelectorAll('.keydef-item')){
              if(!item.parentElement.matches('.keydefs') || item.children.length!==2 ||
                  !item.children[0].matches('.kd-term') || !item.children[1].matches('.kd-def'))fail('definition nesting');
            }
            for(const group of rev.querySelectorAll('.keydefs,.examq')){
              if(group.parentElement!==rev)fail('revision block not direct');
            }
            for(const t of ch.querySelectorAll('table.comparison')){
              if(!t.caption || !t.caption.textContent.trim())fail('caption');
            }
            for(const d of ch.querySelectorAll('details.hikam-source-depth-inline')){
              if(d.previousElementSibling?.tagName!=='P' || d.open)fail('depth placement');
            }
          }
          return errors;
        }""")
        assert not report,report
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth+2'), width
        for ident,(defs,questions,cues,companions) in TARGETS.items():
            ch=page.locator('#'+ident)
            rev=ch.locator(':scope > .end-block')
            assert rev.locator(':scope > .keydefs > .keydef-item').count()==defs
            assert rev.locator(':scope > .examq').count()==5
            assert rev.locator('.examq li').count()==questions
            assert rev.locator('.rev-item').count()==cues
            assert ch.locator('.hikam-companion-trigger').count()==companions
            assert ch.evaluate("(el)=>getComputedStyle(el).direction")== 'rtl'
            if width==390:
                rev.locator('.keydefs').first.scroll_into_view_if_needed()
                rev.locator('.keydefs').first.screenshot(path=str(ARTIFACTS/(ident+'-definitions-mobile.png')))
        no_errors(page,f'architecture {width}')
        ctx.close()
        print(f'PASS all 62 real DOM trees at {width}px; six repaired dossiers present',flush=True)

# The printed footer has a fixed 22 mm box, including bottom whitespace.
# Check its actual glyph bounds on every sheet; retain full box containment
# for the repaired dark pages. Compare unchanged light pagination to the base
# edition during this scoped release, rather than silently accepting a regression.
def measure_pages(parts):
    return parts.evaluate_all("""nodes=>nodes.map(p=>{
      const c=p.querySelector('.js-page-content'), f=p.querySelector('.js-page-footer');
      const cb=c.getBoundingClientRect(), fb=f.getBoundingClientRect(), pb=p.getBoundingClientRect();
      let bottom=cb.bottom;
      for(const n of c.querySelectorAll('*')){
        if(n.getClientRects().length)bottom=Math.max(bottom,n.getBoundingClientRect().bottom);
      }
      const r=document.createRange(); r.selectNodeContents(f);
      const glyphs=[...r.getClientRects()];
      return {dark:p.classList.contains('js-dark'),horizontal:c.scrollWidth-c.clientWidth,
              clearance:Math.min(fb.top,pb.bottom)-bottom,footer:pb.bottom-fb.bottom,
              footer_text_clearance:glyphs.length?pb.bottom-Math.max(...glyphs.map(g=>g.bottom)):-10000,
              content:c.textContent.replace(/\\s+/g,' ').trim()};
    })""")

def base_light(browser,url,ident):
    ctx=context(browser,1024)
    page=load(ctx,url)
    page.evaluate("(id)=>{window.__printControl.setFilter([id]);window.__printControl.includeRevision(false);}",ident)
    page.emulate_media(media='print')
    page.evaluate("window.dispatchEvent(new Event('beforeprint'))")
    # The last navigation clone differs when revisions are excluded. The base
    # and candidate therefore both measure with revision inclusion enabled.
    page.evaluate("window.dispatchEvent(new Event('afterprint'))")
    page.evaluate("window.__printControl.includeRevision(true)")
    page.evaluate("window.dispatchEvent(new Event('beforeprint'))")
    layout=measure_pages(page.locator('#'+ident+' > .js-print-page.js-light'))
    page.evaluate("window.dispatchEvent(new Event('afterprint'))")
    ctx.close()
    return layout

# Strip only spacing, combining marks and bidi controls for PDF extraction.
# Count characters per entry's actual destination page rather than assuming
# the PDF text extractor preserves Arabic visual/logical word order.
def letters(s):
    return Counter(c for c in unicodedata.normalize('NFKC',s) if c.isalnum())

def print_a4(browser,url,ident,baseline=None):
    ctx=context(browser,1024)
    page=load(ctx,url)
    chapter=page.locator('#'+ident)
    original=chapter.locator(':scope > .end-block')
    selectors='.rev-item,.kd-term,.kd-def,.examq li'
    entries=original.locator(selectors).all_text_contents()
    if ident in TARGETS:
        defs,questions,cues,_=TARGETS[ident]
        assert len(entries)==2*defs+questions+cues
    page.evaluate("(id)=>{window.__printControl.setFilter([id]);window.__printControl.includeRevision(true);}",ident)
    page.emulate_media(media='print')
    page.evaluate("window.dispatchEvent(new Event('beforeprint'))")
    parts=chapter.locator(':scope > .js-print-page')
    n=parts.count()
    assert n>=3
    layout=measure_pages(parts)
    assert max(x['horizontal'] for x in layout)<=3,(ident,layout)
    assert min(x['clearance'] for x in layout)>=-1,(ident,'content intersects footer',layout)
    assert min(x['footer_text_clearance'] for x in layout)>=-1,(ident,'printed footer text outside physical page',layout)
    assert all(x['footer']>=-1 for x in layout if x['dark']),(ident,'revision footer outside page',layout)
    light=[x for x in layout if not x['dark']]
    if baseline is not None:
        assert len(light)==len(baseline),(ident,'changed light pagination',len(light),len(baseline))
        for new,old in zip(light,baseline):
            assert new['content']==old['content'],(ident,'light content changed')
            assert new['footer']>=old['footer']-1,(ident,'worsened inherited light footer box',new,old)
    overhangs=[round(-x['footer'],2) for x in light if x['footer'] < -1]
    print(f'{ident}: light footer box overhangs {overhangs}; actual footer glyphs fit; dark pages fully fit',flush=True)
    dark=chapter.locator(':scope > .js-print-page.js-dark')
    assert dark.locator('.endh').count()==6
    assert dark.locator(selectors).all_text_contents()==entries,(ident,'missing or reordered revision entries in print clone')
    assert chapter.locator(':scope > .js-print-page .hikam-source-depth-inline').count()==0
    # Collect exact revision entry allocation before Chromium renders the PDF.
    allocation=dark.evaluate_all("""(nodes,sel)=>nodes.map(p=>[...p.querySelectorAll(sel)].map(n=>n.textContent))""",selectors)
    data=page.pdf(print_background=True,prefer_css_page_size=True)
    (ARTIFACTS/(ident+'-architecture-a4.pdf')).write_bytes(data)
    pdf=PdfReader(BytesIO(data))
    assert len(pdf.pages)==n+1,(ident,len(pdf.pages),n)
    assert all(abs(float(p.mediabox.width)-595.28)<2 and abs(float(p.mediabox.height)-841.89)<2 for p in pdf.pages)
    # Real PDF pages must contain the characters needed by every revision
    # entry allocated to that page; geometry and exact clone comparison
    # independently ensure that text is not lost to a clipped wrapper.
    printed=[p.extract_text() or '' for p in pdf.pages[-len(allocation):]]
    for i,(expected,actual) in enumerate(zip(allocation,printed),1):
        needed=letters(' '.join(expected))
        available=letters(actual)
        # The b label and span may be joined in textContent; whitespace is
        # immaterial. Arabic ligatures are NFKC normalized above.
        assert not (needed-available),(ident,'PDF revision character deficit',i,dict(needed-available))
    page.evaluate("window.dispatchEvent(new Event('afterprint'))")
    assert page.locator('.js-print-page').count()==0
    assert chapter.locator(':scope > .end-block').locator(selectors).all_text_contents()==entries
    no_errors(page,ident+' A4')
    ctx.close()
    print(f'PASS {ident}: {len(pdf.pages)} actual A4 sheets; all {len(entries)} revision entries; min clearance {min(x["clearance"] for x in layout):.1f}px',flush=True)

def native_depth(browser,url):
    ctx=browser.new_context(java_script_enabled=False,viewport={'width':390,'height':844})
    page=ctx.new_page()
    page.goto(url,wait_until='domcontentloaded',timeout=60000)
    d=page.locator('#h314-depth-class').locator('xpath=ancestor::details')
    assert d.count()==1
    assert d.evaluate("(el)=>el.previousElementSibling.tagName==='P'")
    summary=d.locator('summary')
    summary.scroll_into_view_if_needed()
    summary.focus()
    page.keyboard.press('Enter')
    assert d.get_attribute('open') is not None
    assert page.locator('#h314-depth-class').is_visible()
    page.keyboard.press('Enter')
    assert d.get_attribute('open') is None
    ctx.close()
    print('PASS moved 3.1.4 native disclosure without JavaScript',flush=True)

def main():
    with site() as url, sync_playwright() as pw:
        browser=launch(pw)
        try:
            screen(browser,url)
            # One-time base evidence: this is the exact predecessor of the
            # structural repair. It is never deployed or added to the repository.
            root=Path(__file__).resolve().parents[2]
            temporary=root/'.architecture-baseline-local.html'
            try:
                temporary.write_bytes(subprocess.check_output(['git','show','c86a0b013b64dd7cc4acf294137cb0ea15629552:index.html'],cwd=root))
                for ident in TARGETS:
                    baseline=base_light(browser,urljoin(url,temporary.name),ident)
                    print_a4(browser,url,ident,baseline)
            finally:
                temporary.unlink(missing_ok=True)
            native_depth(browser,url)
        finally:
            browser.close()

if __name__=='__main__':
    main()
