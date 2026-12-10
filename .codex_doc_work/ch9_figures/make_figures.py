from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageOps

ROOT = Path(r'E:\unitywork\XingYueYouChai')
SRC = ROOT / '.codex_doc_work' / 'unity_capture'
OUT = ROOT / '.codex_doc_work' / 'ch9_figures'
OUT.mkdir(parents=True, exist_ok=True)
REG = r'C:\Windows\Fonts\msyh.ttc'
BOLD = r'C:\Windows\Fonts\msyhbd.ttc'

W, H = 2800, 1700
BG, INK, MUTED, WHITE = '#F4F7FB', '#23344F', '#66788F', '#FFFFFF'
NAVY, LINE, BLUE, TEAL, AMBER, PURPLE = '#25384F', '#D6E0EB', '#4278C8', '#2E9993', '#D9942F', '#7867B5'
PALE_BLUE, PALE_TEAL, PALE_AMBER, PALE_PURPLE = '#E8F1FC', '#E8F6F3', '#FFF2DF', '#F0EDFA'

def ft(sz, bold=False):
    return ImageFont.truetype(BOLD if bold else REG, sz)

def txt(d, xy, s, sz=38, color=INK, bold=False, anchor=None):
    d.text(xy, s, font=ft(sz, bold), fill=color, anchor=anchor)

def panel(d, r, fill=WHITE, outline=LINE, radius=26, shadow=True, width=3):
    x0,y0,x1,y1=r
    if shadow: d.rounded_rectangle((x0+7,y0+9,x1+7,y1+9),radius,fill='#E6EBF2')
    d.rounded_rectangle(r,radius,fill=fill,outline=outline,width=width)

