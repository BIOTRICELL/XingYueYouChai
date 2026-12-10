from __future__ import annotations

import hashlib
import shutil
from pathlib import Path

from docx import Document
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT, WD_ROW_HEIGHT_RULE
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt


SOURCE = Path(r"E:\写教材\项目九_游戏UI交互与用户界面设计.docx")
OUTPUT = Path(r"E:\unitywork\XingYueYouChai\教材输出\项目九_游戏UI交互与用户界面设计_工程配置版.docx")
EXPECTED_SHA256 = "1ab7586d0582362f8761dc663751b92c14bc40bcfce5e908bdf0cc8e1849caeb"


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def set_run_font(run, east_asia="宋体", western="Times New Roman", size=10.5, bold=None):
    run.font.name = western
    fonts = run._element.get_or_add_rPr().rFonts
    fonts.set(qn("w:eastAsia"), east_asia)
    fonts.set(qn("w:ascii"), western)
    fonts.set(qn("w:hAnsi"), western)
    run.font.size = Pt(size)
    if bold is not None:
        run.bold = bold


def set_repeat_table_header(row):
    tr_pr = row._tr.get_or_add_trPr()
    tag = OxmlElement("w:tblHeader")
    tag.set(qn("w:val"), "true")
    tr_pr.append(tag)


def prevent_row_split(row):
    tr_pr = row._tr.get_or_add_trPr()
    tr_pr.append(OxmlElement("w:cantSplit"))


def set_cell_shading(cell, fill):
    tc_pr = cell._tc.get_or_add_tcPr()
    tag = tc_pr.find(qn("w:shd"))
    if tag is None:
        tag = OxmlElement("w:shd")
        tc_pr.append(tag)
    tag.set(qn("w:fill"), fill)


def set_cell_margins(cell, top=70, start=90, bottom=70, end=90):
    tc_pr = cell._tc.get_or_add_tcPr()
    tc_mar = tc_pr.first_child_found_in("w:tcMar")
    if tc_mar is None:
        tc_mar = OxmlElement("w:tcMar")
        tc_pr.append(tc_mar)
    for name, value in (("top", top), ("start", start), ("bottom", bottom), ("end", end)):
        node = tc_mar.find(qn(f"w:{name}"))
        if node is None:
            node = OxmlElement(f"w:{name}")
            tc_mar.append(node)
        node.set(qn("w:w"), str(value))
        node.set(qn("w:type"), "dxa")


def set_table_borders(table, color="A6A6A6", size="6"):
    tbl_pr = table._tbl.tblPr
    borders = tbl_pr.first_child_found_in("w:tblBorders")
    if borders is None:
        borders = OxmlElement("w:tblBorders")
        tbl_pr.append(borders)
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        tag = borders.find(qn(f"w:{edge}"))
        if tag is None:
            tag = OxmlElement(f"w:{edge}")
            borders.append(tag)
        tag.set(qn("w:val"), "single")
        tag.set(qn("w:sz"), size)
        tag.set(qn("w:space"), "0")
        tag.set(qn("w:color"), color)


def set_table_layout_fixed(table):
    tbl_pr = table._tbl.tblPr
    layout = tbl_pr.first_child_found_in("w:tblLayout")
    if layout is None:
        layout = OxmlElement("w:tblLayout")
        tbl_pr.append(layout)
    layout.set(qn("w:type"), "fixed")


def clear_body(doc):
    body = doc._element.body
    for child in list(body):
        if child.tag != qn("w:sectPr"):
            body.remove(child)


def add_body(doc, text, bold_lead=None, no_indent=False, keep=False):
    p = doc.add_paragraph(style="Normal")
    if no_indent:
        p.paragraph_format.first_line_indent = Cm(0)
    if keep:
        p.paragraph_format.keep_together = True
    if bold_lead and text.startswith(bold_lead):
        r1 = p.add_run(bold_lead)
        set_run_font(r1, bold=True)
        r2 = p.add_run(text[len(bold_lead):])
        set_run_font(r2)
    else:
        set_run_font(p.add_run(text))
    return p


def add_label(doc, text):
    p = doc.add_paragraph(style="Normal")
    p.paragraph_format.first_line_indent = Cm(0)
    p.paragraph_format.keep_with_next = True
    set_run_font(p.add_run(text), bold=True)
    return p


def add_task(doc, text):
    p = doc.add_paragraph(style="任务")
    p.paragraph_format.keep_with_next = True
    set_run_font(p.add_run(text), east_asia="微软雅黑", western="Arial", size=15)
    return p


def add_subheading(doc, text):
    p = doc.add_paragraph(style="三级一、")
    p.paragraph_format.keep_with_next = True
    set_run_font(p.add_run(text), size=12, bold=True)
    return p


def add_step(doc, number, text):
    p = doc.add_paragraph(style="Normal")
    p.paragraph_format.first_line_indent = Cm(0)
    p.paragraph_format.keep_together = True
    set_run_font(p.add_run(f"步骤{number}  "), bold=True)
    set_run_font(p.add_run(text))
    return p


def add_caption(doc, text):
    p = doc.add_paragraph(style="图样式")
    p.paragraph_format.keep_with_next = True
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    set_run_font(p.add_run(text))
    return p


def add_table(doc, caption, headers, rows, widths=None):
    add_caption(doc, caption)
    table = doc.add_table(rows=1, cols=len(headers))
    table.style = "Normal Table"
    table.alignment = WD_ALIGN_PARAGRAPH.CENTER
    set_table_layout_fixed(table)
    set_table_borders(table)
    header = table.rows[0]
    set_repeat_table_header(header)
    prevent_row_split(header)
    for index, value in enumerate(headers):
        cell = header.cells[index]
        if widths:
            cell.width = Cm(widths[index])
        set_cell_shading(cell, "D9EAF7")
        set_cell_margins(cell)
        cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.first_line_indent = Cm(0)
        # 避免分页时只在页末留下表头，而数据行落到下一页。
        p.paragraph_format.keep_with_next = True
        set_run_font(p.add_run(str(value)), size=10, bold=True)
    for row_index, values in enumerate(rows):
        row = table.add_row()
        prevent_row_split(row)
        row.height_rule = WD_ROW_HEIGHT_RULE.AT_LEAST
        for index, value in enumerate(values):
            cell = row.cells[index]
            if widths:
                cell.width = Cm(widths[index])
            if row_index % 2 == 1:
                set_cell_shading(cell, "F4F7F9")
            set_cell_margins(cell)
            cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
            p = cell.paragraphs[0]
            p.paragraph_format.first_line_indent = Cm(0)
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER if index == 0 else WD_ALIGN_PARAGRAPH.LEFT
            set_run_font(p.add_run(str(value)), size=9.5)
    doc.add_paragraph(style="Normal").paragraph_format.space_after = Pt(0)
    return table


