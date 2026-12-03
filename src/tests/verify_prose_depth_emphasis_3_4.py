#!/usr/bin/env python3
"""Bold-only scope, source text identity and ledger regression for all 3.4 prose/depth."""
from html.parser import HTMLParser
from html import unescape
from pathlib import Path
import hashlib
import re
import json

ROOT=Path(__file__).resolve().parents[2]
OLD=ROOT/"src/archive/pre-prose-emphasis-2026-12-03/subtopic-3-4.html"
NEW=ROOT/"src/chapters/subtopic-3-4.html"
LEDGER=json.loads((ROOT/"src/docs/editorial/data/PROSE_DEPTH_EMPHASIS_3_4_2026_12_03.json").read_text(encoding="utf-8"))
PIN="ff9767744e1056b10e8431724d86230dabc49117"

def git_blob(raw):
    return hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()

def unbold(s):
    return re.sub(r"</?(?:strong|b)>","",s)

def words(s):
    return sum(any(c.isalnum() for c in x) for x in s.split())

def plain(s):
    return " ".join(unescape(re.sub(r"<[^>]+>","",s)).split())

class Paragraphs(HTMLParser):
    def __init__(self, text):
        super().__init__(convert_charrefs=False)
        self.text=text
        self.line_offsets=[0]
        for m in re.finditer("\n",text):
            self.line_offsets.append(m.end())
        self.stack=[]
        self.rows=[]
        self.active=None
        self.feed(text)
        self.close()
    def absolute_position(self):
        l,c=self.getpos()
        return self.line_offsets[l-1]+c
    def handle_starttag(self, tag, attrs):
        a=dict(attrs); c=(a.get("class") or "").split()
        node=(tag,c,a.get("id"))
        if tag=="p":
            body=next((i for i,x in enumerate(self.stack) if "chapter-body" in x[1]),None)
            chapter=next((x[2] for x in self.stack if x[0]=="section" and "chapter" in x[1]),None)
            if body is not None and chapter:
                parents=self.stack[body+1:]
                record=next((x for x in parents if "hikam-source-depth-item" in x[1]),None)
                if not parents or (record and parents[-1]==record and "hikam-source-depth-citation" not in c):
                    assert not self.active
                    self.active=(chapter,"depth" if record else "main",record[2] if record else None,self.absolute_position(),len(self.stack))
        if tag not in ("area","base","br","col","embed","hr","img","input","link","meta","param","source","track","wbr"):
            self.stack.append(node)
    def handle_startendtag(self,tag,attrs):
        self.handle_starttag(tag,attrs)
        if self.stack and self.stack[-1][0]==tag:
            self.handle_endtag(tag)
    def handle_endtag(self,tag):
        index=next((i for i in range(len(self.stack)-1,-1,-1) if self.stack[i][0]==tag),None)
        if index is None:
            return
        if tag=="p" and self.active and self.active[4]==index:
            ch,layer,record,start,_=self.active
            end=self.text.index(">",self.absolute_position())+1
            self.rows.append((ch,layer,record,start,end,self.text[start:end]))
            self.active=None
        self.stack=self.stack[:index]

def scope_skeleton(s,rows):
    out=[]; cursor=0
    for ch,layer,record,start,end,p in rows:
        out.extend([s[cursor:start],unbold(p)])
        cursor=end
    out.append(s[cursor:])
    return "".join(out)

def counts(rows):
    stats={}
    for ch,layer,record,start,end,p in rows:
        x=stats.setdefault(ch,{}).setdefault(layer,dict(paragraphs=0,words=0,boldWords=0,runs=0,withBold=0))
        runs=re.findall(r"<(?:strong|b)>([\s\S]*?)</(?:strong|b)>",p)
        x["paragraphs"]+=1; x["words"]+=words(plain(p))
        x["boldWords"]+=sum(words(plain(v)) for v in runs); x["runs"]+=len(runs); x["withBold"]+=bool(runs)
    return stats

old_bytes=OLD.read_bytes()
assert git_blob(old_bytes)==PIN, "predecessor blob changed"
old=old_bytes.decode("utf-8"); new=NEW.read_text(encoding="utf-8")
a=Paragraphs(old).rows; b=Paragraphs(new).rows
assert len(a)==len(b)==494
assert [x[:3] for x in a]==[x[:3] for x in b]
assert scope_skeleton(old,a)==scope_skeleton(new,b), "change outside scoped bold markup"
assert sum(x[5]!=y[5] for x,y in zip(a,b))==471
assert old.count('class="hikam-source-depth-item"')==new.count('class="hikam-source-depth-item"')==413
assert old.count('class="hikam-source-depth-inline"')==new.count('class="hikam-source-depth-inline"')==77
for ch in LEDGER["paragraphs"]:
    for layer in ("main","depth"):
        paras=[p for p in b if p[0]==ch["chapter"] and p[1]==layer]
        assert len(paras)==len(ch[layer])
        for i,(row,p) in enumerate(zip(ch[layer],paras),1):
            markup=p[5]
            assert row["paragraph"]==i and row.get("record")==p[2]
            runs=re.findall(r"<strong>([\s\S]*?)</strong>",markup)
            assert bool(runs)==bool(row["selected"]) and not any("<" in r for r in runs), (ch["chapter"],layer,i)
            assert [unescape(r) for r in runs]==row["markupSpans"],(ch["chapter"],layer,i)
            assert words(plain(markup))==row["words"]
            n=sum(words(plain(r)) for r in runs)
            assert 0<=n<row["words"] and n==row["boldWords"],(ch["chapter"],layer,i)
assert counts(b)=={v["chapter"]:{k:v[k] for k in ("main","depth")} for v in LEDGER["statistics"]}
assert sum(p[1]=="main" for p in b)==81
assert sum(p[1]=="depth" for p in b)==413
manifest=json.loads((ROOT/"src/reading_companions.json").read_text(encoding="utf-8"))
cues=[x for x in manifest["companions"] if re.fullmatch(r"ch3-4-[2-9]",x["chapter"])]
assert len(cues)==48
for x in cues:
    matches=[p[5] for p in b if p[0]==x["chapter"] and p[1]=="main" and " ".join(x["passage"].split()) in plain(p[5])]
    assert len(matches)==1,(x["id"],"paragraph")
    nodes=[unescape(t) for t in re.split(r"<[^>]+>",matches[0])]
    assert sum(n.count(x["text"]) for n in nodes)==1,(x["id"],"cue")
print("BEFORE",json.dumps(counts(a)),flush=True)
print("AFTER",json.dumps(counts(b)),flush=True)
print("PASS all 494 paragraphs: 471 changed, 23 deliberately unbolded; byte-identical text and non-bold markup, 413 depth records / 77 groups, exact 48 Companion cues and ledger",flush=True)
