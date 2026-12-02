#!/usr/bin/env python3
"""Dossier 1.1.4 Gutting: source structure, concise layers and unchanged teaching system."""
from __future__ import annotations
from html import unescape
from html.parser import HTMLParser
from pathlib import Path
import json
import re
import hashlib

ROOT = Path(__file__).resolve().parents[2]
content = (ROOT / "src/chapters/subtopic-1-1.html").read_text(encoding="utf-8")
begin = content.index('<section class="chapter" id="ch1-1-4"')
end = content.index('<!-- CHAPTER 1.1.5', begin)
chapter = content[begin:end]
body = chapter[chapter.index('<div class="chapter-body">'):chapter.index('<nav class="chapter-endnav"')]
revision = chapter[chapter.index('<div class="end-block">'):]

class CountLayers(HTMLParser):
    aids = {"box", "analogy", "tbl-wrap", "golden-quote", "checkpoint",
            "section-objective", "concept-rel", "hierarchy", "historical-timeline"}
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.stack = []
        self.counts = {"prose": 0, "aids": 0, "depth": 0}
    def handle_starttag(self, tag, attrs):
        classes = set(dict(attrs).get("class", "").split())
        self.stack.append((tag, "hikam-source-depth-inline" in classes,
                           bool(classes & self.aids)))
    def handle_endtag(self, tag):
        for i in range(len(self.stack)-1, -1, -1):
            if self.stack[i][0] == tag:
                self.stack = self.stack[:i]
                break
    def handle_data(self, text):
        n = sum(any(c.isalnum() for c in word) for word in text.split())
        if any(depth for _, depth, _ in self.stack):
            self.counts["depth"] += n
        elif any(aid for _, _, aid in self.stack):
            self.counts["aids"] += n
        else:
            self.counts["prose"] += n

parser = CountLayers()
parser.feed(body)
counts = parser.counts
# Strict user-approved ceilings; full-visible counts include meaningful headings and labels.
assert 0 < counts["prose"] <= 850, counts
assert 0 < counts["aids"] <= 1150, counts
assert counts["prose"] + counts["aids"] <= 2000 and counts["depth"] > 0, counts
assert counts["depth"] >= 400, counts
assert "(الممارسات&nbsp;الخطابية)" not in body
assert "(الممارسات&nbsp;غير&nbsp;الخطابية)" in body
assert 'id="ch1-1-4" style="--hue:268;"' in chapter
assert 'Original author: <strong>Gary Gutting</strong>' in chapter
assert 'Blackwell Companion to Philosophy' in chapter
assert 'Sartre, Foucault and Derrida' in chapter
assert len(re.findall(r'<h3 class="subsec">', body)) == 11
assert body.count('class="hikam-source-depth-inline"') == 18
assert body.count('class="hikam-source-depth-item"') == 18
assert body.count('class="historical-timeline-event"') == 3

# Exact source quotation fragments, with correct scholarly attribution.
for quote in [
    "that it is always of something, but that it itself is not something.",
    "not so much to punish less as to punish better.",
    "The instant of decision is a madness",
]:
    assert quote in unescape(body), f"Source quotation absent: {quote}"
for label in ("Gary Gutting describing Sartre", "Foucault's formulation, quoted by Gutting",
              "Kierkegaard, cited by Derrida and reported by Gutting"):
    assert label in body, f"Quotation attribution absent: {label}"

# No indispensable claim may exist solely in optional Source Depth.
visible = re.sub(r'<details class="hikam-source-depth-inline"[\s\S]*?</details>', "", body)
plain = unescape(re.sub(r"<[^>]+>", " ", visible)).lower()
for term in [
    "intentionality", "being-for-itself", "being-in-itself", "psychological self",
    "nihilation", "pierre", "freedom", "meaning of events", "bad faith",
    "authenticity", "atheism", "summum bonum", "structuralism", "poststructuralism",
    "centrifugal", "madness", "unreason", "moral imprisonment",
    "archaeology", "episteme", "grammar", "genealogy", "knowledge can be objective",
    "discipline", "surveillance", "self-scrutiny", "greek and roman",
    "centripetal", "presence to itself", "logocentrism",
    "opposition", "logical exclusion", "priority", "deconstruction",
    "writing in the soul", "différance", "deferred", "law", "justice",
    "new, rational formulation",
]:
    assert term in plain, f"Gutting source-essential topic not visible: {term}"

for klass in [
    "box concept", "box definition", "box highyield", "box mistake",
    "box memory", "analogy", "tbl-wrap", "comparison", "concept-rel",
    "golden-quote", "historical-timeline",
]:
    assert f'class="{klass}"' in body or f'class="{klass}"' in chapter, f"Lost study aid: {klass}"

for phrase in ("widespread, not inevitable", "largely axiomatic", "dostoyevskian premise",
               "contingency and replaceability", "perhaps universally valid",
               "particular modern disciplines", "may partly reflect humanitarianism",
               "not a formula stated by derrida", "not a synthesis", "new, rational formulation"):
    assert phrase in " ".join(plain.split()), phrase
for retired in ("box tip","checkpoint","hierarchy"):
    assert f'class="{retired}"' not in body
