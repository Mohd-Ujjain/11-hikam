#!/usr/bin/env python3
"""Exact source-illustration follow-up, preservation, and current word-pool checks."""
from pathlib import Path
from html import unescape
from html.parser import HTMLParser
import json
import re
import subprocess
from verify_analogy_fidelity_pass import reconstruct_before_analogy_fidelity
from verify_borderline_el10_followup import reconstruct_before_followup
ROOT=Path(__file__).resolve().parents[2]
LEDGER=json.loads((ROOT/"src/docs/editorial/data/borderline_source_review_2026_12_02.json").read_text(encoding="utf-8"))
ARCHIVE="src/archive/pre-borderline-source-review-2026-12-02"
DEPTH=re.compile(r'<details class="hikam-source-depth-inline"[^>]*>[\s\S]*?</details>')
def before(path):
    return subprocess.check_output(["git","show",LEDGER["baseline"]+":"+path],cwd=ROOT).decode("utf-8")
def chapter(raw,key):
    m=re.search(r'<section class="chapter(?: rtl)?" id="ch'+key+r'"[^>]*>',raw)
    assert m,key
    return raw[m.start():raw.index("\n</section>",m.end())+len("\n</section>")]
def body(ch):
    return ch.split('<div class="chapter-body">',1)[1].split('<nav class="chapter-endnav"',1)[0]
def reconstruct_before_borderline(path):
    raw=reconstruct_before_followup(path)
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
                    assert expected.count(edit["before"])==1,(key,"predecessor fragment",edit["before"][:70])
                    expected=expected.replace(edit["before"],edit["after"],1)
                assert live==expected,(key,"unrecorded change")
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
    assert raw==prior,("Outside borderline scope",path)
    return raw
def plain(x):
    return " ".join(unescape(re.sub(r'<[^>]+>','',x)).split())
def boxes(s):
    out=[]
    for start in re.finditer(r'<div class="analogy">',s):
        n=0
        for m in re.finditer(r'</?div\b[^>]*>',s[start.start():]):
            n+=-1 if m[0].startswith("</") else 1
            if n==0:
                out.append(s[start.start():start.start()+m.end()])
                break
        else: raise AssertionError("Unclosed analogy")
    return out
def compiler(s):
    return [b for b in boxes(DEPTH.sub("",body(s))) if re.search(r'ELI?10|تقريب تعليمي من صياغة الملاحظات|مثال للتقريب — سؤالان في ملفين',b,re.I)]
class Count(HTMLParser):
    aids=set("box analogy tbl-wrap golden-quote checkpoint section-objective concept-rel hierarchy comparison historical-timeline".split())
    void=set("area base br col embed hr img input link meta param source track wbr".split())
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.stack=[];self.count=[0,0,0];self.split=[0,0,0]
    def handle_starttag(self,t,a):
        c=set(dict(a).get("class","").split())
        if t not in self.void:self.stack.append((t,"hikam-source-depth-inline" in c,bool(self.aids&c)))
    def handle_endtag(self,t):
        for i in range(len(self.stack)-1,-1,-1):
            if self.stack[i][0]==t:
                self.stack=self.stack[:i];break
    def handle_data(self,s):
        k=2 if any(d for _,d,_ in self.stack) else 1 if any(a for _,_,a in self.stack) else 0
        self.count[k]+=sum(any(c.isalnum() for c in w) for w in s.split())
        self.split[k]+=len(s.split())
def main():
    assert {e["id"] for e in LEDGER["changes"]}=={"1-1-3","2-1-8","3-4-3"}
    assert len(LEDGER["cueUpdates"])==1
    assert {p.name for p in (ROOT/ARCHIVE).glob("*.html")}=={f"dossier-{e['id'].replace('-', '.')}.html" for e in LEDGER["changes"]}
    for p in (ROOT/"src/chapters").glob("subtopic-*.html"):
        reconstruct_before_borderline(p.relative_to(ROOT).as_posix())
    reconstruct_before_borderline("src/reading_companions.json")
    total=0
    for e in LEDGER["changes"]:
        key=e["id"];path=f"src/chapters/subtopic-{key.rsplit('-',1)[0]}.html"
        old=chapter(before(path),key);live=chapter(reconstruct_before_analogy_fidelity(path),key)
        assert old.split('<div class="chapter-body">')[0]==live.split('<div class="chapter-body">')[0],key
        assert old.split('<nav class="chapter-endnav"')[1]==live.split('<nav class="chapter-endnav"')[1],key
        for pat in (r'<h[234]\b[^>]*>[\s\S]*?</h[234]>',r'<section class="hikam-source-depth-item" id="[^"]+"',r'<p class="hikam-source-depth-citation">[\s\S]*?</p>',r'<details class="hikam-source-depth-inline"[^>]*>',r'<p id="[^"]+"'):
            assert re.findall(pat,old)==re.findall(pat,live),(key,pat)
        assert compiler(live)==compiler(old),key
        def shape(ch):
            return [(t.count('scope="col"'),t.count('scope="row"')) for t in re.findall(r'<table class="comparison">[\s\S]*?</table>',body(ch))]
        assert shape(old)==shape(live),key
        before_boxes=boxes(DEPTH.sub("",body(old)));after_boxes=boxes(DEPTH.sub("",body(live)))
        assert (len(before_boxes),len(after_boxes))==(e["old_analogies"],e["new_analogies"]),key
        total+=len(after_boxes)-len(before_boxes)
        for d in DEPTH.finditer(body(live)):assert body(live)[:d.start()].rstrip().endswith("</p>"),key
        if key=="1-1-3":
            assert sum("Sodium and Potassium" in b and "glow blue" in b for b in after_boxes)==1
            assert not re.search(r'\bswans?\b|\bsulphur\b',DEPTH.sub("",body(live)),re.I)
        elif key=="2-1-8":
            assert sum("تمثيل أفلاطون من المصدر: ربابنة السفن (ص ٢)" in b and "الأوليغاركية" not in b and "الأوليجاركية" in b for b in after_boxes)==1
        else:
            assert sum("تصوير المصدر: حروف الشفرة وتآزر التغيّرات (ص ٢٨٧)" in b and "عمرو شريف" in b for b in after_boxes)==1
        w=Count();w.feed(body(live))
        if key=="3-4-3":p,a,_=w.split
        else:p,a,_=w.count
        assert p<=850 and a<=1150 and p+a<=2000,(key,p,a)
        print(f"PASS {key}: {p} prose + {a} aids; {len(after_boxes)} analogy containers; exact local isolation")
    assert total==2,total
    manifest=json.loads((ROOT/"src/reading_companions.json").read_text(encoding="utf-8"))
    assert len(manifest["companions"])==526
    for cue in LEDGER["cueUpdates"]:
        item=next(c for c in manifest["companions"] if c["id"]==cue["id"])
        assert item["passage"]==cue["newPassage"] and item["text"]==cue["text"] and item["text"] in item["passage"]
    for path in ("src/main.html","src/philosophy_notes.css","src/philosophy_notes.js","src/reading_companions.js","src/offline-reader.js","src/build.py","src/service-worker.template.js"):
        assert (ROOT/path).read_text(encoding="utf-8")==before(path),path
    print("PASS: two source containers, one refined source example, no EL10 additions; three full predecessors, intact revisions, Source Depth and Companion anchors; word ceilings retained")
if __name__=="__main__":main()
