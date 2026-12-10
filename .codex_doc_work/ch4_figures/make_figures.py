from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageOps, ImageEnhance

ROOT=Path(r'E:\unitywork\XingYueYouChai')
ART=ROOT/'Assets/Art'
CAP=ROOT/'.codex_doc_work/unity_capture'
REF=Path(r'E:\写教材\0831样章\样章04-图')
OUT=ROOT/'.codex_doc_work/ch4_figures'
OUT.mkdir(parents=True,exist_ok=True)
REG=r'C:\Windows\Fonts\msyh.ttc'; BOLD=r'C:\Windows\Fonts\msyhbd.ttc'
W,H=2800,1700
WHITE='#FFFFFF'; BG='#F8FAFD'; INK='#25364C'; MUTED='#63748B'; LINE='#CFDAE6'
BLUE='#3F71B7'; TEAL='#2D9996'; AMBER='#D99130'; PURPLE='#7767AE'; RED='#C86462'
PB='#EAF2FC'; PT='#E7F6F2'; PA='#FFF2DE'; PP='#F1EDF9'; PR='#FBEFF0'

def ft(n,b=False):return ImageFont.truetype(BOLD if b else REG,n)
def txt(d,p,s,n=40,c=INK,b=False,anchor=None):d.text(p,s,font=ft(n,b),fill=c,anchor=anchor)
def box(d,r,fill=WHITE,outline=LINE,rad=22,sw=3,shadow=False):
    x0,y0,x1,y1=r
    if shadow:d.rounded_rectangle((x0+8,y0+10,x1+8,y1+10),rad,fill='#E8EDF3')
    d.rounded_rectangle(r,rad,fill=fill,outline=outline,width=sw)
