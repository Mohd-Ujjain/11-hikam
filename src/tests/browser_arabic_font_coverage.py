#!/usr/bin/env python3
"""Scoped Arabic font regression for native Source Depth and the live Index."""
from browser_quality import site, sync_playwright, launch, context, load, no_errors, ARTIFACTS

AUDIT = """() => {
  const failures = [], counts = {depth:0, items:0, arabicDepth:0, arabicIndex:0, readerLabels:0};
  const arabic = /[\\u0600-\\u06ff\\u0750-\\u077f\\u08a0-\\u08ff]/;
  const family = el => getComputedStyle(el).fontFamily.split(',')[0].replace(/["']/g,'').trim();
  const check = (el, expected, where) => {
    if (!el || family(el) !== expected)
      failures.push(where + ': expected ' + expected + ', got ' + (el ? family(el) : 'missing'));
  };
  const directArabic = el => [...el.childNodes].some(n => n.nodeType === 3 && arabic.test(n.textContent));
  for (const d of document.querySelectorAll('section.chapter .hikam-source-depth-inline')) {
    counts.depth++;
    counts.items += d.querySelectorAll('.hikam-source-depth-item').length;
    const chapter = d.closest('section.chapter'), where = chapter.id;
    const isArabic = chapter.lang === 'ar';
    if (isArabic) counts.arabicDepth++;
    const expectedTitle = isArabic ? 'Amiri' : 'IBM Plex Sans';
    const expectedLabel = isArabic ? 'Noto Sans Arabic' : 'IBM Plex Sans';
    check(d.querySelector('.hikam-source-depth-label'),expectedTitle,where+' summary title');
    for (const el of d.querySelectorAll('.hikam-source-depth-mini,.hikam-source-depth-hint,.hikam-source-depth-item h4'))
      check(el,expectedLabel,where+' '+el.className+' '+el.tagName);
    if (isArabic) {
      for (const el of d.querySelectorAll('.hikam-source-depth-citation'))
        check(el,'Noto Sans Arabic',where+' citation');
      for (const el of d.querySelectorAll('.hikam-source-depth-item p:not(.hikam-source-depth-citation)'))
        check(el,'Amiri',where+' prose');
    }
    for (const el of d.querySelectorAll('*')) {
      if (directArabic(el) && !['Amiri','Noto Sans Arabic'].includes(family(el)))
        failures.push(where+' unhandled depth Arabic: '+el.tagName+'.'+el.className+' '+family(el));
    }
  }
  const tree = document.querySelector('#tocTree');
  for (const el of tree.querySelectorAll('*')) {
    if (!directArabic(el)) continue;
    counts.arabicIndex++;
    if (!el.closest('[lang="ar"]')) failures.push('unmarked Index Arabic: '+el.textContent);
    check(el,'Noto Sans Arabic','Index '+el.textContent.slice(0,50));
  }
  // Compare generated headings against the actual first dossier's kicker.
  const seen = new Set();
  for (const c of document.querySelectorAll('section.chapter')) {
    const key = c.id.slice(2).split('-').slice(0,2).join('-');
    if (seen.has(key)) continue;
    seen.add(key);
    const kicker = c.querySelector('.chapter-kicker');
    const parts = [];
    for (const n of kicker.childNodes) {
      if (n.nodeType === 1 && n.classList.contains('dot')) break;
      parts.push(n.textContent);
    }
    const label = parts.join('').trim().replace(/^[\\d.]+\\s*·\\s*/,'');
    const head = tree.querySelector('[aria-controls="toc-subtopic-children-'+key+'"] > span:last-child');
    if (!head || head.textContent !== key.replace('-','.')+' · '+label)
      failures.push('changed Index text '+key+': '+(head && head.textContent)+' != '+label);
  }
  for (const el of document.querySelectorAll('.rtl .chapter-source,.rtl .chapter-stamp,.rtl .toc-back,.rtl .endnav-btn,.rtl .box .box-label .ico,.rtl .historical-timeline-title,.rtl .historical-timeline-date')) {
    if (!arabic.test(el.textContent)) continue;
    counts.readerLabels++;
    check(el,'Noto Sans Arabic','Arabic reader '+el.className);
  }
  return {counts,subtopics:seen.size,failures};
}"""

def platform_font(cdp, selector, expected):
    root = cdp.send('DOM.getDocument')['root']['nodeId']
    node = cdp.send('DOM.querySelector', {'nodeId':root,'selector':selector})['nodeId']
    assert node, selector
    fonts = cdp.send('CSS.getPlatformFontsForNode', {'nodeId':node})['fonts']
    assert any(expected in f['familyName'] and f['glyphCount'] > 0 for f in fonts), (selector,fonts)
    print('Actual rendered glyphs:', selector, fonts, flush=True)

def verify(browser, url):
    for width in (390, 1366):
        ctx = context(browser, width)
        page = load(ctx, url)
        report = page.evaluate(AUDIT)
        print(width,report,flush=True)
        assert report['counts']['depth'] == 561 and report['counts']['items'] == 1274
        assert report['subtopics'] == 11
        assert report['counts']['arabicDepth'] > 0 and report['counts']['arabicIndex'] > 0
        assert not report['failures'], report['failures']
        # Test actual loaded local font glyphs, not only CSS font strings.
        cdp = ctx.new_cdp_session(page)
        cdp.send('DOM.enable')
        cdp.send('CSS.enable')
        d = '#ch3-2-1 .hikam-source-depth-inline'
        details = page.locator(d).first
        details.locator('summary').click()
        details.scroll_into_view_if_needed()
        page.evaluate('document.fonts.ready')
        for suffix, expected in [
            (' .hikam-source-depth-mini','Noto Sans Arabic'),
            (' .hikam-source-depth-hint','Noto Sans Arabic'),
            (' .hikam-source-depth-label','Amiri'),
            (' .hikam-source-depth-item h4','Noto Sans Arabic'),
            (' .hikam-source-depth-item p:not(.hikam-source-depth-citation)','Amiri'),
            (' .hikam-source-depth-citation','Noto Sans Arabic')]:
            platform_font(cdp,d+suffix,expected)
        details.screenshot(path=str(ARTIFACTS / f'font-depth-{width}.png'))
        page.locator('#tocFab').click()
        page.locator('#tocExpandAll').click()
        selector = '#tocTree [aria-controls="toc-subtopic-children-3-2"] [lang="ar"]'
        page.locator(selector).scroll_into_view_if_needed()
        page.evaluate('document.fonts.ready')
        platform_font(cdp,selector,'Noto Sans Arabic')
        page.locator('#tocSidebar').screenshot(path=str(ARTIFACTS / f'font-index-{width}.png'))
        page.keyboard.press('Escape')
        # Scope is screen-only. Existing print exclusion and the print font
        # declarations on chapter source and navigation remain unchanged.
        page.emulate_media(media='print')
        assert page.locator(d).first.evaluate('(e)=>getComputedStyle(e).display') == 'none'
        assert page.locator('#ch3-2-1 .chapter-source').evaluate('(e)=>getComputedStyle(e).fontFamily').startswith('"IBM Plex Sans"')
        page.emulate_media(media='screen')
        no_errors(page, 'Arabic font coverage')
        ctx.close()

if __name__ == '__main__':
    with site() as url, sync_playwright() as p:
        browser = launch(p)
        try:
            verify(browser, url)
        finally:
            browser.close()
    print('PASS Arabic Source Depth and Index font coverage', flush=True)
