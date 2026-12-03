#!/usr/bin/env python3
"""Check fixed bilingual categories, source-specific titles and heading-only migration."""
from collections import Counter
from html import unescape
from pathlib import Path
import argparse
import re
import subprocess

from verify_callout_icons import audit as audit_icons, EXPECTED, CHAPTER

ROOT = Path(__file__).resolve().parents[2]
CATEGORIES = {
    'concept': ('Central Concept', 'الفكرة الجامعة المركزية'),
    'definition': ('Definition', 'تعريف المصطلح'),
    'memory': ('Memory Aid', 'مفتاح الاستذكار'),
    'mistake': ('Common Mistake', 'خطأ شائع'),
    'highyield': ('High-Yield', 'نقطة محورية'),
}
PREFIX = {
    'concept': r'central (?:concept|idea|thesis)|الفكرة الجامعة(?: المركزية)?|الفكرة المركزية|المسألة المركزية',
    'definition': r'definitions?|key terms|ضبط المصطلح|ضبط المفهوم|تعريف(?:ات|ان)?|مصطلحات',
    'memory': r'memory(?: aid)?|recall|مفتاح الاستذكار',
    'mistake': r'common mistake|common misreading|خطأ شائع',
    'highyield': r'high[- ]yield|نقطة محورية',
}
BOX = re.compile(r'(<div class="box (definition|concept|memory|mistake|highyield)">\s*<div class="box-label">)(<span class="ico" aria-hidden="true">[^<]+</span>)([\s\S]*?)(</div>)([\s\S]*?)(</div>)')
HEADING = re.compile(r'<span class="box-heading"><span class="box-category">([^<]+)</span> — <span class="box-title">([\s\S]+)</span></span>')
CONCEPT_TITLES = {
    'ch2-2-3': 'الميتافيزيقا الإسلامية ومشكلة الشر في الفلسفة المسيحية',
    'ch2-2-4': 'الفلسفة الأولى وموضوع الميتافيزيقا',
    'ch2-2-5': 'The qualified unity and composition of the Metaphysics',
    'ch3-1-4': 'أصالة الشعور الديني وغايات الدين',
    'ch3-1-5': 'أصالة الدين وقصور التفسيرات البشرية لنشأته',
    'ch3-2-1': 'العلم الحضوري وفطرية الإيمان ودليل كانط الأخلاقي',
    'ch3-2-2': 'موضوعية الأخلاق وأساسها الإلهي',
    'ch3-2-3': 'الضبط الدقيق وتفسيره بالحكمة',
    'ch3-2-4': 'الخلق والإيجاد وافتقار الحادث إلى محدث',
    'ch3-2-5': 'أسباب انتشار الإلحاد الجديد ومرجحات الإيمان',
    'ch3-2-6': 'دلالة النظم والحدوث على الخالق',
    'ch3-2-7': 'دلالة النظم والحدوث وحدود الطعن في الأدلة',
    'ch3-2-8': 'Transcendence, religious practice, mythos and logos',
    'ch3-3-2': 'كمال الخالق والغاية الأخلاقية ومسؤولية الإنسان',
    'ch3-3-3': 'غنى الخالق وتنزهه عن خصائص المخلوق',
    'ch3-3-4': 'مبدأ السببية وابتداء الوجود وتعيين الخالق',
    'ch3-3-5': 'حدود المنهج التجريبي والبرهان العقلي',
    'ch3-4-2': 'النظم الحكيم وحدود التفسير التطوري العشوائي',
    'ch3-4-3': 'نظرية داروين ودلالة الشواهد وحدودها',
    'ch3-5-1': 'حكمة الشر ودلالته على الخالق',
    'ch3-5-2': 'الشر والخير الأعظم وحكمة الابتلاء',
    'ch3-5-4': 'العناية الإلهية وتلازم الخيرات والشرور',
    'ch3-6-1': 'الحاجة إلى النبوة وبراهينها',
    'ch3-6-2': 'النبوة طريق الهداية إلى الغاية',
    'ch3-6-3': 'شمول الدين لمصالح المعاش والمعاد',
    'ch3-6-4': 'ضرورة النبوة وطرق معرفة النبي الصادق',
    'ch3-6-5': 'الحاجة إلى النبوة والجواب عن شبهات الوحي',
    'ch3-6-6': 'الهداية الإلهية وتدرج الشرائع',
    'ch3-7-1': 'الأسس الإيمانية للأخلاق والإلزام الخلقي',
    'ch3-7-2': 'الفطرة الأخلاقية والدين والفضيلة',
    'ch3-7-3': 'العقل الفطري والتشريع وإتمام الحقوق',
    'ch3-8-2': 'حقيقة التعارض بين العلم والدين',
    'ch3-8-3': 'التعاضد بين العلم والدين وضوابط دعوى التعارض',
}

