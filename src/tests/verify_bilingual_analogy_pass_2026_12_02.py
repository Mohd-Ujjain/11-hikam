#!/usr/bin/env python3
"""Exact bounded bilingual annotation verification for the 2 December analogy release."""
from collections import Counter
from pathlib import Path
from html import unescape
import json
import re
import subprocess

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "src"
BASE = "01347f6aeb703510d988c79f7c61a195df7534d0"
PRE = "ec5190d"
DATA = SRC / "docs/editorial/data"
LEDGERS = [json.loads((DATA / f"bilingual_analogy_pass_2026_12_02_{p}.json").read_text(encoding="utf-8")) for p in ("a", "b")]
CHANGES = [c for l in LEDGERS for c in l["changes"]]
CHAPTER = re.compile(r'<section class="chapter(?: rtl)?" id="ch(\d+-\d+-\d+)"')
DIV = re.compile(r'</?div\b[^>]*>')
ANALOGY = re.compile(r'<div class="analogy"[^>]*>')
BDI = re.compile(r'(?:&nbsp;| )<bdi lang="(ar|en)" dir="(rtl|ltr)" style="white-space:nowrap">\(([^<>]+)\)</bdi>')

def old(ref, path):
    return subprocess.check_output(["git", "show", f"{ref}:{path}"], cwd=ROOT).decode("utf-8")

def sections(raw):
    matches = list(CHAPTER.finditer(raw))
    return {m[1]: raw[m.start():matches[i+1].start() if i+1 < len(matches) else len(raw)] for i, m in enumerate(matches)}

def boxes(raw):
    result = []
    for start in ANALOGY.finditer(raw):
        depth = 0
        for tag in DIV.finditer(raw, start.start()):
            depth += -1 if tag[0].startswith("</") else 1
            if depth == 0:
                result.append(raw[start.start():tag.end()])
                break
        else:
            raise AssertionError("Unclosed analogy")
    return result

def words(value):
    text = unescape(re.sub(r"<[^>]*>", "", value))
    return sum(any(ch.isalnum() for ch in token) for token in text.split())

def body(raw):
    p = re.search(r"<p(?:\s[^>]*)?>([\s\S]*?)</p>", raw)
    if p:
        return p[1]
    p = re.search(r'<div class="atext"><strong>[\s\S]*?</strong>([\s\S]*?)</div>', raw)
    assert p is not None, raw[:120]
    return p[1]

def main():
    assert all(l["baseline"] == BASE and l["pre_today"] == PRE for l in LEDGERS)
    by = {}
    for c in CHANGES:
        by.setdefault(c["path"], []).append(c)
    changed_population = []
    eligible = {}
    for f in sorted((SRC / "chapters").glob("subtopic-*.html")):
        path = f.relative_to(ROOT).as_posix()
        before = old(BASE, path)
        pre = old(PRE, path)
        live = f.read_text(encoding="utf-8")
        a, b = sections(pre), sections(before)
        assert a.keys() == b.keys(), path
        for key in b:
            diff = Counter(boxes(b[key])) - Counter(boxes(a[key]))
            changed_population.extend((key, fragment) for fragment, count in diff.items() for _ in range(count))
            eligible[key] = set(diff)
        restored = live
        for c in reversed(by.get(path, [])):
            key = c["dossier"]
            assert c["before"] in eligible[key], (key, c["label"], "not part of today's restoration")
            assert restored.count(c["after"]) == 1, (key, c["label"], "current exact box")
            assert sections(live)[key].count(c["after"]) == 1, key
            reverse = c["after"]
            rtl = b[key].startswith('<section class="chapter rtl"')
            for entry in reversed(c["annotations"]):
                g = entry["gloss"]
                m = BDI.fullmatch(g)
                assert m and (m[1], m[2]) == (("en", "ltr") if rtl else ("ar", "rtl")), (key, g)
                assert unescape(m[3]).replace("\xa0", " ") == entry["equiv"], entry
                assert g.startswith(" " if entry["kind"] == "name" else "&nbsp;"), entry
                assert reverse.count(g) == 1, (key, entry)
                reverse = reverse.replace(g, "", 1)
            assert reverse == c["before"], (key, "nonannotation change")
            assert words(body(c["before"])) == c["body_words_before"], (key, "before words")
            assert words(body(c["after"])) == c["body_words_after"], (key, "after words")
            if c["role"] == "EL10":
                assert 20 <= c["body_words_after"] <= 30, (key, c["body_words_after"])
            restored = restored.replace(c["after"], c["before"], 1)
        assert restored == before, (path, "out-of-scope chapter change")
        assert len(boxes(live)) == len(boxes(before)), path
    assert len(changed_population) == 121, ("changed analogy count", len(changed_population))
    assert len({key for key, _ in changed_population}) == 50, ("affected dossiers", len({key for key, _ in changed_population}))
    counts = Counter(e["kind"] for c in CHANGES for e in c["annotations"])
    assert counts == {"term": 64, "name": 5}, counts
    assert len(CHANGES) == 51 and len({c["dossier"] for c in CHANGES}) == 34
    assert Counter(c["role"] for c in CHANGES) == {"EL10": 25, "source": 26}
    for path in ("src/main.html", "src/reading_companions.json", "src/philosophy_notes.css", "src/philosophy_notes.js",
                 "src/reading_companions.js", "src/offline-reader.js", "src/service-worker.template.js", "src/build.py"):
        assert (ROOT / path).read_text(encoding="utf-8") == old(BASE, path), path
    print("PASS 121 restored/revised analogy boxes reviewed; 69 exact reversible annotations in 51 boxes / 34 dossiers; all edited EL10 bodies bounded; reader and Companions unchanged")

if __name__ == "__main__":
    main()
