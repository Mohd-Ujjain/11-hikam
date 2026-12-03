#!/usr/bin/env python3
"""Verify analogy structure, default and explicit icon contract, exact presentation-only migration."""
from collections import Counter
from pathlib import Path
import argparse
import re
import subprocess
from verify_callout_headings import validate as validate_headings
from verify_callout_icons import CHAPTER

ROOT = Path(__file__).resolve().parents[2]
OPEN = '<div class="analogy">'
SLOT = '<div class="aico" aria-hidden="true">'
STANDARD = re.compile(r'^<div class="analogy"><div class="aico" aria-hidden="true">([^<]*)</div><div><div class="box-label">([\s\S]*?)</div><p(?:\s[^>]*)?>')
LEGACY = re.compile(r'^<div class="analogy"><div class="aico"[^>]*>[\s\S]*?</div><div class="atext"><strong>([\s\S]*?)</strong> ([\s\S]*?)</div></div>$')
ALT = re.compile(r'^<div class="analogy"><div class="an-title">([\s\S]*?)</div>([\s\S]*?)</div>$')
ALLOWED = set('🌼 🗺️ 📚 🟡 🌳 🧪 👁️ ☕ ✍️ 🚗 🍨 ⚽ 💊 🩺 🪙 🚢 🎨 ✈️ 🧭 🚆 ⏰ ⚖️ 🏗️ 🔑 📖 🎼 ⚡ 🧱 ⌚ 🔐 🍰 🔤 🪤 ⚙️ 🪨 💻 🛁 📦 🏭 🖨️ 🗿 🖼️ 🎞️ 🌾 🧤 📝 🌱 ☀️ ✉️ 🖥️ 🏠'.split())

def blocks(text):
    for m in re.finditer(re.escape(OPEN),text):
        depth=0
        for tag in re.finditer(r'</?div\b[^>]*>',text[m.start():]):
            depth += -1 if tag[0].startswith('</') else 1
            if depth == 0:
                end=m.start()+tag.end()
                yield m.start(),end,text[m.start():end]
                break
        else:
            raise AssertionError('Unclosed analogy')

def normalize(raw):
    if 'class="atext"' in raw:
        m=LEGACY.fullmatch(raw)
        assert m, raw[:200]
        return OPEN+SLOT+'</div><div><div class="box-label">'+m[1]+'</div><p>'+m[2]+'</p></div></div>'
    if 'class="an-title"' in raw:
        m=ALT.fullmatch(raw)
        assert m, raw[:200]
        return OPEN+SLOT+'</div><div><div class="box-label">'+m[1]+'</div>'+m[2]+'</div></div>'
    n=re.sub(r'^<div class="analogy"><div class="aico"[^>]*>[\s\S]*?</div>',OPEN+SLOT+'</div>',raw,count=1)
    assert STANDARD.match(n),raw[:200]
    return n

def compare(before,after):
    a,b=list(blocks(before)),list(blocks(after))
    assert len(a)==len(b)
    pos1=pos2=0
    legacy=0
    for old,new in zip(a,b):
        assert before[pos1:old[0]]==after[pos2:new[0]],'Unrelated chapter content changed'
        assert normalize(old[2])==normalize(new[2]),('Changed analogy title or text',old[2][:200],new[2][:200])
        legacy+=int('class="atext"' in old[2] or 'class="an-title"' in old[2])
        pos1,pos2=old[1],new[1]
    assert before[pos1:]==after[pos2:]
    return legacy

def audit(html):
    chapters=list(CHAPTER.finditer(html))
    counts=Counter()
    selected=[]
    for i,ch in enumerate(chapters):
        id_=re.search(r'id="([^"]+)"',ch.group())[1]
        body=html[ch.end():chapters[i+1].start() if i+1<len(chapters) else len(html)]
        rows=list(blocks(body))
        if rows: counts['dossiers']+=1
        for _,_,raw in rows:
            m=STANDARD.match(raw)
            assert m and m[2].strip() and raw.endswith('</div></div>'),(id_,raw[:200])
            assert raw.count('class="aico"')==1 and raw.count('class="box-label"')==1,(id_,raw[:200])
            assert 'class="atext"' not in raw and 'class="an-title"' not in raw
            symbol=m[1]
            assert not symbol or symbol in ALLOWED,(id_,symbol)
            counts['custom' if symbol else 'default']+=1
            selected.append((id_,symbol,normalize(raw)))
    assert counts=={'dossiers':56,'custom':80,'default':88},counts
    validate_headings(html) # All 819 semantic boxes, including fixed Memory Aid icons
    return selected,counts

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--base')
    args=parser.parse_args()
    modules=sorted((ROOT/'src/chapters').glob('subtopic-*.html'))
    assert len(modules)==11
    canonical,counts=audit('\n'.join(p.read_text(encoding='utf-8') for p in modules))
    for name in ['index.html','src/philosophy_study_notes.html']:
        assert audit((ROOT/name).read_text(encoding='utf-8'))[0]==canonical,name
    if args.base:
        legacy=0
        for p in modules:
            old=subprocess.check_output(['git','show',f'{args.base}:{p.relative_to(ROOT).as_posix()}'],cwd=ROOT).decode('utf-8')
            legacy+=compare(old,p.read_text(encoding='utf-8'))
        assert legacy==4,legacy
        print('PASS exact non-analogy bytes; all 168 original titles and body markup retained; four legacy layouts normalized',flush=True)
    css=(ROOT/'src/philosophy_notes.css').read_text(encoding='utf-8')
    assert '.analogy > .aico:empty::before{content:"💡";}' in css
    print(f'PASS all 168 analogy containers: {dict(counts)}; all 819 semantic boxes unchanged; both assembled readers match',flush=True)

if __name__=='__main__':
    main()
