from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageOps

ROOT = Path('E:/unitywork/XingYueYouChai/.codex_doc_work')
CAP = ROOT / 'unity_capture'
OUT = ROOT / 'project_figures'
OUT.mkdir(exist_ok=True)
FONT = 'C:/Windows/Fonts/msyh.ttc'
W, H = 3200, 1400
INK = '#26343b'
MUTED = '#5e6e78'
BLUE = '#3f7da5'
PALE = '#e6f0f6'
LINE = '#b9cbd4'

def font(size, bold=False):
    return ImageFont.truetype(FONT, size, index=0)

def tx(draw, xy, value, size=40, fill=INK, anchor=None):
    draw.text(xy, value, font=font(size), fill=fill, anchor=anchor)

def base(title, section):
    im = Image.new('RGB', (W, H), 'white')
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((4, 4, W-4, H-4), radius=10, outline=LINE, width=4)
    tx(d, (75, 58), title, 68)
    tx(d, (W-80, 78), section, 35, MUTED, 'ra')
    d.line((70, 155, W-70, 155), fill=LINE, width=3)
    return im, d

def photo(im, path, box, caption=None, center=(0.5, 0.66)):
    src = Image.open(CAP / path).convert('RGB')
    x0, y0, x1, y1 = box
    fitted = ImageOps.fit(src, (x1-x0, y1-y0), method=Image.Resampling.LANCZOS, centering=center)
    im.paste(fitted, (x0, y0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle(box, radius=8, outline=LINE, width=4)
    if caption:
        d.rounded_rectangle((x0+20,y1-95,x0+max(300,len(caption)*47),y1-25), radius=10, fill='#ffffff')
        tx(d,(x0+40,y1-82),caption,38,INK)

def footer(d, note='工程画面由 Unity 相机从项目场景高清导出；文字与箭头为教学标注。'):
    d.line((70, 1310, W-70, 1310), fill=LINE, width=2)
    tx(d,(80,1335),note,30,MUTED)

def arrow(d, x0, y0, x1, y1):
    d.line((x0,y0,x1,y1), fill=BLUE, width=10)
    import math
    a=math.atan2(y1-y0,x1-x0)
    p=[]
    for ang in (a+2.55,a-2.55):
        p.append((x1+35*math.cos(ang),y1+35*math.sin(ang)))
    d.polygon([(x1,y1),*p], fill=BLUE)

def sidebar(num,title,shot,labels,source='SampleScene'):
    im,d=base(title, '项目实景 · '+source)
    photo(im,shot,(75,205,2265,1245))
    x=2340
    for i,(head,desc) in enumerate(labels):
        y=250+i*300
        d.rounded_rectangle((x,y,3100,y+245),radius=22,fill=PALE,outline=LINE,width=3)
        tx(d,(x+35,y+32),head,53,BLUE)
        tx(d,(x+35,y+122),desc,35,MUTED)
    footer(d)
    im.save(OUT/f'fig-{num}.png')

def strip(num,title,items,source='SampleScene',note=None):
    im,d=base(title,'项目实景 · '+source)
    count=len(items)
    gap=38
    cardw=(W-150-gap*(count-1))//count
    x=75
    for i,(shot,label) in enumerate(items):
        d.rounded_rectangle((x,205,x+cardw,280),radius=12,fill=PALE)
        tx(d,(x+20,214),f'{i+1:02d}  {label}',43,BLUE)
        photo(im,shot,(x,305,x+cardw,1225))
        if i<count-1: arrow(d,x+cardw+5,765,x+cardw+gap-5,765)
        x+=cardw+gap
    footer(d,note or '工程画面由 Unity 相机从项目场景高清导出；顺序为教学分析路径。')
    im.save(OUT/f'fig-{num}.png')

def double(num,title,left,right,subnote):
    im,d=base(title,'项目实景 · Unity 场景')
    for box,(shot,label) in zip([(75,285,1565,1185),(1635,285,3125,1185)],[left,right]):
        x0,y0,x1,y1=box
        d.rounded_rectangle((x0,205,x1,270),radius=10,fill=PALE)
        tx(d,(x0+25,211),label,43,BLUE)
        photo(im,shot,box)
    tx(d,(85,1230),subnote,34,MUTED)
    footer(d)
    im.save(OUT/f'fig-{num}.png')

sidebar('5-1','2D 场景的功能分层','sample-ui.png',[
    ('视觉层','角色、平台、背景'),('交互层','碎片、机关、邮箱'),('反馈层','生命、能量、计数 UI')])
sidebar('5-2','SampleScene 的场景对象与画面','sample-00-Player.png',[
    ('场景对象','Grid、Platform、Background'),('玩法对象','Player、Guide、Mailbox'),('系统对象','GameCanvas、Main Camera')])
double('5-3','关卡动线与能力范围',('sample-03-WeakWind.png','风区附近的起步位置'),('sample-06-Spike.png','平台空隙与机关区'),'图中展示真实关卡布局；具体跳跃距离与滑翔时长须在 Play 模式中实测。')
strip('5-4','单关任务节点与场景对应',[
    ('sample-01-Guide.png','引导 NPC'),('sample-05-EnergyShard.png','能量碎片'),
    ('sample-06-Spike.png','机关区'),('sample-10-Mailbox.png','投递邮箱')])
strip('5-5','关卡片段与节奏变化',[
    ('sample-03-WeakWind.png','学习风区'),('sample-06-Spike.png','组合机关'),
    ('sample-09-Automaton_Bird.png','机械鸟挑战')],
    note='画面为现有场景片段；节奏阶段是教学分析，须以玩家测试数据修订。')
strip('5-6','引导与操作反馈的工程画面',[
    ('sample-01-Guide.png','角色引导'),('sample-ui.png','HUD 状态'),
    ('sample-10-Mailbox.png','目标提示')])

strip('10-1','全流程测试所需的关键画面',[
    ('startmenu-ui.png','开始菜单'),('sample-ui.png','进入关卡'),
    ('sample-06-Spike.png','机关测试'),('sample-10-Mailbox.png','投递点')],
    source='StartMenu / SampleScene',
    note='截帧来自项目场景；该图列出测试路径，不代表整条路径已自动测试通过。')
sidebar('10-2','性能诊断的场景定位','sample-09-Automaton_Bird.png',[
    ('观察区域','机械鸟与多层平台'),('Profiler 指标','CPU、GPU、内存待实测'),('验证动作','复测相同场景与机型')])
double('10-4','PC 构建前的界面核验',('startmenu-ui.png','StartMenu 场景'),('sample-ui.png','SampleScene 场景'),
       'Build Settings 已启用 StartMenu 与 SampleScene；构建成功与运行性能需另行验证。')
strip('10-7','项目开发过程的实景回看',[
    ('startmenu-ui.png','入口界面'),('sample-00-Player.png','角色与平台'),
    ('sample-06-Spike.png','关卡机关'),('sample-ui.png','HUD 反馈')],source='StartMenu / SampleScene')
sidebar('10-8','作品集项目页的画面材料','sample-ui.png',[
    ('首页主图','关卡与 HUD 画面'),('过程截图','平台、机关、角色'),('证据材料','测试记录与构建说明')],source='SampleScene')
double('10-10','实训成果包中的工程画面',('startmenu-ui.png','菜单界面截图'),('sample-09-Automaton_Bird.png','关卡挑战截图'),
       '交付包还应附工程、测试记录、构建说明与复盘文档。')
print('created',len(list(OUT.glob('fig-*.png'))),'project figures')
