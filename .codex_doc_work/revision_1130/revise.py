from pathlib import Path
from zipfile import ZipFile
from io import BytesIO
from copy import copy
from hashlib import sha256
from lxml import etree as E
import json,re

WORK=Path(__file__).resolve().parent
SOURCE=Path('E:/写教材/1110样章')
W='{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'
R='{http://schemas.openxmlformats.org/officeDocument/2006/relationships}'
P='{http://schemas.openxmlformats.org/package/2006/relationships}'
XML_SPACE='{http://www.w3.org/XML/1998/namespace}space'

def nodes(p):
    return [n for n in p.iter(W+'t') if next(n.iterancestors(W+'p')) is p]

def content(p):
    return ''.join(n.text or '' for n in nodes(p))

def put(p,start,end,value):
    if start==end:
        raise ValueError('Use a nonempty match')
    offset=0
    for node in nodes(p):
        old=node.text or ''
        stop=offset+len(old)
        if offset<end and stop>start:
            node.text=old[:max(0,start-offset)]+(value if offset<=start<stop else '')+old[min(len(old),end-offset):]
            node.set(XML_SPACE,'preserve')
        offset=stop

def patch(paras,before,after,at=None,count=1):
    matches=[]
    for p in paras:
        t=content(p)
        if at is None or t.startswith(at):
            matches.extend((p,m.span()) for m in re.finditer(re.escape(before),t))
    assert len(matches)==count,(before,at,len(matches),[content(p)[:180] for p,_ in matches])
    for p,(a,b) in reversed(matches):
        put(p,a,b,after)

def line(paras,start,value):
    [p]=[p for p in paras if content(p).startswith(start)]
    put(p,0,len(content(p)),value)

def append(paras,start,value):
    [p]=[p for p in paras if content(p).startswith(start)]
    t=content(p)
    put(p,len(t)-1,len(t),t[-1]+value)

def replace_figure(doc, rels, caption, png, preceding=1):
    [cap]=[p for p in doc.iter(W+'p') if re.sub(r'\s+','',content(p)).startswith(caption)]
    candidate=cap.getprevious()
    for _ in range(preceding-1):
        candidate=candidate.getprevious()
    if candidate is None or not any(E.QName(n).localname in ('blip','imagedata') for n in candidate.iter()):
        # Chapter 3 has the figure and its caption in a small layout table.
        table=next(cap.iterancestors(W+'tbl'),None)
        if table is not None:
            candidate=table
        else:
            candidate=cap
            while candidate is not None and not any(E.QName(n).localname in ('blip','imagedata') for n in candidate.iter()):
                assert not content(candidate).strip() or candidate is cap
                candidate=candidate.getprevious()
    [ref]=[n for n in candidate.iter() if E.QName(n).localname in ('blip','imagedata')]
    rid=ref.get(R+'embed') or ref.get(R+'id')
    assert sum(rid in n.attrib.values() for n in doc.iter())==1
    [rel]=[e for e in rels if e.get('Id')==rid]
    target=rel.get('Target')
    name=target.lstrip('/') if target.startswith('/') else 'word/'+target
    assert name.endswith('.png'),name
    return name,(WORK/png).read_bytes()

