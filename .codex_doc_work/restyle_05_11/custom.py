from drawing import *

def fig6_3():
    im,d=canvas(2460)
    photo(im,d,'sample-05-EnergyShard.png',(100,60,1430,550),'EnergyShard 工程场景',crop=(300,850,2900,1550))
    photo(im,d,'sample-10-Mailbox.png',(1570,60,2900,550),'Guide／Mailbox 工程场景',crop=(500,250,2700,1250))
    card(d,(100,590,1430,740),'自动收集 · 无需按键',active=True,ts=74)
    card(d,(1570,590,2900,740),'主动交互 · 按 E 触发',active=True,ts=74)
    left=[('01 进入触发区','Player 接触 EnergyShard 的 Trigger'),
          ('02 防重复并恢复','hasBeenCollected = true\n能量 +25，上限 100'),
          ('03 关闭碰撞体','禁用所有 Collider2D，阻止二次触发'),
          ('04 播放与移除','Animator Collect\n0.5 秒后 Destroy')]
    right=[('01 记录候选','InteractionSensor 内的\nPlayerInteractor 收集目标'),
           ('02 按下 E','PlayerInputReader\n发出 InteractPressed'),
           ('03 选择最近目标','跳过失效对象与\nCanInteract = false 的目标'),
           ('04 调用交互','CurrentTarget.Interact(this)\n由目标处理动画')]
    for x,steps in [(100,left),(1570,right)]:
        for i,(a,b) in enumerate(steps):
            y=800+i*355;card(d,(x,y,x+1330,y+290),a,b,ts=70,bs=56)
            if i<3:arrow(d,[(x+665,y+296),(x+665,y+349)])
    note(d,2460,'防重复：EnergyShard 使用 hasBeenCollected 并关闭 Collider；交互目标检查 CanInteract。')
    save(im,'6-3')

def fig7_5():
    im,d=canvas(2460)
    photo(im,d,'sample-01-Guide.png',(100,60,1430,590),'Guide 与 Player',crop=(850,280,2350,1200))
    photo(im,d,'sample-02-NPC.png',(1570,60,2900,590),'Citizen1／2／3',crop=(700,1150,2450,1790))
    card(d,(100,650,1430,1130),'Guide · 可交互 NPC',[
        'CircleCollider2D：Is Trigger','GuideInteraction → IInteractable','Animator：Greet／Speak（Trigger）'],True,ts=70,bs=56)
    card(d,(100,1190,1430,2210),'Dialogue Lines（4 句）',[
        '1 你好，年轻的邮差！欢迎来到星跃驿站。',
        '2 这封信要送到山坡另一侧那座亮着蓝灯的邮箱。',
        '3 前面的平台很高，可以借助喷气口和滑翔能力通过。',
        '4 沿着星屑指引前进吧，祝你投递顺利！'],ts=70,bs=56)
    data=[('Citizens · 共用脚本','Citizen1／Citizen2／Citizen3\nCitizenWanderController'),
          ('动画','各自 Controller\nBool：IsWandering'),
          ('游走范围','出生点左右各 2.5\n青色 Gizmo 线'),
          ('物理','Kinematic · Gravity 0\nCollider 禁用'),
          ('显示','SpriteRenderer\nSorting Order = -5')]
    for i,(a,b) in enumerate(data):
        y=650+i*320;card(d,(1570,y,2900,y+280),a,b,i==0,ts=68,bs=54)
    note(d,2460,'组件与参数来自现有场景和脚本；完整对话与 Citizen 动作可在 Unity 中复查。')
    save(im,'7-5')

def fig7_6():
    im,d=canvas(2180)
    data=[('机械鸟',['AutomatonBirdController','Animator：State 整数','AttackArea／Attack Collider']),
          ('危险机关',['SpikeTrap／VentTrap','DamageArea：有效期启用','Fan：Active／Shutdown']),
          ('辅助机关',['BlowMachineController','CapsuleCollider2D：Trigger','Weak／Heavy 风区']),
          ('NPC 与投递',['Guide：IInteractable','Citizen1／2／3 游走','Mailbox：Deliver'])]
    for i,(a,b) in enumerate(data):
        x=90+i*735;card(d,(x,60,x+615,620),a,b,ts=65,bs=52)
        arrow(d,[(x+307,628),(x+307,770)])
    frame(d,(90,785,2910,1515),True)
    text(d,(130,800,2870,940),'SampleScene · 可运行场景',78)
    photo(im,d,'sample-ui.png',(160,970,1480,1450),crop=(450,350,2650,1500))
    card(d,(1560,970,2840,1450),'场景复核顺序',[
        '1 组件与 Collider 引用','2 Animator 参数与状态切换','3 触发范围、伤害窗口与风向'],ts=68,bs=56)
    for x in [765,2235]:arrow(d,[(x,1682),(x,1525)])
    card(d,(90,1700,1430,2110),'PlayerMotor',['移动／跳跃／滑翔状态','接收风力、伤害与能量恢复'],ts=72,bs=58)
    card(d,(1570,1700,2910,2110),'PlayerInteractor',['感应目标并选择最近对象','调用 Guide／Mailbox 的 Interact()'],ts=72,bs=58)
    save(im,'7-6')

