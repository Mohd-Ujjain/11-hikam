#!/usr/bin/env python3
"""Source, pedagogy, disclosure and revision checks for Critchley 1.1.5."""
from __future__ import annotations

from html import unescape
from html.parser import HTMLParser
from pathlib import Path
import json
import re
import hashlib

ROOT = Path(__file__).resolve().parents[2]
source = (ROOT / "src/chapters/subtopic-1-1.html").read_text(encoding="utf-8")
start = source.index('<section class="chapter" id="ch1-1-5"')
chapter = source[start:source.index('\n</section>',start)+11]
body = chapter[chapter.index('<div class="chapter-body">'):chapter.index('<nav class="chapter-endnav"')]
revision = chapter[chapter.index('<div class="end-block">'):]

class LayerCounter(HTMLParser):
    aid_names = {"box", "analogy", "tbl-wrap", "golden-quote", "checkpoint",
                 "section-objective", "concept-rel", "hierarchy", "historical-timeline"}
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.stack = []
        self.counts = {"prose": 0, "aids": 0, "depth": 0}
    def handle_starttag(self, tag, attrs):
        classes = set(dict(attrs).get("class", "").split())
        self.stack.append((tag, "hikam-source-depth-inline" in classes,
                           bool(self.aid_names & classes)))
    def handle_endtag(self, tag):
        for i in range(len(self.stack)-1,-1,-1):
            if self.stack[i][0] == tag:
                self.stack = self.stack[:i]
                break
    def handle_data(self, text):
        n = sum(any(c.isalnum() for c in word) for word in text.split())
        category = ("depth" if any(x[1] for x in self.stack)
                    else "aids" if any(x[2] for x in self.stack) else "prose")
        self.counts[category] += n

counter = LayerCounter()
counter.feed(body)
c = counter.counts
# Strict user-approved maximums; full visible text includes meaningful labels and headings.
assert 0 < c["prose"] <= 850, c
assert 0 < c["aids"] <= 1150, c
assert c["prose"] + c["aids"] <= 2000 and c["depth"] > 0, c

assert 'id="ch1-1-5" style="--hue:288;"' in chapter
assert "Simon Critchley" in chapter
assert 'The Gap Between Knowledge and Wisdom' in chapter
assert body.count('class="hikam-source-depth-inline"') == 12
assert body.count('class="hikam-source-depth-item"') == 12
blocks = list(re.finditer(r'<details class="hikam-source-depth-inline"[\s\S]*?</details>', body))
assert len(blocks) == 12
for b in blocks:
    assert " open" not in b.group(0).split(">",1)[0]
    assert body[:b.start()].rstrip().endswith("</p>"), "Depth must directly follow a prose paragraph"
    assert "Simon Critchley" in b.group(0)
    assert "hikam-source-depth-citation" in b.group(0)

visible = unescape(re.sub(r"<[^>]+>", " ",
    re.sub(r'<details class="hikam-source-depth-inline"[\s\S]*?</details>', "", body))).lower()
for term in (
    "socrates", "aristotle", "stoics", "polis", "contemplation",
    "the unlived life", "party", "folk psychology", "scientia",
    "theoros", "epistemology", "locke", "under-labourer",
    "naturalistic ontology", "evolutionary epistemology",
    "not an explanatory gap", "felt gap", "affluence", "brecht",
    "nihilism", "teleological", "final cause", "descartes", "pascal",
    "disenchantment", "weber", "scientism", "obscurantism",
    "serbian nationalism", "mill", "hegel", "nietzsche", "marx",
    "freud", "heidegger", "sartre", "camus", "levinas",
    "wittgenstein", "not sufficient", "necessary condition",
):
    assert term in unescape(re.sub(r"<[^>]+>", " ", body)).lower(), f"Missing assigned-source topic: {term}"
for term in ("socrates", "aristotle", "stoics", "polis", "tackle", "empirical verification", "theoros", "under-labourer", "evolutionary epistemology", "not an explanatory gap", "felt gap", "nihilism", "affluent", "scientism", "obscurantism", "teleological", "final cause", "descartes", "pascal", "weber", "disenchantment", "middle path", "hegel", "nietzsche", "marx", "freud", "heidegger", "sartre", "camus", "levinas", "wittgenstein", "not sufficient", "necessary condition"):
    assert term in visible, f"Essential visible topic missing: {term}"

for text in (
    "Philosophers become janitors in the Crystal Palace of the sciences.",
    "The eternal silence of infinite spaces fills me with dread.",
    "the one doctrine is accused of making men beasts, the other lunatics",
):
    assert text.lower() in visible, f"Source quotation absent: {text}"

for aid in ("box concept", "box definition", "box highyield", "box mistake",
            "box memory", "analogy", "tbl-wrap", "comparison", "concept-rel",
            "golden-quote"):
    assert f'class="{aid}"' in body, f"Study aid absent: {aid}"

