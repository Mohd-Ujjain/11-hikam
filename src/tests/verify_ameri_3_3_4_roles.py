#!/usr/bin/env python3
"""Current 3.3.4 role, exact anchor, source and isolation checks."""
from pathlib import Path
import re, json, subprocess, html
from html.parser import HTMLParser
ROOT=Path(__file__).resolve().parents[2]
S=ROOT/'src'
BASE='bc2cfd67c48d902f2ba36cce222474d058474765'
PATH='src/chapters/subtopic-3-3.html'
KEY='ch3-3-4'
def section(s):
    m=re.search(r'(?ms)^<section class="chapter rtl" id="ch3-3-4"[^\n]*>.*?^</section>',s)
    assert m
    return s[:m.start()],m[0],s[m.end():]
original=subprocess.check_output(['git','show',BASE+':'+PATH]).decode()
old=section(original)
new=section((ROOT/PATH).read_text())
assert old[0]==new[0] and old[2]==new[2]
assert (ROOT/'src/archive/pre-redevelopment-2026-11-21/dossier-3.3.4-before-2026-11-30-study-aid-refinement.html').read_text()==old[1]
sec=new[1]
assert sec.startswith('<section class="chapter rtl" id="ch3-3-4" lang="ar" style="--hue:308;">')
assert 'سامي عامري' in sec and all(s in sec for s in ('9–13','15–22','27–30','127–138','180–185'))
assert 'href="#ch3-3-3"' in sec and 'href="#ch3-3-5"' in sec
body=sec.split('<div class="chapter-body">',1)[1].split('<nav class="chapter-endnav"',1)[0]
depths=re.findall(r'<details class="hikam-source-depth-inline"[^>]*>[\s\S]*?</details>',body)
assert len(depths)==6
assert all(' open' not in d.split('>',1)[0] for d in depths)
visible=re.sub(r'<details class="hikam-source-depth-inline"[^>]*>[\s\S]*?</details>','',body)
assert not re.search(r'class="(?:box tip|checkpoint)"',visible)
assert visible.lstrip().startswith('<div class="box concept">') and visible.count('class="box concept"')==1
def words(s):
    s=html.unescape(re.sub(r'<[^>]+>','',s))
    return sum(any(c.isalnum() for c in w) for w in s.split())
for kind,txt in re.findall(r'<div class="box (concept|definition|highyield|mistake|memory)">\s*<div class="box-label">[^<]*</div><p>(.*?)</p></div>',visible,re.S):
    n=words(txt)
    assert (40<=n<=75 if kind=='concept' else n<={'definition':20,'highyield':40,'mistake':35,'memory':30}[kind]),(kind,n)
for cell in re.findall(r'<t[hd](?:\s[^>]*)?>(.*?)</t[hd]>',sec,re.S):
    assert words(cell)<=20,(words(cell),cell)
for item in re.findall(r'<li>(.*?)</li>',sec.split('<div class="chapter-body">')[0],re.S):
    assert item.startswith('<strong>') and 7<=words(item)<=15,item
assert visible.count('class="tbl-wrap"')==10
assert sec.count('class="tbl-wrap"')==11
for table, (cols, rows) in zip(re.findall(r'<table class="comparison">([\s\S]*?)</table>',visible),[(3,4),(3,3),(3,2),(3,3),(3,4),(3,5),(3,3),(3,7),(2,3),(2,4)]):
    assert table.count('scope="col"')==cols and table.count('scope="row"')==rows
assert all(words(c)<=10 for c in re.findall(r'<t[hd](?:\s[^>]*)?>(.*?)</t[hd]>',sec,re.S))
assert visible.count('class="analogy"')==3
assert visible.count('class="golden-quote"')==1
for label,txt in re.findall(r'<div class="box memory">\s*<div class="box-label">(.*?)</div><p>(.*?)</p></div>',visible,re.S):
    assert words(label+' '+txt)<=30,(label,words(label+' '+txt))
assert sec.count('class="endh"')==6 and sec.count('class="examq-cat"')==5
for term in ('المازري','كل حادث يحتاج إلى محدث','واجب الوجود','ويليام رو','نينيان سمارت','دافيد هيوم','أغلوطة الفئة','بيان فساد السؤال لا يثبت بنفسه','شوبنهاور','أغلوطة التركيب','خمسة أوجه','سام هاريس','أوستن فرار','التصور','التعقل','إلحاد الفجوات','صدق الوحي'):
    assert term in visible,term
assert not re.search(r'(?:يرى|يقرر|يعرض|يذكر|يقول|ينقل|يناقش|يعترض) عامري',visible)
p=S/'reading_companions.json'
prev=json.loads(subprocess.check_output(['git','show',BASE+':src/reading_companions.json']))['companions']
curr=json.loads(p.read_text())['companions']
assert [x for x in prev if x['chapter']!=KEY]==[x for x in curr if x['chapter']!=KEY]
entries=[x for x in curr if x['chapter']==KEY]
assert [x['id'] for x in entries]==[x['id'] for x in prev if x['chapter']==KEY]
for e in entries:
    assert e['source']['author']=='سامي عامري'
    assert set(e['source']['printedPages'])<=set(range(9,14))|set(range(15,23))|set(range(27,31))|set(range(127,139))|set(range(180,186))
    assert all(e.get(k) for k in ('simple','why_here','remember','sourceDepthId'))
    assert body.count('id="'+e['sourceDepthId']+'"')==1
    anchor=re.search(r'<p id="'+e['id']+r'-p">(.*?)</p>\s*<details class="hikam-source-depth-inline"',body,re.S)
    assert anchor and html.unescape(re.sub(r'<[^>]+>','',anchor[1]))==e['passage'] and anchor[1].count(e['text'])==1,e['id']
class Words(HTMLParser):
    def __init__(self):
        super().__init__(); self.stack=[]; self.count=[0,0]
    def handle_starttag(self,t,a):
        if t not in {'br','hr','img','input'}:
            self.stack.append((t,bool(set(dict(a).get('class','').split())&set('box comparison tbl-wrap section-objective golden-quote analogy concept-rel hierarchy'.split()))))
    def handle_endtag(self,t):
        for i in reversed(range(len(self.stack))):
            if self.stack[i][0]==t:
                self.stack=self.stack[:i];break
    def handle_data(self,d):
        self.count[any(v for _,v in self.stack)]+=sum(any(c.isalnum() for c in w) for w in d.split())
w=Words();w.feed(visible)
assert 650<=w.count[0]<=850 and 850<=w.count[1]<=1150 and 1500<=sum(w.count)<=2000,w.count
print('PASS exact predecessor, source/role limits, roadmap, optional anchors, isolated chapter and records; visible prose/aids:',w.count)
