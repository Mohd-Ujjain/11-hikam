#!/usr/bin/env python3
"""2.1.5 source, direct-exposition migration and bounded study-aid contract."""
from pathlib import Path
from regression_text import primary_text
from html.parser import HTMLParser
from html import unescape
import hashlib
import json
import re

ROOT = Path(__file__).resolve().parents[2]
chapter_file = (ROOT / "src/chapters/subtopic-2-1.html").read_text(encoding="utf-8")
start = chapter_file.index('<section class="chapter" id="ch2-1-5"')
chapter = chapter_file[start:chapter_file.index("\n</section>", start) + len("\n</section>")]
body = chapter[chapter.index('<div class="chapter-body">'):chapter.index('<nav class="chapter-endnav"')]
revision = chapter[chapter.index('<div class="end-block">'):]
front = chapter[:chapter.index('<div class="chapter-body">')]
def plain(fragment):
    return " ".join(unescape(re.sub(r"<[^>]+>", "", fragment)).split())
def count(fragment):
    return sum(any(c.isalnum() for c in x) for x in plain(fragment).split())

assert chapter.startswith('<section class="chapter" id="ch2-1-5" style="--hue:28;"')
assert '<h1 class="chapter-title">The Place of Liberty</h1>' in chapter
assert "Original author: <strong>Jonathan Wolff</strong>" in front and "pp. 104–117" in front
assert len(re.findall(r'<h2 class="sec">', body)) == 8
assert len(re.findall(r'<h2 class="endh">', revision)) == 6
assert len(re.findall(r'class="examq-cat"', revision)) == 5
assert [plain(x) for x in re.findall(r'<div class="examq-cat">(.*?)</div>', revision)] == ["Short Answer","Long Answer","Comparison","Conceptual","Application"]
assert not re.search(r'class="(?:checkpoint|box tip)(?:[" ])', body)
assert body.count('class="analogy"')==2 and body.count("EL10 — ")==1
assert "Source metaphor — Mill’s sleeping guard" in body
roadmap = re.findall(r'<li>(.*?)</li>', front, re.S)
assert len(roadmap) == 8 and all(7 <= count(x) <= 15 and x.startswith("<strong>") for x in roadmap)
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
assert len([b for b in boxes if b[1]=="memory"]) == 5
assert len(re.findall(r'<li><b>.*?</b><span>.*?</span></li>',revision)) == 5
for term,definition in re.findall(r'<div class="kd-term">(.*?)</div><div class="kd-def">(.*?)</div>',revision):
    assert count(term+" "+definition)<=20,term
for memory in re.findall(r'<li><b>.*?</b><span>(.*?)</span></li>',revision):
    assert count(memory)<=30
tables = re.findall(r'<table class="comparison">[\s\S]*?</table>',body)
assert len(tables)==7
for table in tables:
    assert '<caption>' in table
    assert '<th scope="col">' in table and '<th scope="row">' in table
    for row in re.findall(r"<tbody>([\s\S]*?)</tbody>",table):
        assert all(x.startswith('<th scope="row">') for x in re.findall(r"<tr>([\s\S]*?)</tr>",row))
    for cell in re.findall(r"<(?:td|th)(?:\s[^>]*)?>([\s\S]*?)</(?:td|th)>",table):
        assert count(cell)<=20,plain(cell)

depths = list(re.finditer(r'<details class="hikam-source-depth-inline"[\s\S]*?</details>',body))
assert len(depths)==8 and body.count('class="hikam-source-depth-item"')==16
assert sum(map(int,re.findall(r'data-depth-count="(\d+)"',body)))==16
for d in depths:
    assert body[:d.start()].rstrip().endswith("</p>")
    assert ' open' not in d.group(0).split(">",1)[0]
    assert "hikam-source-depth-citation" in d.group(0)
