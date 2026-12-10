from pathlib import Path
from docx import Document
import re

base = Path(r'E:\写教材\0831样章')
for name in ['样章06.docx', '样章07.docx']:
    doc = Document(base / name)
    print('###', name, 'inline_shapes', len(doc.inline_shapes), 'tables', len(doc.tables))
    for i, p in enumerate(doc.paragraphs):
        if re.search(r'图[67]-\d+|配图|插图', p.text):
            print('P', i, p.text[:320])
    for i, table in enumerate(doc.tables):
        s = ' | '.join(c.text.replace('\n', ' / ')[:240] for row in table.rows for c in row.cells)
        if re.search(r'图[67]-\d+|配图|占位|插图', s):
            print('T', i, s[:750])