for phrase in ("nearly all later ancient philosophers", "for much ancient philosophy", "should at least tackle", "would still seem irrelevant", "perhaps especially", "may need", "some contemporary continental philosophy", "integration, or attempted integration", "the dilemma seems intractable", "middle path remains", "might be therapeutic", "not sufficient", "should be a necessary condition"):
    assert phrase in " ".join(visible.split()), phrase
for retired in ("box tip", "checkpoint", "hierarchy"):
    assert f'class="{retired}"' not in body

def plain(fragment):
    return " ".join(unescape(re.sub(r"<[^>]+>", "", fragment)).split())

def words(fragment):
    return sum(any(c.isalnum() for c in w) for w in plain(fragment).split())

front=chapter[:chapter.index('<div class="chapter-body">')]
roadmap=re.findall(r"<li>([\s\S]*?)</li>",front)
assert len(roadmap)==5 and all(7<=words(x)<=15 and x.startswith("<strong>") for x in roadmap)
limits={"concept":75,"definition":40,"mistake":35,"highyield":40,"memory":30}
counts={k:[] for k in limits}
mem=[]
for kind,label,payload in re.findall(r'<div class="box (concept|definition|mistake|highyield|memory)"><div class="box-label">([\s\S]*?)</div>([\s\S]*?)</div>',body):
    paras=re.findall(r"<p>([\s\S]*?)</p>",payload)
    counts[kind].append(sum(words(x) for x in paras))
    assert paras and counts[kind][-1]<=limits[kind],(kind,counts[kind][-1])
    if kind=="definition":
        assert 1<=len(paras)<=2 and all(words(x)<=20 for x in paras)
    if kind=="memory":
        mem.append((plain(label).removeprefix("MMemory — "),plain(paras[0])))
assert {k:len(v) for k,v in counts.items()}=={"concept":1,"definition":4,"mistake":1,"highyield":1,"memory":2},counts
assert 40<=counts["concept"][0]<=75
assert mem==[(plain(a),plain(b)) for a,b in re.findall(r"<li><b>(.*?)</b><span>(.*?)</span></li>",revision)]
for term,definition in re.findall(r'<div class="kd-term">(.*?)</div><div class="kd-def">(.*?)</div>',revision):
    assert words(term+" "+definition)<=20,term
assert "Source Example — The Appendix (PDF p. 4)" in body and body.count("EL10 — ")==1
assert body.count('class="analogy"')==2 and body.count('class="concept-rel"')==1
for region,shapes in ((body,[(2,2),(3,3),(3,2),(3,3),(2,8)]),(revision,[(2,3)])):
    tables=re.findall(r'<table class="comparison">([\s\S]*?)</table>',region)
    assert len(tables)==len(shapes)
    for table,(ncols,nrows) in zip(tables,shapes):
        assert "<caption>" in table and table.count('scope="col"')==ncols and table.count('scope="row"')==nrows
        assert all(words(cell)<=20 for cell in re.findall(r'<t[dh](?: [^>]*)?>([\s\S]*?)</t[dh]>',table))
archive=(ROOT/"src/archive/pre-redevelopment-2026-11-21/dossier-1.1.5-before-2026-12-01-study-aid-refinement.html").read_bytes()
assert hashlib.sha1(f"blob {len(archive)}\0".encode()+archive).hexdigest()=="c8c70daa3c7d510e2c5cc801961fc617157832d9"

headings = ("Chapter Summary", "One-Page Revision Sheet", "Key Definitions",
            "Key Table", "Memory Aids Collected", "Possible Examination Questions")
indexes = [revision.index(x) for x in headings]
assert indexes == sorted(indexes)
assert revision.count('<h2 class="endh">') == 6
assert '<table class="comparison">' in revision, "Key Table must stand alone"
for group in ("Short Answer", "Long Answer", "Comparison", "Conceptual", "Application"):
    assert f'<div class="examq-cat">{group}</div>' in revision

manifest = json.loads((ROOT / "src/reading_companions.json").read_text(encoding="utf-8"))
items = [x for x in manifest['companions'] if x['chapter'] == 'ch1-1-5']
assert len(items) == 9
assert all(x['source']['author'] == 'Simon Critchley' for x in items)
assert all(all(1 <= pg <= 8 for pg in x['source']['printedPages']) for x in items)
assert all(x.get('simple') and x.get('why_here') and x.get('remember') for x in items)
print(f"PASS: Critchley 1.1.5 source coverage, nine contextual cues, 12 closed "
      f"adjacent Source Depth groups (12 records), six independent revision sections; "
      f"prose={c['prose']}, aids={c['aids']}, depth={c['depth']} words")