def add_code(doc, caption, code):
    add_caption(doc, caption)
    table = doc.add_table(rows=1, cols=1)
    table.style = "Normal Table"
    table.alignment = WD_ALIGN_PARAGRAPH.CENTER
    prevent_row_split(table.rows[0])
    set_table_borders(table, color="B7B7B7", size="5")
    cell = table.cell(0, 0)
    set_cell_shading(cell, "F2F2F2")
    set_cell_margins(cell, top=115, start=130, bottom=115, end=130)
    p = cell.paragraphs[0]
    p.paragraph_format.first_line_indent = Cm(0)
    p.paragraph_format.line_spacing = 1.0
    p.paragraph_format.keep_together = True
    set_run_font(p.add_run(code.strip("\n")), east_asia="等线", western="Consolas", size=8.2)
    doc.add_paragraph(style="Normal").paragraph_format.space_after = Pt(0)
    return table


def add_figure_placeholder(doc, caption, description, advice):
    table = doc.add_table(rows=2, cols=1)
    table.style = "Normal Table"
    table.alignment = WD_ALIGN_PARAGRAPH.CENTER
    set_table_borders(table, color="B7B7B7", size="5")
    for row in table.rows:
        prevent_row_split(row)
    top = table.cell(0, 0)
    set_cell_shading(top, "F2F2F2")
    set_cell_margins(top, top=110, start=130, bottom=110, end=130)
    p = top.paragraphs[0]
    p.paragraph_format.first_line_indent = Cm(0)
    set_run_font(p.add_run("【配图位置】\n"), bold=True)
    set_run_font(p.add_run(description + "\n制作建议：" + advice))
    cap = table.cell(1, 0)
    set_cell_margins(cap, top=70, start=90, bottom=70, end=90)
    p2 = cap.paragraphs[0]
    p2.paragraph_format.first_line_indent = Cm(0)
    p2.alignment = WD_ALIGN_PARAGRAPH.CENTER
    set_run_font(p2.add_run(caption))
    doc.add_paragraph(style="Normal").paragraph_format.space_after = Pt(0)
    return table


def add_note(doc, title, text):
    table = doc.add_table(rows=1, cols=1)
    table.style = "Normal Table"
    table.alignment = WD_ALIGN_PARAGRAPH.CENTER
    set_table_borders(table, color="A6A6A6", size="5")
    cell = table.cell(0, 0)
    set_cell_shading(cell, "F7F7F7")
    set_cell_margins(cell, top=90, start=120, bottom=90, end=120)
    p = cell.paragraphs[0]
    p.paragraph_format.first_line_indent = Cm(0)
    set_run_font(p.add_run(title + "："), bold=True)
    set_run_font(p.add_run(text))
    doc.add_paragraph(style="Normal").paragraph_format.space_after = Pt(0)


if sha256(SOURCE) != EXPECTED_SHA256:
    raise RuntimeError("原第九章文档已发生变化，请重新提取模板后再生成。")

OUTPUT.parent.mkdir(parents=True, exist_ok=True)
shutil.copy2(SOURCE, OUTPUT)
doc = Document(OUTPUT)
clear_body(doc)

# 标题与导读
p = doc.add_paragraph(style="项目")
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
set_run_font(p.add_run("PART02核心技能篇"), east_asia="微软雅黑", size=16, bold=True)
p = doc.add_paragraph(style="项目")
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
set_run_font(p.add_run("项目九 游戏UI交互与用户界面设计"), east_asia="微软雅黑", size=16, bold=True)

add_label(doc, "【项目导读】")
add_body(doc, "前面各项目已经为《星跃邮差》建立了角色移动、滑翔能量、生命值、晶体收集、NPC对话、邮箱投递、敌人警觉与场景机关。本项目把这些运行状态转化为玩家能够直接理解的界面反馈，并完成开始菜单、暂停菜单和设置面板。")
add_body(doc, "本章严格依据当前Unity工程编写。SampleScene中的GameCanvas负责生命、滑翔能量、EnergyShard数量和E键提示；Guide与Automaton Bird分别使用World Space Canvas显示对话框和警觉图标；StartMenu场景负责开始、设置与退出；独立的PauseMenuCanvas负责运行中的暂停、继续和设置。")
add_body(doc, "当前工程使用UGUI的Image、Text、Button、Dropdown和Slider组件，不使用TextMeshPro。设置面板的“音乐音量”滑块实际修改AudioListener.volume，即全局监听器音量；项目尚未配置AudioMixer分组。EventSystem使用InputSystemUIInputModule，已验证鼠标、方向键、Enter/Space与Esc，尚未把手柄导航写成完成项。")
add_body(doc, "UI代码采用事件驱动：数据组件在数值变化时广播事件，显示组件在OnEnable订阅、OnDisable取消订阅，并在启用时立即刷新一次。这样既减少Update中的重复查询，也解决“进入游戏后必须先受伤或消耗能量，界面才出现”的初始化问题。")

add_label(doc, "【学习目标】")
add_body(doc, "知识目标", bold_lead="知识目标", no_indent=True)
add_body(doc, "1. 理解Screen Space与World Space Canvas的适用场景，以及Canvas Scaler、锚点、排序顺序之间的关系。", no_indent=True)
add_body(doc, "2. 理解运行数据、事件和UI显示组件之间的解耦关系。", no_indent=True)
add_body(doc, "3. 理解开始菜单、暂停菜单、设置面板、EventSystem和Build Settings构成的界面流程。", no_indent=True)
add_body(doc, "技能目标", bold_lead="技能目标", no_indent=True)
add_body(doc, "1. 能在GameCanvas中制作五颗爱心、滑翔能量条、晶体计数和交互按键提示。", no_indent=True)
add_body(doc, "2. 能为Guide与Automaton Bird配置跟随对象的World Space UI。", no_indent=True)
add_body(doc, "3. 能建立StartMenu场景与暂停、分辨率、音量设置流程，并完成按钮事件绑定。", no_indent=True)
add_body(doc, "素养目标", bold_lead="素养目标", no_indent=True)
add_body(doc, "1. 形成先梳理信息优先级，再搭建层级、绑定事件、验证边界的UI开发习惯。", no_indent=True)
add_body(doc, "2. 形成不在Update中反复查找对象、及时取消事件订阅的代码维护意识。", no_indent=True)
add_body(doc, "3. 形成以工程真实状态和可复现测试为依据，不把规划功能写成已完成功能的文档意识。", no_indent=True)

add_label(doc, "【课时建议】")
add_body(doc, "本项目的教学环节、建议课时和主要内容如表9-1所示。")
add_table(doc, "表9-1  课时建议", ["教学环节", "建议课时", "主要内容"], [
    ["任务一", "7", "GameCanvas、生命UI、滑翔能量条与晶体计数"],
    ["任务二", "5", "交互提示、NPC对话框与敌人警觉提示"],
    ["任务三", "8", "开始菜单、暂停菜单、设置与UI输入"],
    ["项目实训", "4", "界面复现、适配测试与问题记录"],
    ["合计", "24", "布局、编码、绑定、调试与验收"],
], widths=[4.0, 3.0, 9.6])

