from pathlib import Path
from zipfile import ZipFile
import hashlib

source = Path(r'E:\写教材\0831样章\样章04.docx')
outdir = Path(r'E:\unitywork\XingYueYouChai\.codex_doc_work\ch4')
outdir.mkdir(parents=True, exist_ok=True)
target = outdir / '样章04_字体统一.docx'
backup = outdir / '样章04_原稿备份.docx'

if not backup.exists():
    backup.write_bytes(source.read_bytes())

replacements = {
    'w:eastAsia="仿宋"': 'w:eastAsia="宋体"',
    'w:ascii="宋体"': 'w:ascii="Times New Roman"',
    'w:hAnsi="宋体"': 'w:hAnsi="Times New Roman"',
    'w:cs="宋体"': 'w:cs="Times New Roman"',
}
counts = {}
with ZipFile(source) as zin, ZipFile(target, 'w') as zout:
    for item in zin.infolist():
        data = zin.read(item.filename)
        if item.filename == 'word/document.xml':
            xml = data.decode('utf-8')
            for old,new in replacements.items():
                counts[old] = xml.count(old)
                xml = xml.replace(old,new)
            data = xml.encode('utf-8')
        zout.writestr(item,data)

print('source_sha256',hashlib.sha256(source.read_bytes()).hexdigest())
print('target_sha256',hashlib.sha256(target.read_bytes()).hexdigest())
print('font_replacements',counts)
print('output',target)
