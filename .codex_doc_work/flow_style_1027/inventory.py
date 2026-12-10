from pathlib import Path
from zipfile import ZipFile
from lxml import etree as E
from PIL import Image,ImageDraw,ImageFont,ImageOps
import io,json,hashlib,re
BASE=Path(__file__).parent;ROOT=Path(r'E:\写教材\1013样章')
NS={'w':'http://schemas.openxmlformats.org/wordprocessingml/2006/main','a':'http://schemas.openxmlformats.org/drawingml/2006/main','r':'http://schemas.openxmlformats.org/officeDocument/2006/relationships','v':'urn:schemas-microsoft-com:vml'}
(BASE/'inventory').mkdir(parents=True,exist_ok=True)
out=[]
font=ImageFont.truetype(r'C:\Windows\Fonts\msyh.ttc',18)
for ch in range(1,12):
 folder=ROOT/f'样章{ch:02d}-图';files=[]
 for f in sorted(folder.glob('*')):
  if f.suffix.lower() not in ['.png','.jpg','.jpeg','.svg']:continue
  obj={'name':f.name,'path':str(f),'sha256':hashlib.sha256(f.read_bytes()).hexdigest()}
  if f.suffix.lower()!='.svg':
   im=Image.open(f).convert('RGB');obj['size']=im.size
   obj['pixels']=hashlib.sha256(im.tobytes()).hexdigest()
  files.append(obj)
 doc=ROOT/f'样章{ch:02d}.docx';media=[]
 with ZipFile(doc) as z:
  d=E.fromstring(z.read('word/document.xml'));rels=E.fromstring(z.read('word/_rels/document.xml.rels'))
  links={x.get('Id'):'word/'+x.get('Target').lstrip('/') for x in rels if x.get('Type','').endswith('/image')}
  ps=d.xpath('.//w:p',namespaces=NS)
  for i,p in enumerate(ps):
   for blip in p.xpath('.//a:blip|.//v:imagedata',namespaces=NS):
    rid=blip.get('{'+NS['r']+'}embed') or blip.get('{'+NS['r']+'}id');part=links.get(rid)
    if not part or part not in z.namelist():continue
    blob=z.read(part)
    try:
     im=Image.open(io.BytesIO(blob)).convert('RGB')
    except Exception:continue
    sha=hashlib.sha256(blob).hexdigest();pix=hashlib.sha256(im.tobytes()).hexdigest()
    matches=[f['name'] for f in files if f['sha256']==sha or f.get('pixels')==pix]
    nearby=[''.join(q.xpath('.//w:t/text()',namespaces=NS)).strip() for q in ps[max(0,i-1):i+4]]
    cap=next((t for t in nearby if re.match(r'^图\s*\d+[-－—]\d+',t)), '')
    imgpath=BASE/'inventory'/f'ch{ch:02d}-{len(media)+1:03d}.png';im.save(imgpath)
    media.append({'part':part,'rid':rid,'size':im.size,'sha256':sha,'pixels':pix,'matches':matches,'caption':cap,'preview':str(imgpath),'nearby':nearby})
  # Some diagrams are SVG-native media, list these separately.
  svg=[n for n in z.namelist() if n.startswith('word/media/') and n.endswith('.svg')]
 for offset in range(0,len(media),20):
  subset=media[offset:offset+20];sheet=Image.new('RGB',(1800,5*310),'#dce2e6');draw=ImageDraw.Draw(sheet)
  for i,m in enumerate(subset):
   im=Image.open(m['preview']);im.thumbnail((435,260));x=i%4*450;y=i//4*310
   sheet.paste(im,(x+(450-im.width)//2,y+40+(260-im.height)//2))
   draw.text((x+5,y+5),f"{ch}-{offset+i+1} "+(m['matches'][0] if m['matches'] else m['caption'])[:26],font=font,fill='black')
  sheet.save(BASE/'inventory'/f'contact-{ch:02d}-{offset:03d}.jpg',quality=88)
 out.append({'chapter':ch,'doc':str(doc),'doc_sha256':hashlib.sha256(doc.read_bytes()).hexdigest(),'files':files,'media':media,'svg':svg})
 print(ch,'files',len(files),'embedded',len(media),'matched',sum(bool(m['matches']) for m in media),'svg',len(svg),flush=True)
(BASE/'inventory.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),'utf-8')
