#!/usr/bin/env python3
"""Exact isolation and live-placement checks for the deep source illustration pass."""
from pathlib import Path
from html import unescape
import json
import re
import subprocess
from verify_borderline_source_review import reconstruct_before_borderline
from verify_borderline_el10_followup import reconstruct_before_followup
ROOT=Path(__file__).resolve().parents[2]
LEDGER=json.loads((ROOT/"src/docs/editorial/data/deep_source_analogy_review_2026_12_02.json").read_text(encoding="utf-8"))
INVENTORY=json.loads((ROOT/"src/docs/editorial/data/deep_source_analogy_inventory_2026_12_02.json").read_text(encoding="utf-8"))
ARCHIVE="src/archive/pre-deep-source-analogy-review-2026-12-02"
DEPTH=re.compile(r'<details class="hikam-source-depth-inline"[^>]*>[\s\S]*?</details>')
def chapter(raw,key):
    m=re.search(r'<section class="chapter(?: rtl)?" id="ch'+key+r'"[^>]*>',raw)
    assert m,key
    return raw[m.start():raw.index("\n</section>",m.end())+len("\n</section>")]
def before(path):
    return subprocess.check_output(["git","show",LEDGER["baseline"]+":"+path],cwd=ROOT).decode("utf-8")
def body(ch):
    return ch.split('<div class="chapter-body">',1)[1].split('<nav class="chapter-endnav"',1)[0]
def plain(s):
    return " ".join(unescape(re.sub(r'<[^>]+>','',s)).split())
def boxes(s):
    out=[]
    for start in re.finditer(r'<div class="analogy">',s):
        depth=0
        for m in re.finditer(r'</?div\b[^>]*>',s[start.start():]):
            depth+=-1 if m[0].startswith("</") else 1
            if depth==0:
                out.append(s[start.start():start.start()+m.end()])
                break
        else: raise AssertionError("Unclosed analogy")
    return out
def compiler(s):
    return [b for b in boxes(DEPTH.sub("",body(s))) if re.search(r'ELI?10|تقريب تعليمي من صياغة الملاحظات|مثال للتقريب — سؤالان في ملفين',b,re.I)]
def reconstruct_before_deep(path):
    raw=reconstruct_before_borderline(path)
    prior=before(path)
    if path.startswith("src/chapters/"):
        for e in LEDGER["changes"]:
            key=e["id"]
            if path==f"src/chapters/subtopic-{key.rsplit('-',1)[0]}.html":
                saved=(ROOT/ARCHIVE/f"dossier-{key.replace('-', '.')}.html").read_text(encoding="utf-8")
                live=chapter(raw,key)
                assert saved==chapter(prior,key),key
                expected=saved
                for edit in e["edits"]:
                    assert expected.count(edit["before"])==1,(key,"predecessor fragment")
                    expected=expected.replace(edit["before"],edit["after"],1)
                assert live==expected,(key,"unrecorded chapter change")
                raw=raw.replace(live,saved,1)
    elif path=="src/reading_companions.json":
        for cue in reversed(LEDGER["cueUpdates"]):
            start=raw.index('"id": "'+cue["id"]+'"')
            end=raw.find("\n    },",start)
            if end<0: end=raw.index("\n    }",start)
            part=raw[start:end]
            a='"passage": '+json.dumps(cue["newPassage"],ensure_ascii=False)
            b='"passage": '+json.dumps(cue["prevPassage"],ensure_ascii=False)
            assert part.count(a)==1,cue["id"]
            raw=raw[:start]+part.replace(a,b,1)+raw[end:]
    assert raw==prior,("Outside deep-review scope",path)
    return raw
def main():
    assert len(INVENTORY)==37
    assert len({x["id"] for x in INVENTORY})==24
    assert len(LEDGER["changes"])==16 and len(LEDGER["cueUpdates"])==5
    assert {p.name for p in (ROOT/ARCHIVE).glob("*.html")}=={f"dossier-{e['id'].replace('-', '.')}.html" for e in LEDGER["changes"]}
    for path in (ROOT/"src/chapters").glob("subtopic-*.html"):
        reconstruct_before_deep(path.relative_to(ROOT).as_posix())
    reconstruct_before_deep("src/reading_companions.json")
    for e in LEDGER["changes"]:
        key=e["id"]; path=f"src/chapters/subtopic-{key.rsplit('-',1)[0]}.html"
        prior=chapter(before(path),key); live=chapter(reconstruct_before_followup(path),key)
        assert live.split('<div class="chapter-body">',1)[0]==prior.split('<div class="chapter-body">',1)[0],key
        assert live.split('<nav class="chapter-endnav"',1)[1]==prior.split('<nav class="chapter-endnav"',1)[1],key
        for pat in (r'<h[234]\b[^>]*>[\s\S]*?</h[234]>',r'<section class="hikam-source-depth-item" id="[^"]+"',r'<p class="hikam-source-depth-citation">[\s\S]*?</p>',r'<details class="hikam-source-depth-inline"[^>]*>',r'<p id="[^"]+"'):
            assert re.findall(pat,live)==re.findall(pat,prior),(key,pat)
        assert compiler(live)==compiler(prior),key
        assert len(boxes(DEPTH.sub("",body(live))))==len(boxes(DEPTH.sub("",body(prior))))+(key=="3-4-6"),key
        for d in DEPTH.finditer(body(live)):
            assert body(live)[:d.start()].rstrip().endswith("</p>"),key
        print("PASS exact scope",key)
    for item in INVENTORY:
        key=item["id"]; path=f"src/chapters/subtopic-{key.rsplit('-',1)[0]}.html"
        live=chapter(reconstruct_before_followup(path),key)
        matches=[b for b in boxes(DEPTH.sub("",body(live))) if item["marker"] in plain(b)]
        if item["item"]=="King Arthur's computer":
            matches=[b for b in matches if "King Arthur" in plain(b)]
        assert len(matches)==1,(key,item["item"],len(matches))
    manifest=json.loads((ROOT/"src/reading_companions.json").read_text(encoding="utf-8"))
    assert len(manifest["companions"])==526
    for cue in LEDGER["cueUpdates"]:
        found=next(x for x in manifest["companions"] if x["id"]==cue["id"])
        assert found["passage"]==cue["newPassage"] and found["text"]==cue["text"] and found["text"] in found["passage"]
    for path in ("src/main.html","src/philosophy_notes.css","src/philosophy_notes.js","src/reading_companions.js","src/offline-reader.js","src/build.py","src/service-worker.template.js"):
        assert (ROOT/path).read_text(encoding="utf-8")==before(path),path
    print("PASS: 37 illustrations; 16 exact chapter refinements; five remapped Companion passages; original EL10, revision, Depth locators and architecture retained")
if __name__=="__main__":main()
