#!/usr/bin/env python3
"""Regress the source-led James Kellenberger 3.1.1 Philosophy and Religion reading."""
from __future__ import annotations

import json
import re
from html import unescape
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "src"
source = (SRC / "chapters/subtopic-3-1.html").read_text(encoding="utf-8")
start = source.index('<section class="chapter" id="ch3-1-1"')
end = source.index("\n</section>", start) + len("\n</section>")
chapter = source[start:end]
assert source.count('id="ch3-1-1"') == 1
assert chapter.startswith('<section class="chapter" id="ch3-1-1" style="--hue:228;">')
assert '<h1 class="chapter-title">Introduction: Philosophy and Religion</h1>' in chapter
assert "James Kellenberger" in chapter
assert "Introduction to Philosophy of Religion" in chapter
assert "Routledge" in chapter
assert "supplied PDF pp. 2–6" in chapter
assert "Philosophy and Religion: The Human Imperative" not in chapter
assert "Source: Course Brief" not in chapter
assert chapter.count('class="end-block"') == 1
assert chapter.count('<h2 class="endh">') == 6
assert chapter.count('class="examq-cat"') == 5
assert chapter.count('<h2 class="sec">') == 7

main = chapter[chapter.index('<div class="chapter-body">'):chapter.index('<nav class="chapter-endnav"')]
depth = list(re.finditer(r'<details class="hikam-source-depth-inline"[\s\S]*?</details>', main))
assert len(depth) == 7
counts = [int(re.search(r'data-depth-count="(\d+)"', d.group()).group(1)) for d in depth]
assert counts == [2, 1, 2, 1, 2, 1, 2], counts
assert main.count('class="hikam-source-depth-item"') == 11
assert main.count('class="hikam-source-depth-citation"') == 11
for d in depth:
    assert main[:d.start()].rstrip().endswith("</p>"), "Source Depth not immediately after its paragraph"
    assert ' open' not in d.group().split('>', 1)[0], "Source Depth must start closed"
    assert "James Kellenberger" in d.group() and "PDF p" in d.group()
    assert not re.search(r'supplied PDF p(?:p)?\. [^.<]*\b[789]\b', d.group()), "Source page outside range"

visible = re.sub(r'<details class="hikam-source-depth-inline"[\s\S]*?</details>', "", main)
plain = unescape(re.sub(r'<[^>]+>', ' ', visible))
plain = ' '.join(plain.split())
required = (
    "agnostic", "atheist", "do not or cannot know", "withholds belief",
    "scientific laws", "free choice", "reasonable", "unreasonable",
    "Do they prove God exists?", "religious belief", "Chapter",
    "evil", "all-good", "all-powerful", "natural", "moral",
    "burning bush", "Exodus", "scriptur", "morality", "Do not lie",
    "merciful", "Father", "Mother", "Religious Realism",
    "transcendent being", "nonrealism", "if nonrealists",
    "theism", "monotheistic", "polytheistic", "non-theistic",
    "Gautama Buddha", "five religious traditions", "sensibilities",
    "clarity", "balance", "against", "not used to settle disputes",
)
lower=plain.casefold()
assert all(x.casefold() in lower for x in required), [x for x in required if x.casefold() not in lower]

AIDS = {"box", "section-objective", "tbl-wrap", "hierarchy", "checkpoint",
        "concept-rel", "analogy", "golden-quote"}
