#!/usr/bin/env python3
"""Moran 1.1.1 source-unit, role and exact predecessor regression."""
from html import unescape
from html.parser import HTMLParser
from pathlib import Path
import json
import re
import hashlib
ROOT=Path(__file__).resolve().parents[2]
source=(ROOT/"src/chapters/subtopic-1-1.html").read_text(encoding="utf-8")
begin=source.index('<section class="chapter" id="ch1-1-1"')
end=source.index('<section class="chapter" id="ch1-1-2"',begin)
chapter=source[begin:end]
body=chapter[chapter.index('<div class="chapter-body">'):chapter.index('<nav class="chapter-endnav"')]
revision=chapter[chapter.index('<div class="end-block">'):]
class CountLayers(HTMLParser):
    classes = {"box", "analogy", "tbl-wrap", "golden-quote", "checkpoint",
               "section-objective", "concept-rel", "hierarchy", "historical-timeline"}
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

archive=(ROOT/"src/archive/pre-redevelopment-2026-11-21/dossier-1.1.1-before-2026-12-01-study-aid-refinement.html").read_bytes()
assert hashlib.sha1(f"blob {len(archive)}\0".encode()+archive).hexdigest()=="732ffc80a78d3b33291faad1bde6a58bf11e0e62"
previous=archive.decode("utf-8")
print("BEFORE:",count(previous[previous.index('<div class="chapter-body">'):previous.index('<nav class="chapter-endnav"')]),flush=True)
counts=count(body)
assert 0 < counts["prose"] <= 850, counts
assert 0 < counts["aids"] <= 1150, counts
assert counts["prose"] + counts["aids"] <= 2000 and counts["depth"] > 0, counts
print("AFTER:",counts,flush=True)
predecessor=(ROOT/"src/archive/pre-redevelopment-2026-11-21/dossier-1.1.1-before-2026-12-01-concise-correction.html").read_bytes()
assert hashlib.sha1(f"blob {len(predecessor)}\0".encode()+predecessor).hexdigest()=="94bd48c34f5e249b263b493f5af2e8dc38d97418"
print("IMMEDIATE PREDECESSOR:",count(predecessor.decode("utf-8").split('<div class="chapter-body">',1)[1].split('<nav class="chapter-endnav"',1)[0]),flush=True)
def flat(s):
    return " ".join(unescape(re.sub(r"<[^>]+>","",s)).split())
def words(s):
    return sum(any(c.isalnum() for c in w) for w in flat(s).split())
assert 'id="ch1-1-1" style="--hue:208;"' in chapter
assert 'Original author: <strong>Dermot Moran</strong>' in chapter
assert chapter.count('<h2 class="sec">')==7
assert all(f'class="{k}"' not in body for k in ("box tip","checkpoint","hierarchy"))
assert body.count('class="historical-timeline-event"')==4
assert body.count('class="analogy"')==5 and 'Source thought experiment' in body and body.count('EL10 — ')==4
assert body.count('class="golden-quote"')==2
assert body.count('class="concept-rel"')==0
visible=re.sub(r'<details class="hikam-source-depth-inline"[\s\S]*?</details>',"",body)
vis=flat(visible).lower()
# Essential argumentative units must remain in the closed-depth main reading.
for term in ["croce","professionalization","gödel","ecosophy","mctaggart","normativity","stanley","revisable a priori","bradley","brandom","1844","freud","peano","psychologism","transcendental ego","heidegger","rectoral address","bruno bauch","radical translation","deconstruction","context principle","sense","reference","strawson","quine","reductionism","holism","davidson","third dogma","grammatology","foucault","gadamer","contingency","patočka","besinnung","tarski","sartre","bergson","rawls","fanon","identity and discrimination","fenves","harris","ricoeur","ambiguity","women transformed","moral progress","common sense","ordinary language","anti-catholic","anti-semitic","objective","perhaps nearing its end","inherited metaphysics threatens its establishment","every statement, even a logical law, is revisable","empiricism’s distinctive character becomes doubtful","continuity through revision","few continental thinkers","many-sided problems and plural approaches","discovery and unfolding inquiry"]:
    assert term in vis,term