# 任务一
add_task(doc, "任务一 搭建GameCanvas与状态HUD")
add_body(doc, "HUD需要持续显示玩家最关心的状态，却不能遮挡平台跳跃的观察区域。当前项目把生命值固定在左上角，把滑翔能量条放在生命值下方，把EnergyShard数量与交互提示作为独立模块管理。")

add_subheading(doc, "一、梳理Canvas类型与当前界面层级")
add_body(doc, "Canvas决定UI的渲染空间。固定在屏幕上的HUD、开始菜单和暂停菜单采用Screen Space - Overlay；需要跟随Guide或机械鸟移动的提示采用World Space。两类Canvas可以同时存在，但必须分别处理缩放、排序和摄像机位置。")
add_table(doc, "表9-2  当前工程中的Canvas分工", ["Canvas", "场景/对象", "渲染模式", "主要内容"], [
    ["GameCanvas", "SampleScene", "Screen Space - Overlay", "生命、能量、晶体、E键提示、GameOverPanel"],
    ["PauseMenuCanvas", "SampleScene", "Screen Space - Overlay", "暂停主面板与设置面板"],
    ["StartMenuCanvas", "StartMenu", "Screen Space - Overlay", "标题、开始、设置、退出"],
    ["GuideDialogueCanvas", "Guide子对象", "World Space", "NPC头顶对话框"],
    ["AlertCanvas", "Automaton Bird子对象", "World Space", "警觉图标"],
], widths=[3.8, 3.8, 4.2, 4.8])
add_body(doc, "当前屏幕空间Canvas统一以1920×1080作为Reference Resolution，UI Scale Mode设为Scale With Screen Size，Match设为0.5。该设置在宽度和高度之间折中缩放；它不会替代锚点，因此每个面板仍需按位置选择正确Anchor Preset。")
add_table(doc, "表9-3  HUD锚点与布局策略", ["模块", "推荐锚点", "当前位置关系", "缩放时目标"], [
    ["HealthPanel", "左上", "距左、上边缘固定", "始终可见且不漂向中央"],
    ["GlideEnergyPanel", "左上", "位于生命值下方", "与爱心整体保持间距"],
    ["EnergyShardCounter", "左上或其下", "图标与数字水平排列", "计数不被裁切"],
    ["InteractionPrompt", "屏幕空间动态定位", "跟随当前互动对象的屏幕坐标", "不依赖固定角落"],
    ["PausePanel", "四向拉伸", "全屏遮罩与居中卡片", "覆盖不同宽高比"],
], widths=[3.5, 3.5, 4.8, 4.8])
add_figure_placeholder(doc, "图9-1  当前项目Canvas分层与数据流", "左侧画出StartMenuCanvas与SampleScene中的GameCanvas、PauseMenuCanvas；右侧画出GuideDialogueCanvas和AlertCanvas。用箭头连接PlayerHealth、PlayerMotor、PlayerCollectibles、PlayerInteractor与各显示脚本。", "使用当前Hierarchy截图配合简化流程图，标出Screen Space与World Space的区别。")

add_subheading(doc, "二、创建GameCanvas并配置缩放")
add_step(doc, 1, "打开Assets/Scenes/SampleScene.unity。在Hierarchy中创建UI→Canvas并命名为GameCanvas；如果场景中已经存在该对象，直接核对配置，不要重复创建。")
add_step(doc, 2, "将Render Mode设为Screen Space - Overlay。Canvas Scaler的UI Scale Mode设为Scale With Screen Size，Reference Resolution设为1920×1080，Screen Match Mode保持Match Width Or Height，Match设为0.5。")
add_step(doc, 3, "确认场景中存在EventSystem，并挂载InputSystemUIInputModule。SampleScene的按钮不多，但统一保留EventSystem可保证后续GameOverPanel或其他交互控件能够接收输入。")
add_step(doc, 4, "在GameCanvas下分别创建HealthPanel、GlideEnergyPanel、EnergyShardCounter与InteractionPromptController。先分模块，再为每个模块创建图标、文字和填充图，避免所有对象直接堆在Canvas根节点。")
add_note(doc, "命名规则", "Canvas表示渲染空间，Panel表示布局容器，Icon表示静态图标，Fill表示可变化填充图，Text表示文字。命名与脚本字段保持一致，能显著降低Inspector拖错引用的概率。")

add_subheading(doc, "三、制作五颗爱心生命UI")
add_step(doc, 1, "在HealthPanel下创建5个Image，依次命名为Heart1至Heart5。Source Image指定Assets/Art/UI/Resources/UI/HealthHeart.png，勾选Preserve Aspect，并按水平方向排列。")
add_step(doc, 2, "将HealthPanel锚定左上角，调整Anchored Position留出安全边距。可以手工排列，也可以添加Horizontal Layout Group统一控制Spacing；本工程最终由PlayerHealthUI持有5个Image引用。")
add_step(doc, 3, "在GameCanvas下创建GameOverPanel，默认取消激活。该面板是当前工程已经具备的失败提示入口；本章不把尚未制作的重新开始或结算流程写成已完成。")
add_step(doc, 4, "在HealthPanel或专用控制对象上挂载PlayerHealthUI。把Player拖入Player Health，把5颗爱心按从左到右的顺序拖入Heart Images，把GameOverPanel拖入对应字段。")
add_code(doc, "代码9-1  PlayerHealth广播初始值并处理受伤", r'''
private void Start()
{
    HealthChanged?.Invoke(CurrentHealth, maximumHealth);
}

public void TakeDamage(int amount)
{
    if (amount <= 0 || IsDead || Time.time < nextDamageTime)
        return;

    CurrentHealth = Mathf.Max(0, CurrentHealth - amount);
    nextDamageTime = Time.time + damageInterval;
    HealthChanged?.Invoke(CurrentHealth, maximumHealth);

    if (IsDead) Die();
}
''')
add_body(doc, "Awake先把CurrentHealth设为maximumHealth，Start再主动广播一次。之所以不只等待TakeDamage，是因为UI必须在玩家尚未受伤时就显示满血。damageInterval形成短暂无敌间隔，避免敌人或陷阱的持续碰撞在同一瞬间扣掉多颗爱心。")
add_code(doc, "代码9-2  PlayerHealthUI订阅事件并刷新爱心", r'''
private void OnEnable()
{
    playerHealth.HealthChanged += UpdateHearts;
    playerHealth.Died += ShowGameOver;
    UpdateHearts(
        playerHealth.CurrentHealth,
        playerHealth.MaximumHealth);
    gameOverPanel.SetActive(false);
}

private void UpdateHearts(int currentHealth, int maximumHealth)
{
    for (int i = 0; i < heartImages.Length; i++)
        heartImages[i].enabled = i < currentHealth;
}
''')
add_body(doc, "OnEnable既订阅事件，又立即读取当前值；两种初始化路径同时存在，是为了兼容对象启用顺序和面板重新打开。OnDisable必须取消订阅，否则重复进入场景或反复启用对象后，同一个事件可能调用多次。")
add_figure_placeholder(doc, "图9-2  五颗爱心与GameOverPanel的Inspector绑定", "展示GameCanvas/HealthPanel/Heart1—Heart5层级，并在PlayerHealthUI中标出Player Health、Heart Images和Game Over Panel字段。", "使用当前SampleScene截图，把HealthPanel的左上角锚点和五个数组元素一并截入。")

