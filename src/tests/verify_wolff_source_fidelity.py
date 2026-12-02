#!/usr/bin/env python3
"""2.1.4 source, direct-exposition migration and bounded study-aid contract."""
from pathlib import Path
from html.parser import HTMLParser
from html import unescape
import hashlib
import json
import re

ROOT = Path(__file__).resolve().parents[2]
chapter_file = (ROOT / "src/chapters/subtopic-2-1.html").read_text(encoding="utf-8")
start = chapter_file.index('<section class="chapter" id="ch2-1-4"')
chapter = chapter_file[start:chapter_file.index("\n</section>", start) + len("\n</section>")]
body = chapter[chapter.index('<div class="chapter-body">'):chapter.index('<nav class="chapter-endnav"')]
revision = chapter[chapter.index('<div class="end-block">'):]
front = chapter[:chapter.index('<div class="chapter-body">')]
def plain(fragment):
    return " ".join(unescape(re.sub(r"<[^>]+>", "", fragment)).split())
def count(fragment):
    return sum(any(c.isalnum() for c in x) for x in plain(fragment).split())

assert chapter.startswith('<section class="chapter" id="ch2-1-4" style="--hue:8;"')
assert '<h1 class="chapter-title">Introduction &amp; Who Should Rule?</h1>' in chapter
assert "<em>An Introduction to Political Philosophy</em>" in front and "Oxford University Press" in front and "2006" in front
assert "Original author: <strong>Jonathan Wolff</strong>" in front and "pp. 1–5" in front and "pp. 62–77" in front
assert len(re.findall(r'<h2 class="sec">', body)) == 9
assert len(re.findall(r'<h2 class="endh">', revision)) == 6
assert len(re.findall(r'class="examq-cat"', revision)) == 5
assert [plain(x) for x in re.findall(r'<div class="examq-cat">(.*?)</div>', revision)] == ["Short Answer","Long Answer","Comparison","Conceptual","Application"]
assert not re.search(r'class="(?:checkpoint|box tip)(?:[" ])', body)
assert body.count('class="analogy"')==2
assert "Source analogy — Plato’s craft and the doctor" in body
assert "Source analogy — Wolff’s homemade table and training voyage" in body
roadmap = re.findall(r'<li>(.*?)</li>', front, re.S)
assert len(roadmap) == 9 and all(7 <= count(x) <= 15 and x.startswith("<strong>") for x in roadmap)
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
assert len([b for b in boxes if b[1]=="memory"]) == 6
assert len(re.findall(r'<li><b>.*?</b><span>.*?</span></li>',revision)) == 6
for term,definition in re.findall(r'<div class="kd-term">(.*?)</div><div class="kd-def">(.*?)</div>',revision):
    assert count(term+" "+definition)<=20,term
for memory in re.findall(r'<li><b>.*?</b><span>(.*?)</span></li>',revision):
    assert count(memory)<=30
tables = re.findall(r'<table class="comparison">[\s\S]*?</table>',body)
assert len(tables)==11
assert not re.search(r"colspan=|rowspan=", visible if "visible" in globals() else body)
for table in tables:
    assert '<caption>' in table
    assert '<th scope="col">' in table and '<th scope="row">' in table
    for row in re.findall(r"<tbody>([\s\S]*?)</tbody>",table):
        assert all(x.startswith('<th scope="row">') for x in re.findall(r"<tr>([\s\S]*?)</tr>",row))
    for cell in re.findall(r"<(?:td|th)(?:\s[^>]*)?>([\s\S]*?)</(?:td|th)>",table):
        assert count(cell)<=20,plain(cell)

depths = list(re.finditer(r'<details class="hikam-source-depth-inline"[\s\S]*?</details>',body))
assert len(depths)==9 and body.count('class="hikam-source-depth-item"')==17
assert sum(map(int,re.findall(r'data-depth-count="(\d+)"',body)))==17
for d in depths:
    assert body[:d.start()].rstrip().endswith("</p>")
    assert ' open' not in d.group(0).split(">",1)[0]
    assert "hikam-source-depth-citation" in d.group(0)
    assert "Jonathan Wolff" in d.group(0) and "Optional source detail" in d.group(0) and "SOURCE DEPTH" in d.group(0)
