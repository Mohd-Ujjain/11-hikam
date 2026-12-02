#!/usr/bin/env python3
"""Dossier 2.1.2: Bird primary-source distinctions, pedagogy and publication scope."""
from __future__ import annotations

from html import unescape
from html.parser import HTMLParser
from pathlib import Path
from regression_text import primary_text
import json
import re
import hashlib

ROOT = Path(__file__).resolve().parents[2]
source = (ROOT / "src/chapters/subtopic-2-1.html").read_text(encoding="utf-8")
start = source.index('<section class="chapter" id="ch2-1-2"')
end = source.index('<section class="chapter" id="ch2-1-3"', start)
chapter = source[start:end]
body = chapter[chapter.index('<div class="chapter-body">'):chapter.index('<nav class="chapter-endnav"')]
revision = chapter[chapter.index('<div class="end-block">'):]

class LayerCounter(HTMLParser):
    aids = {"box", "analogy", "tbl-wrap", "golden-quote", "checkpoint",
            "section-objective", "concept-rel", "hierarchy", "historical-timeline"}
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.stack = []
        self.n = {"prose": 0, "aids": 0, "depth": 0}
    def handle_starttag(self, tag, attrs):
        names = set(dict(attrs).get("class", "").split())
        self.stack.append((tag, "hikam-source-depth-inline" in names, bool(names & self.aids)))
    def handle_endtag(self, tag):
        for i in range(len(self.stack)-1, -1, -1):
            if self.stack[i][0] == tag:
                self.stack = self.stack[:i]
                return
    def handle_data(self, data):
        k = ("depth" if any(x[1] for x in self.stack) else
             "aids" if any(x[2] for x in self.stack) else "prose")
        self.n[k] += len(re.findall(r"[\w’'-]+", data))

counter = LayerCounter()
counter.feed(body)
n = counter.n
# Current planning bands are not mandatory quotas; indispensable reasoning
# and the individual component bounds govern. Optional depth is uncapped.
assert all(v > 0 for v in n.values()), n

assert 'id="ch2-1-2" style="--hue:328;"' in chapter
assert '<h1 class="chapter-title">The Common Good</h1>' in chapter
assert 'Original author: <strong>Colin Bird</strong>' in chapter
assert '<em>An Introduction to Political Philosophy</em>' in chapter

blocks = list(re.finditer(r'<details class="hikam-source-depth-inline"[\s\S]*?</details>', body))
assert len(blocks) == 6, len(blocks)
assert body.count('class="hikam-source-depth-item"') == 6
for item in blocks:
    assert " open" not in item.group(0).split(">",1)[0], "Optional depth must start closed"
    assert body[:item.start()].rstrip().endswith("</p>"), "Depth must directly follow relevant prose"
    assert "Colin Bird" in item.group(0)
    assert "supplied primary-source extract, PDF p" in item.group(0)
    assert "hikam-source-depth-citation" in item.group(0)

visible = unescape(re.sub(r'<[^>]+>', ' ',
    re.sub(r'<details class="hikam-source-depth-inline"[\s\S]*?</details>', '', body))).lower()
source_units = (
    "marx", "introspection", "classical utilitarianism",
    "l’état, c’est moi", "louis xiv", "aristotle", "later tradition",
    "res publica", "corporate", "common good", "belgium", "poland", "1918",
    "positive morality", "likely an important part", "impersonally",
    "prior, independent recognition", "de jure", "de facto",
    "referee", "soccer", "offside", "shared responsibility",
    "slavery", "jet engine", "mutual parity and partnership", "reciprocal",
    "alienated", "factionalised", "blind contests for power",
    "virtually inescapable", "compulsory", "open-ended",
    "pacifica and atlantis", "plato", "republic",
    "justice benefits its possessor", "medical analogy",
    "how, and for whom", "common bad", "well-being",
    "liberal democratic", "if plato is right", "probably apocryphal",
    "before endorsing that doubt", "rather than an exhaustive explanation",
    "bilateral exercises of power", "know that others recognise them too",
    "independent needs", "common assets", "configured or modified",
    "difficult to believe both conflicting conceptions", "at a minimum",
    "does not harm those who follow it", "must be fundamentally defective",
    "inevitably harming some of those living under them"
)
for term in source_units:
    assert term in visible, f"Missing indispensable source point: {term}"

# Preserve source-attribution and uncertainty: no certainty inflation.
assert "before endorsing that doubt" in visible
assert "rather than an exhaustive explanation of political identity" in visible
assert "if plato is right" in visible
assert "its more detailed consideration follows beyond this assigned extract" in visible
assert "in the later tradition, the state is a" in visible
assert "must be fundamentally defective" in visible
assert "inevitably harming some" in visible
assert "Pacifica and Atlantis" in unescape(body)
for invented in ("Pacifica is egalitarian", "Atlantis enforces a caste system"):
    assert invented not in body, f"Unsupported detail inserted: {invented}"

