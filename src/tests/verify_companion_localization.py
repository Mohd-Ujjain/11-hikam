#!/usr/bin/env python3
"""Only Companion category metadata and screen table presentation may change."""
import json
import re
import subprocess
from collections import Counter
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]
BASE='16dcbe707eb03c4d8e0a89e6b500a072fa659e45'
def old(path):
    return subprocess.check_output(['git','show',BASE+':'+path],cwd=ROOT)
def read(path):
    return (ROOT/path).read_bytes()

chapters={}
for p in sorted((ROOT/'src/chapters').glob('subtopic-*.html')):
    path=p.relative_to(ROOT).as_posix()
    assert old(path)==read(path),path
    s=p.read_text(encoding='utf-8')
    matches=list(re.finditer(r'<section class="chapter(?: rtl)?" id="([^"]+)"[^>]*>',s))
    for i,m in enumerate(matches):
        chapters[m[1]]=('ar' if 'lang="ar"' in m[0] else 'en',s[m.start():matches[i+1].start() if i+1<len(matches) else len(s)])
assert len(chapters)==62
assert read('src/philosophy_notes.js')==old('src/philosophy_notes.js')
assert read('src/main.html')==old('src/main.html')
path='src/reading_companions.json'
prior=json.loads(old(path))
current=json.loads(read(path))
expected=0
for item in prior['companions']:
    lang,_=chapters[item['chapter']]
    label='توضيح سياقي' if lang=='ar' else 'Contextual explanation'
    expected+=item['kind']!=label
    item['kind']=label
assert expected==158
assert prior==current
items=current['companions']
assert Counter(x['kind'] for x in items)=={'Contextual explanation':275,'توضيح سياقي':251}
assert len({x['id'] for x in items})==526
links=[x for x in items if x.get('sourceDepthId')]
assert len(links)==404
for item in links:
    assert chapters[item['chapter']][1].count('id="'+item['sourceDepthId']+'"')==1,item['id']
assert sum(len(re.findall(r'<details class="hikam-source-depth-inline"[^>]*data-depth-chapter=',s)) for _,s in chapters.values())==113
css=read('src/philosophy_notes.css').decode()
previous=old('src/philosophy_notes.css').decode()
assert css.startswith(previous.rstrip()+'\n')
addition=css[len(previous.rstrip()):]
assert '@media screen {' in addition and '@media print' not in addition and '.end-block' not in addition
for path in ('index.html','src/philosophy_study_notes.html'):
    s=read(path).decode()
    payload=re.search(r'<script type="application/json" id="hikamReadingCompanionsData">([\s\S]*?)</script>',s)
    assert payload and json.loads(payload[1])==current,path
assert (ROOT/'src/docs/editorial/REVISION_BLOCK_CONSISTENCY_AUDIT_DEFERRED_2026_12_03.md').is_file()
print('PASS 526 exact Companion records, 158 category changes only, 404 valid associations, 113 retained attributes; all 11 canonical chapter files, reader/paginator and print CSS preserved; generated manifests match',flush=True)
