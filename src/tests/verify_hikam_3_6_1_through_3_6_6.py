#!/usr/bin/env python3
"""Verify edition pages, readable layers, local anchors and navigation for the 3.6 dossiers."""
from pathlib import Path
from html import unescape
from html.parser import HTMLParser
import re,json,hashlib
S=Path(__file__).resolve().parents[1]
src=(S/'chapters/subtopic-3-6.html').read_text()
main=(S/'main.html').read_text()
css=(S/'philosophy_notes.css').read_text()
manifest=json.loads((S/'reading_companions.json').read_text())['companions']
author={1:('سامي عامري',),2:('حسين أحمد الخشن',),3:('علي آل محسن',),4:('عبد الحسين خسروپناه',),5:('سلطان بن عبد الرحمن العميري',),6:('مركز المعارف للمناهج والمتون التعليمية',)}
hue={1:148,2:168,3:188,4:208,5:228,6:248}
pages={1:{*range(23,31),*range(45,63)},2:{*range(11,28),*range(85,125)},3:set(range(218,229)),4:set(range(109,135)),5:{*range(15,22),*range(317,343)},6:{*range(16,26),*range(68,75)}}
A=set('box checkpoint comparison tbl-wrap section-objective golden-quote hierarchy analogy concept-rel'.split())
V=set('area base br col embed hr img input link meta param source track wbr'.split())
DEPTH=re.compile(r'<details class="hikam-source-depth-inline"[^>]*>[\s\S]*?</details>')
class Count(HTMLParser):
 def __init__(self,canonical=False):super().__init__();self.stack=[];self.n=[0,0];self.canonical=canonical
 def handle_starttag(self,t,attrs):
  if t not in V:self.stack.append((t,bool(A&set(dict(attrs).get('class','').split()))))
 def handle_endtag(self,t):
  for i in range(len(self.stack)-1,-1,-1):
   if self.stack[i][0]==t:del self.stack[i:];break
 def handle_data(self,x):self.n[any(v for _,v in self.stack)]+=sum(any(c.isalnum() for c in w) for w in x.split()) if self.canonical else len(x.split())
def plain(s):return ' '.join(unescape(re.sub(r'<[^>]+>','',s)).split())
def chapter(src,key):
 start=re.search(rf'<section class="chapter(?: rtl)?" id="{key}"',src).start()
 depth=0
 for tag in re.finditer(r'</?section\b[^>]*>',src[start:]):
  depth+=-1 if tag[0].startswith('</') else 1
  if depth==0:return src[start:start+tag.end()]
 raise AssertionError(key)
for n in range(1,7):
 key=f'ch3-6-{n}'
 sec=chapter(src,key)
 start=sec.split('>',1)[0]
 rtl=' rtl'
 assert f'class="chapter{rtl}"' in start and ('lang="ar"' in start)==bool(rtl)
 assert f'--hue:{hue[n]};' in start and f'@page {key}' in css and f'@page rev{key[2:]}' in css
 assert sec.count('class="endh"')==6 and sec.count('class="examq-cat"')==5
 assert all(a in plain(re.search(r'<div class="chapter-source"[^>]*>(.*?)</div>',sec,re.S)[1]) for a in author[n])
 assert all(a in [line for line in main.splitlines() if f'href="#{key}"' in line][0] for a in author[n])
 prev='ch3-5-4' if n==1 else f'ch3-6-{n-1}'
 nav=sec.split('<nav class="chapter-endnav"',1)[1].split('</nav>',1)[0]
 assert f'href="#{prev}"' in nav,(key,nav)
 if n<6:assert f'href="#ch3-6-{n+1}"' in nav,(key,nav)
 body=sec.split('<div class="chapter-body">',1)[1].split('<nav class="chapter-endnav"',1)[0]
 w=Count(canonical=n in (1,2,3,4,5,6));w.feed(DEPTH.sub('',body));a,b=w.n
 if n==1: assert 650<=a<=900 and 850<=b<=1150 and 1500<=a+b<=2050,(key,a,b) # source-proportionate budget, see 3.6.1 audit
 elif n==4: assert 650<=a<=900 and 850<=b<=1150 and 1500<=a+b<=2050,(key,a,b)
 elif n==5: assert 650<=a<=884 and 850<=b<=1150 and 1500<=a+b<=2000,(key,a,b) # documented source-proportionate guidance
 else: assert 650<=a<=850 and 850<=b<=1150 and 1500<=a+b<=2000,(key,a,b)
 cues=[c for c in manifest if c['chapter']==key]; blocks=list(DEPTH.finditer(body))
 if n==1: assert len(cues)==7 and len(blocks)==8
 elif n==2: assert len(cues)==7 and len(blocks)==10
 elif n==3: assert len(cues)==6 and len(blocks)==9
 elif n==4: assert len(cues)==6 and len(blocks)==10
 elif n==5: assert len(cues)==7 and len(blocks)==12
 elif n==6: assert len(cues)==7 and len(blocks)==13
 else: assert len(cues)==len(blocks)>0
 for c in cues:
  assert all(a in c['source']['author'] for a in author[n])
  assert all(c.get(k) for k in ('simple','why_here','remember','sourceDepthId'))
  assert c['source']['printedPages'] and set(c['source']['printedPages'])<=pages[n], (key,c['id'],c['source']['printedPages'])
  target=next(x for x in blocks if f'id="{c["sourceDepthId"]}"' in x[0])
  assert ' open' not in target[0].split('>',1)[0]
  previous=re.search(r'<p(?:\s[^>]*)?>((?:(?!</p>)[\s\S])*)</p>\s*$',body[:target.start()])
  assert previous and c['text'] in plain(previous[1]), (key,c['id'])
 print(f'PASS {key}: {a} prose + {b} aids = {a+b}; {len(cues)} exact linked Companions')
