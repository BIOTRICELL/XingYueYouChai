from copy import deepcopy
from pathlib import Path
from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT
from docx.shared import Cm, Pt, RGBColor
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.text.paragraph import Paragraph

ROOT = Path('E:/unitywork/XingYueYouChai')
SOURCE = Path('E:/写教材')
OUT = ROOT / '教材输出'
OUT.mkdir(exist_ok=True)
reference = Document(SOURCE / '0831样章' / '样章01.docx')

def find(doc, prefix):
    for p in doc.paragraphs:
        if p.text.startswith(prefix):
            return p
    raise RuntimeError(f'缺少锚点：{prefix}')

def replace(doc, prefix, text):
    p = find(doc, prefix)
    if p.runs:
        p.runs[0].text = text
        for r in p.runs[1:]:
            r.text = ''
    else:
        p.add_run(text)
    return p

def cell_text(table, row, col, text):
    cell = table.cell(row, col)
    p = cell.paragraphs[0]
    if p.runs:
        p.runs[0].text = text
        for run in p.runs[1:]:
            run.text = ''
    else:
        p.add_run(text)
    for extra in cell.paragraphs[1:]:
        extra._element.getparent().remove(extra._element)

def body_run(run):
    run.font.name = 'Times New Roman'
    run.font.size = Pt(10.5)
    run.font.color.rgb = RGBColor(0, 0, 0)
    rpr = run._element.get_or_add_rPr()
    rf = rpr.rFonts
    if rf is None:
        rf = OxmlElement('w:rFonts')
        rpr.insert(0, rf)
    rf.set(qn('w:eastAsia'), 'Songti SC')

def add_after(doc, prefix, texts):
    anchor = find(doc, prefix)
    for text in texts:
        el = OxmlElement('w:p')
        anchor._p.addnext(el)
        p = Paragraph(el, anchor._parent)
        p.style = doc.styles['Normal']
        p.paragraph_format.first_line_indent = Pt(20.15)
        body_run(p.add_run(text))
        anchor = p

def clone_reference_paragraph(text, source):
    el = deepcopy(source._p)
    p = Paragraph(el, source._parent)
    if p.runs:
        p.runs[0].text = text
        for r in p.runs[1:]:
            r.text = ''
    else:
        body_run(p.add_run(text))
    return el

def add_expansion(doc, subtitle, intro, steps, outcome):
    ref_head = find(reference, '【拓展练习】')
    ref_sub = find(reference, '小型游戏创意的可行性预演')
    ref_intro = find(reference, '在项目实训形成游戏概念方案的基础上')
    ref_req = find(reference, '练习要求：')
    ref_step = find(reference, '1.从自己的游戏概念方案中')
    ref_result = find(reference, '成果要求：')
    ref_outcome = find(reference, '提交“游戏创意可行性分析表”')
    target = find(doc, '【课后思考】')._p
    slots = [('【拓展练习】', ref_head), (subtitle, ref_sub), (intro, ref_intro), ('练习要求：', ref_req)]
    slots += [(f'{i}.{s}', ref_step) for i, s in enumerate(steps, 1)]
    slots += [('成果要求：', ref_result), (outcome, ref_outcome)]
    for text, template_p in slots:
        target.addprevious(clone_reference_paragraph(text, template_p))

def copy_chrome(doc):
    src = reference.sections[0]
    for sec in doc.sections:
        sec.header_distance = src.header_distance
        sec.footer_distance = src.footer_distance
        for kind in ('header', 'footer'):
            element = getattr(sec, kind)._element
            for child in list(element):
                element.remove(child)
        hp = sec.header.add_paragraph()
        hp.style = doc.styles['Header'] if 'Header' in doc.styles else doc.styles['Normal']
        hpr = hp._p.get_or_add_pPr()
        border = OxmlElement('w:pBdr')
        edge = OxmlElement('w:bottom')
        for key, value in [('val','single'),('color','000000'),('sz','4'),('space','0')]:
            edge.set(qn('w:'+key),value)
        border.append(edge)
        hpr.append(border)
        fp = sec.footer.add_paragraph()
        fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
        for kind, value in [('begin',None),(None,' PAGE '),('separate',None),(None,'1'),('end',None)]:
            run = fp.add_run()
            run.font.name = 'Times New Roman'
            run.font.size = Pt(9)
            if kind:
                fld = OxmlElement('w:fldChar')
                fld.set(qn('w:fldCharType'),kind)
                run._r.append(fld)
            elif value == ' PAGE ':
                instr = OxmlElement('w:instrText')
                instr.set('{http://www.w3.org/XML/1998/namespace}space','preserve')
                instr.text = value
                run._r.append(instr)
            else:
                run.text = value

