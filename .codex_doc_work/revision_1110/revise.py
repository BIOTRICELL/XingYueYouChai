from pathlib import Path
from hashlib import sha256
from zipfile import ZipFile
from io import BytesIO
from lxml import etree
from docx import Document
from docx.oxml import OxmlElement
from copy import deepcopy
from docx.text.paragraph import Paragraph
import json,re

root=Path('E:/写教材/1027样章')
out=Path(__file__).resolve().parent
w='{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'
remove={5:[1,6,10],7:[5,6],8:[2,4],9:[9],10:[4,7,8,10],11:[1,2,3,8,9,10]}
changes={
5:[
('使玩家能够从起点出发，完成移动、跳跃、滑翔、收集能量和投递信件的完整流程。','使玩家能够从起点出发，完成移动、跳跃、滑翔、收集能量和邮箱投递。'),
('检查点、信件状态和结算界面属于本章拟制作内容，完成后再纳入验收','检查点、信件状态和结算界面为选做内容，完成后再纳入验收'),
('并至少','并至少'),
('至少一次匿名试玩','至少5名参与者的匿名试玩记录'),
('固定平台、移动平台、风道、能量晶体、检查点和投递邮箱','固定平台、移动平台、风道、能量晶体和投递邮箱'),
('不要增加战斗、双人、随机地图或新按键。','不要增加玩家战斗、双人、随机地图或新按键。只有在已经实现检查点与重生时，才安排中途恢复节点；其余方案从起点重试。'),
('无战斗、无新按键','无玩家战斗、无新按键'),
('拾取后能量与计数反馈更新','拾取后能量更新，已接入计数界面时再核对数量'),
('能量条、风线、角色动画','风线、角色动画；已接入HUD时观察能量条'),
('拾取反馈、生命值变化','拾取反馈；已接入生命系统时核对扣血'),
('投递动画、完成提示','投递动画；另行接入时再验收完成提示'),
],
6:[
('项目五已经完成《星跃邮差》的基础场景搭建。本项目在当前SampleScene中继续实现','项目五的Level05_Practice用于独立练习关卡布局。以下操作统一使用《星跃邮差》配套工程的SampleScene，在该场景中实现'),
('本章不加入战斗、UI、信件、检查点和关卡结算等尚未实现的系统。','本章验收移动、滑翔、能量收集与按键交互。生命值、HUD及投递在后续项目中接入，检查点与正式结算按各章范围另行验收。'),
('并记录角色状态与能量条变化','并记录角色状态与Inspector中的能量值变化'),
],
7:[
('项目六已经完成《星跃邮差》的移动、跳跃、滑翔、能量收集和E键互动。','项目六已完成移动、跳跃、滑翔、能量收集和E键互动，本章在此基础上接入机关和NPC。'),
('现阶段只实现判定Collider窗口','本章验收判定窗口；生命值事件可从配套工程取得，第九章说明界面接入'),
],
8:[
('两个场景中的声音控制器配置','SampleScene声音控制器的Inspector配置'),
('原始副本保存在E盘codex cache目录，便于工程损坏或误覆盖后恢复','原始副本建议与工程使用副本分开归档，便于恢复'),
('调整设置音量并重新运行','完成第九章设置联调后调整音量并重新运行'),
('调整设置滑块','在设置已接入时调整滑块'),
('当前是全局音量','当前是全局音量'),
('全部声音同步改变并保存','使用第九章的设置面板验证全部声音同步改变并保存'),
],
9:[
('设置面板的“音乐音量”滑块实际修改AudioListener.volume','设置面板原名“音乐音量”的滑块实际修改AudioListener.volume'),
('字段和界面名称沿用“音乐音量”，但当前实现直接修改AudioListener.volume','配套界面使用“音乐音量”旧标签，教学复现时建议把显示名称改为“全局音量”。当前实现直接修改AudioListener.volume'),
],
10:[
('以下为《星跃邮差》关卡状态机、能量范围、检查点规则和暂停规则。','以下为本次构建已实现的能量范围、互动与暂停规则。仅在附有实现说明时，将检查点、失败重生或关卡结算纳入用例。'),
('覆盖0/最大值、重复触发、暂停切换、失败重生和完成后输入。','覆盖0/最大值、重复触发、暂停切换和重复投递，并把未实现功能标为不适用。'),
],
11:[
('12岁以上休闲玩家','10岁以上、具有基础键盘操作经验的休闲玩家'),
('AudioClip与Mixer反馈','事件音效、循环停止与全局音量反馈'),
('需求冻结、灰盒可玩、核心循环完成、内容完成、功能冻结、发布候选和最终交付','需求冻结、灰盒可玩、内容完成、功能冻结、发布候选和最终交付'),
('每个里程碑都要有可运行成果和退出条件。','M1验收设计与接口文档，M2起验收可运行成果。核心循环完成归入M2的退出条件。'),
('再新增检查点、失败恢复和第二段挑战','再补齐正式结算与失败恢复。可用从关卡起点重开实现失败恢复，检查点和第二段挑战按项目范围选做'),
('时间、音频快照和UI','时间、音效启停和UI'),
('晶体、检查点、信件','晶体收集；检查点和独立信件状态为选做'),
('重复触发、重生','重复收集、重开后状态是否复位'),
('学习者可新增LevelFlow统一订阅这些事件','本章交付版应新增LevelFlow或等效的关卡控制组件，统一接收相关事件'),
('Playing/Failed/Completed','Ready/Playing/Paused/Failed/Completed'),
('LevelFlow（扩展）','LevelFlow（本章新增或等效实现）'),
('任务、检查点、完成/失败','任务、完成或失败；检查点选做'),
]}
def paragraphs(body):
    return list(body.iter(w+'p'))