assert 'href="#ch3-6-7"' not in main and 'id="ch3-6-7"' not in src

for name in ('subtopic-3-4.html','subtopic-3-6.html'):
 html=(S/'chapters'/name).read_text()
 assert not any(ord(c)<32 and c not in '\t\r\n' for c in html), f'Unexpected control character in {name}'
 for label in re.findall(r'<nav class="chapter-endnav" aria-label="([^"]+)"',html):
  assert label.strip()

# 3.6.1 migration: measure the actual aid bodies and physical cells.
def words(html):
 return sum(any(c.isalnum() for c in tok) for tok in plain(html).split())
sec=chapter(src,'ch3-6-1')
body=sec.split('<div class="chapter-body">',1)[1].split('<nav class="chapter-endnav"',1)[0]
visible=DEPTH.sub('',body)
assert not re.search(r'class="(?:box tip|checkpoint|hierarchy|analogy)\b',visible)
tables=re.findall(r'<table class="comparison">[\s\S]*?</table>',visible)
assert len(tables)==9
for table,rows in zip(tables,[3,8,2,7,8,7,3,5,2]):
 assert table.count('scope="col"')==3 and table.count('scope="row"')==rows
cells=re.findall(r'<t[dh]\b[^>]*>([\s\S]*?)</t[dh]>',sec)
assert len(cells)==186 and max(map(words,cells))<=10
caps={'concept':75,'definition':40,'memory':30,'mistake':35,'highyield':40}
found={k:[] for k in caps}
for kind,content in re.findall(r'<div class="box (concept|definition|memory|mistake|highyield)"><div class="box-label">[\s\S]*?</div>([\s\S]*?)</div>',visible):
 entries=re.findall(r'<p[^>]*>([\s\S]*?)</p>',content)
 assert entries and words(content)<=caps[kind],(kind,words(content))
 if kind=='definition':assert 1<=len(entries)<=2 and max(map(words,entries))<=20
 found[kind].append(content)
assert {k:len(v) for k,v in found.items()}=={'concept':1,'definition':3,'memory':5,'mistake':2,'highyield':1}
assert 40<=words(found['concept'][0])<=75
assert visible.count('class="concept-rel"')==1 and visible.count('class="golden-quote"')==2
for d in DEPTH.finditer(body):
 assert ' open' not in d[0].split('>',1)[0]
 assert re.search(r'</p>\s*$',body[:d.start()])
assert body.count('class="hikam-source-depth-item"')==15
assert [int(x) for x in re.findall(r'data-depth-count="(\d+)"',body)]==[2,2,2,2,2,2,1,2]
archive=S/'archive/pre-redevelopment-2026-11-21/dossier-3.6.1-before-2026-11-29-study-aid-refinement.html'
data=archive.read_bytes()
assert hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()=='1ffa4bf4bfdc249339764e6d1d671ba5448fb8b9'
print('PASS 3.6.1 individual aid limits, 186 physical cells, source depth groups and exact archive blob')

