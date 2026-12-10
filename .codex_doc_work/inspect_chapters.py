from docx import Document
from docx.oxml.ns import qn
from pathlib import Path
import json, sys

paths = [Path(x) for x in sys.argv[1:]]
for path in paths:
    d = Document(path)
    rows = []
    for i, block in enumerate(d.element.body):
        if block.tag == qn('w:p'):
            from docx.text.paragraph import Paragraph
            p = Paragraph(block, d)
            txt = p.text.replace('\n', ' ')
            if txt.strip():
                rows.append({'kind':'p','i':i,'style':p.style.name,'text':txt,'align':str(p.alignment),
                             'runs':[{'text':r.text[:30], 'font':r.font.name, 'size':r.font.size.pt if r.font.size else None,
                                      'bold':r.bold, 'color':str(r.font.color.rgb) if r.font.color and r.font.color.rgb else None} for r in p.runs[:3]]})
        elif block.tag == qn('w:tbl'):
            from docx.table import Table
            t=Table(block,d)
            rows.append({'kind':'table','i':i,'style':t.style.name if t.style else None,
                         'cells':[[c.text[:100].replace('\n',' / ') for c in row.cells] for row in t.rows[:4]],
                         'row_count':len(t.rows), 'col_count':len(t.columns),
                         'fills':[[c._tc.xpath('./w:tcPr/w:shd/@w:fill') for c in row.cells] for row in t.rows[:2]]})
    sec=d.sections[0]
    out={'path':str(path),'sections':len(d.sections),'page':{'width':sec.page_width.cm,'height':sec.page_height.cm,
        'top':sec.top_margin.cm,'bottom':sec.bottom_margin.cm,'left':sec.left_margin.cm,'right':sec.right_margin.cm},
        'styles':{s.name:{'font':s.font.name,'size':s.font.size.pt if s.font.size else None,'bold':s.font.bold} for s in d.styles if s.type==1 and s.name in ['Normal','Title','Heading 1','Heading 2','Heading 3']},
        'paragraphs':len(d.paragraphs),'tables':len(d.tables),'images':len(d.inline_shapes),'items':rows}
    outfile=Path('E:/unitywork/XingYueYouChai/.codex_doc_work')/(path.stem+'_inspect.json')
    outfile.write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8')
    print(outfile, len(rows))
