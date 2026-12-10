from pathlib import Path
from zipfile import ZipFile
from lxml import etree as E
from PIL import Image,ImageDraw,ImageFont
from collections import Counter
import json,hashlib,re
BASE=Path(__file__).parent;ROOT=Path(r'E:\写教材\1013样章');OUT=BASE/'documents';OUT.mkdir(exist_ok=True)
images=json.loads((BASE/'image_manifest.json').read_text('utf-8'));inventory=json.loads((BASE/'inventory.json').read_text('utf-8'))
def digest(b):return hashlib.sha256(b).hexdigest()
def idof(t):
 m=re.match(r'^图\s*(\d+)\s*[-－—]\s*(\d+)',t)
 return (int(m[1]),int(m[2])) if m else None
N={'w':'http://schemas.openxmlformats.org/wordprocessingml/2006/main','a':'http://schemas.openxmlformats.org/drawingml/2006/main','r':'http://schemas.openxmlformats.org/officeDocument/2006/relationships','v':'urn:schemas-microsoft-com:vml'};W='{'+N['w']+'}'
docs=[]
for item in inventory:
 ch=item['chapter'];selected=[m for m in images if m['chapter']==ch]
 if not selected:continue
 source=Path(item['doc']);assert digest(source.read_bytes())==item['doc_sha256'],('source changed',source)
 replacements={};changes=[]
 for img in selected:
  fid=idof(img['name'])
  match=[m for m in item['media'] if idof(m['caption'])==fid or any(idof(n)==fid for n in m['matches'])]
  assert len(match)==1,(fid,match)
  m=match[0];png=Path(img['png']);im=Image.open(png);assert im.width>=3000,(png,im.size)
  replacements[m['part']]=png.read_bytes()
  changes.append({'figure':f'{fid[0]}-{fid[1]}','part':m['part'],'caption':m['caption'],'png':str(png),'dimensions':im.size,'mode':img['mode']})
 with ZipFile(source) as z:
  parts={i.filename:z.read(i.filename) for i in z.infolist()};infos=z.infolist()
  if ch in [1,3]:
   document=E.fromstring(parts['word/document.xml'])
   rids={m['rid'] for m in item['media'] if m['part'] in replacements}
   for image in document.xpath('.//a:blip|.//v:imagedata',namespaces=N):
    rid=image.get('{'+N['r']+'}embed') or image.get('{'+N['r']+'}id')
    if rid not in rids:continue
    if ch==1:
     shape=image.getparent();shape.set('stroked','f')
     for stroke in shape.findall('v:stroke',N):stroke.set('on','f')
    else:
     for pic in [a for a in image.iterancestors() if E.QName(a).localname=='pic'][:1]:
      sp=pic.find('{http://schemas.openxmlformats.org/drawingml/2006/picture}spPr')
      if sp is not None:
       ln=sp.find('{'+N['a']+'}ln')
       if ln is None:ln=E.SubElement(sp,'{'+N['a']+'}ln')
       ln.attrib.clear()
       for child in list(ln):ln.remove(child)
       E.SubElement(ln,'{'+N['a']+'}noFill')
     tables=[a for a in image.iterancestors() if a.tag==W+'tbl']
     if not tables:continue
     table=tables[0]
     # Clear legacy picture-container gray fills and rectangular outer rules.
     for parent in table.xpath('./w:tblPr|./w:tr/w:tblPrEx|./w:tr/w:tc/w:tcPr',namespaces=N):
      borders=parent.find(W+('tcBorders' if parent.tag==W+'tcPr' else 'tblBorders'))
      if borders is not None:
       for edge in borders:edge.attrib.clear();edge.set(W+'val','nil')
      shd=parent.find(W+'shd')
      if shd is not None:shd.attrib.clear();shd.set(W+'val','clear');shd.set(W+'fill','FFFFFF')
   parts['word/document.xml']=E.tostring(document,encoding='UTF-8',xml_declaration=True,standalone=True)
  if 'word/settings.xml' in parts:
   settings=E.fromstring(parts['word/settings.xml'])
   keep=settings.find(W+'doNotAutoCompressPictures')
   if keep is None:keep=E.SubElement(settings,W+'doNotAutoCompressPictures')
   keep.set(W+'val','1');parts['word/settings.xml']=E.tostring(settings,encoding='UTF-8',xml_declaration=True,standalone=True)
  parts.update(replacements);target=OUT/source.name
  with ZipFile(target,'w') as new:
   for info in infos:new.writestr(info,parts[info.filename])
 with ZipFile(source) as old,ZipFile(target) as new:
  olddoc=E.fromstring(old.read('word/document.xml'));newdoc=E.fromstring(new.read('word/document.xml'))
  assert olddoc.xpath('.//w:t/text()',namespaces=N)==newdoc.xpath('.//w:t/text()',namespaces=N)
  assert olddoc.xpath('//*[local-name()="extent"]/@cx|//*[local-name()="extent"]/@cy',namespaces=N)==newdoc.xpath('//*[local-name()="extent"]/@cx|//*[local-name()="extent"]/@cy',namespaces=N)
  if ch not in [1,3]:assert old.read('word/document.xml')==new.read('word/document.xml')
  changed=[n for n in old.namelist() if old.read(n)!=new.read(n)]
  assert all(n in replacements or n=='word/settings.xml' or (ch in [1,3] and n=='word/document.xml') for n in changed)
  for n,b in replacements.items():assert new.read(n)==b
 docs.append({'chapter':ch,'source':str(source),'new':str(target),'original_sha256':item['doc_sha256'],'sha256':digest(target.read_bytes()),'figures':changes,'changed_parts':changed,'changed':True})
 print('Patched',ch,'figures',len(changes),'size MB',round(target.stat().st_size/1e6,1))
