"""Normalization for legacy editorial regressions, not a word-count exemption.

Bilingual annotations are visible content and remain included in all bounded
word counts. Only source-language identity/coverage and repeated-device
comparisons may ignore an explicitly parenthesized bilingual annotation.
Companion anchors always use the complete visible text, including annotations.
"""
from html import unescape
import re

def visible_text(fragment):
    return " ".join(unescape(re.sub(r"<[^>]+>", "", fragment)).split())

def primary_text(fragment):
    # Do not strip ordinary bdi elements (e.g. Arabic page numbers or formulas).
    fragment = re.sub(
        r'\s*(?:&nbsp;)?<bdi\b(?=[^>]*\blang="(?:ar|en)")[^>]*>\([^<]*\)</bdi>',
        "", fragment, flags=re.S,
    )
    return visible_text(fragment)

def author_credit_matches(chapter, author):
    credit = re.search(r'<div class="chapter-source"[^>]*>(.*?)</div>', chapter, re.S)
    if not credit:
        return False
    return any(primary_text(s) == author
               for s in re.findall(r'<strong>(.*?)</strong>', credit[1], re.S))

def exact_companion(fragment, cue):
    if visible_text(fragment) != visible_text(cue["passage"]):
        return False
    nodes = [unescape(s) for s in re.split(r"<[^>]+>", fragment)]
    return sum(s.count(cue["text"]) for s in nodes) == 1

if __name__ == "__main__":
    annotated = 'thought&nbsp;<bdi lang="ar">(حرية&nbsp;الفكر)</bdi> and discussion'
    assert visible_text(annotated) == "thought (حرية الفكر) and discussion"
    assert primary_text(annotated) == "thought and discussion"
    assert primary_text('<bdi>١٢٧–١٤٤</bdi>') == "١٢٧–١٤٤"
    assert author_credit_matches('<div class="chapter-source"><strong>Author <bdi lang="ar">(اسم)</bdi></strong></div>', "Author")
    assert not author_credit_matches('<div class="chapter-source"><strong>Other</strong></div>', "Author")
    assert exact_companion('A <b>word</b>&nbsp;here.', {"passage": "A word here.", "text": "word"})
    assert not exact_companion('A <b>wo</b>rd here.', {"passage": "A word here.", "text": "word"})
    assert not exact_companion('A word here. word', {"passage": "A word here. word", "text": "word"})
    print("PASS regression text normalization; bilingual annotations retained in visible text and cue uniqueness enforced.")
