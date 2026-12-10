from pathlib import Path
from lxml import etree as E
from PIL import ImageFont
from copy import deepcopy
import re,html,json,math,shutil
BASE=Path(__file__).parent;ROOT=Path(r'E:\写教材\1013样章');OUT=BASE/'images';OUT.mkdir(exist_ok=True)
BLUE='#247C9F';PALE='#E1F1F7';LINE='#ADBDC6';INK='#293C46';WHITE='#FFFFFF'
FONT=r'C:\Windows\Fonts\msyhbd.ttc'
def esc(t):return html.escape(str(t),quote=True)
def wrap(t,size,width):
 f=ImageFont.truetype(FONT,max(1,round(size)));lines=[]
 for para in str(t).split('\n'):
  line=''
  for token in re.findall(r'[A-Za-z0-9_]+|\s+|.',para):
   tokens=[token] if f.getlength(token)<=width else list(token)
   for v in tokens:
    if line and f.getlength(line+v)>width:lines.append(line.strip());line=v.lstrip()
    else:line+=v
  lines.append(line.strip())
 return lines
class SVG:
 def __init__(self,w,h):self.w=w;self.h=h;self.parts=[f'<rect width="{w}" height="{h}" fill="white"/>'];self.labels=[]
 def rect(self,r,active=False,stroke=None,fill=None,width=5,rad=32):
  x,y,x1,y1=r;self.parts.append(f'<rect x="{x}" y="{y}" width="{x1-x}" height="{y1-y}" rx="{min(rad,(y1-y)/5)}" fill="{fill or (PALE if active else WHITE)}" stroke="{stroke or (BLUE if active else LINE)}" stroke-width="{width}"/>')
 def text(self,r,t,size=70,minsize=36,color=INK):
  x,y,x1,y1=r;size=float(size)
  while size>minsize and len(wrap(t,size,x1-x))*(size*1.35)>y1-y:size-=1
  lines=wrap(t,size,x1-x);lh=size*1.35
  assert len(lines)*lh<=y1-y+3,(t,r,size,lines)
  yy=(y+y1-len(lines)*lh)/2+size*.93
  for line in lines:
   self.parts.append(f'<text x="{(x+x1)/2}" y="{yy}" text-anchor="middle" font-family="Microsoft YaHei" font-size="{size}" font-weight="700" fill="{color}">{esc(line)}</text>');yy+=lh
  self.labels.append({'text':t,'size':size,'rect':r})
 def card(self,r,t,active=False,size=70):self.rect(r,active);self.text((r[0]+26,r[1]+18,r[2]-26,r[3]-18),t,size)
 def line(self,pts,width=9,color=BLUE,arrow=False):
  self.parts.append(f'<polyline points="'+ ' '.join(f'{x},{y}' for x,y in pts)+f'" fill="none" stroke="{color}" stroke-width="{width}" stroke-linejoin="round"/>')
  if arrow:
   a,b=pts[-2:];angle=math.atan2(b[1]-a[1],b[0]-a[0]);n=34;spread=20
   c=(b[0]-n*math.cos(angle),b[1]-n*math.sin(angle))
   p=[b,(c[0]+spread*math.sin(angle),c[1]-spread*math.cos(angle)),(c[0]-spread*math.sin(angle),c[1]+spread*math.cos(angle))]
   self.parts.append('<polygon points="'+' '.join(f'{x},{y}' for x,y in p)+f'" fill="{color}"/>')
 def save(self,path):
  path.parent.mkdir(parents=True,exist_ok=True)
  path.write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.w}" height="{self.h}" viewBox="0 0 {self.w} {self.h}">'+''.join(self.parts)+'</svg>','utf-8')
  return self.labels

manifest=[];labels=[]
def stage(svg,ch,name,source=None):
 path=OUT/f'样章{ch:02d}-图'/name
 labels.extend([{'figure':name,**x} for x in svg.save(path.with_suffix('.svg'))])
 manifest.append({'chapter':ch,'name':name,'svg':str(path.with_suffix('.svg')),'png':str(path),'source':str(source or ROOT/f'样章{ch:02d}-图'/name),'mode':'redraw'})