add_subheading(doc, "四、制作滑翔能量条")
add_step(doc, 1, "在GlideEnergyPanel下创建能量图标与条形背景。图标使用Assets/Art/UI/Gameplay/UI_GlideEnergyIcon.png；能量条再创建一个Fill Image作为前景。")
add_step(doc, 2, "选择Fill Image，将Image Type设为Filled，Fill Method设为Horizontal，Fill Origin设为Left，Fill Amount初始设为1。这样脚本只需写入0～1的比例。")
add_step(doc, 3, "在GlideEnergyPanel挂载GlideEnergyUI，把Player上的PlayerMotor拖入Player字段，把Fill Image拖入Energy Fill。将整个面板放在HealthPanel下方。")
add_code(doc, "代码9-3  将PlayerMotor能量同步到填充图", r'''
private void OnEnable()
{
    player.GlideEnergyChanged += UpdateEnergy;
    UpdateEnergy(
        player.CurrentGlideEnergy,
        player.MaximumGlideEnergy);
}

private void UpdateEnergy(float current, float maximum)
{
    energyFill.fillAmount =
        maximum <= 0f ? 0f : current / maximum;
}
''')
add_body(doc, "PlayerMotor在Awake中把当前能量设为最大值，在Start中主动触发GlideEnergyChanged。滑翔消耗、地面恢复和EnergyShard补充都统一调用能量更新方法，因此UI不需要知道能量为什么变化。")
add_note(doc, "常见故障", "若能量条进入游戏时为空、第一次滑翔后才出现，先检查PlayerMotor.Start是否广播初始值，再检查GlideEnergyUI.OnEnable是否主动调用UpdateEnergy。不要用每帧读取fillAmount来掩盖初始化顺序问题。")

add_subheading(doc, "五、制作EnergyShard收集数量")
add_step(doc, 1, "在EnergyShardCounter下创建Image与Text。Image使用Assets/Art/UI/Gameplay/UI_EnergyShardIcon.png；Text使用UGUI的Text组件，初始内容可写为“× 0”。")
add_step(doc, 2, "在计数对象上挂载EnergyShardCounterUI，把PlayerCollectibles和Text拖入对应字段。运行时收集EnergyShard后，PlayerCollectibles增加数量并广播EnergyShardCountChanged。")
add_code(doc, "代码9-4  晶体数量的事件更新", r'''
private void OnEnable()
{
    playerCollectibles.EnergyShardCountChanged += UpdateCount;
    UpdateCount(playerCollectibles.EnergyShardCount);
}

private void UpdateCount(int count)
{
    countText.text = "× " + count;
}
''')
add_body(doc, "数量文本只承担显示职责。EnergyShard仍由收集脚本负责播放Collected动画、增加滑翔能量并在0.5秒后删除；UI不直接访问场景中的晶体对象。")
add_table(doc, "表9-4  HUD数据、事件与显示组件", ["数据来源", "事件/属性", "显示脚本", "可视结果"], [
    ["PlayerHealth", "HealthChanged、Died", "PlayerHealthUI", "五颗爱心与GameOverPanel"],
    ["PlayerMotor", "GlideEnergyChanged", "GlideEnergyUI", "横向填充能量条"],
    ["PlayerCollectibles", "EnergyShardCountChanged", "EnergyShardCounterUI", "晶体数量文字"],
], widths=[4.0, 4.5, 4.3, 3.8])

add_subheading(doc, "六、验证HUD的初始显示与变化")
add_table(doc, "表9-5  HUD测试用例", ["编号", "操作", "预期结果", "排查重点"], [
    ["1", "直接运行SampleScene，不做任何操作", "5颗爱心、满能量、晶体0立即显示", "Start广播与OnEnable主动刷新"],
    ["2", "进入机械鸟Attack或陷阱DamageArea", "一次伤害隐藏1颗爱心", "PlayerHealth引用与无敌间隔"],
    ["3", "空中重新按住Space滑翔", "能量条持续下降", "Fill类型与PlayerMotor事件"],
    ["4", "落地等待", "能量条逐步恢复", "Grounded判定与事件触发"],
    ["5", "收集EnergyShard", "数量+1且能量增加", "PlayerCollectibles与两个UI模块"],
    ["6", "生命降为0", "GameOverPanel显示并暂停时间", "Died事件与Time.timeScale"],
], widths=[1.4, 5.1, 5.0, 5.1])

# 任务二
add_task(doc, "任务二 制作交互提示与World Space UI")
add_body(doc, "并非所有UI都应固定在屏幕角落。交互按键需要指向当前可操作对象，对话内容和警觉图标更适合直接出现在角色头顶。本任务把场景对象事件转换成空间中的清晰提示。")

add_subheading(doc, "一、扩展通用交互信息")
add_body(doc, "IInteractable接口除CanInteract和Interact外，还提供InteractionPrompt，用于描述当前动作。PlayerInteractor维护附近对象集合，选择距离最近且允许互动的目标，并通过TargetChanged通知UI。这样Mailbox与Guide可以共用同一套E键提示。")
add_code(doc, "代码9-5  可交互对象向UI提供提示文字", r'''
public interface IInteractable
{
    bool CanInteract { get; }
    string InteractionPrompt { get; }
    void Interact(PlayerInteractor interactor);
}

public event Action<IInteractable> TargetChanged;
public IInteractable CurrentTarget { get; private set; }
''')
add_body(doc, "CurrentTarget发生变化时才触发TargetChanged，UI不需要在Update中重复搜索所有交互对象。真正按下E后，PlayerInteractor仍调用CurrentTarget.Interact(this)，显示与行为保持分离。")

