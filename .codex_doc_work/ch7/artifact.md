# 项目七教材文档执行合同

## Reference

- Retained reference: `E:\写教材\项目七_游戏角色控制与智能行为设计.docx`
- SHA-256: `927cf9ff50f42520ce0d5d885595cf065308e77dd94a42042e86130f41185076`
- Visual baseline: 10 pages, rendered with Microsoft Word to `.codex_doc_work/ch7/reference_qa/项目七_游戏角色控制与智能行为设计-01.png` through `-10.png` after the packaged renderer reported that LibreOffice was unavailable.
- Structural evidence: `.codex_doc_work/ch7/inspection/项目七_游戏角色控制与智能行为设计.json`, `.codex_doc_work/ch7/source_style.json`, `.codex_doc_work/ch7/source_package_inventory.json`.
- Reference has one section, 131 body paragraphs, 26 tables and no inline images.

## Page system

- A4 portrait, 21.001 cm × 29.700 cm.
- Margins: top 2.540 cm, bottom 2.540 cm, left 2.434 cm, right 1.880 cm.
- Header distance 1.501 cm; footer distance 1.750 cm.
- One continuous page system with a single `NEW_PAGE` section. No different first page and no odd/even header split.
- Header and footer parts exist but contain no visible recurring text in the baseline. Preserve them.

## Typography and paragraph roles

- `项目`: centered project title role, 16 pt, bold. Used for `PART02核心技能篇` and the chapter title.
- `任务`: centered task heading role, 15 pt. Used for the three major tasks and project practice title.
- `三级一、`: subsection heading role, 12 pt, bold, double line spacing.
- `Normal`: body role, 10.5 pt, first-line indent 0.711 cm. The reference applies Times New Roman as the western font; inherited East Asian font and theme settings must remain source-derived.
- Bracketed labels such as `【项目导读】`, `【学习目标】`, `【课时建议】` and `【课后思考】` use `Normal` with a bold run and no extra heading style.
- Step paragraphs and numbered checks use `Normal` but remove first-line indent so the action verb and number align vertically.
- `图样式`: centered caption role for tables, figures and code listings.
- Code text uses Consolas at about 8.5–9 pt inside a single-cell gray table; code indentation must be preserved and lines must not exceed the usable width.

## Tables and recurring components

- Page usable width is approximately 16.687 cm.
- Standard tables use `Normal Table`, thin gray borders, a pale blue header row, centered headers and alternating very light gray body rows.
- Table captions appear above the table and use `图样式`.
- Code listings use a centered `代码7-x` caption followed by a one-cell shaded table. Code cells use narrow margins and no paragraph first-line indent.
- Figure placeholders are two-row tables: the first row contains `【配图位置】` plus an exact screenshot/diagram brief; the second row is a centered `图7-x` caption. These slots may be retained because the reference itself uses them as production placeholders.
- Keep tables together when practical; repeat the header row across page breaks. Do not shrink body text to force a fit.

## Content flow and editable slot map

- All body content before the final section properties is an editable chapter slot and may be rewritten because the user asked for a full project-specific optimization.
- Preserve the title `项目七 游戏角色控制与智能行为设计`, the `PART02核心技能篇` label, the learning-objective/lesson-hour/project-practice/after-class-question pattern, and the three-task chapter architecture.
- Rewrite the original generic role-control, NavMesh and speculative AI material so the chapter reflects the current project implementation:
  1. Task one: Automaton Bird finite-state enemy AI and Animator wiring.
  2. Task two: Spike, Fan, Vent and BlowMachine timed environment mechanics.
  3. Task three: Guide, Citizens, shared interaction architecture and Mailbox delivery.
- Project practice, submission checklist, rubric and review questions must be rewritten to assess only systems that exist in the current project.
- Unsupported claims must be removed. In particular, do not claim a player health/damage receiver or dialogue UI exists. Damage colliders may be documented as detection windows only.

## Package preservation

- Preserve section geometry, styles, numbering, settings, theme, relationships, header and footer parts from the retained reference.
- `word/document.xml` is editable because the body is being replaced.
- Preserve-only package parts include `word/styles.xml`, `word/numbering.xml`, `word/settings.xml`, `word/theme/theme1.xml`, `word/header1.xml`, `word/footer1.xml`, their relationships and custom document properties unless the DOCX library performs a harmless serialization change required to save the copied document.
- Baseline package inventory contains 19 parts. Key SHA-256 values are recorded in `.codex_doc_work/ch7/source_package_inventory.json`.
- No media parts or content controls are present, so no image/content-control slot needs to be preserved.

## Fidelity gates

- The retained source path must still match the recorded SHA-256 before and after authoring.
- Final document must keep one A4 portrait section and the same margins/header/footer distances.
- Final typography, light-blue table headers, gray code boxes, centered task headings and caption treatment must remain recognizably source-derived and consistent with the optimized chapter six reference.
- Inspect every rendered final page at 100% for clipped code, broken CJK text, split heading/table captions, blank pages and orphan headings.
- Field text, if any, must not expose placeholders. No internal citation markers or editing notes may remain in the deliverable.