def restyle_native(i):
 source=ROOT/'样章03-图'/f'图3-{i:02d}.svg';root=E.fromstring(source.read_bytes());vw,vh=map(float,root.get('viewBox').split()[2:]);scale=3833/vw
 s=SVG(3833,round(vh*scale));rects=[]
 for e in root.findall('{*}rect'):
  x=float(e.get('x',0));y=float(e.get('y',0));w=float(e.get('width'));h=float(e.get('height'))
  if w>=vw-1 and h>=vh-1:continue
  rects.append({'e':e,'r':(x,y,x+w,y+h),'texts':[]})
 for a in rects:
  x,y,x1,y1=a['r'];a['container']=any(b is not a and x<=b['r'][0] and y<=b['r'][1] and x1>=b['r'][2] and y1>=b['r'][3] for b in rects)
 other=[]
 for e in root.findall('{*}text'):
  x=float(e.get('x'));y=float(e.get('y'));t=''.join(e.itertext());fs=float(e.get('font-size',10.5))
  candidates=[a for a in rects if not a['container'] and a['r'][0]-1<=x<a['r'][2] and a['r'][1]<y<=a['r'][3]+1]
  if candidates:min(candidates,key=lambda a:(a['r'][2]-a['r'][0])*(a['r'][3]-a['r'][1]))['texts'].append((x,y,t,fs))
  else:other.append((x,y,t,fs))
 minx=min(a['r'][0] for a in rects if not a['container'])
 for a in rects:
  r=tuple(v*scale for v in a['r']);active=not a['container'] and a['r'][0]<=minx+3
  s.rect(r,active,width=5*3833/3000,rad=32*3833/3000)
 # Preserve every original connector and arrowhead as native geometry.
 for e in root:
  kind=E.QName(e).localname
  if kind in ['polyline','polygon']:
   points=[tuple(map(float,p.split(','))) for p in e.get('points').split()]
   points=[(x*scale,y*scale) for x,y in points]
   if kind=='polyline':s.line(points,width=9*3833/3000)
   else:s.parts.append('<polygon points="'+' '.join(f'{x},{y}' for x,y in points)+f'" fill="{BLUE}"/>')
  elif kind=='line':s.line([(float(e.get('x1'))*scale,float(e.get('y1'))*scale),(float(e.get('x2'))*scale,float(e.get('y2'))*scale)],width=9*3833/3000)
  elif kind in ['path','circle','ellipse']:
   q=deepcopy(e);q.set('stroke',BLUE);q.set('stroke-width',str(8/scale))
   if q.get('fill') not in ['none','white','#fff','#ffffff',None]:q.set('fill',PALE)
   q.set('transform',f'scale({scale}) '+q.get('transform',''));s.parts.append(E.tostring(q,encoding='unicode'))
 for a in rects:
  if not a['texts']:continue
  rows=[]
  for x,y,t,fs in sorted(a['texts'],key=lambda t:(t[1],t[0])):
   if rows and abs(rows[-1][0]-y)<1:rows[-1][1]+=t
   else:rows.append([y,t])
  t='\n'.join(v[1] for v in rows);r=tuple(v*scale for v in a['r'])
  nominal=min(90,max(50,sum(v[3] for v in a['texts'])/len(a['texts'])*scale))
  s.text((r[0]+22,r[1]+15,r[2]-22,r[3]-15),t,nominal,minsize=30)
 groups=[]
 for x,y,t,fs in sorted(other,key=lambda v:(v[1],v[0])):
  width=sum(fs*(.55 if ord(c)<128 else 1) for c in t)
  if groups and abs(groups[-1]['y']-y)<1.5 and abs(x-groups[-1]['end'])<fs*1.6:
   groups[-1]['text']+=t;groups[-1]['end']=x+width
  else:groups.append({'x':x,'end':x+width,'y':y,'text':t,'fs':fs})
 for group in groups:
  x,y,t,fs=group['x'],group['y'],group['text'],group['fs']
  # Unboxed column captions and annotations retain their native positions.
  size=fs*scale;nativewidth=sum(fs*(.55 if ord(c)<128 else 1) for c in t)
  center=(x+group['end'])/2*scale
  s.parts.append(f'<text x="{center}" y="{y*scale}" text-anchor="middle" font-family="Microsoft YaHei" font-size="{size}" font-weight="700" fill="{INK}">{esc(t)}</text>')
 stage(s,3,f'图3-{i:02d}.png',source.with_suffix('.png'))

for i in range(1,15):restyle_native(i)

