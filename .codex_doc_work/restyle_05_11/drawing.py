from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageOps
import math,re,json,hashlib

ROOT=Path(r'E:\unitywork\XingYueYouChai')
WORK=Path(__file__).parent
SRC=Path(r'E:\写教材\1007样章')
OUT=WORK/'output'
CAP=ROOT/'.codex_doc_work/unity_capture'
BLUE='#247C9F'; LINE='#ADBDC6'; PALE='#E1F1F7'; INK='#293C46'; WHITE='#FFFFFF'
W=3000
manifest=[];font_log=[]
names={}
for ch in range(5,12):
    for p in (SRC/f'样章{ch:02d}-图').glob('*.png'):
        m=re.match(r'图(\d+)-(\d+)',p.name)
        if m:names[f'{int(m[1])}-{int(m[2])}']=p.name

def font(sz):return ImageFont.truetype(r'C:\Windows\Fonts\msyhbd.ttc',sz)
def canvas(h):
    im=Image.new('RGB',(W,h),WHITE)
    return im,ImageDraw.Draw(im)
def wrap(s,size,width):
    d=ImageDraw.Draw(Image.new('RGB',(1,1)))
    out=[]
    for para in str(s).split('\n'):
        line=''
        for token in re.findall(r'[a-zA-Z0-9_]+|\s+|.',para):
            if d.textlength(token,font=font(size))>width:
                parts=re.split(r'(?<=[a-z0-9])(?=[A-Z])',token)
                tokens=parts if len(parts)>1 and all(d.textlength(v,font=font(size))<=width for v in parts) else list(token)
            else:tokens=[token]
            for t in tokens:
                if line and d.textlength(line+t,font=font(size))>width:
                    out.append(line.strip());line=t.lstrip()
                else:line+=t
        out.append(line.strip())
    return out
def measure(s,size,width):return len(wrap(s,size,width))*round(size*1.40)
def identifier_size(s,size,width,minimum=48):
    tokens=re.findall(r'[a-zA-Z0-9_]+',str(s))
    while size>minimum and any(font(size).getlength(t)>width for t in tokens):size-=2
    return size
def text(d,r,s,size=62,color=INK,minsize=48):
    x0,y0,x1,y1=r;original=size
    size=identifier_size(s,size,x1-x0,minsize)
    while measure(s,size,x1-x0)>y1-y0 and size>minsize:size-=2
    ls=wrap(s,size,x1-x0);lh=round(size*1.4)
    assert len(ls)*lh<=y1-y0+1,(s,r,size,ls)
    y=(y0+y1-len(ls)*lh)/2
    for line in ls:
        assert d.textlength(line,font=font(size))<=x1-x0+1,(line,r,size)
        d.text(((x0+x1)/2,y),line,font=font(size),fill=color,anchor='mt');y+=lh
    font_log.append({'text':s,'size':size,'requested':original})
def frame(d,r,active=False):
    x0,y0,x1,y1=r
    assert 0<=x0<x1<=d._image.width and 0<=y0<y1<=d._image.height,('frame outside canvas',r,d._image.size)
    d.rounded_rectangle(r,32,fill=PALE if active else WHITE,outline=BLUE if active else LINE,width=5)
def card(d,r,title,body='',active=False,ts=70,bs=54):
    frame(d,r,active);x0,y0,x1,y1=r
    if isinstance(body,list):body='\n'.join(body)
    ts=identifier_size(title,ts,x1-x0-60)
    bs=identifier_size(body,bs,x1-x0-70)
    if not body:return text(d,(x0+28,y0+20,x1-28,y1-20),title,ts)
    while measure(title,ts,x1-x0-60)+measure(body,bs,x1-x0-70)+20>y1-y0-40:
        if bs>48:bs-=2
        elif ts>58:ts-=2
        else:raise ValueError(('card overflow',title,body,r))
    th=measure(title,ts,x1-x0-60);bh=measure(body,bs,x1-x0-70)
    top=(y0+y1-th-bh-20)/2
    text(d,(x0+30,top,x1-30,top+th),title,ts)
    text(d,(x0+35,top+th+20,x1-35,top+th+20+bh),body,bs)
