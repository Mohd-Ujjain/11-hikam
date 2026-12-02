#!/usr/bin/env python3
"""Source-local and role-limit checks for the rebuilt 3.4.3."""
from pathlib import Path
from html import unescape
import re,json
S=Path(__file__).resolve().parents[1]
src=(S/'chapters/subtopic-3-4.html').read_text()
sec=src.split('<section class="chapter rtl" id="ch3-4-3"',1)[1].split('<!-- CHAPTER 3.4.4 -->',1)[0]
body=sec.split('<div class="chapter-body">',1)[1].split('<nav class="chapter-endnav"',1)[0]
rev=sec.split('<div class="end-block">',1)[1]
depth=re.compile(r'<details class="hikam-source-depth-inline"[^>]*>[\s\S]*?</details>')
visible=depth.sub('',body)
def plain(s):return ' '.join(unescape(re.sub(r'<[^>]+>',' ',s)).split())
def words(s):return sum(any(c.isalnum() for c in w) for w in plain(s).split())
assert not re.search(r'class="(?:box tip|checkpoint)\b',visible)
assert sec.count('class="endh"')==6 and sec.count('class="examq-cat"')==5
assert visible.count('class="section-objective"')==8
assert visible.count('class="golden-quote"')==4
assert visible.count('class="analogy"')==2 and visible.count('مثال للتقريب —')==1
assert visible.count("تصوير المصدر: حروف الشفرة وتآزر التغيّرات (ص ٢٨٧)")==1
# The compiler's existing EL10 remains bounded; source illustrations are a distinct role.
for item in re.findall(r'<div class="box-label">مثال للتقريب —[^<]*</div><p>([\s\S]*?)</p></div></div>',visible):assert 20<=words(item)<=30
caps={'concept':75,'definition':40,'memory':30,'mistake':35,'highyield':40}
found={k:[] for k in caps}
for k,c in re.findall(r'<div class="box (concept|definition|memory|mistake|highyield)"><div class="box-label">[\s\S]*?</div>([\s\S]*?)</div>',visible):
 entries=re.findall(r'<p[^>]*>([\s\S]*?)</p>',c)
 assert entries and sum(map(words,entries))<=caps[k],(k,entries)
 if k=='definition':assert 1<=len(entries)<=2 and max(map(words,entries))<=20
 found[k].append(c)
assert {k:len(v) for k,v in found.items()}=={"concept":1,"definition":5,"memory":3,"mistake":2,"highyield":0}
assert 40<=words(found['concept'][0])<=75
tables=re.findall(r'<table class="comparison">[\s\S]*?</table>',visible)
assert len(tables)==10
for t,(cols,rows) in zip(tables,[[3,3],[3,2],[3,5],[3,4],[3,5],[3,3],[3,6],[3,4],[3,5],[3,5]]):
 assert t.count('scope="col"')==cols and t.count('scope="row"')==rows
cells=re.findall(r'<t[dh]\b[^>]*>([\s\S]*?)</t[dh]>',sec)
assert max(map(words,cells))<=10
assert len(cells)==156
road=re.findall(r'<li>(.*?)</li>',sec.split('<div class="chapter-body">')[0],re.S)
assert len(road)==8 and all(7<=words(x)<=15 and '<strong>' in x for x in road)
blocks=list(depth.finditer(body))
assert [int(x) for x in re.findall(r'data-depth-count="(\d+)"',body)]==[5,5,5,4,5,7,5,4,3]
assert body.count('class="hikam-source-depth-item"')==43
ids=re.findall(r'<section class="hikam-source-depth-item" id="([^"]+)"',body)
assert len(ids)==len(set(ids))
for d in blocks:
 assert ' open' not in d[0].split('>',1)[0] and re.search(r'</p>\s*$',body[:d.start()])
 assert d[0].count('class="hikam-source-depth-citation"')==int(re.search(r'data-depth-count="(\d+)"',d[0])[1])
cues=[x for x in json.loads((S/'reading_companions.json').read_text())['companions'] if x['chapter']=='ch3-4-3']
assert [x['id'] for x in cues]==["h343-cell","h343-gradual","h343-times","h343-list","h343-lemur","h343-accounts"]
for c in cues:
 assert all(c.get(k) for k in ('simple','why_here','remember','sourceDepthId'))
 assert not re.search(r'المؤلف|آل محسن|بحسب النص', ' '.join(c[k] for k in ('title','simple','why_here','remember','explanation','added_value')))
 target=next(d for d in blocks if 'id="'+c['sourceDepthId']+'"' in d[0])
 preceding=re.search(r'<p(?:\s[^>]*)?>((?:(?!</p>)[\s\S])*)</p>\s*$',body[:target.start()])
 # Inline markup is not a text separator; preserve exact punctuation after bdi.
 anchor=' '.join(unescape(re.sub(r'<[^>]+>','',preceding[1])).split()) if preceding else ''
 assert preceding and c['text'] in anchor and c['passage']==anchor,c['id']
definitions=re.findall(r'<div class="kd-term">([^<]+)</div><div class="kd-def">([^<]+)</div>',rev)
assert len(definitions)==10 and all(words(x+' '+y)<=20 for x,y in definitions)
mem=re.search(r'<ul class="memlist">([\s\S]*?)</ul>',rev)[1]
# The revision copy reproduces the underlying Arabic cue, not its optional
# bilingual glosses. Keep the substantive text equality exact.
def cue_text(s):
 return plain(re.sub(r'<bdi lang="en"[^>]*>[\s\S]*?</bdi>','',s))
assert [cue_text(re.sub(r'^<b>.*?</b>\s*','',x)) for x in re.findall(r'<li>(.*?)</li>',mem)]==[cue_text(x) for x in found['memory']]
assert all(x.casefold() in plain(visible).casefold() for x in ('لا تستلزم نظرية داروين نفي الخالق','عصر ما بعد الخلية','التغيرات الطفيفة المتعاقبة النافعة','إن ثبت','٢٠–٢٥ مليون سنة','٥–١٠ ملايين سنة','٤ لكل ١٠٠٬٠٠٠','٦٥ مليون سنة','٨٠٠ جيل','مع بقاء الشك','خشية هياج الرأي العام','ثلاثة أيام','فإن صح ذلك'))
print(f'PASS 3.4.3: {len(tables)} semantic tables; {len(cells)} bounded cells; {len(cues)} exact cues; {len(ids)} local Source Depth records; role limits and revision')