# Chapter 01: rebuild the three legacy flowcharts as editable native SVGs.
s=SVG(3000,1130)
s.card((100,55,1430,230),'传统 AI',True,90);s.card((1570,55,2900,230),'生成式 AI',True,90)
left=['管理 NPC 移动模式','计算高效导航路线','处理动态角色行为','为玩家调整挑战']
right=['生成文本、图像和音频','自动化软件开发任务','生成测试用例和报告']
for x,values in [(100,left),(1570,right)]:
 for j,t in enumerate(values):
  y=295+j*170;s.card((x+150,y,x+1330,y+130),t,size=66)
  s.line([(x+50,230),(x+50,y+65),(x+140,y+65)],arrow=True)
s.card((100,1010,2900,1100),'两类 AI 在游戏开发的不同阶段承担不同任务',size=57)
stage(s,1,'图1-1 传统游戏AI与生成式AI作用关系示意.png')

s=SVG(3000,4170)
boxes=[(1000,80,1700,310),(1000,480,1700,710),(1000,880,1700,1110),(1300,1330,2860,1670),(1900,1900,2780,2130),(1900,2280,2780,2510),(1900,2660,2780,2890),(1900,3040,2780,3270),(1900,3420,2780,3650),(1900,3800,2780,4050)]
texts=['开始','需求分析','创意策划','核心玩法是否通过\n低保真原型验证？','原型设计','资源制作','脚本开发','交互调试','测试优化','打包发布']
for j,(r,t) in enumerate(zip(boxes,texts)):s.card(r,t,j in [0,3,9],size=110)
for a,b in [(0,1),(1,2)]:s.line([((boxes[a][0]+boxes[a][2])/2,boxes[a][3]+8),((boxes[b][0]+boxes[b][2])/2,boxes[b][1]-10)],arrow=True)
s.line([(1708,995),(2080,995),(2080,1320)],arrow=True)
s.card((90,1900,1430,2240),'调整关卡目标、\n角色能力或操作方式',size=100)
s.line([(1292,1500),(760,1500),(760,1890)],arrow=True);s.text((800,1510,1060,1640),'否',90)
s.line([(420,1890),(420,995),(990,995)],arrow=True)
s.line([(2340,1680),(2340,1890)],arrow=True);s.text((2390,1720,2620,1840),'是',90)
for a,b in zip(boxes[4:],boxes[5:]):s.line([((a[0]+a[2])/2,a[3]+8),((b[0]+b[2])/2,b[1]-10)],arrow=True)
stage(s,1,'图1-4 Unity游戏项目开发流程.png')

s=SVG(3000,858)
nodes=[((60,335,300,505),'开始',True),((400,335,760,505),'明确任务',False),((860,335,1270,505),'结构化提示',False),((1370,335,1730,505),'生成初稿',False),((1800,65,2280,255),'人工评审\n是否通过？',True),((2360,65,2690,255),'Unity\n验证',False),((2790,65,2990,255),'结束',True),((2390,620,2800,790),'继续迭代',False)]
for r,t,a in nodes:s.card(r,t,a,size=65)
for a,b in zip(nodes[:3],nodes[1:4]):s.line([(a[0][2]+7,420),(b[0][0]-8,420)],arrow=True)
s.line([(1550,325),(1550,160),(1790,160)],arrow=True)
s.line([(2290,160),(2350,160)],arrow=True);s.text((2295,80,2350,145),'是',42)
s.line([(2700,160),(2780,160)],arrow=True)
s.line([(2040,265),(2040,705),(2380,705)],arrow=True);s.text((2070,535,2190,615),'否',55)
s.line([(2380,755),(1550,755),(1550,515)],arrow=True)
stage(s,1,'图1-5 Unity与AI协同开发闭环.png')

# Existing matching figures are promoted from their original 3000px assets.
selection={4:[1,2,3,4,5,6,8,9,10,11,12,13,14],5:[1,2,3,4,6,7,8,9,10],6:[3],7:[5,6],8:[1,4],9:list(range(1,10)),10:list(range(1,11)),11:list(range(1,11))}
for ch,ids in selection.items():
 for f in (ROOT/f'样章{ch:02d}-图').glob('*.png'):
  m=re.match(r'图(\d+)-(\d+)',f.name)
  if m and int(m[2]) in ids:
   dest=OUT/f'样章{ch:02d}-图'/f.name;dest.parent.mkdir(exist_ok=True);shutil.copyfile(f,dest)
   manifest.append({'chapter':ch,'name':f.name,'png':str(dest),'source':str(f),'mode':'matching_master'})
(BASE/'image_manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),'utf-8')
(BASE/'labels.json').write_text(json.dumps(labels,ensure_ascii=False,indent=2),'utf-8')
print('Prepared',len(manifest),'figures;',sum(m['mode']=='redraw' for m in manifest),'native redraws')