def line(d, pts, color=BLUE, width=9, head=24):
    d.line(pts,fill=color,width=width,joint='curve')
    x0,y0=pts[-2]; x1,y1=pts[-1]
    if abs(x1-x0)>=abs(y1-y0):
        q=[(x1,y1),(x1-head if x1>x0 else x1+head,y1-head//2),(x1-head if x1>x0 else x1+head,y1+head//2)]
    else:
        q=[(x1,y1),(x1-head//2,y1-head if y1>y0 else y1+head),(x1+head//2,y1-head if y1>y0 else y1+head)]
    d.polygon(q,fill=color)

def base(title, subtitle):
    im=Image.new('RGB',(W,H),BG); d=ImageDraw.Draw(im)
    d.rectangle((0,0,W,215),fill=NAVY)
    d.rectangle((0,207,W,215),fill=AMBER)
    txt(d,(85,68),title,78,WHITE,True)
    txt(d,(89,157),subtitle,38,'#DDE7F3')
    return im,d

def tag(d,xy,s,color=BLUE,pale=PALE_BLUE):
    x,y=xy; tw=int(d.textlength(s,font=ft(32,True)))
    d.rounded_rectangle((x,y,x+tw+44,y+54),18,fill=pale)
    txt(d,(x+22,y+10),s,32,color,True)
    return tw+44

def card(d,r,title,rows,accent=BLUE):
    panel(d,r)
    x0,y0,x1,_=r
    d.rounded_rectangle((x0+28,y0+34,x0+42,y0+99),7,fill=accent)
    txt(d,(x0+67,y0+34),title,49,INK,True)
    for i,row in enumerate(rows):
        txt(d,(x0+48,y0+123+i*67),row,37,MUTED)

def shot(im,d,path,r,crop=None,label=None):
    x0,y0,x1,y1=r
    panel(d,r,fill='#071924',outline='#BED0DF',radius=24)
    src=Image.open(SRC/path).convert('RGB')
    if crop: src=src.crop(crop)
    src=ImageOps.fit(src,(x1-x0-16,y1-y0-16),method=Image.Resampling.LANCZOS)
    im.paste(src,(x0+8,y0+8))
    if label:
        d.rounded_rectangle((x0+24,y0+24,x0+int(d.textlength(label,font=ft(29,True)))+62,y0+76),13,fill='#20334BCC')
        txt(d,(x0+43,y0+31),label,29,WHITE,True)

def save(im,name):
    im.save(OUT/name,dpi=(300,300),optimize=True)

def fig1():
    im,d=base('当前项目 Canvas 分层与数据流','按渲染空间拆分界面；玩家状态经显示脚本传入对应 Canvas')
    tag(d,(95,260),'Screen Space · Overlay',BLUE,PALE_BLUE)
    tag(d,(1680,260),'World Space · 跟随对象',PURPLE,PALE_PURPLE)
    card(d,(85,345,1290,600),'StartMenu / StartMenuCanvas',['标题 · MainMenuPanel · SettingsPanel','Sorting Order 100'],BLUE)
    card(d,(85,650,1290,1070),'SampleScene / GameCanvas',['HealthPanel（五颗爱心） · 滑翔能量 · 碎片','InteractionPromptController · GameOverPanel','Screen Space Overlay · Sorting Order 100'],BLUE)
    card(d,(85,1120,1290,1450),'SampleScene / PauseMenuCanvas',['PausePanel · SettingsPanel','Screen Space Overlay · Sorting Order 1000'],TEAL)
    card(d,(1580,345,2715,675),'GuideDialogueCanvas',['NPCDialogueUI → DialoguePanel / DialogueText','World Space · Sorting Order 200'],PURPLE)
    card(d,(1580,725,2715,1055),'AlertCanvas',['EnemyAlertUI → AlertIcon','World Space · Sorting Order 210'],PURPLE)
    panel(d,(1530,1120,2715,1510),fill=PALE_AMBER,outline='#EACB96')
    txt(d,(1580,1167),'数据与事件来源',49,'#9F681D',True)
    for i,s in enumerate(['PlayerHealth → PlayerHealthUI','PlayerMotor → GlideEnergyUI','PlayerCollectibles → EnergyShardCounterUI','PlayerInteractor → InteractionPromptUI']):
        txt(d,(1585,1250+i*58),s,35,INK)
    line(d,[(1295,865),(1408,865),(1408,1300),(1520,1300)],AMBER)
    txt(d,(1400,826),'字段绑定',32,AMBER,True,anchor='mm')
    txt(d,(95,1582),'说明：左侧固定在屏幕；右侧随 Guide 和机械鸟在世界中移动。',36,MUTED)
    save(im,'图9-1 当前项目Canvas分层与数据流.png')

def fig2():
    im,d=base('五颗爱心与 GameOverPanel 绑定','工程运行截图 + 场景层级和 PlayerHealthUI 字段示意')
    shot(im,d,'sample-ui.png',(85,305,1460,800),crop=(0,0,1650,595),label='工程运行截图：左上 HUD')
    shot(im,d,'sample-gameover-ui.png',(85,860,1460,1395),crop=(500,240,2700,1450),label='工程运行截图：GameOver')
    card(d,(1535,305,2715,765),'Hierarchy（配置示意）',['GameCanvas','└─ HealthPanel  ·  左上角锚点','   ├─ Heart1  ├─ Heart2  ├─ Heart3','   └─ Heart4  └─ Heart5'],BLUE)
    card(d,(1535,815,2715,1395),'PlayerHealthUI（绑定示意）',['Player Health → Player / PlayerHealth','Heart Images [0..4] → Heart1…Heart5','Game Over Panel → GameOverPanel','GameOverPanel 初始关闭；生命归零时显示'],TEAL)
    tag(d,(95,1500),'验证要点：五颗心同步变化 · 游戏结束面板默认隐藏',TEAL,PALE_TEAL)
    save(im,'图9-2 五颗爱心与GameOverPanel的Inspector绑定.png')

def fig3():
    im,d=base('E 键提示对象层级与屏幕跟随','靠近 Guide / Mailbox 的场景截图；提示外观与坐标转换为配置示意')
    shot(im,d,'sample-01-Guide.png',(85,305,1360,840),crop=(700,410,2300,1330),label='工程场景截图：Guide 附近')
    shot(im,d,'sample-10-Mailbox.png',(1440,305,2715,840),crop=(650,370,2450,1390),label='工程场景截图：Mailbox 附近')
    card(d,(85,910,1250,1390),'Hierarchy + 字段（配置示意）',['GameCanvas / InteractionPromptController','└─ PromptPanel：E 图标 + PromptText','Interactor → PlayerInteractor','Prompt Panel → PromptPanel','Prompt Text → PromptText'],BLUE)
    panel(d,(1320,910,2715,1390),fill=PALE_PURPLE,outline='#C8BCE7')
    txt(d,(1370,950),'每帧更新屏幕位置',49,PURPLE,True)
    steps=[('01','当前可交互目标','Guide：交谈 / Mailbox：投递'),('02','世界坐标 + 高度偏移','target.position + Vector3.up × 1.6'),('03','主摄像机转换','Camera.main.WorldToScreenPoint'),('04','更新提示位置','promptPanel.position = 屏幕坐标')]
    for i,(n,a,b) in enumerate(steps):
        y=1035+i*82
        d.ellipse((1375,y,1435,y+60),fill=PURPLE)
        txt(d,(1405,y+30),n,26,WHITE,True,anchor='mm')
        txt(d,(1460,y+1),a,36,INK,True)
        txt(d,(2040,y+4),b,31,MUTED)
    txt(d,(95,1518),'提示只在 TargetChanged 判定目标可交互时显示；上方截图只证明场景位置。',35,MUTED)
    save(im,'图9-3 E键提示对象层级与屏幕跟随.png')

def fig4():
    im,d=base('Guide 对话框与机械鸟警觉图标','两种对象头顶 UI 都使用 World Space Canvas；下方效果为配置示意')
    shot(im,d,'sample-01-Guide.png',(85,300,1360,780),crop=(800,480,2300,1250),label='工程场景截图：Guide')
    shot(im,d,'sample-09-Automaton_Bird.png',(1440,300,2715,780),crop=(600,500,2500,1450),label='工程场景截图：机械鸟')
    card(d,(85,850,1360,1390),'GuideDialogueCanvas（配置示意）',['位于 Guide 头顶 · World Space','Scale 0.01 / Sorting Order 200','NPCDialogueUI 绑定 GuideInteraction','DialoguePanel 默认隐藏；交谈时显示气泡'],PURPLE)
    card(d,(1440,850,2715,1390),'AlertCanvas（配置示意）',['位于机械鸟头顶 · World Space','Sorting Order 210','EnemyAlertUI 绑定 AutomatonBirdController','AlertIcon 随警觉状态启用 / 隐藏'],TEAL)
    icon1=Image.open(ROOT/'Assets/Art/UI/Gameplay/UI_DialogueBubble.png').convert('RGBA')
    icon2=Image.open(ROOT/'Assets/Art/UI/Gameplay/UI_AlertIcon.png').convert('RGBA')
    icon1.thumbnail((150,150)); icon2.thumbnail((150,150))
    im.paste(icon1,(1110,1198),icon1); im.paste(icon2,(2450,1198),icon2)
    txt(d,(95,1510),'项目 UI 素材：对话气泡 / 警觉图标；教学图中扩大呈现以便辨认。',35,MUTED)
    save(im,'图9-4 Guide对话框与机械鸟警觉图标.png')

def fig5():
    im,d=base('StartMenu 场景层级与主菜单','左：工程运行截图  右：StartMenuCanvas 层级与关键设置')
    shot(im,d,'startmenu-ui.png',(85,310,1695,1345),crop=(400,0,2800,1550),label='工程运行截图：开始菜单')
    card(d,(1765,310,2715,930),'Hierarchy（配置示意）',['StartMenuCanvas','├─ GameTitle','├─ MainMenuPanel','│  ├─ StartGameButton','│  ├─ SettingsButton','│  └─ QuitGameButton','└─ SettingsPanel（初始关闭）'],BLUE)
    card(d,(1765,985,2715,1345),'场景设置',['Screen Space Overlay','Sorting Order 100','EventSystem：InputSystemUIInputModule'],TEAL)
    tag(d,(95,1460),'开始游戏 → SampleScene',BLUE,PALE_BLUE)
    tag(d,(740,1460),'设置 → SettingsPanel',TEAL,PALE_TEAL)
    tag(d,(1450,1460),'退出游戏 → QuitGame()',PURPLE,PALE_PURPLE)
    save(im,'图9-5 StartMenu场景层级与主菜单.png')

def fig6():
    im,d=base('PauseMenuCanvas 层级与覆盖关系','独立 Canvas 的 Sorting Order 为 1000；暂停控制器切换遮罩与设置面板')
    shot(im,d,'sample-pause-ui.png',(85,315,1645,1190),crop=(380,0,2820,1450),label='工程运行截图：暂停状态')
    card(d,(1715,315,2715,850),'Hierarchy（配置示意）',['PauseMenuCanvas','├─ PausePanel（全屏半透明遮罩）','│  └─ PauseCard','│     ├─ ResumeButton','│     ├─ SettingsButton','│     └─ QuitButton','└─ SettingsPanel（初始关闭）'],BLUE)
    card(d,(1715,905,2715,1325),'控制器引用（配置示意）',['Pause Panel → PausePanel','Settings Panel → SettingsPanel','Settings Menu → SettingsMenu','Esc / 继续：Time.timeScale 0 ↔ 1'],TEAL)
    panel(d,(85,1395,2715,1565),fill=PALE_AMBER,outline='#E7C991')
    txt(d,(140,1435),'覆盖顺序',46,'#9C671E',True)
    txt(d,(530,1445),'GameCanvas 100',39,INK)
    line(d,[(1000,1480),(1190,1480)],AMBER)
    txt(d,(1260,1445),'PauseMenuCanvas 1000',39,INK,True)
    txt(d,(2180,1445),'→ 后者在上层',36,MUTED)
    save(im,'图9-6 PauseMenuCanvas层级与覆盖关系.png')

def fig7():
    im,d=base('设置面板的分辨率与音量绑定','StartMenu 与 PauseMenu 共用 SettingsMenu 脚本；各场景分别绑定自己的控件')
    shot(im,d,'startmenu-settings.png',(85,315,1510,1155),crop=(400,220,2800,1570),label='工程运行截图：设置面板')
    card(d,(1580,315,2715,780),'控件与回调（绑定示意）',['ResolutionDropdown','  On Value Changed(int) → SetResolution','MusicVolumeSlider + VolumeValue','  On Value Changed(float) → SetMusicVolume','BackButton → CloseSettings()'],BLUE)
    card(d,(1580,830,2715,1155),'SettingsMenu 字段',['Previous Panel：MainMenuPanel / PausePanel','Settings Panel：当前场景的 SettingsPanel','音量值：AudioListener.volume + PlayerPrefs'],TEAL)
    panel(d,(85,1240,2715,1540),fill=PALE_PURPLE,outline='#C8BCE7')
    txt(d,(135,1280),'两个入口，同一行为',48,PURPLE,True)
    txt(d,(145,1380),'开始菜单 → 设置 → 返回开始菜单',38,INK)
    txt(d,(1415,1380),'暂停菜单 → 设置 → 返回暂停菜单',38,INK)
    save(im,'图9-7 设置面板的分辨率与音量绑定.png')

def fig8():
    im,d=base('主菜单与暂停菜单完整导航流程','把进入、返回、恢复时间和异常清理全部纳入验证路径')
    # Top path
    card(d,(90,315,690,585),'StartMenu',['主菜单 · timeScale = 1'],BLUE)
    card(d,(900,315,1500,585),'SampleScene',['游戏 HUD 与交互'],TEAL)
    card(d,(1710,315,2710,585),'PausePanel',['Esc → 暂停 · timeScale = 0'],PURPLE)
    line(d,[(695,450),(888,450)],BLUE)
    txt(d,(790,394),'StartGame()',32,BLUE,True,anchor='mm')
    txt(d,(790,507),'LoadScene',29,MUTED,anchor='mm')
    line(d,[(1505,450),(1698,450)],PURPLE)
    txt(d,(1600,395),'Esc',32,PURPLE,True,anchor='mm')
    # Settings branches
    card(d,(90,780,690,1070),'SettingsPanel',['主菜单设置 · Back 返回'],BLUE)
    card(d,(1710,780,2710,1070),'SettingsPanel',['暂停设置 · Back 返回'],PURPLE)
    line(d,[(390,590),(390,765)],BLUE)
    line(d,[(510,765),(510,600)],TEAL)
    line(d,[(2090,595),(2090,765)],PURPLE)
    line(d,[(2260,765),(2260,595)],TEAL)
    txt(d,(115,695),'设置 / 返回',32,MUTED)
    txt(d,(1805,695),'设置 / 返回（仍保持暂停）',32,MUTED)
    panel(d,(900,780,1500,1070),fill=PALE_TEAL,outline='#B4DED7')
    txt(d,(1200,840),'继续游戏',52,TEAL,True,anchor='mt')
    txt(d,(1200,940),'ResumeGame()',36,INK,anchor='mt')
    txt(d,(1200,1000),'timeScale = 1',35,MUTED,anchor='mt')
    line(d,[(1710,555),(1600,555),(1600,930),(1515,930)],TEAL)
    line(d,[(1190,765),(1190,605)],TEAL)
    panel(d,(90,1190,2710,1530),fill=PALE_AMBER,outline='#EACB96')
    txt(d,(140,1240),'异常清理与复核',50,'#9B681E',True)
    txt(d,(145,1345),'退出暂停对象 / 切换场景：OnDisable 将 timeScale 恢复为 1',39,INK)
    txt(d,(145,1430),'复测路径：进入 → 操作 → 返回 → 再次进入；检查面板可见性与按钮响应',38,MUTED)
    save(im,'图9-8 主菜单与暂停菜单完整导航流程.png')

def fig9():
    im,d=base('项目实训成果包结构','围绕四类 Canvas 整理配置、运行与复测证据')
    panel(d,(870,440,1940,1050),fill=PALE_TEAL,outline='#A9D9D2',radius=35,width=4)
    txt(d,(1405,498),'可运行的 UI 场景',59,TEAL,True,anchor='mt')
    for i,s in enumerate(['StartMenuCanvas','GameCanvas','PauseMenuCanvas','GuideDialogueCanvas + AlertCanvas']):
        panel(d,(935,595+i*98,1875,675+i*98),fill=WHITE,outline='#C7E2DD',radius=18,shadow=False)
        txt(d,(1405,635+i*98),s,39,INK,True,anchor='mm')
    cards=[
        ((90,335,760,625),'01 层级与绑定',['Hierarchy 截图','Inspector 字段清单'],BLUE),
        ((90,750,760,1040),'02 逻辑与流程',['脚本事件与按钮导航','timeScale 状态记录'],PURPLE),
        ((2050,335,2710,625),'03 运行与适配',['16:9 / 4:3 / 超宽','HUD · 世界空间提示'],TEAL),
        ((2050,750,2710,1040),'04 测试与问题',['测试矩阵 · 复现步骤','修正内容 · 复测结论'],AMBER),
    ]
    for r,title,rows,c in cards: card(d,r,title,rows,c)
    line(d,[(765,480),(860,480)],BLUE)
    line(d,[(765,900),(860,900)],PURPLE)
    line(d,[(1945,480),(2040,480)],TEAL)
    line(d,[(1945,900),(2040,900)],AMBER)
    panel(d,(90,1190,2710,1510),fill=PALE_AMBER,outline='#EACB96')
    txt(d,(140,1230),'05 复核与回退',50,'#9F681D',True)
    txt(d,(150,1330),'工程副本 → 对照截图核对配置 → 修复后复测 → 保留可回退版本',42,INK)
    txt(d,(150,1410),'成果包建议目录：01_层级绑定 / 02_脚本流程 / 03_运行截图 / 04_测试记录 / 05_复核回退',35,MUTED)
    save(im,'图9-9 项目实训成果包结构.png')

for f in (fig1,fig2,fig3,fig4,fig5,fig6,fig7,fig8,fig9):
    f()
print('created',len(list(OUT.glob('图9-*.png'))),'figures in',OUT)
