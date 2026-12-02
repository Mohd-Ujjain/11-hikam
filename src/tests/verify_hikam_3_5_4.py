#!/usr/bin/env python3
"""Scoped source-local and role-limit checks for 3.5.4."""
from pathlib import Path
from regression_text import author_credit_matches, exact_companion
from html import unescape
from html.parser import HTMLParser
import re,json,hashlib
S=Path(__file__).resolve().parents[1]
src=(S/'chapters/subtopic-3-5.html').read_text()
main=(S/'main.html').read_text()
css=(S/'philosophy_notes.css').read_text()
manifest=json.loads((S/'reading_companions.json').read_text())['companions']
key='ch3-5-4'
start=src.index('<section class="chapter rtl" id="'+key+'"')
level=0
for tag in re.finditer(r'</?section\b[^>]*>',src[start:]):
 level+=-1 if tag[0].startswith('</') else 1
 if level==0:
  sec=src[start:start+tag.end()]
  break
assert '--hue:128;' in sec.split('>',1)[0] and 'lang="ar"' in sec.split('>',1)[0]
assert '@page '+key in css and '@page rev'+key[2:] in css
assert author_credit_matches(sec, 'محمد محمد رضائي وحسين رهنمائي')
assert all(x in re.search(r'<div class="chapter-source"[^>]*>(.*?)</div>',sec,re.S)[1] for x in ('١٢٧–١٤٤','محمد فراس الحلباوي'))
assert 'href="#ch3-5-3"' in sec and 'href="#ch3-6-1"' in sec
assert sec.count('class="endh"')==6 and sec.count('class="examq-cat"')==5
body=sec.split('<div class="chapter-body">',1)[1].split('<nav class="chapter-endnav"',1)[0]
DEPTH=re.compile(r'<details class="hikam-source-depth-inline"[^>]*>[\s\S]*?</details>')
visible=DEPTH.sub('',body)
rev=sec.split('<div class="end-block">',1)[1]
def plain(s):return ' '.join(unescape(re.sub(r'<[^>]+>','',s)).split())
def words(s):return sum(any(c.isalnum() for c in x) for x in plain(s).split())
A=set('box checkpoint comparison tbl-wrap section-objective golden-quote hierarchy analogy concept-rel'.split())
V=set('area base br col embed hr img input link meta param source track wbr'.split())
class Count(HTMLParser):
 def __init__(self):super().__init__();self.stack=[];self.n=[0,0]
 def handle_starttag(self,t,attrs):
  if t not in V:self.stack.append((t,bool(A&set(dict(attrs).get('class','').split()))))
 def handle_endtag(self,t):
  for i in range(len(self.stack)-1,-1,-1):
   if self.stack[i][0]==t:del self.stack[i:];break
 def handle_data(self,x):self.n[any(v for _,v in self.stack)]+=sum(any(c.isalnum() for c in w) for w in x.split())
wc=Count();wc.feed(visible);a,b=wc.n
pre=(S/'archive/pre-source-analogy-restoration-2026-12-02/dossier-3.5.4.html').read_text()
pre_body=pre.split('<div class="chapter-body">',1)[1].split('<nav class="chapter-endnav"',1)[0]
prior=Count();prior.feed(DEPTH.sub('',pre_body))
# Pin the actual archived bilingual predecessor, not the earlier pre-gloss
# November 30 word snapshot. The current chapter's original caps stay intact.
pre_raw=(S/'archive/pre-source-analogy-restoration-2026-12-02/dossier-3.5.4.html').read_bytes()
assert hashlib.sha1(b'blob '+str(len(pre_raw)).encode()+b'\0'+pre_raw).hexdigest()=='895bd7b28d193a819eec37266a1f630d3e2e710a'
assert tuple(prior.n)==(859,972),prior.n
assert 650<=a<=850 and 850<=b<=1150 and 1500<=a+b<=2000
assert not re.search(r'class="(?:box tip|checkpoint|hierarchy)\b',visible)
assert visible.count('class="analogy"')==1 and 'مثال المصدر: نور الشمس والظل (ص ١٤١)' in visible
tables=re.findall(r'<table class="comparison">[\s\S]*?</table>',visible)
assert len(tables)==12
for table,rows in zip(tables,[3,3,4,2,2,3,5,3,3,3,3,3]):
 assert table.count('scope="col"')==3 and table.count('scope="row"')==rows
