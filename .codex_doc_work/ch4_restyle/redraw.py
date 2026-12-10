from pathlib import Path
import math, json
from PIL import Image, ImageDraw, ImageFont, ImageOps
import numpy as np

ROOT=Path(r'E:\unitywork\XingYueYouChai')
SRC=Path(r'E:\写教材\1007样章\样章04-图')
OUT=Path(__file__).parent/'output'
OUT.mkdir(exist_ok=True)
ART=ROOT/'Assets/Art'
W=3000
BLUE='#247C9F'; LINE='#ADBDC6'; PALE='#E1F1F7'; INK='#293C46'; WHITE='#FFFFFF'
FONT=r'C:\Windows\Fonts\msyhbd.ttc'
names={int(p.name.split(' ')[0].split('-')[1]):p.name for p in SRC.glob('图4-*.png')}
checks=[]

def font(s): return ImageFont.truetype(FONT,s)
def canvas(h):
    im=Image.new('RGB',(W,h),WHITE)
    return im,ImageDraw.Draw(im)
def lines(text,size,width):
    d=ImageDraw.Draw(Image.new('RGB',(1,1)))
    out=[]
    for para in text.split('\n'):
        row=''
        for ch in para:
            if row and d.textlength(row+ch,font=font(size))>width:
                out.append(row);row=ch
            else: row+=ch
        out.append(row)
    return out
def text(d,r,s,size=62,color=INK):
    x0,y0,x1,y1=r
    ls=lines(s,size,x1-x0)
    lh=round(size*1.42)
    height=len(ls)*lh
    assert height <= y1-y0+12,(s,size,r,ls)
    y=(y0+y1-height)/2
    for row in ls:
        d.text(((x0+x1)/2,y),row,font=font(size),fill=color,anchor='mt')
        y+=lh
def frame(d,r,active=False):
    d.rounded_rectangle(r, radius=32, fill=PALE if active else WHITE,
                        outline=BLUE if active else LINE,width=5)
def card(d,r,title,body='',active=False,ts=70,bs=55):
    frame(d,r,active)
    x0,y0,x1,y1=r
    if body:
        th=len(lines(title,ts,x1-x0-60))*round(ts*1.42)
        bh=len(lines(body,bs,x1-x0-80))*round(bs*1.42)
        total=th+bh+16
        assert total <= y1-y0-30,(title,body,total,r)
        top=(y0+y1-total)/2
        text(d,(x0+30,top,x1-30,top+th),title,ts)
        text(d,(x0+40,top+th+16,x1-40,top+total),body,bs)
    else:text(d,(x0+30,y0+20,x1-30,y1-20),title,ts)
def arrow(d,pts):
    d.line(pts,fill=BLUE,width=9,joint='curve')
    a,b=pts[-2:]; dx=b[0]-a[0];dy=b[1]-a[1];ang=math.atan2(dy,dx)
    n=34; spread=21
    base=(b[0]-n*math.cos(ang),b[1]-n*math.sin(ang))
    d.polygon([b,(base[0]+spread*math.sin(ang),base[1]-spread*math.cos(ang)),
                  (base[0]-spread*math.sin(ang),base[1]+spread*math.cos(ang))],fill=BLUE)
def save(im,n):
    im.save(OUT/names[n],dpi=(300,300),optimize=True)
    checks.append({'figure':n,'width':im.width,'height':im.height,'dpi':300})
def asset(path,cols,rows,c,r):
    a=Image.open(path).convert('RGBA'); cw=a.width/cols;ch=a.height/rows
    a=a.crop((round(c*cw),round(r*ch),round((c+1)*cw),round((r+1)*ch)))
    # Isolate the main sprite when neighboring atlas cells bleed into this cell.
    mask=np.asarray(a.getchannel('A'))>24
    seen=np.zeros_like(mask); best=0;b=a.getbbox()
    for sy,sx in np.argwhere(mask):
        sy=int(sy);sx=int(sx)
        if seen[sy,sx]:continue
        stack=[(sx,sy)];seen[sy,sx]=True;count=0
        lo_x=hi_x=sx;lo_y=hi_y=sy
        while stack:
            px,py=stack.pop();count+=1
            lo_x=min(lo_x,px);hi_x=max(hi_x,px);lo_y=min(lo_y,py);hi_y=max(hi_y,py)
            for nx,ny in ((px-1,py),(px+1,py),(px,py-1),(px,py+1)):
                if 0<=nx<a.width and 0<=ny<a.height and mask[ny,nx] and not seen[ny,nx]:
                    seen[ny,nx]=True;stack.append((nx,ny))
        if count>best:
            best=count;b=(max(0,lo_x-4),max(0,lo_y-4),min(a.width,hi_x+5),min(a.height,hi_y+5))
    return a.crop(b) if b else a