class WordPool(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.tags=[]
        self.words={"prose":0, "aids":0}
    def handle_starttag(self, tag, attrs):
        if tag not in {"br","hr","img","input","meta","link"}:
            classes=set(dict(attrs).get("class", "").split())
            self.tags.append((tag, bool(classes & AIDS)))
    def handle_endtag(self, tag):
        for i in range(len(self.tags)-1,-1,-1):
            if self.tags[i][0] == tag:
                self.tags=self.tags[:i]
                return
    def handle_data(self, value):
        n=len(re.findall(r"[^\W_]+(?:['’\-][^\W_]+)*", value, re.UNICODE))
        k="aids" if any(flag for _,flag in self.tags) else "prose"
        self.words[k] += n
wc=WordPool()
wc.feed(visible)
w=wc.words
assert 650 <= w["prose"] <= 850, w
assert 850 <= w["aids"] <= 1150, w
assert 1500 <= sum(w.values()) <= 2000, w

manifest=json.loads((SRC/"reading_companions.json").read_text(encoding="utf-8"))
items=[x for x in manifest["companions"] if x["chapter"]=="ch3-1-1"]
assert len(items)==12 and len({x["id"] for x in items})==12
assert all(x["source"]["author"]=="James Kellenberger"
           and x.get("simple") and x.get("why_here") and x.get("remember")
           and all(2 <= p <= 6 for p in x["source"]["printedPages"])
           for x in items)
toc=(SRC/"main.html").read_text(encoding="utf-8")
assert '<span class="tt">Introduction: Philosophy and Religion</span><span class="ts">Kellenberger</span>' in toc
coverage=(SRC/"docs/editorial/READING_3_1_1_KELLENBERGER_PHILOSOPHY_RELIGION_SOURCE_COVERAGE.md").read_text(encoding="utf-8")
assert "James Kellenberger" in coverage and "PDF pages" in coverage
assert "e684148b7b500c424830aecbb5264f21bf88e768" in coverage
print(f"PASS: Kellenberger five-page source audit, author attribution, original archive, 12 companions, 11 source records, all revisions, main={w['prose']}, aids={w['aids']}, total={sum(w.values())}")

# 29 November binding roles and source-centered construction.
def count(value):
    from html import unescape
    return sum(any(c.isalnum() for c in token) for token in unescape(re.sub(r'<[^>]*>', ' ', value)).split())
assert visible.split('<div class="chapter-body">',1)[1].lstrip().startswith('<div class="box concept">')
assert visible.count('class="box concept"') == 1
assert 'class="checkpoint"' not in visible and 'class="box tip"' not in visible
assert visible.count('<table class="comparison">') == 5
for role, lo, hi in [('concept',40,75),('definition',1,40),('highyield',1,40),('mistake',1,35),('memory',1,30)]:
    for value in re.findall(r'<div class="box '+role+r'">.*?</div>(.*?)</div>',visible,re.S):
        assert lo<=count(value)<=hi,(role,count(value))
        if role=='definition':
            entries=re.findall(r'<p>(.*?)</p>',value,re.S)
            assert 1<=len(entries)<=2 and all(count(e)<=20 for e in entries)
assert visible.count('class="analogy"')==1 and visible.count("EL10 — ")==1
for term, definition in re.findall(r'<div class="kd-term">(.*?)</div><div class="kd-def">(.*?)</div>',chapter,re.S):
    assert count(term+' '+definition)<=20,(term,count(term+' '+definition))
for cell in re.findall(r'<t[dh](?: [^>]*)?>(.*?)</t[dh]>',chapter,re.S):
    assert count(cell)<=10,(count(cell),cell)
for table in re.findall(r'<table class="comparison">.*?</table>',chapter,re.S):
    assert '<caption>' in table and 'scope="row"' in table and 'scope="col"' in table
roadmap=re.search(r'<div class="in-this-chapter">.*?<ol>(.*?)</ol>',chapter,re.S)[1]
for point in re.findall(r'<li>(.*?)</li>',roadmap,re.S):
    assert point.startswith('<b>') and 7<=count(point)<=15
for group in re.findall(r'<ul class="memlist">(.*?)</ul>',chapter,re.S):
    assert all(count(v)<=30 for v in re.findall(r'<li>(.*?)</li>',group,re.S))
for item in items:
    for field in ('passage','simple','why_here','remember','explanation','added_value','title'):
        assert 'Kellenberger' not in item[field],(item['id'],field)
student=chapter.split('<div class="chapter-body">',1)[1]
student=re.sub(r'<cite>.*?</cite>|<p class="hikam-source-depth-citation">.*?</p>','',student,flags=re.S)
student=re.sub(r'<span class="ekick">.*?</span>|<div class="rev-item"><b>Author and reading</b>.*?</div>','',student,flags=re.S)
assert 'Kellenberger' not in student
predecessor=(SRC/'archive/pre-redevelopment-2026-11-21/dossier-3.1.1-before-2026-11-29-study-aid-refinement.html').read_bytes()
assert predecessor.startswith(b'<section class="chapter" id="ch3-1-1"') and predecessor.endswith(b'</section>')
assert re.findall(rb'<section class="hikam-source-depth-item" id="([^"]+)"',predecessor)==re.findall(rb'<section class="hikam-source-depth-item" id="([^"]+)"',chapter.encode())
print('PASS: 3.1.1 bounded roles, scoped tables, direct-exposition candidate guard and predecessor')
