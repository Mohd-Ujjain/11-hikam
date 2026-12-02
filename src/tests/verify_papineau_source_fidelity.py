#!/usr/bin/env python3
"""Papineau 1.1.3 editorial integrity and adopted concise-format regression.

Primary-source judgments are documented separately in the editorial coverage
register; automated checks prevent loss of verified structures/claims.
"""
from __future__ import annotations
from html import unescape
from html.parser import HTMLParser
from pathlib import Path
import json
import re
import hashlib

ROOT = Path(__file__).resolve().parents[2]
source = (ROOT / "src/chapters/subtopic-1-1.html").read_text(encoding="utf-8")
begin = source.index('<section class="chapter" id="ch1-1-3"')
end = source.index('<section class="chapter" id="ch1-1-4"', begin)
chapter = source[begin:end]
start_body = chapter.index('<div class="chapter-body">')
end_body = chapter.index('<nav class="chapter-endnav"', start_body)
body = chapter[start_body:end_body]
revision = chapter[chapter.index('<div class="end-block">'):]

class CountLayers(HTMLParser):
    classes = {"box", "analogy", "tbl-wrap", "golden-quote", "checkpoint",
               "section-objective", "concept-rel", "hierarchy"}
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.stack = []
        self.counts = {"prose":0, "aids":0, "depth":0}
    def handle_starttag(self, tag, attrs):
        props = dict(attrs)
        classes = set(props.get("class", "").split())
        depth = "hikam-source-depth-inline" in classes
        aid = bool(self.classes.intersection(classes))
        self.stack.append((tag, depth, aid))
    def handle_endtag(self, tag):
        for i in range(len(self.stack)-1, -1, -1):
            if self.stack[i][0] == tag:
                self.stack = self.stack[:i]
                break
    def handle_data(self, text):
        words = [w for w in text.split() if any(c.isalnum() for c in w)]
        if any(depth for _,depth,_ in self.stack):
            self.counts["depth"] += len(words)
        elif any(aid for _,_,aid in self.stack):
            self.counts["aids"] += len(words)
        else:
            self.counts["prose"] += len(words)

parser = CountLayers()
parser.feed(body)
counts = parser.counts
# Strict user-approved ceilings; meaningful headings and labels included.
assert 0 < counts["prose"] <= 850, counts
assert 0 < counts["aids"] <= 1150, counts
assert counts["prose"] + counts["aids"] <= 2000 and counts["depth"] > 0, counts
assert counts["depth"] > 300, "Further source details not retained"
assert 'id="ch1-1-3" style="--hue:248;"' in chapter
assert 'Original author: <strong>David Papineau</strong>' in chapter
assert 'Blackwell Companion to Philosophy' in chapter
assert "In This Chapter — Two Questions About Science" in chapter
assert len(re.findall(r'<h3 class="subsec">', body)) == 15
assert len(re.findall(r'<details class="hikam-source-depth-inline"', body)) == 18
assert len(re.findall(r' class="hikam-source-depth-item"', body)) == 18

# The three source quotations are exact excerpts from printed pp. 286, 288, 306.
for quote in [
    "The epistemologists wonder whether we should believe what the scientists tell us.",
    "A single contrary example suffices for a conclusive disproof",
    "consequences of those propositions which we should take as axioms",
]:
    assert quote in unescape(body), f"Missing original quotation: {quote}"

# Required source moves must be intelligible before opening optional details.
visible = re.sub(r'<details class="hikam-source-depth-inline"[\s\S]*?</details>', "", body)
visible_plain = unescape(re.sub(r'<[^>]+>', " ", visible)).lower()
for term in [
    "induction", "popper", "bayesian", "positive knowledge", "realists",
    "instrumentalists", "hanson", "kuhn", "feyerabend",
    "underdetermination", "duhem", "meta-induction",
    "naturalized epistemology", "hypothetical prescription",
    "covering-law", "flagpole", "ramsey", "armstrong",
    "causal direction", "reichenbach", "smoking",
    "barometer", "screening off", "propensity",
    "measurement problem", "teleological", "token",
]:
    assert term in visible_plain, f"Source argument not taught visibly: {term}"

# Existing chapter pedagogical formats remain distinct.
for cls in ['box concept', 'box definition', 'box mistake', 'box highyield',
            'box memory', 'analogy', 'tbl-wrap', 'comparison',
            'concept-rel', 'golden-quote']:
    assert f'class="{cls}"' in body, f"Missing established study aid: {cls}"
for phrase in ("positive knowledge", "pure research", "established truth", "suitable range",
               "separate justification", "semantic instrumentalism", "inconclusive",
               "shared by the competing", "equally well supported", "adequate versus inadequate evidence",
               "whether the circularity is vicious remains open", "inductive–statistical",
               "non-humean", "simultaneous", "probability-raising", "presence and absence",
               "statistical inference from finite samples", "hidden-variable", "many-worlds",
               "past selection", "sui generis"):
    assert phrase in " ".join(visible_plain.split()), phrase
for retired in ("box tip","checkpoint","hierarchy"):
    assert f'class="{retired}"' not in body
