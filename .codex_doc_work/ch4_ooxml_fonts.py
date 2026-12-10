from pathlib import Path
from collections import Counter
from zipfile import ZipFile
from lxml import etree

p=Path(r'E:\写教材\0831样章\样章04.docx')
ns={'w':'http://schemas.openxmlformats.org/wordprocessingml/2006/main'}
with ZipFile(p) as z:
    for name in ['word/document.xml','word/styles.xml']:
        root=etree.fromstring(z.read(name))
        c=Counter()
        for rf in root.xpath('.//w:rFonts',namespaces=ns):
            c[tuple(sorted((etree.QName(k).localname,v) for k,v in rf.attrib.items()))]+=1
        print(name)
        for k,v in c.most_common(20):print(v,k)
