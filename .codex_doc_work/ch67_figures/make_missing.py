from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageOps

ROOT = Path(r'E:\unitywork\XingYueYouChai')
CAPTURE = ROOT / '.codex_doc_work' / 'unity_capture'
OUT = ROOT / '.codex_doc_work' / 'ch67_figures'
OUT.mkdir(parents=True, exist_ok=True)
REG, BOLD = r'C:\Windows\Fonts\msyh.ttc', r'C:\Windows\Fonts\msyhbd.ttc'

BG, NAVY, WHITE, INK, MUTED, LINE = '#F4F7FB', '#26384F', '#FFFFFF', '#26384F', '#66788F', '#D6E0EA'
BLUE, TEAL, PURPLE, AMBER, RED = '#4278C8', '#2E9993', '#7765B5', '#D99735', '#C76162'
PALE_BLUE, PALE_TEAL, PALE_PURPLE, PALE_AMBER = '#E9F2FC', '#E8F6F3', '#F0EDFA', '#FFF2DE'

def font(size, bold=False): return ImageFont.truetype(BOLD if bold else REG, size)
def text(d, xy, s, size=37, color=INK, bold=False, anchor=None):
    d.text(xy, s, font=font(size,bold), fill=color, anchor=anchor)

def box(d, r, fill=WHITE, outline=LINE, radius=24, width=3, shadow=True):
    x0,y0,x1,y1=r
    if shadow: d.rounded_rectangle((x0+8,y0+10,x1+8,y1+10), radius, fill='#E6EBF2')
    d.rounded_rectangle(r,radius,fill=fill,outline=outline,width=width)