blocks = re.findall(r'<details class="hikam-source-depth-inline"[\s\S]*?</details>', body)
assert len(blocks)==18
for block in blocks:
    assert " open" not in block.split(">",1)[0]
    assert body[:body.index(block)].rstrip().endswith("</p>")
    assert "David Papineau" in block and "hikam-source-depth-citation" in block

def flat(fragment):
    return " ".join(unescape(re.sub(r"<[^>]+>","",fragment)).split())

def words(fragment):
    return sum(any(c.isalnum() for c in w) for w in flat(fragment).split())

front = chapter[:chapter.index('<div class="chapter-body">')]
roadmap = re.findall(r"<li>([\s\S]*?)</li>",front)
assert len(roadmap)==4 and all(7<=words(x)<=15 and x.startswith("<strong>") for x in roadmap)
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
assert {k:len(v) for k,v in inventory.items()}=={"concept":1,"definition":9,"mistake":2,"highyield":3,"memory":3},inventory
assert 40<=inventory["concept"][0]<=75
assert mem==[(flat(a),flat(b)) for a,b in re.findall(r"<li><b>(.*?)</b><span>(.*?)</span></li>",revision)]
for term,definition in re.findall(r'<div class="kd-term">(.*?)</div><div class="kd-def">(.*?)</div>',revision):
    assert words(term+" "+definition)<=20,term
assert body.count('class="analogy"')==4
assert "Source Example — Sodium and Potassium (pp. 286–287)" in body
assert "Source worked example — Papineau’s Dutch Book (p. 293)" in visible
assert "Source example — Papineau’s barometer and rain (pp. 307–308)" in visible
assert "Source Illustration — Müller–Lyer (Figure 9.1, p. 296)" in body
assert body.count('class="concept-rel"')==1
assert body.count('class="golden-quote"')==3
assert "P(H|E) = P(H) × P(E|H) / P(E)" in body
assert "P(B|A) &lt; P(B)" in body and body.count("Source-text note:")==2
for region,shapes in ((body,[[3,3],[3,4],[3,4],[3,3],[3,4],[3,4],[3,3],[3,4]]),(revision,[(3,6)])):
    tables=re.findall(r'<table class="comparison">([\s\S]*?)</table>',region)
    assert len(tables)==len(shapes)
    for table,(ncols,nrows) in zip(tables,shapes):
        assert "<caption>" in table and table.count('scope="col"')==ncols and table.count('scope="row"')==nrows
        assert all(words(cell)<=20 for cell in re.findall(r'<t[dh](?: [^>]*)?>([\s\S]*?)</t[dh]>',table))
archive=(ROOT/"src/archive/pre-redevelopment-2026-11-21/dossier-1.1.3-before-2026-12-01-study-aid-refinement.html").read_bytes()
assert hashlib.sha1(f"blob {len(archive)}\0".encode()+archive).hexdigest()=="8876cec6816cb37e5237d890960a2d094da4ffbe"
new_archive=(ROOT/"src/archive/pre-redevelopment-2026-11-21/dossier-1.1.3-before-2026-12-01-concise-correction.html").read_bytes()
assert hashlib.sha1(f"blob {len(new_archive)}\0".encode()+new_archive).hexdigest()=="7413057afe5855739bacad8b087346fe926a00a6"
assert revision.count('<h2 class="endh">')==6
assert revision.count('class="examq-cat"')==5
assert all(x.get("simple") and x.get("why_here") and x.get("remember") for x in json.loads((ROOT/"src/reading_companions.json").read_text(encoding="utf-8"))["companions"] if x["chapter"]=="ch1-1-3")
print("PASS: bounded aid inventory",inventory,"max table cell",max(words(c) for c in re.findall(r'<t[dh](?: [^>]*)?>([\s\S]*?)</t[dh]>',chapter)))

revision_heads = [
    "Chapter Summary", "One-Page Revision Sheet", "Key Definitions",
    "Key Table", "Memory Aids Collected", "Possible Examination Questions"
]
positions = [revision.index(s) for s in revision_heads]
assert positions == sorted(positions)
for category in ["Short Answer","Long Answer","Comparison","Conceptual","Application"]:
    assert f'<div class="examq-cat">{category}</div>' in revision
assert '<table class="comparison">' in revision, "Revision Key Table must be independent"
assert 'No Miracles Argument' not in chapter, "Unverified external label remains"

manifest = json.loads((ROOT/"src/reading_companions.json").read_text(encoding="utf-8"))
papineau = [x for x in manifest["companions"] if x["chapter"] == "ch1-1-3"]
assert len(papineau) == 12
assert all(x["source"]["author"] == "David Papineau" for x in papineau)
assert all(all(286 <= p <= 315 for p in x["source"]["printedPages"]) for x in papineau)
all_sources = '\n'.join(p.read_text(encoding="utf-8")
                        for p in sorted((ROOT/"src/chapters").glob("subtopic-*.html")))
assert len(re.findall(r'<section class="chapter(?: [^"]+)?" id="ch\d', all_sources)) == 62

print("PASS: Papineau source structure; 62 chapters; 15 subsections; "
      f"{len(papineau)} contextual cues; prose={counts['prose']}, "
      f"aids={counts['aids']}, optional-depth={counts['depth']} words; "
      "all six revision zones preserved.")
