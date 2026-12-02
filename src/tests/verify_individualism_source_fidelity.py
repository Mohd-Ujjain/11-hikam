#!/usr/bin/env python3
"""2.1.6 source, direct-exposition migration and bounded study-aid contract."""
from pathlib import Path
from regression_text import primary_text
from html.parser import HTMLParser
from html import unescape
import hashlib
import json
import re

ROOT = Path(__file__).resolve().parents[2]
chapter_file = (ROOT / "src/chapters/subtopic-2-1.html").read_text(encoding="utf-8")
start = chapter_file.index('<section class="chapter" id="ch2-1-6"')
chapter = chapter_file[start:chapter_file.index("\n</section>", start) + len("\n</section>")]
body = chapter[chapter.index('<div class="chapter-body">'):chapter.index('<nav class="chapter-endnav"')]
revision = chapter[chapter.index('<div class="end-block">'):]
front = chapter[:chapter.index('<div class="chapter-body">')]
def plain(fragment):
    return " ".join(unescape(re.sub(r"<[^>]+>", "", fragment)).split())
def count(fragment):
    return sum(any(c.isalnum() for c in x) for x in plain(fragment).split())

assert chapter.startswith('<section class="chapter" id="ch2-1-6" style="--hue:48;"')
assert '<h1 class="chapter-title">Individualism, Justice, Feminism</h1>' in chapter
assert "Original author: <strong>Jonathan Wolff</strong>" in front and "pp. 177–182" in front
assert len(re.findall(r'<h2 class="sec">', body)) == 6
assert len(re.findall(r'<h2 class="endh">', revision)) == 6
assert len(re.findall(r'class="examq-cat"', revision)) == 5
assert [plain(x) for x in re.findall(r'<div class="examq-cat">(.*?)</div>', revision)] == ["Short Answer","Long Answer","Comparison","Conceptual","Application"]
assert not re.search(r'class="(?:checkpoint|box tip)(?:[" ])', body)
assert body.count('class="analogy"')==3 and body.count("EL10 — ")==2
assert "Source analogy — Wolff on Bradley’s body politic" in body
roadmap = re.findall(r'<li>(.*?)</li>', front, re.S)
assert len(roadmap) == 6 and all(7 <= count(x) <= 15 and x.startswith("<strong>") for x in roadmap)
boxes = list(re.finditer(r'<div class="box (concept|definition|memory|highyield|mistake)">[\s\S]*?</div>\s*((?:<p>[\s\S]*?</p>\s*)+)</div>', body))
limits = {"concept":75,"definition":40,"memory":30,"highyield":40,"mistake":35}
assert len([b for b in boxes if b[1]=="concept"]) == 1 and boxes[0][1] == "concept"
assert 40 <= count(boxes[0][2]) <= 75
for b in boxes:
    entries = re.findall(r"<p>([\s\S]*?)</p>",b[2])
    assert count(b[2]) <= limits[b[1]], (b[1],count(b[2]))
    if b[1]=="definition":
        assert 1 <= len(entries) <= 2
        assert all(count(x)<=20 and plain(x).count(".")<=2 for x in entries)
assert len([b for b in boxes if b[1]=="memory"]) == 3
assert len(re.findall(r'<li><b>.*?</b><span>.*?</span></li>',revision)) == 3
for term,definition in re.findall(r'<div class="kd-term">(.*?)</div><div class="kd-def">(.*?)</div>',revision):
    assert count(term+" "+definition)<=20,term
for memory in re.findall(r'<li><b>.*?</b><span>(.*?)</span></li>',revision):
    assert count(memory)<=30
tables = re.findall(r'<table class="comparison">[\s\S]*?</table>',body)
assert len(tables)==7
for table in tables:
    assert '<caption>' in table
    assert '<th scope="col">' in table and '<th scope="row">' in table
    for row in re.findall(r"<tbody>([\s\S]*?)</tbody>",table):
        assert all(x.startswith('<th scope="row">') for x in re.findall(r"<tr>([\s\S]*?)</tr>",row))
    for cell in re.findall(r"<(?:td|th)(?:\s[^>]*)?>([\s\S]*?)</(?:td|th)>",table):
        assert count(cell)<=20,plain(cell)

depths = list(re.finditer(r'<details class="hikam-source-depth-inline"[\s\S]*?</details>',body))
assert len(depths)==2 and body.count('class="hikam-source-depth-item"')==2
assert sum(map(int,re.findall(r'data-depth-count="(\d+)"',body)))==2
for d in depths:
    assert body[:d.start()].rstrip().endswith("</p>")
    assert ' open' not in d.group(0).split(">",1)[0]
    assert "hikam-source-depth-citation" in d.group(0)
