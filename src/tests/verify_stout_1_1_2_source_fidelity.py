#!/usr/bin/env python3
"""Stout 1.1.2 source-led study-aid roles and direct-exposition regression."""
from html import unescape
from html.parser import HTMLParser
from pathlib import Path
import json
import re
import hashlib
ROOT=Path(__file__).resolve().parents[2]
source=(ROOT/"src/chapters/subtopic-1-1.html").read_text(encoding="utf-8")
begin=source.index('<section class="chapter" id="ch1-1-2"')
end=source.index('<section class="chapter" id="ch1-1-3"',begin)
chapter=source[begin:end]
body=chapter[chapter.index('<div class="chapter-body">'):chapter.index('<nav class="chapter-endnav"')]
revision=chapter[chapter.index('<div class="end-block">'):]
class CountLayers(HTMLParser):
    classes = {"box", "analogy", "tbl-wrap", "golden-quote", "checkpoint",
               "section-objective", "concept-rel", "hierarchy"}
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.stack = []
        self.counts = {"prose":0, "aids":0, "depth":0}
    def handle_starttag(self, tag, attrs):
        props = dict(attrs)
        classes = set(props.get("class", "").split())
        depth = "hikam-source-depth-inline" in classes
        aid = bool(self.classes.intersection(classes))
        self.stack.append((tag, depth, aid))
    def handle_endtag(self, tag):
        for i in range(len(self.stack)-1, -1, -1):
            if self.stack[i][0] == tag:
                self.stack = self.stack[:i]
                break
    def handle_data(self, text):
        words = [w for w in text.split() if any(c.isalnum() for c in w)]
        if any(depth for _,depth,_ in self.stack):
            self.counts["depth"] += len(words)
        elif any(aid for _,_,aid in self.stack):
            self.counts["aids"] += len(words)
        else:
            self.counts["prose"] += len(words)


def count(fragment):
    parser=CountLayers()
    parser.feed(fragment)
    return parser.counts
archive=(ROOT/"src/archive/pre-redevelopment-2026-11-21/dossier-1.1.2-before-2026-12-01-study-aid-refinement.html").read_bytes()
assert hashlib.sha1(f"blob {len(archive)}\0".encode()+archive).hexdigest()=="c55cc9f4c6f3a4072055633b48b7e67df17e5cae"
previous=archive.decode("utf-8")
previous_body=previous[previous.index('<div class="chapter-body">'):previous.index('<nav class="chapter-endnav"')]
print("BEFORE:",count(previous_body),flush=True)
counts=count(body)
assert 0 < counts["prose"] <= 850 and 0 < counts["aids"] <= 1150, counts
assert counts["prose"] + counts["aids"] <= 2000 and counts["depth"] > 0, counts
print("AFTER:",counts,flush=True)
assert 'id="ch1-1-2" style="--hue:228;"' in chapter
assert 'Original author: <strong>Rowland Stout</strong>' in chapter
assert '<h1 class="chapter-title">Twentieth-Century Moral Philosophy</h1>' in chapter
assert "The faculty of intuition sounds like a fig leaf for mere opinion or prejudice." in body
assert "Source Example — Yellow (p. 854)." in body
assert "Source Example — The tree surgeon (p. 866)." in body
assert body.count("EL10 — ")==1
assert "a rights-capable holder’s interest grounds a right when sufficient" in body
assert "well-being must supply sufficient reason" in body
assert len(re.findall(r'<h2 class="sec">',body))==7
assert all(f'class="{k}"' not in body for k in ("box tip","checkpoint","hierarchy"))
visible=re.sub(r'<details class="hikam-source-depth-inline"[\s\S]*?</details>',"",body)
def flat(s):
    return " ".join(unescape(re.sub(r"<[^>]+>","",s)).split())
def words(s):
    return sum(any(c.isalnum() for c in w) for w in flat(s).split())
vis=flat(visible).lower()
for term in ["extension","intension","open question argument","internalism","reflective equilibrium","weaker construction","stronger","westermarck","perry","ideal-observer","brandt","harman","rational ethical reflection","interpersonal open question","morally relevant","geach","blackburn","gibbard","marks of truth","metaphysically queer","epistemologically queer","secondary-quality","altruism","practical identity","perceptional intuitionism","dogmatic intuitionism","philosophical intuitionism","fidelity","reparation","gratitude","non-maleficence","non-inferential","dancy","rationally","thick ethical concepts","gilligan","murdoch","buber","levinas","scheler","anscombe","macintyre","motivational set","davidson","causal origination","alternative possibilities","chisholm","dennett","frankfurt","reactive attitudes","radical choice","ambiguity","experience-machine","ramsey","harsanyi","sentient beings","future generations","release the murderer","generalization principle","lyons","prisoners' dilemma","gauthier","gewirth","thomson","raz","scanlon","veil of ignorance","habermas"]:
    assert term in vis,term
