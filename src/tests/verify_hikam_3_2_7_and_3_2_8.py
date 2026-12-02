#!/usr/bin/env python3
"""Focused checks for the source-led final pair in Unit 3.2."""
from html.parser import HTMLParser
from hashlib import sha1
import json
import re
from pathlib import Path
from regression_text import author_credit_matches
from verify_requested_analogy_additions import LEDGER as REQUESTED, reconstruct_before_requested_additions
from verify_analogy_fidelity_pass import LEDGER as FIDELITY, reconstruct_before_analogy_fidelity

SRC = Path(__file__).resolve().parents[1]
MODULE = (SRC / "chapters/subtopic-3-2.html").read_text()
TOC = (SRC / "main.html").read_text()
CUES = json.loads((SRC / "reading_companions.json").read_text())["companions"]
ARCHIVE = SRC / "archive/pre-redevelopment-2026-11-21"
SPEC = {
    7: (88, "مركز المعارف للمناهج والمتون التعليمية", {27, *range(29,35)}, "73f14ee2f736f39c708853245bf3d86a42d00680", ("عدم وجدان الدليل وعدم وجود المدلول", "شاهدًا يؤيد الاستدلال لا دليلًا مستقلًا", "افتقار الشيء إلى الغير في أصل وجوده", "الكافي")),
    8: (108, "Karen Armstrong", set(range(1,11)), "6b28ab108990f8c49026c96eca85dacda96f847e", ("complementary ways of knowing", "trained self-forgetfulness", "more representative traditions", "not a universal attitude")),
}
AIDS = set("box checkpoint comparison tbl-wrap section-objective golden-quote hierarchy analogy concept-rel".split())
DEPTH = re.compile(r'<details class="hikam-source-depth-inline"[^>]*>[\s\S]*?</details>')

class Words(HTMLParser):
    def __init__(self):
        super().__init__()
        self.stack, self.count = [], [0, 0]

    def handle_starttag(self, tag, attrs):
        if tag not in {"br", "hr", "img", "input"}:
            self.stack.append((tag, bool(AIDS & set(dict(attrs).get("class", "").split()))))

    def handle_endtag(self, tag):
        for i in reversed(range(len(self.stack))):
            if self.stack[i][0] == tag:
                self.stack = self.stack[:i]
                break

    def handle_data(self, data):
        self.count[any(flag for _, flag in self.stack)] += len(data.split())

