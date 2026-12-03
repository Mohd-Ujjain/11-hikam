#!/usr/bin/env python3
"""Targeted real-reader regression: reading order, timeline rails, Arabic fonts and selected A4."""
from io import BytesIO
from browser_quality import ARTIFACTS, context, launch, load, no_errors, site, sync_playwright
from pypdf import PdfReader

IDS=['ch1-1-1','ch1-1-4','ch2-1-7','ch3-2-4','ch3-2-5','ch3-3-2']
AUDIT=r"""({scope,mobile,baseline})=>{
 const bad=[], stats={rows:0,arRows:0,maps:0,timelines:0,events:0,arEvents:0,wrappedRows:0,legacyRows:0,legacyEvents:0,reversedRows:0}, near=(a,b,t=1.5)=>Math.abs(a-b)<=t;
 const check=(ok,msg)=>{if(!ok)bad.push(msg);};
 const rect=e=>e.getBoundingClientRect(), css=e=>getComputedStyle(e), get=sel=>[...document.querySelectorAll(scope+' '+sel)];
 const label=e=>e.closest('section.chapter').id+' '+e.textContent.trim().slice(0,75);
 const fits=(e)=>e.scrollWidth<=e.clientWidth+2;
 for(const map of get('.concept-rel')){
   stats.maps++;
   const ar=map.closest('section.chapter').lang==='ar';
   if(!baseline)check(fits(map)&&parseFloat(css(map).borderLeftWidth)>0&&parseFloat(css(map).borderRightWidth)>0,label(map)+' map outline/width');
   for(const row of map.querySelectorAll('.rel-row')){
     stats.rows++;if(ar)stats.arRows++;
     const r=css(row), rs=rect(row), nodes=[...row.children], bounds=nodes.map(rect), badge=nodes[1], id=label(row);
     if(row.hasAttribute('style'))stats.legacyRows++;
     if(ar&&r.flexDirection==='row-reverse')stats.reversedRows++;
     if(bounds.some((x,i)=>i&&x.top>=bounds[i-1].bottom-1))stats.wrappedRows++;
     if(baseline)continue;
     check(nodes.length===3&&nodes[0].classList.contains('rel-node')&&badge.classList.contains('rel-badge')&&nodes[2].classList.contains('rel-node'),id+' DOM structure');
     check(r.direction===(ar?'rtl':'ltr')&&r.flexDirection==='row'&&['flex-start','start','normal'].includes(r.justifyContent)&&!row.hasAttribute('style'),id+' row direction '+[r.direction,r.flexDirection,r.justifyContent,row.getAttribute('style')].join('/'));
     check(fits(row)&&nodes.every(n=>fits(n)&&rect(n).left>=rs.left-2&&rect(n).right<=rs.right+2),id+' row/item overflow');
     check(ar?near(bounds[0].right,rs.right):near(bounds[0].left,rs.left),id+' leading node');
     for(let i=1;i<3;i++){
       const a=bounds[i-1], b=bounds[i];
       const same=a.bottom>b.top+1&&b.bottom>a.top+1;
       check(same?(ar?a.left>=b.right-1.5:b.left>=a.right-1.5):b.top>=a.bottom-1.5,id+' visual reading order '+i);
     }
     if(ar)check(css(badge).letterSpacing==='normal'&&css(badge).textTransform==='none'&&css(badge).fontFamily.includes('Noto Sans Arabic'),id+' Arabic badge typography');
   }
 }
 for(const t of get('.historical-timeline')){
   stats.timelines++;
   const ar=t.closest('section.chapter').lang==='ar', list=t.querySelector('.historical-timeline-events'), title=t.querySelector('.historical-timeline-title'), lc=css(list), tr=rect(t);
   if(!baseline){
     check(lc.paddingInlineStart==='9px'&&lc.paddingInlineEnd==='0px'&&lc.marginBottom==='0px',label(t)+' list padding/margin');
     check(fits(t)&&fits(list),label(t)+' timeline overflow');
     if(ar)check(css(title).fontFamily.includes('Noto Sans Arabic')&&css(title).letterSpacing==='normal'&&css(title).fontSize==='12.5px',label(t)+' Arabic title');
   }
   for(const [i,e] of [...list.children].entries()){
     stats.events++;if(ar)stats.arEvents++;
     const es=css(e), date=e.querySelector('.historical-timeline-date'), desc=e.querySelector('.historical-timeline-description'), dr=rect(date), pr=rect(desc), er=rect(e), marker=getComputedStyle(e,'::before'), id=label(e);
     if(e.hasAttribute('style'))stats.legacyEvents++;
     if(baseline)continue;
     check(!e.hasAttribute('style')&&es.paddingInlineStart===(mobile?'16px':'18px')&&es.paddingInlineEnd==='0px'&&es.marginBottom==='0px',id+' event padding');
     check(es.borderInlineStartWidth==='2px'&&es.borderInlineEndWidth==='0px'&&marker.insetInlineStart==='-8px'&&marker.width==='14px'&&marker.boxSizing==='border-box',id+' rail/marker geometry');
     const center=parseFloat(es.borderInlineStartWidth)+parseFloat(marker.insetInlineStart)+parseFloat(marker.width)/2;
     check(near(center,parseFloat(es.borderInlineStartWidth)/2),id+' marker centered');
     if(i+1<list.children.length)check(near(er.bottom,rect(list.children[i+1]).top),id+' uninterrupted rail');
     check(er.left>=tr.left-1&&er.right<=tr.right+1&&fits(e)&&fits(date)&&fits(desc),id+' event overflow');
     check(mobile?pr.top>=dr.bottom-1:(ar?dr.left>=pr.right-1:pr.left>=dr.right-1),id+' grid reading order');
     if(ar)check(css(date).fontFamily.includes('Noto Sans Arabic')&&css(date).letterSpacing==='normal'&&css(date).fontSize==='14.5px'&&css(desc).fontFamily.startsWith('Amiri')&&css(desc).fontSize==='17px'&&near(parseFloat(css(desc).lineHeight),29.75),id+' Arabic date/description typography');
   }
 }
 return {stats,bad};
}"""
def audit(page,scope,mobile,baseline=False):
    r=page.evaluate(AUDIT,dict(scope=scope,mobile=mobile,baseline=baseline))
    assert not r['bad'],r
    return r['stats']