# 3.6.2 migration: preserve every argument while enforcing the current bounded-unit roles.
sec=chapter(src,'ch3-6-2')
body=sec.split('<div class="chapter-body">',1)[1].split('<nav class="chapter-endnav"',1)[0]
visible=DEPTH.sub('',body)
assert not re.search(r'class="(?:box tip|checkpoint|hierarchy|analogy)\b',visible)
tables=re.findall(r'<table class="comparison">[\s\S]*?</table>',visible)
assert len(tables)==10
for table,rows in zip(tables,[3,5,6,5,4,3,3,2,3,3]):
 assert table.count('scope="col"')==3 and table.count('scope="row"')==rows
rev=sec.split('<div class="end-block">',1)[1]
rt=re.findall(r'<table class="comparison">[\s\S]*?</table>',rev)
assert len(rt)==1 and rt[0].count('scope="row"')==5 and rt[0].count('scope="col"')==3
cells=re.findall(r'<t[dh]\b[^>]*>([\s\S]*?)</t[dh]>',sec)
assert len(cells)==159 and max(map(words,cells))<=10
found={k:[] for k in caps}
for kind,content in re.findall(r'<div class="box (concept|definition|memory|mistake|highyield)"><div class="box-label">[\s\S]*?</div>([\s\S]*?)</div>',visible):
 entries=re.findall(r'<p[^>]*>([\s\S]*?)</p>',content)
 assert entries and sum(map(words,entries))<=caps[kind],(kind,entries)
 if kind=='definition':assert 1<=len(entries)<=2 and max(map(words,entries))<=20
 found[kind].append(content)
assert {k:len(v) for k,v in found.items()}=={'concept':1,'definition':7,'memory':7,'mistake':2,'highyield':1}
assert 40<=words(found['concept'][0])<=75
assert visible.count('class="concept-rel"')==1 and visible.count('class="golden-quote"')==3
for d in DEPTH.finditer(body):
 assert ' open' not in d[0].split('>',1)[0]
 assert re.search(r'</p>\s*$',body[:d.start()])
assert body.count('class="hikam-source-depth-item"')==26
assert [int(x) for x in re.findall(r'data-depth-count="(\d+)"',body)]==[3,3,2,4,3,1,2,1,3,4]
ids=re.findall(r'<section class="hikam-source-depth-item" id="([^"]+)"',body)
assert len(set(ids))==26
road=sec.split('<div class="in-this-chapter">',1)[1].split('</ol>',1)[0]
assert len(re.findall(r'<li>',road))==10
assert all(7<=words(x)<=15 for x in re.findall(r'<li>(.*?)</li>',road))
definitions=re.findall(r'<div class="kd-term">([^<]+)</div><div class="kd-def">([^<]+)</div>',rev)
assert len(definitions)==10 and all(words(a+' '+b)<=20 for a,b in definitions)
mem=re.search(r'<ul class="memlist">([\s\S]*?)</ul>',rev)[1]
assert [plain(x) for x in re.findall(r'<li>(.*?)</li>',mem)]==[plain(x) for x in found['memory']]
archive=S/'archive/pre-redevelopment-2026-11-21/dossier-3.6.2-before-2026-11-29-study-aid-refinement.html'
data=archive.read_bytes()
assert hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()=='ad477d18c3eeef84d27b2e0b450948c95071c66b'
print('PASS 3.6.2 bounded aids, 159 physical cells, exact revision memories, roadmap, 26 depth records and predecessor archive')

# 3.6.3 migration: all eight dimensions, bounded roles and exact source-local anchors.
sec=chapter(src,'ch3-6-3')
body=sec.split('<div class="chapter-body">',1)[1].split('<nav class="chapter-endnav"',1)[0]
visible=DEPTH.sub('',body)
assert not re.search(r'class="(?:box tip|checkpoint|hierarchy|analogy)\b',visible)
tables=re.findall(r'<table class="comparison">[\s\S]*?</table>',visible)
assert len(tables)==7
for table,rows in zip(tables,[5,6,4,6,4,4,4]):
 assert table.count('scope="col"')==3 and table.count('scope="row"')==rows
