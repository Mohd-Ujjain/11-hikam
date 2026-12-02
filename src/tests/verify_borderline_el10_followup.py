#!/usr/bin/env python3
"""Verify the exact twelve-case EL10 follow-up and reconstruct its predecessor."""
from pathlib import Path
from html import unescape
from html.parser import HTMLParser
import json
import re
import subprocess
from verify_requested_analogy_additions import reconstruct_before_requested_additions

ROOT = Path(__file__).resolve().parents[2]
LEDGER = json.loads((ROOT / "src/docs/editorial/data/borderline_el10_followup_2026_12_02.json").read_text(encoding="utf-8"))
ARCHIVE = ROOT / "src/archive/pre-borderline-el10-followup-2026-12-02"
DEPTH = re.compile(r'<details class="hikam-source-depth-inline"[^>]*>[\s\S]*?</details>')

def before(path):
    return subprocess.check_output(["git", "show", LEDGER["baseline"] + ":" + path], cwd=ROOT).decode("utf-8")

def chapter(raw, key):
    m = re.search(r'<section class="chapter(?: rtl)?" id="ch' + key + r'"[^>]*>[\s\S]*?\n</section>', raw)
    assert m, key
    return m[0]

def chapter_path(key):
    return f"src/chapters/subtopic-{key.rsplit('-',1)[0]}.html"

def reconstruct_before_followup(path):
    raw = reconstruct_before_requested_additions(path)
    prior = before(path)
    for entry in LEDGER["changes"]:
        key = entry["id"]
        if path != chapter_path(key):
            continue
        saved = (ARCHIVE / f"dossier-{key.replace('-', '.')}.html").read_text(encoding="utf-8")
        assert saved == chapter(prior, key), (key, "archive differs from pinned baseline")
        expected = saved
        for edit in entry["edits"]:
            assert expected.count(edit["before"]) == 1, (key, "ambiguous edit")
            expected = expected.replace(edit["before"], edit["after"], 1)
        live = chapter(raw, key)
        assert live == expected, (key, "unrecorded change")
        assert raw.count(live) == 1
        raw = raw.replace(live, saved, 1)
    assert raw == prior, ("Outside follow-up scope", path)
    return raw

def body(ch):
    return ch.split('<div class="chapter-body">', 1)[1].split('<nav class="chapter-endnav"', 1)[0]

def plain(s):
    return " ".join(unescape(re.sub(r"<[^>]+>", "", s)).split())

def words(s):
    return sum(any(c.isalnum() for c in w) for w in plain(s).split())

class Count(HTMLParser):
    aids = set("box analogy tbl-wrap golden-quote checkpoint section-objective concept-rel hierarchy comparison historical-timeline".split())
    void = set("area base br col embed hr img input link meta param source track wbr".split())
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.stack = []
        self.semantic = [0, 0]
        self.split = [0, 0]
    def handle_starttag(self, tag, attrs):
        if tag not in self.void:
            self.stack.append((tag, bool(self.aids.intersection(dict(attrs).get("class","").split()))))
    def handle_endtag(self, tag):
        for i in range(len(self.stack)-1,-1,-1):
            if self.stack[i][0] == tag:
                del self.stack[i:]
                break
    def handle_data(self, data):
        k = int(any(flag for _,flag in self.stack))
        self.semantic[k] += sum(any(c.isalnum() for c in w) for w in data.split())
        self.split[k] += len(data.split())

def count(ch):
    c = Count()
    c.feed(DEPTH.sub("", body(ch)))
    return c

def main():
    assert {x["id"] for x in LEDGER["changes"]} == {"1-1-1","2-1-7","3-2-5"}
    assert {p.name for p in ARCHIVE.glob("*.html")} == {f"dossier-{x['id'].replace('-', '.')}.html" for x in LEDGER["changes"]}
    old_total, new_total = 0, 0
    for module in (ROOT / "src/chapters").glob("subtopic-*.html"):
        prior = reconstruct_before_followup(module.relative_to(ROOT).as_posix())
        old_total += prior.count('class="analogy"')
        new_total += reconstruct_before_requested_additions(module.relative_to(ROOT).as_posix()).count('class="analogy"')
    assert (old_total,new_total) == (115,118)
    assert (old_total,new_total) == (LEDGER["analogy_count_before"], LEDGER["analogy_count_after"])
    for path in ("src/reading_companions.json","src/main.html","src/philosophy_notes.css","src/philosophy_notes.js","src/reading_companions.js","src/offline-reader.js","src/build.py","src/service-worker.template.js"):
        reconstruct_before_followup(path)
    for entry in LEDGER["changes"]:
        key = entry["id"]
        path = chapter_path(key)
        prior = chapter(before(path),key)
        live = chapter(reconstruct_before_requested_additions(path),key)
        visible = DEPTH.sub("",body(live))
        assert DEPTH.findall(body(prior)) == DEPTH.findall(body(live)), key
        assert prior.split('<div class="chapter-body">',1)[0] == live.split('<div class="chapter-body">',1)[0]
        assert prior.split('<nav class="chapter-endnav"',1)[1] == live.split('<nav class="chapter-endnav"',1)[1]
        assert (prior.count('class="analogy"'),live.count('class="analogy"')) == (entry["old_analogies"],entry["new_analogies"])
        for d in entry["devices"]:
            needle = '<div class="box-label">' + d["label"] + '</div><p>' + d["body"] + '</p>'
            assert visible.count(needle) == 1, (key,d["label"])
            assert 20 <= words(d["body"]) == d["words"] <= 30, (key,d["label"])
        a,b = count(prior),count(live)
        assert a.semantic[0] == b.semantic[0] and a.split[0] == b.split[0], key
        if key == "2-1-7":
            # Already source-proportionate above the ordinary prose planning
            # band. The replacement must not further increase either pool.
            assert b.semantic[1] <= a.semantic[1] and b.split[1] <= a.split[1], (key,a.semantic,b.semantic)
            assert "القافلة وتدبير شؤونها" not in visible
        else:
            assert 0 < b.semantic[0] <= 850 and 0 < b.semantic[1] <= 1150 and sum(b.semantic) <= 2000, (key,b.semantic)
        for d in DEPTH.finditer(body(live)):
            assert body(live)[:d.start()].rstrip().endswith("</p>"),key
        print(f"PASS {key}: full-visible semantic pools {a.semantic} -> {b.semantic}; whitespace pools {a.split} -> {b.split}; {len(entry['devices'])} exact bounded comparisons")
    print("PASS 12-case follow-up: three new containers, one nonduplicating replacement, 115 -> 118; exact archives, source material, companions, revision and layout preserved")

if __name__ == "__main__":
    main()