def actual_fonts(page):
    session=page.context.new_cdp_session(page)
    session.send('DOM.enable')
    session.send('CSS.enable')
    root=session.send('DOM.getDocument')['root']['nodeId']
    for sel, expected in [
        ('#ch3-2-5 .historical-timeline-title','Noto Sans Arabic'),
        ('#ch3-2-5 .historical-timeline-description','Amiri'),
        ('#ch3-3-2 .rel-badge','Noto Sans Arabic')]:
        node=session.send('DOM.querySelector',{'nodeId':root,'selector':sel})['nodeId']
        fonts=session.send('CSS.getPlatformFontsForNode',{'nodeId':node})['fonts']
        assert any(expected.lower() in f['familyName'].lower() and f['glyphCount']>0 for f in fonts),(sel,fonts)
        print(sel,fonts,flush=True)
    session.detach()

def screen(browser,url):
    for width in (320,390,540,768,1366):
        ctx=context(browser,width)
        page=load(ctx,url)
        page.evaluate('document.fonts.ready')
        s=audit(page,'section.chapter',width<=540)
        print(f'{width}px: {s}',flush=True)
        assert (s['maps'],s['rows'],s['timelines'],s['events'],s['arEvents'])==(36,100,4,15,8),s
        assert not s['legacyRows'] and not s['legacyEvents'] and not s['reversedRows'],s
        if width==1366: actual_fonts(page)
        if width in (390,1366):
            for ident in ('ch1-1-1','ch1-1-4','ch3-2-4','ch3-2-5'):
                page.locator(f'#{ident} .historical-timeline').first.screenshot(path=str(ARTIFACTS/f'layout-{ident}-timeline-{width}.png'))
            for ident in ('ch2-1-7','ch3-2-5','ch3-3-2','ch3-6-1','ch1-1-3'):
                page.locator(f'#{ident} .concept-rel').first.screenshot(path=str(ARTIFACTS/f'layout-{ident}-map-{width}.png'))
        no_errors(page,'reading layout')
        ctx.close()

