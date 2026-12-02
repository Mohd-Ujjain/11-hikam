#!/usr/bin/env python3
"""Verify the combined EL10 and source-analogy candidate; source examples are not EL10."""
from pathlib import Path
from collections import Counter
from html import unescape
from hashlib import sha1
import json
import re
from verify_deep_source_analogy_review import reconstruct_before_deep

ROOT = Path(__file__).resolve().parents[2]
LEDGER = json.loads((ROOT / "src/docs/editorial/data/source_analogy_restoration_2026_12_02.json").read_text())
ARCHIVE = "src/archive/pre-source-analogy-restoration-2026-12-02"
DEPTH = re.compile(r'<details class="hikam-source-depth-inline"[^>]*>[\s\S]*?</details>')
NEW = re.compile(r'<div class="analogy"><div class="aico" aria-hidden="true">◇</div><div><div class="box-label">([^<]+)</div><p>([\s\S]*?)</p></div></div>')

def blob_id(s):
    b=s.encode("utf-8") if isinstance(s,str) else s
    return sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()
def chapter(raw, key):
    start=re.search(r'<section class="chapter(?: rtl)?" id="ch'+key+r'"[^>]*>',raw)
    assert start, key
    return raw[start.start():raw.index("\n</section>",start.end())+len("\n</section>")]
def body(ch):
    return ch.split('<div class="chapter-body">',1)[1].split('<nav class="chapter-endnav"',1)[0]
def blocks(raw):
    result=[]
    for start in re.finditer(r'<div class="analogy">',raw):
        nesting=0
        for m in re.finditer(r'</?div\b[^>]*>',raw[start.start():]):
            nesting += -1 if m[0].startswith("</") else 1
            if nesting==0:
                result.append(raw[start.start():start.start()+m.end()])
                break
        else:
            raise AssertionError("Unclosed analogy")
    return result
def plain(s):
    return " ".join(unescape(re.sub(r'<[^>]+>','',s)).split())
def words(s):
    return sum(any(c.isalnum() for c in x) for x in plain(s).split())
def archive_path(key):
    return f"{ARCHIVE}/dossier-{key.replace('-', '.')}.html"
def saved_chapter(key):
    p=archive_path(key)
    data=(ROOT/p).read_bytes()
    assert blob_id(data)==LEDGER["archive_blob_sha1"][p],p
    return data.decode("utf-8")
def reconstruct_before_source(path):
    """Reverse only the authorized source-restoration scope for the earlier EL10 guard."""
    raw=reconstruct_before_deep(path)
    if path.startswith("src/chapters/"):
        for entry in LEDGER["changes"]:
            key=entry["id"]
            if path==f"src/chapters/subtopic-{key.rsplit('-',1)[0]}.html":
                live=chapter(raw,key)
                assert raw.count(live)==1
                raw=raw.replace(live,saved_chapter(key),1)
    elif path=="src/reading_companions.json":
        for cue in reversed(LEDGER["cueUpdates"]):
            start=raw.index('"id": "'+cue["id"]+'"')
            end=raw.find("\n    },",start)
            if end<0: end=raw.index("\n    }",start)
            block=raw[start:end]
            for field,old,new in (("passage",cue["prevPassage"],cue["newPassage"]),("text",cue["prevText"],cue["newText"])):
                a='"'+field+'": '+json.dumps(new,ensure_ascii=False)
                b='"'+field+'": '+json.dumps(old,ensure_ascii=False)
                assert block.count(a)==1,(cue["id"],field)
                block=block.replace(a,b,1)
            raw=raw[:start]+block+raw[end:]
    assert blob_id(raw)==LEDGER["predecessor_blob_sha1"][path],("Out-of-scope or predecessor change",path)
    return raw
def main():
    changes=LEDGER["changes"]
    records=LEDGER["records"]
    assert len(changes)==16 and len(records)==20
    assert len({x["id"] for x in changes})==16
    assert {str(p.relative_to(ROOT)) for p in (ROOT/ARCHIVE).glob("*.html")}==set(LEDGER["archive_blob_sha1"])
    for path in LEDGER["predecessor_blob_sha1"]:
        reconstruct_before_source(path)
    total=0
    for entry in changes:
        key=entry["id"]
        path=f"src/chapters/subtopic-{key.rsplit('-',1)[0]}.html"
        previous=saved_chapter(key)
        live=chapter(reconstruct_before_deep(path),key)
        old_body,new_body=body(previous),body(live)
        assert live.split('<nav class="chapter-endnav"',1)[1]==previous.split('<nav class="chapter-endnav"',1)[1],key
        assert live.split('<div class="chapter-body">',1)[0]==previous.split('<div class="chapter-body">',1)[0],key
        assert re.findall(r'<h[23]\b[^>]*>[\s\S]*?</h[23]>',new_body)==re.findall(r'<h[23]\b[^>]*>[\s\S]*?</h[23]>',old_body),key
        assert re.findall(r'<section class="hikam-source-depth-item" id="([^"]+)"',new_body)==re.findall(r'<section class="hikam-source-depth-item" id="([^"]+)"',old_body),key
        if key!="3-2-4":
            assert DEPTH.findall(new_body)==DEPTH.findall(old_body),key
        else:
            assert len(DEPTH.findall(new_body))==len(DEPTH.findall(old_body)),key
            assert re.findall(r'<p class="hikam-source-depth-citation">[\s\S]*?</p>',new_body)==re.findall(r'<p class="hikam-source-depth-citation">[\s\S]*?</p>',old_body),key
        old_blocks=blocks(DEPTH.sub("",old_body))
        new_blocks=blocks(DEPTH.sub("",new_body))
        assert (len(old_blocks),len(new_blocks))==(entry["old"],entry["new"]),key
        for aid in old_blocks:
            if key=="3-2-3" and "حبة الرمل: تقريب بُعد الاحتمال" in aid:
                continue
            assert new_blocks.count(aid)==1,("Existing analogy altered",key,plain(aid))
        expected=[(r["label"],r["body_words"]) for r in records if r["id"]==key]
        actual=[(m[1],words(m[2])) for m in NEW.finditer(DEPTH.sub("",new_body)) if m[0] not in old_blocks]
        assert Counter(actual)==Counter(expected),(key,actual,expected)
        assert all(r["source"] and r["mode"] for r in records if r["id"]==key)
        assert all(not label.startswith(("EL10","تقريب تعليمي من صياغة الملاحظات")) for label,_ in actual)
        total+=len(new_blocks)-len(old_blocks)
        print("PASS",key,actual)
    assert total==19,total
    manifest=json.loads(reconstruct_before_deep("src/reading_companions.json"))
    assert len(manifest["companions"])==526
    for cue in LEDGER["cueUpdates"]:
        item=next(x for x in manifest["companions"] if x["id"]==cue["id"])
        assert item["passage"]==cue["newPassage"] and item["text"]==cue["newText"] and cue["newText"] in cue["newPassage"]
    print("PASS: 19 additional source boxes, one expanded source box, 16 pinned predecessors, earlier aids intact, scoped Companion changes and unchanged architecture/revisions.")
if __name__=="__main__":
    main()