for n, (hue, author, pages, pinned, anchors) in SPEC.items():
    key = f"ch3-2-{n}"
    shape = ' rtl' if n == 7 else ''
    lang = ' lang="ar"' if n == 7 else ''
    opening = f'<section class="chapter{shape}" id="{key}"{lang} style="--hue:{hue};">'
    assert MODULE.count(opening) == 1
    chap = MODULE[MODULE.index(opening):].split("\n</section>", 1)[0]
    old = (ARCHIVE / f"dossier-3.2.{n}.html").read_bytes()
    assert sha1(f"blob {len(old)}\0".encode() + old).hexdigest() == pinned
    assert author_credit_matches(chap, author)
    assert author in next(line for line in TOC.splitlines() if f'href="#{key}"' in line)
    assert chap.count('class="endh"') == 6 and chap.count('class="examq-cat"') == 5
    assert ('href="#ch3-2-8"' if n == 7 else 'href="#ch3-3-2"') in chap
    assert 'class="chapter-source" style="color:var(--parchment)"' in chap
    body = chap.split('<div class="chapter-body">', 1)[1].split('<nav class="chapter-endnav"', 1)[0]
    visible = DEPTH.sub("", body)
    assert all(anchor in visible for anchor in anchors)
    assert visible.lstrip().startswith('<div class="box concept">')
    assert visible.count('class="box concept"') == 1
    assert all(f'class="{c}"' not in visible for c in ('box tip', 'checkpoint', 'hierarchy'))
    tables = re.findall(r'<table class="comparison">[\s\S]*?</table>', visible)
    assert len(tables) == (9 if n == 7 else 8)
    for table in re.findall(r'<table class="comparison">[\s\S]*?</table>', chap):
        assert 'scope="col"' in table and 'scope="row"' in table
        for cell in re.findall(r'<t[hd](?:\s[^>]*)?>([\s\S]*?)</t[hd]>', table):
            assert len(re.sub(r'<[^>]+>', '', cell).split()) <= 20
    w = Words()
    w.feed(visible)
    p, a = w.count
    if n == 7:
        # Source-proportionate, explicitly documented short-reading variance.
        # Pin this edition's measured pools; do not relax the programme's upper
        # limits or the separate 3.2.8 gate.
        # Pin the delta against the exact pre-restoration edition, rather than an older revision's counts.
        previous = (SRC / "archive/pre-el10-restoration-2026-12-02/dossier-3.2.7.html").read_text()
        before = Words()
        before.feed(DEPTH.sub("", previous.split('<div class="chapter-body">',1)[1].split('<nav class="chapter-endnav"',1)[0]))
        # The original +31 contract still holds at its exact verified stage.
        prior_module = reconstruct_before_requested_additions("src/chapters/subtopic-3-2.html")
        prior_chap = prior_module[prior_module.index(opening):].split("\n</section>",1)[0]
        prior_words = Words()
        prior_words.feed(DEPTH.sub("",prior_chap.split('<div class="chapter-body">',1)[1].split('<nav class="chapter-endnav"',1)[0]))
        assert prior_words.count == [before.count[0],before.count[1]+31], (key,before.count,prior_words.count)
        new = next(e for e in REQUESTED["changes"] if e["id"]=="3-2-7")
        added = Words()
        added.feed(new["box"])
        pre_fidelity = reconstruct_before_analogy_fidelity("src/chapters/subtopic-3-2.html")
        pre_chap = pre_fidelity[pre_fidelity.index(opening):].split("\n</section>",1)[0]
        pre_vis = DEPTH.sub("",pre_chap.split('<div class="chapter-body">',1)[1].split('<nav class="chapter-endnav"',1)[0])
        pre_words=Words()
        pre_words.feed(pre_vis)
        assert tuple(pre_words.count)==(prior_words.count[0],prior_words.count[1]+added.count[1]), (key,prior_words.count,pre_words.count)
        assert pre_vis.count(new["box"])==1
        delta=0
        for edit in next(e["edits"] for e in FIDELITY["changes"] if e["id"]=="3-2-7"):
            oldw,neww=Words(),Words()
            oldw.feed(edit["before"]); neww.feed(edit["after"])
            delta+=neww.count[1]-oldw.count[1]
            assert visible.count(edit["after"])==1
        assert (p,a)==(pre_words.count[0],pre_words.count[1]+delta),(key,pre_words.count,w.count,delta)
        assert 650 <= p <= 850 and a <= 1150 and p+a <= 2000
        assert (SRC / "docs/editorial/READING_3_2_7_STUDY_AID_REFINEMENT_AUDIT.md").is_file()
    else:
        assert 650 <= p <= 850 and 850 <= a <= 1150 and 1500 <= p+a <= 2000, (key, w.count)
    cues = [c for c in CUES if c["chapter"] == key]
    records = list(DEPTH.finditer(body))
    assert len(cues) == len(records) == 5
    for c in cues:
        assert all(c.get(k) for k in ("simple", "why_here", "remember", "sourceDepthId"))
        assert c["source"]["author"] == author and set(c["source"]["printedPages"]) <= pages
        if n == 8:
            assert c["source"]["paginationBasis"].startswith("Assigned PDF leaves")
        r = next(x for x in records if c["sourceDepthId"] in x[0])
        assert " open" not in r[0].split(">", 1)[0] and author in r[0]
        pstart = body.rfind("<p>", 0, r.start())
        assert c["text"] in body[pstart:r.start()] and body[:r.start()].rstrip().endswith("</p>")
    print(f"PASS {key}: scoped content, correct language and hue, {len(cues)} Companions/Depth, 6 revisions, 5 exam classes; {w.count} visible words")