visible=re.sub(r'<details class="hikam-source-depth-inline"[\s\S]*?</details>',"",body)
v=primary_text(visible)
units = [
    ("political power", "right to rule another"),
    ("earlier inquiry", "justice in property distribution"),
    ("Locke's starting point", "naturally free, equal and independent"),
    ("communitarian opposition", "society is prior to the individual"),
    ("communitarian qualification", "perhaps they are not even equal"),
    ("historical distinction", "historical state of nature"),
    ("moral relation", "moral bond"),
    ("analytical model", "irrespective of whether anyone has held all four theses"),
    ("first thesis", "abstract, general principles of justice"),
    ("natural rights distinction", "does not entail belief in natural rights"),
    ("utilitarian ultimate value", "promote happiness"),
    ("second thesis", "paramount importance of freedom and equality"),
    ("third thesis", "first virtue"),
    ("third thesis scope", "whether liberal or non-liberal"),
    ("fourth thesis", "Rights and duties arise from individual actions"),
    ("contract model", "if it did not already exist"),
    ("separable commitments", "might have been impossible without slave labour"),
    ("communitarian alternative", "what makes human society flourish"),
    ("Burke", "Reflections on the Revolution in France"),
    ("Oakeshott", "Rationalism in Politics"),
    ("holist social constitution", "social, cultural and racial inheritance"),
    ("station", "My Station and its Duties"),
    ("organic state quotation", "The state is not put together, but it lives"),
    ("heart example", "Giving the heart liberty to do whatever it wanted would be disastrous"),
    ("socially given duties", "given to them rather than created by their own actions"),
    ("middle range", "range of possibilities"),
    ("Locke non-harm", "duty not to harm others"),
    ("Bradley promises", "Bradley accepts obligations created by voluntary promises or contracts"),
    ("extent of explanation", "how many"),
    ("book's orientation", "do not assume its entire extreme model"),
    ("common criticism", "false picture of human nature and social relations"),
    ("political vision", "misleading and damaging vision"),
    ("conservative objection", "more than is feasible"),
    ("radical objection", "less than is desirable"),
    ("other fronts", "conservatism, communitarianism, socialism and environmentalism"),
    ("feminist case study", "case study of the limits of liberal individualism"),
    ("two lines", "challenges to its adequacy in theory and practice"),
    ("qualified first demand", "Perhaps the earliest feminist demand was equal rights for women"),
    ("boundary", "the promised feminist arguments are not yet developed in detail"),
]
for label,unit in units:
    assert unit in v,(label,unit)
assert "Perhaps the earliest feminist demand" in v
assert "the promised feminist arguments are not yet developed in detail" in v
assert '<div class="hierarchy">' not in body
manifest=json.loads((ROOT/"src/reading_companions.json").read_text(encoding="utf-8"))
items=[x for x in manifest["companions"] if x["chapter"]=="ch2-1-6"]
assert len(items)==4
assert all(x["source"]["author"]=="Jonathan Wolff" for x in items)
assert all(all(177<=v<=182 for v in x["source"]["printedPages"]) for x in items)
assert all(x.get("simple") and x.get("why_here") and x.get("remember") for x in items)
for item in items:
    matches=[m[1] for m in re.finditer(r"<p(?:\s[^>]*)?>([\s\S]*?)</p>",visible) if plain(item["passage"]) in plain(m[1])]
    assert len(matches)==1,(item["id"],len(matches))
    assert sum(unescape(t).count(item["text"]) for t in re.split(r"<[^>]+>",matches[0]))==1,item["id"]

class Pools(HTMLParser):
    aids={"golden-quote","box","section-objective","hierarchy","tbl-wrap","checkpoint","concept-rel","analogy","historical-timeline"}
    def __init__(self):
        super().__init__(convert_charrefs=True); self.stack=[]; self.words={"prose":0,"aids":0,"depth":0}
    def handle_starttag(self,tag,attrs):
        if tag not in {"br","hr","img","input","meta","link"}: self.stack.append((tag,set(dict(attrs).get("class","").split())))
    def handle_endtag(self,tag):
        for i in range(len(self.stack)-1,-1,-1):
            if self.stack[i][0]==tag:
                del self.stack[i:];break
    def handle_data(self,content):
        classes={cl for _,values in self.stack for cl in values}
        key="depth" if "hikam-source-depth-inline" in classes else "aids" if self.aids&classes else "prose"
        self.words[key]+=sum(any(c.isalnum() for c in x) for x in content.split())
p=Pools();p.feed(body)
# Planning ranges are source-proportionate, not hard caps. The audit records exact counts.
assert p.words["prose"]>0 and p.words["aids"]>0 and p.words["depth"]>0
archive=ROOT/"src/archive/pre-redevelopment-2026-11-21/dossier-2.1.6-before-2026-12-01-study-aid-refinement.html"
raw=archive.read_bytes()
assert hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()=="5e829bb79a1746c89f07d2dd0c3394bee28db0be"
assert hashlib.sha1(b"blob "+str((ROOT/"src/archive/pre-redevelopment-2026-11-21/dossier-2.1.6.html").stat().st_size).encode()+b"\0"+(ROOT/"src/archive/pre-redevelopment-2026-11-21/dossier-2.1.6.html").read_bytes()).hexdigest()=="eb45bb6ac0de1827cbf812bcc0f223c20ce3ed81"
print("PASS: 2.1.6 visible source units, direct-exposition migration structural guard, 7 semantic tables, bounded aids, 4 exact Companions, 2 optional records, 6 revision zones",p.words)
