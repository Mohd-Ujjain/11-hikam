#!/usr/bin/env python3
"""Targeted regression: Arabic introduction 2.2.4, printed pp. 15–21."""
from pathlib import Path
from html.parser import HTMLParser
import json,re
ROOT=Path(__file__).resolve().parents[2]
SRC=ROOT/"src"
data=(SRC/"chapters/subtopic-2-2.html").read_text(encoding="utf-8")
start=data.index('<section class="chapter rtl" id="ch2-2-4" lang="ar" style="--hue:168;">')
chapter=data[start:data.index("\n</section>",start)+len("\n</section>")]
main=chapter[chapter.index('<div class="chapter-body">'):chapter.index('<nav class="chapter-endnav"')]
visible=re.sub(r'<details class="hikam-source-depth-inline"[\s\S]*?</details>',"",main)
def words(s): return len(re.findall(r"[^\W_]+(?:['’\-][^\W_]+)*",re.sub(r"<[^>]+>"," ",s)))
assert visible.split('<div class="chapter-body">',1)[1].lstrip().startswith('<div class="box concept">')
assert visible.count('class="box concept"')==1
assert 40<=words(re.search(r'class="box concept"[\s\S]*?<p>([\s\S]*?)</p>',visible)[1])<=75
assert not re.search(r'class="(?:box tip|checkpoint|hierarchy)(?:\s|")',visible)
for li in re.findall(r"<li>([\s\S]*?)</li>",chapter[:chapter.index('<div class="chapter-body">')]):
    assert li.startswith("<strong>") and 7<=words(li)<=15,li
for table in re.findall(r'<table class="comparison">[\s\S]*?</table>',chapter):
    assert '<caption>' in table and 'scope="row"' in table and 'scope="col"' in table
    for cell in re.findall(r'<t[hd](?:\s[^>]*)?>([\s\S]*?)</t[hd]>',table):
        assert words(cell)<=20,cell
assert len(re.findall(r'<table class="comparison">',visible))==11
for label,limit in (("memory",30),("highyield",40),("mistake",35)):
    for block in re.findall(r'<div class="box '+label+r'">([\s\S]*?)</p></div>',visible):
        assert words(block.split("<p>",1)[1])<=limit,block
for block in re.findall(r'<div class="box definition">([\s\S]*?)</div>(?=\s*<)',visible):
    pass
assert chapter.count('class="end-block"')==1
assert chapter.count('<h2 class="endh">')==6
assert chapter.count('class="examq-cat"')==5
for unit in ("بطليموس الغريب","كيرفيرد","محيي مطاوع","نظام الأثينيين","تسبق منطقيًا","تضييق التصور الأرسطي","السطرا","الثالث المرفوع","ثلاثين مصطلحًا","الوجود العرضي","الجوهر المحسوس","الوجود بالقوة","رجّح بعضهم","علة غائية لحركته الأزلية","ولعل غموض","المبادئ الأولى والخير","ينقطع الجزء المقرر"):
    assert unit in visible,unit
for n in range(1,15):
    assert re.search(r'<th scope="row">'+str(n)+r' — ',visible),n
details=list(re.finditer(r'<details class="hikam-source-depth-inline"[\s\S]*?</details>',main))
assert len(details)==3
for d in details:
    assert main[:d.start()].rstrip().endswith("</p>") and " open" not in d.group().split(">",1)[0]
    assert 'class="hikam-source-depth-citation"' in d.group()
items=[x for x in json.loads((SRC/"reading_companions.json").read_text(encoding="utf-8"))["companions"] if x["chapter"]=="ch2-2-4"]
assert len(items)==9
for item in items:
    assert visible.count(item["passage"])==1,item["id"]
    assert item["passage"].count(item["text"])==1
    assert all(15<=x<=21 for x in item["source"]["printedPages"])
    if item.get("sourceDepthId"):assert main.count('id="'+item["sourceDepthId"]+'"')==1
assert (SRC/"archive/pre-redevelopment-2026-11-21/dossier-2.2.4-before-2026-12-01-study-aid-refinement.html").is_file()
print("PASS 2.2.4: all source units, semantic tables, role caps, 9 anchored Companions, 3 adjacent depth records, six-part revision")