def fig8_1():
    im,d=canvas(2310);x0=1000;step=220
    card(d,(90,60,820,230),'游戏事件',active=True,ts=72)
    card(d,(910,60,2910,230),'共同时间轴（事件顺序示意）',active=True,ts=72)
    for k in range(9):text(d,(x0+k*step-70,250,x0+k*step+70,350),f't{k}',60)
    rows=[('Jumped','跳跃：单次动作',1,None,'PlayOneShot'),
          ('GlideStateChanged','滑翔：进入 → 离开',2,5,'Play'),
          ('HealthChanged','受伤：生命值下降',3,None,'PlayOneShot'),
          ('AlertChanged','机械鸟：进入警觉',4,None,'Play'),
          ('ActiveChanged','vent：有效 → 结束',6,8,'Play')]
    for i,(a,b,start,stop,method) in enumerate(rows):
        y=380+i*300
        card(d,(90,y,820,y+260),a,b,ts=61,bs=54)
        frame(d,(910,y,2910,y+260))
        for k in range(9):
            x=x0+k*step;d.line((x,y+10,x,y+250),fill=LINE,width=2)
        sx=x0+start*step;ex=x0+stop*step if stop else min(sx+520,2860)
        text(d,(sx-90,y+15,sx+150,y+100),'true' if stop else ('生命下降' if i==2 else '触发'),51,BLUE)
        d.ellipse((sx-14,y+102,sx+14,y+130),fill=BLUE)
        d.line((sx,y+130,sx,y+162),fill=BLUE,width=5)
        frame(d,(sx,y+160,ex,y+245),True)
        text(d,(sx+10,y+163,ex-10,y+242),method,50)
        if stop:
            text(d,(ex-120,y+15,ex+120,y+100),'false',51,BLUE)
            d.ellipse((ex-14,y+102,ex+14,y+130),fill=BLUE)
            d.line((ex,y+130,ex,y+162),fill=BLUE,width=5)
            frame(d,(ex-115,y+153,ex+115,y+253),True)
            text(d,(ex-105,y+161,ex+105,y+245),'Stop',50)
    for i,(a,b) in enumerate([('事件短音','PlayOneShot'),('空间短音','Play 后销毁'),('状态循环','Play → Stop')]):
        x=90+i*975;card(d,(x,1930,x+850,2170),a,b,ts=62,bs=54)
    text(d,(100,2190,2900,2300),'时间点仅说明事件顺序，并非实测秒数。',52)
    save(im,'8-1')

def fig8_4():
    im,d=canvas(2400)
    for i,(a,b) in enumerate([('声音需求表','玩法事件 · 优先级 · 循环'),('AI 提示词','事件 · 材质 · 时长 · 禁止项'),('WAV 原始副本','素材来源与授权记录')]):
        x=100+i*975;card(d,(x,60,x+850,390),a,b,ts=70,bs=54)
        if i<2:arrow(d,[(x+860,225),(x+965,225)])
    arrow(d,[(2475,400),(2475,460),(525,460),(525,520)])
    # The three columns keep work files, runnable scenes and events distinct.
    card(d,(100,535,950,760),'Unity 工程工作副本',active=True,ts=67)
    card(d,(1075,535,1925,760),'可运行场景',active=True,ts=74)
    card(d,(2050,535,2900,760),'事件与播放逻辑',active=True,ts=70)
    card(d,(100,830,950,1260),'Assets/Art/Audio/',['BGM／SFX','Audio_Catalog.csv'],ts=64,bs=58)
    arrow(d,[(525,1270),(525,1370)])
    card(d,(100,1380,950,1720),'Unity AudioClip','导入后的声音资源',ts=70,bs=56)
    card(d,(1075,830,1925,1260),'StartMenu','菜单 BGM 与界面反馈',ts=74,bs=58)
    card(d,(1075,1380,1925,1720),'SampleScene','玩家、交互、机械鸟与机关',ts=74,bs=56)
    card(d,(2050,830,2900,1260),'GameAudioController',['AudioSource','Play／Stop'],ts=65,bs=56)
    card(d,(2050,1380,2900,1720),'事件脚本','PlayerMotor／VentTrap 等',ts=74,bs=54)
    arrow(d,[(2475,1370),(2475,1270)])
    arrow(d,[(960,1550),(1065,1550)]);arrow(d,[(2040,1550),(1935,1550)])
    arrow(d,[(1500,1730),(1500,1860)])
    card(d,(100,1875,2900,2040),'运行证据',active=True,ts=74)
    for i,(a,b) in enumerate([('测试记录','13 条运行路径'),('截图与试听','触发 · 空间 · 停止'),('问题复测','音量与重叠修正')]):
        x=100+i*975;card(d,(x,2100,x+850,2340),a,b,ts=70,bs=54)
    save(im,'8-4')