def nodes(p):
    return [n for n in p.iter(w+'t') if next(n.iterancestors(w+'p')) is p]
def text(p):
    return ''.join(n.text or '' for n in nodes(p))
def apply(p,start,end,value):
    pos=0
    for node in nodes(p):
        s=node.text or ''
        nxt=pos+len(s)
        if pos<end and nxt>start:
            node.text=s[:max(0,start-pos)]+(value if pos<=start<nxt else '')+s[min(len(s),end-pos):]
            node.set('{http://www.w3.org/XML/1998/namespace}space','preserve')
        pos=nxt
def replace(p,old,new):
    for m in reversed(list(re.finditer(re.escape(old),text(p)))):
        apply(p,m.start(),m.end(),new)
def drop(p):
    p.getparent().remove(p)
def graphics(p):
    return [x for x in p.iter() if etree.QName(x).localname in ('drawing','pict')]
def add_after(p,doc,content):
    new=OxmlElement('w:p')
    p.addnext(new)
    para=Paragraph(new,doc)
    para.add_run(content)
    if p.find(w+"pPr") is not None: new.insert(0,deepcopy(p.find(w+"pPr")))

def revise_table(body,caption,changes):
    cap=next(p for p in paragraphs(body) if text(p).strip().startswith(caption))
    table=cap.getnext()
    while table is not None and table.tag!=w+'tbl': table=table.getnext()
    rows=table.findall(w+'tr')
    for row,col,value in changes:
        p=rows[row].findall(w+'tc')[col].find(w+'p')
        apply(p,0,len(text(p)),value)