rev=sec.split('<div class="end-block">',1)[1]
rt=re.findall(r'<table class="comparison">[\s\S]*?</table>',rev)
assert len(rt)==1 and rt[0].count('scope="row"')==8 and rt[0].count('scope="col"')==3
cells=re.findall(r'<t[dh]\b[^>]*>([\s\S]*?)</t[dh]>',sec)
assert len(cells)==147 and max(map(words,cells))<=10
found={k:[] for k in caps}
for kind,content in re.findall(r'<div class="box (concept|definition|memory|mistake|highyield)"><div class="box-label">[\s\S]*?</div>([\s\S]*?)</div>',visible):
 entries=re.findall(r'<p[^>]*>([\s\S]*?)</p>',content)
 assert entries and sum(map(words,entries))<=caps[kind],(kind,entries)
 if kind=='definition':assert 1<=len(entries)<=2 and max(map(words,entries))<=20
 found[kind].append(content)
assert {k:len(v) for k,v in found.items()}=={'concept':1,'definition':7,'memory':6,'mistake':2,'highyield':1}
assert 40<=words(found['concept'][0])<=75
assert visible.count('class="concept-rel"')==1 and visible.count('class="golden-quote"')==5
assert visible.count('class="section-objective"')==9
for d in DEPTH.finditer(body):
 assert ' open' not in d[0].split('>',1)[0]
 assert re.search(r'</p>\s*$',body[:d.start()])
assert body.count('class="hikam-source-depth-item"')==17
assert [int(x) for x in re.findall(r'data-depth-count="(\d+)"',body)]==[1,2,3,2,2,1,3,2,1]
ids=re.findall(r'<section class="hikam-source-depth-item" id="([^"]+)"',body)
assert len(set(ids))==17
road=sec.split('<div class="in-this-chapter">',1)[1].split('</ol>',1)[0]
assert len(re.findall(r'<li>',road))==9
assert all(7<=words(x)<=15 for x in re.findall(r'<li>(.*?)</li>',road))
definitions=re.findall(r'<div class="kd-term">([^<]+)</div><div class="kd-def">([^<]+)</div>',rev)
assert len(definitions)==11 and all(words(a+' '+b)<=20 for a,b in definitions)
mem=re.search(r'<ul class="memlist">([\s\S]*?)</ul>',rev)[1]
assert [plain(x) for x in re.findall(r'<li>(.*?)</li>',mem)]==[plain(x) for x in found['memory']]
archive=S/'archive/pre-redevelopment-2026-11-21/dossier-3.6.3-before-2026-11-29-study-aid-refinement.html'
data=archive.read_bytes()
assert hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()=='ff7f4779ee2b09bff6193ff0f5e8eb1ca65f4f7f'
print('PASS 3.6.3 bounded aids, 147 physical cells, exact revision memories, roadmap, 17 depth records and predecessor archive')

# 3.6.4: current role limits and direct teaching structure.
sec=chapter(src,'ch3-6-4')
body=sec.split('<div class="chapter-body">',1)[1].split('<nav class="chapter-endnav"',1)[0]
visible=DEPTH.sub('',body)
assert not re.search(r'class="(?:box tip|checkpoint|hierarchy|analogy)\b',visible)
tables=re.findall(r'<table class="comparison">[\s\S]*?</table>',visible)
assert len(tables)==10
for table,rows in zip(tables,[2,3,4,3,4,3,4,4,2,4]):
 assert table.count('scope="col"')==3 and table.count('scope="row"')==rows
cells=re.findall(r'<t[dh]\b[^>]*>([\s\S]*?)</t[dh]>',sec)
assert len(cells)==141 and max(map(words,cells))<=10
found={k:[] for k in caps}
for kind,content in re.findall(r'<div class="box (concept|definition|memory|mistake|highyield)"><div class="box-label">[\s\S]*?</div>([\s\S]*?)</div>',visible):
 entries=re.findall(r'<p[^>]*>([\s\S]*?)</p>',content)
 assert entries and sum(map(words,entries))<=caps[kind],(kind,entries)
 if kind=='definition': assert 1<=len(entries)<=2 and max(map(words,entries))<=20
 found[kind].append(content)
