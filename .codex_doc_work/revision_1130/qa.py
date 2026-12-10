from pathlib import Path
from hashlib import sha256
from zipfile import ZipFile
from lxml import etree as E
from PIL import Image,ImageDraw
import json,re,pdfplumber
root=Path(__file__).resolve().parent
W='{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'
manifest=json.loads((root/'document_manifest.json').read_text('utf-8'))
report=[]
for d in manifest:
 n=d['chapter']
 path=Path(d['new'])
 assert sha256(Path(d['source']).read_bytes()).hexdigest()==d['original']
 assert sha256(path.read_bytes()).hexdigest()==d['sha256']
 with ZipFile(path) as z:
  doc=E.fromstring(z.read('word/document.xml'))
  paragraphs=list(doc.iter(W+'p'))
  strings=[''.join(x.text or '' for x in p.iter(W+'t') if next(x.iterancestors(W+'p')) is p).strip() for p in paragraphs]
  for kind in '图表':
   pattern=rf'{kind}\s*{n}\s*[-－—]\s*(\d+)'
   caps=[int(m[1]) for p,s in zip(paragraphs,strings) if (kind=='图' or next(p.iterancestors(W+'tbl'),None) is None) and (m:=re.match(pattern,s))]
   assert caps==list(range(1,len(caps)+1)),(n,kind,caps)
   assert all(int(x) in caps for s in strings for x in re.findall(pattern,s)),(n,kind)
  if n==1:
   settings=E.fromstring(z.read('word/settings.xml'))
   assert settings.find(W+'trackRevisions').get(W+'val')=='0'
   assert settings.find(W+'revisionView').get(W+'markup')=='0'
 render=root/'render'/f'ch{n:02}'
 pages=sorted(render.glob('page-*.png'))
 info=json.loads((render/'pages.json').read_text('utf-8-sig'))
 assert info['Hash']==d['sha256'] and len(pages)==info['Pages']
 sheet=Image.new('RGB',(1200,((len(pages)+7)//8)*213),'#d5dfe5')
 draw=ImageDraw.Draw(sheet)
 for i,p in enumerate(pages):
  screen=Image.open(p).convert('RGB')
  screen.thumbnail((145,193))
  x,y=i%8*150,i//8*213
  sheet.paste(screen,(x+(150-screen.width)//2,y+15))
  draw.text((x+5,y+1),p.stem,fill='black')
 sheet.save(root/'render'/f'ch{n:02}.jpg',quality=87)
 found={}
 with pdfplumber.open(render/'document.pdf') as pdf:
  assert len(pdf.pages)==len(pages)
  for i,page in enumerate(pdf.pages,1):
   body=[c for c in page.chars if c['top']<page.height-63]
   if len(body)<25 and not page.images: print('Sparse',n,i,len(body))
   extracted=page.extract_text() or ''
   for label in ('单关核心玩法','收集与按键互动','建立父子对象关系','失败冻结与菜单暂停','M2灰盒分两步','状态差异至少'):
    if label in extracted: found[label]=i
 print(n,len(pages),found)
 report.append({'chapter':n,'pages':len(pages),'sha256':d['sha256']})
(root/'qa.json').write_text(json.dumps(report,ensure_ascii=False),'utf8')