def set_cell_fill(cell, fill):
    tcpr = cell._tc.get_or_add_tcPr()
    shd = tcpr.find(qn('w:shd'))
    if shd is None:
        shd = OxmlElement('w:shd')
        tcpr.append(shd)
    shd.set(qn('w:fill'), fill)

def set_table_borders(table):
    tblpr = table._tbl.tblPr
    borders = tblpr.find(qn('w:tblBorders'))
    if borders is None:
        borders = OxmlElement('w:tblBorders')
        tblpr.append(borders)
    for side in ('top', 'left', 'bottom', 'right', 'insideH', 'insideV'):
        edge = borders.find(qn('w:' + side))
        if edge is None:
            edge = OxmlElement('w:' + side)
            borders.append(edge)
        edge.set(qn('w:val'), 'single')
        edge.set(qn('w:sz'), '4')
        edge.set(qn('w:color'), '000000')

def normalize_tables(doc):
    for table in doc.tables:
        is_figure = len(table.columns) == 1 and len(table.rows) == 2 and table.cell(0,0).text.startswith(('【配图位置】','【提示词'))
        if is_figure:
            for row in table.rows:
                for cell in row.cells:
                    set_cell_fill(cell, 'FFFFFF')
            continue
        set_table_borders(table)
        table.autofit = False
        n = len(table.columns)
        if n == 2:
            widths = [4.1, 11.9]
        elif n == 3:
            heads = [table.cell(0,i).text for i in range(3)]
            if '课时' in ''.join(heads):
                widths = [3.3, 3.2, 9.5]
            elif '自检' in heads[2]:
                widths = [3.4, 10.6, 2.0]
            elif '权重' in heads[1]:
                widths = [3.4, 2.0, 10.6]
            else:
                widths = [3.2, 5.9, 6.9]
        elif n == 4:
            widths = [2.9, 4.1, 4.1, 4.9]
        else:
            widths = [16.0/n]*n
        for i, width in enumerate(widths):
            table.columns[i].width = Cm(width)
        for ri, row in enumerate(table.rows):
            for ci, cell in enumerate(row.cells):
                cell.width = Cm(widths[min(ci,len(widths)-1)])
                set_cell_fill(cell, 'BEBEBE' if ri == 0 else 'FFFFFF')
                cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
                for p in cell.paragraphs:
                    p.paragraph_format.space_before = Pt(0)
                    p.paragraph_format.space_after = Pt(0)
                    if ri == 0 or ci == 0 and len(cell.text) < 18:
                        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                    for run in p.runs:
                        body_run(run)
                        if ri == 0:
                            run.bold = True

def normalize_headings(doc):
    for p in doc.paragraphs:
        if p.style.name == '项目':
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            for run in p.runs:
                run.font.name = '宋体'
                rpr = run._element.get_or_add_rPr()
                rf = rpr.rFonts
                if rf is None:
                    rf = OxmlElement('w:rFonts'); rpr.insert(0,rf)
                rf.set(qn('w:eastAsia'),'宋体')
        elif p.style.name == '任务' and p.text.strip():
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.space_before = Pt(10)
            p.paragraph_format.space_after = Pt(3)
            for run in p.runs:
                run.font.name = '宋体'
                rpr = run._element.get_or_add_rPr()
                rf = rpr.rFonts
                if rf is None:
                    rf = OxmlElement('w:rFonts'); rpr.insert(0,rf)
                rf.set(qn('w:eastAsia'),'宋体')