manifest=[]
for ch in range(5,12):
    source=root/f'样章{ch:02}.docx'
    original=source.read_bytes()
    doc=Document(BytesIO(original))
    body=doc.element.body
    pattern=re.compile(rf'图\s*{ch}\s*[-－—]\s*(\d+)')
    caps={int(m[1]):p for p in paragraphs(body) if (m:=pattern.match(text(p).strip()))}
    assert sorted(caps)==list(range(1,len(caps)+1)),(ch,list(caps))
    for number in remove.get(ch,[]):
        cap=caps[number]
        image=cap.getprevious()
        while image is not None and not graphics(image) and not text(image).strip():
            blank=image
            image=image.getprevious()
            drop(blank)
        assert image is not None and len(graphics(image))==1,(ch,number)
        if text(image).strip():
            for g in graphics(image):drop(g)
        else:drop(image)
        drop(cap)
    for p in paragraphs(body):
        for old,new in changes.get(ch,[]):
            if old!=new:replace(p,old,new)
    if ch==5:
        add_after(next(p for p in paragraphs(body) if text(p).startswith('以3～5人为一组，先复制')),doc,'Level05_Practice是本章独立提交的练习场景。项目六至项目十统一使用配套工程中的SampleScene。若继续开发自建关卡，须在副本中迁移Player、镜头、交互对象和UI引用，再单独设置菜单入口与构建场景。')
    if ch==6:
        revise_table(body,'表6-11',[
            (2,1,'站在地面，将能量充满，按住Space直至角色开始下落'),
            (2,2,'只跳跃；Animator不进入Glide，空中能量不下降'),
            (3,1,'能量非零时起跳，松键后在空中再按住Space'),
            (3,2,'Animator进入Glide；记录启动时的能量并确认持续下降'),
            (4,1,'能量非零时走出平台，离开地面后首次按住Space'),
            (4,2,'无需先起跳即可进入Glide；观察下落速度变化'),
            (5,2,'观察Glide状态立即结束，重力恢复，能量不再因滑翔消耗'),
            (6,1,'将能量降到接近0，空中保持滑翔至耗尽'),
            (6,2,'能量停在0；继续按住也不会重新进入Glide'),
            (7,2,'落地后Glide结束；观察Grounded及能量回升，不以Idle作为唯一验收条件')])
    if ch==7:
        add_after(next(p for p in paragraphs(body) if text(p).startswith('Mailbox只负责')),doc,'模块接入时，BlowMachine向PlayerMotor提供风力，Guide和Mailbox通过IInteractable由PlayerInteractor调度。先逐个验证模块，再到SampleScene复测组合行为。')
    if ch==8:
        add_after(next(p for p in paragraphs(body) if text(p).startswith('本章严格') or text(p).startswith('AI可以辅助整理听觉')),doc,'操作前打开含StartMenu、SampleScene及PlayerHealth的配套工程。本章使用其中已有的菜单按钮和生命值事件测试音频。若按章节从空场景复现，可先测试跳跃、滑翔、收集、投递和机关声音，待项目九接入菜单、生命值显示和全局音量后，再完成相关联调。')
    if ch==10:
        add_after(next(p for p in paragraphs(body) if text(p).startswith('复盘表把')),doc,'例如，若检查点未进入候选构建，就把测试入口改为从起点重试，并在问题单中区分“范围调整”和“功能缺陷”。附上候选构建号与实际测试结果，便于核对复盘结论。')
    if ch==11:
        add_after(next(p for p in paragraphs(body) if text(p).startswith('首先建立垂直切片')),doc,'配套工程已有邮箱投递事件、受伤和失败提示。本章交付版必须补齐可验证的胜负结算和失败后重开；可以从关卡起点重开。中途检查点、独立信件状态和音频分组均为选做，只有实现后才列入验收。')
    if ch==9:
        cap=next(p for p in paragraphs(body) if text(p).startswith('表9-9'))
        table=cap.getnext()
        assert table.tag==w+'tbl'
        drop(table)
        drop(cap)
        for p in paragraphs(body):
            for m in reversed(list(re.finditer(r'表\s*9\s*-\s*(\d+)',text(p)))):
                n=int(m[1])
                assert n!=9,text(p)
                if n>9:apply(p,*m.span(1),str(n-1))
    rem=set(remove.get(ch,[]))
    mapping={n:i for i,n in enumerate((n for n in sorted(caps) if n not in rem),1)}
    for p in paragraphs(body):
        for m in reversed(list(pattern.finditer(text(p)))):
            n=int(m[1])
            if n in rem:
                t=text(p)
                if re.fullmatch(r'\s*(?:参见|见|如)?\s*'+pattern.pattern+r'\s*[。.]?\s*',t):
                    drop(p)
                    break
                start,end=m.span()
                pre=re.search(r'[（(](?:参见|见|如)?\s*$',t[:start])
                if pre and re.match(r'[）)]',t[end:]):apply(p,pre.start(),end+1,'')
                else:raise ValueError((ch,n,t))
            elif n in mapping and n!=mapping[n]:
                apply(p,*m.span(1),str(mapping[n]))
    seq=[int(m[1]) for p in paragraphs(body) if (m:=pattern.match(text(p).strip()))]
    assert seq==list(range(1,len(mapping)+1)),(ch,seq)
    dest=out/source.name
    payload=etree.tostring(doc.element,encoding='UTF-8',xml_declaration=True,standalone=True)
    with ZipFile(BytesIO(original)) as old,ZipFile(dest,'w') as new:
        for info in old.infolist():
            new.writestr(info,payload if info.filename=='word/document.xml' else old.read(info.filename))
    Document(dest)
    manifest.append(dict(chapter=ch,source=str(source),new=str(dest),original=sha256(original).hexdigest(),sha256=sha256(dest.read_bytes()).hexdigest()))
    print(ch,'figures removed',sorted(rem),'remaining',len(seq))
(out/'document_manifest.json').write_text(json.dumps(manifest,ensure_ascii=False),'utf8')


