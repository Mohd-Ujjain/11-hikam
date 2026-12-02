# Bilingual follow-up to the 2 December EL10 and source-analogy restoration

Baseline: `01347f6aeb703510d988c79f7c61a195df7534d0`, the upstream merge containing both analogy restoration passes. Review boundary: upstream pre-restoration `ec5190d` to this baseline, including both sections 1–3.4 and sections 3.5–3.8. The existing [Bilingual Terminology Master Register](BILINGUAL_TERMINOLOGY_MASTER_REGISTER.md), [personal-name register](BILINGUAL_PERSON_NAME_REGISTER.md), [language protocol](LANGUAGE_AND_SOURCE_FIDELITY_REFINEMENT_PROTOCOL.md) and [direct exposition protocol](DIRECT_EXPOSITION_AND_STUDENT_FACING_TEACHING_PROTOCOL.md) govern the pass.

The active canonical analogy text was compared to the pre-restoration edition. All changed/new standard and legacy analogy containers were inspected; only those with meaningful technical expressions or missing contextual names received annotations. The prior source-fidelity review remains the source authority. This is an annotation-only pass, not a new rereading of all original scans or a new judgment of their arguments. No source quotation, work title, argument, source locator, study-aid classification, Source Depth, prose, revision, Companion, shared CSS/JS, or A4/H22 boundary is altered.

## Result

- 121 changed/new analogy boxes in 50 dossiers reviewed (119 standard boxes, two revised legacy text boxes); 51 boxes in 34 dossiers receive additions.
- 68 concept/technical-expression glosses and five name glosses. Of the 51 edited boxes, 25 are compiler EL10s and 26 source examples. Each edited EL10 remains within 20–30 visible body words, including the new parenthetical words (observed 23–28).
- New annotations in English notes use the established Arabic directional isolate; Arabic notes use the English isolate. Terms use a nonbreaking separator, names wrap before the isolate, and internal words are nonbreaking. All original characters are recoverable by removing the exact inserted annotation markup.
- Rawls and Aristotle now have safe name placements previously held. Philip Yancey's gloss was displaced by the source-analogy promotion and is restored. Calvin and Hobbes are the fictional characters specified in the source example, not John Calvin or Thomas Hobbes. The earlier erroneous John Calvin association for 3.4.5 is recorded as superseded in the name register.
- No duplicate name annotation merely because a name recurs in a box. Established terminology may be repeated in an independent teaching comparison when it clarifies the conceptual relation. Protected quotations and ordinary expressions are not mechanically glossed.
- The two Latin war distinctions (jus ad bellum / jus in bello) already have their paired definitions in 2.1.3; annotating both within this short EL10 would make the body 32 words. Leave them intact. Hold the source-specific connected/disparate evil classification in 3.5.4 for an established English equivalent; do not invent a pairing. The precise placement holds are recorded below.
- No general word-budget cleanup is attempted; existing overruns remain unresolved.

| Dossier | Edited boxes | EL10 boxes | Terms | Names |
| --- | ---: | ---: | ---: | ---: |
| 1.1.1 | 4 | 4 | 5 | 0 |
| 1.1.2 | 2 | 1 | 1 | 1 |
| 1.1.3 | 2 | 0 | 4 | 0 |
| 2.1.1 | 1 | 0 | 1 | 1 |
| 2.1.2 | 2 | 0 | 2 | 0 |
| 2.1.4 | 1 | 0 | 1 | 0 |
| 2.1.6 | 2 | 2 | 2 | 0 |
| 2.1.8 | 2 | 0 | 4 | 0 |
| 2.2.1 | 1 | 1 | 1 | 0 |
| 2.2.2 | 1 | 1 | 2 | 0 |
| 3.1.1 | 1 | 1 | 2 | 0 |
| 3.1.2 | 1 | 1 | 2 | 0 |
| 3.1.3 | 1 | 1 | 1 | 0 |
| 3.2.2 | 1 | 0 | 2 | 0 |
| 3.2.5 | 1 | 0 | 1 | 0 |
| 3.2.6 | 1 | 0 | 2 | 0 |
| 3.2.7 | 1 | 1 | 1 | 0 |
| 3.2.8 | 1 | 1 | 2 | 0 |
| 3.4.3 | 1 | 0 | 2 | 0 |
| 3.4.4 | 1 | 0 | 1 | 0 |
| 3.4.5 | 1 | 0 | 0 | 2 |
| 3.4.6 | 1 | 0 | 1 | 0 |
| 3.4.8 | 1 | 1 | 1 | 0 |
| 3.5.1 | 2 | 1 | 2 | 1 |
| 3.5.2 | 2 | 2 | 2 | 0 |
| 3.5.3 | 1 | 1 | 1 | 0 |
| 3.5.4 | 4 | 0 | 5 | 0 |
| 3.6.1 | 1 | 1 | 1 | 0 |
| 3.6.2 | 2 | 1 | 2 | 0 |
| 3.6.4 | 2 | 1 | 5 | 0 |
| 3.6.5 | 1 | 1 | 1 | 0 |
| 3.7.1 | 2 | 2 | 2 | 0 |
| 3.7.3 | 1 | 0 | 1 | 0 |
| 3.8.2 | 2 | 0 | 5 | 0 |
| Total | 51 | 25 | 68 | 5 |

## Exact changes and verification

The first mobile test identified overflow in the long grouped translation of Plato's faculties. The three faculties are now annotated individually, as are the two premises and the two creation types; the rights-legislation equivalent is compacted. The Arabic source text, direction isolates and shared styles remain unchanged.

The two machine-readable ledgers preserve every original and revised box, exact inserted markup, scope, complete visible word count, and placement holds: [part A](data/bilingual_analogy_pass_2026_12_02_a.json) and [part B](data/bilingual_analogy_pass_2026_12_02_b.json). The existing source-fidelity ledgers are unchanged. The scoped check `python src/tests/verify_bilingual_analogy_pass_2026_12_02.py` verifies the actual changed-box population, the exact reversible insertions, name/direction contracts, EL10 limits and unchanged unrelated content; the normal canonical build, targeted static checks and bounded RTL/LTR screen and A4 checks are separate release verification. Historical prior-edition records are not rewritten to imply they checked the new edition.