def finalize(doc, filename):
    normalize_headings(doc)
    normalize_tables(doc)
    copy_chrome(doc)
    path = OUT / filename
    doc.save(path)
    print(path)

# 项目五：以当前工程资源为可验证起点；后续关卡机制明确为教学制作任务。
d = Document(SOURCE / '项目五_Unity场景搭建与关卡设计.docx')
replace(d, 'PART02核心技能篇', 'PART02 核心技能篇')
replace(d, '场景搭建不是把素材摆进画面', '场景搭建要同时处理玩法空间、碰撞边界、视觉层级、镜头范围、路线引导和性能预算。本项目以工程中已有的SampleScene为观察起点，复用平台Tile、角色、风区、能量碎片、危险装置与邮箱，在新场景中制作教学段和进阶段；检查点与关卡结算由学习者按设计任务补充。')
replace(d, '清楚的关卡目标包含要做什么', '清楚的关卡目标包含要做什么、去哪里、完成条件和失败后如何继续。现有工程的Mailbox组件提供一次性投递事件；本项目可将“到达邮箱并触发投递”作为最小目标，再由学习者扩展收集数量、检查点和结算规则，扩展条件应先写入关卡任务书。')
replace(d, '任务结构应拆成可验证节点', '任务结构应拆成可验证节点：进入关卡、学习移动与滑翔、穿过风区、补充能量、避开危险、到达邮箱。检查点、信件状态和结算界面属于本章拟制作内容，完成后再纳入验收；每个节点只负责一种主要状态变化，便于测试。')
replace(d, '以3～5人为一组', '以3～5人为一组，先复制现有SampleScene作为参考，再另建Level05_Practice场景，使用项目已有素材制作一段教学路线和一段风区挑战路线。成果须包含可运行场景、关卡流程、至少一次匿名试玩、问题分析、修改前后对照和性能检查记录。新增检查点或结算逻辑应标为独立扩展项。')
replace(d, '步骤4. 加入检查点', '步骤4. 加入能量碎片、风区、危险装置和邮箱；如设计需要，再制作检查点与结算状态，并逐节点自测。')
for row, values in {
    1: ['进入关卡','从菜单进入并确认角色可操作','角色与HUD初始化','操作提示、能量显示'],
    2: ['通过风道','跳跃并短距离滑翔','消耗滑翔能量，受到风力作用','能量条、风线、角色动画'],
    3: ['补给与避险','拾取碎片并避开尖刺','能量与计数更新，受伤规则生效','拾取反馈、生命值变化'],
    4: ['完成投递','进入邮箱范围并确认','Mailbox发出Delivered；结算需另行接入','投递动画、完成提示'],
}.items():
    for col,value in enumerate(values): cell_text(d.tables[7],row,col,value)
for row, values in {
    1: ['A 教学','移动、短跳','宽平台、低失败代价','安全地面可回退'],
    3: ['C 组合','跳跃＋滑翔','间距增加，加入弱风','保留中途安全平台'],
    4: ['D 测试','利用补给穿过强风','能量需规划，危险明确','失败后可从起点重试'],
    5: ['E 收束','到达邮箱并投递','操作压力下降','展示完成反馈'],
}.items():
    for col,value in enumerate(values): cell_text(d.tables[9],row,col,value)