# Extended discussion remains in the full reading, including adjacent optional detail.
for term in ["quine's","homeostatic clusters","brandom","beauchamp","normative reasons","cost–benefit","motive-utilitarian","dworkin","critical level","alternative possibilities","motivational set","beauchamp","cost–benefit","von wright","nussbaum","galen strawson","well-being must supply sufficient reason"]:
    assert term in flat(body).lower(),term
front=chapter[:chapter.index('<div class="chapter-body">')]
roadmap=re.findall(r'<li>([\s\S]*?)</li>',front)
assert len(roadmap)==5 and all(7<=words(x)<=15 and x.startswith("<strong>") for x in roadmap)
limits={"concept":75,"definition":40,"mistake":35,"highyield":40,"memory":30}
inventory={k:[] for k in limits}
memory=[]
for kind,label,payload in re.findall(r'<div class="box (concept|definition|mistake|highyield|memory)"><div class="box-label">([\s\S]*?)</div>([\s\S]*?)</div>',body):
    paras=re.findall(r"<p>([\s\S]*?)</p>",payload)
    inventory[kind].append(sum(words(x) for x in paras))
    assert paras and inventory[kind][-1]<=limits[kind],kind
    if kind=="definition":
        assert 1<=len(paras)<=2 and all(words(x)<=20 for x in paras)
    if kind=="memory":
        memory.append((flat(label).removeprefix("MMemory — "),flat(paras[0])))
assert {k:len(v) for k,v in inventory.items()}=={"concept":1,"definition":11,"mistake":2,"highyield":1,"memory":3},inventory
assert 40<=inventory["concept"][0]<=75
assert memory==[(flat(a),flat(b)) for a,b in re.findall(r"<li><b>(.*?)</b><span>(.*?)</span></li>",revision)]
assert body.count('class="analogy"')==3 and body.count('class="golden-quote"')==1
assert body.count('class="concept-rel"')==0
for term,definition in re.findall(r'<div class="kd-term">(.*?)</div><div class="kd-def">(.*?)</div>',revision):
    assert words(term+" "+definition)<=20,term
for region,shapes in ((body,[[2,5],[3,5],[3,4],[3,4],[3,5],[2,5],[3,3],[3,3],[3,7]]),(revision,[(3,6)])):
    tables=re.findall(r'<table class="comparison">([\s\S]*?)</table>',region)
    assert len(tables)==len(shapes)
    for table,(ncols,nrows) in zip(tables,shapes):
        assert "<caption>" in table and table.count('scope="col"')==ncols and table.count('scope="row"')==nrows
        assert all(words(cell)<=20 for cell in re.findall(r'<t[dh](?: [^>]*)?>([\s\S]*?)</t[dh]>',table))
blocks=re.findall(r'<details class="hikam-source-depth-inline"[\s\S]*?</details>',body)
assert len(blocks)==20
assert body.count('class="hikam-source-depth-item"')==33
for block in blocks:
    assert " open" not in block.split(">",1)[0]
    assert body[:body.index(block)].rstrip().endswith("</p>")
    assert "Rowland Stout" in block and "hikam-source-depth-citation" in block
manifest=json.loads((ROOT/"src/reading_companions.json").read_text(encoding="utf-8"))
cues=[x for x in manifest["companions"] if x["chapter"]=="ch1-1-2"]
assert len(cues)==24
assert all(x["source"]["author"]=="Rowland Stout" and all(851<=p<=878 for p in x["source"]["printedPages"]) for x in cues)
assert all(x.get("simple") and x.get("why_here") and x.get("remember") for x in cues)
assert revision.count('<h2 class="endh">')==6
assert revision.count('class="rev-item"')==14
assert revision.count('class="keydef-item"')==19
assert revision.count('class="keydefs"')==5
prior=(ROOT/"src/archive/pre-redevelopment-2026-11-21/dossier-1.1.2-before-2026-12-01-concise-release.html").read_text(encoding="utf-8")
assert all(x in chapter for x in re.findall(r'<bdi[^>]*>.*?</bdi>',prior))
for cat in ["Short Answer","Long Answer","Comparison","Conceptual","Application"]:
    assert f'<div class="examq-cat">{cat}</div>' in revision
assert '<table class="comparison">' in revision
print("PASS: 1.1.2 source structure, bounded aid inventory",inventory,"max table cell",max(words(c) for c in re.findall(r'<t[dh](?: [^>]*)?>([\s\S]*?)</t[dh]>',chapter)),flush=True)