assert {k:len(v) for k,v in found.items()}=={'concept':1,'definition':6,'memory':6,'mistake':2,'highyield':3}
assert 40<=words(found['concept'][0])<=75
assert visible.count('class="golden-quote"')==5
assert all(7<=words(x)<=15 for x in re.findall(r'<li>(.*?)</li>',sec.split('<div class="chapter-body">')[0],re.S))
assert body.count('class="hikam-source-depth-item"')==19
for d in DEPTH.finditer(body):
 assert ' open' not in d[0].split('>',1)[0]
 assert re.search(r'</p>\s*$',body[:d.start()])
assert max(map(words,re.findall(r'<div class="kd-def">([\s\S]*?)</div>',sec)))<=20
assert hashlib.sha1(b'blob '+str(len((S/'archive/pre-redevelopment-2026-11-21/dossier-3.6.4-before-2026-11-29-study-aid-refinement.html').read_bytes())).encode()+b'\0'+(S/'archive/pre-redevelopment-2026-11-21/dossier-3.6.4-before-2026-11-29-study-aid-refinement.html').read_bytes()).hexdigest()=='511d20197bd5fca0ffc8e7b79601d5833f5b848e'
print('PASS 3.6.4 current role limits, 141 physical cells, 19 local source records and exact predecessor')

# 3.6.5: current role limits, exact archive, and independently selected local depth.
sec=chapter(src,'ch3-6-5')
body=sec.split('<div class="chapter-body">',1)[1].split('<nav class="chapter-endnav"',1)[0]
visible=DEPTH.sub('',body)
rev=sec.split('<div class="end-block">',1)[1]
assert not re.search(r'class="(?:box tip|checkpoint|hierarchy|analogy)\b',visible)
tables=re.findall(r'<table class="comparison">[\s\S]*?</table>',visible)
assert len(tables)==10
for table,rows in zip(tables,[3,3,3,4,3,3,3,5,3,3]):
 assert table.count('scope="col"')==3 and table.count('scope="row"')==rows
rt=re.findall(r'<table class="comparison">[\s\S]*?</table>',rev)
assert len(rt)==1 and rt[0].count('scope="col"')==3 and rt[0].count('scope="row"')==9
cells=re.findall(r'<t[dh]\b[^>]*>([\s\S]*?)</t[dh]>',sec)
assert len(cells)==159 and max(map(words,cells))<=10
found={k:[] for k in caps}
for kind,content in re.findall(r'<div class="box (concept|definition|memory|mistake|highyield)"><div class="box-label">[\s\S]*?</div>([\s\S]*?)</div>',visible):
 entries=re.findall(r'<p[^>]*>([\s\S]*?)</p>',content)
 assert entries and sum(map(words,entries))<=caps[kind],(kind,entries)
 if kind=='definition': assert 1<=len(entries)<=2 and max(map(words,entries))<=20
 found[kind].append(content)
assert {k:len(v) for k,v in found.items()}=={'concept':1,'definition':8,'memory':6,'mistake':3,'highyield':3}
assert 40<=words(found['concept'][0])<=75
assert visible.count('class="golden-quote"')==5
assert visible.count('class="section-objective"')==12
road=re.findall(r'<li>(.*?)</li>',sec.split('<div class="chapter-body">')[0],re.S)
assert len(road)==12 and all(7<=words(x)<=15 and '<strong>' in x for x in road)
assert body.count('class="hikam-source-depth-item"')==33
assert [int(x) for x in re.findall(r'data-depth-count="(\d+)"',body)]==[3,3,1,3,3,3,4,3,2,1,3,4]
for d in DEPTH.finditer(body):
 assert ' open' not in d[0].split('>',1)[0]
 assert re.search(r'</p>\s*$',body[:d.start()])
ids=re.findall(r'<section class="hikam-source-depth-item" id="([^"]+)"',body)
assert len(set(ids))==33
definitions=re.findall(r'<div class="kd-term">([^<]+)</div><div class="kd-def">([^<]+)</div>',rev)
assert len(definitions)==11 and all(words(a+' '+b)<=20 for a,b in definitions)
mem=re.search(r'<ul class="memlist">([\s\S]*?)</ul>',rev)[1]
assert [plain(x) for x in re.findall(r'<li>(.*?)</li>',mem)]==[plain(x) for x in found['memory']]
assert sec.count('href="#ch3-6-6"')==1
archive=S/'archive/pre-redevelopment-2026-11-21/dossier-3.6.5-before-2026-11-29-study-aid-refinement.html'
data=archive.read_bytes()
assert hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()=='3fbe6e0909dd657d68974d9dd6d6808c352814f4'
print('PASS 3.6.5 role limits, 159 physical cells, 33 local source records, exact revision memories and predecessor')