add_subheading(doc, "二、制作E键交互提示")
add_step(doc, 1, "在GameCanvas下创建InteractionPromptController，并在其下创建PromptPanel。PromptPanel包含按键图标与Text；图标使用Assets/Art/UI/Gameplay/UI_InteractKeyE.png。")
add_step(doc, 2, "将PromptPanel默认设为不激活。在控制对象上挂载InteractionPromptUI，把Player的PlayerInteractor、PromptPanel和提示Text分别拖入字段。")
add_step(doc, 3, "若脚本提供屏幕偏移量，将其调整到可交互对象上方。运行时，脚本把目标的世界坐标通过Camera.WorldToScreenPoint换算为屏幕坐标，再设置PromptPanel位置。")
add_code(doc, "代码9-6  显示最近目标的提示并跟随位置", r'''
private void ShowTarget(IInteractable target)
{
    currentTarget = target;
    bool shouldShow = target != null && target.CanInteract;
    promptPanel.gameObject.SetActive(shouldShow);

    if (shouldShow && promptText != null)
        promptText.text = target.InteractionPrompt;
}

private void LateUpdate()
{
    if (!(currentTarget is MonoBehaviour target) ||
        target == null || Camera.main == null)
        return;

    Vector3 worldPosition =
        target.transform.position + Vector3.up * heightOffset;
    promptPanel.position =
        Camera.main.WorldToScreenPoint(worldPosition);
}
''')
add_body(doc, "使用LateUpdate可在场景对象完成本帧移动后再更新提示位置，减少跟随抖动。如果目标离开感应范围、CanInteract变为false或对象被销毁，PlayerInteractor会重新选择目标并隐藏提示。")
add_table(doc, "表9-6  当前交互提示对应关系", ["对象", "出现条件", "提示作用", "按E结果"], [
    ["Guide", "进入对话检测范围且可对话", "提示与NPC交谈", "锁定移动并逐句对话"],
    ["Mailbox", "进入范围且尚未投递", "提示执行投递", "Player播放Deliver，邮箱进入Delivered"],
], widths=[3.2, 5.0, 4.2, 4.2])
add_figure_placeholder(doc, "图9-3  E键提示对象层级与屏幕跟随", "展示GameCanvas/InteractionPromptController/PromptPanel层级、E键图标和文字引用；旁边给出目标世界坐标转换为屏幕坐标的示意。", "使用当前SampleScene运行截图，分别截取靠近Guide与Mailbox时的提示。")

add_subheading(doc, "三、为Guide创建头顶对话框")
add_step(doc, 1, "在Guide下创建Canvas，命名为GuideDialogueCanvas。Render Mode设为World Space，局部位置Y约为3.1，Scale设为(0.01,0.01,0.01)，Sorting Order设为200。")
add_step(doc, 2, "在Canvas下创建DialoguePanel与DialogueText。DialoguePanel使用Assets/Art/UI/Gameplay/UI_DialogueBubble.png作为背景；Text使用UGUI Text，设置适合气泡的字号、颜色、对齐和自动换行。")
add_step(doc, 3, "把DialoguePanel默认设为不激活。在GuideDialogueCanvas上挂载NPCDialogueUI，把GuideInteraction、DialoguePanel和DialogueText拖入字段。")
add_code(doc, "代码9-7  Guide事件驱动的对话框", r'''
private void OnEnable()
{
    guide.DialogueLineChanged += ShowLine;
    guide.DialogueEnded += HideDialogue;
    HideDialogue();
}

private void ShowLine(string line)
{
    dialogueText.text = line;
    dialoguePanel.SetActive(true);
}

private void HideDialogue()
{
    dialoguePanel.SetActive(false);
}
''')
add_body(doc, "GuideInteraction每按一次E触发DialogueLineChanged，并继续把同一句输出到Console，便于教学阶段同时观察逻辑和画面。最后一句显示后，再按一次E结束对话；玩家离开范围也会触发DialogueEnded并恢复移动。")
add_note(doc, "世界空间缩放", "World Space Canvas的RectTransform尺寸仍以UI像素为单位，放进2D场景后通常需要把Transform Scale调得很小。若气泡巨大，不要先把文字字号改成1，应先检查Canvas缩放。")

add_subheading(doc, "四、为机械鸟创建警觉提示")
add_step(doc, 1, "在Automaton Bird下创建AlertCanvas，Render Mode设为World Space，局部位置Y约为2.15，Scale按角色尺寸缩小，Sorting Order设为210。")
add_step(doc, 2, "在AlertCanvas下创建AlertIcon，Source Image使用Assets/Art/UI/Gameplay/UI_AlertIcon.png，保持长宽比，并默认隐藏。")
add_step(doc, 3, "挂载EnemyAlertUI，把AutomatonBirdController与AlertIcon拖入字段。脚本订阅AlertChanged，并用enemy.IsAlerted完成首次同步。")
add_code(doc, "代码9-8  只在Alert状态显示图标", r'''
private void OnEnable()
{
    enemy.AlertChanged += ShowAlert;
    ShowAlert(enemy.IsAlerted);
}

private void ShowAlert(bool shouldShow)
{
    alertIcon.SetActive(shouldShow);
}
''')
add_body(doc, "机械鸟只有处于Alert状态时IsAlerted才为true，因此图标在机械鸟刚发现玩家、停止移动并播放Alert动画时显示；进入Chase后立即隐藏。该反馈用于提醒玩家“已被发现”，不应在整个追逐期间常亮。")
add_table(doc, "表9-7  两类World Space UI配置", ["项目", "Guide对话框", "机械鸟警觉"], [
    ["父对象", "Guide", "Automaton Bird"],
    ["局部高度", "约Y=3.1", "约Y=2.15"],
    ["Sorting Order", "200", "210"],
    ["显示事件", "DialogueLineChanged / DialogueEnded", "AlertChanged"],
    ["初始状态", "DialoguePanel隐藏", "AlertIcon按IsAlerted同步"],
], widths=[4.0, 6.3, 6.3])
add_figure_placeholder(doc, "图9-4  Guide对话框与机械鸟警觉图标", "并列展示GuideDialogueCanvas和AlertCanvas在Scene视图中的位置，以及运行时对话气泡和警觉图标的实际效果。", "截图中保留Canvas的World Space、Scale与Sorting Order字段，便于学生复现。")

add_subheading(doc, "五、处理遮挡、朝向与摄像机边界")
add_body(doc, "World Space UI可能被场景Sprite遮挡。当前项目通过较高的Sorting Order保证对话框和警觉图标显示在主要角色与平台前方。若Canvas使用独立Sorting Layer，也应保证它在Platform之后绘制。")
add_body(doc, "Guide通过SpriteRenderer.flipX朝向Player，但对话Canvas是Guide的子对象。如果直接翻转整个Guide Transform，文字也可能镜像；当前做法只翻转SpriteRenderer，因此UI方向保持正常。")
add_table(doc, "表9-8  空间UI常见问题与处理", ["现象", "原因", "处理方法"], [
    ["气泡被平台盖住", "Canvas排序低于Platform", "提高Sorting Order或选择前景Sorting Layer"],
    ["文字左右镜像", "翻转了父对象Transform", "只翻转SpriteRenderer.flipX"],
    ["提示跑到屏幕外", "目标接近摄像机边缘", "后续可对屏幕坐标Clamp；当前先记录为扩展项"],
    ["警觉图标一直显示", "未在状态切换时广播false", "检查AlertChanged与OnDisable"],
    ["对话开始时看不到面板", "Panel初始/事件引用错误", "核对DialogueLineChanged订阅与字段拖拽"],
], widths=[4.2, 5.2, 7.2])