def arrow(d, pts, color=BLUE, width=9, head=23):
    d.line(pts,fill=color,width=width,joint='curve')
    x0,y0=pts[-2]; x1,y1=pts[-1]
    if abs(x1-x0)>abs(y1-y0):
        x=x1-head if x1>x0 else x1+head
        d.polygon([(x1,y1),(x,y1-head//2),(x,y1+head//2)],fill=color)
    else:
        y=y1-head if y1>y0 else y1+head
        d.polygon([(x1,y1),(x1-head//2,y),(x1+head//2,y)],fill=color)

def dashed_arrow(d, start, end, color=BLUE, dash=22, gap=14, width=8):
    x0,y0=start; x1,y1=end
    if x0==x1:
        direction=1 if y1>y0 else -1
        for offset in (0,14):
            d.line((x0,y0+direction*offset,x0,y0+direction*(offset+7)),fill=color,width=width)
        d.polygon([(x1,y1),(x1-15,y1-direction*16),(x1+15,y1-direction*16)],fill=color)
    else:
        direction=1 if x1>x0 else -1
        current=x0
        while abs(current-x1)>dash+25:
            d.line((current,y0,current+direction*dash,y0),fill=color,width=width)
            current += direction*(dash+gap)
        d.polygon([(x1,y1),(x1-direction*16,y1-15),(x1-direction*16,y1+15)],fill=color)

def canvas(title, subtitle, h=1700):
    im=Image.new('RGB',(2800,h),BG); d=ImageDraw.Draw(im)
    d.rectangle((0,0,2800,215),fill=NAVY)
    d.rectangle((0,207,2800,215),fill=AMBER)
    text(d,(85,68),title,77,WHITE,True)
    text(d,(90,157),subtitle,37,'#DCE7F3')
    return im,d

def picture(im,d,file,r,crop=None,label=None):
    x0,y0,x1,y1=r
    box(d,r,fill='#112436',outline='#C0CFDF',radius=20,shadow=False)
    src=Image.open(CAPTURE/file).convert('RGB')
    if crop: src=src.crop(crop)
    src=ImageOps.fit(src,(x1-x0-12,y1-y0-12),method=Image.Resampling.LANCZOS)
    im.paste(src,(x0+6,y0+6))
    if label:
        tw=int(d.textlength(label,font=font(29,True)))
        d.rounded_rectangle((x0+18,y0+18,x0+tw+56,y0+67),10,fill=NAVY)
        text(d,(x0+35,y0+25),label,29,WHITE,True)

def heading(d,r,title,color):
    x0,y0,_,_=r
    d.rounded_rectangle((x0+25,y0+25,x0+39,y0+91),7,fill=color)
    text(d,(x0+62,y0+27),title,49,INK,True)

def save(im,name): im.save(OUT/name,dpi=(300,300),optimize=True)

def fig6_3():
    im,d=canvas('收集与按键互动的两条流程','左：自动触发的 EnergyShard  ·  右：玩家按 E 后调用最近的 IInteractable',1850)
    # Screenshots are direct project camera captures, the flow below is derived from scripts.
    picture(im,d,'sample-05-EnergyShard.png',(85,300,1350,650),crop=(300,850,2900,1550),label='工程场景：EnergyShard')
    picture(im,d,'sample-10-Mailbox.png',(1450,300,2715,650),crop=(500,250,2700,1250),label='工程场景：Guide / Mailbox')
    box(d,(85,710,1350,1590),fill=WHITE,outline='#B9DCD6')
    box(d,(1450,710,2715,1590),fill=WHITE,outline='#BED1ED')
    heading(d,(85,710,1350,1590),'自动收集  ·  无需按键',TEAL)
    heading(d,(1450,710,2715,1590),'主动交互  ·  按 E 触发',BLUE)
    left=[
        ('01 进入触发区','Player 与 EnergyShard 的 Trigger 接触'),
        ('02 防重复并恢复','hasBeenCollected = true；能量 +25，上限 100'),
        ('03 关闭碰撞体','禁用所有 Collider2D，阻止二次触发'),
        ('04 播放与移除','Animator Collect；0.5 秒后 Destroy'),
    ]
    right=[
        ('01 记录候选','InteractionSensor 内的 PlayerInteractor 收集目标'),
        ('02 按下 E','PlayerInputReader 发出 InteractPressed'),
        ('03 选择最近目标','跳过失效对象与 CanInteract = false 的目标'),
        ('04 调用交互','CurrentTarget.Interact(this)；目标处理动画'),
    ]
    for x,steps,color,pale in [(110,left,TEAL,PALE_TEAL),(1475,right,BLUE,PALE_BLUE)]:
        for i,(title,detail) in enumerate(steps):
            y=835+i*174
            box(d,(x,y,x+1150,y+132),fill=pale,outline=color,radius=21,shadow=False)
            text(d,(x+28,y+22),title,44,INK,True)
            text(d,(x+29,y+78),detail,32,MUTED)
            if i<3:
                if color==TEAL: arrow(d,[(x+575,y+135),(x+575,y+169)],TEAL,8,18)
                else: dashed_arrow(d,(x+575,y+135),(x+575,y+170),BLUE,9,5,7)
    box(d,(85,1660,2715,1775),fill=PALE_AMBER,outline='#E8C98E',radius=25)
    text(d,(130,1691),'防重复位置',38,'#9F681D',True)
    text(d,(480,1691),'EnergyShard：hasBeenCollected + 关闭 Collider',35,INK)
    text(d,(1690,1691),'交互目标：CanInteract 状态检查',35,INK)
    save(im,'图6-3 收集与按键互动的两条流程.png')

def fig7_5():
    im,d=canvas('Guide 与 Citizens 对象配置','工程场景截图 + 组件与参数示意；Guide 可交互，Citizen 作为背景游走',1900)
    picture(im,d,'sample-01-Guide.png',(85,300,1360,785),crop=(850,280,2350,1200),label='工程场景：Guide 与 Player')
    picture(im,d,'sample-02-NPC.png',(1440,300,2715,785),crop=(700,1150,2450,1790),label='工程场景：Citizen1 / 2 / 3')
    box(d,(85,850,1360,1670),fill=WHITE,outline='#C9BDEA')
    box(d,(1440,850,2715,1670),fill=WHITE,outline='#A9DCD5')
    heading(d,(85,850,1360,1670),'Guide  ·  可交互 NPC',PURPLE)
    text(d,(135,969),'CircleCollider2D：Is Trigger',39,INK,True)
    text(d,(135,1031),'GuideInteraction → IInteractable',37,INK)
    text(d,(135,1094),'Animator：Greet / Speak（Trigger）',37,INK)
    d.line((130,1165,1300,1165),fill=LINE,width=3)
    text(d,(135,1201),'Dialogue Lines（4 句）',40,PURPLE,True)
    lines=[
        '1  你好，年轻的邮差！欢迎来到星跃驿站。',
        '2  这封信要送到山坡另一侧那座亮着蓝灯的邮箱。',
        '3  前面的平台很高，可以借助喷气口和滑翔能力通过。',
        '4  沿着星屑指引前进吧，祝你投递顺利！',
    ]
    for i,s in enumerate(lines): text(d,(140,1283+i*87),s,32,MUTED)
    heading(d,(1440,850,2715,1670),'Citizens  ·  共用游走脚本',TEAL)
    rows=[
        ('对象','Citizen1 / Citizen2 / Citizen3'),
        ('脚本','CitizenWanderController'),
        ('动画','各自 Controller，Bool IsWandering'),
        ('范围','出生点左右各 2.5（青色 Gizmo 线）'),
        ('物理','Kinematic · Gravity 0 · Collider 禁用'),
        ('显示','SpriteRenderer Sorting Order = -5'),
    ]
    for i,(a,b) in enumerate(rows):
        y=980+i*98
        text(d,(1495,y),a,39,TEAL,True)
        text(d,(1700,y),b,36,INK)
        if i<5:d.line((1495,y+76,2655,y+76),fill=LINE,width=2)
    text(d,(96,1783),'图中组件字段由当前场景和脚本核对；完整对话文本与各 Citizen 动作可在 Unity 中逐项复查。',35,MUTED)
    save(im,'图7-5 Guide与Citizens对象配置.png')

def group(d,r,title,rows,color,pale):
    box(d,r,fill=WHITE,outline=color,radius=25)
    x0,y0,_,_=r
    d.rounded_rectangle((x0+24,y0+28,x0+39,y0+95),7,fill=color)
    text(d,(x0+63,y0+29),title,46,INK,True)
    for i,s in enumerate(rows): text(d,(x0+38,y0+130+i*75),s,33,MUTED)

def fig7_6():
    im,d=canvas('第七章实训成果结构','以 SampleScene 为中心核对敌人、危险机关、辅助机关与 NPC 的组件引用',1900)
    specs=[
        ((85,305,717,660),'机械鸟',['AutomatonBirdController','Animator：State 整数','AttackArea / Attack Collider'],PURPLE,PALE_PURPLE),
        ((755,305,1387,660),'危险机关',['SpikeTrap / VentTrap','DamageArea：有效期启用','Fan：Active / Shutdown'],RED,'#FCEDEE'),
        ((1425,305,2057,660),'辅助机关',['BlowMachineController','CapsuleCollider2D：Trigger','Weak / Heavy 风区'],TEAL,PALE_TEAL),
        ((2095,305,2715,660),'NPC 与投递',['Guide：IInteractable','Citizen1 / 2 / 3 游走','Mailbox：Deliver'],AMBER,PALE_AMBER),
    ]
    for r,title,rows,color,pale in specs: group(d,r,title,rows,color,pale)
    for x,c in [(400,PURPLE),(1070,RED),(1740,TEAL),(2405,AMBER)]: arrow(d,[(x,665),(x,770)],c,10,24)
    box(d,(350,790,2450,1355),fill=PALE_BLUE,outline='#ABC7E9',radius=36,width=4)
    text(d,(1400,843),'SampleScene  ·  可运行场景',60,BLUE,True,anchor='mt')
    picture(im,d,'sample-ui.png',(430,955,1530,1275),crop=(450,350,2650,1500),label='当前工程场景画面')
    text(d,(1610,979),'场景复核顺序',45,INK,True)
    text(d,(1610,1062),'1  组件与 Collider 引用',36,MUTED)
    text(d,(1610,1131),'2  Animator 参数与状态切换',36,MUTED)
    text(d,(1610,1200),'3  触发范围、伤害窗口与风向',36,MUTED)
    arrow(d,[(820,1465),(820,1370)],BLUE,10,24)
    arrow(d,[(2000,1465),(2000,1370)],BLUE,10,24)
    group(d,(85,1490,1350,1790),'PlayerMotor',['移动 / 跳跃 / 滑翔状态','接收风力、伤害与能量恢复'],BLUE,PALE_BLUE)
    group(d,(1450,1490,2715,1790),'PlayerInteractor',['感应可交互目标 · 选择最近对象','调用 Guide / Mailbox 的 Interact()'],BLUE,PALE_BLUE)
    save(im,'图7-6 第七章实训成果结构.png')

fig6_3()
fig7_5()
fig7_6()
print('created',len(list(OUT.glob('图*.png'))),'figures in',OUT)