for aid in ("box concept", "box definition", "box highyield", "box mistake",
            "box memory", "analogy", "tbl-wrap", "comparison",
            "concept-rel", "golden-quote"):
    assert f'class="{aid}"' in body, aid
for retired in ("box tip", "checkpoint", "hierarchy"):
    assert f'class="{retired}"' not in body, retired

def plain(fragment):
    return " ".join(unescape(re.sub(r"<[^>]+>", "", fragment)).split())

def words(fragment):
    return sum(any(c.isalnum() for c in word) for word in plain(fragment).split())

front=chapter[:chapter.index('<div class="chapter-body">')]
roadmap=re.findall(r"<li>([\s\S]*?)</li>",front)
assert len(roadmap)==6 and all(7<=words(p)<=15 and p.startswith("<strong>") for p in roadmap)
limits={"concept":75,"definition":40,"mistake":35,"highyield":40,"memory":30}
counts={k:[] for k in limits}
mem=[]
for kind, label, payload in re.findall(r'<div class="box (concept|definition|mistake|highyield|memory)"><div class="box-label">([\s\S]*?)</div>([\s\S]*?)</div>', body):
    paras=re.findall(r"<p>([\s\S]*?)</p>",payload)
    counts[kind].append(sum(words(p) for p in paras))
    assert paras and counts[kind][-1]<=limits[kind], (kind,counts[kind][-1])
    if kind=="definition":
        assert 1<=len(paras)<=2 and all(words(p)<=20 for p in paras)
    if kind=="memory":
        mem.append((primary_text(label).removeprefix("MMemory — "),primary_text(paras[0])))
assert len(counts["concept"])==1 and counts["concept"][0]>=40
assert {k:len(v) for k,v in counts.items()}=={"concept":1,"definition":2,"mistake":1,"highyield":2,"memory":5},counts
assert mem==[(primary_text(a),primary_text(b)) for a,b in re.findall(r"<li><b>(.*?)</b><span>(.*?)</span></li>",revision)]
for term,definition in re.findall(r'<div class="kd-term">(.*?)</div><div class="kd-def">(.*?)</div>',revision):
    assert words(term+" "+definition)<=20,term
assert body.count('class="analogy"')==2 and "Source Analogy — Plato's Medical Comparison" in body
for region,shapes in ((body,[(3,3),(3,3),(3,2),(3,3),(3,3)]),(revision,[(2,5)])):
    tables=re.findall(r'<table class="comparison">([\s\S]*?)</table>',region)
    assert len(tables)==len(shapes)
    for table,(ncols,nrows) in zip(tables,shapes):
        assert "<caption>" in table and table.count('scope="col"')==ncols
        assert table.count('scope="row"')==nrows
        assert all(words(cell)<=20 for cell in re.findall(r'<t[dh](?: [^>]*)?>([\s\S]*?)</t[dh]>',table))
archive=(ROOT/"src/archive/pre-redevelopment-2026-11-21/dossier-2.1.2-before-2026-12-01-study-aid-refinement.html").read_bytes()
assert hashlib.sha1(f"blob {len(archive)}\0".encode()+archive).hexdigest()=="06d16e069e766b557335b8e918f0cc81a1e77b77"

headings = ("Chapter Summary", "One-Page Revision Sheet", "Key Definitions",
            "Key Table", "Memory Aids Collected", "Possible Examination Questions")
indexes = [revision.index(x) for x in headings]
assert indexes == sorted(indexes)
assert revision.count('<h2 class="endh">') == 6
assert '<table class="comparison">' in revision
for item in ("Short Answer", "Long Answer", "Comparison", "Conceptual", "Application"):
    assert f'<div class="examq-cat">{item}</div>' in revision

manifest = json.loads((ROOT/"src/reading_companions.json").read_text(encoding="utf-8"))
cues = [x for x in manifest["companions"] if x["chapter"] == "ch2-1-2"]
assert len(cues) == 12
assert all(x["source"]["author"] == "Colin Bird" for x in cues)
assert all(all(1 <= pg <= 10 for pg in x["source"]["printedPages"]) for x in cues)
assert all(x.get("simple") and x.get("why_here") and x.get("remember") for x in cues)
for cue in cues:
    if cue.get("sourceDepthId"):
        assert body.count('id="' + cue["sourceDepthId"] + '"') == 1

chapters = "\n".join(p.read_text(encoding="utf-8") for p in sorted(
    (ROOT/"src/chapters").glob("subtopic-*.html")))
assert len(re.findall(r'<section class="chapter(?: [^"]+)?" id="ch\d',chapters)) == 62
print(f"PASS Bird 2.1.2: 10-page source coverage, qualified classical argument, "
      f"12 contextual cues, 6 adjacent Depth disclosures, six revision blocks, "
      f"62 chapters; prose={n['prose']}, aids={n['aids']}, depth={n['depth']}")
