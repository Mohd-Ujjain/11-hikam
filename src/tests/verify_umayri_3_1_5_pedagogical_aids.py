#!/usr/bin/env python3
"""Regression: Umayri 3.1.5 source-specific semantic study aids and prior archive."""
from html.parser import HTMLParser
from pathlib import Path
import hashlib
import re

ROOT = Path(__file__).resolve().parents[1]
raw = (ROOT / "chapters/subtopic-3-1.html").read_text(encoding="utf-8")
start = raw.index('<section class="chapter rtl" id="ch3-1-5" lang="ar" style="--hue:308;">')
chapter = raw[start:raw.index("\n</section>", start) + len("\n</section>")]
archive = ROOT / "archive/pre-redevelopment-2026-11-21/dossier-3.1.5-before-2026-11-28-source-redevelopment.html"
original = archive.read_bytes()
blob = hashlib.sha1(b"blob " + str(len(original)).encode() + b"\0" + original).hexdigest()
assert blob == "654d736715575ab88301f67d7e2f899dbaef2395", blob
assert original.decode().count('class="endh"') == 6
assert original.decode().count('class="comparison"') == 7

class Aids(HTMLParser):
    def __init__(self):
        super().__init__()
        self.stack = []
        self.words = [0, 0]
    def handle_starttag(self, tag, attrs):
        if tag not in {"br", "hr", "img", "input", "meta", "link"}:
            cls = set(dict(attrs).get("class", "").split())
            self.stack.append((tag, bool(cls & {"box","checkpoint","comparison","tbl-wrap","section-objective","golden-quote","hierarchy","analogy","concept-rel"})))
    def handle_endtag(self, tag):
        for i in range(len(self.stack)-1, -1, -1):
            if self.stack[i][0] == tag:
                del self.stack[i:]
                break
    def handle_data(self, value):
        self.words[int(any(aid for _, aid in self.stack))] += len(value.split())

body = chapter.split('<div class="chapter-body">',1)[1].split('<nav class="chapter-endnav"',1)[0]
body = re.sub(r'<details class="hikam-source-depth-inline"[\s\S]*?</details>', '', body)
aids = Aids()
aids.feed(body)
assert aids.words[0] > 0, aids.words  # Report planning density separately from hard per-unit caps
assert aids.words[1] > 0, aids.words
print('Legacy whitespace density:', aids.words)
assert chapter.count('class="endh"') == 6
assert chapter.count('class="examq-cat"') == 5
assert chapter.count('class="hikam-source-depth-inline"') == 6
assert chapter.count('class="hierarchy"') == 3
assert chapter.count('class="comparison"') == 5
assert chapter.count('class="concept-rel"') >= 1
assert all(bad not in chapter for bad in ('class="hier-row"', 'class="hier-title"', 'class="hier-node"'))
for phrase in ('المعلومات', 'المسوغ الترابطي', 'فرويد', 'الخوف', 'الجهل', 'الطوطم', 'التطور البيولوجي', 'أمل في النجاة', 'أوائل أتباعها', 'الإله الأعظم'):
    assert phrase in body, phrase
for caption in ('دلالة الشواهد على أديان ما قبل التاريخ', 'وجوه النقد الخاصة بالخوف والجهل بعد الاعتراضات الثلاثة المشتركة', 'الأوجه التسعة لنقد تفسير فرويد عند العميري', 'المذهب الحيوي ونظرية دوركايم في ضوء نقد العميري'):
    assert caption in chapter
for class_name in ('box mistake','box memory','box definition','h-node l1','h-tag','h-val','rel-row'):
    assert f'class="{class_name}"' in chapter
assert raw.index('id="ch3-1-4"') < start
assert (ROOT / 'docs/editorial/READING_3_1_5_UMAYRI_SOURCE_AND_PEDAGOGY_AUDIT.md').exists()
print(f'PASS 3.1.5: archive={blob}, visible prose/aids={aids.words}; 3 logical structures, 5 tables including revision, 6 source depths; complete revision')

# Current roles and unit limits. No old examination-only components survive.
import json

def words(s):
    return sum(any(c.isalnum() for c in w) for w in re.sub(r'<[^>]*>', ' ', s).split())

assert re.match(r'\s*<div class="box concept">', body)
assert body.count('class="box concept"') == 1
assert body.count('class="box tip"') == body.count('class="checkpoint"') == 0
assert body.count('class="box memory"') == 4
assert body.count('class="box definition"') == 2
assert body.count('class="box highyield"') == 1
assert body.count('class="comparison"') == 4
assert not re.search(r'class="h-node l[23]"', body)
for cl,lo,hi in [('concept',40,75),('memory',1,30),('highyield',1,40),('mistake',1,35),('definition',1,40)]:
    for value in re.findall(r'<div class="box '+cl+r'">.*?</div>(.*?)</div>',body,re.S):
        assert lo<=words(value)<=hi,(cl,words(value))
        if cl=='definition':
            entries=re.findall(r'<p>(.*?)</p>',value,re.S)
            assert 1<=len(entries)<=2 and all(words(e)<=20 for e in entries)
            assert all(len(re.findall(r'[.!؟]',e))<=2 for e in entries)
for value in re.findall(r'<div class="kd-term">(.*?)</div><div class="kd-def">(.*?)</div>',chapter,re.S):
    assert words(' '.join(value))<=20
roadmap=re.search(r'<div class="in-this-chapter">.*?<ol>(.*?)</ol>',chapter,re.S)[1]
for point in re.findall(r'<li>(.*?)</li>',roadmap,re.S):
    assert point.startswith('<b>') and 7<=words(point)<=15
for cell in re.findall(r'<t[dh](?: [^>]*)?>(.*?)</t[dh]>',chapter,re.S):
    assert words(cell)<=20,(words(cell),cell)
for item in re.findall(r'<ul class="memlist">(.*?)</ul>',chapter,re.S):
    assert len(re.findall(r'<li>',item))==4
    assert all(words(v)<=30 for v in re.findall(r'<li>(.*?)</li>',item,re.S))
assert '<p>' not in re.search(r'<div class="concept-rel">.*?</span></div></div>',body,re.S)[0]
assert body.count('class="h-node l1"')==10
for caption,rows,cols in [('دلالة الشواهد على أديان ما قبل التاريخ',3,3),('وجوه النقد الخاصة بالخوف والجهل بعد الاعتراضات الثلاثة المشتركة',3,3),('الأوجه التسعة لنقد تفسير فرويد عند العميري',9,3),('المذهب الحيوي ونظرية دوركايم في ضوء نقد العميري',5,3)]:
    tbl=re.search(r'<table class="comparison"><caption>'+re.escape(caption)+r'</caption>.*?</table>',body,re.S)[0]
    assert tbl.count('scope="row"')==rows and tbl.count('scope="col"')==cols
for phrase in ['ثلاثة وعشرين قولًا','ستيفن هوكينج','أمل في النجاة','الصابئة المندائية','تحريم الربا','الليبيدو','سيرة فرويد الشخصية','التحرر الجنسي','الصين ومصر والمدن اليونانية','فاطر السماوات والأرض','العرض لا بالقصد']:
    assert phrase in body,phrase
cues=[x for x in json.loads((ROOT/'reading_companions.json').read_text())['companions'] if x['chapter']=='ch3-1-5']
assert len(cues)==6
for cue in cues:
    assert cue['passage'] in chapter and cue['text'] in cue['passage'] and cue['why_here']
    assert 'id="'+cue['sourceDepthId']+'"' in chapter
print('PASS current role/word caps, all source objection families, exact Companion anchors and map without attached prose')
