#!/usr/bin/env python3
"""2.1.8 source, direct-exposition migration and bounded study-aid contract."""
from pathlib import Path
from html.parser import HTMLParser
from html import unescape
import hashlib
import json
import re

ROOT = Path(__file__).resolve().parents[2]
chapter_file = (ROOT / "src/chapters/subtopic-2-1.html").read_text(encoding="utf-8")
start = chapter_file.index('<section class="chapter rtl" id="ch2-1-8"')
chapter = chapter_file[start:chapter_file.index("\n</section>", start) + len("\n</section>")]
body = chapter[chapter.index('<div class="chapter-body">'):chapter.index('<nav class="chapter-endnav"')]
revision = chapter[chapter.index('<div class="end-block">'):]
front = chapter[:chapter.index('<div class="chapter-body">')]
def plain(fragment):
    return " ".join(unescape(re.sub(r"<[^>]+>", "", fragment)).split())
def count(fragment):
    return sum(any(c.isalnum() for c in x) for x in plain(fragment).split())

assert chapter.startswith('<section class="chapter rtl" id="ch2-1-8" lang="ar" style="--hue:88;"')
assert '<h1 class="chapter-title">أفلاطون: المدينة الفاضلة</h1>' in chapter
assert "اسم المؤلف غير مذكور في الملف" in front
assert len(re.findall(r'<h2 class="sec">', body)) == 6
assert len(re.findall(r'<h2 class="endh">', revision)) == 6
assert len(re.findall(r'class="examq-cat"', revision)) == 5
assert [plain(x) for x in re.findall(r'<div class="examq-cat">(.*?)</div>', revision)] == ["إجابة قصيرة","إجابة مطوّلة","مقارنة","مفاهيمي","تطبيقي"]
assert not re.search(r'class="(?:checkpoint|box tip)(?:[" ])', body)
assert body.count('class="analogy"')==3 and body.count("تمثيل أفلاطون من المصدر: النفس والدولة (ص ٦–٧)")==1
assert body.count("تمثيل أفلاطون من المصدر: ربابنة السفن (ص ٢)")==1
roadmap = re.findall(r'<li>(.*?)</li>', front, re.S)
assert len(roadmap) == 6 and all(7 <= count(x) <= 15 and x.startswith("<strong>") for x in roadmap)
boxes = list(re.finditer(r'<div class="box (concept|definition|memory|highyield|mistake)">[\s\S]*?</div>\s*((?:<p>[\s\S]*?</p>\s*)+)</div>', body))
limits = {"concept":75,"definition":40,"memory":30,"highyield":40,"mistake":35}
assert len([b for b in boxes if b[1]=="concept"]) == 1 and boxes[0][1] == "concept"
assert 40 <= count(boxes[0][2]) <= 75
for b in boxes:
    entries = re.findall(r"<p>([\s\S]*?)</p>",b[2])
    assert count(b[2]) <= limits[b[1]], (b[1],count(b[2]))
    if b[1]=="definition":
        assert 1 <= len(entries) <= 2
        assert all(count(x)<=20 and plain(x).count(".")<=2 for x in entries)
assert len([b for b in boxes if b[1]=="memory"]) == 4
assert len(re.findall(r'<li><b>.*?</b><span>.*?</span></li>',revision)) == 4
for term,definition in re.findall(r'<div class="kd-term">(.*?)</div><div class="kd-def">(.*?)</div>',revision):
    assert count(term+" "+definition)<=20,term
for memory in re.findall(r'<li><b>.*?</b><span>(.*?)</span></li>',revision):
    assert count(memory)<=30
tables = re.findall(r'<table class="comparison">[\s\S]*?</table>',body)
assert len(tables)==5
for table in tables:
    assert '<caption>' in table
    assert '<th scope="col">' in table and '<th scope="row">' in table
    for row in re.findall(r"<tbody>([\s\S]*?)</tbody>",table):
        assert all(x.startswith('<th scope="row">') for x in re.findall(r"<tr>([\s\S]*?)</tr>",row))
    for cell in re.findall(r"<(?:td|th)(?:\s[^>]*)?>([\s\S]*?)</(?:td|th)>",table):
        assert count(cell)<=20,plain(cell)

depths = list(re.finditer(r'<details class="hikam-source-depth-inline"[\s\S]*?</details>',body))
assert len(depths)==8 and body.count('class="hikam-source-depth-item"')==11
assert sum(map(int,re.findall(r'data-depth-count="(\d+)"',body)))==11
for d in depths:
    assert body[:d.start()].rstrip().endswith("</p>")
    assert ' open' not in d.group(0).split(">",1)[0]
    assert "hikam-source-depth-citation" in d.group(0)
