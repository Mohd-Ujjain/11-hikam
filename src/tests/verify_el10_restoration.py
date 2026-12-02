#!/usr/bin/env python3
"""Exact scoped regression for the 2 December 2026 EL10 restoration."""
from pathlib import Path
from verify_source_analogy_restoration import reconstruct_before_source
from html import unescape
from hashlib import sha1
import json
import re
import subprocess

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "src"
BASE = "ec5190d8d6d4cfd5be2620943bb90a34f4ff5064"
ARCHIVE = SRC / "archive/pre-el10-restoration-2026-12-02"
PINNED = json.loads("{\n  \"1-1-1\": \"2108d8f15b80250c1f8ab0134ba94c9bdadd533a\",\n  \"1-1-2\": \"498acc8cbebe7b49d92e973feae1ad4a027be9d9\",\n  \"1-1-4\": \"96ce733365d5570f6924b9085a38cd17578d27c0\",\n  \"1-1-5\": \"df929b97e3882ec4b04035fc6a07b21a79409cc8\",\n  \"2-1-5\": \"5a3df039bc2e8e08c5c22ce1213e1c4645590a8a\",\n  \"2-1-6\": \"966f24ca67e1693ce539329df38b428c442a35e1\",\n  \"2-1-7\": \"dd4f3e8702ca5938695ebc90ced9ad989eb7bf8b\",\n  \"2-1-8\": \"82b77e388bf2482839763eef85c52bdd3f01d220\",\n  \"2-2-1\": \"4fcf7c88d17be1df0ddbd0e35b15df4826faf3e5\",\n  \"2-2-2\": \"23b4c8b005e0cf6caa531687f01a26495b1522d6\",\n  \"2-2-3\": \"bc70a756858b572601eab0ce51479383695d808c\",\n  \"3-1-1\": \"fbfd59321383a86ab04961d0d9487adeb407c031\",\n  \"3-1-2\": \"23ad7b45f02f1e39f689ad913dc671fc91332dab\",\n  \"3-1-3\": \"02b8b70db7499869298aeabf371a7bf0684c024c\",\n  \"3-1-4\": \"452fda6d73f5ab5840968aea56524a85e207035e\",\n  \"3-2-1\": \"b5237298d7b2c0dc03a89c7582081ccb42d48d05\",\n  \"3-2-7\": \"2a29d04e02f3d0ba16f44d822785cd6e0f08b033\",\n  \"3-2-8\": \"56ee2431e0c8f6686834eb5291b35e060148705e\",\n  \"3-4-8\": \"52d64c50d4de26eace1375c305804eae07604fc9\"\n}")
EXPECTED = json.loads("{\n  \"1-1-1\": [\n    [\n      \"EL10 — One question, different tools (Teaching analogy)\",\n      25\n    ],\n    [\n      \"EL10 — Taking a toy apart (Teaching analogy)\",\n      24\n    ]\n  ],\n  \"1-1-2\": [\n    [\n      \"EL10 — Choosing rules without knowing your role (Teaching analogy)\",\n      26\n    ]\n  ],\n  \"1-1-4\": [\n    [\n      \"EL10 — Freedom and the rules of a game (Teaching analogy)\",\n      23\n    ]\n  ],\n  \"1-1-5\": [\n    [\n      \"EL10 — The car manual (Teaching analogy)\",\n      22\n    ]\n  ],\n  \"2-1-5\": [\n    [\n      \"EL10 — The gold coin (Teaching analogy)\",\n      23\n    ]\n  ],\n  \"2-1-6\": [\n    [\n      \"EL10 — The partnership (Teaching analogy)\",\n      25\n    ],\n    [\n      \"EL10 — Players and the team (Teaching analogy)\",\n      26\n    ]\n  ],\n  \"2-1-7\": [\n    [\n      \"تقريب تعليمي من صياغة الملاحظات: القافلة وتدبير شؤونها\",\n      23\n    ]\n  ],\n  \"2-1-8\": [\n    [\n      \"تمثيل أفلاطون من المصدر: النفس والدولة (ص ٦–٧)\",\n      32\n    ]\n  ],\n  \"2-2-1\": [\n    [\n      \"تقريب تعليمي من صياغة الملاحظات: الملعب والمبحث العام\",\n      23\n    ]\n  ],\n  \"2-2-2\": [\n    [\n      \"تقريب تعليمي من صياغة الملاحظات: الخصائص المشتركة\",\n      23\n    ]\n  ],\n  \"2-2-3\": [\n    [\n      \"تقريب تعليمي من صياغة الملاحظات: قطع الدومينو ومعرفة العلة\",\n      20\n    ]\n  ],\n  \"3-1-1\": [\n    [\n      \"EL10 — The mountain and team spirit (Teaching analogy)\",\n      25\n    ]\n  ],\n  \"3-1-2\": [\n    [\n      \"EL10 — The exemplar and the teacher (Teaching analogy)\",\n      24\n    ]\n  ],\n  \"3-1-3\": [\n    [\n      \"EL10 — The drawing and its attributed source (Teaching analogy)\",\n      24\n    ]\n  ],\n  \"3-1-4\": [\n    [\n      \"تقريب تعليمي من صياغة الملاحظات: الطائرة الصغيرة\",\n      22\n    ]\n  ],\n  \"3-2-1\": [\n    [\n      \"تقريب تعليمي من صياغة الملاحظات: البوصلة والخريطة\",\n      20\n    ]\n  ],\n  \"3-2-7\": [\n    [\n      \"تقريب تعليمي من صياغة الملاحظات: المفتاح المفقود\",\n      23\n    ]\n  ],\n  \"3-2-8\": [\n    [\n      \"EL10 — The model and the meaningful story (Teaching analogy)\",\n      24\n    ]\n  ],\n  \"3-4-8\": [\n    [\n      \"EL10 — Choosing paintings (Teaching analogy)\",\n      25\n    ],\n    [\n      \"EL10 — Ordering frames and establishing a sequence (Teaching analogy)\",\n      25\n    ]\n  ]\n}")
NEW = re.compile(r'<div class="analogy"><div class="aico" aria-hidden="true">◇</div><div><div class="box-label">([^<]+)</div><p>([\s\S]*?)</p></div></div>')
DEPTH = re.compile(r'<details class="hikam-source-depth-inline"[^>]*>[\s\S]*?</details>')
def plain(value):
    return " ".join(unescape(re.sub(r"<[^>]+>", "", value)).split())
