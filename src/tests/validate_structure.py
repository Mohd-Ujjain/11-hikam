#!/usr/bin/env python3
"""No-dependency check of authored subtopics and the assembled 62-dossier book.

Validates the book's identity, chapter uniqueness, revision blocks, internal links,
and that every authored subtopic contributes to the compiled reader.
"""
from html.parser import HTMLParser
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / 'src'

class Book(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids = []
        self.refs = []
        self.chapters = []
        self.revision = 0
    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if a.get('id'): self.ids.append(a['id'])
        if tag == 'a' and a.get('href','').startswith('#'):
            self.refs.append(a['href'][1:])
        classes = a.get('class','').split()
        if tag == 'section' and 'chapter' in classes:
            self.chapters.append((a.get('id',''), a.get('lang',''), 'rtl' in classes))
        if 'end-block' in classes: self.revision += 1


# Strict authored-tree checks: HTMLParser does not itself enforce nesting.
# Validate the explicit tags before a browser silently repairs them.
VOID = set('area base br col embed hr img input link meta param source track wbr'.split())

class Element:
    def __init__(self, tag, attrs=(), parent=None, line=0):
        self.tag, self.attrs, self.parent, self.line = tag, dict(attrs), parent, line
        self.children = []
        self.classes = set(self.attrs.get('class', '').split())
    def has(self, name):
        return name in self.classes
    def walk(self):
        for child in self.children:
            yield child
            yield from child.walk()

class ExplicitTree(HTMLParser):
    def __init__(self, name):
        super().__init__(convert_charrefs=True)
        self.name = name
        self.root = Element('root')
        self.stack = [self.root]
    def handle_starttag(self, tag, attrs):
        parent = self.stack[-1]
        node = Element(tag, attrs, parent, self.getpos()[0])
        parent.children.append(node)
        if tag not in VOID:
            self.stack.append(node)
    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        if tag not in VOID:
            self.handle_endtag(tag)
    def handle_endtag(self, tag):
        actual = self.stack[-1]
        assert actual.tag == tag, (
            f'{self.name}:{self.getpos()[0]}: closing {tag} while '
            f'{actual.tag}.{actual.attrs.get("class", "")} from line {actual.line} is open')
        self.stack.pop()
    def close(self):
        super().close()
        assert len(self.stack) == 1, f'{self.name}: unclosed tags {[(x.tag,x.line) for x in self.stack[1:]]}'

def named(node, name):
    return [x for x in node.walk() if x.has(name)]

def verify_chapter_architecture(chapter):
    ident = chapter.attrs['id']
    required = ['chapter-frontmatter', 'chapter-body', 'chapter-endnav', 'end-block']
    assert len(chapter.children) == 4 and all(
        child.has(role) for child, role in zip(chapter.children, required)), (ident, 'chapter sibling order')
    front, body, nav, revision = chapter.children
    assert nav.tag == 'nav', (ident, 'chapter navigation element')
    for role in required:
        assert len(named(chapter, role)) == 1, (ident, 'duplicate structural layer', role)
    headings = named(revision, 'endh')
    assert len(headings) == 6 and all(
        h.parent is revision and h.tag == 'h2' for h in headings), (ident, 'revision headings must be siblings')
    positions = [revision.children.index(h) for h in headings] + [len(revision.children)]
    sections = [revision.children[a+1:b] for a,b in zip(positions, positions[1:])]
    assert all(sections), (ident, 'empty revision function')
    assert any(n.tag == 'p' for n in sections[0]), (ident, 'summary')
    assert len(sections[1]) == 1 and sections[1][0].has('revision-sheet'), (ident, 'revision sheet')
    grids = named(sections[1][0], 'rev-grid')
    assert len(grids) == 1 and grids[0].parent is sections[1][0] and grids[0].children, (ident, 'revision grid')
    assert all(n.has('rev-item') for n in grids[0].children), (ident, 'revision grid children')
    definitions = []
    for group in sections[2]:
        assert group.has('keydefs') and group.children, (ident, 'definition groups')
        for item in group.children:
            assert item.has('keydef-item') and len(item.children) == 2 and (
                item.children[0].has('kd-term') and item.children[1].has('kd-def')), (ident, 'nested/malformed definition', item.line)
            definitions.append(item)
    assert len(definitions) == len(named(revision, 'keydef-item')), (ident, 'misplaced definition')
    assert any(n.has('tbl-wrap') or n.has('keytable-note') for n in sections[3]), (ident, 'key table or return note')
    assert any(n.has('memlist') for n in sections[4]), (ident, 'memory collection')
    categories = []
    questions = 0
    for group in sections[5]:
        assert group.has('examq') and group.children and len(group.children)%2 == 0, (ident, 'exam wrapper')
        for label, items in zip(group.children[::2], group.children[1::2]):
            assert label.has('examq-cat') and items.tag in ('ol','ul') and items.children, (ident, 'exam category')
            assert all(x.tag == 'li' for x in items.children), (ident, 'exam list children')
            categories.append(label)
            questions += len(items.children)
    assert len(categories) == 5 and len(named(revision,'examq-cat')) == 5, (ident, 'five examination categories')
    disclosures = named(body, 'hikam-source-depth-inline')
    for d in disclosures:
        assert d.tag == 'details' and d.parent is body and 'open' not in d.attrs, (ident, 'native closed body disclosure')
        i = body.children.index(d)
        assert i > 0 and body.children[i-1].tag == 'p', (ident, 'non-paragraph-adjacent disclosure', d.line)
        assert d.children and d.children[0].tag == 'summary', (ident, 'disclosure summary')
        records = named(d, 'hikam-source-depth-item')
        assert records and len(records) == int(d.attrs['data-depth-count']), (ident, 'depth count')
        for record in records:
            assert record.tag == 'section' and record.attrs.get('id') and len(named(record,'hikam-source-depth-citation')) == 1, (ident, 'depth record', record.line)
    tables = [n for n in chapter.walk() if n.tag == 'table']
    for t in tables:
        assert t.has('comparison') and t.parent.has('tbl-wrap'), (ident, 'comparison wrapper', t.line)
        captions = [n for n in t.children if n.tag == 'caption']
        assert len(captions) == 1 and t.children[0] is captions[0], (ident, 'missing/misplaced table caption', t.line)
        for row in (n for n in t.walk() if n.tag == 'tr'):
            assert row.parent.tag in ('table','thead','tbody','tfoot') and row.children and all(
                n.tag in ('th','td') for n in row.children), (ident, 'table row', row.line)
    return (len(definitions), len(disclosures), len(tables), questions)

def verify_authored_architecture(files):
    counts = [0,0,0,0,0]
    for path in files:
        tree = ExplicitTree(path.name)
        tree.feed(path.read_text(encoding='utf-8'))
        tree.close()
        dividers = [n for n in tree.root.children if n.tag == 'div' and n.has('page') and n.has('part-divider')]
        assert len(dividers) == 1 and tree.root.children[0] is dividers[0], (path.name, 'module divider')
        for chapter in tree.root.children[1:]:
            assert chapter.tag == 'section' and chapter.has('chapter'), (path.name, 'unexpected module root', chapter.line)
            values = verify_chapter_architecture(chapter)
            counts[0] += 1
            for i, n in enumerate(values, 1):
                counts[i] += n
    assert counts[0] == 62, counts
    print(f'PASS explicit HTML architecture: {counts[0]} chapters, {counts[1]} sibling definitions, '
          f'{counts[2]} paragraph-adjacent disclosures, {counts[3]} captioned tables, {counts[4]} examination questions.')

def main():
    source = (SRC / 'main.html').read_text(encoding='utf-8')
    includes = re.findall(r'<!--\s*INCLUDE:(subtopic-\d+-\d+\.html)\s*-->', source)
    files = sorted((SRC/'chapters').glob('subtopic-*.html'))
    assert set(includes) == {p.name for p in files}, 'Some subtopic files are omitted or duplicate-included'
    verify_authored_architecture(files)
    rendered = (ROOT/'index.html').read_text(encoding='utf-8')
    assert '<!-- INCLUDE:' not in rendered, 'Unresolved chapter marker in live website'
    parser = Book()
    parser.feed(rendered)
    assert len(parser.chapters) == 62, f'Wrong chapter count: {len(parser.chapters)}'
    assert len(set(parser.ids)) == len(parser.ids), 'Duplicate HTML ids'
    assert parser.revision == 62, f'Wrong revision block count: {parser.revision}'
    assert all(ch[0].startswith('ch') for ch in parser.chapters), 'Nonstandard chapter id'
    assert all(x in parser.ids for x in parser.refs), 'Broken internal anchor references'
    for chapter_id, language, rtl in parser.chapters:
        if rtl: assert language == 'ar', 'Arabic RTL missing language tag: ' + chapter_id
    print('Structure validated: 62 unique chapters, 62 revision blocks, all anchors valid, eleven modular sources included.')

if __name__=='__main__':
    try: main()
    except Exception as exc:
        sys.exit('Structure validation failed: ' + str(exc))
