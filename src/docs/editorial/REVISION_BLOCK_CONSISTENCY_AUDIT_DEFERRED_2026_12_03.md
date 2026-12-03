# Revision Block consistency audit — deferred work (2026-12-03)

Status: research register only; user explicitly deferred implementation. Baseline: upstream `16dcbe707eb03c4d8e0a89e6b500a072fa659e45`, following the frontmatter release. Inventory from the prior whole-corpus static audit and rechecked chapter census (62 dossiers, 372 revision headings). This register is not authorization to change revision markup, text, styles or pagination.

## Inventory

| Component | Count |
|---|---:|
| Revision blocks | 62 |
| Revision headings | 372 |
| Revision sheets | 62 |
| Revision grid items | 686 |
| Key-definition entries | 571 |
| Key-definition grouping containers | 101 |
| Key comparison tables | 52 |
| Key-table return notes | 10 |
| Memory collections | 62 |
| Examination categories | 310 |
| Examination questions | 926 |

Each dossier retains six revision functions and five examination categories. Distinguish function from physical grouping and presentation. The combined 3.8.3–3.8.4 dossier counts as one.

## Deferred register

### REV-01 — Key Table is a function, not a compulsory duplicate

52 dossiers contain revision comparison tables. Ten use return notes pointing to the main-body tables: 2.1.6, 2.1.7, 2.1.8, 2.2.1, 2.2.2, 2.2.6, 3.4.2, 3.4.3, 3.4.4, 3.4.5. These are explicitly permitted by the Study Aid Roles and Reading Design Protocol; they are not missing components. Future review should verify the precision and usefulness of the directions without copying tables indiscriminately. Do not remove or replace return notes solely to obtain uniform markup.

### REV-02 / REV-03 — examination list semantics and CSS

50 dossiers use ordered examination lists (`ol`); 12 use unordered lists (`ul`), beginning at 3.5.4. Existing shared CSS explicitly targets `.examq ol`, without equivalent container styling for `.examq ul`. This is a concrete later/earlier presentation mismatch, not authorization to renumber questions. A future review should compare ordered and unordered variants at desktop/mobile and in print, in English/Arabic, and decide the appropriate list semantics and visual treatment. Preserve all 926 questions, their order and five category roles.

### REV-04 — examination wrapper grouping

Four dossiers use five separate `.examq` wrappers: 1.1.2, 2.1.3, 3.5.1, and combined 3.8.3–3.8.4. The remaining 58 use a single wrapper for five categories. This may reflect pagination-safe grouping. Do not flatten or split solely for markup uniformity. A future pass must compare page breaks and footer collision measurements before any change.

### REV-05 — definition groups

101 `.keydefs` groups contain 571 `.keydef-item` entries. Variation in the number of groups is not evidence of incorrect editorial content. Preserve entry order, definitions and group boundaries until a pagination-aware review demonstrates a need.

### REV-06 — pre-existing footer-collision measurement

The relationship/timeline verification reported an existing footer-collision measurement; selected baseline and corrected A4 output both had 106 pages, without worsening measured overflow or footer collisions. Investigate the underlying measurement separately; do not treat it as a regression or fix it by modifying protected A4/H22 geometry.

## Future acceptance criteria

Re-census all 62 dossiers against the then-current canonical baseline. Classify deliberate variants separately from genuine defects. Test both reading and print layouts, RTL/LTR, list-marker placement, spacing, and dark revision backgrounds. Verify that all six functions and five exam categories remain, source wording and entries are unchanged, and the A4/H22 boundaries are protected. Compare selected representative A4 pages and footer/overflow metrics. No implementation is authorized by this document; revision remains deferred.

## Related typography review

The verified Arabic font, callout, timeline/relationship and frontmatter passes corrected the earlier reader/font issues. Retain the established Amiri reading prose and Noto Sans Arabic compact-label/header distinction. Main-body table presentation is a separate screen-only scope; revision tables are not part of that change. Smaller Source Depth supplementary/citation sizing is intentional hierarchy unless a rendered review demonstrates a readability defect.