def arrow(d,pts):
    d.line(pts,fill=BLUE,width=9,joint='curve')
    a,b=pts[-2:];ang=math.atan2(b[1]-a[1],b[0]-a[0]);n=34;sp=21
    base=(b[0]-n*math.cos(ang),b[1]-n*math.sin(ang))
    d.polygon([b,(base[0]+sp*math.sin(ang),base[1]-sp*math.cos(ang)),
                  (base[0]-sp*math.sin(ang),base[1]+sp*math.cos(ang))],fill=BLUE)
def note(d,h,s):
    if s:card(d,(100,h-210,2900,h-40),s,ts=56)
def photo(im,d,file,r,label='',crop=None):
    x0,y0,x1,y1=r
    if label:
        card(d,(x0,y0,x1,y0+120),label,active=True,ts=62)
        y0+=145
    a=Image.open(CAP/file).convert('RGB')
    if crop:a=a.crop(crop)
    a=ImageOps.fit(a,(int(x1-x0),int(y1-y0)),Image.Resampling.LANCZOS)
    im.paste(a,(int(x0),int(y0)))
    d.rounded_rectangle((x0,y0,x1,y1),12,outline=LINE,width=5)
def save(im,id):
    ch=int(id.split('-')[0]);folder=OUT/f'样章{ch:02d}-图';folder.mkdir(parents=True,exist_ok=True)
    p=folder/names[id];im.save(p,dpi=(300,300),optimize=True)
    manifest.append({'id':id,'name':p.name,'width':im.width,'height':im.height,'source':str(SRC/f'样章{ch:02d}-图'/p.name),'new':str(p)})
    print('Rendered',id,flush=True)

def flow(spec):
    a=spec['steps'];rows=math.ceil(len(a)/3);h=rows*420+300
    im,d=canvas(h);coords=[]
    for i,s in enumerate(a):
        row=i//3;col=i%3 if row%2==0 else 2-i%3
        x=100+col*975;y=70+row*420; r=(x,y,x+850,y+300)
        card(d,r,f'{i+1:02d} {s}',active=i in (0,len(a)-1),ts=72);coords.append(r)
    for p,q in zip(coords,coords[1:]):
        if p[1]==q[1]:
            arrow(d,[(p[2]+5 if q[0]>p[0] else p[0]-5,p[1]+150),
                     (q[0]-5 if q[0]>p[0] else q[2]+5,q[1]+150)])
        else:arrow(d,[(p[0]+425,p[3]+6),(q[0]+425,q[1]-6)])
    note(d,h,spec.get('footer',''));save(im,spec['id'])
def hub(spec):
    items=spec['items'];h=1640 if spec.get('footer') else 1500;im,d=canvas(h)
    for i,s in enumerate(items):
        x=90+(i%4)*735;y=60 if i<4 else 1050
        card(d,(x,y,x+615,y+300),s,ts=65)
        if i<4:arrow(d,[(x+307,y+306),(x+307,505)])
        else:arrow(d,[(x+307,y-6),(x+307,845)])
    card(d,(90,520,2910,830),spec['center'],spec.get('sub',''),True,ts=78)
    footer=spec.get('footer','')
    if spec['id']=='11-2':footer='LevelFlow 关卡流程为教学扩展，外围为已有组件与协作模块。'
    note(d,h,footer);save(im,spec['id'])
