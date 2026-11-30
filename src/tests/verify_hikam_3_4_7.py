#!/usr/bin/env python3
"""Source-local and role-limit checks for the rebuilt 3.4.7."""
from pathlib import Path
from html import unescape
import re,json
S=Path(__file__).resolve().parents[1]
src=(S/'chapters/subtopic-3-4.html').read_text()
sec=src.split('<section class="chapter" id="ch3-4-7"',1)[1].split('<!-- CHAPTER 3.4.8 -->',1)[0]
body=sec.split('<div class="chapter-body">',1)[1].split('<nav class="chapter-endnav"',1)[0]
rev=sec.split('<div class="end-block">',1)[1]
depth=re.compile(r'<details class="hikam-source-depth-inline"[^>]*>[\s\S]*?</details>')
visible=depth.sub('',body)
def plain(s):return ' '.join(unescape(re.sub(r'<[^>]+>',' ',s)).split())
def words(s):return sum(any(c.isalnum() for c in w) for w in plain(s).split())
assert not re.search(r'class="(?:box tip|checkpoint)\b',visible)
assert sec.count('class="endh"')==6 and sec.count('class="examq-cat"')==5
assert visible.count('class="section-objective"')==9
assert visible.count('class="golden-quote"')==2
assert visible.count('class="analogy"')==4 and visible.count('Source analogy —')==4
caps={'concept':75,'definition':40,'memory':30,'mistake':35,'highyield':40}
found={k:[] for k in caps}
for k,c in re.findall(r'<div class="box (concept|definition|memory|mistake|highyield)"><div class="box-label">[\s\S]*?</div>([\s\S]*?)</div>',visible):
 entries=re.findall(r'<p[^>]*>([\s\S]*?)</p>',c)
 assert entries and sum(map(words,entries))<=caps[k],(k,entries)
 if k=='definition':assert 1<=len(entries)<=2 and max(map(words,entries))<=20
 found[k].append(c)
assert {k:len(v) for k,v in found.items()}=={"concept":1,"definition":6,"memory":3,"mistake":2,"highyield":1}
assert 40<=words(found['concept'][0])<=75
tables=re.findall(r'<table class="comparison">[\s\S]*?</table>',visible)
assert len(tables)==9
for t,(cols,rows) in zip(tables,[[3,4],[3,3],[3,3],[3,4],[3,4],[3,4],[3,3],[3,3],[3,3]]):
 assert t.count('scope="col"')==cols and t.count('scope="row"')==rows
cells=re.findall(r'<t[dh]\b[^>]*>([\s\S]*?)</t[dh]>',sec)
assert max(map(words,cells))<=10
road=re.findall(r'<li>(.*?)</li>',sec.split('<div class="chapter-body">')[0],re.S)
assert len(road)==9 and all(7<=words(x)<=15 and '<strong>' in x for x in road)
blocks=list(depth.finditer(body))
assert [int(x) for x in re.findall(r'data-depth-count="(\d+)"',body)]==[5,4,4,5,4,6,3,4,5,6]
assert body.count('class="hikam-source-depth-item"')==46
ids=re.findall(r'<section class="hikam-source-depth-item" id="([^"]+)"',body)
assert len(ids)==len(set(ids))
for d in blocks:
 assert ' open' not in d[0].split('>',1)[0] and re.search(r'</p>\s*$',body[:d.start()])
 assert d[0].count('class="hikam-source-depth-citation"')==int(re.search(r'data-depth-count="(\d+)"',d[0])[1])
cues=[x for x in json.loads((S/'reading_companions.json').read_text())['companions'] if x['chapter']=='ch3-4-7']
assert [x['id'] for x in cues]==["h347-assembly","h347-routes","h347-chronometer","h347-otheruses","h347-positive","h347-similarity"]
for c in cues:
 assert all(c.get(k) for k in ('simple','why_here','remember','sourceDepthId'))
 target=next(d for d in blocks if 'id="'+c['sourceDepthId']+'"' in d[0])
 preceding=re.search(r'<p(?:\s[^>]*)?>((?:(?!</p>)[\s\S])*)</p>\s*$',body[:target.start()])
 assert preceding and c['text'] in plain(preceding[1]) and c['passage']==plain(preceding[1])
definitions=re.findall(r'<div class="kd-term">([^<]+)</div><div class="kd-def">([^<]+)</div>',rev)
assert len(definitions)==10 and all(words(x+' '+y)<=20 for x,y in definitions)
mem=re.search(r'<ul class="memlist">([\s\S]*?)</ul>',rev)[1]
assert [plain(x) for x in re.findall(r'<li>(.*?)</li>',mem)]==[plain(x) for x in found['memory']]
assert all(x in plain(visible) for x in ('the assembly of cilia and flagella','It does not automatically exclude indirect routes','breaking a marine chronometer','separate roles for tubulin and dynein','their purposeful arrangement supplies positive evidence','similarity to a type III secretion system','ends mid-question'))
print(f'PASS 3.4.7: {len(tables)} semantic tables; {len(cells)} bounded cells; {len(cues)} exact cues; {len(ids)} local Source Depth records; role limits and revision')
