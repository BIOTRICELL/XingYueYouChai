# Reference

- Source: `E:\写教材\样章06_AI辅助游戏交互逻辑开发.docx`
- SHA-256: `4A0B4B58B94CFB2982003C784B7FF33CCCBA8464E9DEB9AB0D4BE07578F967BC`
- Pages: 11
- Sections: 1
- Reference render: `.codex_doc_work/ch6/reference_render`
- Style evidence: `.codex_doc_work/ch6/template-style-evidence.json`
- Structural evidence: `.codex_doc_work/ch6/source-analysis.json`

# Page system

- A4 portrait, 8.27 x 11.69 inches.
- Margins: left 0.96 inch, right 0.74 inch, top 1 inch, bottom 1 inch.
- Header and footer distance follow the source section; both contain empty paragraphs.
- No first-page or odd/even-page variation.
- One continuous section with normal page flow.

# Typography

- `项目`: centered, Times New Roman and Songti SC, 16 pt, bold. Used for the part and project title.
- `任务`: centered, Arial and Heiti SC, 15 pt. Used for task titles and project training titles.
- `三级一、`: left aligned, Times New Roman and Songti SC, 12 pt, bold, double line spacing. Used for numbered subsections.
- `Normal`: Times New Roman and Songti SC, 10.5 pt, first-line indent 20.15 pt. Used for sustained prose and numbered steps.
- `图样式`: centered caption style for table, code, and figure captions.
- Code: Consolas with Microsoft YaHei fallback, 8.5 pt, placed inside a one-cell light-gray table.
- All headings and captions use black text. No decorative heading rules.

# Tables and figures

- Data tables use the `Normal Table` style, full text width, thin gray borders, pale blue header fill, bold centered header text, and alternating white or very pale gray rows.
- Short values and labels are centered; explanatory columns are left aligned.
- Code examples use a single-cell table with light gray fill and thin gray borders.
- Figure placeholders use a two-row one-column table. The first row contains the proposed figure content and production suggestion; the second row contains the centered figure caption.
- Table, code, and figure captions appear immediately before their associated element, except figure captions, which stay in the placeholder table's second row.

# Content flow

1. Part and project title.
2. Project introduction, learning objectives, and lesson-hour proposal.
3. Task one: scene objects, layers, components, Input Action Asset, and script organization.
4. Task two: input reading, ground detection, horizontal movement, jump, glide, and Animator configuration.
5. Task three: EnergyShard collection, interaction interface, interaction sensor, and validation.
6. Project training assignment, submission checklist, assessment guidance, and reflection questions.

# Slot map

- Entire body content is replaceable because the user requested a standalone, project-accurate revision of Chapter 6.
- The source section geometry, styles, table language, code-block pattern, figure-placeholder pattern, and overall chapter rhythm must be preserved.
- Source references to MailState, LevelFlow, checkpoints, hazards, respawning, mail delivery, and Level05 must be removed because the current project does not implement them.
- Project facts must come from the current `XingYueYouChai` scene, assets, scripts, input asset, and Animator controllers.
- The source DOCX is preserve-only and must not be modified.

# Package preservation

- Preserve source styles, numbering, font table, theme, section settings, blank header, and blank footer by starting from a copy of the source.
- Body document XML may be rebuilt because every instructional slot is intentionally replaced.
- Preserve `styles.xml`, `numbering.xml`, `fontTable.xml`, `theme1.xml`, `header1.xml`, `footer1.xml`, and relationships unless python-docx makes a necessary deterministic update.
- No source images, comments, footnotes, content controls, tracked changes, or external relationships are present.

# Fidelity gates

- Final pages must remain recognizably derived from the reference chapter: same page size, margins, typography hierarchy, table treatment, code blocks, and figure-placeholder treatment.
- Every page must render without clipped text, split code lines outside cells, overlapping objects, missing Chinese glyphs, or broken tables.
- The final document must contain no unimplemented project systems and no placeholders presented as completed functionality.
- The retained source path and SHA-256 must remain unchanged after authoring.