def fig9_1():
    im,d=canvas(2220)
    card(d,(90,60,1430,250),'Screen Space · Overlay',active=True,ts=72)
    card(d,(1570,60,2910,250),'World Space · 跟随对象',active=True,ts=72)
    card(d,(90,320,1430,760),'StartMenu／StartMenuCanvas',[
        '标题 · MainMenuPanel · SettingsPanel','Sorting Order 100'],ts=66,bs=58)
    card(d,(90,820,1430,1410),'SampleScene／GameCanvas',[
        'HealthPanel（五颗爱心）· 滑翔能量 · 碎片','InteractionPromptController · GameOverPanel',
        'Screen Space Overlay','Sorting Order 100'],ts=66,bs=56)
    card(d,(90,1470,1430,1940),'SampleScene／PauseMenuCanvas',[
        'PausePanel · SettingsPanel','Screen Space Overlay','Sorting Order 1000'],ts=66,bs=56)
    card(d,(1570,320,2910,760),'GuideDialogueCanvas',[
        'NPCDialogueUI → DialoguePanel／DialogueText','World Space · Sorting Order 200'],ts=70,bs=56)
    card(d,(1570,820,2910,1260),'AlertCanvas',[
        'EnemyAlertUI → AlertIcon','World Space · Sorting Order 210'],ts=74,bs=58)
    card(d,(1570,1320,2910,1940),'数据与事件来源',[
        'PlayerHealth → PlayerHealthUI','PlayerMotor → GlideEnergyUI',
        'PlayerCollectibles → EnergyShardCounterUI','PlayerInteractor → InteractionPromptUI'],True,ts=72,bs=56)
    note(d,2220,'屏幕界面固定显示；世界空间 UI 随 Guide 和机械鸟移动。字段引用按对象逐项绑定。')
    save(im,'9-1')

def fig9_2():
    im,d=canvas(1960)
    photo(im,d,'sample-ui.png',(90,60,1460,790),'工程运行截图：左上 HUD',crop=(0,0,1650,595))
    photo(im,d,'sample-gameover-ui.png',(90,850,1460,1660),'工程运行截图：GameOver',crop=(500,240,2700,1450))
    card(d,(1570,60,2910,790),'Hierarchy（配置示意）',[
        'GameCanvas','HealthPanel · 左上角锚点','Heart1 · Heart2 · Heart3 · Heart4 · Heart5'],True,ts=74,bs=58)
    card(d,(1570,850,2910,1660),'PlayerHealthUI（绑定示意）',[
        'Player Health → Player／PlayerHealth','Heart Images [0..4] → Heart1…Heart5',
        'Game Over Panel → GameOverPanel','GameOverPanel 初始关闭','生命归零时显示'],ts=72,bs=58)
    note(d,1960,'验证要点：五颗爱心同步变化；游戏结束面板默认隐藏。')
    save(im,'9-2')

