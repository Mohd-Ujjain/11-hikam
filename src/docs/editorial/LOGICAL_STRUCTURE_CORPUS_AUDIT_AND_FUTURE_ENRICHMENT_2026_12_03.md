# Whole-corpus logical structures: audit and future enrichment

**Recorded 3 December 2026. Frozen baseline:** [`bd2f4a2ab78ec2945c96979c6d2ae7b418e6ef1f`](https://github.com/MohdUjjain/11-hikam/commit/bd2f4a2ab78ec2945c96979c6d2ae7b418e6ef1f). **Status: future source-led editorial work only; no hierarchy changes authorized in this pass.** Relationship-map examination is read-only; timeline correction is a separately authorized technical task. This register does not itself certify a reader release.

## 1. Authority, intent and scope

The user explicitly wants useful hierarchies and logical structures in almost all dossiers. Current concentration in two subtopics is concerning and warrants a dedicated later pass over the whole reading list. This is a coverage goal, not a blanket requirement for fabricated trees or an arbitrary component/node quota. Every reading must receive an explicit evidence-based decision, including a reason if no new structure is appropriate. Read the [role protocol §14–16](STUDY_AID_ROLES_AND_READING_DESIGN_PROTOCOL.md#14-hierarchies-and-logical-structures), [Direct Exposition protocol](DIRECT_EXPOSITION_AND_STUDENT_FACING_TEACHING_PROTOCOL.md), [language/source fidelity](LANGUAGE_AND_SOURCE_FIDELITY_REFINEMENT_PROTOCOL.md), [concise dossiers](CONCISE_DOSSIER_AND_READING_COMPANIONS.md), [context-first depth/companions](CONTEXT_FIRST_COMPANIONS_AND_SOURCE_DEPTH.md), [design system](../design/DESIGN_SYSTEM.md), and [scoped release guide](../hosting/SECONDARY_FORK_CI_AND_RELEASE.md). Existing source, original reading boundaries, Arabic voice, source provenance, exact degree of certainty, no independent critique, word budgets and A4/H22 boundaries remain binding. Do not add speculative content, force equal coverage, restore retired components, rework unrelated teaching, or modify source depth/companions simply for numerical coverage.

## 2. Reproducible baseline and historical comparison

Read all eleven canonical `src/chapters/subtopic-*.html` modules at the pinned SHA; count actual chapter sections, `.hierarchy`, `.h-node`, `.h-title`, `.h-tag`, `.h-val`, level classes, relationship rows and native timeline events. Exclude archival copies, generated readers and print clones from counts. The 62 dossiers include the combined 3.8.3–3.8.4; numbering has deliberate gaps (do not invent missing dossiers). The earlier [frozen 28 Nov audit](STUDY_AID_REFINEMENT_AUDIT_AND_MIGRATION_PLAN.md#7-hierarchies-and-concept-maps) covered only 29 dossiers and found 40 structures / 159 nodes, 36 maps / 105 relations, with a functional classification of two parent-child, 20 ordered, 13 parallel, five mixed. Current corpus: 40 structures / 151 nodes, 36 maps / 100 relations. Different dates and review scope mean these numbers are not evidence by themselves that source substance was lost; inspect actual historical diff when reopening a reading. The current scan finds 35 entirely level-one structures and five with l2/l3; indentation counts are not the same as intellectual taxonomy.

| Module | Dossiers | With hierarchy | Hierarchies | Nodes | Map rows | Inline row overrides | Timelines |
|---|---:|---:|---:|---:|---:|---:|---:|
| 1.1 | 5 | 0 | 0 | 0 | 8 | 0 | 2 |
| 2.1 | 8 | 0 | 0 | 0 | 26 | 0 | 0 |
| 2.2 | 6 | 0 | 0 | 0 | 11 | 0 | 0 |
| 3.1 | 5 | 5 | 22 | 78 | 11 | 0 | 0 |
| 3.2 | 8 | 5 | 18 | 73 | 15 | 4 | 2 |
| 3.3 | 7 | 0 | 0 | 0 | 20 | 11 | 0 |
| 3.4 | 8 | 0 | 0 | 0 | 0 | 0 | 0 |
| 3.5 | 4 | 0 | 0 | 0 | 0 | 0 | 0 |
| 3.6 | 6 | 0 | 0 | 0 | 9 | 0 | 0 |
| 3.7 | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| 3.8 | 2 | 0 | 0 | 0 | 0 | 0 | 0 |
| **Total** | **62** | **10** | **40** | **151** | **100** | **15** | **4** |

52 dossiers lack any hierarchy (83.9%); 10 have at least one (16.1%). All 40 are in 3.1 and 3.2. Current nodes contain both tag and value; CSS l1–l5 is supported but only l1–l3 are used. The existing `.h-node` rail, dots, `.h-title`, `.h-tag` and `.h-val` are the shared component contract; do not create a parallel design system.

## 3. Distinguish intellectual operations before choosing markup

| Operation | Required presentation / decision |
|---|---|
| Actual parent–child taxonomy | Decimal numbering (1, 1.1, 1.2, 2, 2.1); each child genuinely belongs to its named parent; preserve returns to parent depth. |
| Sequential reasoning or process | Equal-level numbered stages or explicit premise/condition/conclusion tags; preserve ordering and conditionality. No indentation merely because a step occurs later. |
| Parallel alternatives or independent reasons | Same level; name the competing alternatives and independent functions, no fabricated ranking or implied dependency. |
| Mixed argument, objection, reply, example, condition | Explicit role labels and actual dependency; keep objections and replies paired only when the source pairs them. Separate evidence from the conclusion it warrants. |
| Conceptual relation | Existing map for concise subject–relation–object, not a tree when there is no parentage. |
| Chronology | Existing timeline only for real chronological sequence; retain approximate dates, simultaneous events and gaps. |
| Comparison | Existing semantic table for contrast; do not re-express the same units as a hierarchy unless it serves a distinct study function. |

All 35 flat structures need functional classification from the original source; many already represent correct sequential/parallel operations and must stay flat. The five indented structures merit particular attention:

| Reading | Existing title | Current levels / prospective review (not a source adjudication) |
|---|---|---|
| 3.2.4 | القسمة في الطور: سؤالان ثم تعيّن الخالق | l1,l1,l2,l2: two alternatives, an inferred answer and an additional question; inspect whether the second-level styling wrongly implies subordination. Preserve the distinction that the last verse is not a third origin alternative. |
| 3.2.4 | خطوتان مختلفتان في إثبات الفاعل المختار | l1,l2,l3: distinct steps and result, a likely inferential progression rather than a taxonomy. Recheck the source before flattening. |
| 3.2.4 | قسمة ابن حزم بعد ثبوت البداية: ثلاثة فروض | l1,l2,l2,l2,l2,l1,l1: four genuine candidate subcases of the first hypothesis in current teaching; retain decimal branching if original source confirms it. |
| 3.2.4 | الحجة الحرارية: فرض ولازم ومشاهدة | l1,l2,l2,l3: hypothesis, consequence, observed condition and conclusion; likely sequential inference rather than category nesting. Preserve qualification and ownership. |
| 3.2.5 | تقسيم أسباب التلقي | l1,l2,l2,l2: candidate true classification into personal, social and epistemic factors; confirm source grouping and preserve same-level siblings. |

**Design readiness:** existing physical margin-left/margin-right and border mirroring can produce unequal l1 rail offsets (base l1 margin-left 0 versus Arabic margin-right 6px), and `.rtl .hierarchy` removes the left card border. Future authorized work must check rendered logical start/indent increments, wrapping at 320/390/540/768/1366px, mixed `bdi` numeric labels, reading/accessibility order, meaningful numbering, chapter hue, dark revision/print contrast as applicable and A4 fit. Preserve existing architecture and avoid new visual family unless a demonstrated need is approved. No change to hierarchy CSS or markup now.

## 4. Every reading: future source-review register

The following register is a **groundwork index based on actual current dossier headings**, not a completed original-source review or authorization to implement its suggestions. The prompts identify places to reopen in the original PDF/DOCX and study syntheses; a section's presence does not prove the suggested structure exists in the original. Inspect the whole reading, not just these examples. For every dossier verify complete original and total recalls (prefer prepared DOCX where available), language files, current canonical notes, source coverage and predecessor snapshots. Record exact page/paragraph support and competing component roles before approving additions. Every entry below is pending the separate authorized enrichment pass.

### 1.1

| Reading / current chapter title | Current hierarchy count / nodes | Candidate source-review anchors (actual section headings) | Research question / decision prompt |
|---|---:|---|---|
| [1.1.1](https://mohdujjain.github.io/11-hikam/#ch1-1-1) — Towards an Assessment of Twentieth-Century Philosophy | 0 / 0 | §IIContinuities, Novelties and Nineteenth-Century Inheritances; §IIIFoundational Thinkers and the Two Traditions; §IVAnalytic Philosophy Revises Its Own Foundations | parallel traditions, intellectual transitions and continuity/change; keep chronology in its existing timeline. |
| [1.1.2](https://mohdujjain.github.io/11-hikam/#ch1-1-2) — Twentieth-Century Moral Philosophy | 0 / 0 | §IMoore's Challenge and Naturalistic Ethics; §IINon-Cognitivism and Moral Language; §IIIMoral Truth, Realism and Objectivity | parallel metaethical positions; test objections and replies rather than ranking theories. |
| [1.1.3](https://mohdujjain.github.io/11-hikam/#ch1-1-3) — Philosophy of Science | 0 / 0 | §IEvidence and Scientific Belief; §IITheories and Reality; §IIILaws and Causation | evidence-to-belief sequence; distinguish theory/reality and laws/causation from existing map. |
| [1.1.4](https://mohdujjain.github.io/11-hikam/#ch1-1-4) — Sartre, Foucault and Derrida | 0 / 0 | §ISartre — Consciousness, Nothingness and Freedom; §IIFoucault — History, Knowledge and the Making of Subjects; §IIIDerrida — Language, Deconstruction and Justice | independent thinkers and mechanisms; do not force a common doctrinal hierarchy or duplicate madness timeline. |
| [1.1.5](https://mohdujjain.github.io/11-hikam/#ch1-1-5) — The Gap Between Knowledge and Wisdom | 0 / 0 | §IIScientific Knowledge and Philosophy's Changed Role; §IIIThe Felt Gap and the Paradox of Success; §IVDisenchantment and Two Unsatisfactory Responses | role of science, felt gap and alternative responses. |

### 2.1

| Reading / current chapter title | Current hierarchy count / nodes | Candidate source-review anchors (actual section headings) | Research question / decision prompt |
|---|---:|---|---|
| [2.1.1](https://mohdujjain.github.io/11-hikam/#ch2-1-1) — Introduction | 0 / 0 | §IThe Two Faces of Politics; §IIThe Quest for Justification; §IVTheory and Practice | political concepts and justificatory reasoning; map already captures alterability/criticism. |
| [2.1.2](https://mohdujjain.github.io/11-hikam/#ch2-1-2) — The Common Good | 0 / 0 | §IIThe State as a Public “We”; §IIIPositive Morality and the Referee's Authority; §IVWhere Civic Association Ends | public association, authority and boundaries; distinguish roles from stages. |
| [2.1.3](https://mohdujjain.github.io/11-hikam/#ch2-1-3) — War | 0 / 0 | §IWar and Moral Judgment; §IIThree Views of War; §IIIEnmity and Just War; §IVDisputed Application | three views of war; just-war conditions and disputed application, preserving exceptions. |
| [2.1.4](https://mohdujjain.github.io/11-hikam/#ch2-1-4) — Introduction & Who Should Rule? | 0 / 0 | §IThe Distribution of Goods and Political Power; §IIIDemocracy: Of, By and For the People; §IVCompeting Models and Electoral Arrangements | distribution and competing democratic arrangements; preserve independent alternatives. |
| [2.1.5](https://mohdujjain.github.io/11-hikam/#ch2-1-5) — The Place of Liberty | 0 / 0 | §IIThe Liberty Principle and Its Conditions; §IIIFreedom of Thought, Truth and Fallibility; §IVRousseau’s Challenge: Is Truth Always Useful? | Liberty Principle conditions and harm, objections and reply. |
| [2.1.6](https://mohdujjain.github.io/11-hikam/#ch2-1-6) — Individualism, Justice, Feminism | 0 / 0 | §IIFour Separable Theses of Extreme Liberal Individualism; §IIIDifferent Objections to the Four Theses; §IVThe Middle Ground: The Extent of Individual Action | four independent theses and separate objections; avoid false nesting. |
| [2.1.7](https://mohdujjain.github.io/11-hikam/#ch2-1-7) — تطور علم السياسة | 0 / 0 | §Iمعنى السياسة: الرعاية والإصلاح والإدارة والقوة; §IIعلمية علم السياسة: حد الدراسة وحد التجربة; §IVالنهضة والمدارس القانونية والتاريخية والمؤسسية | معاني السياسة وحدود علميتها؛ المدارس السياسية؛ لا تكرار لخريطة المدخلات والمخرجات. |
| [2.1.8](https://mohdujjain.github.io/11-hikam/#ch2-1-8) — أفلاطون: المدينة الفاضلة | 0 / 0 | §Iفساد الأنظمة السياسية: من اختلال الحاكم إلى الطاغوتية; §IIالملك الفيلسوف: تكوين الحاكم قبل توليته; §IIIالعدالة: تناسب قوى النفس وطبقات الدولة | تتابع فساد الأنظمة، شروط تكوين الحاكم، تناسب قوى النفس وطبقات الدولة. |

### 2.2

| Reading / current chapter title | Current hierarchy count / nodes | Candidate source-review anchors (actual section headings) | Research question / decision prompt |
|---|---:|---|---|
| [2.2.1](https://mohdujjain.github.io/11-hikam/#ch2-2-1) — ما الميتافيزيقا...؟ | 0 / 0 | §IIلماذا يصعب تعريف الميتافيزيقا؟; §IIIالمبحث العام والمنهج العقلي; §IVتطور موضوعات البحث: الوجود والمعرفة والإنسان | صعوبة الحدّ، موضوع البحث ومنهجه، تمييز المسائل المتجددة. |
| [2.2.2](https://mohdujjain.github.io/11-hikam/#ch2-2-2) — التقسيم التقليدي للميتافيزيقا | 0 / 0 | §Iحدود التقسيم التقليدي عند كريستيان فولف; §IIالأنطولوجيا: من الوجود العام إلى وجود الإنسان; §IIIالسيكولوجيا العقلية: النفس والبدن ومسألة الحرية; §IVالكسمولوجيا: العالم والحياة والغائية | أقسام الميتافيزيقا عند فولف؛ تحقق ترتيب التقسيم وحدوده من الأصل. |
| [2.2.3](https://mohdujjain.github.io/11-hikam/#ch2-2-3) — الميتافيزيقا عند فلاسفة الإسلام والمسيحية | 0 / 0 | §Iالكندي (801–865): شرف الفلسفة الأولى; §IIالفارابي (870–950): الوجود الواجب والممكن; §IIIابن سينا (980–1037): موضوع العلم الإلهي ومطلوبه; §IVابن رشد (1126–1198): قِدم العالم | تمييز مذاهب الفلاسفة، قسمة الواجب والممكن، اختلاف موضوع العلم الإلهي ومطلوبه. |
| [2.2.4](https://mohdujjain.github.io/11-hikam/#ch2-2-4) — مقدمة: أرسطوطاليس والميتافيزيقا | 0 / 0 | §Iمؤلفات أرسطو: التقسيم والموضوع والأسلوب; §IIIالمقالات 1–6: الحكمة والعلل ومبادئ البحث; §IVالمقالات 7–10: الجوهر والمادة والصورة والوحدة | أقسام مؤلفات أرسطو ومقالات الميتافيزيقا؛ راع حدود كل مقالة. |
| [2.2.5](https://mohdujjain.github.io/11-hikam/#ch2-2-5) — The Structure of Aristotle’s Metaphysics | 0 / 0 | §IEvidence and the two original orders; §IIThe connected treatises and Book B; §IIIFour outlying books; §IVInserted fragments | competing book orders and evidentiary composition; preserve uncertain groupings and inserted fragments. |
| [2.2.6](https://mohdujjain.github.io/11-hikam/#ch2-2-6) — Substance, Change and Intelligibility: An Introduction to Aristotle’s Metaphysics | 0 / 0 | §IIThe Intellectual Background: Flux, Forms and Atoms; §IIIThe Categories, the Physics and the Threat of Formless Matter; §IVZeta and Eta: Competing Answers About Substance | competing accounts of substance and actual/potential explanations; compare with existing book-relations map. |

### 3.1

| Reading / current chapter title | Current hierarchy count / nodes | Candidate source-review anchors (actual section headings) | Research question / decision prompt |
|---|---:|---|---|
| [3.1.1](https://mohdujjain.github.io/11-hikam/#ch3-1-1) — Introduction: Philosophy and Religion | 4 / 13 | §IBelief, nonbelief and the human origin of philosophy; §IIReasonableness, proof and religious relevance; §IIIThe Religious Problem of Evil and miracles | revalidate existing four structures: origins, alternative positions, questions and miracle reasoning. |
| [3.1.2](https://mohdujjain.github.io/11-hikam/#ch3-1-2) — What is philosophy? What is religion? What is philosophy of religion? | 4 / 16 | §IPhilosophy: construction and assessment; §IIReligion: diagnosis, cure and practice; §IIIObjectivity and religious disagreement; §IVThree monotheistic conceptions | revalidate commitments and inferential sequences; inspect diagnosis/cure/practice for distinct uncovered structure. |
| [3.1.3](https://mohdujjain.github.io/11-hikam/#ch3-1-3) — God | 7 / 25 | §IFaith and alienation; §IIKierkegaard: faith and the ethical; §IIIMill: what experience warrants; §IVDarwin and the limits of explanation | revalidate all seven including Plantinga's conditional conclusion, Newman objections and Freud hypothesis; not a single author's hierarchy. |
| [3.1.4](https://mohdujjain.github.io/11-hikam/#ch3-1-4) — نظريات حول نشوء الدين: دراسة تحليلية نقدية | 4 / 14 | §1مدخل البحث: ما الذي يراد تفسيره؟; §2الجهل بالطبيعة: عرض الأطروحة ونقدها; §3الخوف: باعث محتمل أم علة تامة؟; §4فويرباخ: الاغتراب ومعرفة النفس | راجع الأوجه المتوازية ومناقشة العلة التامة، واحفظ ملكية أقوال فويرباخ وعجمي. |
| [3.1.5](https://mohdujjain.github.io/11-hikam/#ch3-1-5) — الاعتراضات الإجمالية التي اعترض بها الناقدون على الأديان | 3 / 10 | §1دعوى طروء الدين: منشأ الاستدلال; §2من المثال المحلّي إلى الحكم العام; §3الخوف والجهل: أثر العامل لا يعني أنه الأصل; §4الخداع والتحليل النفسي: وظيفة الدين وأصل الاعتقاد | راجع الأوجه الخمسة والتفسير النفسي والبيولوجي؛ ميّز الفرض عن الاعتراض. |

### 3.2

| Reading / current chapter title | Current hierarchy count / nodes | Candidate source-review anchors (actual section headings) | Research question / decision prompt |
|---|---:|---|---|
| [3.2.1](https://mohdujjain.github.io/11-hikam/#ch3-2-1) — تمهيد — برهان النزوع الفطري | 4 / 17 | §1العلم بالنفس ومبدأ البرهان; §2صورتا النزوع وصياغة الدليل; §3الفطرة استعداد لا معرفة محصّلة عند الولادة; §4معنى الافتقار وشواهد الدراسات | راجع ترتيب الحجة والحلقات والشواهد والمقدمة الكانطية؛ الشاهد ليس درجة تابعة. |
| [3.2.2](https://mohdujjain.github.io/11-hikam/#ch3-2-2) — البرهان الأخلاقي | 4 / 16 | §1موضوع البرهان وصيغتاه; §2ما الموضوعية، ولماذا لا تُردّ إلى الذوق؟; §3العدمية والشهادات وحدود نسبة القول; §4المحاورة والردود الثلاثة الأولى | راجع الصيغ والمقدمات، الوظائف المختلفة للشهادات، اعتراضات معيار الرفاهية. |
| [3.2.3](https://mohdujjain.github.io/11-hikam/#ch3-2-3) — برهان الضبط الدقيق | 3 / 11 | §1الانتقال من النظم إلى الضبط الدقيق; §2اختيار التفسير ومراتب الاحتمال; §3القوانين والثوابت; §4انتظام البداية وآثاره | راجع حصر التفسير وصيغة الترجيح وشواهد انتظام البداية، لا توحّد وظائف الشواهد. |
| [3.2.4](https://mohdujjain.github.io/11-hikam/#ch3-2-4) — الدلالة العقلية الأولى على وجود الله: دلالة الخلق والإيجاد | 5 / 21 | §1الخلق والإيجاد ومستويَا النظر; §2الحجة في القرآن ومحاورات الأنبياء; §3من الحادث إلى الفاعل المختار; §4أولية الكون وجنس الحوادث | راجع القسمة وتسلسل الدليل وقسمة ابن حزم والحجة الحرارية؛ افصل التفرع الحقيقي عن المراحل. |
| [3.2.5](https://mohdujjain.github.io/11-hikam/#ch3-2-5) — الإلحاد الجديد | 2 / 8 | §1المواقف من الخالق ومن الأديان; §2نشأة الموجة الغربية وانتشارها; §3أسباب تلقّيها بين الشباب العربي; §4سمات الدعوة ومراتب الشواهد | راجع تقسيم أسباب التلقي وقواعد ترتيب الشواهد؛ التمييز بين التاريخ والسببية. |
| [3.2.6](https://mohdujjain.github.io/11-hikam/#ch3-2-6) — أفي الله شك؟ | 0 / 0 | §1أصل الدين والوعي بدلالات الكون; §2دلالات النظم والتغير والحدوث; §3الاعتياد والعلم والوعي; §4التحري والنتيجة | تمييز دلالات النظم والتغير والحدوث، ومسار الاستدلال إلى النتيجة. |
| [3.2.7](https://mohdujjain.github.io/11-hikam/#ch3-2-7) — شبهات حول أدلّة وجود الله تعالى | 0 / 0 | §1عدم كفاية الأدلة; §2برهان النظم ووظيفة الشاهد; §3الطبيعة واستقلال النظم; §4برهان الحدوث ومعنى الإيجاد | شبهات الأدلة ووجوه الجواب، وظيفة الشواهد، استقلال النظم والحدوث. |
| [3.2.8](https://mohdujjain.github.io/11-hikam/#ch3-2-8) — Introduction | 0 / 0 | §1Transcendence and the limits of God-talk; §2Mythos and logos; §3Religion as practical discipline; §4The early modern rupture | distinctions between mythos/logos and practical discipline; conceptual vs historical sequence. |

### 3.3

| Reading / current chapter title | Current hierarchy count / nodes | Candidate source-review anchors (actual section headings) | Research question / decision prompt |
|---|---:|---|---|
| [3.3.2](https://mohdujjain.github.io/11-hikam/#ch3-3-2) — اختراق عقل: دلائل الإيمان في مواجهة شبهات الملحدين والمتشككين | 0 / 0 | §1مرجع الأخلاق وغاية الحياة · الأسئلة 5–8; §2الغنى والقدرة والحكمة · الأسئلة 9–11; §3ميزان الجزاء والاختيار · الأسئلة 12–16; §4العلم والتوكّل ومقياس العظمة · الأسئلة 17–20 | عناقيد الأسئلة المتعددة؛ الغنى والقدرة والحكمة، الاختيار والجزاء؛ لا تجعل ترتيب الأسئلة حجة واحدة. |
| [3.3.3](https://mohdujjain.github.io/11-hikam/#ch3-3-3) — جدلية الإلحاد والدين | 0 / 0 | §1الوحدانية والغنى والغرض من الخلق; §2دلالة العالم على استحقاق العبادة; §3استحالة الرؤية وطرق معرفة الموجود; §4الظهور بالآثار وتعلق القدرة بالممكن | دلالة الآثار، تنزيه الخالق، طرق المعرفة وتعلق القدرة. |
| [3.3.4](https://mohdujjain.github.io/11-hikam/#ch3-3-4) — فمن خلق الله؟ | 0 / 0 | §1منشأ شبهة خالق الخالق ومحل النزاع; §2التعالي على الزمان ودليل الحدوث; §3مغالطة الفئة ومقام الدليل العقلي; §4مغالطة التركيب وإمكان المجموع | مسار شبهة خالق الخالق ودليل الحدوث؛ مغالطة الفئة والتركيب كأوجه مستقلة. |
| [3.3.5](https://mohdujjain.github.io/11-hikam/#ch3-3-5) — نهاية حلم «وهم الإله» | 0 / 0 | §1أهلية النظر وحدود الاختصاص; §2مثل الحديقة: من جمال الظاهرة إلى مبدئها; §3الواقعية والشجاعة والسعادة ونطاق النفي; §4افتتاح الفصل الثاني: فرضية الإله والتدرج | حدود الاختصاص، المبدأ والظاهرة، نقد الفرضية؛ التمييز بين المنهج والنتيجة. |
| [3.3.6](https://mohdujjain.github.io/11-hikam/#ch3-3-6) — Introduction | 0 / 0 | §1 Scientific exposition, polemic and the persistence of faith; §2 Contrasting intellectual journeys; §3 Science, compatibility and intellectual respect; §4 When conviction governs the evidence | distinguish intellectual journeys, kinds of claims and evidence/conviction relationship. |
| [3.3.7](https://mohdujjain.github.io/11-hikam/#ch3-3-7) — Is Religion Evil? | 0 / 0 | §1 Violence and the misuse of worldviews; §2 The human abuse of ideals; §3 Jesus and loving one’s neighbor; §4 Christianity and the critique of religion | worldviews, misuse and moral objections; distinguish examples from general claims. |
| [3.3.8](https://mohdujjain.github.io/11-hikam/#ch3-3-8) — The Monkey Machine | 0 / 0 | §1 Chance and Mount Improbable; §2 The weasel program: chance, necessity and a stored target; §3 Present function and the location of information; §4 What computer simulations can show | weasel simulation components and limits; distinguish stored target, information and inference. |

### 3.4

| Reading / current chapter title | Current hierarchy count / nodes | Candidate source-review anchors (actual section headings) | Research question / decision prompt |
|---|---:|---|---|
| [3.4.2](https://mohdujjain.github.io/11-hikam/#ch3-4-2) — برهان النظم في عالم الأحياء — هل يتحدى التطور وجود الله؟ | 0 / 0 | §1معاني التطور وحاجة الإلحاد إليه; §2التطور ووجود الله وبرهان النظم; §3شجرة الحياة والشاهد الجزيئي; §4شهادة الأحافير والانفجارات الأحيائية | معاني التطور ووظائف الشواهد، شجرة الحياة والشاهد الجزيئي؛ لا تقوِّ الدلالة. |
| [3.4.3](https://mohdujjain.github.io/11-hikam/#ch3-4-3) — نظرية داروين (جدلية الإلحاد والدين) | 0 / 0 | §1الاختلاف في قبول النظرية وحدود الاختصاص; §2نظرية داروين لا تستلزم الإلحاد; §3الداروينية الأولى والداروينية الحديثة; §4شقّا النظرية واعتراض قصر الزمن | قسمة النظرية، اختلاف المدارس، الاعتراضات وحدودها. |
| [3.4.4](https://mohdujjain.github.io/11-hikam/#ch3-4-4) — Introduction + Part One — A Black Box under the Microscope | 0 / 0 | §I Mere evolution and its cause; §II Opening the cellular black box; §III From the books to the biochemical lecture; §IV The anatomical eye and the molecular relay | evolution/cause distinction and anatomical/molecular levels; inspect exact relay steps. |
| [3.4.5](https://mohdujjain.github.io/11-hikam/#ch3-4-5) — Liliputian Biology | 0 / 0 | §II Opening the black boxes of biology; §III From cells to subcellular structures; §IV The chemistry of life | biological organizational levels and chemical structures; distinguish true containment from explanatory levels. |
| [3.4.6](https://mohdujjain.github.io/11-hikam/#ch3-4-6) — Questions about Design | 0 / 0 | §I Simple ideas and misleading expectations; §II Paley’s watch and the limits of his examples; §III Hume’s objections and Sober’s alternative; §IV The Ouija analogy and the combination lock | Paley, Hume and Sober: objections, responses and distinct analogies; do not duplicate examples. |
| [3.4.7](https://mohdujjain.github.io/11-hikam/#ch3-4-7) — Ten Years Later | 0 / 0 | §I A decade of biochemical discovery; §II Irreducible complexity and route distinction; §III Pennock’s chronometer objection; §IV Miller: reusable parts versus assembled function | route distinctions, critiques and assembled function; separate possible routes and argument steps. |
| [3.4.8](https://mohdujjain.github.io/11-hikam/#ch3-4-8) — The Nature and Scope of Evolution | 0 / 0 | §I Five meanings of evolution; §II Selection preserves; variation supplies; §III The limiting case of abundant resources; §IV The edge: evidence and extrapolation | five meanings of evolution; selection/variation mechanism and evidence/extrapolation distinction. |
| [3.4.9](https://mohdujjain.github.io/11-hikam/#ch3-4-9) — The Origin of Life | 0 / 0 | §I Cellular complexity and biochemical stasis; §II Irreducible complexity and the direct-route challenge; §III Origin scenarios and the supply of amino acids; §IV Handedness, peptide bonding and assembly time | origin scenarios and process constraints; keep proposed mechanisms distinct from established findings. |

### 3.5

| Reading / current chapter title | Current hierarchy count / nodes | Candidate source-review anchors (actual section headings) | Research question / decision prompt |
|---|---:|---|---|
| [3.5.1](https://mohdujjain.github.io/11-hikam/#ch3-5-1) — مشكلة الشر ووجود الله | 0 / 0 | §1 مشكلة الشر ومسلكا الجواب; §2 غائية الحياة وحدّة المشكلة; §3 مشكلة الخير والقاعدة والاستثناء; §4 وجوه الاستدلال بالشر على وجود الله | مسلكا الجواب ووجوه الاستدلال بالشر، الغاية والقاعدة والاستثناء. |
| [3.5.2](https://mohdujjain.github.io/11-hikam/#ch3-5-2) — اختراق عقل: دلائل الإيمان في مواجهة شبهات الملحدين والمتشككين | 0 / 0 | §1 وجود الشر والقدرة والعلم وإرادة المنع; §2 الاختبار والعلم السابق · السؤال الخامس; §3 إمكان كون بلا شر وحرية الاختيار · الأسئلة ٦–٨; §4 الإرادة الشرعية والكونية · صدر السؤال الثاني | العلم السابق والاختيار، الإمكان والإرادة الشرعية والكونية؛ استقلال الأسئلة. |
| [3.5.3](https://mohdujjain.github.io/11-hikam/#ch3-5-3) — شبهات وجود الشرور والنقص في العالم الدنيوي (١–٢) | 0 / 0 | §1 كمال الأفعال الإلهية وغاية الخلق; §2 حقيقة الشر وعلاقته بعالم المادة; §3 الكوارث الطبيعية والابتلاء والتعويض; §4 خلق الحيوانات الضارية والسامة | قسمة الشرور، غاية الخلق والابتلاء والتعويض؛ الشواهد ليست أقسامًا مستقلة دائمًا. |
| [3.5.4](https://mohdujjain.github.io/11-hikam/#ch3-5-4) — إجابة ابن سينا عن مفارقة العناية الإلهية والشر في العالم | 0 / 0 | §1المفارقة وتعريف العناية الإلهية; §2ماهية الشرّ: العدم والنسبة; §3تقسيمات الشرّ الأربعة وردّ الثنوية; §4كثرة الشرّ والاستعداد للكمال | تقسيم الشر الأربعة والعناية الإلهية؛ تحقق من الفروع والعدم والنسبة. |

### 3.6

| Reading / current chapter title | Current hierarchy count / nodes | Candidate source-review anchors (actual section headings) | Research question / decision prompt |
|---|---:|---|---|
| [3.6.1](https://mohdujjain.github.io/11-hikam/#ch3-6-1) — براهين النبوة | 0 / 0 | §1تمهيد النظر في النبوة وطرق المعرفة; §2وجوه الحاجة إلى الوحي; §3المعجزة والسيرة: وجوه برهان النبوة; §4سبينوزا: دلالة القانون والمعجزة | طرق المعرفة ووجوه الحاجة، مسالك البرهان؛ شروط المعجزة ومحل الدلالة. |
| [3.6.2](https://mohdujjain.github.io/11-hikam/#ch3-6-2) — عالم دون أنبياء! | 0 / 0 | §1الربوبية: حدّ المذهب ودلالة الاسم; §2الربوبيون بين الماضي والحاضر; §3الدوافع نحو الربوبية ووجوه الإصلاح; §4حقيقة النبوة والاصطفاء وبشرية الرسول | حد الربوبية ودوافعها، وجوه الإصلاح، حقيقة النبوة والاصطفاء. |
| [3.6.3](https://mohdujjain.github.io/11-hikam/#ch3-6-3) — ما هي الحاجة إلى الدين؟ | 0 / 0 | §1حدود الكفاية المعيشية وغاية التشريع; §2الجانب الإنساني: بناء الخلق; §3الجانب الروحي: القناعات في مواجهة البلاء; §4الجانب الصحي: حفظ البدن وآداب الحياة | وجوه الحاجة إلى الدين: المعيشي والخلقي والروحي والصحي؛ راجع بقية الجوانب. |
| [3.6.4](https://mohdujjain.github.io/11-hikam/#ch3-6-4) — شبهات حول ضرورة ابتعاث الأنبياء وسبل إثبات النبوة | 0 / 0 | §1شبهة الحاجة إلى البعثة; §2شبهة انتفاء ضرورة البعثة; §3شبهة الأنظمة غير الدينية; §4برهان الحكمة الإلهية: الغاية ووسيلة الهداية | أوجه الشبهات والجواب، الغاية ووسيلة الهداية؛ شروط إثبات النبوة. |
| [3.6.5](https://mohdujjain.github.io/11-hikam/#ch3-6-5) — ظاهرة نقد الدين | 0 / 0 | §1الأصول الكلية: الفطرة والضرورة المعرفية; §2الضرورة النفسية والأخلاقية الاجتماعية; §3كمال الله المطلق; §4الاعتراض الأول: امتناع التحقق من صدق النبوة | الأصول الكلية والضرورات، كمال الله، اعتراضات التحقق والجواب. |
| [3.6.6](https://mohdujjain.github.io/11-hikam/#ch3-6-6) — أهمّيّة الدين وشبهات النبوّة وأصل الدين | 0 / 0 | §1الجزء الأول: أهمية البحث عن الدين; §2الشبهة الأولى: الدين والارتقاء الحضاري; §3الشبهة الثانية: علمية القضايا الدينية; §4الجزء الثاني: الوحي والنبوّة والرسالة | افصل جزأي القراءة، وجوه الشبهات، الوحي والنبوة والرسالة. |

### 3.7

| Reading / current chapter title | Current hierarchy count / nodes | Candidate source-review anchors (actual section headings) | Research question / decision prompt |
|---|---:|---|---|
| [3.7.1](https://mohdujjain.github.io/11-hikam/#ch3-7-1) — الادعاء بأن الأديان تفسد الأخلاق الإنسانية | 0 / 0 | §1الاعتراض السادس: الأخلاق ومحل الموازنة; §2الأصل البنائي (أ): الإيمان بوجود الله; §3الأصل البنائي (ب): إنكار الخالق والنسبية; §4الأصل البنائي (ج): حرية الإرادة | الأصول البنائية للإلزام الخلقي وحرية الإرادة؛ لا تجعل البدائل نتائج متسلسلة. |
| [3.7.2](https://mohdujjain.github.io/11-hikam/#ch3-7-2) — الدين والأخلاق | 0 / 0 | §1أصل العلاقة والقدر المشترك مع المناهج العقلائية; §2امتياز الدين (أ): غاية الخلق وعمق الفضيلة والتربية; §3امتياز الدين (ب): الفرد والفضل وعموم الخطاب; §4انتفاع الدين بالأخلاق فهماً وتذوقاً وسلوكاً | وجوه امتياز الدين والقدر المشترك، العلاقة المتبادلة مع الأخلاق. |
| [3.7.3](https://mohdujjain.github.io/11-hikam/#ch3-7-3) — منشأ الأخلاق والكتاب الصالح | 0 / 0 | §1الفصل السادس: معيار الحسن والقبح; §2كليّات الأخلاق وتفاصيل الحقوق; §3معنى الإنسان الصالح ومراتب الصلاح; §4تجربة هاوسر وسينجر وحدود الاستدلال | كليات الأخلاق وتفاصيل الحقوق، مراتب الصلاح، وظيفة التجارب وحدودها. |

### 3.8

| Reading / current chapter title | Current hierarchy count / nodes | Candidate source-review anchors (actual section headings) | Research question / decision prompt |
|---|---:|---|---|
| [3.8.2](https://mohdujjain.github.io/11-hikam/#ch3-8-2) — النظريّات في نسبة العلم والدين | 0 / 0 | §1التعارض: المعنى والمستويات; §2الشروط الثلاثة للتعارض; §3التطور التاريخي في الغرب; §4الجذور التاريخية والفكرية | مستويات التعارض وشروطه الثلاثة؛ فصل التسلسل التاريخي عن شروط الدعوى. |
| [3.8.3–3.8.4](https://mohdujjain.github.io/11-hikam/#ch3-8-3) — الخدمات المتبادلة بين العلم والدين والردّ على دعوى التعارض | 0 / 0 | §1عزيزي: الاتجاهات الثلاثة في علاقة العلم والدين; §2خدمة العلم للدين (أ–ب): الكشف وبرهان النظم; §3خدمة العلم للدين (ج–د): الحِكَم والقيم; §4خدمة الدين للعلم (أ–ب): الدوافع والإشارات | الاتجاهات الثلاثة والخدمات المتبادلة؛ راع استقلال القراءتين المضمومتين 3.8.3 و3.8.4. |

## 5. Existing structures inventory (all 40)

Use these exact current titles as a re-audit checklist. The later pass must assign one operation from §3 and record source references and whether retained, corrected, replaced by another approved role or expanded. No migration has occurred here.

- **3.1.1 (4 structures, 13 nodes):** How philosophical questions arise in human life; Reasonableness: the two starting positions; Four questions about the grounds of belief; Independent reasoning about miracles.
- **3.1.2 (4 structures, 16 nodes):** Two false accounts of objectivity; Considerations for and against monotheism; Four shared commitments of generic monotheism; Why composition does not exhaust explanation.
- **3.1.3 (7 structures, 25 nodes):** Three obstacles to faith grounded in historical enquiry; The deity indicated by natural theology; Different explanatory problems; Two objections to antecedent probabilities and Newman’s replies; The scope of religious experience; Freud’s distinct psychoanalytic hypothesis; Plantinga’s modal inference.
- **3.1.4 (4 structures, 14 nodes):** الأخطاء المنهجية الثلاثة في التمهيد; مقتضيات بناء الحضارة الإنسانية الشاملة عند عجمي; مناقشة دعوى العلة التامة; أوجه عجمي الأربعة في نقد فويرباخ.
- **3.1.5 (3 structures, 10 nodes):** الأوجه الخمسة لنقد التأسيس الأنثروبولوجي; التفسير النفسي لنشأة الدين; وجها الاعتراض على التفسير البيولوجي.
- **3.2.1 (4 structures, 17 nodes):** ترتيب عناصر الحجة; صياغة برهان الفطرة في سبع حلقات; وجوه الشواهد على الفطرة; بداية الحجة الكانطية: المقدمتان الأوليان.
- **3.2.2 (4 structures, 16 nodes):** ترتيب عناصر الحجة; الصيغة التفصيلية: خمس حلقات لبناء المعيار; الشهادات ووظائفها في البرهان; اختبار معيار الرفاهية عند هاريس: أربع جهات.
- **3.2.3 (3 structures, 11 nodes):** ترتيب عناصر الحجة; الصيغة الرباعية لبرهان الضبط; أدلة انتظام البداية: أربعة شواهد، وأربع وظائف.
- **3.2.4 (5 structures, 21 nodes):** القسمة في الطور: سؤالان ثم تعيّن الخالق; قسمة الحادث: ممتنع أم واجب أم ممكن؟; خطوتان مختلفتان في إثبات الفاعل المختار; قسمة ابن حزم بعد ثبوت البداية: ثلاثة فروض; الحجة الحرارية: فرض ولازم ومشاهدة.
- **3.2.5 (2 structures, 8 nodes):** تقسيم أسباب التلقي; أربع قواعد لترتيب الشواهد.

## 6. Relationship maps: separate technical examination

36 maps / 100 three-part rows, all authored subject–relation–object. Classes: support 50, leads 41, contrast 9. No attached paragraphs remain. The same authored DOM order occurs in both languages; Arabic examples with and without local overrides express their grammatical relationships in DOM order. CSS gives `.rtl` direction rtl, then `.rtl .rel-row` sets `flex-direction:row-reverse; justify-content:flex-end;` (double reversal in flexbox). The 15 overrides explicitly restore `row` and `flex-start`, so they are protective fixes, not inherently erroneous. Removing them without repairing the shared rule would reverse those rows relative to ordinary Arabic reading order. Do not swap node text, change relation predicates or change colours based on layout. In particular «لا يستلزم» and «ينفيان» show that badge classes are presentation families, not sufficient evidence to reclassify a relation's logic. Test real reading order and wrapping at narrow widths, long Arabic badge labels and mixed scripts before any authorized CSS migration. Consider a shared `flex-direction:row; justify-content:flex-start` using inherited direction for RTL and LTR; verify all 100 rows with screenshots and accessible DOM order, then remove only the 15 redundant inline styles atomically. A separate approval is needed for map implementation; this record does not authorize it.

| Reading | Subject | Relation | Object |
|---|---|---|---|
| 3.2.5 | الكتب والأفلام والترجمة | تفسّر | وصول الدعوة إلى جمهور جديد |
| 3.2.5 | أحوال الفرد والمجتمع والمعرفة | تفسّر | أسباب قبول الشباب لها |
| 3.2.7 | حركة المادة وتغيرها | يستلزمان | الافتقار إلى فاعل |
| 3.2.7 | هذا الافتقار | يدل على | حدوث المادة ذاتًا وزمانًا |
| 3.3.2 | سبق العلم بالفعل | لا يستلزم | الجبر على الفعل |
| 3.3.2 | اختيار العبد وكسبه | يتعلق بهما | الثواب والعقاب |
| 3.3.3 | وجوب الوجود والغنى | ينفيان | الاحتياج إلى المكان والمحل |
| 3.3.3 | البساطة والتنزه عن الحوادث | ينفيان | التجزؤ والتغير والحلول |
| 3.3.3 | الصنع والنعم والآثار | تدل على | الخالق المستحق للعبادة |
| 3.3.4 | امتناع الإيجاد الذاتي | يقتضي للحادث | موجدًا خارجه |
| 3.3.4 | امتناع التسلسل | يقتضي | أولًا لا أول له |
| 3.3.4 | الله أو المادة | يحتاج التعيين إلى | البينة على كل قول |
| 3.3.5 | ظاهرة محسوسة | تبحث التجربة عن | علتها الطبيعية القريبة |
| 3.3.5 | نظام الطبيعة | يدل عقليًا على | المبدأ الإلهي البعيد |
| 3.3.5 | العلوم الدينية النقلية | تقوم على | الأصول الفلسفية العقلية |

## 7. Historical timelines: separately authorized layout correction

Four containers, 15 events: 1.1.1 War and Academic Relocation (4); 1.1.4 Changing Views of Madness (3); 3.2.4 من الرصد إلى الإشعاع المتبقي (3); 3.2.5 أعمال موجة الإلحاد الجديد (5). Arabic title/date screen font override already exists at baseline, but print uses base Latin shorthand; eight Arabic event-level `padding-inline-start:18px` overrides compound physical padding and prevent the mobile 16px correction. Base list padding is physical left 9px and event padding is physical left 18px; logical rails and marker start are inconsistent with them. Arabic descriptions inherit Arabic face but have explicit 14.5px/1.55 sizing. Technical work should use logical list/event padding and start-side rail/marker alignment, preserve date `bdi`, fix Arabic label/description readability, test all four at desktop/mobile and representative A4, remove just the eight obsolete overrides after common CSS is established. Preserve ordered events, dates, every text byte and inline emphasis, chronology, hues, existing accessibility role and geometry. No new timelines or event-content changes in this task. Record tested SHA and exact release evidence separately.

## 8. Future execution and acceptance gates

1. Review all 62 original readings, prepared OCR/DOCX, study syntheses and language instructions, and current teaching. Log original file and pages, source boundaries, operation, candidate title/roles, evidence status and source passages (do not publish private source copies). Review current 40 structures first as exemplars and risks, then all 52 gaps; sequence work in bounded subtopic batches. The original source governs whether a candidate is valid.
2. Build a coverage ledger for each reading: existing hierarchy titles, sections with suitable logical structures, source-supported relationships, retained/expanded/replaced/new/justified-not-applicable decision, affected prose/tables/maps/analogies/depth, unique information preserved and word-budget calculation. The user's goal is near-universal meaningful coverage, not identical component counts. No minimum or maximum node count or added word limit has been adopted.
3. Draft only concise source-led labels and values; test whether the proposed aid improves structural understanding or retrieval over prose or a table. Remove only genuinely redundant recitals where separately authorized; retain non-repeated claims and all qualifications in their appropriate layer. Preserve primary voice and cited speakers. Do not use structural visual emphasis to strengthen arguments or introduce independent judgments. Review direct exposition separately.
4. Preserve established component classes, chapter hue, native optional layers, revision functions, source fidelity and snapshots. For genuine nesting, validate parent availability, depth jumps, sibling decimal numbering and return to a higher level; for ordered reasoning use ordinary numbering. Preserve HTML/print reading sequence and verify appropriate language and Bidi. Consider distinct visual cues for sequence vs hierarchy only after source classification and explicit design approval.
5. Validate per-reading source traceability, word budget and no lost content; count before/after by role, compare current source, check DOM/keyboard behavior, narrow/desktop and representative A4 print clones. Use targeted fork CI, canonical build and exact matching outputs; no changes to A4/H22 boundaries, paginator or unrelated content. Document verified candidate and release; no claims based solely on counts.
6. Final corpus reconciliation: every one of the 62 readings has a recorded source-reviewed decision, verified exact structure and rationale, including justified exceptions. Separate baseline observations, proposed changes, validated source review, and actual released implementation in every record. Future passes require authorization; do not turn this research register into implemented work.

## 9. Subsequent authorization — 3 December 2026

The user separately authorized the relationship-map and historical-timeline technical corrections described in §§6–7, including removal of the protective inline overrides only when the common component handles their role. Hierarchy enrichment, all reading-specific proposals, and reclassification remain deferred. See the updated [design-system contract](../design/DESIGN_SYSTEM.md#3-december-2026--relationship-maps-and-historical-timeline-layout-contract). The original baseline census and findings above are retained unchanged for traceability. Verification and release status must be checked against the actual candidate and main; this authorization is not evidence of passing tests.
