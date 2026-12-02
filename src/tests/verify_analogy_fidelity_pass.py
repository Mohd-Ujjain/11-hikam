#!/usr/bin/env python3
"""Verify the 2 December analogy fidelity audit without relaxing earlier gates."""
import json
import re
import subprocess
from html import unescape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
LEDGER = json.loads((ROOT/"src/docs/editorial/data/analogy_fidelity_pass_2026_12_02.json").read_text(encoding="utf-8"))
ARCHIVE = ROOT/"src/archive/pre-analogy-fidelity-pass-2026-12-02"
DEEP = json.loads((ROOT/"src/docs/editorial/data/deep_source_analogy_inventory_2026_12_02.json").read_text(encoding="utf-8"))

def before(path, ref=None):
    return subprocess.check_output(["git","show",f"{ref or LEDGER['baseline']}:{path}"],cwd=ROOT).decode("utf-8")

def sections(raw):
    return [(m.group(1),m.group(0)) for m in re.finditer(r'<section class="chapter(?: rtl)?" id="ch([^"]+)"[^>]*>[\s\S]*?\n</section>',raw)]

def chapter(raw,key):
    found=[s for k,s in sections(raw) if k==key]
    assert len(found)==1,key
    return found[0]

def boxes(section):
    body=section.split('<div class="chapter-body">',1)[1].split('<nav class="chapter-endnav"',1)[0]
    out=[]
    for m in re.finditer(r'<div class="analogy">',body):
        depth=0
        for tag in re.finditer(r'</?div\b[^>]*>',body[m.start():]):
            depth+=-1 if tag.group(0).startswith("</") else 1
            if depth==0:
                out.append(body[m.start():m.start()+tag.end()])
                break
        else:
            raise AssertionError("unclosed analogy")
    return out

def plain(s):
    return " ".join(re.sub(r"<[^>]+>","",s).replace("&nbsp;"," ").replace("&#160;"," ").replace("&amp;","&").replace("&quot;",'"').replace("&#39;","'").replace("&apos;","'").split())

def label(b):
    for pat in (r'<div class="box-label">([\s\S]*?)</div>',r'<div class="atext">\s*<(?:strong|b)>([\s\S]*?)</(?:strong|b)>',r'<(?:strong|b)>([\s\S]*?)</(?:strong|b)>'):
        m=re.search(pat,b)
        if m and m[1]:
            return plain(m[1])
    return plain(b)[:105]

def words(s):
    return sum(any(c.isalnum() for c in w) for w in unescape(re.sub(r"<[^>]+>","",s)).split())

def reconstruct_before_analogy_fidelity(path):
    raw=(ROOT/path).read_text(encoding="utf-8")
    prior=before(path)
    for e in LEDGER["changes"]:
        if path!=e["path"]:
            continue
        key=e["id"]
        saved=(ARCHIVE/f"dossier-{key.replace('-','.')}.html").read_text(encoding="utf-8")
        assert saved==chapter(prior,key),("archive",key)
        expected=saved
        for edit in e["edits"]:
            assert expected.count(edit["before"])==1,("predecessor box",key,edit["label"])
            expected=expected.replace(edit["before"],edit["after"],1)
        live=chapter(raw,key)
        assert live==expected,("exact scoped fidelity changes",key)
        assert raw.count(live)==1
        raw=raw.replace(live,saved,1)
    assert raw==prior,("outside fidelity scope",path)
    return raw

def main():
    inv={(x["module"],x["dossier"],x["ordinal"]):x for x in LEDGER["inventory"]}
    edits={(e["path"],e["id"],d["before"]):d for e in LEDGER["changes"] for d in e["edits"]}
    totals=dict(boxes=0,compiler=0,changed=0,deep=0,union=0,revised=0)
    seen=set()
    for file in sorted((ROOT/"src/chapters").glob("subtopic-*.html")):
        path=file.relative_to(ROOT).as_posix()
        module=file.stem.removeprefix("subtopic-")
        pre=reconstruct_before_analogy_fidelity(path)
        live=file.read_text(encoding="utf-8")
        old=before(path,LEDGER["pre_restoration_upstream"])
        os=dict(sections(old))
        ps=sections(pre)
        ls=sections(live)
        assert [k for k,_ in ps]==[k for k,_ in ls]
        mod_ord=0
        for (key,p),(lk,l) in zip(ps,ls):
            assert key==lk
            pb,lb=boxes(p),boxes(l)
            assert len(pb)==len(lb),(key,"analogy count")
            ob=boxes(os[key]) if key in os else []
            for ordinal,(a,b) in enumerate(zip(pb,lb),1):
                mod_ord+=1
                rec=inv[(module,key,ordinal)]
                seen.add((module,key,ordinal))
                assert rec["module_ordinal"]==mod_ord
                assert rec["label"]==label(a)==label(b),(key,rec["label"],label(a),label(b))
                compiler=bool(re.search(r"ELI?10|تقريب تعليمي من صياغة الملاحظات|مثال للتقريب —",label(a)))
                changed=a not in ob
                deep=any(d["id"]==key and d["marker"] in plain(a) for d in DEEP)
                scope=changed or deep or compiler
                assert rec["compiler"]==compiler
                assert rec["changed_since_upstream"]==changed
                assert rec["deep_review"]==deep
                if compiler:
                    paras=re.findall(r"<p(?:\s[^>]*)?>([\s\S]*?)</p>",b)
                    assert len(paras)==1,(key,label(b))
                    n=words(paras[0])
                    assert 20<=n<=30,(key,label(b),n)
                    assert n==rec["body_words"],(key,label(b),n,rec["body_words"])
                edit=edits.get((path,key,a))
                if edit:
                    assert a!=b and b==edit["after"],(key,label(b))
                    assert scope
                    totals["revised"]+=1
                else:
                    assert a==b,(key,label(b),"unexpected box change")
                totals["boxes"]+=1
                totals["compiler"]+=compiler
                totals["changed"]+=changed
                totals["deep"]+=deep
                totals["union"]+=scope
    assert seen==set(inv)
    assert totals==dict(boxes=121,compiler=31,changed=66,deep=37,union=92,revised=21),totals
    assert len(LEDGER["changes"])==15
    assert {p.name for p in ARCHIVE.glob("dossier-*.html")}=={f"dossier-{e['id'].replace('-','.')}.html" for e in LEDGER["changes"]}
    for path in ("src/main.html","src/reading_companions.json","src/build.py"):
        reconstruct_before_analogy_fidelity(path)
    target=chapter((ROOT/"src/chapters/subtopic-3-2.html").read_text(encoding="utf-8"),"3-2-7")
    for b in boxes(target):
        if "الكتاب بلا مؤلف" in b or "نسبة التأليف" in b:
            assert "وهذه المقارنة تؤيد الاستدلال" not in b
            assert "ولا تستقل بإثباته" not in b
    print("PASS: 121 analogy boxes identified; 92 in today's deduplicated scope; 21 exact localized revisions across 15 dossiers; all 31 EL10 bodies 20–30 words; historical scope preserved.")

if __name__=="__main__":
    main()