visible=re.sub(r'<details class="hikam-source-depth-inline"[\s\S]*?</details>',"",body)
v=primary_text(visible)
units = [
  "tyranny of the majority",
  "representative government",
  "anarchists",
  "hobbes",
  "popular morality",
  "liberty principle",
  "harm principle",
  "paternalism",
  "drug addiction",
  "maturity of their faculties",
  "free and equal discussion",
  "children",
  "barbarians",
  "freedom of thought and discussion",
  "true",
  "false",
  "partly true",
  "infallibility",
  "socrates",
  "jesus",
  "library of alexandria",
  "unreliable",
  "rousseau",
  "arts and sciences",
  "nuclear weapons",
  "roman",
  "usefulness",
  "social peace",
  "uncertainty alone favours neither permission nor suppression",
  "generally beneficial to happiness",
  "dead dogma",
  "evolutionary theory",
  "creationist",
  "corn-dealers",
  "excited mob",
  "self-regarding actions",
  "other-regarding actions",
  "private worship",
  "brown shoes",
  "offence",
  "damage to interests",
  "competitive examination",
  "rights",
  "rights-based interests",
  "natural rights",
  "bentham",
  "locke",
  "existing legal protections",
  "laws already in force",
  "utility",
  "progressive beings",
  "utilitarian legislator",
  "maximise happiness",
  "not so obvious",
  "probably no society",
  "mill himself avoided some unconventional consequences",
  "moral progress",
  "apparently a highly unreliable source",
  "uncertainty alone favours neither permission nor suppression",
  "according to some accounts",
  "injury to someone's interests is still not sufficient",
  "whether injury is always necessary",
  "rich aunt",
  "removes someone from her will",
  "locke denies this assumption",
  "permanent interests",
  "pleasures differ qualitatively",
  "the supplied extract ends before the subsequent justification",
  "not completed"
]
for unit in units:
    assert unit in v.lower(),unit
assert '<div class="hierarchy">' not in body
assert "not completed" in v
assert "apparently a highly unreliable source" in v.lower()
assert "according to some accounts" in v.lower()
assert "uncertainty alone favours neither permission nor suppression" in v.lower()
assert "injury to someone's interests is still not sufficient" in v.lower()
assert "whether injury is always necessary" in v.lower()
assert 'the supplied extract ends before the subsequent justification' in v.lower()
assert '<table class="comparison">' in revision
for table in re.findall(r'<table class="comparison">[\s\S]*?</table>',revision):
    assert '<caption>' in table and '<th scope="col">' in table and '<th scope="row">' in table
    assert all(count(cell)<=20 for cell in re.findall(r'<(?:td|th)(?:\s[^>]*)?>([\s\S]*?)</(?:td|th)>',table))
manifest=json.loads((ROOT/"src/reading_companions.json").read_text(encoding="utf-8"))
items=[x for x in manifest["companions"] if x["chapter"]=="ch2-1-5"]
assert len(items)==22
assert all(x["source"]["author"]=="Jonathan Wolff" for x in items)
assert all(all(104<=v<=117 for v in x["source"]["printedPages"]) for x in items)
assert all(x.get("simple") and x.get("why_here") and x.get("remember") for x in items)
for item in items:
    assert body.count('id="'+item["sourceDepthId"]+'"')==1,item["id"]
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
all_files="\n".join(x.read_text(encoding="utf-8") for x in sorted((ROOT/"src/chapters").glob("subtopic-*.html")))
assert len(re.findall(r'<section class="chapter(?: [^"]+)?" id="ch\d',all_files))==62
archive=ROOT/"src/archive/pre-redevelopment-2026-11-21/dossier-2.1.5-before-2026-12-01-study-aid-refinement.html"
raw=archive.read_bytes()
assert hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()=="e2f21f1808665e72d6bc9022d99e2d3d32e86639"
assert hashlib.sha1(b"blob "+str((ROOT/"src/archive/pre-revamp-2026-11-05/dossier-2.1.5.html").stat().st_size).encode()+b"\0"+(ROOT/"src/archive/pre-revamp-2026-11-05/dossier-2.1.5.html").read_bytes()).hexdigest()=="a0b27efff6716d37af26ca489d5fe6809a2348c4"
print("PASS: 2.1.5 visible source units, direct-exposition migration structural guard, 7 semantic tables, bounded aids, 22 exact Companions, 16 optional records, 6 revision zones",p.words)
