#!/usr/bin/env python3
"""Verify the four conclusion-only additions and exact frontmatter migration."""
import argparse
from collections import Counter
from pathlib import Path
import re
import subprocess

ROOT=Path(__file__).resolve().parents[2]
OLD='<div class="chapter-source" style="color:var(--parchment)">'
NEW='<div class="chapter-source">'
QUESTIONS={
    "<h2 class=\"sec\"><span class=\"secnum\">§VII</span>Conclusion — Converging Traditions</h2>": "In what sense did Aristotelian, Humean and Kantian traditions converge without resolving their disputes?",
    "<h2 class=\"sec\"><span class=\"secnum\">§V</span>Conclusion</h2>": "How do the epistemology and metaphysics of science differ in their central tasks?",
    "<h2 class=\"sec\"><span class=\"secnum\">§IV</span>Conclusion — Three Different Investigations</h2>": "How do Sartre, Foucault and Derrida differ in their philosophical approaches and ends?",
    "<h2 class=\"sec\"><span class=\"secnum\">§VI</span>Conclusion — A Powerful but Unfinished Investigation</h2>": "Why is Aristotle’s attempt to reconcile being, change and intelligibility powerful yet unfinished?",
}
def audit(s):
    # Count only authored chapter frontmatter and body, not JS strings or other page templates.
    chapters=re.findall(r'<section\b[^>]*class="chapter(?: [^"]*)?"[^>]*\bid="ch\d+-\d+-\d+"[^>]*>[\s\S]*?<nav class="chapter-endnav"',s)
    assert len(chapters)==62,('chapter blocks',len(chapters))
    s='\n'.join(chapters)
    assert len(re.findall(r'class="chapter-source"',s))==62
    assert OLD not in s
    assert len(re.findall(r'<h2 class="sec"[^>]*>',s))==451,('headings',len(re.findall(r'<h2 class="sec"[^>]*>',s)))
    assert len(re.findall(r'class="section-objective"',s))==451
    assert len(re.findall(r'<h2 class="sec"[^>]*>[\s\S]*?</h2>\s*<div class="section-objective"',s))==451
    roads=re.findall(r'<div class="in-this-chapter"[^>]*>[\s\S]*?</ol>',s)
    assert len(roads)==62
    assert sum(len(re.findall(r'<li(?:\s|>)',r)) for r in roads)==444
    for h,q in QUESTIONS.items():
        assert h+'\n    <div class="section-objective"><b>This section answers:</b> '+q+'</div>' in s

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--base',required=True)
    args=p.parse_args()
    paths=sorted((ROOT/'src/chapters').glob('subtopic-*.html'))
    assert len(paths)==11
    removed=added=0
    for path in paths:
        before=subprocess.check_output(['git','show',f'{args.base}:{path.relative_to(ROOT).as_posix()}'],cwd=ROOT).decode('utf-8')
        expected=before.replace(OLD,NEW)
        removed+=before.count(OLD)
        for h,q in QUESTIONS.items():
            n=before.count(h)
            added+=n
            expected=expected.replace(h,h+'\n    <div class="section-objective"><b>This section answers:</b> '+q+'</div>')
        assert expected==path.read_text(encoding='utf-8'),path
    assert (removed,added)==(26,4),(removed,added)
    audit('\n'.join(p.read_text(encoding='utf-8') for p in paths))
    for path in ('index.html','src/philosophy_study_notes.html'):
        audit((ROOT/path).read_text(encoding='utf-8'))
    assert (ROOT/'src/philosophy_notes.js').read_bytes()==subprocess.check_output(['git','show',f'{args.base}:src/philosophy_notes.js'],cwd=ROOT)
    print('PASS 451/451 objectives; exactly four added, 26 colour attributes removed, 62 source lines, 444 roadmap entries preserved; every other chapter byte and paginator unchanged',flush=True)
if __name__=='__main__':
    main()