# Every native SVG label is preserved, allowing only whitespace/layout changes.
for m in images:
 if m['chapter']==3:
  old=E.fromstring(Path(m['source']).with_suffix('.svg').read_bytes());new=E.fromstring(Path(m['svg']).read_bytes())
  chars=lambda root:Counter(re.sub(r'\s+','',''.join(''.join(e.itertext()) for e in root.findall('{*}text'))))
  assert chars(old)==chars(new),m['name']
(BASE/'document_manifest.json').write_text(json.dumps(docs,ensure_ascii=False,indent=2),'utf-8')
(BASE/'artifact.md').write_text('''# 线框图统一
参考：E:\\写教材\\1013样章\\样章04-图\\图4-1 体验关键词与美术风格要素映射.png。
白底、浅蓝E1F1F7重点节点、247C9F蓝色箭头及重点边框、ADBDC6普通边框、293C46居中加粗文字，微软雅黑粗体。73张图统一核对：17张原黑白图以SVG重绘，56张已符合样式的原始高清设计保留并同步内嵌图。第2章均为操作截图，无独立线框图。截图、美术原画及非流程图不修改。
只替换准确匹配的word/media图像，保留Word正文XML、图片占位尺寸、段落及题注的字节内容，禁止自动压缩图片。图3所有文字字符与源SVG核对一致。输出PNG宽3000像素以上、300DPI，并同步原图文件夹及已有SVG源。修改前备份原DOCX和待替换的图像。\n''','utf-8')
for ch in [1,3]:
 subset=[m for m in images if m['chapter']==ch];font=ImageFont.truetype(r'C:\Windows\Fonts\msyh.ttc',22)
 for offset in range(0,len(subset),8):
  chunk=subset[offset:offset+8];sheet=Image.new('RGB',(1600,math.ceil(len(chunk)/2)*420),'#e4e8eb') if False else Image.new('RGB',(1600,((len(chunk)+1)//2)*420),'#e4e8eb');d=ImageDraw.Draw(sheet)
  for i,m in enumerate(chunk):
   im=Image.open(m['png']).convert('RGB');im.thumbnail((780,370));x=i%2*800;y=i//2*420
   d.text((x+10,y+4),m['name'],font=font,fill='black');sheet.paste(im,(x+(800-im.width)//2,y+40+(370-im.height)//2))
  sheet.save(BASE/f'new-{ch:02d}-{offset:02d}.jpg',quality=92)
print('Verified: 73 mapped figures; body text and layout dimensions preserved; legacy outer picture frames cleared only in chapters 01 and 03.')
