import hashlib,json,re
from io import BytesIO
from pathlib import Path
from zipfile import ZipFile
from docx import Document
base=Path(__file__).resolve().parent
src=Path('E:/写教材/1027样章/样章04.docx')
old=src.read_bytes()
doc=Document(BytesIO(old))
matches=[p for p in doc.paragraphs if re.match(r'图\s*4\s*-\s*3\D',p.text.strip()) and '构图与视线引导' in p.text]
assert len(matches)==1
prev=matches[0]._p.getprevious()
while prev is not None and not prev.xpath('.//a:blip'):prev=prev.getprevious()
[blip]=prev.xpath('.//a:blip')
rid=blip.get('{http://schemas.openxmlformats.org/officeDocument/2006/relationships}embed')
assert sum(rid in node.attrib.values() for node in doc.element.iter())==1
part=doc.part.related_parts[rid]
assert part.content_type=='image/png'
name=str(part.partname).lstrip('/')
dest=base/src.name
img=(base/'figure.png').read_bytes()
with ZipFile(BytesIO(old)) as a, ZipFile(dest,'w') as b:
 for info in a.infolist():b.writestr(info,img if info.filename==name else a.read(info.filename))
with ZipFile(BytesIO(old)) as a, ZipFile(dest) as b:
 assert [n for n in a.namelist() if a.read(n)!=b.read(n)]==[name]
sha=lambda data:hashlib.sha256(data).hexdigest()
(base/'document_manifest.json').write_text(json.dumps([dict(chapter=4,source=str(src),new=str(dest),original=sha(old),sha256=sha(dest.read_bytes()))],ensure_ascii=False),'utf8')