visible=re.sub(r'<details class="hikam-source-depth-inline"[\s\S]*?</details>',"",body)
v=plain(visible)
units = [
  "who gets what",
  "says who",
  "john locke",
  "right to command",
  "anarchist",
  "authoritarian",
  "autonomy",
  "normative",
  "descriptive",
  "altruism",
  "political agnosticism",
  "feminist",
  "for the people",
  "by the people",
  "of the people",
  "benevolent",
  "term of praise",
  "51%",
  "tocqueville",
  "mill",
  "madisonian",
  "direct democracy",
  "representative democracy",
  "lottery",
  "enfranchised",
  "proportional representation",
  "plato",
  "demos",
  "craft analogy",
  "true navigator",
  "doctor",
  "sophists",
  "philosopher-guardians",
  "thirty",
  "fifteen years",
  "who guards the guardians",
  "private property",
  "guardians rule reluctantly",
  "public scrutiny",
  "appointment of experts",
  "not yet a triumphant",
  "qualified doctor can err",
  "fallible",
  "road",
  "competing interests",
  "hume",
  "opinion polling",
  "student-house smoking",
  "mixed-motivation",
  "reveals only which option wins",
  "condorcet",
  "two conditions",
  "better than chance",
  "common good",
  "condorcet himself doubts",
  "instrumental",
  "intrinsic",
  "making one's own table",
  "training voyage",
  "freedom and equality",
  "rousseau",
  "obey himself alone",
  "extract stops",
  "opening epigraph",
  "may well be an exaggeration",
  "benevolent dictatorship",
  "individual influence may be minute",
  "silence in practice endorses existing arrangements",
  "even informed uncertainty can be progress",
  "feminist political theory",
  "people are not a homogeneous mass",
  "strength of preference",
  "public scrutiny by an empowered electorate",
  "another non-democratic system",
  "knowledge of economics and psychology",
  "several routes may leave no majority",
  "short-term and long-term interests may divide",
  "neither majority preference nor majority judgement follows",
  "if voters should express common-good judgements instead of preferences, a new justification is necessary",
  "average voter must be more likely right than wrong",
  "each must vote according to their judgement of the common good rather than particular interests",
  "error becomes nearly certain",
  "condorcet himself doubts competence",
  "even when outcomes are less desirable",
  "freedom is having a say in decisions affecting oneself",
  "equality extends that freedom to everyone",
  "protect each person and their goods",
  "the supplied extract stops within the opening epigraph"
]
for unit in units:
    assert unit in v.lower(),unit
assert '<div class="hierarchy">' not in body
assert "the explanatory account of the general will is not included" in plain(body).lower()
assert "we cannot doubt that they will learn" in plain(body)
assert "it is often said that proportional representation enabled hitler" in plain(body).lower()
assert "public scrutiny" in v.lower() and "not yet a triumphant defence of democracy" in v.lower()
assert '<table class="comparison">' in revision
for table in re.findall(r'<table class="comparison">[\s\S]*?</table>',revision):
    assert '<caption>' in table and '<th scope="col">' in table and '<th scope="row">' in table
    assert all(count(cell)<=20 for cell in re.findall(r'<(?:td|th)(?:\s[^>]*)?>([\s\S]*?)</(?:td|th)>',table))
manifest=json.loads((ROOT/"src/reading_companions.json").read_text(encoding="utf-8"))
items=[x for x in manifest["companions"] if x["chapter"]=="ch2-1-4"]
assert len(items)==23 and len({x["id"] for x in items})==23
assert all(x["source"]["author"]=="Jonathan Wolff" for x in items)
assert all(all((1<=v<=5) or (62<=v<=77) for v in x["source"]["printedPages"]) for x in items)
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
archive=ROOT/"src/archive/pre-redevelopment-2026-11-21/dossier-2.1.4-before-2026-12-01-study-aid-refinement.html"
raw=archive.read_bytes()
assert hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()=="3a186ee9a4a98541e5cab448500d54d1ec1068cf"
assert hashlib.sha1(b"blob "+str((ROOT/"src/archive/pre-revamp-2026-11-05/dossier-2.1.4.html").stat().st_size).encode()+b"\0"+(ROOT/"src/archive/pre-revamp-2026-11-05/dossier-2.1.4.html").read_bytes()).hexdigest()=="489ffd440712f27d6bca17cc244a9b7d616146a4"
print("PASS: 2.1.4 visible source units, direct-exposition migration structural guard, 11 semantic tables, bounded aids, 23 exact Companions, 17 optional records, 6 revision zones",p.words)
