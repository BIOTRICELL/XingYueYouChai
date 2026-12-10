from pathlib import Path
from collections import Counter, defaultdict
from docx import Document
from docx.oxml.ns import qn
import re

base = Path(r'E:\写教材\0831样章')
for name in ['样章01.docx','样章03.docx','样章04.docx','样章05.docx','样章06.docx','样章07.docx']:
    doc = Document(base/name)
    print('\n###',name,'paragraphs',len(doc.paragraphs),'tables',len(doc.tables),'inline_shapes',len(doc.inline_shapes))
    counter=Counter()
    samples=defaultdict(list)
    for p in doc.paragraphs:
        if not p.text.strip(): continue
        key=p.style.name
        counter[key]+=1
        if len(samples[key])<2: samples[key].append(p.text[:45])
    print('styles:',counter)
    for key,n in counter.most_common(12):
        st=doc.styles[key]
        ft=st.font
        east=st._element.rPr.rFonts.get(qn('w:eastAsia')) if st._element.rPr is not None and st._element.rPr.rFonts is not None else None
        print('STYLE',key,'count',n,'font',ft.name,'eastAsia',east,'size',ft.size.pt if ft.size else None,'samples',samples[key])
    if name=='样章04.docx':
        for i,p in enumerate(doc.paragraphs):
            if re.search(r'图4-\d+|配图|插图',p.text): print('PFIG',i,p.style.name,p.text[:370])
        for i,t in enumerate(doc.tables):
            s=' | '.join(c.text.replace('\n',' / ')[:260] for row in t.rows for c in row.cells)
            if re.search(r'图4-\d+|配图|占位|插图',s): print('TFIG',i,s[:1100])
        for i,p in enumerate(doc.paragraphs[:55]):
            if p.text.strip():
                runs=[]
                for r in p.runs:
                    f=r.font
                    rp=r._element.rPr
                    east=rp.rFonts.get(qn('w:eastAsia')) if rp is not None and rp.rFonts is not None else None
                    runs.append((r.text[:30],f.name,east,f.size.pt if f.size else None))
                print('PFORMAT',i,p.style.name,p.text[:75],runs[:4])