# 任务三
add_task(doc, "任务三 实现开始菜单、暂停菜单与设置")
add_body(doc, "系统界面决定玩家如何进入、离开和暂停游戏。当前项目使用独立StartMenu场景作为入口，在SampleScene中用单独的PauseMenuCanvas覆盖HUD，并让两个入口共用SettingsMenu脚本。")

add_subheading(doc, "一、创建StartMenu场景与主界面")
add_step(doc, 1, "新建场景并保存为Assets/Scenes/StartMenu.unity。在Hierarchy中创建StartMenuCanvas与EventSystem。Canvas设为Screen Space - Overlay，Canvas Scaler参考分辨率为1920×1080、Match为0.5，Sorting Order设为100。")
add_step(doc, 2, "在StartMenuCanvas下创建GameTitle与EnglishTitle，用于显示《星跃邮差》及英文副标题；再创建MainMenuPanel作为按钮容器。")
add_step(doc, 3, "在MainMenuPanel下创建StartGameButton、SettingsButton与QuitButton。三个按钮分别显示“开始游戏”“设置”“退出游戏”，并设置Normal、Highlighted、Pressed颜色，使键盘或鼠标操作时有明确反馈。")
add_step(doc, 4, "创建SettingsPanel，与MainMenuPanel同级，并默认隐藏。SettingsPanel包含ResolutionDropdown、MusicVolumeSlider、VolumeValue和BackButton。")
add_step(doc, 5, "在StartMenuCanvas或空控制对象上挂载MainMenuController与SettingsMenu，把面板、Dropdown、Slider、Text按Inspector字段逐一拖入。")
add_table(doc, "表9-9  StartMenu主要层级", ["父对象", "子对象", "组件/职责"], [
    ["StartMenuCanvas", "GameTitle、EnglishTitle", "显示游戏标题"],
    ["StartMenuCanvas", "MainMenuPanel", "开始、设置、退出按钮容器"],
    ["StartMenuCanvas", "SettingsPanel", "分辨率、音量与返回"],
    ["场景根节点", "EventSystem", "InputSystemUIInputModule接收UI输入"],
], widths=[4.0, 5.2, 7.4])
add_code(doc, "代码9-9  开始游戏与退出游戏", r'''
public void StartGame()
{
    Time.timeScale = 1f;
    SceneManager.LoadScene(gameSceneName);
}

public void QuitGame()
{
    Application.Quit();
#if UNITY_EDITOR
    UnityEditor.EditorApplication.isPlaying = false;
#endif
}
''')
add_body(doc, "StartGame先把Time.timeScale恢复为1，避免从暂停或失败状态重新进入游戏时仍处于冻结状态。gameSceneName当前为SampleScene。QuitGame在正式构建中退出程序，在Unity编辑器中则停止Play Mode，便于直接测试按钮。")
add_figure_placeholder(doc, "图9-5  StartMenu场景层级与主菜单", "左侧展示StartMenuCanvas的标题、MainMenuPanel与SettingsPanel层级；右侧展示运行时标题及三个主按钮。", "使用当前StartMenu场景截图，标出SettingsPanel默认关闭和EventSystem使用InputSystemUIInputModule。")

add_subheading(doc, "二、绑定主菜单按钮并配置Build Settings")
add_step(doc, 1, "选择StartGameButton，在Button.On Click列表中添加MainMenuController所在对象，选择MainMenuController.StartGame。")
add_step(doc, 2, "选择SettingsButton，绑定SettingsMenu.OpenSettings；选择QuitButton，绑定MainMenuController.QuitGame。")
add_step(doc, 3, "选择BackButton，绑定SettingsMenu.CloseSettings。检查OpenSettings会关闭MainMenuPanel并打开SettingsPanel，CloseSettings执行相反操作。")
add_step(doc, 4, "打开File→Build Settings，把StartMenu与SampleScene加入Scenes In Build，并保证StartMenu索引为0、SampleScene索引为1。脚本按场景名称加载，因此名称拼写也必须一致。")
add_table(doc, "表9-10  主菜单按钮事件绑定", ["按钮", "On Click方法", "结果"], [
    ["StartGameButton", "MainMenuController.StartGame", "加载SampleScene"],
    ["SettingsButton", "SettingsMenu.OpenSettings", "主菜单隐藏，设置面板显示"],
    ["QuitButton", "MainMenuController.QuitGame", "退出构建或停止编辑器运行"],
    ["BackButton", "SettingsMenu.CloseSettings", "返回MainMenuPanel"],
], widths=[4.5, 6.3, 5.8])
add_note(doc, "构建入口", "直接运行SampleScene只能测试关卡HUD与暂停菜单；验证完整流程时，应从Build Settings索引0的StartMenu进入。")

add_subheading(doc, "三、在SampleScene中创建暂停菜单")
add_step(doc, 1, "在SampleScene中新建PauseMenuCanvas，不要把暂停面板塞进GameCanvas。Render Mode设为Screen Space - Overlay，Canvas Scaler与GameCanvas一致，Sorting Order设为1000，确保暂停界面覆盖HUD。")
add_step(doc, 2, "在PauseMenuCanvas下创建PausePanel并四向拉伸。先放置半透明全屏遮罩，再在中央创建PauseCard。PauseCard下放ResumeButton、SettingsButton和QuitButton。")
add_step(doc, 3, "创建与PausePanel同级的SettingsPanel，结构与StartMenu中的设置面板一致。PausePanel与SettingsPanel初始都可在编辑器中保持激活，脚本Start会统一关闭，便于在编辑状态下调整布局。")
add_step(doc, 4, "在PauseMenuCanvas挂载PauseMenuController与SettingsMenu。PauseMenuController引用PausePanel、SettingsPanel和SettingsMenu；SettingsMenu的Previous Panel指向PausePanel。")
add_step(doc, 5, "绑定按钮：ResumeButton→ResumeGame，SettingsButton→OpenSettings，QuitButton→QuitGame，设置面板BackButton→CloseSettings。")
add_code(doc, "代码9-10  Esc切换暂停、设置与继续", r'''
private void Update()
{
    if (Keyboard.current == null ||
        !Keyboard.current.escapeKey.wasPressedThisFrame)
        return;

    if (settingsPanel.activeSelf)
        settingsMenu.CloseSettings();
    else if (IsPaused)
        ResumeGame();
    else
        PauseGame();
}

public void PauseGame()
{
    IsPaused = true;
    pausePanel.SetActive(true);
    Time.timeScale = 0f;
}
''')
add_body(doc, "Esc具有分层返回规则：设置面板打开时先返回暂停主面板；已经暂停时继续游戏；未暂停时打开暂停菜单。Time.timeScale=0会停止大多数依赖缩放时间的动画、协程和物理更新，但Update仍能读取Esc和UI输入。")
add_code(doc, "代码9-11  恢复游戏并防止时间残留", r'''
public void ResumeGame()
{
    IsPaused = false;
    pausePanel.SetActive(false);
    settingsPanel.SetActive(false);
    Time.timeScale = 1f;
}

private void OnDisable()
{
    if (IsPaused)
        Time.timeScale = 1f;
}
''')
add_body(doc, "OnDisable是兜底清理：如果对象在暂停状态被销毁、场景切换或停止运行，时间缩放必须恢复。否则下一次运行可能看似“所有角色都不动”。")
add_figure_placeholder(doc, "图9-6  PauseMenuCanvas层级与覆盖关系", "展示PauseMenuCanvas/PausePanel/PauseCard/按钮与SettingsPanel层级，并标出Sorting Order=1000；运行图中可看到半透明遮罩覆盖GameCanvas。", "使用SampleScene截图，同时显示PauseMenuController与SettingsMenu的引用字段。")

