from docx import Document
from docx.oxml.ns import qn
from pathlib import Path
import sys

for name in sys.argv[1:]:
    d=Document(name)
    print('\n###',Path(name).name)
    for label in ['项目','任务','三级一、','图样式','Normal']:
        s=d.styles[label]
        pf=s.paragraph_format
        print('STYLE',label,'base',s.base_style.name if s.base_style else None,'font',s.font.name,'size',s.font.size.pt if s.font.size else None,
              'bold',s.font.bold,'east',s._element.xpath('./w:rPr/w:rFonts/@w:eastAsia'),
              'before',pf.space_before.pt if pf.space_before else None,'after',pf.space_after.pt if pf.space_after else None,
              'line',pf.line_spacing,'first',pf.first_line_indent.pt if pf.first_line_indent else None,
              'left',pf.left_indent.pt if pf.left_indent else None,'keep',pf.keep_with_next,'align',pf.alignment)
    for p in d.paragraphs:
        if p.text.startswith(('【项目导读】','【拓展练习】','【课后思考】')) or p.style.name in ['项目','任务']:
            print('PARA',p.text[:50],p.style.name,'align',p.alignment,'before',p.paragraph_format.space_before.pt if p.paragraph_format.space_before else None,
                  'after',p.paragraph_format.space_after.pt if p.paragraph_format.space_after else None,
                  'runs',[(r.text[:20],r.font.name,r.font.size.pt if r.font.size else None,r.bold,r._element.xpath('./w:rPr/w:rFonts/@w:eastAsia')) for r in p.runs[:2]])
    for t in d.tables[:4]:
        print('TABLE',len(t.rows),len(t.columns),'style',t.style.name if t.style else None,'autofit',t.autofit,
              'grid',[round(x.width.cm,2) for x in t.columns],
              'fills',[[c._tc.xpath('./w:tcPr/w:shd/@w:fill') for c in row.cells] for row in t.rows[:3]])
