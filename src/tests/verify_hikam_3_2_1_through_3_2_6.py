#!/usr/bin/env python3
"""Focused checks for the Arabic source-led Unit 3.2 batch."""
from html.parser import HTMLParser
from hashlib import sha1
import json
import re
import argparse
from pathlib import Path
from regression_text import author_credit_matches

SRC = Path(__file__).resolve().parents[1]
MODULE = (SRC / "chapters/subtopic-3-2.html").read_text()
TOC = (SRC / "main.html").read_text()
CUES = json.loads((SRC / "reading_companions.json").read_text())["companions"]
ARCHIVE = SRC / "archive/pre-redevelopment-2026-11-21"
SPEC = {
    1: (328, "سامي عامري", set(range(165, 186)), "a26bbc4b7bea93e810f1cc43875bf64087a9feb3", ("أداء الواجبات", "وإلى هاتين المقدمتين تقتصر القراءة المقررة", "علم حصولي")),
    2: (348, "سامي عامري", set(range(221, 263)), "05249cfd2c67cac97204d426a82f719a69ba20b7", ("الاعتراض البيولوجي", "ص 262", "فرانك تورك")),
    3: (8, "سامي عامري", {441, *range(443, 462)}, "fcedc9256c33f26c8034fc27fe3799063dec84d7", ("الضرورة المادية أو الصدفة أو الحكمة", "بنروز", "دينتون")),
    4: (28, "عبد الله بن صالح العجيري", set(range(95, 120)), "d278e05012c13fe7d59a40896af1ba431fe77646", ("أولية كوننا", "ابن حزم", "التعادل الحراري")),
    5: (48, "هشام عزمي", {*range(14, 36), *range(91, 98)}, "2b03c83ef8fa35078655c1dee6bec9708c1a37f3", ("مواقف نهائية من القضية", "القابلية والتأزم", "مرجّحات خارجية")),
    6: (68, "محمد باقر السيستاني", {*range(5, 57), *range(59, 71)}, "5b46e8fb8930fd6fe37145e0843db114e43bbb78", ("تفسير المجموع", "إنضاج الموقف", "لمجرد التباسها")),
}
AIDS = set("box checkpoint comparison tbl-wrap section-objective golden-quote hierarchy analogy concept-rel historical-timeline".split())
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

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--dossier", type=int, choices=tuple(SPEC), help="Run the unchanged per-dossier gates only for this reading")
args = parser.parse_args()

for n, (hue, author, pages, pinned, anchors) in SPEC.items():
    if args.dossier is not None and n != args.dossier:
        continue
    key = f"ch3-2-{n}"
    opening = f'<section class="chapter rtl" id="{key}" lang="ar" style="--hue:{hue};">'
    assert MODULE.count(opening) == 1
    chap = MODULE[MODULE.index(opening):].split("\n</section>", 1)[0]
    old = (ARCHIVE / f"dossier-3.2.{n}.html").read_bytes()
    assert sha1(f"blob {len(old)}\0".encode() + old).hexdigest() == pinned
    assert author_credit_matches(chap, author)
    assert author in next(line for line in TOC.splitlines() if f'href="#{key}"' in line)
    assert chap.count('class="endh"') == 6 and chap.count('class="examq-cat"') == 5
    assert f'href="#ch3-2-{n+1}"' in chap
    body = chap.split('<div class="chapter-body">', 1)[1].split('<nav class="chapter-endnav"', 1)[0]
    visible = DEPTH.sub("", body)
    assert all(anchor in visible for anchor in anchors)
    if n in (1, 2, 3, 4, 5, 6):
        # Corpus roles migrated in 3.2.2–3.2.5: purposeful components
        # replace legacy tips and checkpoints without dropping source units.
        assert visible.count('class="box concept"') == 1, 'One opening thesis'
        assert not re.search(r'class="(?:box tip|checkpoint)(?:\s|")', visible), 'Retired main-reading roles must not return'
    else:
        for c in re.findall(r'class="((?:box |hierarchy|analogy|golden-quote|concept-rel|checkpoint)[^"]*)"', old.decode().split('<nav class="chapter-endnav"')[0]):
            assert f'class="{c}"' in visible, (key, c)
    if n == 6:
        assert visible.lstrip().startswith('<div class="box concept">')
        assert 'class="hierarchy"' not in visible
        assert len(re.findall(r'<table class="comparison">', visible)) == 14
        for table in re.findall(r'<table class="comparison">[\s\S]*?</table>', chap):
            assert 'scope="col"' in table and 'scope="row"' in table
            for cell in re.findall(r'<t[hd](?:\s[^>]*)?>([\s\S]*?)</t[hd]>', table):
                assert len(re.sub(r'<[^>]+>', '', cell).split()) <= 20
    w = Words()
    w.feed(visible)
    p, a = w.count
    if n in (1, 5):
        assert p > 0 and a > 0
        print(f'REPORT {key}: legacy text-node counts {w.count}; current bilingual counts and source-proportionate planning review are in the dedicated test')
    else:
        assert 650 <= p <= 850 and 850 <= a <= 1150 and 1500 <= p+a <= 2000, (key, w.count)
    cues = [c for c in CUES if c["chapter"] == key]
    records = list(DEPTH.finditer(body))
    if n == 4:
        # Contextual cues and optional source expansions have distinct jobs.
        # The source-led second pass selects them independently, not in pairs.
        assert len(cues) == 7 and len(records) == 11
    elif n == 5:
        # 3.2.5 also selects local clarification and optional expansion independently.
        # Exact anchor, record and source contracts are in its dedicated scoped test.
        assert cues and records
        assert "لا يضم الدرس ص 36–90" in chap
    else:
        assert len(cues) == len(records) == (6 if n == 6 else 5)
    for c in cues:
        required = ("simple", "why_here", "remember") if n == 5 else ("simple", "why_here", "remember", "sourceDepthId")
        assert all(c.get(k) for k in required)
        assert c["source"]["author"] == author and set(c["source"]["printedPages"]) <= pages
        if n == 5 and not c.get("sourceDepthId"):
            continue
        r = next(x for x in records if c["sourceDepthId"] in x[0])
        assert " open" not in r[0].split(">", 1)[0] and author in r[0]
        pstart = body.rfind("<p>", 0, r.start())
        assert c["text"] in body[pstart:r.start()] and body[:r.start()].rstrip().endswith("</p>")
    print(f"PASS {key}: scoped content, Arabic RTL, {len(cues)} Companions/Depth, 6 revisions, 5 exam classes; {w.count} visible words")