def loop(spec):
    im,d=canvas(1570);a=spec['steps'];n=len(a);pos=[]
    cx=1500;cy=700;rx=1040;ry=470
    for i in range(n):
        t=-math.pi/2+i*2*math.pi/n
        pos.append((cx+rx*math.cos(t),cy+ry*math.sin(t)))
    for i,(x,y) in enumerate(pos):
        qx,qy=pos[(i+1)%n];dx=qx-x;dy=qy-y
        t=max(abs(dx)/800,abs(dy)/200)
        sx=x+dx/(2*t);sy=y+dy/(2*t);ex=qx-dx/(2*t);ey=qy-dy/(2*t)
        arrow(d,[(sx,sy),(ex,ey)])
    for i,(x,y) in enumerate(pos):card(d,(x-400,y-100,x+400,y+100),a[i],active=i==0,ts=68)
    card(d,(1010,555,1990,845),spec.get('center','记录 → 验证 → 决定'),active=True,ts=70)
    note(d,1570,spec.get('footer',''));save(im,spec['id'])
def timeline(spec):
    im,d=canvas(1390);a=spec['steps'];n=len(a);xs=[310+i*2380/(n-1) for i in range(n)]
    arrow(d,[(110,620),(2900,620)])
    for i,(x,s) in enumerate(zip(xs,a)):
        y=140 if i%2==0 else 800
        d.line((x,620,x,y+280 if i%2==0 else y),fill=BLUE,width=6)
        d.ellipse((x-17,603,x+17,637),fill=BLUE)
        card(d,(x-220,y,x+220,y+280),s,active=i in (0,n-1),ts=65)
    note(d,1390,spec.get('footer',''));save(im,spec['id'])
def wireframe(spec):
    im,d=canvas(1520)
    card(d,(100,60,2900,350),spec.get('header','项目概览与目标'),active=True,ts=76)
    for i,s in enumerate(spec['items']):
        x=100+i*975 if i<3 else 100+(i-3)*1475
        y=410 if i<3 else 920;w=850 if i<3 else 1325
        card(d,(x,y,x+w,y+440),s,ts=74)
    save(im,spec['id'])
def kanban(spec):
    im,d=canvas(1550)
    for i,(a,b) in enumerate(zip(spec['steps'],spec['cards'])):
        x=90+i*570
        card(d,(x,60,x+540,270),a,active=True,ts=72)
        card(d,(x,330,x+540,850),b,'负责人／版本',ts=66,bs=52)
        card(d,(x,910,x+540,1430),'验收与依赖','证据／AI 标记',ts=65,bs=52)
    save(im,spec['id'])
def layers(spec):
    im,d=canvas(1490)
    for i,(a,b) in enumerate(spec['items']):
        y=60+i*355
        card(d,(100,y,740,y+270),a,active=True,ts=76)
        card(d,(870,y,2900,y+270),b,ts=70)
        arrow(d,[(750,y+135),(860,y+135)])
    save(im,spec['id'])
def tree(spec):
    im,d=canvas(1610)
    card(d,(100,50,1350,230),'Hierarchy',active=True,ts=74)
    card(d,(1650,50,2900,230),'Scene 视图对应',active=True,ts=74)
    for i,(a,b) in enumerate(spec['items']):
        y=300+i*310
        card(d,(100,y,1350,y+240),a,ts=68)
        card(d,(1650,y,2900,y+240),b,ts=68)
        arrow(d,[(1360,y+120),(1640,y+120)])
    save(im,spec['id'])
def level(spec):
    im,d=canvas(1520)
    platforms=[(150,1060,570),(830,930,600),(1560,760,600),(2390,1020,460)]
    # Background wind region and camera boundary, prior to paths and platforms.
    frame(d,(1500,230,2220,1070),True)
    text(d,(1540,255,2180,390),'风区／滑翔',68)
    d.rectangle((120,130,800,1160),outline=LINE,width=5)
    card(d,(160,160,760,330),'镜头可见范围',ts=60)
    for i,(x,y,w) in enumerate(platforms):
        d.rounded_rectangle((x,y,x+w,y+55),12,fill=LINE,outline=BLUE,width=5)
        text(d,(x-20,y+85,x+w+20,y+255),spec['items'][i],66)
    # Piecewise rising/falling jump arcs with points sampled from a parabola.
    for p,q in zip(platforms,platforms[1:]):
        x0=p[0]+p[2]*.6;y0=p[1]-15;x1=q[0]+q[2]*.4;y1=q[1]-15
        pts=[]
        for j in range(41):
            t=j/40;pts.append((x0+(x1-x0)*t,y0+(y1-y0)*t-420*4*t*(1-t)))
        arrow(d,pts)
    d.ellipse((1060,620,1140,700),fill=BLUE)
    text(d,(920,480,1280,600),'能量补给',56)
    note(d,1520,spec.get('footer',''));save(im,spec['id'])