def paste(im,a,r):
    x0,y0,x1,y1=r
    a=ImageOps.contain(a,(int(x1-x0),int(y1-y0)),Image.Resampling.LANCZOS)
    xy=(int((x0+x1-a.width)/2),int((y0+y1-a.height)/2))
    im.paste(a,xy,a if a.mode=='RGBA' else None)
LUMI=ART/'Characters/Lumi/Sprites/CHR_Lumi_Master_SpriteSheet.png'
SHARD=ART/'Interactable/Energy Shard/PRP_EnergyShard_SpriteSheet.png'
MAIL=ART/'Interactable/Mail/PRP_Mailbox_SpriteSheet.png'
HAZARD=ART/'Interactable/Hazard/PRP_Hazards_SpriteSheet.png'
ATLAS=ART/'UI/Icons/UI_Gameplay_IconAtlas.png'
SCENE=Image.open(SRC/names[7]).convert('RGB')

def flow(n,steps,note):
    rows=math.ceil(len(steps)/3)
    h=rows*460+300
    im,d=canvas(h)
    pos=[]
    for i,(title,body) in enumerate(steps):
        row=i//3; col=i%3 if row%2==0 else 2-i%3
        x=110+col*970;y=80+row*460
        r=(x,y,x+840,y+340);pos.append(r)
        card(d,r,title,body,i in (0,len(steps)-1))
    for a,b in zip(pos,pos[1:]):
        if a[1]==b[1]:
            if b[0]>a[0]:arrow(d,[(a[2]+5,a[1]+170),(b[0]-5,b[1]+170)])
            else:arrow(d,[(a[0]-5,a[1]+170),(b[2]+5,b[1]+170)])
        else:arrow(d,[((a[0]+a[2])/2,a[3]+5),((b[0]+b[2])/2,b[1]-5)])
    card(d,(110,h-250,2890,h-30),note,ts=58)
    save(im,n)

def fig1():
    im,d=canvas(1580)
    data=[('轻快','动作清楚、视觉负担低','形状语言','圆润角色、稳定平台','识别角色与落点'),
          ('专注','落点与危险优先可见','线条与细节','主角清晰、背景简洁','减少移动中的干扰'),
          ('温暖','环境柔和、反馈友好','色彩与明度','暖金交互、危险高反差','分辨目标与风险'),
          ('愿意再试','失败原因与路线明确','光影与动画','柔和光照、清楚前摇','预判动作并复盘')]
    for i,(a,b,c,e,f) in enumerate(data):
        y=70+i*380
        card(d,(100,y,890,y+330),a,b,True)
        card(d,(1105,y,1895,y+330),c,e)
        card(d,(2110,y,2900,y+330),f,ts=65)
        arrow(d,[(900,y+165),(1095,y+165)])
        arrow(d,[(1905,y+165),(2100,y+165)])
    save(im,1)
def fig2():
    im,d=canvas(1730)
    data=[('01 体验目标','轻快 · 专注 · 温暖 · 愿意再试'),('02 全局规则','形状 · 线条 · 明度 · 材质细节'),
          ('03 类别规则','角色轮廓 · 平台结构 · 道具功能色'),('04 单项资产规格','尺寸 · 透明边距 · 帧数 · 命名')]
    for i,(a,b) in enumerate(data):
        w=2700-i*300;x=(W-w)/2;y=60+i*370
        card(d,(x,y,x+w,y+270),a,b,i in (0,3),ts=76,bs=65)
        if i<3:arrow(d,[(1500,y+278),(1500,y+355)])
    card(d,(720,1540,2280,1680),'各层均需人工审核',ts=64)
    save(im,2)
