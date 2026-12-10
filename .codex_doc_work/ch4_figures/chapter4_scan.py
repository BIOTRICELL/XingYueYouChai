from pathlib import Path
from zipfile import ZipFile
from docx import Document
from docx.oxml.ns import qn
import re

path = Path(r'E:\写教材\0831样章\样章04.docx')
doc = Document(path)
print('paragraphs',len(doc.paragraphs),'tables',len(doc.tables),'inline_shapes',len(doc.inline_shapes))
with ZipFile(path) as z:
    media=[n for n in z.namelist() if n.startswith('word/media/')]
print('media',len(media),media)
for idx, child in enumerate(doc.element.body.iterchildren()):
    tag=child.tag.rsplit('}',1)[-1]
    if tag=='p':
        chunks=[t.text or '' for t in child.iter(qn('w:t'))]
        s=''.join(chunks)
        if re.search(r'图4-\d+|【配图位置】|配图位置|插图',s):
            print('P',idx,s[:500])
    elif tag=='tbl':
        chunks=[t.text or '' for t in child.iter(qn('w:t'))]
        s=' '.join(chunks)
        if re.search(r'图4-\d+|【配图位置】|配图位置|插图',s):
            print('T',idx,s[:800])
