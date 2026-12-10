from pathlib import Path
from lxml import etree as E
from PIL import Image
import json,hashlib,re,base64,ast,types,sys,math
from geometry import outline,path,AUDIT
BASE=Path(__file__).parent;PROJECT=BASE.parent.parent;ROOT=Path(r'E:\写教材\1013样章')
OUT=BASE/'images';OUT.mkdir(parents=True,exist_ok=True);BG=BASE/'native_backgrounds';BG.mkdir(exist_ok=True)
prior=json.loads((BASE.parent/'flow_style_1027/image_manifest.json').read_text('utf-8'))
selected={tuple(map(int,re.match(r'图(\d+)-(\d+)',m['name']).groups())):m for m in prior}
extra=next((ROOT/'样章05-图').glob('图5-5*.png'))
selected[(5,5)]={'name':extra.name,'source':str(extra),'chapter':5}
records={};produced=[]
def uri(p):return 'data:image/png;base64,'+base64.b64encode(Path(p).read_bytes()).decode('ascii')
def record(d,pts):records.setdefault(id(d._image),[]).append([tuple(v) for v in pts])
def save_native(im,key):
 arrows=records.pop(id(im),[])
 ch,num=map(int,str(key).split('-'));m=selected.get((ch,num))
 if not m:return
 dest=OUT/f'样章{ch:02d}-图'/m['name'];dest.parent.mkdir(exist_ok=True)
 original=Path(m['source'])
 assert Image.open(original).size==im.size,(key,'layout dimensions changed')
 if not arrows:
  produced.append({'chapter':ch,'name':m['name'],'source':str(original),'png':str(original),'arrow_count':0,'changed':False});return
 bg=BG/f'{key}.png';im.save(bg)
 w,h=im.size;mask=[];new=[]
 for pts in arrows:
  a,b=pts[-2:];angle=math.atan2(b[1]-a[1],b[0]-a[0]);center=(b[0]-34*math.cos(angle),b[1]-34*math.sin(angle))
  wing=[b,(center[0]+21*math.sin(angle),center[1]-21*math.cos(angle)),(center[0]-21*math.sin(angle),center[1]+21*math.cos(angle))]
  mask.append('<polyline points="'+' '.join(f'{x},{y}' for x,y in pts)+'" fill="none" stroke="white" stroke-width="13" stroke-linejoin="round" stroke-linecap="square"/>')
  mask.append('<polygon points="'+' '.join(f'{x},{y}' for x,y in wing)+'" fill="white" stroke="white" stroke-width="3"/>')
  new.append(f'<path d="{path(outline(pts,9))}" fill="#247C9F"/>')
 svg=f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}"><defs><mask id="restore" maskUnits="userSpaceOnUse" x="0" y="0" width="{w}" height="{h}"><rect width="{w}" height="{h}" fill="black"/>'+''.join(mask)+f'</mask></defs><image width="{w}" height="{h}" href="{uri(original)}"/><image width="{w}" height="{h}" href="{uri(bg)}" mask="url(#restore)"/>'+''.join(new)+'</svg>'
 dest.with_suffix('.svg').write_text(svg,'utf-8')
 produced.append({'chapter':ch,'name':m['name'],'source':str(original),'png':str(dest),'svg':str(dest.with_suffix('.svg')),'arrow_count':len(arrows),'changed':True,'editable_source':False})
 print('Rebuilt native arrow layer',key,len(arrows),flush=True)

# Correct editable SVG diagrams directly. Text, cards and connector routes stay fixed.
for key,m in selected.items():
 ch,num=key
 if ch not in [1,3]:continue
 source=Path(m['source']).with_suffix('.svg') if ch==3 else Path(m['svg'])
 tree=E.fromstring(source.read_bytes());S='{http://www.w3.org/2000/svg}'
 lines=[e for e in tree if E.QName(e).localname in ['polyline','line']]
 count=0
 for head in list(tree):
  if E.QName(head).localname!='polygon' or head.get('fill','').upper()!='#247C9F':continue
  vs=[tuple(map(float,x.split(','))) for x in head.get('points').split()]
  if len(vs)!=3:continue
  tip=vs[0];candidates=[]
  for line in lines:
   if line.get('points'):pts=[tuple(map(float,x.split(','))) for x in line.get('points').split()]
   else:pts=[(float(line.get('x1')),float(line.get('y1'))),(float(line.get('x2')),float(line.get('y2')))]
   dist=math.dist(pts[-1],tip)
   if dist<.1:candidates.append((line,pts))
  assert len(candidates)==1,(key,tip,candidates)
  line,pts=candidates[0];width=float(line.get('stroke-width','9'))
  shape=E.Element(S+'path',d=path(outline(pts,width)),fill='#247C9F')
  tree.insert(min(tree.index(line),tree.index(head)),shape);tree.remove(line);tree.remove(head);lines.remove(line);count+=1
 dest=OUT/f'样章{ch:02d}-图'/m['name'];dest.parent.mkdir(exist_ok=True)
 dest.with_suffix('.svg').write_bytes(E.tostring(tree,encoding='UTF-8',xml_declaration=True))
 produced.append({'chapter':ch,'name':m['name'],'source':m['source'],'png':str(dest),'svg':str(dest.with_suffix('.svg')),'arrow_count':count,'changed':count>0,'editable_source':True})
 print('Corrected SVG',key,count,flush=True)

def patched_code(source,ch4=False):
 if ch4:source=source.split("(OUT.parent/'qa.json')")[0]
 source=source.replace("SRC=Path(r'E:\\写教材\\1007样章\\样章04-图')","SRC=Path(r'E:\\写教材\\1013样章\\样章04-图')")
 source=source.replace("SRC=Path(r'E:\\写教材\\1007样章')","SRC=Path(r'E:\\写教材\\1013样章')")
 module=ast.parse(source)
 for node in module.body:
  if isinstance(node,ast.FunctionDef) and node.name=='arrow':node.body=ast.parse('record(d,pts)').body
  if isinstance(node,ast.FunctionDef) and node.name=='save':
   node.body=ast.parse("save_native(im,'4-'+str(n))" if ch4 else 'save_native(im,id)').body
 return compile(ast.fix_missing_locations(module),'<native-figure-source>','exec')
# Run established illustration source code without its old arrow paint pass.
g=types.ModuleType('drawing');g.__file__=str(BASE/'drawing_runtime.py');g.record=record;g.save_native=save_native
exec(patched_code((BASE.parent/'restyle_05_11/drawing.py').read_text('utf-8')),g.__dict__)
sys.modules['drawing']=g
custom=types.ModuleType('custom');custom.__file__=str(BASE/'custom_runtime.py')
exec((BASE.parent/'restyle_05_11/custom.py').read_text('utf-8'),custom.__dict__)
for spec in json.loads((BASE.parent/'restyle_05_11/specs.json').read_text('utf-8')):getattr(g,spec['type'])(spec)
custom.render_custom()
ch4={'__file__':str(BASE/'ch4_runtime.py'),'record':record,'save_native':save_native}
exec(patched_code((BASE.parent/'ch4_restyle/redraw.py').read_text('utf-8'),True),ch4)
assert len(produced)==len(selected),(len(produced),set(selected)-{tuple(map(int,re.match(r'图(\d+)-(\d+)',m['name']).groups())) for m in produced})
(BASE/'image_manifest.json').write_text(json.dumps(produced,ensure_ascii=False,indent=2),'utf-8')
(BASE/'geometry_audit.json').write_text(json.dumps(AUDIT,ensure_ascii=False,indent=2),'utf-8')
print('Checked',len(produced),'figures;',len(AUDIT),'one-piece arrows; maximum center-axis error',max(a['axis_error'] for a in AUDIT))