# Particular historical examples belong in adjacent optional source records.
for term in ("cavaillès","ruth barcan marcus","judith jarvis thomson","nomadic roma","göttingen","homeric gods","parfit","1914 correspondence","1844 manuscripts"):
    assert term in flat(body).lower(),term
front=chapter[:chapter.index('<div class="chapter-body">')]
roadmap=re.findall(r'<li>([\s\S]*?)</li>',front)
assert len(roadmap)==7 and all(7<=words(x)<=15 and x.startswith("<strong>") for x in roadmap)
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
assert {k:len(v) for k,v in inventory.items()}=={"concept":1,"definition":10,"mistake":1,"highyield":1,"memory":2},inventory
assert 40<=inventory["concept"][0]<=75
assert memory==[(flat(a),flat(b)) for a,b in re.findall(r"<li><b>(.*?)</b><span>(.*?)</span></li>",revision)]
for term,definition in re.findall(r'<div class="kd-term">(.*?)</div><div class="kd-def">(.*?)</div>',revision):
    assert words(term+" "+definition)<=20,term
for region,shapes in ((body,[[3,4],[3,5],[3,4],[3,3],[3,6],[3,6],[3,4]]),(revision,[[3,5]])):
    tables=re.findall(r'<table class="comparison">([\s\S]*?)</table>',region)
    assert len(tables)==len(shapes)
    for table,(ncols,nrows) in zip(tables,shapes):
        assert "<caption>" in table and table.count('scope="col"')==ncols and table.count('scope="row"')==nrows
        assert all(words(cell)<=10 for cell in re.findall(r'<t[dh](?: [^>]*)?>([\s\S]*?)</t[dh]>',table))
blocks=re.findall(r'<details class="hikam-source-depth-inline"[\s\S]*?</details>',body)
assert len(blocks)==23 and body.count('class="hikam-source-depth-item"')==23
for block in blocks:
    assert " open" not in block.split(">",1)[0]
    assert body[:body.index(block)].rstrip().endswith("</p>")
    assert "Dermot Moran" in block and "hikam-source-depth-citation" in block
manifest=json.loads((ROOT/"src/reading_companions.json").read_text(encoding="utf-8"))
cues=[x for x in manifest["companions"] if x["chapter"]=="ch1-1-1"]
assert len(cues)==10 and all(x["source"]["author"]=="Dermot Moran" and all(1<=p<=34 for p in x["source"]["printedPages"]) for x in cues)
assert {x["id"] for x in cues}==set(["h111-naturalism-critique","h111-freud-later","h111-husserl-development","h111-frege-politics","h111-tradition-labels","h111-russell-idealism","h111-quine-holism","h111-history-philosophy","h111-europe-concept","h111-political-philosophy-return"])
assert all(x.get("simple") and x.get("why_here") and x.get("remember") for x in cues)
assert revision.count('<h2 class="endh">')==6
for cat in ["Short Answer","Long Answer","Comparison","Conceptual","Application"]:
    assert f'<div class="examq-cat">{cat}</div>' in revision
assert '<table class="comparison">' in revision
assert not re.search(r"\bMoran (?:asks|begins|notes|explains|argues|warns|shows|concludes|observes|reports|traces)\b",visible+revision,re.I)
assert all(x in chapter for x in re.findall(r'<bdi[^>]*>.*?</bdi>',predecessor.decode("utf-8")))
print("PASS: strict aggregate counts",counts)
print("PASS: 1.1.1 source units, direct-exposition structural guard, bounded aids",inventory,"max cell",max(words(c) for c in re.findall(r'<t[dh](?: [^>]*)?>([\s\S]*?)</t[dh]>',chapter)),flush=True)
