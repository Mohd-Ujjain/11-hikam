#!/usr/bin/env python3
"""Validate the active bilingual semantic icon contract; optionally prove exact icon-only migration."""
from collections import Counter
from pathlib import Path
import argparse
import re
import subprocess

ROOT = Path(__file__).resolve().parents[2]
RULES = {'concept': ('C', 'م'), 'definition': ('D', 'ت'), 'memory': ('M', 'ذ'),
         'mistake': ('✕', '✕'), 'highyield': ('★', '★')}
EXPECTED = {'concept': 62, 'definition': 295, 'memory': 260, 'mistake': 105, 'highyield': 97}
CHAPTER = re.compile(r'<section class="chapter(?: rtl)?" id="ch\d+-\d+-\d+"[^>]*>')
BOX = re.compile(r'(<div class="box (definition|concept|memory|mistake|highyield)">\s*<div class="box-label">)([\s\S]*?)(</div>)')
ICON = re.compile(r'^<span class="ico" aria-hidden="true">([^<]+)</span>')
OLD_OR_NEW_ICON = re.compile(r'(<div class="box (?:definition|concept|memory|mistake|highyield)">\s*<div class="box-label">)<span class="ico"(?: aria-hidden="true")?>[^<]*</span>')

def strip_icons(html):
    return OLD_OR_NEW_ICON.sub(r'\1', html)

def audit(html):
    counts = Counter()
    languages = Counter()
    chapters = list(CHAPTER.finditer(html))
    for i, chapter in enumerate(chapters):
        ar = 'lang="ar"' in chapter.group()
        body = html[chapter.end():chapters[i+1].start() if i+1 < len(chapters) else len(html)]
        boxes = list(BOX.finditer(body))
        assert len(boxes) == len(re.findall(r'<div class="box (?:definition|concept|memory|mistake|highyield)"[^>]*>', body)), chapter.group()
        for box in boxes:
            family, label = box[2], box[3]
            icon = ICON.match(label)
            assert icon and icon[1] == RULES[family][int(ar)], (chapter.group(), family, label)
            assert label.count('class="ico"') == 1 and label[icon.end():].strip(), (family,label)
            counts[family] += 1
            languages['ar' if ar else 'en'] += 1
    return counts, languages, len(chapters)

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--base', help='Pinned migration base commit; compare every byte outside the decorative icon spans')
    args = parser.parse_args()
    paths = sorted((ROOT / 'src/chapters').glob('subtopic-*.html'))
    assert len(paths) == 11
    source = '\n'.join(p.read_text(encoding='utf-8') for p in paths)
    if args.base:
        for path in paths:
            original = subprocess.check_output(['git','show',f'{args.base}:{path.relative_to(ROOT).as_posix()}'],cwd=ROOT).decode('utf-8')
            current = path.read_text(encoding='utf-8')
            assert strip_icons(original) == strip_icons(current), f'Non-icon chapter change: {path.name}'
        print('PASS byte-for-byte non-icon source preservation in all 11 modules')
    for name, html in [('canonical modules', source), ('published reader', (ROOT/'index.html').read_text(encoding='utf-8')),
                       ('assembled source reader', (ROOT/'src/philosophy_study_notes.html').read_text(encoding='utf-8'))]:
        counts, languages, chapters = audit(html)
        assert counts == EXPECTED and chapters == 62, (name, counts, chapters)
        assert languages == {'en':336,'ar':483}, (name,languages)
        print(f'PASS {name}: {chapters} dossiers, {sum(counts.values())} semantic icons, {dict(languages)}, {dict(counts)}',flush=True)

if __name__ == '__main__':
    main()