add_subheading(doc, "四、制作分辨率设置")
add_body(doc, "SettingsMenu在Awake中读取Screen.resolutions，过滤相同宽高的重复项，把可用分辨率写入Dropdown，并根据PlayerPrefs中保存的宽高选择默认项。可用选项数量由当前显示器和系统决定，不应在教材中写死。")
add_code(doc, "代码9-12  构建分辨率选项", r'''
foreach (Resolution resolution in Screen.resolutions)
{
    bool alreadyAdded = resolutions.Exists(item =>
        item.width == resolution.width &&
        item.height == resolution.height);

    if (alreadyAdded) continue;

    resolutions.Add(resolution);
    optionNames.Add(
        resolution.width + " × " + resolution.height);
}

resolutionDropdown.AddOptions(optionNames);
resolutionDropdown.SetValueWithoutNotify(selectedIndex);
resolutionDropdown.RefreshShownValue();
''')
add_step(doc, 1, "选择ResolutionDropdown，在On Value Changed(Int32)中添加SettingsMenu所在对象，绑定SettingsMenu.SetResolution。")
add_step(doc, 2, "运行后展开Dropdown，确认选项来自当前系统；切换选项后，Screen.SetResolution使用当前fullScreenMode并保存宽高。")
add_step(doc, 3, "停止并重新运行，确认保存的宽高能够被选中。若编辑器Game视图未改变窗口尺寸，应以构建版或显示文本为准，不把编辑器预览误判为脚本失败。")

add_subheading(doc, "五、制作音量设置")
add_step(doc, 1, "选择MusicVolumeSlider，将Min Value设为0、Max Value设为1，Whole Numbers关闭。旁边的VolumeValue使用Text显示0%～100%。")
add_step(doc, 2, "在Slider.On Value Changed(Single)中绑定SettingsMenu.SetMusicVolume。Awake从PlayerPrefs读取MusicVolume并用SetValueWithoutNotify设置滑块，避免初始化时重复触发回调。")
add_code(doc, "代码9-13  保存并显示全局音量", r'''
public void SetMusicVolume(float volume)
{
    volume = Mathf.Clamp01(volume);
    AudioListener.volume = volume;
    volumeValueText.text =
        Mathf.RoundToInt(volume * 100f) + "%";

    PlayerPrefs.SetFloat("MusicVolume", volume);
    PlayerPrefs.Save();
}
''')
add_body(doc, "字段和界面名称沿用“音乐音量”，但当前实现直接修改AudioListener.volume，因此游戏中的所有AudioSource都会一起变化。若以后需要分别控制背景音乐、环境音和音效，应新增AudioMixer及暴露参数，再替换此方法；本章不把该扩展写成已完成。")
add_table(doc, "表9-11  SettingsMenu当前持久化项目", ["设置项", "PlayerPrefs键", "写入对象", "当前作用范围"], [
    ["音量", "MusicVolume", "AudioListener.volume", "全局音频"],
    ["分辨率宽", "ResolutionWidth", "Screen.SetResolution", "显示宽度"],
    ["分辨率高", "ResolutionHeight", "Screen.SetResolution", "显示高度"],
], widths=[3.6, 4.2, 4.6, 4.2])
add_figure_placeholder(doc, "图9-7  设置面板的分辨率与音量绑定", "展示ResolutionDropdown、MusicVolumeSlider、VolumeValue与BackButton，并在Inspector中标出On Value Changed绑定。", "分别截取StartMenu与PauseMenu中的设置入口，强调两者复用同一SettingsMenu脚本。")

add_subheading(doc, "六、配置EventSystem与UI输入")
add_body(doc, "StartMenu场景与SampleScene都使用EventSystem和InputSystemUIInputModule。其Actions Asset引用Assets/Settings/Input/UIInputActions.inputactions。UI Action Map包含Navigate、Submit、Cancel、Point、Click、ScrollWheel、MiddleClick与RightClick。")
add_table(doc, "表9-12  当前UI输入映射", ["动作", "当前主要输入", "用途"], [
    ["Navigate", "键盘方向键", "在按钮与控件间移动选择"],
    ["Submit", "Enter、Space", "确认当前按钮或控件"],
    ["Cancel", "Esc", "取消/返回；暂停逻辑另由脚本读取Esc"],
    ["Point", "鼠标位置", "指针定位"],
    ["Click", "鼠标左键", "点击按钮、Dropdown和Slider"],
    ["ScrollWheel", "鼠标滚轮", "滚动可滚动控件"],
], widths=[3.4, 5.2, 8.0])
add_body(doc, "当前工程没有把Gamepad绑定作为已完成内容。若后续增加手柄，需要在UIInputActions中添加对应Navigate、Submit和Cancel绑定，并为菜单设置初始Selected对象与清晰的Navigation顺序。")
add_step(doc, 1, "分别打开StartMenu和SampleScene，选择EventSystem，确认Input System UI Input Module的Actions Asset不为空。")
add_step(doc, 2, "运行StartMenu，不使用鼠标，按方向键切换按钮，按Enter或Space确认；再使用鼠标打开Dropdown和拖动Slider。")
add_step(doc, 3, "进入SampleScene后按Esc打开暂停菜单；进入设置后再按Esc，应先回到暂停主面板；再次按Esc才恢复游戏。")

add_subheading(doc, "七、完成菜单流程与适配测试")
add_table(doc, "表9-13  系统界面测试矩阵", ["编号", "测试路径", "预期结果", "失败时检查"], [
    ["1", "StartMenu→开始游戏", "进入SampleScene且timeScale=1", "Build Settings与场景名"],
    ["2", "StartMenu→设置→返回", "只在两个面板间切换", "previousPanel引用"],
    ["3", "游戏中按Esc", "暂停面板显示、角色与机关停止", "PausePanel与timeScale"],
    ["4", "暂停→设置→Esc", "回到暂停主面板，仍保持暂停", "Esc分层判断顺序"],
    ["5", "拖动音量后重新运行", "滑块和百分比读取保存值", "PlayerPrefs与Awake"],
    ["6", "切换分辨率", "Dropdown选中并保存宽高", "SetResolution绑定"],
    ["7", "窗口改为4:3或超宽", "HUD不漂移，中央菜单不裁切", "锚点、拉伸与Canvas Scaler"],
    ["8", "生命耗尽后停止运行", "下次运行时间恢复正常", "OnDestroy/OnDisable清理"],
], widths=[1.4, 5.0, 5.2, 5.0])
add_note(doc, "测试原则", "截图只能证明某一帧的外观，不能证明按钮流程、事件订阅和时间恢复正确。每个界面都要沿“进入—操作—返回—再次进入”的完整路径验证。")
add_figure_placeholder(doc, "图9-8  主菜单与暂停菜单完整导航流程", "绘制StartMenu→SampleScene、主菜单→设置→返回、游戏→暂停→设置→返回→继续的流程图；标出SceneManager.LoadScene与Time.timeScale变化点。", "使用教材式流程图，保留返回路径和异常清理节点，不只展示单向箭头。")

