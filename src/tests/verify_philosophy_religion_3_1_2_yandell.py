#!/usr/bin/env python3
"""Regress Yandell's excerpt, archive and established study layers."""
from html.parser import HTMLParser
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "src"
source = (SRC / "chapters/subtopic-3-1.html").read_text()
start = source.index('<section class="chapter" id="ch3-1-2"')
end = source.index("\n</section>", start) + len("\n</section>")
chapter = source[start:end]
assert chapter.startswith('<section class="chapter" id="ch3-1-2" style="--hue:248;">')
assert chapter.count('class="endh"') == 6
assert chapter.count('class="examq-cat"') == 5
assert chapter.count('class="hikam-source-depth-item"') == 12
assert chapter.count('class="hikam-source-depth-citation"') == 12
assert chapter.count('class="hikam-source-depth-inline"') == 10
assert chapter.count('class="end-block"') == 1
assert '<div class="examq-cat">Application</div>' in chapter
assert chapter.count('Keith E. Yandell') >= 12
assert 'href="#ch3-1-3"' in chapter
assert 'Course Brief' not in chapter and 'Most monotheists' not in chapter
main = chapter.split('<div class="chapter-body">', 1)[1].split('<nav class="chapter-endnav"', 1)[0]
depth = list(re.finditer(r'<details class="hikam-source-depth-inline"[\s\S]*?</details>', main))
assert len(depth) == 10
assert [int(re.search(r'data-depth-count="(\d+)"', d.group()).group(1)) for d in depth] == [1,2,1,1,2,1,1,1,1,1]
for d in depth:
    assert main[:d.start()].rstrip().endswith("</p>"), "Source Depth must follow its paragraph"
    assert " open" not in d.group().split(">", 1)[0]
    assert "Keith E. Yandell" in d.group()
visible = re.sub(r'<details class="hikam-source-depth-inline"[\s\S]*?</details>', '', main)
for claim in ('construction and assessment of categorial systems',
              'Edmund Gettier', 'self-refuting and self-contradictory',
              'false or meaningless', 'failure of intellectual nerve',
              'necessarily exists independently', 'false modal proposition is necessarily false',
              'This does not decide which modal account of God is true',
              'CG*', 'Contingent atheism', 'Weak providence', 'probabilistic'):
    assert claim in visible or claim in chapter, claim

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
wc = WordPool()
wc.feed(visible)
words = wc.words
# The canonical planning bands are source-proportionate, not hard caps.
# Preserve the exact current predecessor and count only the authorized new EL10.
previous = (SRC / "archive/pre-el10-restoration-2026-12-02/dossier-3.1.2.html").read_text()
previous_body = previous.split('<div class="chapter-body">',1)[1].split('<nav class="chapter-endnav"',1)[0]
prior = WordPool()
prior.feed(re.sub(r'<details class="hikam-source-depth-inline"[^>]*>[\s\S]*?</details>', "", previous_body))
source_predecessor=(SRC/"archive/pre-source-analogy-restoration-2026-12-02/dossier-3.1.2.html").read_text()
source_predecessor_body=source_predecessor.split('<div class="chapter-body">',1)[1].split('<nav class="chapter-endnav"',1)[0]
pre_source=WordPool()
pre_source.feed(re.sub(r'<details class="hikam-source-depth-inline"[^>]*>[\s\S]*?</details>', "", source_predecessor_body))
assert pre_source.words == {"prose":prior.words["prose"], "aids":prior.words["aids"]+32}, (prior.words,pre_source.words)
assert "Source thought experiment — Yandell’s Tim, Tom and Tex (pp. 91–92)" in visible
print("Source-proportionate planning variance; exact predecessor plus one bounded EL10:", words)
m = json.loads((SRC / "reading_companions.json").read_text())
items = [x for x in m["companions"] if x["chapter"] == "ch3-1-2"]
assert len(items) == 13 and all(x["source"]["author"] == "Keith E. Yandell" for x in items)
assert len({x["id"] for x in items}) == 13
assert all(x.get("simple") and x.get("why_here") and x.get("remember") for x in items)
assert {"h312-gettier", "h312-pluralism"} <= {x["id"] for x in items}
coverage = (SRC / "docs/editorial/READING_3_1_2_YANDELL_PHILOSOPHY_RELIGION_SOURCE_COVERAGE.md").read_text()
assert [int(x) for x in re.findall(r"^\| (\d+) \|", coverage, re.M)] == list(range(1, 24))
assert '<span class="ts">Yandell</span>' in (SRC / "main.html").read_text()
assert "3b7b5759a48f78e36f713feb992f014de762624e" in coverage
assert "c645f9a706db47be51f153ec910df8e327dcd3f6" in coverage
print("PASS: Yandell 3.1.2 source map, title, scope, companions, depth, revision; visible words:", words)

# 29 November binding roles and source-centered construction.
def count(value):
    from html import unescape
    return sum(any(c.isalnum() for c in token) for token in unescape(re.sub(r'<[^>]*>', ' ', value)).split())
assert visible.lstrip().startswith('<div class="box concept">')
assert visible.count('class="box concept"') == 1
assert 'class="checkpoint"' not in visible and 'class="box tip"' not in visible
assert visible.count('<table class="comparison">') == 6
for role, lo, hi in [('concept',40,75),('definition',1,40),('highyield',1,40),('mistake',1,35),('memory',1,30)]:
    for value in re.findall(r'<div class="box '+role+r'">.*?</div>(.*?)</div>',visible,re.S):
        assert lo<=count(value)<=hi,(role,count(value))
        if role=='definition':
            entries=re.findall(r'<p>(.*?)</p>',value,re.S)
            assert 1<=len(entries)<=2 and all(count(e)<=20 for e in entries)
el10_bodies = re.findall(r'<div class="analogy">(?:(?!<div class="analogy">)[\s\S])*?<div class="box-label">ELI?10[^<]*</div><p>(.*?)</p>',visible,re.S)
assert len(el10_bodies)==2 and all(20 <= count(value) <= 30 for value in el10_bodies)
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
        assert 'Yandell' not in item[field],(item['id'],field)
student=chapter.split('<div class="chapter-body">',1)[1]
student=re.sub(r'<cite>.*?</cite>|<p class="hikam-source-depth-citation">.*?</p>','',student,flags=re.S)
student=student.replace("Source thought experiment — Yandell’s Tim, Tom and Tex (pp. 91–92)", "")
assert 'Yandell' not in student
predecessor=(SRC/'archive/pre-redevelopment-2026-11-21/dossier-3.1.2-before-2026-11-29-study-aid-refinement.html').read_bytes()
assert predecessor.startswith(b'<section class="chapter" id="ch3-1-2"') and predecessor.endswith(b'</section>')
assert re.findall(rb'<section class="hikam-source-depth-item" id="([^"]+)"',predecessor)==re.findall(rb'<section class="hikam-source-depth-item" id="([^"]+)"',chapter.encode())
print('PASS: 3.1.2 bounded roles, scoped tables, direct-exposition candidate guard and predecessor')