def fig9_3():
    im,d=canvas(2480)
    photo(im,d,'sample-01-Guide.png',(90,60,1430,650),'工程场景：Guide 附近',crop=(700,410,2300,1330))
    photo(im,d,'sample-10-Mailbox.png',(1570,60,2910,650),'工程场景：Mailbox 附近',crop=(650,370,2450,1390))
    card(d,(90,730,1260,2160),'Hierarchy 与字段',[
        'GameCanvas／InteractionPromptController','PromptPanel：E 图标 + PromptText',
        'Interactor → PlayerInteractor','Prompt Panel → PromptPanel','Prompt Text → PromptText'],True,ts=70,bs=62)
    for i,(a,b) in enumerate([('01 当前可交互目标','Guide：交谈／Mailbox：投递'),
                             ('02 世界坐标与高度偏移','target.position + Vector3.up × 1.6'),
                             ('03 主摄像机转换','Camera.main.WorldToScreenPoint'),
                             ('04 更新提示位置','promptPanel.position = 屏幕坐标')]):
        y=730+i*370;card(d,(1430,y,2910,y+300),a,b,ts=70,bs=58)
        if i<3:arrow(d,[(2170,y+308),(2170,y+362)])
    note(d,2480,'TargetChanged 判定目标可交互时显示提示；工程场景截图仅用于说明对象位置。')
    save(im,'9-3')