rt=re.findall(r'<table class="comparison">[\s\S]*?</table>',rev)
assert len(rt)==1 and rt[0].count('scope="col"')==3 and rt[0].count('scope="row"')==7
cells=re.findall(r'<t[dh]\b[^>]*>([\s\S]*?)</t[dh]>',sec)
assert len(cells)==171 and max(map(words,cells))<=10
caps={'concept':75,'definition':40,'memory':30,'mistake':35,'highyield':40}
found={k:[] for k in caps}
for kind,content in re.findall(r'<div class="box (concept|definition|memory|mistake|highyield)"><div class="box-label">[\s\S]*?</div>([\s\S]*?)</div>',visible):
 entries=re.findall(r'<p[^>]*>([\s\S]*?)</p>',content)
 assert entries and sum(map(words,entries))<=caps[kind],(kind,entries)
 if kind=='definition':assert 1<=len(entries)<=2 and max(map(words,entries))<=20
 found[kind].append(content)
assert {k:len(v) for k,v in found.items()}=={'concept':1,'definition':7,'memory':5,'mistake':3,'highyield':3}
assert 40<=words(found['concept'][0])<=75
assert visible.count('class="golden-quote"')==5
assert visible.count('class="section-objective"')==11
road=re.findall(r'<li>(.*?)</li>',sec.split('<div class="chapter-body">')[0],re.S)
assert len(road)==11 and all(7<=words(x)<=15 and '<strong>' in x for x in road)
blocks=list(DEPTH.finditer(body))
assert len(blocks)==11
assert body.count('class="hikam-source-depth-item"')==31
assert [int(x) for x in re.findall(r'data-depth-count="(\d+)"',body)]==[3,3,4,2,2,3,3,3,3,3,2]
for i,d in enumerate(blocks):
 author,work,lo,hi=('محمد محمد رضائي وحسين رهنمائي','إجابة ابن سينا عن مفارقة العناية الإلهية والشر في العالم',127,144)
 assert all(x.startswith(author+'، '+work+'، ') for x in re.findall(r'<p class="hikam-source-depth-citation">([^<]+)</p>',d[0]))
 assert ' open' not in d[0].split('>',1)[0] and re.search(r'</p>\s*$',body[:d.start()])
 for pg in re.findall(r'<p class="hikam-source-depth-citation">[^<]*ص ([^<]+)\.</p>',d[0]):
  assert all(lo<=int(n)<=hi for n in pg.split('–')),(pg,d[0])
ids=re.findall(r'<section class="hikam-source-depth-item" id="([^"]+)"',body)
assert len(set(ids))==31
cues=[x for x in manifest if x['chapter']==key]
assert [x['id'] for x in cues]==["h354-inaya","h354-adam","h354-arad","h354-madda","h354-jaza","h354-ikhtiyar"]
for i,c in enumerate(cues):
 author,work,lo,hi=('محمد محمد رضائي وحسين رهنمائي','إجابة ابن سينا عن مفارقة العناية الإلهية والشر في العالم، ترجمة محمد فراس الحلباوي، اعتقاد، العدد ٨',127,144)
 assert c['source']['author']==author and c['source']['work']==work
 assert c['source']['printedPages'] and all(lo<=n<=hi for n in c['source']['printedPages'])
 assert all(c.get(x) for x in ('simple','why_here','remember','sourceDepthId'))
 target=next(d for d in blocks if 'id="'+c['sourceDepthId']+'"' in d[0])
 preceding=re.search(r'<p(?:\s[^>]*)?>((?:(?!</p>)[\s\S])*)</p>\s*$',body[:target.start()])
 assert preceding and exact_companion(preceding[1], c),c['id']
definitions=re.findall(r'<div class="kd-term">([\s\S]*?)</div><div class="kd-def">([\s\S]*?)</div>',rev)
assert len(definitions)==11 and all(words(x+' '+y)<=20 for x,y in definitions)
mem=re.search(r'<ul class="memlist">([\s\S]*?)</ul>',rev)[1]
assert [plain(x) for x in re.findall(r'<li>(.*?)</li>',mem)]==[plain(x) for x in found['memory']]
archive=S/'archive/pre-redevelopment-2026-11-21/dossier-3.5.4-before-2026-11-30-study-aid-refinement.html'
data=archive.read_bytes()
assert hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()=='0ca604b86eea859f1143365d435bc38cbfc07d08'
print(f'PASS {key}: {a} prose + {b} aids = {a+b}; {len(cues)} linked Companions; 171 physical cells; 31 local source records; exact revision memories and predecessor')
