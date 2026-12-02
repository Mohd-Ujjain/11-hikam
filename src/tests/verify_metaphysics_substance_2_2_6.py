#!/usr/bin/env python3
"""Protect Lawson-Tancred's full-source 2.2.6 and the independent Ross credit."""
from __future__ import annotations

import hashlib
import json
import re
from html.parser import HTMLParser
from pathlib import Path
from regression_text import primary_text

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "src"
s = (SRC / "chapters/subtopic-2-2.html").read_text(encoding="utf-8")

def get_chapter(id: str) -> str:
    start = s.index(f'<section class="chapter" id="{id}"')
    end = s.index("\n</section>", start) + len("\n</section>")
    return s[start:end]

ross = get_chapter("ch2-2-5")
dossier = get_chapter("ch2-2-6")
assert "W. D. Ross" in ross and "Clarendon Press, 1924" in ross
assert "Hugh Lawson-Tancred" in dossier and "Penguin Classics, 1998" in dossier
assert "By W. D. Ross" in ross and "Hugh Lawson-Tancred, translator and introduction author" in dossier
assert "Author not identified in supplied excerpt" not in ross
assert "Metaphysics Companion" not in dossier
assert "The Architecture of Reality" not in dossier
assert 'style="--hue:208;"' in dossier
assert '<h1 class="chapter-title">Substance, Change and Intelligibility: An Introduction to Aristotle’s Metaphysics</h1>' in dossier
assert dossier.count('<h2 class="sec">') == 6
assert dossier.count('<h2 class="endh">') == 6
assert dossier.count('class="examq-cat"') == 5
assert dossier.count('class="end-block"') == 1
assert all(t in dossier for t in (
    "magnificent failures",
    "Heraclitus", "Parmenides", "Anaxagoras", "Democritus", "Nicomachus",
    "what exists, how it changes, and how it is understood",
    "Musicality requires a bearer",
    "formless", "primary matter", "hylemorphism",
    "to ti ēn einai", "what-it-was-to-be-that-thing",
    "species", "special substance", "thisness",
    "syllable", "circle segments", "universal",
    "M. L. Gill", "potential being within the actual whole",
    "Felix Grayeff", "Bekker numbers", "Kappa",
    "unmoved first mover", "preliminary translation",
)), "Required source unit missing from visible chapter, aids or optional detail"

main = dossier[dossier.index('<div class="chapter-body">'):dossier.index('<nav class="chapter-endnav"')]
details = list(re.finditer(r'<details class="hikam-source-depth-inline"[\s\S]*?</details>', main))
assert len(details) == 11
assert [int(re.search(r'data-depth-count="(\d+)"', d.group()).group(1)) for d in details] == [2,1,1,1,1,1,1,1,1,1,1]
assert main.count('class="hikam-source-depth-item"') == 12
assert main.count('class="hikam-source-depth-citation"') == 12
for d in details:
    assert main[:d.start()].rstrip().endswith("</p>"), "Source Depth should follow its prose"
    assert ' open' not in d.group().split('>',1)[0]
    assert "Hugh Lawson-Tancred" in d.group() and "PDF p" in d.group()
visible = re.sub(r'<details class="hikam-source-depth-inline"[\s\S]*?</details>', "", main)

AIDS = {"box", "section-objective", "tbl-wrap", "hierarchy", "checkpoint",
        "concept-rel", "analogy", "golden-quote"}