visible=re.sub(r'<details class="hikam-source-depth-inline"[\s\S]*?</details>',"",body)
v=plain(visible)
units = [
    ("historical context", "سقراط"),
    ("rulers' disputes", "بالخلاف بين أفراد السلطة الحاكمة"),
    ("breeding rule", "أوقات التوالد"),
    ("timocracy", "التيموقراطية"),
    ("wealth and oligarchy", "الأوليجاركية"),
    ("poor revolt", "يثور الفقراء"),
    ("democracy and tyranny", "الطاغوتية"),
    ("education in common", "تربية جماعية"),
    ("philosopher-king age stages", "٣٠–٣٥"),
    ("arrival and union terminology", "«الوصول» و«الحلول»"),
    ("monarchy and aristocracy", "أريستقراطي"),
    ("justice as functional non-equality", "اللامساواة الوظيفية"),
    ("three soul faculties", "الشهوانية"),
    ("three classes", "طبقة عامة الشعب"),
    ("exclusion of people from ruler training", "لا يدخل طبقة عامة الشعب"),
    ("elite collective family and property", "الحكام والحراس"),
    ("Plato / Marx contrast", "كارل ماركس"),
    ("body/finger example", "الإصبع"),
    ("early personal wisdom / late codification", "القانون الجامد"),
    ("Karam's tentative observation", "يوسف كرم"),
    ("Saunders's comparison", "تريفور سوندرز"),
    ("wealth ranks behind soul and body", "بعد الروح والجسد"),
    ("universal citizen vote but no mandatory democracy", "دون أن يجعل الديمقراطية نظاماً لازماً"),
    ("moderate Persian-Athenian mix", "الفارسي المستبد"),
    ("institutional executive / legislative powers", "التنفيذي والتشريعي"),
    ("Abu Rayan's metaphysical continuity", "محمد علي أبو ريان"),
    ("Taha Husayn on textual difficulty", "طه حسين"),
    ("al-Farabi's ideal-city inheritance", "الفارابي"),
    ("legal school legacy", "المدرسة القانونية"),
    ("behavioral / positivist conflict", "الفلسفة الوضعية"),
    ("revival figures", "محسن مهدي"),
]
for label,unit in units:
    assert unit in v,(label,unit)
assert "«العدالة إنما هي أن يمتلك المرء ما ينتمي فعلاً إليه، ويؤدي الوظيفة الخاصة به»" in v
assert "أفلاطون (٤٢٧–٣٤٧ ق.م)" in v
assert "ربما" in v and "يبدو" in v
assert "دون أن يجعل الديمقراطية نظاماً لازماً للحكم" in v
assert "حق التصويت لكل المواطنين" in v
assert "حاكم معصوم" not in v
assert "الحرية والوحدة والحكمة" in v
assert "معارف" in v and "تربية النفس للحياة الأبدية" in v
assert '<div class="hierarchy">' not in body
manifest=json.loads((ROOT/"src/reading_companions.json").read_text(encoding="utf-8"))
items=[x for x in manifest["companions"] if x["chapter"]=="ch2-1-8"]
assert len(items)==9
assert all(x["source"]["author"]=="المؤلف غير مذكور في النص المقرر" for x in items)
assert all(all(1<=v<=12 for v in x["source"]["printedPages"]) for x in items)
assert all(x.get("simple") and x.get("why_here") and x.get("remember") for x in items)
for item in items:
    matches=[m[1] for m in re.finditer(r"<p(?:\s[^>]*)?>([\s\S]*?)</p>",visible) if plain(item["passage"]) in plain(m[1])]
    assert len(matches)==1,(item["id"],len(matches))
    assert sum(unescape(t).count(item["text"]) for t in re.split(r"<[^>]+>",matches[0]))==1,item["id"]

class Pools(HTMLParser):
    aids={"golden-quote","box","section-objective","hierarchy","tbl-wrap","checkpoint","concept-rel","analogy","historical-timeline"}
    def __init__(self):
        super().__init__(convert_charrefs=True); self.stack=[]; self.words={"prose":0,"aids":0,"depth":0}
    def handle_starttag(self,tag,attrs):
        if tag not in {"br","hr","img","input","meta","link"}: self.stack.append((tag,set(dict(attrs).get("class","").split())))
    def handle_endtag(self,tag):
        for i in range(len(self.stack)-1,-1,-1):
            if self.stack[i][0]==tag:
                del self.stack[i:];break
    def handle_data(self,content):
        classes={cl for _,values in self.stack for cl in values}
        key="depth" if "hikam-source-depth-inline" in classes else "aids" if self.aids&classes else "prose"
        self.words[key]+=sum(any(c.isalnum() for c in x) for x in content.split())
p=Pools();p.feed(body)
# Planning ranges are source-proportionate, not hard caps. The audit records exact counts.
assert p.words["prose"]>0 and p.words["aids"]>0 and p.words["depth"]>0
archive=ROOT/"src/archive/pre-redevelopment-2026-11-21/dossier-2.1.8-before-2026-12-01-study-aid-refinement.html"
raw=archive.read_bytes()
assert hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()=="48d4fa17183722acd01914d0dfc3aa0d8ce6bdf0"
assert hashlib.sha1(b"blob "+str((ROOT/"src/archive/pre-redevelopment-2026-11-21/dossier-2.1.8.html").stat().st_size).encode()+b"\0"+(ROOT/"src/archive/pre-redevelopment-2026-11-21/dossier-2.1.8.html").read_bytes()).hexdigest()=="375b0d2733a27470c713bce7ef8554a9ae30dfd1"
print("PASS: 2.1.8 visible source units, direct-exposition migration structural guard, 5 semantic tables, bounded aids, 9 exact Companions, 11 optional records, 6 revision zones",p.words)