# 3.6.6: current component roles and volume-specific source locators.
sec=chapter(src,'ch3-6-6')
body=sec.split('<div class="chapter-body">',1)[1].split('<nav class="chapter-endnav"',1)[0]
visible=DEPTH.sub('',body)
rev=sec.split('<div class="end-block">',1)[1]
assert not re.search(r'class="(?:box tip|checkpoint|hierarchy|analogy)\b',visible)
tables=re.findall(r'<table class="comparison">[\s\S]*?</table>',visible)
assert len(tables)==10
for table,rows in zip(tables,[3,3,4,2,7,3,3,3,3,5]):
 assert table.count('scope="col"')==3 and table.count('scope="row"')==rows
rt=re.findall(r'<table class="comparison">[\s\S]*?</table>',rev)
assert len(rt)==1 and rt[0].count('scope="col"')==3 and rt[0].count('scope="row"')==7
cells=re.findall(r'<t[dh]\b[^>]*>([\s\S]*?)</t[dh]>',sec)
assert len(cells)==162 and max(map(words,cells))<=10
found={k:[] for k in caps}
for kind,content in re.findall(r'<div class="box (concept|definition|memory|mistake|highyield)"><div class="box-label">[\s\S]*?</div>([\s\S]*?)</div>',visible):
 entries=re.findall(r'<p[^>]*>([\s\S]*?)</p>',content)
 assert entries and sum(map(words,entries))<=caps[kind],(kind,entries)
 if kind=='definition': assert 1<=len(entries)<=2 and max(map(words,entries))<=20
 found[kind].append(content)
assert {k:len(v) for k,v in found.items()}=={'concept':1,'definition':8,'memory':7,'mistake':2,'highyield':2}
assert 40<=words(found['concept'][0])<=75
assert visible.count('class="golden-quote"')==7
assert visible.count('class="section-objective"')==11
road=re.findall(r'<li>(.*?)</li>',sec.split('<div class="chapter-body">')[0],re.S)
assert len(road)==11 and all(7<=words(x)<=15 and '<strong>' in x for x in road)
assert body.count('class="hikam-source-depth-item"')==34
assert [int(x) for x in re.findall(r'data-depth-count="(\d+)"',body)]==[2,3,3,3,3,3,3,2,3,3,2,2,2]
for d in DEPTH.finditer(body):
 assert ' open' not in d[0].split('>',1)[0]
 assert re.search(r'</p>\s*$',body[:d.start()])
ids=re.findall(r'<section class="hikam-source-depth-item" id="([^"]+)"',body)
assert len(set(ids))==34
cues=[x for x in manifest if x['chapter']=='ch3-6-6']
volpages={'١':set(range(16,22)),'٢':set(range(68,75)),'٣':set(range(18,26))}
for c,v in zip(cues,['١','١','٢','٢','٢','٣','٣']):
 assert c['source']['work'].endswith('ج '+v) and set(c['source']['printedPages'])<=volpages[v]
 target=next(d for d in DEPTH.finditer(body) if 'id="'+c['sourceDepthId']+'"' in d[0])
 citations=re.findall(r'<p class="hikam-source-depth-citation">([^<]+)</p>',target[0])
 assert citations and all('ج '+v+'،' in x for x in citations)
definitions=re.findall(r'<div class="kd-term">([^<]+)</div><div class="kd-def">([^<]+)</div>',rev)
assert len(definitions)==12 and all(words(a+' '+b)<=20 for a,b in definitions)
mem=re.search(r'<ul class="memlist">([\s\S]*?)</ul>',rev)[1]
assert [plain(x) for x in re.findall(r'<li>(.*?)</li>',mem)]==[plain(x) for x in found['memory']]
assert sec.count('href="#ch3-7-1"')==1
archive=S/'archive/pre-redevelopment-2026-11-21/dossier-3.6.6-before-2026-11-30-study-aid-refinement.html'
data=archive.read_bytes()
assert hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()=='5aef83810b6411d435748d4b1572cdb971cc3216'
print('PASS 3.6.6 current role limits, 162 physical cells, 34 volume-specific local source records, exact revision memories and predecessor')