add_subheading(doc, "八、使用AI辅助检查而不替代工程验证")
add_body(doc, "AI适合根据Hierarchy和脚本清单检查命名、遗漏引用、状态文案与测试用例，也可以生成不同宽高比下的风险清单。但AI无法从一张效果图判断Button事件是否绑定、事件是否取消订阅或Time.timeScale是否恢复。")
add_table(doc, "表9-14  AI辅助UI工作的输入与人工验证", ["AI任务", "应提供的工程信息", "必须人工验证"], [
    ["检查HUD信息层级", "Canvas层级、数值变化规则、截图", "是否遮挡玩法与首次显示"],
    ["检查菜单流程", "按钮清单、返回规则、场景顺序", "每条按钮路径可操作"],
    ["生成测试矩阵", "分辨率、输入设备、关键状态", "逐项复测并记录证据"],
    ["优化提示文案", "触发条件、玩家下一步、字符限制", "实际Text是否换行或裁切"],
], widths=[4.0, 5.8, 6.8])
add_note(doc, "提示词示例", "请依据《星跃邮差》当前Canvas层级与事件列表，检查首次进入场景、受伤、滑翔、收集、靠近Guide、机械鸟警觉、打开暂停与返回设置八条路径。只报告可由给定Hierarchy、Inspector和运行记录支持的问题，不虚构未实现的手柄、AudioMixer或结算界面。")

# 项目实训
add_label(doc, "【项目实训】")
add_task(doc, "《星跃邮差》UI系统复现与验收")
add_body(doc, "以当前工程为基准，独立复现GameCanvas、两类World Space UI、StartMenuCanvas与PauseMenuCanvas，并完成事件绑定、按钮流程和适配测试。不得通过在Update中持续Find对象代替事件订阅，也不得把规划中的功能写入完成清单。")
add_table(doc, "表9-15  项目实训任务书", ["任务模块", "主要任务", "必备成果"], [
    ["HUD", "制作生命、滑翔能量与晶体数量", "GameCanvas层级与事件绑定"],
    ["场景提示", "制作E键提示、Guide对话和敌人警觉", "屏幕/世界空间UI"],
    ["开始菜单", "完成开始、设置与退出", "StartMenu场景与按钮事件"],
    ["暂停与设置", "完成Esc、返回、分辨率与音量", "PauseMenuCanvas与SettingsMenu"],
    ["测试", "验证首次显示、导航、宽高比和时间恢复", "测试矩阵、截图与问题记录"],
], widths=[3.6, 6.5, 6.5])
add_step(doc, 1, "绘制当前UI信息架构图，标明每个Canvas的渲染模式、场景归属、排序顺序和数据来源。")
add_step(doc, 2, "按左上锚点完成HealthPanel、GlideEnergyPanel和EnergyShardCounter，运行后先验证初始值，再验证受伤、滑翔与收集。")
add_step(doc, 3, "完成InteractionPromptController、GuideDialogueCanvas和AlertCanvas，验证目标切换、对话结束与Alert→Chase时隐藏。")
add_step(doc, 4, "从StartMenu创建完整入口，按Build Settings顺序进入SampleScene；验证SettingsPanel的打开、保存与返回。")
add_step(doc, 5, "在SampleScene中验证Esc暂停、设置返回、继续游戏和停止运行后的时间恢复。")
add_step(doc, 6, "至少选择16:9、4:3和超宽三种Game视图比例，检查左上HUD、中央菜单、世界空间提示和长文本。")
add_step(doc, 7, "整理测试证据。每条问题记录应包含复现步骤、观察结果、预期结果、修改内容和复测结论。")
add_figure_placeholder(doc, "图9-9  项目实训成果包结构", "中心为四类Canvas，周围连接Hierarchy截图、Inspector绑定、脚本事件、按钮流程、适配截图、测试矩阵和问题记录。", "使用统一文件夹命名与箭头标明依赖关系，保留复核与回退节点。")
add_table(doc, "表9-16  项目实训提交材料清单", ["材料", "最低要求", "自检"], [
    ["界面层级", "五类Canvas名称与父子关系清晰", "□"],
    ["HUD绑定", "首次显示正确，三类数值变化正常", "□"],
    ["空间UI", "交互、对话、警觉出现与隐藏时机正确", "□"],
    ["菜单流程", "开始、暂停、设置、返回、退出可复现", "□"],
    ["适配证据", "至少三种宽高比与键盘/鼠标路径", "□"],
    ["问题记录", "包含修复前后与复测结论", "□"],
], widths=[4.0, 10.2, 2.4])
add_table(doc, "表9-17  项目实训评价建议", ["评价维度", "权重", "优秀表现"], [
    ["信息与层级", "20%", "Canvas职责清晰，命名与锚点一致"],
    ["技术实现", "30%", "事件订阅、首次刷新、引用与返回稳定"],
    ["交互流程", "20%", "主菜单、暂停和设置路径完整"],
    ["适配与可读性", "20%", "多宽高比下无关键遮挡与裁切"],
    ["文档与证据", "10%", "工程事实、截图、测试记录可追溯"],
], widths=[4.2, 3.0, 9.4])

add_label(doc, "【课后思考】")
add_body(doc, "1. 为什么PlayerHealthUI和GlideEnergyUI既要在OnEnable中主动刷新，又要让数据组件在Start中广播初始值？", no_indent=True)
add_body(doc, "2. Screen Space UI与World Space UI分别适合显示哪些信息？两者的排序和缩放问题有何不同？", no_indent=True)
add_body(doc, "3. 为什么暂停菜单需要独立Canvas并把Sorting Order设得高于GameCanvas？", no_indent=True)
add_body(doc, "4. 当前“音乐音量”为什么实际上会影响全部声音？若要分开控制BGM与SFX，需要增加哪些工程内容？", no_indent=True)
add_body(doc, "5. 当前UI输入尚未完成手柄支持。若扩展到手柄，需要补充哪些Action绑定、默认焦点与导航测试？", no_indent=True)
add_body(doc, "6. 如果Guide靠近屏幕边缘时对话框被裁切，应在世界空间布局或屏幕空间跟随策略中怎样改进？", no_indent=True)

doc.save(OUTPUT)
print(OUTPUT)