cell_text(d.tables[21],1,2,'可运行的Level05_Practice场景')
cell_text(d.tables[21],2,1,'设置目标、资源、危险和投递终点；检查点为扩展项')
add_after(d, 'Grid负责统一空间尺度', [
    '工程核对：Assets/Scenes/SampleScene.unity中已有Grid和Platform对象；Assets/Tilemap/Tiles/Platform保存平台Tile，Assets/Art/Environments/Platform保存平台图集。新场景先沿用这些资源的Pixels Per Unit、碰撞配置与排序规则，避免同一图块因导入设置不同而出现缝隙。',
    'SampleScene中的WeakWind、HeavyWind、EnergyShard、Spike、Fan、BlowMachine和Mailbox是可观察的场景实例。复用时应检查对象引用、触发器范围与脚本依赖；只有确认参数与引用完整后，才将反复使用的组合整理为Prefab。',
])
add_after(d, '步骤5. 将风道', [
    '项目制作示例：新建Assets/Scenes/Level05_Practice.unity，建立Environment、Gameplay、UI三个根分组。先在Grid下铺一段连续安全地面，再放置两处相邻平台、一个高低差、一处风区和一处可见的投递落点；使用Player.prefab测试落脚空间，未通过前不增加装饰。',
    '把能量碎片放在首次滑翔后容易看见的位置，把危险区放在已有安全平台之后，使玩家有机会先观察再行动。将风区的可视提示与触发范围对齐；若复制SampleScene对象，进入Play模式核对其脚本引用、Collider2D的Is Trigger状态和角色层级。',
    '验收以运行结果为准：玩家从出生点能够走完主路线，跳跃与滑翔均有使用理由，碰撞边界与画面相符，拾取后能量与计数反馈更新，邮箱交互仅触发一次。若新增检查点，还须分别验证首次触发、重复触发和死亡后恢复。',
])
add_after(d, '依据角色能力进行空间设计', [
    '可用PlayerMotor中的moveSpeed、jumpVelocity、滑翔能量消耗与落地恢复参数作为测量背景，但不能直接把这些数值当成关卡距离。让三名操作者分别完成普通跳、移动跳和滑翔测试，记录连续成功的距离区间；教学段采用稳定成功区间，挑战段再接近上限。',
])
add_after(d, '难度来自操作要求', [
    '以风区为例，第一段只引入弱风并保留宽落点；第二段在玩家理解风向后增加高度差或短暂强风；第三段才组合能量管理与危险边界。每一段都应有可退回的平台，避免玩家因一次失败重复完成整段教学。',
])
add_after(d, 'AI方案进入Unity前', [
    '让AI审查时提供灰盒截图、玩家安全跳距、风区方向、目标路径和观察到的失败位置，要求它区分“已有证据”“可能原因”和“待验证修改”。每次只改变一个变量，例如平台宽度或能量碎片位置，再用同一批测试任务复测。',
])
add_after(d, '场景优化为什么必须', []) if False else None
add_expansion(d, '风区路线的第二种解法',
    '在Level05_Practice主路线可通关的基础上，为风区设计一条风险不同的支线。支线应使用现有平台Tile、能量碎片与风区组件，保持同一投递终点，并让玩家能从画面中理解两条路线的差别。',
    [
        '复制一份已验证的关卡场景，记录原场景名与版本，标出主路线、支线入口和汇合点。',
        '让主路线保持宽平台与稳定补给；支线增加一处需要利用风力的捷径，并给出可见落点。',
        '用角色能力实测两条路线的完成时间、失败次数和能量消耗，不凭编辑器中的距离直接判断难度。',
        '邀请至少3名未参与搭建的同学试玩，记录他们是否发现支线、在哪一处停顿及其判断依据。',
        '将试玩记录交给AI归纳可能的问题，再自行选择一项修改并复测，说明采纳或拒绝建议的理由。',
    ],
    '提交关卡场景、两条路线标注图、角色能力记录、试玩观察表和修改前后对照。说明支线是否形成真实选择，以及它是否影响主路线的清晰度。')
finalize(d, '项目五_Unity场景搭建与关卡设计_优化版.docx')