def arr(d,pts,c=BLUE,w=9,head=24):
    d.line(pts,fill=c,width=w,joint='curve')
    x0,y0=pts[-2];x1,y1=pts[-1]
    if abs(x1-x0)>=abs(y1-y0):
        xx=x1-head if x1>x0 else x1+head
        d.polygon([(x1,y1),(xx,y1-head//2),(xx,y1+head//2)],fill=c)
    else:
        yy=y1-head if y1>y0 else y1+head
        d.polygon([(x1,y1),(x1-head//2,yy),(x1+head//2,yy)],fill=c)
def base(title,sub='',height=H):
    im=Image.new('RGB',(W,height),BG);d=ImageDraw.Draw(im)
    d.rectangle((0,0,W,195),fill='#F2F5F9');d.line((80,193,W-80,193),fill=AMBER,width=7)
    txt(d,(90,38),title,68,INK,True)
    if sub:txt(d,(94,122),sub,35,MUTED)
    return im,d
def label_card(d,r,title,body,c=BLUE,pale=PB):
    box(d,r,fill=WHITE,outline=c,rad=22,sw=3)
    x0,y0,_,_=r
    d.rounded_rectangle((x0+24,y0+28,x0+40,y0+91),7,fill=c)
    txt(d,(x0+67,y0+30),title,47,INK,True)
    for i,s in enumerate(body):txt(d,(x0+45,y0+125+i*64),s,35,MUTED)
def save(im,n):im.save(OUT/n,dpi=(300,300),optimize=True)
def fit_paste(im,path,r,crop=None,opacity=None):
    x0,y0,x1,y1=r;src=Image.open(path).convert('RGB')
    if crop:src=src.crop(crop)
    src=ImageOps.fit(src,(x1-x0,y1-y0),method=Image.Resampling.LANCZOS)
    if opacity is not None:src=Image.blend(src,Image.new('RGB',src.size,WHITE),opacity)
    im.paste(src,(x0,y0))
def sprite(path,cols,rows,col,row):
    src=Image.open(path).convert('RGBA');cw=src.width/cols;ch=src.height/rows
    cell=src.crop((round(col*cw),round(row*ch),round((col+1)*cw),round((row+1)*ch)))
    bb=cell.getbbox()
    return cell.crop(bb) if bb else cell
def sprite_paste(im,sp,rect):
    x0,y0,x1,y1=rect
    sp=ImageOps.contain(sp,(x1-x0,y1-y0),method=Image.Resampling.LANCZOS)
    x=x0+(x1-x0-sp.width)//2;y=y0+(y1-y0-sp.height)//2
    im.paste(sp,(x,y),sp)

LUMI=ART/'Characters/Lumi/Sprites/CHR_Lumi_Master_SpriteSheet.png'
SHARD=ART/'Interactable/Energy Shard/PRP_EnergyShard_SpriteSheet.png'
MAIL=ART/'Interactable/Mail/PRP_Mailbox_SpriteSheet.png'
HAZARD=ART/'Interactable/Hazard/PRP_Hazards_SpriteSheet.png'
SCENE=REF/'图4-7 2D场景分层与可玩区域关系.png'

def fig1():
    im,d=base('体验关键词与美术风格要素映射','体验目标 → 可执行视觉规则 → 玩家感受（规则示意）')
    goals=[('轻快','动作清楚 · 低视觉负担'),('专注','落点与危险优先可见'),('温暖','柔和环境 · 友好反馈'),('愿意再试','失败信息明确 · 路线可辨')]
    for i,(a,b) in enumerate(goals):
        y=280+i*310
        box(d,(90,y,760,y+220),fill=WHITE,outline=LINE)
        txt(d,(140,y+33),a,58,INK,True);txt(d,(140,y+126),b,37,MUTED)
        arr(d,[(775,y+110),(955,y+110)],BLUE,9,22)
    rules=[('形状语言','角色圆润、平台轮廓稳定','小尺寸也能识别角色与落点'),('线条与细节','主角清晰，背景细节稀疏','移动时不被装饰干扰'),('色彩与明度','交互用暖金，危险保留对比','迅速分辨目标与风险'),('光影与动画','柔和光照，关键动作前摇明确','动作结果可预期、可复盘')]
    for i,(a,b,c) in enumerate(rules):
        y=280+i*310
        box(d,(975,y,1910,y+220),fill='#F1F4F8',outline='#AEBCCB')
        txt(d,(1025,y+27),a,51,INK,True);txt(d,(1025,y+98),b,37,MUTED)
        arr(d,[(1925,y+110),(2085,y+110)],TEAL,9,22)
        box(d,(2100,y,2710,y+220),fill=WHITE,outline=LINE)
        txt(d,(2150,y+63),c,39,INK)
    save(im,'图4-1 体验关键词与美术风格要素映射.png')

def fig2():
    im,d=base('游戏美术风格规范的约束层级','下层细化上层：每一层都需接受人工审核')
    rows=[('01 体验目标','轻快 · 专注 · 温暖 · 愿意再试','判断视觉方案是否支持玩法'),('02 全局规则','形状 · 线条 · 明度 · 材质细节','跨角色、场景、道具和 UI 保持统一'),('03 类别规则','角色轮廓 / 平台结构 / 道具功能色','同一功能族共享可识别特征'),('04 单项资产规格','尺寸 · 透明边距 · 帧数 · 命名','确保导入、动画和复用可执行')]
    widths=[2360,2090,1820,1550]
    for i,(a,b,c) in enumerate(rows):
        w=widths[i];x=(W-w)//2;y=270+i*335
        box(d,(x,y,x+w,y+230),fill=WHITE if i%2==0 else '#F3F6FA',outline='#A9B9CA',rad=24,sw=4)
        txt(d,(x+58,y+31),a,51,INK,True)
        txt(d,(x+58,y+111),b,40,INK)
        txt(d,(x+w-55,y+111),c,36,MUTED,anchor='rt')
        if i<3:arr(d,[(1400,y+236),(1400,y+318)],BLUE,9,24)
    box(d,(1120,1584,1680,1650),fill=PA,outline='#E7BE7A',rad=17)
    txt(d,(1400,1616),'人工审核节点',38,'#9A651C',True,anchor='mm')
    save(im,'图4-2 游戏美术风格规范的约束层级.png')

def fig3():
    im,d=base('《星跃邮差》功能色与信息层级','示意色值基于现有场景资源；最终以工程色板为准')
    columns=[(90,'对象',490),(500,'功能色',760),(775,'明度与饱和度',1260),(1280,'形状辅助线索',2040),(2055,'画面占比建议',2710)]
    d.rounded_rectangle((80,280,2720,390),16,fill=INK)
    for x,s,_ in columns:txt(d,(x+18,310),s,42,WHITE,True)
    data=[
        ('背景','#8EA9D6','低对比 · 中低饱和','大轮廓、弱纹理','最大；避免抢落点'),
        ('平台','#7B9D53','中明度 · 中饱和','连续草边、明确顶面','主要操作边界'),
        ('角色','#33365C','深轮廓 · 局部高光','帽檐、斗篷、邮袋','小而突出'),
        ('交互物','#E6A43E','高明度 · 暖色强调','信封、晶体、灯光','少量关键点'),
        ('危险','#7249A0','暗底 · 高反差亮部','尖刺、喷流、警示形','局部警示'),
        ('完成反馈','#FFD35B','高明度 · 短时闪光','星芒、扩散、勾号','瞬时呈现'),
    ]
    for i,(name,col,bright,shape,prop) in enumerate(data):
        y=405+i*175
        d.rectangle((80,y,2720,y+165),fill=WHITE if i%2==0 else '#F2F6FA')
        d.line((80,y+165,2720,y+165),fill=LINE,width=2)
        txt(d,(110,y+54),name,47,INK,True)
        d.rounded_rectangle((530,y+26,700,y+137),18,fill=col,outline='#8190A0',width=2)
        txt(d,(795,y+59),bright,39,INK)
        txt(d,(1300,y+59),shape,39,INK)
        txt(d,(2075,y+59),prop,38,MUTED)
    txt(d,(110,1500),'灰度检查',45,INK,True)
    for i,c in enumerate(['#EEF1F5','#CDD5DF','#A9B5C1','#7C8A99','#4C5D6E','#25364C']):
        d.rectangle((510+i*300,1500,810+i*300,1577),fill=c)
    txt(d,(500,1620),'缩小至实际游戏显示尺寸时，角色、落点、危险和目标仍应能靠轮廓辨认。',36,MUTED)
    save(im,'图4-3 星跃邮差功能色与信息层级.png')

def fig4():
    im,d=base('平台跳跃场景的构图与视线引导','以工程美术场景为底图，标出主要行动路线与读图顺序')
    rect=(105,270,2695,1470)
    box(d,rect,fill=WHITE,outline='#B6C5D5',rad=18,sw=4)
    fit_paste(im,SCENE,(117,282,2683,1458),opacity=.40)
    # The overlay is instructional; positions are intentionally schematic.
    d=ImageDraw.Draw(im)
    d.rounded_rectangle((195,470,700,585),18,fill='#FFFFFFD9',outline=BLUE,width=4)
    txt(d,(235,496),'01 角色起点',45,BLUE,True)
    d.rounded_rectangle((1010,395,1520,510),18,fill='#FFFFFFD9',outline=TEAL,width=4)
    txt(d,(1050,421),'02 主要落点',45,TEAL,True)
    d.rounded_rectangle((1970,455,2540,570),18,fill='#FFFFFFD9',outline=AMBER,width=4)
    txt(d,(2010,481),'03 邮箱目标',45,'#9C671B',True)
    arr(d,[(640,940),(1070,730),(1610,730),(2150,800)],BLUE,17,41)
    d.rounded_rectangle((1120,1070,1700,1180),17,fill='#FFFFFFE8',outline=RED,width=3)
    txt(d,(1160,1097),'次要落点 / 危险判断',40,RED,True)
    txt(d,(160,1530),'构图检查：前方留出行动空间；平台边缘、风线与光照共同指向下一落点。',39,MUTED)
    save(im,'图4-4 平台跳跃场景的构图与视线引导.png')

def fig5():
    im,d=base('AI 辅助角色原画生成与审核流程','AI 提供候选；剪影、装备功能与风格一致性由人工确认')
    steps=[('01 需求卡','角色功能 · 三头身 · 装备约束'),('02 轮廓草图','先验证剪影和可动画性'),('03 AI 候选','探索姿态、服装与细节方向'),('04 剪影审核','缩小检查人物轮廓'),('05 装备审核','邮袋、帽檐、斗篷作用清楚'),('06 人工重绘','统一比例、线条、色彩与细节'),('07 设定表','视图、色板、动作与禁用项')]
    positions=[(90,330),(780,330),(1470,330),(2160,330),(1720,900),(1030,900),(340,900)]
    for i,((a,b),(x,y)) in enumerate(zip(steps,positions)):
        w=550 if i<4 else 590
        box(d,(x,y,x+w,y+280),fill=WHITE,outline=BLUE if i in (2,) else TEAL if i>=4 else LINE,rad=24,sw=3)
        txt(d,(x+32,y+42),a,47,INK,True)
        txt(d,(x+32,y+130),b,35,MUTED)
    for i in range(3):
        x=90+i*690;arr(d,[(x+560,470),(x+680,470)],BLUE,9,23)
    arr(d,[(2430,615),(2430,830),(2280,830),(2280,885)],TEAL,9,23)
    arr(d,[(1710,1040),(1635,1040)],TEAL,9,23)
    arr(d,[(1020,1040),(945,1040)],TEAL,9,23)
    box(d,(310,1330,2490,1565),fill=PA,outline='#E7C68C',rad=24)
    txt(d,(380,1375),'未通过 → 返回需求卡或轮廓草图',48,'#9B681E',True)
    txt(d,(380,1460),'保留筛选理由与人工修改记录；正式角色设计以设定表为准。',39,MUTED)
    save(im,'图4-5 AI辅助角色原画生成与审核流程.png')

def fig6():
    im,d=base('角色动作关键帧设定','基于工程 Lumi SpriteSheet 的动作帧；正反视图为待完善的设定视角')
    # Top turnaround guidance. The project currently has side-oriented animation frames only.
    box(d,(90,275,2710,845),fill=WHITE,outline=LINE)
    txt(d,(140,315),'三视图基准',48,INK,True)
    d.line((160,752,2640,752),fill='#A8B7C6',width=4)
    cells=[(210,435,'正面设定位'),(980,435,'工程侧面帧'),(1750,435,'背面设定位')]
    for x,y,lab in cells:
        box(d,(x,y,x+600,720),fill='#FAFCFE',outline='#C7D2DF',rad=19)
        txt(d,(x+300,475),lab,38,INK,True,anchor='mt')
    side=sprite(LUMI,8,6,0,0)
    sprite_paste(im,side,(1110,515,1450,705))
    # Neutral construction guides explicitly stand for views not in the current sprite sheet.
    for cx in (510,2050):
        d.ellipse((cx-65,535,cx+65,635),outline='#8999A9',width=5)
        d.ellipse((cx-105,520,cx+105,570),outline='#8999A9',width=5)
        d.polygon([(cx-80,642),(cx+80,642),(cx+115,705),(cx-115,705)],outline='#8999A9')
        d.line((cx,530,cx,715),fill='#BCC8D4',width=3)
    txt(d,(140,793),'统一高度线 · 帽檐与短斗篷 · 发光邮袋位置',38,MUTED)
    txt(d,(140,905),'六个动作关键帧（工程资源）',48,INK,True)
    labels=[('待机',0,0),('奔跑',1,2),('起跳',2,2),('下落',3,1),('滑翔',4,2),('投递',5,4)]
    for i,(name,row,col) in enumerate(labels):
        x=90+i*452
        box(d,(x,985,x+420,1500),fill=WHITE,outline='#B7C8D9',rad=20)
        sprite_paste(im,sprite(LUMI,8,6,col,row),(x+35,1015,x+385,1395))
        txt(d,(x+210,1430),name,44,INK,True,anchor='mt')
    txt(d,(105,1592),'正面、背面仅标出设计位置；当前工程侧向动作帧不等同于已完成的三视图资源。',36,MUTED)
    save(im,'图4-6 角色动作关键帧设定.png')

def fig8():
    im,d=base('道具功能族与状态变体设计','取自工程 SpriteSheet；同一功能族保持轮廓、材质与功能色一致')
    heads=[('功能族',90),('初始 / 未激活',620),('触发 / 激活',1320),('完成 / 收束',2050)]
    for s,x in heads:txt(d,(x,265),s,46,INK,True)
    specs=[
        ('能量晶体',SHARD,4,2,[(0,0),(2,0),(2,1)],['可收集','亮度增强','Collected 特效'],TEAL),
        ('邮箱',MAIL,4,3,[(0,0),(2,0),(3,1)],['Closed','Delivering','Delivered'],AMBER),
        ('危险装置',HAZARD,6,3,[(0,0),(3,0),(5,0)],['Default','Active','Retract'],RED),
    ]
    for i,(name,path,cols,rows,states,labels,c) in enumerate(specs):
        y=350+i*415
        box(d,(80,y,2720,y+390),fill=WHITE,outline=LINE,rad=25)
        d.rounded_rectangle((105,y+42,120,y+345),7,fill=c)
        txt(d,(160,y+64),name,50,INK,True)
        for j,((col,row),lab) in enumerate(zip(states,labels)):
            x=635+j*700
            sprite_paste(im,sprite(path,cols,rows,col,row),(x,y+40,x+510,y+285))
            txt(d,(x+255,y+311),lab,39,MUTED,anchor='mt')
            if j<2:arr(d,[(x+535,y+185),(x+655,y+185)],c,9,20)
    txt(d,(95,1640),'规范检查：状态变化可由轮廓、亮度和动作读出；不能只靠颜色区别。',36,MUTED)
    save(im,'图4-8 道具功能族与状态变体设计.png')

def fig9():
    im,d=base('《星跃邮差》游戏界面信息层级','低保真 UI 方案线框；本图含可扩展需求，供后续界面制作拆分')
    sx,sy,ex,ey=205,285,2595,1629
    box(d,(sx,sy,ex,ey),fill=WHITE,outline='#697B8D',rad=15,sw=5)
    d.rectangle((sx+15,sy+15,ex-15,ey-15),fill='#F5F7FA')
    d.rectangle((sx+15,sy+15,ex-15,sy+200),fill='#E9EEF4')
    # screen-level components
    comps=[
        ((260,345,900,470),'01 任务目标','一级：下一步要做什么'),
        ((260,495,900,645),'02 滑翔能量','二级：可持续行动能力'),
        ((915,345,1590,470),'03 信件完整度','二级：任务状态（拓展）'),
        ((1750,345,2435,470),'04 方向提示','三级：指向下一目标'),
        ((2250,1450,2510,1560),'05 暂停','固定入口'),
        ((775,780,2015,925),'06 短时反馈','四级：收集、受伤、完成'),
    ]
    for r,title,desc in comps:
        box(d,r,fill=WHITE,outline='#7D8EA0',rad=12,sw=3)
        x0,y0,_,_=r
        txt(d,(x0+24,y0+18),title,40,INK,True)
        if r[3]-r[1]>120:txt(d,(x0+24,y0+79),desc,31,MUTED)
    # faint playable field: platform, player, target; keeps hierarchy visible.
    d.rectangle((340,1280,1500,1335),fill='#BBC8D4')
    d.rectangle((1770,1160,2300,1215),fill='#BBC8D4')
    d.ellipse((1120,1090,1210,1255),fill='#8498AE')
    d.line((1165,1250,1165,1335),fill='#8498AE',width=12)
    d.polygon([(2050,1080),(2085,1020),(2120,1080),(2085,1140)],fill='#C6A266')
    txt(d,(340,1380),'可玩区域：角色与落点保持最高操作可读性',39,MUTED)
    save(im,'图4-9 星跃邮差游戏界面信息层级.png')

def fig11():
    im,d=base('AI 生成美术资源的来源与审核证据链','每一步保留可复核记录；不通过时进入删除或重新制作分支')
    steps=[
        ('01 输入来源','来源链接 / 授权说明'),('02 提示词与工具','版本 / 日期 / 参数'),('03 原始输出归档','未修改文件 + 生成记录'),
        ('04 相似性与许可','搜索结果 / 许可核查'),('05 人工修改','可编辑源文件 / 修改说明'),('06 审核确认','审核人 / 结论 / 日期'),('07 正式资源','命名 / 版本 / 入库路径')
    ]
    for i,(a,b) in enumerate(steps):
        x=90+(i%4)*675;y=315 if i<4 else 905
        if i>=4:x=2115-(i-4)*675
        box(d,(x,y,x+590,y+355),fill=WHITE,outline=BLUE if i<3 else TEAL if i>3 else AMBER,rad=22)
        txt(d,(x+35,y+53),a,45,INK,True)
        txt(d,(x+35,y+149),b,36,MUTED)
        txt(d,(x+35,y+250),'保留证据',34,TEAL,True)
        if i<3:arr(d,[(x+595,y+175),(x+665,y+175)],BLUE,8,21)
        if 4<=i<6:arr(d,[(x-5,y+175),(x-75,y+175)],TEAL,8,21)
    arr(d,[(2500,680),(2500,830),(2540,830),(2540,890)],TEAL,8,21)
    box(d,(510,1420,2290,1595),fill=PA,outline='#E8C78B',rad=22)
    txt(d,(570,1450),'审核未通过 → 删除或重新制作',47,'#9F681E',True)
    txt(d,(570,1522),'记录原因、处理人和替换文件；再进入相似性与许可检查。',36,MUTED)
    save(im,'图4-11 AI生成美术资源的来源与审核证据链.png')

def fig12():
    im,d=base('AI 美术素材审核与风格修正闭环','候选资源通过人工检查后进入场景验证；问题回到相应步骤')
    steps=[('基准资源与规范','角色 / 平台 / 道具 / 图标同框'),('AI 候选素材','保留原始版本与提示词'),('玩法可读性检查','剪影 · 落点 · 危险'),('结构与风格检查','比例 · 线条 · 材质 · 色彩'),('人工修正','重绘、拆分、调整状态'),('场景验证','实际尺寸与灰度测试'),('版本归档','源文件 · 导出件 · 结论')]
    pos=[(100,320),(810,320),(1520,320),(2230,320),(1880,910),(1170,910),(460,910)]
    for i,((a,b),(x,y)) in enumerate(zip(steps,pos)):
        w=560 if i<4 else 590
        box(d,(x,y,x+w,y+295),fill=WHITE,outline=PURPLE if i==1 else TEAL if i>=4 else LINE,rad=22)
        txt(d,(x+30,y+50),a,45,INK,True)
        txt(d,(x+30,y+135),b,35,MUTED)
    for x in [660,1370,2080]:arr(d,[(x,470),(x+135,470)],BLUE,9,23)
    arr(d,[(2510,625),(2510,840),(2180,840),(2180,895)],TEAL,9,23)
    arr(d,[(1870,1050),(1775,1050)],TEAL,9,23)
    arr(d,[(1160,1050),(1065,1050)],TEAL,9,23)
    box(d,(220,1385,2580,1575),fill=PA,outline='#E8C58B',rad=24)
    txt(d,(290,1430),'未通过：返回可读性检查、风格检查或重新生成候选',45,'#9B681E',True)
    txt(d,(290,1510),'责任边界：AI 负责候选；人工负责判断、修正、验证和入库。',36,MUTED)
    save(im,'图4-12 AI美术素材审核与风格修正闭环.png')

def fig13():
    im,d=base('2D 美术资源导入 Unity 的工作流程','以 Lumi SpriteSheet 为参数示例；每个节点都能回查源文件')
    steps=[('01 源文件整理','PSD / 分层稿 / 状态说明'),('02 PNG 导出','透明边距与画布尺寸'),('03 命名与目录','Art/Characters/Lumi'),('04 Texture 设置','Sprite (2D and UI) · Multiple'),('05 切片与 Pivot','PPU 100 · Pivot 0.5,0.5'),('06 过滤与压缩','按显示尺寸与性能目标选择'),('07 场景验证','实际比例 · 动画 · 透明边缘'),('08 版本记录','预设、导出参数与修改结论')]
    for i,(a,b) in enumerate(steps):
        x=90+(i%4)*675;y=325 if i<4 else 900
        if i>=4:x=2115-(i-4)*675
        box(d,(x,y,x+590,y+315),fill=WHITE,outline=BLUE if i<4 else TEAL,rad=23)
        txt(d,(x+35,y+48),a,43,INK,True)
        txt(d,(x+35,y+137),b,33,MUTED)
        if i in (3,4):
            txt(d,(x+35,y+231),'Inspector / Sprite Editor',30,BLUE,True)
        if i<3:arr(d,[(x+595,y+158),(x+665,y+158)],BLUE,8,20)
        if 4<=i<7:arr(d,[(x-5,y+158),(x-75,y+158)],TEAL,8,20)
    arr(d,[(2480,645),(2480,820),(2400,820),(2400,885)],TEAL,8,20)
    box(d,(150,1385,2650,1585),fill=PA,outline='#E8C58B',rad=23)
    txt(d,(215,1425),'验证失败 → 回到导出、切片、Pivot 或压缩节点修正',45,'#9F681E',True)
    txt(d,(215,1510),'示例参数来自当前 Lumi 资源的 .meta；其他素材应按用途逐项核验。',36,MUTED)
    save(im,'图4-13 2D美术资源导入Unity的工作流程.png')

def fig14():
    im,d=base('项目四实训成果包结构','围绕 Unity 验证场景，保留设计规范、源文件、导出件与审查证据')
    specs=[
        ('风格规范','ArtStyle_Guide_v1.0.pdf'),('角色资源','Art/Characters/Lumi'),('场景与道具','Art/Environment · Art/Props'),('UI 与图标','Art/UI'),
        ('来源与许可','Asset_License_Record.xlsx'),('AI 协作记录','AI_Art_Process.xlsx'),('展示材料','5 分钟演示 / 录屏'),('测试截图','Unity 显示与问题复测'),
    ]
    xs=[85,755,1425,2095]
    for i,(a,b) in enumerate(specs):
        col=i%4;x=xs[col];y=285 if i<4 else 1290
        box(d,(x,y,x+620,y+270),fill=WHITE,outline=BLUE if i<4 else TEAL,rad=21)
        txt(d,(x+28,y+44),a,45,INK,True)
        txt(d,(x+28,y+143),b,32,MUTED)
        if i<4:arr(d,[(x+310,y+280),(x+310,685)],BLUE,8,20)
        else:arr(d,[(x+310,1280),(x+310,1165)],TEAL,8,20)
    box(d,(440,710,2360,1140),fill=PB,outline='#A9C8EB',rad=33,sw=4)
    txt(d,(1400,765),'Unity 验证场景  ·  项目名_Unity_v1.0',58,BLUE,True,anchor='mt')
    fit_paste(im,SCENE,(700,875,2100,1080),opacity=.05)
    d=ImageDraw.Draw(im)
    txt(d,(1400,1089),'资源导入 · 显示验证 · 状态检查 · 问题修正',38,INK,True,anchor='mt')
    save(im,'图4-14 项目四实训成果包结构.png')

for fn in (fig1,fig2,fig3,fig4,fig5,fig6,fig8,fig9,fig11,fig12,fig13,fig14):
    fn()
print('created',len(list(OUT.glob('图4-*.png'))),'figures in',OUT)