def words(value):
    return sum(any(c.isalnum() for c in w) for w in plain(value).split())
def base_file(path):
    return subprocess.check_output(["git","show",f"{BASE}:{path}"],cwd=ROOT).decode("utf-8")
def get_chapter(raw, key):
    start = re.search(r'<section class="chapter(?: rtl)?" id="ch'+key+r'"[^>]*>',raw)
    assert start is not None, key
    return raw[start.start():raw.index("\n</section>",start.end())+len("\n</section>")]
assert set(EXPECTED)==set(PINNED)
assert {p.name for p in ARCHIVE.glob("*.html")}=={f"dossier-{k.replace('-', '.')}.html" for k in EXPECTED}
groups = sorted({k.rsplit("-",1)[0] for k in EXPECTED})
el10_total = source_total = 0
for group in groups:
    path = f"src/chapters/subtopic-{group}.html"
    old = base_file(path)
    current = reconstruct_before_source(path)
    reconstructed = current
    for key in (k for k in EXPECTED if k.rsplit("-",1)[0]==group):
        saved = (ARCHIVE / f"dossier-{key.replace('-', '.')}.html").read_bytes()
        assert sha1(f"blob {len(saved)}\0".encode()+saved).hexdigest()==PINNED[key], key
        predecessor = saved.decode("utf-8")
        assert predecessor==get_chapter(old,key), key
        live = get_chapter(current,key)
        live_body = live.split('<div class="chapter-body">',1)[1].split('<nav class="chapter-endnav"',1)[0]
        added = [m for m in NEW.finditer(DEPTH.sub("",live_body)) if m[0] not in predecessor]
        found = [[m[1],words(m[2])] for m in added]
        assert found==EXPECTED[key], (key,found)
        restored = live
        for m in added:
            label, count = m[1],words(m[2])
            assert live.count(m[0])==1, key
            if label.startswith("تمثيل أفلاطون من المصدر:"):
                assert key=="2-1-8" and count==32
                needle = "</p>\n    "+m[0]
                assert restored.count(needle)==1
                restored=restored.replace(needle," "+m[2]+"</p>",1)
                source_total += 1
            else:
                assert label.startswith(("EL10 — ","تقريب تعليمي من صياغة الملاحظات:")),label
                assert 20<=count<=30,(key,count)
                restored=restored.replace("\n    "+m[0],"",1)
                el10_total += 1
        assert restored==predecessor, (key,"Non-restoration content changed")
        assert DEPTH.findall(live)==DEPTH.findall(predecessor), key
        assert live.split('<div class="end-block">',1)[1]==predecessor.split('<div class="end-block">',1)[1],key
        reconstructed=reconstructed.replace(live,predecessor,1)
        print(f"PASS {key}: {found}")
    assert reconstructed==old,(group,"Unrelated module content changed")
assert (el10_total,source_total)==(21,1)
manifest_path="src/reading_companions.json"
previous=json.loads(base_file(manifest_path))
current=json.loads(reconstruct_before_source(manifest_path))
old_cue=next(c for c in previous["companions"] if c["id"]=="h218-justice")
cue=next(c for c in current["companions"] if c["id"]=="h218-justice")
assert cue["passage"]==old_cue["passage"].split(" ومبنى ذلك مماثلة",1)[0]
assert cue["text"] in cue["passage"]
old_cue["passage"]=cue["passage"]
assert previous==current,"Unrelated Companion change"
for path in ("src/main.html","src/philosophy_notes.css","src/philosophy_notes.js","src/reading_companions.js","src/offline-reader.js","src/build.py","src/service-worker.template.js"):
    assert (ROOT/path).read_text(encoding="utf-8")==base_file(path),path
assert "pre-el10-restoration" not in (SRC/"main.html").read_text()
print("PASS: 19 pinned predecessor dossiers; 21 bounded compiler EL10; one source analogy; exact unrelated-content, revision, Source Depth, Companion, CSS/JS and spine isolation")