def revise(ch,ps,doc):
    change=lambda a,b,at=None,count=1:patch(ps,a,b,at,count)
    setline=lambda a,b:line(ps,a,b)
    add=lambda a,b:append(ps,a,b)
    if ch==1:
        change('RTTCCF','RTCCF')
        change('只有经过Unity运行测试的结果，才能作为项目成果的一部分','进入工程实现阶段后，功能成果须经Unity运行验证。本章交付创意方案与可行性分析')
        change('提交Unity工程、概念文档、资源清单、测试记录与演示视频。','本章提交概念文档与过程记录。Unity工程、测试记录和演示视频留到后续开发阶段。')
        change('至少包含3轮提示词','至少包含3轮提示词（首次生成及两次定向追问）')
        change('至少保留3轮提示词及AI输出摘要','至少保留首次生成和两次定向追问的提示词及AI输出摘要')
    if ch==2:
        setline('步骤2：观察对象选择与属性联动','步骤2：观察对象选择与属性联动。在Hierarchy中选中Main Camera、场景中的2D光源（如有）或其他游戏对象，观察Scene中的选中框及Inspector中的组件和参数变化（见图2-13）。')
        setline('步骤3：建立父子对象关系','步骤3：建立父子对象关系。将上一步带Sprite Renderer的Player暂改名为PlayerVisual。在Gameplay下创建一个名为Player的空对象，并将PlayerVisual拖到Player下，保持子对象本地位置为(0, 0, 0)。移动Player，观察子对象随父对象移动（见图2-24）。后续刚体和碰撞体添加到Player根对象。')
        setline('步骤2：比较本地坐标与世界坐标','步骤2：比较本地坐标与世界坐标。选中PlayerVisual并记录Inspector显示的本地Position。移动父对象Player后，再观察子对象的Position和Scene位置。若本地Position不变但画面中的位置随父对象移动，就说明本地坐标以父对象为参照（见图2-27）。')
        change('GameObject的父子层级关系','Player与PlayerVisual的层级示意',at='图2-24')
        change('父子对象的Transform继承关系','父对象移动前后的坐标对照',at='图2-27')
        change('选中Player、BG或Ground等Sprite对象','选中PlayerVisual、BG或Ground等带Sprite Renderer的对象')
        change('Player根对象负责Rigidbody2D、Collider2D和控制脚本','Player根对象负责Rigidbody2D和Collider2D，后续的角色控制脚本也挂在根对象')
        change('《太空垃圾回收》Unity 2D项目开发过程记录日志示例','《太空垃圾回收》Unity 2D项目开发过程记录示例')
        add('项目基本信息用于','本日志示范本章练习的记录方法。Debris及计分脚本属于后续可增加的内容。')
        for a,b in [('pref_PlayerShip','pref_Player'),('pref_Platform','pref_Ground'),('PlayerShip','Player'),('PlayerMovement2D、DebrisCollector','PlayerController、DebrisCollector（后续）'),('PlayerMovement脚本','PlayerController（后续）'),('玩家所控制的主体','玩家根对象'),('玩家角色外观','玩家角色外观')]:
            if a!=b:
                for p in ps:
                    if a in content(p):
                        for m in reversed(list(re.finditer(re.escape(a),content(p)))):
                            put(p,*m.span(),b)
        for p in ps:
            if content(p)=='Platform': put(p,0,8,'Ground')
            if content(p)=='玩家角色外观':
                row=next(p.iterancestors(W+'tr'))
                target=row.find(W+'tc').find(W+'p')
                assert content(target)=='Player'
                put(target,0,6,'PlayerVisual')
        change('BG_Space、StarLayer、Decoration','BG、Ground、Decoration')
        change('游戏背景与装饰','游戏背景、落脚平台与装饰')
        change('Player、Platform、Debris','Player、Debris（后续）')
        change('玩家、平台、可回收太空垃圾','玩家与可交互对象')
        change('环境装饰放入Environment，角色、平台和可交互对象放入Gameplay','背景、平台和装饰放入Environment，角色与可交互对象放入Gameplay')
        change('再放置一个或多个平台对象（如天空背景Sky）','再将一个或多个Ground平台放入Environment')
        change('场景层级中的单个Platform对象','场景层级中的单个Ground对象')
        add('任务小结：完成本任务后，学习者应能够在2D URP','本章练习采用Player与PlayerVisual分层。后续《星跃邮差》配套工程的Player根对象直接挂载SpriteRenderer和Animator，并使用InteractionSensor子对象检测互动。')
    if ch==3:
        change('在能量有限且平台不断变化的条件下投递信件，从而解锁新的航线与岛屿故事。','借助风区和能量补给到达邮箱，按E确认一次投递。')
        change('观察路线—选择落点—移动与跳跃—收集能量—完成投递—获得评价与新路线','观察路线—选择落点—移动与跳跃—收集能量并滑翔—到达邮箱并按E—获得投递反馈')
        add('《星跃邮差》的核心循环可概括为','路线解锁、星级、信件完整度、检查点和正式结算可另列为扩展设计。')
        change('移动视角、查看目标','观察画面与目标')
        change('路线标记、目标距离','可见平台与投递点')
        change('投递与解锁','投递')
        change('确认投递并选择下一关','在可交互范围内按E')
        change('结算并检查解锁条件','触发一次投递事件')
        change('星级、地图节点、剧情片段','投递动画与声音')
        change('失败后3秒内重新开始','原型测试目标：失败后3秒内可再次操作')
        change('施加向上速度并消耗跳跃机会','施加向上的速度')
        change('角色在空中按住滑翔键且能量大于0','能量大于0时，起跳后松开再按住Space；直接走出平台时可在空中按住Space')
        change('危险区失败','危险与失去生命',count=2)
        change('角色进入云层下方危险区','接触生效的伤害区域')
        change('回到最近检查点','符合伤害间隔时扣血；生命耗尽时冻结玩法')
        change('画面淡出、失败原因、快速重试','爱心减少；生命耗尽时显示失败提示')
        change('信件完整度','信件完整度（扩展）',at='信件完整度')
        change('角色携带信件进入正确投递区','进入邮箱互动范围且尚未投递，按E确认')
        change('记录时间和完整度并结算','发出投递事件并禁止重复投递')
        change('星级、祝贺动画、新路线提示','角色与邮箱动画、投递音效')
        change('能量耗尽还是信件损坏','掉入危险区还是其他原因')
        change('将蓝色信件投递到钟塔邮箱，并保持完整度不低于60%','到达指定邮箱，按E完成一次投递')
        change('投递1封蓝色信件，完整度≥60%','到达指定邮箱，按E完成一次投递')
        change('目标距离、信件完整度、能量条','邮箱互动提示和滑翔能量条')
        change('收件人回应、星级评价、邮路亮起','投递动画和音效；星级与邮路变化可另做扩展')
        add('任务流程与剧情信息应并行推进','本节的委托对话、后续剧情和路线奖励用于策划示范，可按首版范围选用。')
        change('这一规则同时解释了能量收集、投递目标和关卡解锁','这一规则解释了能量收集和投递目标，也可用于构思后续路线。路线解锁属于扩展设计'.rstrip('。'))
        change('日期与版本、辅助任务','版本、辅助任务')
        change('重试时间、退出意愿、口头反馈','重试耗时、是否主动重试、口头反馈')
        change('平均重试≤3秒且无中途退出','重试耗时和继续意愿分开记录。示例标准为平均重试不超过3秒，且至少4人主动重试')
        change('失败后愿意继续','失败后能快速重试，且玩家愿意继续')
        add('验证结论必须进入文档','记录示例：若试玩者把能量晶体误认为投递目标，先记下误认的次数和位置，再修改邮箱的轮廓或目标提示中的一项，并沿同一路线复测。')
    if ch==4:
        add('接着应制作角色的动作关键帧','制作三视图时，以同一比例、脚底基线和服装设定绘制正面、侧面、背面。对齐头顶、肩线和邮袋位置，再检查关键动作中装备是否保持一致。图中的正面和背面轮廓是定位示意，实训时需补成完整设定。')
        setline('场景资源应按照前景、中景和背景分层','按画面深度区分前景、中景和背景，再按用途导出素材。图4-6分别展示远景、可玩平台、交互物和近景装饰。平台和邮箱可出现在同一画面深度，进入Unity后仍可分别配置碰撞和交互。')
        change('状态差异应同时体现在形状或明暗上，不能仅靠颜色区分。','状态差异至少要用形状或明暗中的一种提供额外线索，便于玩家在不依赖色相时识别。')
        change('任务目标与结算','任务目标与投递反馈')
        change('造成失败或信件损坏','对角色造成伤害；信件损坏可作为扩展')
        change('未激活／已投递','待投递／已投递')
    if ch==5:
        change('从菜单进入并确认角色可操作','练习场景直接运行；配套场景也可由菜单进入')
        change('角色与HUD初始化','角色可操作；已接入HUD时检查初始化')
        change('操作提示、能量显示','先看路线和操作反馈；能量显示按接入情况检查')
        change('能量与计数更新，受伤规则生效','能量更新；另行接入时检查计数与受伤')
        change('失败后可从起点重试','可重新运行场景从起点测试')
        change('只有在已经实现检查点与重生时，才安排中途恢复节点；其余方案从起点重试。','可设置无危险的缓冲段。中途重生只在实现了检查点时使用，其余方案从起点重试。')
        change('完成起点、教学、练习、组合、测试、恢复和投递节点。','安排起点、教学、练习、组合挑战、安全缓冲段和投递终点。')
        change('调整轮廓与位置','只调整位置，保持轮廓不变')
        change('检查点后仍回到起点','扩展示例：通过检查点后仍回到起点')
    if ch==6:
        change('本项目严格使用当前工程配置。','本项目以配套工程为参考，单独复现基础交互。')
        change('生命值、HUD及投递在后续项目中接入','完整配套场景已有生命值、HUD及投递，相关接入在后续项目讲解')
        change('打开Assets/Scenes/SampleScene。','打开Assets/Scenes/SampleScene观察已有对象。核对配套场景时直接检查现有组件。跟做创建步骤时，新建空测试场景，或在副本中只补缺少的对象。')
        change('能按照现有Hierarchy添加Player、InteractionSensor、EnergyShard和InteractionDemo。','能按Hierarchy配置Player、InteractionSensor和EnergyShard，并用教学测试对象InteractionDemo验证按键交互。')
        change('Base Layer包含Idle、Move、Jump、Fall、Glide和Interact六个状态。','Base Layer包含Idle、Move、Jump、Fall、Glide和Deliver六个状态。')
        change('Any State只连接Interact。','Any State连接Deliver，投递动作由具体的邮箱交互触发。')
        change('Any State只进入Interact。','Any State能够在收到Deliver触发后进入投递动作。')
        change('PlayInteraction触发','PlayerAnimation.PlayDelivery触发')
        change('播放Interact','播放Deliver',at='播放Interact')
        # Input action Interact keeps its name. Only animator rows change.
        for i,p in enumerate(ps):
            if content(p)=='PlayerAnimation.PlayDelivery触发':
                row=next(p.iterancestors(W+'tr'))
                first=row.find(W+'tc').find(W+'p')
                assert content(first)=='Interact'
                put(first,0,8,'Deliver')
            if content(p)=='Interact Trigger':
                row=next(p.iterancestors(W+'tr'))
                hit=row.findall(W+'tc')[1].find(W+'p')
                assert content(hit)=='Interact'
                put(hit,0,8,'Deliver')
                put(p,0,len(content(p)),'Deliver Trigger')
        # Remove the obsolete general animation hook and keep the actual dispatcher.
        code=[p for p in ps if 'public void PlayInteraction()' in content(p)]
        assert len(code)==1
        cell=next(code[0].iterancestors(W+'tc'))
        for p in list(cell.findall(W+'p')):
            t=content(p)
            if 'public void PlayInteraction()' in t and 'private void Update()' in t:
                k=t.index('public void PlayInteraction()')
                put(p,k,len(t),'')
                # Word line breaks between the old method's lines also belong to it.
                for n in reversed(list(p.iter(W+'br'))):
                    prev=n.getprevious()
                    if prev is None or not (prev.text or '').strip():
                        n.getparent().remove(n)
                break
        else:
            allp=cell.findall(W+'p')
            idx=allp.index(code[0])
            for p in allp[idx:]:
                cell.remove(p)
        change('调用Interact后再通过PlayerAnimation播放Interact动画。','调用该对象的Interact方法。InteractionDemo用Console日志或On Interact事件验证，不需要给所有互动播放同一动画。')
        change('    if (nearest == null) return;','    SetCurrentTarget(nearest);')
        change('    nearest.Interact(this);','    CurrentTarget?.Interact(this);')
        change('    playerAnimation?.PlayInteraction();',' ')
        add('自动收集和按键互动的规则不同','下文代码仅节选最近目标筛选，完整的CurrentTarget属性与SetCurrentTarget方法见配套工程的PlayerInteractor.cs。')
        change('调用最近目标并播放Interact','最近的有效目标被调用，Console出现一次互动日志')
        change('步骤1  创建InteractionDemo。在场景根节点创建InteractionDemo，位置约为(-2.8,0.8,0)。','步骤1  在测试场景根节点创建InteractionDemo。这是教学用的临时对象，位置可参考(-2.8,0.8,0)，以便玩家能走到其感应范围内。')
        add('自动收集和按键互动的规则不同','配套SampleScene的Guide与Mailbox也实现此接口，分别由目标对象决定对话和投递行为。')
    if ch==7:
        setline('当前工程已经完成攻击或陷阱碰撞体','配套工程已接入DamageArea与PlayerHealth，能够处理受伤、扣血间隔和失败。本章从攻击与机关的判定窗口入手。单独复现时先检查碰撞体的启用时机，使用完整配套场景时可额外观察扣血。生命值界面在第九章接入。')
        change('对话中途离开范围','对话中在Scene视图将Player移出触发区，继续运行至少一个物理更新')
        change('不增加战斗、生命值或对话UI。','本章实训验收判定窗口、对话事件和投递动作。使用配套工程时可保留其生命值与对话界面。')
        line(ps,'2.放置机械鸟与机关','2.放置机械鸟与机关，核对碰撞体、动画状态和脚本引用。区分装饰物与伤害区。')
        line(ps,'3.测试Patrol','3.记录机械鸟各状态及返航顺序，标出机关开始、有效和结束的时刻。')
    if ch==8:
        change('前面的项目已经完成《星跃邮差》的角色移动、滑翔、收集、NPC对话、邮箱投递、敌人、机关和界面系统。','前面的项目已讲解角色移动、滑翔、收集、NPC、投递和机关。配套工程还提供菜单与生命值事件，可直接用于本章的音频联调。')
        change('已实装示例','文件示例与用途')
        change('完成表8-17的13条运行路径','使用完整配套工程时完成表8-17全部13条路径；逐章搭建时先做第4—12项，第1—3项和第13项待菜单、音量接入后补测')
        change('验证全局音量并说明Audio Mixer扩展','使用配套设置验证全局音量，或在第九章接入后补测')
        change('两个场景控制器与全部事件触发正确','两个场景控制器与适用事件正确。逐章复现可记录待第九章补测的用例')
        change('按表8-15完成全部AudioClip字段。','按表8-15填写各场景要求的字段，菜单中不适用的字段留空。')
        add('操作前打开含StartMenu','玩家受伤与死亡音效如果尚未接到PlayerHealth，也在第九章联调时补测。')
    if ch==9:
        add('Awake先把CurrentHealth','生命耗尽时，PlayerHealth.Die锁住移动并清零速度，广播Died后将Time.timeScale设为0。PlayerHealthUI收到事件后只显示GameOverPanel。死亡角色销毁时，PlayerHealth.OnDestroy恢复时间；主菜单进入SampleScene时也会先将时间恢复为1。')
        add('Esc具有分层返回规则','配套暂停脚本在读取Esc时未判断PlayerHealth.IsDead。请单测“生命为0后按Esc，再尝试继续”。若游戏时间被恢复，应在玩法入口区分失败冻结与菜单暂停。第十一章用统一状态管理实现失败后重开。')
        change('OnDestroy/OnDisable清理','PlayerHealth.OnDestroy及场景入口的时间初始化')
        change('生命耗尽后停止运行','生命耗尽后退出当前场景，再进入SampleScene')
        add('OnDisable是兜底清理','此处只清理菜单暂停，死亡冻结由PlayerHealth处理。')
    if ch==10:
        change('滑翔能量为0时按住跳跃','能量为0且角色已离地时，尝试按住Space触发滑翔')
        change('进入终点内存突增','扩展版假设：显示结算图后内存突增')
        setline('复盘表把','复盘表逐项记录原计划、实际实现、证据、偏差原因和后续行动。')
        setline('例如，若检查点未进入候选构建','例如，若检查点未进入候选构建，就标记为范围调整，将重试测试改为从起点重新进入关卡，并附构建编号、任务单和实际测试记录。')
    if ch==11:
        change('前十个项目以《星跃邮差》为主线','项目一、二从独立的创意与工程练习入手，项目三至十以《星跃邮差》为主线')
        change('可从开始到结算','能完成目标、看到简版结算，失败后可以重开')
        setline('首先建立垂直切片','M2灰盒分两步完成。先搭好从开始到完成目标的最短路线。《星跃邮差》可用一段跳跃教学、一处风区、一枚碎片和一个邮箱验证投递。再用占位界面接好胜负结算与失败后重开。两步都通过才退出M2。中途检查点和第二段挑战按项目范围选做。')
        change('进入Failed或Completed后锁定重复输入与结算事件。','进入Failed或Completed后屏蔽移动、跳跃与重复结算，保留重开或返回按钮。')
        change('重生时明确重置位置、生命、滑翔能量和未完成收集项的规则','重开时恢复正常时间，重置玩家位置、生命、滑翔能量、碎片和目标状态')
        change('投递成功/失败','目标完成或失败；《星跃邮差》以投递为成功条件')
        change('完成后重复输入','完成后重复操作；失败后重开')
        change('结算与锁定','结算显示、玩法输入锁定与重开复位')
        change('进入—行动—反馈—投递—结算','进入—行动—反馈—完成目标—结算')
        add('以4～6人为一组，优先基于','改编项目使用自己的可判定目标，按相同标准验收结算和失败恢复。')
        change('先验证核心循环、状态、失败恢复和结算。','先跑通最短目标路线，再验收简版结算、失败后重开和状态复位。')
        change('投递成功”“生命耗尽”“越界”等状态','目标完成”“生命耗尽”“越界”等状态')
        change('触发后上报收集结果（拟接入）','PlayerCollectibles.EnergyShardCountChanged（已有，可接入目标判定）')
        change('晶体收集；检查点和独立信件状态为选做','核心道具或关卡进度；检查点和独立信件状态选做')