class WordPool(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.tags = []
        self.words = {"prose": 0, "aids": 0}
    def handle_starttag(self, tag, attrs):
        if tag not in {"br","hr","img","input","meta","link"}:
            classes = set(dict(attrs).get("class","").split())
            self.tags.append((tag,bool(classes & AIDS)))
    def handle_endtag(self, tag):
        for i in range(len(self.tags)-1,-1,-1):
            if self.tags[i][0]==tag:
                self.tags=self.tags[:i]
                return
    def handle_data(self, txt):
        n = len(re.findall(r"[^\W_]+(?:['’\-][^\W_]+)*", txt, re.UNICODE))
        k = "aids" if any(flag for _,flag in self.tags) else "prose"
        self.words[k]+=n
wc = WordPool()
wc.feed(visible)
w = wc.words
assert 650 <= w["prose"] <= 1000, w
assert 850 <= w["aids"] <= 1150, w
assert 1500 <= sum(w.values()) <= 2000, w

manifest = json.loads((SRC / "reading_companions.json").read_text(encoding="utf-8"))
items = [x for x in manifest["companions"] if x["chapter"] == "ch2-2-6"]
assert len(items)==13
assert len({x["id"] for x in items})==13
assert all(x["source"]["author"]=="Hugh Lawson-Tancred"
           and all(1<=p<=42 for p in x["source"]["printedPages"])
           and x.get("simple") and x.get("why_here") and x.get("remember")
           for x in items)
toc = (SRC / "main.html").read_text(encoding="utf-8")
assert '<span class="tt">Substance, Change and Intelligibility</span><span class="ts">Introduction</span>' in toc
coverage = (SRC / "docs/editorial/READING_2_2_6_LAWSON_TANCRED_METAPHYSICS_SOURCE_COVERAGE.md").read_text(encoding="utf-8")
assert "42 consecutive PDF pages" in coverage and "Hugh Lawson-Tancred" in coverage
assert "W. D. Ross" in coverage
print(f"PASS: Ross/Lawson-Tancred explicit authors, 42-page source map, 13 companions, 12 source records, six revisions; main={w['prose']}, aids={w['aids']}, total={sum(w.values())}")

# 29 November 2026: scoped source-led study aid / direct-exposition migration.
def unit_words(markup: str) -> int:
    text = re.sub(r"</(?:p|li)>", " ", markup)
    text = re.sub(r"<[^>]+>", "", text)
    return sum(1 for token in text.split() if any(c.isalnum() for c in token))

assert 'class="checkpoint"' not in main
assert 'class="exam-tip"' not in main
assert main.count('class="box concept"') == 1
assert main.count('class="box definition"') == 2
assert main.count('class="box memory"') == 4
assert main.count('class="box highyield"') == 1
assert len(re.findall(r'<table class="comparison">', visible)) == 8
for cell in re.findall(r'<t[dh](?: [^>]*)?>([\s\S]*?)</t[dh]>', dossier):
    assert unit_words(cell) <= 20, cell
for role, cap in [('concept', 75), ('definition', 40), ('highyield', 40), ('mistake', 35), ('memory', 30)]:
    for aid in re.findall(r'<div class="box ' + role + r'">[\s\S]*?</div>([\s\S]*?)</div>', visible):
        assert unit_words(aid) <= cap, (role, aid)
        if role == 'concept':
            assert unit_words(aid) >= 40
        if role == 'definition':
            entries = re.findall(r'<p>([\s\S]*?)</p>', aid)
            assert 1 <= len(entries) <= 2 and all(unit_words(entry) <= 20 for entry in entries)
for term, definition in re.findall(r'<div class="kd-term">([\s\S]*?)</div><div class="kd-def">([\s\S]*?)</div>', dossier):
    assert unit_words(term + " " + definition) <= 20, term
roadmap = re.search(r'<div class="in-this-chapter">[\s\S]*?<ol>([\s\S]*?)</ol>', dossier).group(1)
assert all(7 <= unit_words(item) <= 15 and item.startswith('<strong>') for item in re.findall(r'<li>([\s\S]*?)</li>', roadmap))
assert all('scope="row"' in table for table in re.findall(r'<table class="comparison">[\s\S]*?</table>', visible))
archive = (SRC / "archive/pre-redevelopment-2026-11-21/dossier-2.2.6-before-2026-11-29-study-aid-refinement.html").read_bytes()
assert hashlib.sha1(b"blob " + str(len(archive)).encode("ascii") + b"\0" + archive).hexdigest() == "98e931c9105aa49ebdee4ff2ec4d607351350427"
memory = re.findall(r'<div class="box memory">[\s\S]*?</div><p>([\s\S]*?)</p></div>', visible)
collected = re.search(r'<ul class="memlist">([\s\S]*?)</ul>', dossier).group(1)
collected_entries = re.findall(r'<li><b>[\s\S]*?</b>([\s\S]*?)</li>', collected)
assert len(memory) == len(collected_entries) == 4
assert list(map(primary_text, memory)) == list(map(primary_text, collected_entries))
print("PASS: 2.2.6 bounded aid roles, semantic table headers, roadmap, retained source and revision contracts")
