# Scoped component repairs — 2 December 2026

Base: d0b61729b932db628abf46b44b09a9926b791bf6. Four authorized dossiers only. All primary-source positions, technical bilingual annotations, existing quotes, Source Depth and Companion records are retained.

- 3.2.2 and 3.2.3: exchange the existing opening quotation and central-concept box. No content rewrite or quotation deletion.
- 3.2.5: compress the two Arabic revision definition bodies without changing either bilingual heading or any other entry. Counts include the entire Arabic and English terms. القابلية والتأزم: 22 → 20; المحكم والمتشابه الكوني: 23 → 20.
- 3.6.4: ten meaningful bold roadmap lead-ins, each 7–15 words. Five unanchored prose paragraphs tightened using their existing argument, qualifications and wording. No cue paragraphs, technical tags, Source Depth, quotations, aids or revision material modified. Main prose/aids/depth: 888/1014/1120 → 847/1014/1120. No independent new source reading or additional philosophical claims; this is a local refinement of the existing source-faithful notes.

A permanent regression verifies one first-position concept and complete bold 7–15-word roadmap entries across all 62 dossiers, strict visible word ceilings in 3.6.4, and the two 3.2.5 bilingual definitions. Targeted browser checks inspect the four affected components and actual selected A4 pages. Shared CSS/JS, A4/H22 geometry, manifest, source archives and other dossiers are untouched. The temporary verification workflow is fork-only.


## Browser-failure investigation and regression

Run 46800225119 passed the exact four-dossier scope, canonical build, 62 opening concepts and 442 roadmap entries, both 20-word bilingual definitions, 390/1366px screen DOM and actual 3.2.2/3.2.3 A4 checks. It stopped at Playwright `.filter(has_text=needle)` returning zero for `القابلية والتأزم` after the previous term/definition-list comparison. To distinguish a locator failure from lost print content, the updated targeted test captures actual screen `.kd-term`/`.kd-def` pairs before pagination, requires exact ordered equality and structurally intact pairs in dark print clones, locates each modified entry by its original term, verifies page allocation and individual footer clearance, and checks the characters of the complete bilingual entry on the corresponding physical PDF page. The previous locator count is logged diagnostically, not used as evidence of content. It also verifies the 3.6.4 roadmap in physical frontmatter. No dossier, shared style, JavaScript or A4/H22 boundary is changed by this test-only follow-up. The release remains gated by successful CI.