blocks = re.findall(r'<details class="hikam-source-depth-inline"[\s\S]*?</details>', body)
assert len(blocks)==18
for block in blocks:
    assert " open" not in block.split(">",1)[0]
    assert body[:body.index(block)].rstrip().endswith("</p>")
    assert "Gary Gutting" in block and "hikam-source-depth-citation" in block

def flat(fragment):
    return " ".join(unescape(re.sub(r"<[^>]+>","",fragment)).split())

def words(fragment):
    return sum(any(c.isalnum() for c in w) for w in flat(fragment).split())

front = chapter[:chapter.index('<div class="chapter-body">')]
roadmap = re.findall(r"<li>([\s\S]*?)</li>",front)
assert len(roadmap)==3 and all(7<=words(x)<=15 and x.startswith("<strong>") for x in roadmap)
limits={"concept":75,"definition":40,"mistake":35,"highyield":40,"memory":30}
inventory={k:[] for k in limits}
mem=[]
for kind,label,payload in re.findall(r'<div class="box (concept|definition|mistake|highyield|memory)"><div class="box-label">([\s\S]*?)</div>([\s\S]*?)</div>',body):
    paras=re.findall(r"<p>([\s\S]*?)</p>",payload)
    inventory[kind].append(sum(words(x) for x in paras))
    assert paras and inventory[kind][-1]<=limits[kind],(kind,inventory[kind][-1])
    if kind=="definition":
        assert 1<=len(paras)<=2 and all(words(x)<=20 for x in paras)
    if kind=="memory":
        mem.append((flat(label).removeprefix("MMemory — "),flat(paras[0])))
assert {k:len(v) for k,v in inventory.items()}=={"concept":1,"definition":7,"memory":4,"highyield":2,"mistake":2},inventory
assert 40<=inventory["concept"][0]<=75
assert mem==[(flat(a),flat(b)) for a,b in re.findall(r"<li><b>(.*?)</b><span>(.*?)</span></li>",revision)]
for term,definition in re.findall(r'<div class="kd-term">(.*?)</div><div class="kd-def">(.*?)</div>',revision):
    assert words(term+" "+definition)<=20,term
assert body.count('class="analogy"')==3
assert "Source Example — Sartre's Café without Pierre (pp. 861–862)" in body
assert "Source Illustration — Plato's Speech/Writing Distinction (p. 870)" in body
assert body.count('class="concept-rel"')==1
assert body.count('class="golden-quote"')==3
assert body.count("EL10 — ")==1
for region,shapes in ((body,[(3,3),(3,4),(2,3),(2,3),(3,3)]),(revision,[(4,5)])):
    tables=re.findall(r'<table class="comparison">([\s\S]*?)</table>',region)
    assert len(tables)==len(shapes)
    for table,(ncols,nrows) in zip(tables,shapes):
        assert "<caption>" in table and table.count('scope="col"')==ncols and table.count('scope="row"')==nrows
        assert all(words(cell)<=20 for cell in re.findall(r'<t[dh](?: [^>]*)?>([\s\S]*?)</t[dh]>',table))
archive=(ROOT/"src/archive/pre-redevelopment-2026-11-21/dossier-1.1.4-before-2026-12-01-study-aid-refinement.html").read_bytes()
assert hashlib.sha1(f"blob {len(archive)}\0".encode()+archive).hexdigest()=="10f537e5b808c0faf8997709dc527859326cd243"
new_archive=(ROOT/"src/archive/pre-redevelopment-2026-11-21/dossier-1.1.4-before-2026-12-01-concise-correction.html").read_text(encoding="utf-8")
assert new_archive.startswith('<section class="chapter" id="ch1-1-4"')
assert new_archive.endswith("</section>")
assert revision.count('<h2 class="endh">')==6
assert revision.count('class="examq-cat"')==5

revision_headings = [
    "Chapter Summary", "One-Page Revision Sheet", "Key Definitions",
    "Key Table", "Memory Aids Collected", "Possible Examination Questions"
]
places = [revision.index(label) for label in revision_headings]
assert places == sorted(places), places
for typ in ("Short Answer", "Long Answer", "Comparison", "Conceptual", "Application"):
    assert f'<div class="examq-cat">{typ}</div>' in revision, typ
assert '<table class="comparison">' in revision, "Key Table must be independently usable"

manifest = json.loads((ROOT/"src/reading_companions.json").read_text(encoding="utf-8"))
items = [x for x in manifest["companions"] if x["chapter"] == "ch1-1-4"]
assert len(items) == 12
assert all(x["source"]["author"] == "Gary Gutting" for x in items)
assert all(x.get("simple") and x.get("why_here") and x.get("remember") for x in items)
assert all(all(860 <= n <= 871 for n in x["source"]["printedPages"]) for x in items)
all_sources = "\n".join(p.read_text(encoding="utf-8")
    for p in sorted((ROOT/"src/chapters").glob("subtopic-*.html")))
assert len(re.findall(r'<section class="chapter(?: [^"]+)?" id="ch\d', all_sources)) == 62

print("PASS: Gutting source argument, three exact quotations, eleven subsections,"
      f" 12 contextual cues and 18 source records; prose={counts['prose']},"
      f" aids={counts['aids']}, optional depth={counts['depth']} words;"
      " all six revision sections and all 62 chapters retained")