manifest=[]
for ch in range(1,12):
    src=SOURCE/f'样章{ch:02}.docx'
    orig=src.read_bytes()
    with ZipFile(BytesIO(orig)) as z:
        doc=E.fromstring(z.read('word/document.xml'))
        ps=list(doc.iter(W+'p'))
        revise(ch,ps,doc)
        parts={'word/document.xml':E.tostring(doc,encoding='UTF-8',xml_declaration=True,standalone=True)}
        # Refreshed labels and teaching diagrams are kept in the original picture slots.
        figures={
            2:[('图2-24Player与PlayerVisual的层级示意','chapter2_tree.png'),
               ('图2-27父对象移动前后的坐标对照','chapter2_after.png'),
               ('图2-27父对象移动前后的坐标对照','chapter2_before.png',2)],
            3:[('图3-2《星跃邮差》核心玩法循环','chapter3_loop.png')],
            6:[('图6-3收集与按键互动的两条流程','chapter6_interaction.png')],
        }
        if ch in figures:
            rels=E.fromstring(z.read('word/_rels/document.xml.rels'))
            for figure in figures[ch]:
                key,data=replace_figure(doc,rels,*figure)
                assert key in z.namelist()
                parts[key]=data
        out=WORK/src.name
        with ZipFile(out,'w') as final:
            for info in z.infolist():
                final.writestr(copy(info),parts.get(info.filename,z.read(info.filename)))
    with ZipFile(BytesIO(orig)) as a,ZipFile(out) as b:
        assert b.testzip() is None
        assert {n for n in a.namelist() if a.read(n)!=b.read(n)}==set(parts)
    manifest.append(dict(chapter=ch,source=str(src),new=str(out),original=sha256(orig).hexdigest(),sha256=sha256(out.read_bytes()).hexdigest()))
    print(ch,'saved',len(parts),'parts')
(WORK/'document_manifest.json').write_text(json.dumps(manifest,ensure_ascii=False),'utf8')