def fig3():
    im,d=canvas(1670)
    xs=[90,440,800,1500,2320,2910]
    headers=['对象','功能色','明度与饱和度','形状辅助线索','画面占比']
    for j,s in enumerate(headers):card(d,(xs[j],60,xs[j+1]-12,200),s,active=True,ts=59)
    data=[('背景','#8EA9D6','低对比 · 中低饱和','大轮廓、弱纹理','最大'),
          ('平台','#7B9D53','中明度 · 中饱和','连续草边、明确顶面','操作边界'),
          ('角色','#33365C','深轮廓 · 局部高光','帽檐、斗篷、邮袋','小而突出'),
          ('交互物','#E6A43E','高明度 · 暖色强调','信封、晶体、灯光','少量关键点'),
          ('危险','#7249A0','暗底 · 高反差亮部','尖刺、喷流、警示形','局部警示'),
          ('完成反馈','#FFD35B','高明度 · 短时闪光','星芒、扩散、勾号','瞬时呈现')]
    for i,row in enumerate(data):
        y=220+i*185
        for j in range(5):
            frame(d,(xs[j],y,xs[j+1]-12,y+168))
            if j==1:
                d.rounded_rectangle((xs[j]+85,y+35,xs[j+1]-97,y+133),18,fill=row[j],outline=LINE,width=3)
            else:text(d,(xs[j]+15,y+15,xs[j+1]-27,y+153),row[j],55)
    text(d,(90,1370,550,1470),'灰度检查',62)
    for i,c in enumerate(['#EEF1F5','#CDD5DF','#A9B5C1','#7C8A99','#4C5D6E','#25364C']):
        d.rectangle((590+i*380,1380,970+i*380,1460),fill=c)
    text(d,(90,1510,2910,1625),'缩小至实际显示尺寸，仍能凭轮廓识别角色、落点、危险和目标。',55)
    save(im,3)
def fig4():
    im,d=canvas(1900)
    r=(100,280,2900,1790); paste(im,SCENE,r)
    d=ImageDraw.Draw(im)
    for rr,title in [((150,60,890,220),'01 角色起点'),((1130,60,1870,220),'02 主要落点'),((2110,60,2850,220),'03 邮箱目标')]:
        card(d,rr,title,active=True,ts=68)
    arrow(d,[(890,140),(1120,140)]);arrow(d,[(1870,140),(2100,140)])
    # Scene is contained without cropping: exact coordinates map from the source.
    scale=min(2800/SCENE.width,1510/SCENE.height)
    ox=1500-SCENE.width*scale/2;oy=1035-SCENE.height*scale/2
    def p(x,y):return (ox+x*scale,oy+y*scale)
    for st,end in [((520,225),p(530,340)),((1500,225),p(720,420)),((2480,225),p(895,325))]:
        arrow(d,[st,(st[0],end[1]-80),end])
    card(d,(120,1730,2880,1870),'平台边缘与目标物应保持清楚轮廓，前方留出行动空间。',ts=58)
    save(im,4)
def fig6():
    im,d=canvas(1800)
    for i,label in enumerate(['正面设定位','工程侧面帧','背面设定位']):
        x=100+i*970
        frame(d,(x,70,x+860,700),i==1)
        text(d,(x+20,90,x+840,200),label,70)
        if i==1:paste(im,asset(LUMI,8,6,0,0),(x+180,230,x+680,580))
        else:
            cx=x+430
            d.ellipse((cx-90,270,cx+90,410),outline=LINE,width=6)
            d.ellipse((cx-145,260,cx+145,325),outline=LINE,width=6)
            d.polygon([(cx-90,430),(cx+90,430),(cx+145,575),(cx-145,575)],outline=LINE,width=6)
            d.line((cx,245,cx,590),fill=LINE,width=4)
        text(d,(x+15,600,x+845,685),'现有动作资源' if i==1 else '待补充的设定视图',52)
    text(d,(100,760,2900,890),'六个动作关键帧（工程资源）',70)
    for i,(name,row,col) in enumerate([('待机',0,0),('奔跑',1,2),('起跳',2,2),('下落',3,1),('滑翔',4,2),('投递',5,4)]):
        x=90+i*485
        frame(d,(x,920,x+450,1580))
        paste(im,asset(LUMI,8,6,col,row),(x+20,950,x+430,1440))
        text(d,(x+15,1455,x+435,1560),name,66)
    text(d,(100,1640,2900,1770),'统一角色高度、帽檐、斗篷与邮袋位置；正背面设定位不代表已完成资源。',54)
    save(im,6)