# 项目十：对当前构建配置与现有功能进行有条件的测试说明。
d = Document(SOURCE / '项目十_游戏测试发布与项目复盘.docx')
replace(d, 'PART02核心技能篇', 'PART02 核心技能篇')
replace(d, '项目十 游戏测试 发布与项目复盘', '项目十 游戏测试、发布与项目复盘')
replace(d, '项目九完成了《星跃邮差》', '项目九完成了《星跃邮差》的主要UI。进入交付阶段后，团队先验证当前工程实际具备的启动、设置、进入SampleScene、移动、跳跃、滑翔、拾取、受损、暂停、交互和退出流程；检查点、重生和投递结算若在前序项目中完成，再列为发布必测项。')
replace(d, '《星跃邮差》的冒烟测试至少包括', '《星跃邮差》当前版本的冒烟测试至少包括StartMenu启动与进入SampleScene、移动跳跃、能量碎片拾取、滑翔能量变化、风区作用、危险受损、NPC或邮箱交互、暂停设置和退出。检查点、重生与结算须以实际实现为前提，不能把设计稿列作已通过功能。')
replace(d, '构建完成后不要只双击一次', '构建完成后不要只双击一次。应从干净启动测试分辨率、窗口模式、输入、音量设置、暂停、受损、邮箱交互、重复进入和退出，并检查_Data文件夹是否与可执行文件一起交付；新增的重生与结算需单列用例。')
for row, values in {
    1: ['FT-001','启动→开始游戏','进入SampleScene，角色与HUD可用','阻塞'],
    2: ['FT-014','滑翔能量为0时按住跳跃','不持续滑翔，能量指示为0','高'],
    3: ['FT-027','进入WeakWind与HeavyWind后离开','风力方向与强度符合配置，离开后风力停止','高'],
    4: ['FT-035','暂停中修改音量并继续','音量设置生效，角色输入正确恢复','高'],
    5: ['FT-046','对邮箱连续交互两次','投递动作与Delivered事件只触发一次','高'],
}.items():
    for col,value in enumerate(values): cell_text(d.tables[1],row,col,value)
add_after(d, '功能测试用例包含编号', [
    '先建立功能清单与工程证据的对应关系：StartMenu负责入口，SampleScene提供主要玩法，PlayerMotor负责移动与滑翔，EnergyShard补充滑翔能量，Mailbox发出Delivered事件，SettingsMenu处理分辨率与音量。测试人员逐项确认场景对象和组件绑定，再写预期结果。',
    '示例用例：从主菜单开始游戏，进入SampleScene后用键盘移动并跳跃；在能量不满时拾取碎片，确认能量条和计数变化；进入WeakWind和HeavyWind区域，比较方向与强度；触发Spike后确认生命值变化；与Mailbox交互两次，确认投递动作只触发一次。每项都保存构建编号和截图或日志。',
])
add_after(d, '优化遵循测量—假设—单项修改—复测', [
    '在SampleScene中选择固定路径：出生点至第一处风区、经过能量碎片和危险区域、到达邮箱。分别保存编辑器与PC Player构建的Profiler采样，并记录平均帧时间、峰值帧时间、GC Alloc和内存；不同构建之间保持分辨率与操作路径一致。',
    '若发现帧时间峰值，先标记峰值发生的动作，再查看对应模块与调用栈。比如只在拾取碎片时出现峰值，就优先检查动画、实例销毁与音效触发；若每帧持续升高，则检查循环、碰撞和UI刷新。诊断应从数据出发，不直接把某个资源判为瓶颈。',
])
add_after(d, '构建前确认目标平台', [
    '当前ProjectSettings/EditorBuildSettings.asset启用StartMenu和SampleScene，顺序适合“菜单进入游戏”的最小构建；Level01场景文件存在但未加入构建列表。课堂构建前必须在Build Settings中逐项核对场景是否启用、顺序是否正确、MainMenuController指向的场景名是否一致。',
    '工程当前记录的编辑器版本为Unity 2022.3.62f3c1。团队若在其他版本打开工程，应先记录版本差异并重新检查Input System、Cinemachine、TextMeshPro及构建目标；报告中填写实际构建环境，而非照抄示例版本。',
])
add_after(d, '上传前检查资源许可', [
    '课堂交付可先制作“发布候选包”：可执行文件及_Data目录、操作说明、版本号、已知问题和资源许可清单。打包前从新位置解压运行，确认没有使用Assets目录的绝对路径，也没有依赖开发机上额外安装的文件。',
])
add_after(d, '复盘从原始目标和范围开始', [
    '复盘表把“原计划—实际实现—证据—偏差原因—下次行动”放在同一行。例如计划加入检查点但候选构建仍未实现，应写为范围调整，并附任务单与测试记录；不要在成果展示中把未完成项说成已上线。',
])
add_expansion(d, '发布候选的独立复测',
    '让未参与构建的同学在独立目录复测PC候选，记录只在交付包中出现的问题。',
    [
        '记录构建编号、Unity版本、Windows版本、屏幕分辨率、输入设备及测试日期。',
        '解压到新路径，核对程序及_Data目录，从StartMenu进入SampleScene。',
        '按脚本测试移动、滑翔、拾取、风区、受损、邮箱、暂停与设置。',
        '对缺陷记录前置状态、复现步骤、预期与实际及日志，交开发者定级。',
        '对修复后的构建重跑问题用例与完整冒烟用例，记录是否通过；未修复项写入已知问题。',
    ],
    '提交复测记录、缺陷报告或无缺陷证据、回归结果与候选包清单，均标明构建编号。')
