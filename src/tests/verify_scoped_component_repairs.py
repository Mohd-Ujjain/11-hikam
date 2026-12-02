#!/usr/bin/env python3
"""Targeted component repair, with corpus-wide opening and roadmap regression."""
from html.parser import HTMLParser
from html import unescape
from pathlib import Path
import re

ROOT=Path(__file__).resolve().parents[2]
SRC=ROOT/'src'
VOID=set('area base br col embed hr img input link meta param source track wbr'.split())
AIDS=set('box analogy tbl-wrap golden-quote checkpoint section-objective concept-rel hierarchy historical-timeline'.split())
def flat(s):
    return ' '.join(unescape(re.sub(r'<[^>]*>','',s)).split())
def wc(s):
    return sum(any(c.isalnum() for c in word) for word in s.split())
def chapters(raw):
    return {m.group(1):raw[m.start():matches[i+1].start() if i+1<len(matches) else len(raw)]
            for matches in [list(re.finditer(r'<section class="chapter(?: rtl)?" id="(ch\d+-\d+-\d+)"',raw))]
            for i,m in enumerate(matches)}
def body(c):
    return c.split('<div class="chapter-body">',1)[1].split('<nav class="chapter-endnav"',1)[0].rsplit('</div>',1)[0]
class Pools(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.stack=[]
        self.count=[0,0,0]
    def handle_starttag(self,tag,attrs):
        if tag not in VOID:
            self.stack.append((tag,set(dict(attrs).get('class','').split())))
    def handle_startendtag(self,tag,attrs):
        pass
    def handle_endtag(self,tag):
        assert self.stack and self.stack[-1][0]==tag,(tag,self.stack[-3:])
        self.stack.pop()
    def handle_data(self,data):
        role=2 if any('hikam-source-depth-inline' in cl for _,cl in self.stack) else 1 if any(cl&AIDS for _,cl in self.stack) else 0
        self.count[role]+=wc(data)
def main():
    all_ch={}
    for path in sorted((SRC/'chapters').glob('subtopic-*.html')):
        all_ch.update(chapters(path.read_text(encoding='utf-8')))
    assert len(all_ch)==62
    roadmap_count=0
    for ident,c in all_ch.items():
        b=body(c)
        assert b.lstrip().startswith('<div class="box concept">'),(ident,'central concept must be first')
        assert b.count('class="box concept"')==1,(ident,'one central concept')
        front=c.split('<div class="chapter-body">',1)[0]
        roadmap=re.search(r'<div class="in-this-chapter">[\s\S]*?</ol>',front).group()
        points=re.findall(r'<li[^>]*>([\s\S]*?)</li>',roadmap)
        assert points,ident
        for p in points:
            assert re.match(r'\s*<(?:b|strong)>[^<]+</(?:b|strong)>',p),(ident,'bold lead',p)
            assert 7<=wc(flat(p))<=15,(ident,'roadmap length',p)
        roadmap_count+=len(points)
    c=all_ch['ch3-6-4'];p=Pools();p.feed(body(c));p.close()
    assert not p.stack,p.stack
    prose,aids,depth=p.count
    assert 650<=prose<=850 and 850<=aids<=1150 and 1500<=prose+aids<=2000,p.count
    assert len(re.findall(r'<li><b>[^<]+</b>',c.split('<div class="chapter-body">')[0]))==10
    print('PASS 3.6.4: prose, aids, combined, depth',prose,aids,prose+aids,depth,flush=True)
    c=all_ch['ch3-2-5']
    terms={'القابلية والتأزم':'(predisposition and crisis)','المحكم والمتشابه الكوني':'(clear and ambiguous cosmic signs)'}
    for term,english in terms.items():
        m=re.search(r'<div class="kd-term">('+re.escape(term)+r'[\s\S]*?)</div><div class="kd-def">([\s\S]*?)</div>',c)
        assert m and english in flat(m[1]) and '<bdi lang="en" dir="ltr" style="white-space:nowrap">' in m[1],term
        n=wc(flat(m[1])+' '+flat(m[2]))
        assert n<=20,(term,n)
        print('PASS 3.2.5 full bilingual definition',term,n,flush=True)
    print(f'PASS {len(all_ch)} opening central concepts; {roadmap_count} bold 7–15-word roadmap points',flush=True)
if __name__=='__main__':
    main()
