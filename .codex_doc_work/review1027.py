from docx import Document
from docx.text.paragraph import Paragraph
from docx.table import Table
from pathlib import Path
for n in (2,3,4):
 p=Path('E:/写教材/1027样章')/f'样章{n:02}.docx'
 d=Document(p); out=[]
 for i,e in enumerate(d.element.body):
  if e.tag.endswith('}p'):
   t=Paragraph(e,d).text.strip(); k=len(e.xpath('.//a:blip'))+sum(x.tag.endswith('}imagedata') for x in e.iter())
   if t or k:out.append(f'{i} '+(f'[IMG {k}] ' if k else '')+t)
  elif e.tag.endswith('}tbl'):
   tb=Table(e,d);out.append(f'{i} TABLE '+' // '.join(' | '.join(c.text.replace(chr(10),' / ') for c in r.cells) for r in tb.rows))
 Path(f'.codex_doc_work/review1027-{n}.txt').write_text('\n'.join(out),encoding='utf-8')

