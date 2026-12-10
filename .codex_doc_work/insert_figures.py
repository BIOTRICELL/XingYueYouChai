from copy import deepcopy
from pathlib import Path
import re
import zipfile

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.shared import Cm, Pt
from docx.text.paragraph import Paragraph


ROOT = Path('E:/unitywork/XingYueYouChai')
OUT = ROOT / '教材输出'
FIGS = ROOT / '.codex_doc_work' / 'figures'
NAMES = [
    '项目五_Unity场景搭建与关卡设计',
    '项目十_游戏测试发布与项目复盘',
    '项目十一_休闲益智游戏项目综合开发实践',
]


def add_figures(name):
    src = OUT / f'{name}_优化版.docx'
    dst = OUT / f'{name}_配图版.docx'
    doc = Document(src)
    count = 0
    for table in list(doc.tables):
        if len(table.columns) != 1 or len(table.rows) < 2:
            continue
        if not table.cell(0, 0).text.startswith('【配图位置】'):
            continue
        caption = table.cell(1, 0).text.strip()
        match = re.search(r'图(5|10|11)-(\d+)', caption)
        if not match:
            raise ValueError(f'图题无法识别: {caption}')
        fig = FIGS / f'fig-{match.group(1)}-{match.group(2)}.png'
        if not fig.exists():
            raise FileNotFoundError(fig)

        # Put the picture and caption in body paragraphs to follow sample chapter's
        # figure layout, using the original caption paragraph's character styling.
        p_el = OxmlElement('w:p')
        table._tbl.addprevious(p_el)
        p = Paragraph(p_el, table._parent)
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(5)
        p.paragraph_format.space_after = Pt(2)
        p.paragraph_format.keep_with_next = True
        inline = p.add_run().add_picture(str(fig), width=Cm(15.2))
        inline._inline.docPr.set('descr', caption)

        cap_el = deepcopy(table.cell(1, 0).paragraphs[0]._p)
        table._tbl.addprevious(cap_el)
        cap = Paragraph(cap_el, table._parent)
        cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
        cap.paragraph_format.space_before = Pt(0)
        cap.paragraph_format.space_after = Pt(6)
        cap.paragraph_format.keep_together = True
        table._tbl.getparent().remove(table._tbl)
        count += 1

    if count != 10:
        raise ValueError(f'{name}: expected 10 figures; got {count}')
    doc.save(dst)
    with zipfile.ZipFile(dst) as z:
        bad = z.testzip()
        if bad:
            raise ValueError(f'ZIP corruption: {bad}')
    check = Document(dst)
    if len(check.inline_shapes) != 10:
        raise ValueError(f'{name}: inline shapes {len(check.inline_shapes)}')
    if any('【配图位置】' in t.cell(0, 0).text for t in check.tables):
        raise ValueError(f'{name}: leftover placeholder')
    print(f'{dst} | figures=10 | paragraphs={len(check.paragraphs)}')


for name in NAMES:
    add_figures(name)