def fig9_4():
    im,d=canvas(2020)
    photo(im,d,'sample-01-Guide.png',(90,60,1430,650),'工程场景：Guide',crop=(800,480,2300,1250))
    photo(im,d,'sample-09-Automaton_Bird.png',(1570,60,2910,650),'工程场景：机械鸟',crop=(600,500,2500,1450))
    card(d,(90,730,1430,1550),'GuideDialogueCanvas（配置示意）',[
        'Guide 头顶 · World Space','Scale 0.01／Sorting Order 200',
        'NPCDialogueUI → GuideInteraction','DialoguePanel 默认隐藏','交谈时显示气泡'],ts=68,bs=58)
    card(d,(1570,730,2910,1550),'AlertCanvas（配置示意）',[
        '机械鸟头顶 · World Space','Sorting Order 210','EnemyAlertUI → AutomatonBirdController',
        'AlertIcon 随警觉状态启用／隐藏'],ts=70,bs=58)
    for x,name,lab in [(90,'UI_DialogueBubble.png','对话气泡'),(1570,'UI_AlertIcon.png','警觉图标')]:
        frame(d,(x,1610,x+1340,1800),True)
        a=Image.open(ROOT/'Assets/Art/UI/Gameplay'/name).convert('RGBA');a.thumbnail((160,160))
        im.paste(a,(x+350+(160-a.width)//2,1625+(160-a.height)//2),a)
        text(d,(x+570,1630,x+1250,1780),lab,68)
    note(d,2020,'两种头顶 UI 均使用 World Space Canvas；项目图标在此放大展示。')
    save(im,'9-4')

def fig9_5():
    im,d=canvas(2290)
    photo(im,d,'startmenu-ui.png',(90,60,1540,1920),'工程运行截图：开始菜单',crop=(400,0,2800,1550))
    card(d,(1670,60,2910,1190),'Hierarchy（配置示意）',[
        'StartMenuCanvas','GameTitle','MainMenuPanel','StartGameButton · SettingsButton',
        'QuitGameButton','SettingsPanel（初始关闭）'],True,ts=72,bs=62)
    card(d,(1670,1260,2910,1920),'场景设置',[
        'Screen Space Overlay','Sorting Order 100','EventSystem：','InputSystemUIInputModule'],ts=74,bs=60)
    for i,(a,b) in enumerate([('开始游戏','→ SampleScene'),('设置','→ SettingsPanel'),('退出游戏','→ QuitGame()')]):
        x=90+i*975;card(d,(x,2010,x+850,2230),a,b,active=True,ts=68,bs=54)
    save(im,'9-5')

def fig9_6():
    im,d=canvas(2340)
    photo(im,d,'sample-pause-ui.png',(90,60,1540,1870),'工程运行截图：暂停状态',crop=(380,0,2820,1450))
    card(d,(1670,60,2910,1200),'Hierarchy（配置示意）',[
        'PauseMenuCanvas','PausePanel：全屏半透明遮罩','PauseCard',
        'ResumeButton · SettingsButton · QuitButton','SettingsPanel（初始关闭）'],True,ts=72,bs=62)
    card(d,(1670,1270,2910,1870),'控制器引用（配置示意）',[
        'Pause Panel → PausePanel','Settings Panel → SettingsPanel','Settings Menu → SettingsMenu',
        'Esc／继续：Time.timeScale 0 ↔ 1'],ts=68,bs=60)
    card(d,(90,1980,2910,2280),'覆盖顺序',[
        'GameCanvas 100 → PauseMenuCanvas 1000','PauseMenuCanvas 显示在上层'],True,ts=74,bs=60)
    save(im,'9-6')

def fig9_7():
    im,d=canvas(2440)
    photo(im,d,'startmenu-settings.png',(90,60,1430,1760),'工程运行截图：设置面板',crop=(400,220,2800,1570))
    card(d,(1570,60,2910,1000),'控件与回调（绑定示意）',[
        'ResolutionDropdown','On Value Changed(int) → SetResolution',
        'MusicVolumeSlider + VolumeValue','On Value Changed(float) → SetMusicVolume',
        'BackButton → CloseSettings()'],True,ts=72,bs=60)
    card(d,(1570,1070,2910,1760),'SettingsMenu 字段',[
        'Previous Panel：MainMenuPanel／PausePanel','Settings Panel：当前场景的 SettingsPanel',
        '音量值：AudioListener.volume + PlayerPrefs'],ts=72,bs=60)
    card(d,(90,1850,2910,2020),'两个入口，共用 SettingsMenu 脚本',active=True,ts=74)
    card(d,(90,2080,1430,2360),'开始菜单入口','开始菜单 → 设置 → 返回开始菜单',ts=70,bs=58)
    card(d,(1570,2080,2910,2360),'暂停菜单入口','暂停菜单 → 设置 → 返回暂停菜单',ts=70,bs=58)
    save(im,'9-7')

def fig9_8():
    im,d=canvas(2320)
    pos=[(90,90,900,450),(1095,90,1905,450),(2100,90,2910,450)]
    for r,a,b in zip(pos,['StartMenu','SampleScene','PausePanel'],[
        '主菜单 · timeScale = 1','游戏 HUD 与交互','Esc 暂停 · timeScale = 0']):card(d,r,a,b,True,ts=74,bs=56)
    arrow(d,[(910,270),(1085,270)]);arrow(d,[(1915,270),(2090,270)])
    text(d,(920,80,1070,220),'开始',50);text(d,(1920,80,2080,220),'Esc',52)
    card(d,(90,800,900,1190),'SettingsPanel','主菜单设置 · Back 返回',ts=69,bs=56)
    card(d,(2100,800,2910,1190),'SettingsPanel','暂停设置 · Back 返回\n保持 timeScale = 0',ts=69,bs=56)
    for xa,xb in [(390,600),(2400,2610)]:
        arrow(d,[(xa,460),(xa,790)]);arrow(d,[(xb,790),(xb,460)])
    text(d,(415,540,575,740),'设置\n返回',56)
    text(d,(2425,540,2585,740),'设置\n返回',56)
    card(d,(1095,800,1905,1190),'继续游戏',['ResumeGame()','timeScale = 1'],True,ts=74,bs=58)
    arrow(d,[(2090,410),(2000,410),(2000,995),(1915,995)])
    arrow(d,[(1500,790),(1500,460)])
    card(d,(90,1340,2910,1690),'异常清理与时间恢复',[
        '退出暂停对象／切换场景时','OnDisable 将 timeScale 恢复为 1'],ts=74,bs=62)
    card(d,(90,1780,2910,2220),'导航复测',[
        '进入 → 操作 → 返回 → 再次进入','检查面板可见性、按钮响应与时间状态'],ts=74,bs=62)
    save(im,'9-8')

def fig9_9():
    im,d=canvas(2300)
    cards=[((90,60,1430,460),'01 层级与绑定',['Hierarchy 截图','Inspector 字段清单']),
           ((1570,60,2910,460),'02 逻辑与流程',['脚本事件与按钮导航','timeScale 状态记录']),
           ((90,1420,1430,1820),'03 运行与适配',['16:9／4:3／超宽','HUD 与世界空间提示']),
           ((1570,1420,2910,1820),'04 测试与问题',['测试矩阵与复现步骤','修正内容与复测结论'])]
    for r,a,b in cards:card(d,r,a,b,ts=74,bs=62)
    for x in [760,2240]:
        arrow(d,[(x,470),(x,610)]);arrow(d,[(x,1250),(x,1410)])
    card(d,(90,625,2910,1235),'可运行的 UI 场景',[
        'StartMenuCanvas','GameCanvas','PauseMenuCanvas','GuideDialogueCanvas + AlertCanvas'],True,ts=80,bs=66)
    card(d,(90,1900,2910,2240),'05 复核与回退',[
        '工程副本 → 对照截图核对配置 → 修复后复测 → 保留可回退版本',
        '目录：层级绑定／脚本流程／运行截图／测试记录／复核回退'],ts=74,bs=56)
    save(im,'9-9')

def render_custom():
    for f in [fig6_3,fig7_5,fig7_6,fig8_1,fig8_4,fig9_1,fig9_2,fig9_3,fig9_4,fig9_5,fig9_6,fig9_7,fig9_8,fig9_9]:f()
