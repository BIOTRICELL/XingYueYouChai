from pathlib import Path
from zipfile import ZipFile
from PIL import Image
import json, hashlib, re

BASE=Path(__file__).parent
OUT=BASE/'documents'; OUT.mkdir(exist_ok=True)
read=lambda n: json.loads((BASE/n).read_text('utf-8'))
images=read('image_manifest.json'); inventory=read('inventory.json')
sha=lambda b: hashlib.sha256(b).hexdigest()
def fid(s):
 m=re.match(r'^图\s*(\d+)\s*[-－—]\s*(\d+)',s)
 return (int(m[1]),int(m[2])) if m else None
docs=[]
for item in inventory:
 selected=[m for m in images if m['chapter']==item['chapter'] and m['changed']]
 if not selected: continue
 source=Path(item['doc']); assert sha(source.read_bytes())==item['doc_sha256']
 replacements={}; figures=[]
 for img in selected:
  key=fid(img['name'])
  matches=[m for m in item['media'] if fid(m['caption'])==key or any(fid(n)==key for n in m['matches'])]
  assert len(matches)==1,(key,matches)
  media=matches[0]; png=Path(img['png']); im=Image.open(png)
  assert im.size==Image.open(img['source']).size and im.width>=3000
  replacements[media['part']]=png.read_bytes()
  figures.append({'figure':f'{key[0]}-{key[1]}','part':media['part'],'png':str(png),'caption':media['caption']})
 target=OUT/source.name
 with ZipFile(source) as old, ZipFile(target,'w') as new:
  for info in old.infolist(): new.writestr(info,replacements.get(info.filename,old.read(info.filename)))
 with ZipFile(source) as old, ZipFile(target) as new:
  changed=[n for n in old.namelist() if old.read(n)!=new.read(n)]
  assert set(changed)==set(replacements)
  assert old.namelist()==new.namelist()
  for n in old.namelist():
   if n not in replacements: assert old.read(n)==new.read(n)
 docs.append({'chapter':item['chapter'],'source':str(source),'new':str(target),'original_sha256':item['doc_sha256'],'sha256':sha(target.read_bytes()),'figures':figures,'changed_parts':changed,'changed':True})
 print('Patched',item['chapter'],len(figures),'figures; all non-image parts byte-identical')
assert len(docs)==10 and sum(len(d['figures']) for d in docs)==60
(BASE/'document_manifest.json').write_text(json.dumps(docs,ensure_ascii=False,indent=2),'utf-8')
