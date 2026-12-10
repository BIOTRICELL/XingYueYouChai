from pathlib import Path
import re
import zipfile

from docx import Document

ROOT = Path('E:/unitywork/XingYueYouChai')
OUT = ROOT / '教材输出'
FIGS = ROOT / '.codex_doc_work' / 'project_figures'
CHAPTERS = [
    '项目五_Unity场景搭建与关卡设计',
    '项目十_游戏测试发布与项目复盘',
]

for name in CHAPTERS:
    source = OUT / f'{name}_配图版.docx'
    target = OUT / f'{name}_工程实景版.docx'
    doc = Document(source)
    replaced = []
    for shape in doc.inline_shapes:
        caption = shape._inline.docPr.get('descr', '')
        match = re.search(r'图(5|10)-(\d+)', caption)
        if not match:
            continue
        key = f'{match.group(1)}-{match.group(2)}'
        figure = FIGS / f'fig-{key}.png'
        if not figure.exists():
            continue
        blip = shape._inline.graphic.graphicData.pic.blipFill.blip
        part = doc.part.related_parts[blip.embed]
        part._blob = figure.read_bytes()
        replaced.append(key)
    if len(replaced) != 6:
        raise RuntimeError(f'{name}: expected 6 real-scene figures, got {replaced}')
    doc.save(target)
    with zipfile.ZipFile(target) as archive:
        if archive.testzip():
            raise RuntimeError(f'corrupt docx: {target}')
    check = Document(target)
    if len(check.inline_shapes) != 10:
        raise RuntimeError(f'{name}: expected 10 figures')
    if '【拓展练习】' not in [p.text for p in check.paragraphs]:
        raise RuntimeError(f'{name}: missing expansion exercise')
    print(target, 'replaced=', ','.join(replaced))
