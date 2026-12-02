#!/usr/bin/env python3
"""Exact additive follow-up; keep all prior source and regression stages verifiable."""
from pathlib import Path
from html import unescape
import json
import re
import subprocess
from verify_analogy_fidelity_pass import reconstruct_before_analogy_fidelity

ROOT = Path(__file__).resolve().parents[2]
LEDGER = json.loads((ROOT / "src/docs/editorial/data/requested_analogy_additions_2026_12_02.json").read_text(encoding="utf-8"))
ARCHIVE = ROOT / "src/archive/pre-requested-analogy-additions-2026-12-02"

def before(path):
    return subprocess.check_output(["git","show",LEDGER["baseline"]+":"+path],cwd=ROOT).decode("utf-8")

def chapter(raw,key):
    m=re.search(r'<section class="chapter(?: rtl)?" id="ch'+key+r'"[^>]*>[\s\S]*?\n</section>',raw)
    assert m,key
    return m[0]

def reconstruct_before_requested_additions(path):
    raw=reconstruct_before_analogy_fidelity(path)
    prior=before(path)
    for e in LEDGER["changes"]:
        if e["path"]!=path: continue
        key=e["id"]
        saved=(ARCHIVE/f"dossier-{key.replace('-', '.')}.html").read_text(encoding="utf-8")
        assert saved==chapter(prior,key),key
        assert saved.count(e["before"])==1,key
        expected=saved.replace(e["before"],e["after"],1)
        live=chapter(raw,key)
        assert live==expected,(key,"unrecorded change")
        assert raw.count(live)==1,key
        raw=raw.replace(live,saved,1)
    assert raw==prior,("outside requested scope",path)
    return raw

def words(s):
    return sum(any(c.isalnum() for c in w) for w in unescape(re.sub(r"<[^>]+>","",s)).split())

def main():
    from verify_borderline_el10_followup import count, DEPTH, body
    assert {e["id"] for e in LEDGER["changes"]}=={"2-1-3","2-2-2","3-2-7"}
    assert {p.name for p in ARCHIVE.glob("*.html")}=={f"dossier-{e['id'].replace('-', '.')}.html" for e in LEDGER["changes"]}
    old_total=new_total=0
    for p in (ROOT/"src/chapters").glob("subtopic-*.html"):
        prior=reconstruct_before_requested_additions(p.relative_to(ROOT).as_posix())
        old_total+=prior.count('class="analogy"')
        new_total+=p.read_text(encoding="utf-8").count('class="analogy"')
    assert (old_total,new_total)==(118,121)==(LEDGER["old_total"],LEDGER["new_total"])
    for path in ("src/reading_companions.json","src/main.html","src/philosophy_notes.css","src/philosophy_notes.js","src/reading_companions.js","src/offline-reader.js","src/build.py","src/service-worker.template.js"):
        reconstruct_before_requested_additions(path)
    for e in LEDGER["changes"]:
        key=e["id"]
        prior=chapter(before(e["path"]),key)
        live=chapter(reconstruct_before_analogy_fidelity(e["path"]),key)
        assert live.count(e["box"])==1 and e["box"] not in prior,key
        assert live.replace("\n    "+e["box"],"",1)==prior,key
        assert 20<=words(e["body"])==e["words"]<=30,key
        assert (prior.count('class="analogy"'),live.count('class="analogy"'))==(e["old_count"],e["new_count"])
        assert e["new_count"]==e["old_count"]+1
        assert DEPTH.findall(body(prior))==DEPTH.findall(body(live)),key
        a,b=count(prior),count(live)
        assert a.semantic[0]==b.semantic[0] and a.split[0]==b.split[0],key
        assert b.semantic[0]<=850 and b.semantic[1]<=1150 and sum(b.semantic)<=2000,(key,b.semantic)
        if key in {"2-1-3","3-2-7"}:
            assert b.split[0]<=850 and b.split[1]<=1150 and sum(b.split)<=2000,(key,b.split)
        print(f"PASS {key}: {e['words']} body words; full-visible semantic {a.semantic} -> {b.semantic}; whitespace {a.split} -> {b.split}")
    print("PASS three explicitly requested EL10; 118 -> 121; all prior chapter material and shared architecture preserved")

if __name__=="__main__": main()