def fig7():
    im,d=canvas(1900)
    paste(im,SCENE,(100,60,2180,1780))
    d=ImageDraw.Draw(im)
    # Side legend points to visible regions instead of inventing unavailable layers.
    labels=[('背景层','云海、远山与建筑',(2330,180,2900,510),(1540,410)),
            ('可玩层','角色、平台与邮箱',(2330,720,2900,1050),(1650,930)),
            ('装饰细节','草边、藤蔓与石纹',(2330,1260,2900,1590),(1720,1140))]
    for a,b,r,target in labels:
        card(d,r,a,b,True,ts=70,bs=56)
        arrow(d,[(r[0]-10,(r[1]+r[3])/2),(2240,(r[1]+r[3])/2),target])
    text(d,(100,1770,2900,1890),'背景降低对比，可玩对象保持清晰；装饰细节服从落点与交互目标。',56)
    save(im,7)
def fig8():
    im,d=canvas(1740)
    xs=[90,570,1360,2150,2910]
    for j,s in enumerate(['功能族','初始／未激活','触发／激活','完成／收束']):
        card(d,(xs[j],60,xs[j+1]-20,220),s,active=True,ts=64)
    data=[('能量晶体',SHARD,4,2,[(0,0),(2,0),(2,1)],['可收集','亮度增强','收集特效']),
          ('邮箱',MAIL,4,3,[(0,0),(2,0),(3,1)],['关闭','投递中','投递完成']),
          ('危险装置',HAZARD,6,3,[(0,0),(3,0),(5,0)],['默认','激活','收束'])]
    for i,(label,path,cols,rows,states,labs) in enumerate(data):
        y=250+i*440
        card(d,(90,y,550,y+410),label,ts=66)
        for j,((c,r),lab) in enumerate(zip(states,labs)):
            x=xs[j+1]
            frame(d,(x,y,x+740,y+410))
            paste(im,asset(path,cols,rows,c,r),(x+40,y+20,x+700,y+285))
            text(d,(x+20,y+300,x+720,y+395),lab,59)
            if j<2:arrow(d,[(x+744,y+205),(x+780,y+205)])
    text(d,(90,1600,2910,1720),'状态变化同时依靠轮廓、明暗与动作表达，不能仅靠颜色区分。',56)
    save(im,8)
def fig9():
    im,d=canvas(1800)
    frame(d,(90,60,2910,1650))
    for r,a,b in [((140,110,960,370),'01 任务目标','下一步要做什么'),
                  ((140,420,960,680),'02 滑翔能量','可持续行动能力'),
                  ((1090,110,1910,370),'03 信件完整度','任务状态（拓展）'),
                  ((2040,110,2860,370),'04 方向提示','指向下一目标'),
                  ((2370,1360,2840,1590),'05 暂停','固定入口'),
                  ((1070,780,2250,1040),'06 短时反馈','收集、受伤与完成')]:
        card(d,r,a,b,a.startswith(('01','02')),ts=66,bs=54)
    d.rectangle((300,1370,1690,1425),fill=LINE)
    d.rectangle((1970,1220,2630,1275),fill=LINE)
    d.ellipse((1250,1140,1360,1330),fill=BLUE)
    d.line((1305,1320,1305,1370),fill=BLUE,width=16)
    d.polygon([(2230,1140),(2280,1060),(2330,1140),(2280,1220)],fill=BLUE)
    text(d,(260,1450,2040,1560),'可玩区域：优先看清角色与落点',60)
    text(d,(100,1680,2900,1790),'低保真界面方案：含拓展需求，供后续 UI 制作拆分。',55)
    save(im,9)
def fig10():
    im,d=canvas(1910)
    # Use actual paired icon states in the existing atlas, no invented game states.
    for r,s in [((90,60,790,220),'图标对象'),((850,60,1800,220),'常规／初始状态'),((1950,60,2900,220),'变化后的状态')]:
        card(d,r,s,active=True,ts=66)
    data=[('信件',(2,2),(3,2),'新信件提示','投递完成'),
          ('能量晶体',(4,2),(5,2),'高亮可用','灰暗不可用'),
          ('检查点',(0,3),(1,3),'激活','未激活'),
          ('邮箱',(2,3),(3,3),'关闭','打开')]
    for i,(name,a,b,la,lb) in enumerate(data):
        y=250+i*385
        card(d,(90,y,790,y+355),name,ts=70)
        for x,st,label in [(850,a,la),(1950,b,lb)]:
            frame(d,(x,y,x+950,y+355))
            paste(im,asset(ATLAS,8,4,*st),(x+235,y+15,x+715,y+255))
            text(d,(x+20,y+265,x+930,y+345),label,59)
        arrow(d,[(1810,y+177),(1940,y+177)])
    text(d,(90,1800,2910,1900),'同一图标保持轮廓与尺寸一致，用徽记、明暗或开合变化表达状态。',52)
    save(im,10)