def selected_print(browser,url,baseline=False):
    ctx=context(browser,1024)
    page=load(ctx,url)
    page.evaluate('document.fonts.ready')
    page.evaluate("""ids=>{window.__printControl.setFilter(ids);window.__printControl.includeRevision(true);window.dispatchEvent(new Event('beforeprint'));}""",IDS)
    page.emulate_media(media='print')
    s=audit(page,'section.chapter > .js-print-page',False,baseline)
    assert (s['timelines'],s['events'])==(4,15),s
    for ident in IDS:
        for cls in ('historical-timeline','historical-timeline-event','concept-rel','rel-row'):
            n=page.locator(f'#{ident} > .chapter-body .{cls}').count()
            m=page.locator(f'#{ident} > .js-print-page .{cls}').count()
            assert n==m,(ident,cls,n,m)
    metrics=page.evaluate("""()=>[...document.querySelectorAll('section.chapter > .js-print-page')].map(p=>{
      const c=p.querySelector('.js-page-content'), f=p.querySelector('.js-page-footer'), pr=p.getBoundingClientRect(), fr=f.getBoundingClientRect(), cr=c.getBoundingClientRect();
      return {id:p.closest('section.chapter').id,overflow:c.scrollWidth-c.clientWidth,bottom:Math.max(0,cr.bottom-fr.top,fr.bottom-pr.bottom),width:pr.width,height:pr.height};
    })""")
    data=page.pdf(print_background=True,prefer_css_page_size=True)
    pdf=PdfReader(BytesIO(data))
    assert len(pdf.pages)>=len(metrics),(len(pdf.pages),len(metrics))
    for p in pdf.pages:
        assert abs(float(p.mediabox.width)-595.28)<2 and abs(float(p.mediabox.height)-841.89)<2,p.mediabox
    (ARTIFACTS/('layout-before-a4.pdf' if baseline else 'layout-after-a4.pdf')).write_bytes(data)
    page.evaluate("window.dispatchEvent(new Event('afterprint'))")
    assert page.locator('.js-print-page').count()==0
    no_errors(page,'selected A4')
    ctx.close()
    print(f'{"Baseline" if baseline else "Candidate"} selected A4: {len(pdf.pages)} actual pages, {s}, max overflow {max(x["overflow"] for x in metrics)}, max footer collision {max(x["bottom"] for x in metrics)}',flush=True)
    return metrics

if __name__=='__main__':
    with site() as url,sync_playwright() as p:
        browser=launch(p)
        try:
            screen(browser,url)
            before=selected_print(browser,url+'test-artifacts/layout-base-index.html',True)
            after=selected_print(browser,url)
            for ident in IDS:
                a=[x for x in after if x['id']==ident]; b=[x for x in before if x['id']==ident]
                assert a and b,ident
                for metric in ('overflow','bottom'):
                    assert max(x[metric] for x in a)<=max(3,max(x[metric] for x in b))+1,(ident,metric,a,b)
                for metric in ('width','height'):
                    assert abs(a[0][metric]-b[0][metric])<1,(ident,metric,a[0],b[0])
            print('PASS all selected map/timeline clones, actual A4 dimensions, no worsened measured page overflow or footer collision',flush=True)
        finally:
            browser.close()
