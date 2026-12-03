#!/usr/bin/env python3
"""Verify relationship/timeline normalization changes only obsolete layout attributes."""
from pathlib import Path
from collections import Counter
import argparse
import re
import subprocess

ROOT = Path(__file__).resolve().parents[2]
MAP_OLD = '<div class="rel-row" style="flex-direction:row; justify-content:flex-start;">'
MAP_NEW = '<div class="rel-row">'
EVENT_OLD = '<li class="historical-timeline-event" style="padding-inline-start:18px;">'
EVENT_NEW = '<li class="historical-timeline-event">'
EXPECTED = {'concept-rel':36, 'rel-row':100, 'historical-timeline':4, 'historical-timeline-event':15, 'hierarchy':40, 'h-node':151}
def audit(html):
    for cls, expected in EXPECTED.items():
        actual = len(re.findall(r'class="(?:[^"]* )?' + cls + r'(?: [^"]*)?"', html))
        assert actual == expected, (cls, actual, expected)
    assert MAP_OLD not in html and EVENT_OLD not in html
    assert len(re.findall(r'class="rel-row"[^>]*style=',html)) == 0
    assert len(re.findall(r'class="historical-timeline-event"[^>]*style=',html)) == 0
    assert len(re.findall(r'class="rel-badge support"',html)) == 50
    assert len(re.findall(r'class="rel-badge leads"',html)) == 41
    assert len(re.findall(r'class="rel-badge contra"',html)) == 9

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--base',required=True)
    args=p.parse_args()
    modules=sorted((ROOT/'src/chapters').glob('subtopic-*.html'))
    assert len(modules)==11
    removed=Counter()
    for path in modules:
        before=subprocess.check_output(['git','show',f'{args.base}:{path.relative_to(ROOT).as_posix()}'],cwd=ROOT).decode('utf-8')
        after=path.read_text(encoding='utf-8')
        removed['map']+=before.count(MAP_OLD)
        removed['event']+=before.count(EVENT_OLD)
        assert after==before.replace(MAP_OLD,MAP_NEW).replace(EVENT_OLD,EVENT_NEW), path
    assert removed=={'map':15,'event':8},removed
    audit('\n'.join(p.read_text(encoding='utf-8') for p in modules))
    for path in ('index.html','src/philosophy_study_notes.html'):
        audit((ROOT/path).read_text(encoding='utf-8'))
    assert (ROOT/'src/philosophy_notes.js').read_bytes()==subprocess.check_output(['git','show',f'{args.base}:src/philosophy_notes.js'],cwd=ROOT)
    print('PASS 36 maps / 100 rows, 4 timelines / 15 events, 40 hierarchies / 151 nodes; exactly 23 obsolete layout attributes removed; all other chapter bytes and paginator unchanged',flush=True)

if __name__=='__main__':
    main()