finalize(d, '项目十_游戏测试发布与项目复盘_优化版.docx')

# 项目十一：把现有平台玩法转化为可交付的综合制作路线。
d = Document(SOURCE / '项目十一_休闲益智游戏项目综合开发实践.docx')
replace(d, 'PART03综合实战篇', 'PART03 综合实战篇')
replace(d, '前十个项目以《星跃邮差》', '前十个项目以《星跃邮差》为主线，依次学习创意、资源、关卡、交互、角色、声音、UI、测试与发布。本项目以当前工程的StartMenu和SampleScene为起点，完成一个具备明确目标、状态反馈和结算的可交付关卡；也可经教师批准制作同等规模的休闲益智改编作品。')
replace(d, '开发目标用玩家可观察结果描述', '开发目标用玩家可观察结果描述，例如“玩家能从StartMenu进入关卡，通过跳跃与滑翔跨越风区，拾取能量碎片并抵达邮箱，看到明确的完成反馈”。失败恢复与结算是本项目需要补充并验证的功能，不能以“程序完成”“美术完成”代替可玩的验收结果。')
replace(d, '首先建立垂直切片', '首先建立垂直切片：一个开始点、一段跳跃教学、一处风区、一枚能量碎片、一个危险点和一个邮箱。先完成从进入到投递的最短路径及完成反馈，再新增检查点、失败恢复和第二段挑战；每增加一个状态都要重新跑通主循环。')
replace(d, '胜负判定必须集中', '胜负判定必须集中。现有Mailbox提供Delivered事件、PlayerHealth提供Died事件、PlayerCollectibles记录碎片数量；学习者可新增LevelFlow统一订阅这些事件，并决定“投递成功”“生命耗尽”“越界”等状态的优先级，避免同一帧重复结算。信件完整度若作为扩展玩法，须单独设计数据、UI和测试用例。')
replace(d, '结算数据只展示真实记录', '结算数据只展示真实记录，例如用时、失败次数和能量碎片数量。若尚未实现计时或信件完整度，就不在结算界面展示虚构数值；评价规则在测试前固定，不能因试玩结果临时改变。')
replace(d, '以4～6人为一组', '以4～6人为一组，优先基于《星跃邮差》现有素材与交互制作完整交付版；也可在教师批准后开发同等规模的休闲益智改编作品。必备内容为明确的“进入—行动—反馈—投递—结算”循环、至少一个完整关卡、菜单与HUD、声音反馈、失败恢复、测试记录和PC候选构建。')
cell_text(d.tables[9],0,2,'现有事件或拟接入信号')
for row, values in {
    1: ['能量碎片','未收集/已收集，补充值','触发后上报收集结果（拟接入）','重复触发、满能量'],
    2: ['检查点（扩展）','未激活/激活，编号','OnActivated（拟新增）','乱序、重复触发'],
    3: ['危险区','触发状态、伤害','PlayerHealth.TakeDamage/Died','受伤间隔、死亡后进入'],
    4: ['投递邮箱','未投递/已投递','Mailbox.Delivered','重复确认'],
    5: ['LevelFlow（扩展）','Playing/Failed/Completed','订阅状态并广播结算（拟新增）','同帧成功与失败'],
}.items():
    for col,value in enumerate(values): cell_text(d.tables[9],row,col,value)