def fig14():
    im,d=canvas(1750)
    specs=[('风格规范','ArtStyle Guide'),('角色资源','Art/Characters/Lumi'),('场景与道具','Art/Environment\nArt/Props'),('UI 与图标','Art/UI'),
           ('来源与许可','授权与审核记录'),('AI 协作记录','提示词与修改记录'),('展示材料','5 分钟演示／录屏'),('测试截图','显示验证与问题复测')]
    for i,(a,b) in enumerate(specs):
        x=90+(i%4)*735;y=70 if i<4 else 1330
        card(d,(x,y,x+615,y+330),a,b,ts=65,bs=51)
        if i<4:arrow(d,[(x+307,y+338),(x+307,555)])
        else:arrow(d,[(x+307,y-8),(x+307,1185)])
    frame(d,(90,570,2910,1170),True)
    text(d,(130,590,2870,710),'Unity 验证场景 · 项目名_Unity_v1.0',76,BLUE)
    paste(im,SCENE,(1090,730,1910,1050))
    d=ImageDraw.Draw(im)
    text(d,(130,1055,2870,1150),'资源导入 · 显示验证 · 状态检查 · 问题修正',62)
    save(im,14)

fig1();fig2();fig3();fig4()
flow(5,[('01 需求卡','角色功能、比例与装备约束'),('02 轮廓草图','验证剪影与可动画性'),('03 AI 候选','探索姿态、服装与细节'),('04 剪影审核','缩小检查角色轮廓'),('05 装备审核','确认邮袋、帽檐与斗篷'),('06 人工重绘','统一比例、线条与色彩'),('07 设定表','整理视图、色板与动作')], '审核未通过：返回需求卡或轮廓草图，保留筛选与人工修改记录。')
fig6();fig7();fig8();fig9();fig10()
flow(11,[('01 输入来源','来源链接与授权说明'),('02 提示词与工具','记录版本、日期与参数'),('03 原始输出归档','保存原文件与生成记录'),('04 相似性与许可','保留搜索与许可核查结果'),('05 人工修改','保存源文件与修改说明'),('06 审核确认','记录审核人、结论与日期'),('07 正式资源','命名、版本与入库路径')], '审核未通过：删除或重新制作，记录原因并重新核查相似性与许可。')
flow(12,[('01 基准与规范','角色、平台、道具与 UI 同框'),('02 AI 候选素材','保留原始版本与提示词'),('03 可读性检查','检查剪影、落点与危险'),('04 结构与风格','检查比例、线条、材质与色彩'),('05 人工修正','重绘、拆分与状态调整'),('06 场景验证','实际尺寸与灰度测试'),('07 版本归档','源文件、导出件与审核结论')], '验证未通过：返回可读性或风格检查，经人工修正后再次验证。')
flow(13,[('01 源文件整理','分层稿、状态与规格说明'),('02 PNG 导出','透明边距与画布尺寸'),('03 命名与目录','Art/Characters/Lumi'),('04 Texture 设置','Sprite (2D and UI)\nSprite Mode: Multiple'),('05 切片与 Pivot','示例：PPU 100\nPivot (0.5, 0.5)'),('06 过滤与压缩','依据显示尺寸与性能选择'),('07 场景验证','比例、动画与透明边缘'),('08 版本记录','预设、参数与修改结论')], '验证失败：回到导出、切片、Pivot 或压缩节点修正；参数按素材用途核验。')
fig14()
(OUT.parent/'qa.json').write_text(json.dumps(checks,ensure_ascii=False,indent=2),encoding='utf-8')
# A contact sheet is a QA artifact, not part of the delivery folder.
sheet=Image.new('RGB',(1600,4*370),'#E5E5E5');sd=ImageDraw.Draw(sheet)
for j,n in enumerate(range(1,15)):
    a=Image.open(OUT/names[n]);a.thumbnail((390,330))
    x=(j%4)*400;y=(j//4)*370
    sd.text((x+10,y+4),f'4-{n}',font=font(20),fill=INK)
    sheet.paste(a,(x+(400-a.width)//2,y+32+(330-a.height)//2))
sheet.save(OUT.parent/'contact.png')
print('Rendered',len(checks),'figures:',OUT)