def chart(spec):
    im,d=canvas(1470);x0=310;bottom=1110
    arrow(d,[(x0,bottom),(2870,bottom)]);arrow(d,[(x0,bottom),(x0,110)])
    text(d,(30,400,240,900),'操\n作\n压\n力',68)
    xs=[550,1050,1550,2050,2550];ys=[940,820,580,300,850]
    pts=list(zip(xs,ys));d.line(pts,fill=BLUE,width=12)
    for (x,y),s in zip(pts,spec['steps']):
        d.ellipse((x-20,y-20,x+20,y+20),fill=BLUE)
        text(d,(x-210,1140,x+210,1280),s,70)
    text(d,(600,1320,2600,1440),'关卡进程 →',64)
    save(im,spec['id'])
def event(spec):
    im,d=canvas(1460)
    card(d,(1100,100,1900,1280),spec['center'],'统一判定／防重复',True,ts=66,bs=56)
    for i,(a,b) in enumerate(zip(spec['inputs'],spec['outputs'])):
        y=100+i*440
        card(d,(80,y,920,y+300),a,ts=65)
        card(d,(2080,y,2920,y+300),b,ts=65)
        arrow(d,[(930,y+150),(1090,y+150)])
        arrow(d,[(1910,y+150),(2070,y+150)])
    save(im,spec['id'])

def finish():
    assert len(manifest)==44 and len({x['id'] for x in manifest})==44
    for item in manifest:
        item['original_sha256']=hashlib.sha256(Path(item['source']).read_bytes()).hexdigest()
        item['new_sha256']=hashlib.sha256(Path(item['new']).read_bytes()).hexdigest()
        with Image.open(item['new']) as check:
            assert check.width==3000 and all(abs(x-300)<1 for x in check.info['dpi'])
            check.verify()
    preserved=[]
    for id,name in names.items():
        if id not in {x['id'] for x in manifest}:
            ch=int(id.split('-')[0]);p=SRC/f'样章{ch:02d}-图'/name
            preserved.append({'id':id,'path':str(p),'sha256':hashlib.sha256(p.read_bytes()).hexdigest()})
    assert len(preserved)==8
    (WORK/'preserved.json').write_text(json.dumps(preserved,ensure_ascii=False,indent=2),encoding='utf-8')
    (WORK/'manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8')
    (WORK/'font_log.json').write_text(json.dumps(font_log,ensure_ascii=False,indent=2),encoding='utf-8')
    for ch in range(5,12):
        files=sorted((OUT/f'样章{ch:02d}-图').glob('*.png'),key=lambda p:int(re.match(r'图\d+-(\d+)',p.name)[1]))
        sh=Image.new('RGB',(1600,math.ceil(len(files)/4)*370),'#dddddd');sd=ImageDraw.Draw(sh)
        for j,p in enumerate(files):
            a=Image.open(p);a.thumbnail((390,325));x=j%4*400;y=j//4*370
            sd.text((x+10,y+4),re.match(r'图\d+-\d+',p.name)[0],font=font(22),fill=INK)
            sh.paste(a,(x+(400-a.width)//2,y+34+(325-a.height)//2))
        sh.save(WORK/f'new-{ch:02d}.jpg')
    print('Complete:',len(manifest),'figures. Minimum font:',min(t['size'] for t in font_log),flush=True)