add_after(d, '最小可玩版本只保留', [
    '基线盘点先分“已有”和“待制作”：已有StartMenu、SampleScene、Player.prefab、平台Tile与背景素材，场景里可观察到风区、碎片、尖刺、NPC、邮箱和UI；待制作的最小交付能力是关卡目标状态、完成界面、失败恢复和从发布构建重复游玩的稳定路径。盘点表中的“已有”也要在运行中逐项确认。',
    '休闲益智定位可通过路线选择体现：玩家要判断何时借助风力、何时拾取能量、选择安全路径还是短路径。若团队只增加高难跳跃而没有可观察的判断与反馈，应重新检查主题与玩法定位。',
])
add_after(d, '模块接口在开发前先写成简表', [
    '对照实际脚本定义接口：PlayerMotor公开滑翔能量变化事件，PlayerHealth公开生命变化和死亡事件，PlayerCollectibles公开碎片计数事件，Mailbox公开Delivered事件。关卡流程只订阅这些明确事件，UI只订阅需要展示的数据；新增接口由模块负责人在代码、说明和测试用例中同步更新。',
])
add_after(d, '场景切换、暂停、重生和完成时', [
    '状态图至少包括Ready、Playing、Paused、Failed、Completed。进入Paused时保留关卡进度，恢复后继续；进入Failed或Completed后锁定重复输入与结算事件。重生时明确重置位置、生命、滑翔能量和未完成收集项的规则，并用同一场景的重复测试验证。',
])
add_after(d, '道具按功能分类', [
    '制作时先复用现有能量碎片：触发后应补充PlayerMotor滑翔能量并更新PlayerCollectibles计数。邮箱只负责交互与Delivered通知，完成条件由LevelFlow统一判断。若加入风机开关或额外谜题道具，先写“玩家动作—世界状态—反馈—失败恢复”四项，再制作组件。',
])
add_after(d, '美术替换后重新检查', [
    '视觉与声音验收要回到实际场景：平台边缘应与Tilemap碰撞相符，风区可视方向与推力方向一致，危险物与装饰物能够区分；音频在暂停、结算与重复进入场景时不应持续叠加。用截图、短录屏和问题单证明判断。',
])
add_after(d, '文档发布前进行一致性检查', [
    '交付材料应从最终候选构建反推：操作说明的键位来自Input Actions与实测，场景列表来自Build Settings，运行截图来自同一构建编号，已知问题与缺陷库一致。作品集图文标注个人负责的脚本、关卡或资源，避免把团队成果写成个人独立完成。',
])
add_after(d, '最终展示围绕玩家体验', [
    '建议演示路径与验收路径一致：主菜单进入、展示一处风区判断、拾取碎片、受到一次危险反馈、恢复并投递，然后展示完成界面。讲解时指出现有工程中复用的组件以及本项目新增的状态与界面，让观众能分辨已有基础与综合开发成果。',
])
add_expansion(d, '风与能量的益智关卡改编',
    '在综合项目候选版可以稳定完成一关的基础上，设计一个只使用现有风区、平台Tile、能量碎片和邮箱构成的短关卡。通过资源与路线的先后选择产生益智性，并控制在一个场景内完成。',
    [
        '画出两条可见路线：安全路线距离较长，捷径需要先获得足够滑翔能量并利用风区。',
        '在新场景中搭建灰盒，复用Player.prefab、平台Tile、WeakWind或HeavyWind、EnergyShard和Mailbox，逐项检查组件引用。',
        '写明谜题状态与提示：玩家在哪里观察风向、何时知道能量不足、错误选择后如何返回。',
        '让至少3名同学独立试玩，记录首次理解目标所需时间、路线选择、失败点和提示是否有效。',
        '依据试玩修改一项空间或提示变量，复测并记录修改依据；用最终候选构建完成一次完整通关。',
    ],
    '提交关卡设计图、Unity场景、状态与反馈说明、试玩记录、修改前后对照及构建运行证据。说明该关卡的思考点是什么，以及如何避免玩家因信息不足而盲试。')
find(d, '【拓展练习】').paragraph_format.page_break_before = True
finalize(d, '项目十一_休闲益智游戏项目综合开发实践_优化版.docx')
