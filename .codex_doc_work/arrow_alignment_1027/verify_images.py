from pathlib import Path
from lxml import etree as E
from PIL import Image,ImageDraw,ImageFilter,ImageFont
import json,re,numpy as np
BASE=Path(__file__).parent
items=json.loads((BASE/'image_manifest.json').read_text('utf-8'))
report=[]
for m in items:
 if not m['changed']:continue
 old=Image.open(m['source']).convert('RGB');new=Image.open(m['png']).convert('RGB')
 assert old.size==new.size
 mask=Image.new('L',old.size);d=ImageDraw.Draw(mask)
 root=E.fromstring(Path(m['svg']).read_bytes())
 for e in root.iter():
  kind=E.QName(e).localname
  if kind in ['polyline','polygon'] and e.get('stroke')=='white' or kind=='polygon' and e.get('fill')=='white':
   pts=[tuple(map(float,x.split(','))) for x in e.get('points').split()]
   if kind=='polyline':d.line(pts,fill=255,width=int(float(e.get('stroke-width',13)))+6,joint='curve')
   else:d.polygon(pts,fill=255);d.line(pts+[pts[0]],fill=255,width=8)
  if kind=='path' and e.get('fill','').upper()=='#247C9F' and e.get('d','').strip().endswith('Z'):
   pts=[tuple(map(float,p)) for p in re.findall(r'(-?[\d.]+),(-?[\d.]+)',e.get('d'))]
   d.polygon(pts,fill=255);d.line(pts+[pts[0]],fill=255,width=10,joint='curve')
 # The old shaft may protrude a few pixels past the triangular tip.
 mask=mask.filter(ImageFilter.MaxFilter(11))
 diff=np.any(np.asarray(old)!=np.asarray(new),axis=2);outside=int(np.count_nonzero(diff & (np.asarray(mask)==0)))
 assert outside==0,(m['name'],'unexpected changes outside arrows',outside)
 report.append({'name':m['name'],'arrows':m['arrow_count'],'changed_pixels':int(diff.sum()),'outside_arrow_regions':outside})
(BASE/'image_qa.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),'utf-8')
print('Pixel preservation verified:',len(report),'images;',sum(m['arrows'] for m in report),'arrows; zero changed pixels outside arrow regions.')
# Enlarged horizontal, vertical and diagonal samples for visual inspection.
examples=[('3-1',next(m for m in items if m['name']=='图3-01.png'),(920,470,1120,560)),('4-1',next(m for m in items if m['name'].startswith('图4-1 ')),(880,180,1130,280)),('5-7',next(m for m in items if m['name'].startswith('图5-7')),(865,175,1100,265))]
font=ImageFont.truetype(r'C:\Windows\Fonts\msyh.ttc',26)
sheet=Image.new('RGB',(1600,3*330),'#eef1f4');d=ImageDraw.Draw(sheet)
for i,(fid,m,box) in enumerate(examples):
 for j,(label,p) in enumerate([('修改前',m['source']),('修正后',m['png'])]):
  im=Image.open(p).crop(box);im.thumbnail((760,265));im=im.resize((760,265),Image.Resampling.LANCZOS)
  x=j*800;y=i*330;d.text((x+20,y+5),fid+' '+label,font=font,fill='black');sheet.paste(im,(x+20,y+45))
sheet.save(BASE/'arrow-comparison.png')
