import re, json, hashlib
from pathlib import Path
from zipfile import ZipFile
from lxml import etree as E
from docx import Document
from io import BytesIO
from PIL import Image
base=Path(__file__).resolve().parent
root=Path('E:/写教材/1027样章')
w='{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'
r='{http://schemas.openxmlformats.org/officeDocument/2006/relationships}'
manifest=[]
for ch in (2,3,4):
 source=root/f'样章{ch:02}.docx'
 original=source.read_bytes()
 doc=Document(BytesIO(original))
 pattern=re.compile(rf'([图表])(\s*{ch}\s*[-－—]\s*)(\d+)')
 captions={'图':[], '表':[]}
 paragraphs=list(doc.element.body.iter(w+'p'))
 def nodes(p): return [n for n in p.iter(w+'t') if next(n.iterancestors(w+'p')) is p]
 def content(p):return ''.join(n.text or '' for n in nodes(p))
 for p in paragraphs:
  t=content(p).strip(); m=pattern.match(t)
  if m:captions[m[1]].append(int(m[3]))
 maps={kind:{old:i for i,old in enumerate(seq,1)} for kind,seq in captions.items()}
 assert all(len(seq)==len(set(seq)) for seq in captions.values()),captions
 parts={}
 for p in paragraphs:
  t=content(p)
  if ch==4 and t.startswith('图4-7') and '2D场景分层' in t:
   prev=p.getprevious()
   while prev is not None and not any(E.QName(x).localname in ('blip','imagedata') for x in prev.iter()):prev=prev.getprevious()
   pics=[x for x in prev.iter() if E.QName(x).localname in ('blip','imagedata')]
   assert len(pics)==1
   rid=pics[0].get(r+'embed') or pics[0].get(r+'id')
   target=doc.part.related_parts[rid]
   assert target.content_type=='image/png'
   assert sum(rid in x.attrib.values() for x in doc.element.iter())==1
   parts[str(target.partname).lstrip('/')]=(base/'layers.png').read_bytes()
  edits=[]
  for m in pattern.finditer(t):
   number=int(m[3])
   if ch==3 and number==9 and m[1]=='表' and '五节拍结构安排剧情' in t:number=8
   if ch==4 and number==7 and m[1]=='表' and '场景概念生成前' in t:number=6
   new=str(maps[m[1]][number])
   if new!=m[3]:edits.append((m.start(3),m.end(3),new))
  for start,end,repl in reversed(edits):
   pos=0
   for node in nodes(p):
    s=node.text or ''; nxt=pos+len(s)
    if pos<end and nxt>start:
     a=max(0,start-pos); b=min(len(s),end-pos)
     node.text=s[:a]+(repl if pos<=start<nxt else '')+s[b:]
    pos=nxt
 assert len(parts)==(ch==4)
 parts['word/document.xml']=E.tostring(doc.element,encoding='UTF-8',xml_declaration=True,standalone=True)
 dest=base/source.name
 with ZipFile(BytesIO(original)) as z,ZipFile(dest,'w') as out:
  for info in z.infolist():out.writestr(info,parts.get(info.filename,z.read(info.filename)))
 check=Document(dest)
 seq={'图':[],'表':[]}
 for p in check.element.body.iter(w+'p'):
  t=content(p).strip(); m=pattern.match(t)
  if m:seq[m[1]].append(int(m[3]))
  for m in pattern.finditer(t):assert int(m[3]) in maps[m[1]].values(),t
 assert all(s==list(range(1,len(s)+1)) for s in seq.values()),seq
 manifest.append({'chapter':ch,'source':str(source),'new':str(dest),'sha256':hashlib.sha256(dest.read_bytes()).hexdigest(),'original':hashlib.sha256(original).hexdigest()})
 print(ch,{k:len(v) for k,v in seq.items()},'image parts',len(parts)-1)
(base/'document_manifest.json').write_text(json.dumps(manifest,ensure_ascii=False),'utf8')
