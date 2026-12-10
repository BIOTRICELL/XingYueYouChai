from docx import Document
from PIL import Image, ImageDraw
from pathlib import Path
from io import BytesIO
import re
for n in (2,3,4):
 d=Document(Path('E:/写教材/1027样章')/f'样章{n:02}.docx')
 entries=[]; pending=[]
 for e in d.element.body:
  for x in e.iter():
   if x.tag.split('}')[-1] in ('blip','imagedata'):
    for k,v in x.attrib.items():
     if v in d.part.related_parts:
      try: pending.append(Image.open(BytesIO(d.part.related_parts[v].blob)).convert('RGB'))
      except: pass
  captions=[''.join(p.xpath('.//w:t/text()')).strip() for p in ([e] if e.tag.endswith('}p') else e.xpath('.//w:p'))]
  for t in captions:
   m=re.match(r'图\s*\d+\s*[-－—]\s*\d+',t)
   if m and pending:
    entries.append((m[0],pending));pending=[]
 for s in range(0,len(entries),15):
  z=entries[s:s+15]; canvas=Image.new('RGB',(1200,220*((len(z)+2)//3)),'#eeeeee'); draw=ImageDraw.Draw(canvas)
  for i,(name,imgs) in enumerate(z):
   x=i%3*400;y=i//3*220
   draw.text((x+6,y+3),str(n)+'-'+name.split('-')[-1].strip(),fill='black')
   for j,im in enumerate(imgs):
    im.thumbnail((390//len(imgs),195));canvas.paste(im,(x+5+j*(390//len(imgs)),y+21))
  canvas.save(f'.codex_doc_work/review1027-img-{n}-{s}.jpg')
 print(n,[a for a,b in entries])
