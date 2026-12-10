from pathlib import Path
from collections import Counter,defaultdict
from docx import Document
from docx.oxml.ns import qn

base=Path(r'E:\写教材\0831样章')
for name in ['样章03.docx','样章04.docx','样章05.docx','样章06.docx']:
    d=Document(base/name)
    print('\n###',name)
    counts=defaultdict(Counter)
    samples=defaultdict(lambda:defaultdict(list))
    def scan(p):
        for r in p.runs:
            if not r.text.strip():continue
            rp=r._element.rPr
            ea=rp.rFonts.get(qn('w:eastAsia')) if rp is not None and rp.rFonts is not None else None
            key=(r.font.name,ea,r.font.size.pt if r.font.size else None)
            counts[p.style.name][key]+=len(r.text)
            if len(samples[p.style.name][key])<2:samples[p.style.name][key].append(r.text[:35])
    for p in d.paragraphs:scan(p)
    for t in d.tables:
        for row in t.rows:
            for c in row.cells:
                for p in c.paragraphs:scan(p)
    for st in counts:
        print('STYLE',st)
        for key,n in counts[st].most_common(12):print(' ',n,key,samples[st][key])
