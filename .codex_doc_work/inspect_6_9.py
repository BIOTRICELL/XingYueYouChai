from collections import Counter
from pathlib import Path
from docx import Document
from docx.oxml.ns import qn

base=Path('E:/写教材/样章05~11')
files=[Path('E:/写教材/0831样章/样章01.docx')]+[
    base/'项目六_AI辅助游戏交互逻辑开发_工程配置版.docx',
    base/'项目七_游戏角色控制与智能行为设计_工程配置版.docx',
    base/'项目八_AI辅助游戏声音设计与Unity音频实现_工程配置版.docx',
    base/'项目九_游戏UI交互与用户界面设计_工程配置版.docx',
]
for file in files:
    d=Document(file)
    print('\n###',file.name)
    print('paragraphs',len(d.paragraphs),'tables',len(d.tables),'shapes',len(d.inline_shapes),'sections',len(d.sections))
    print('styles',Counter(p.style.name for p in d.paragraphs).most_common(15))
    sec=d.sections[0]
    print('page',round(sec.page_width.cm,2),round(sec.page_height.cm,2),'margins',[round(getattr(sec,x).cm,2) for x in ('top_margin','bottom_margin','left_margin','right_margin')])
    for p in d.paragraphs:
        text=p.text.strip()
        if p.style.name in ('项目','任务','三级一、','图样式') or text.startswith(('PART','【项目导读】','【拓展练习】','【课后思考】','练习要求：','成果要求：')):
            if text:
                run=p.runs[0] if p.runs else None
                print('P',repr(text[:75]),'style',p.style.name,'align',p.alignment,
                      'font',(run.font.name,run.font.size.pt if run.font.size else None,run.bold) if run else None)
    print('end',[(p.text[:70],p.style.name) for p in d.paragraphs[-18:]])
    print('table-shapes',[(i,len(t.rows),len(t.columns),
         [[c._tc.xpath('./w:tcPr/w:shd/@w:fill') for c in row.cells[:4]] for row in t.rows[:2]]) for i,t in enumerate(d.tables[:5])])
    for name in ['项目','任务','三级一、','Normal','图样式']:
        s=d.styles[name]
        print('S',name,'font',s.font.name,s.font.size.pt if s.font.size else None,'bold',s.font.bold,
              'east',s._element.xpath('./w:rPr/w:rFonts/@w:eastAsia'),
              'align',s.paragraph_format.alignment,'before',s.paragraph_format.space_before.pt if s.paragraph_format.space_before else None,
              'after',s.paragraph_format.space_after.pt if s.paragraph_format.space_after else None)