def records(html):
    chapters = list(CHAPTER.finditer(html))
    for i, chapter in enumerate(chapters):
        id_ = re.search(r'id="([^"]+)"', chapter.group())[1]
        ar = 'lang="ar"' in chapter.group()
        block = html[chapter.end():chapters[i+1].start() if i+1 < len(chapters) else len(html)]
        for m in BOX.finditer(block):
            yield id_, ar, m[2], m[3], m[4], m[6]

def strip_headings(html):
    return BOX.sub(lambda m: m[1]+m[3]+m[5]+m[6]+m[7], html)

def title_from_term(raw):
    raw = re.sub(r'<bdi\b[^>]*>[\s\S]*?</bdi>', '', raw)
    raw = re.sub(r'<[^>]*>', '', raw).replace('&nbsp;', ' ')
    return re.sub(r'[:：]\s*$', '', re.sub(r'\s+', ' ', raw)).strip()

def validate(html):
    counts, langs, chapters = audit_icons(html)
    assert counts == EXPECTED and langs == {'en': 336, 'ar': 483} and chapters == 62
    rows = list(records(html))
    assert len(rows) == 819, len(rows)
    for id_, ar, family, icon, label, body in rows:
        m = HEADING.fullmatch(label)
        assert m, (id_, family, label)
        assert m[1] == CATEGORIES[family][int(ar)], (id_, family, m[1])
        assert unescape(re.sub(r'<[^>]*>', '', m[2])).strip(), (id_, family, 'empty title')
        assert 'class="box-category"' not in m[2] and 'class="box-title"' not in m[2], (id_, family, 'nested heading')
    return rows

def compare(old,new):
    assert strip_headings(old) == strip_headings(new), 'Non-heading bytes changed'
    a, b = list(records(old)), list(records(new))
    assert len(a) == len(b)
    changes = Counter()
    for previous, current in zip(a,b):
        id_, ar, family, icon, label, body = previous
        assert previous[:4] == current[:4] and body == current[5], id_
        h = label.strip()
        prefix = re.match(r'^(?:'+PREFIX[family]+r')(?=\s*(?:$|[—–:：]| - ))',h,re.I)
        title = re.sub(r'^\s*(?:—|–|:|：|-)\s*','',h[prefix.end():]).strip() if prefix else h
        if title:
            changes['prefixed' if prefix else 'descriptive'] += 1
        elif family == 'concept':
            title = CONCEPT_TITLES[id_]
            changes['concept'] += 1
        elif family == 'definition':
            terms = [title_from_term(x) for x in re.findall(r'<(?:b|strong)>([\s\S]*?)</(?:b|strong)>',body)]
            if not terms and id_ == 'ch2-2-3' and h == 'تعريفان':
                assert 'ممكن الوجود' in body and 'واجب الوجود' in body
                terms = ['ممكن الوجود','واجب الوجود']
            assert 1 <= len(terms) <= 2 and all(terms), (id_, family)
            title = ('، ' if ar else ' / ').join(terms)
            changes['definition'] += 1
        else:
            raise AssertionError((id_,family,'unreviewed missing title'))
        assert HEADING.fullmatch(current[4])[2] == title, (id_,family,title,current[4])
    return changes

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--base', help='Pinned migration base for exact heading-only comparison')
    args = parser.parse_args()
    paths = sorted((ROOT/'src/chapters').glob('subtopic-*.html'))
    assert len(paths) == 11
    source = '\n'.join(p.read_text(encoding='utf-8') for p in paths)
    canonical = validate(source)
    for name in ['index.html','src/philosophy_study_notes.html']:
        assert validate((ROOT/name).read_text(encoding='utf-8')) == canonical, f'Generated headings differ: {name}'
    if args.base:
        counts = Counter()
        for path in paths:
            before = subprocess.check_output(['git','show',f'{args.base}:{path.relative_to(ROOT).as_posix()}'],cwd=ROOT).decode('utf-8')
            counts.update(compare(before,path.read_text(encoding='utf-8')))
        assert counts == {'descriptive':460,'prefixed':146,'definition':180,'concept':33}, counts
        print(f'PASS exact non-heading bytes and retained/derived title contract: {dict(counts)}',flush=True)
    print('PASS all 819 bilingual category/title headings; 62 dossiers, 11 modules and both generated readers',flush=True)

if __name__ == '__main__':
    main()
