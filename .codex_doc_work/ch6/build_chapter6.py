from copy import deepcopy
from pathlib import Path

from docx import Document
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor


SOURCE = Path(r"E:\写教材\样章06_AI辅助游戏交互逻辑开发.docx")
OUTPUT = Path(r"E:\unitywork\XingYueYouChai\教材输出\项目六_AI辅助游戏交互逻辑开发_工程配置版.docx")

TABLE_WIDTH = Inches(6.55)
HEADER_FILL = "CFE2F3"
ALT_FILL = "F5F8FA"
CODE_FILL = "F3F3F3"
FIGURE_FILL = "F2F2F2"
BORDER_COLOR = "B7B7B7"


def set_cell_fill(cell, color):
    properties = cell._tc.get_or_add_tcPr()
    shading = properties.find(qn("w:shd"))
    if shading is None:
        shading = OxmlElement("w:shd")
        properties.append(shading)
    shading.set(qn("w:fill"), color)


def set_cell_margins(cell, top=70, start=80, bottom=70, end=80):
    properties = cell._tc.get_or_add_tcPr()
    margins = properties.first_child_found_in("w:tcMar")
    if margins is None:
        margins = OxmlElement("w:tcMar")
        properties.append(margins)
    for name, value in (("top", top), ("start", start), ("bottom", bottom), ("end", end)):
        element = margins.find(qn(f"w:{name}"))
        if element is None:
            element = OxmlElement(f"w:{name}")
            margins.append(element)
        element.set(qn("w:w"), str(value))
        element.set(qn("w:type"), "dxa")


def set_table_borders(table, color=BORDER_COLOR, size="6"):
    properties = table._tbl.tblPr
    borders = properties.first_child_found_in("w:tblBorders")
    if borders is None:
        borders = OxmlElement("w:tblBorders")
        properties.append(borders)
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        element = borders.find(qn(f"w:{edge}"))
        if element is None:
            element = OxmlElement(f"w:{edge}")
            borders.append(element)
        element.set(qn("w:val"), "single")
        element.set(qn("w:sz"), size)
        element.set(qn("w:space"), "0")
        element.set(qn("w:color"), color)


def set_repeat_table_header(row):
    properties = row._tr.get_or_add_trPr()
    marker = OxmlElement("w:tblHeader")
    marker.set(qn("w:val"), "true")
    properties.append(marker)


def set_run_font(run, latin="Times New Roman", east_asia="宋体", size=10.5, bold=None):
    run.font.name = latin
    run.font.size = Pt(size)
    run.font.color.rgb = RGBColor(0, 0, 0)
    if bold is not None:
        run.bold = bold
    run._element.get_or_add_rPr().get_or_add_rFonts().set(qn("w:eastAsia"), east_asia)


def clear_document_body(document):
    body = document._element.body
    section_properties = body.sectPr
    for child in list(body):
        if child is not section_properties:
            body.remove(child)


def add_styled_paragraph(document, text="", style="Normal", bold=False, no_indent=False):
    paragraph = document.add_paragraph(style=style)
    if no_indent:
        paragraph.paragraph_format.first_line_indent = Pt(0)
    if text:
        run = paragraph.add_run(text)
        run.bold = bold
    return paragraph


def add_label(document, text):
    paragraph = add_styled_paragraph(document, style="Normal", no_indent=True)
    run = paragraph.add_run(f"【{text}】")
    run.bold = True
    return paragraph


def add_task(document, text):
    paragraph = add_styled_paragraph(document, text, style="任务")
    paragraph.paragraph_format.keep_with_next = True
    return paragraph


def add_section_heading(document, number, text):
    paragraph = add_styled_paragraph(document, f"{number}、{text}", style="三级一、")
    paragraph.paragraph_format.keep_with_next = True
    return paragraph


def add_step(document, number, title, explanation):
    paragraph = add_styled_paragraph(document, style="Normal")
    first = paragraph.add_run(f"步骤{number}  {title}。")
    first.bold = True
    paragraph.add_run(explanation)
    return paragraph


def add_caption(document, text):
    paragraph = add_styled_paragraph(document, text, style="图样式")
    paragraph.paragraph_format.keep_with_next = True
    return paragraph


def add_data_table(document, caption, headers, rows, widths=None, center_columns=None):
    add_caption(document, caption)
    table = document.add_table(rows=1, cols=len(headers))
    table.style = "Normal Table"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    set_table_borders(table)

    if widths is None:
        widths = [TABLE_WIDTH / len(headers)] * len(headers)
    if center_columns is None:
        center_columns = set()
    else:
        center_columns = set(center_columns)

    header_row = table.rows[0]
    set_repeat_table_header(header_row)
    for index, text in enumerate(headers):
        cell = header_row.cells[index]
        cell.width = widths[index]
        set_cell_fill(cell, HEADER_FILL)
        set_cell_margins(cell)
        cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
        paragraph = cell.paragraphs[0]
        paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
        paragraph.paragraph_format.first_line_indent = Pt(0)
        run = paragraph.add_run(str(text))
        set_run_font(run, latin="Arial", east_asia="黑体", size=9.5, bold=True)

    for row_index, values in enumerate(rows):
        cells = table.add_row().cells
        for column_index, value in enumerate(values):
            cell = cells[column_index]
            cell.width = widths[column_index]
            set_cell_margins(cell)
            cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
            if row_index % 2 == 1:
                set_cell_fill(cell, ALT_FILL)
            paragraph = cell.paragraphs[0]
            paragraph.paragraph_format.first_line_indent = Pt(0)
            paragraph.alignment = (
                WD_ALIGN_PARAGRAPH.CENTER
                if column_index in center_columns
                else WD_ALIGN_PARAGRAPH.LEFT
            )
            run = paragraph.add_run(str(value))
            set_run_font(run, size=9.5)
    document.add_paragraph().paragraph_format.space_after = Pt(0)
    return table


def add_code_block(document, caption, code):
    add_caption(document, caption)
    table = document.add_table(rows=1, cols=1)
    table.style = "Normal Table"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    set_table_borders(table)
    cell = table.cell(0, 0)
    cell.width = TABLE_WIDTH
    set_cell_fill(cell, CODE_FILL)
    set_cell_margins(cell, top=100, start=110, bottom=100, end=110)
    paragraph = cell.paragraphs[0]
    paragraph.paragraph_format.first_line_indent = Pt(0)
    paragraph.paragraph_format.space_after = Pt(0)
    paragraph.paragraph_format.line_spacing = 1.0
    run = paragraph.add_run(code.strip("\n"))
    set_run_font(run, latin="Consolas", east_asia="微软雅黑", size=8.5)
    document.add_paragraph().paragraph_format.space_after = Pt(0)
    return table


def add_prompt_block(document, title, text):
    table = document.add_table(rows=1, cols=1)
    table.style = "Normal Table"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(table)
    cell = table.cell(0, 0)
    set_cell_fill(cell, FIGURE_FILL)
    set_cell_margins(cell, top=90, start=100, bottom=90, end=100)
    paragraph = cell.paragraphs[0]
    paragraph.paragraph_format.first_line_indent = Pt(0)
    title_run = paragraph.add_run(title)
    set_run_font(title_run, latin="Arial", east_asia="黑体", size=10, bold=True)
    body_run = paragraph.add_run("\n" + text)
    set_run_font(body_run, size=10)
    document.add_paragraph().paragraph_format.space_after = Pt(0)
    return table


def add_figure_placeholder(document, caption, description, suggestion):
    table = document.add_table(rows=2, cols=1)
    table.style = "Normal Table"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(table)

    content_cell = table.cell(0, 0)
    set_cell_fill(content_cell, FIGURE_FILL)
    set_cell_margins(content_cell, top=100, start=100, bottom=100, end=100)
    paragraph = content_cell.paragraphs[0]
    paragraph.paragraph_format.first_line_indent = Pt(0)
    # 图示说明与下方题注必须作为一个整体出现，避免分页后只留下“配图位置”标题。
    paragraph.paragraph_format.keep_with_next = True
    lead = paragraph.add_run("【配图位置】")
    set_run_font(lead, latin="Arial", east_asia="黑体", size=10.5, bold=True)
    body = paragraph.add_run(f"\n{description}\n制作建议：{suggestion}")
    set_run_font(body, size=10.5)

    caption_cell = table.cell(1, 0)
    set_cell_margins(caption_cell, top=60, start=80, bottom=60, end=80)
    caption_paragraph = caption_cell.paragraphs[0]
    caption_paragraph.paragraph_format.first_line_indent = Pt(0)
    caption_paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = caption_paragraph.add_run(caption)
    set_run_font(run, size=10.5)
    for row in table.rows:
        row_properties = row._tr.get_or_add_trPr()
        row_properties.append(OxmlElement("w:cantSplit"))
    document.add_paragraph().paragraph_format.space_after = Pt(0)
    return table


def build_document():
    document = Document(SOURCE)
    clear_document_body(document)

    add_styled_paragraph(document, "PART02核心技能篇", style="项目")
    add_styled_paragraph(document, "项目六 AI辅助游戏交互逻辑开发", style="项目")

    add_label(document, "项目导读")
    add_styled_paragraph(
        document,
        "项目五已经完成《星跃邮差》的基础场景搭建。本项目在当前SampleScene中继续实现角色移动、跳跃、滑翔、能量收集和场景互动，使玩家能够操作角色穿越平台，并通过收集EnergyShard补充滑翔能量。",
    )
    add_styled_paragraph(
        document,
        "本项目严格使用当前工程配置。工程版本为Unity 2022.3.62f3c1，输入方案使用Input System 1.14.2。角色由PlayerInputReader、PlayerPhysicsCheck、PlayerMotor和PlayerAnimation协作完成控制；InteractionSensor负责寻找可交互对象；EnergyShard负责碰撞收集和动画反馈。本章不加入战斗、UI、信件、检查点和关卡结算等尚未实现的系统。",
    )
    add_styled_paragraph(
        document,
        "AI可以辅助解释API、整理脚本职责、检查Animator条件和定位Console错误，但每一段代码都要经过人工理解、编译和场景验证。教程中的对象名称、参数和代码关系均以当前工程为准。",
    )

    add_label(document, "学习目标")
    add_styled_paragraph(document, "知识目标", bold=True, no_indent=True)
    add_styled_paragraph(document, "1. 理解Input Action、事件回调、Rigidbody2D速度和地面检测之间的关系。", no_indent=True)
    add_styled_paragraph(document, "2. 理解移动、跳跃、下落、滑翔、收集和场景互动的状态条件。", no_indent=True)
    add_styled_paragraph(document, "3. 理解Animator参数、状态和Transition与代码状态之间的对应关系。", no_indent=True)
    add_styled_paragraph(document, "技能目标", bold=True, no_indent=True)
    add_styled_paragraph(document, "1. 能按照现有Hierarchy添加Player、InteractionSensor、EnergyShard和InteractionDemo。", no_indent=True)
    add_styled_paragraph(document, "2. 能使用C#脚本实现A、D移动，Space跳跃与滑翔，以及E键互动。", no_indent=True)
    add_styled_paragraph(document, "3. 能完成EnergyShard收集、能量恢复、Collected动画和延时销毁。", no_indent=True)
    add_styled_paragraph(document, "素养目标", bold=True, no_indent=True)
    add_styled_paragraph(document, "1. 形成先配置场景、再编写单一职责脚本、最后验证状态转换的工程习惯。", no_indent=True)
    add_styled_paragraph(document, "2. 形成不盲目复制AI代码、能够说明关键变量和分支作用的审慎意识。", no_indent=True)
    add_styled_paragraph(document, "3. 形成命名统一、注释必要、Console无未解释错误的代码规范。", no_indent=True)

    add_label(document, "课时建议")
    add_styled_paragraph(document, "本项目的教学环节、建议课时和主要内容如表6-1所示。")
    add_data_table(
        document,
        "表6-1  课时建议",
        ["教学环节", "建议课时", "主要内容"],
        [
            ["任务一", "4", "场景对象、Layer、输入资源与脚本职责"],
            ["任务二", "8", "移动、跳跃、滑翔、地面检测与角色Animator"],
            ["任务三", "4", "EnergyShard收集、场景互动与调试验证"],
            ["项目实训", "2", "独立复现核心交互并提交测试记录"],
            ["合计", "18", "配置、编码、动画、测试与汇报"],
        ],
        widths=[Inches(2.2), Inches(1.2), Inches(3.15)],
        center_columns={0, 1},
    )

    add_task(document, "任务一 搭建角色交互场景与输入系统")
    add_styled_paragraph(
        document,
        "本任务先建立代码运行所需的场景结构。对象名称、Layer、碰撞体和输入资源必须一致，否则脚本即使能够编译，也可能无法收到输入或物理回调。",
    )

    add_section_heading(document, "一", "确认工程版本和目录")
    add_step(document, 1, "打开工程", "在Unity Hub中打开XingYueYouChai工程，确认编辑器版本为2022.3.62f3c1。打开Assets/Scenes/SampleScene。")
    add_step(document, 2, "确认Input System", "打开Window→Package Manager，在已安装列表中确认Input System版本为1.14.2。当前工程已经启用该输入方案，不需要同时编写旧Input Manager代码。")
    add_step(document, 3, "检查脚本目录", "在Assets/Scripts下保留Input、Player和Interaction三个文件夹。输入读取脚本放在Input，角色运动与动画脚本放在Player，收集与场景互动脚本放在Interaction。")
    add_data_table(
        document,
        "表6-2  当前脚本职责",
        ["目录", "脚本", "主要职责"],
        [
            ["Input", "PlayerInputReader", "读取Gameplay动作并发送按下、松开和互动事件"],
            ["Player", "PlayerPhysicsCheck", "检测角色脚下是否接触Ground层"],
            ["Player", "PlayerMotor", "处理水平移动、跳跃、滑翔和能量"],
            ["Player", "PlayerAnimation", "把速度和角色状态写入Animator参数"],
            ["Interaction", "IInteractable", "规定可交互对象必须提供的接口"],
            ["Interaction", "PlayerInteractor", "记录感应范围内的对象并选择最近目标"],
            ["Interaction", "BasicInteractable", "提供可在Inspector配置的基础互动行为"],
            ["Interaction", "EnergyShard", "处理触碰收集、能量恢复和收集动画"],
        ],
        widths=[Inches(1.25), Inches(2.1), Inches(3.2)],
        center_columns={0, 1},
    )

    add_section_heading(document, "二", "建立Layer和Tag")
    add_styled_paragraph(document, "选择Edit→Project Settings→Tags and Layers，按照表6-3检查当前工程的Layer与Tag。数字编号会参与LayerMask计算，不要随意移动已有Layer。")
    add_data_table(
        document,
        "表6-3  当前Layer与Tag配置",
        ["类型", "名称", "编号或用途", "使用对象"],
        [
            ["Layer", "Ground", "8", "Grid/Platform"],
            ["Layer", "Player", "9", "Player"],
            ["Layer", "Collectable", "10", "EnergyShard"],
            ["Tag", "Collectable", "标记可收集物", "EnergyShard"],
        ],
        widths=[Inches(1.1), Inches(1.55), Inches(1.65), Inches(2.25)],
        center_columns={0, 1, 2},
    )
    add_styled_paragraph(document, "PlayerPhysicsCheck中的Ground Layers只勾选Ground。当前序列化值为256，即第8层对应的位掩码。")

    add_section_heading(document, "三", "搭建平台和玩家对象")
    add_step(document, 1, "建立平台", "在Hierarchy创建Grid，并在其下创建名为Platform的Tilemap。将Platform设置到Ground层，添加TilemapCollider2D、Rigidbody2D和CompositeCollider2D。TilemapCollider2D启用Used By Composite，Rigidbody2D设为Kinematic，CompositeCollider2D保持非Trigger。")
    add_step(document, 2, "建立Player", "创建名为Player的GameObject并设置到Player层。依次添加SpriteRenderer、Animator、Rigidbody2D、CapsuleCollider2D、PlayerInputReader、PlayerPhysicsCheck、PlayerMotor和PlayerAnimation。")
    add_step(document, 3, "配置刚体和碰撞体", "Rigidbody2D使用Dynamic，勾选Freeze Rotation Z，Interpolation设为Interpolate，Collision Detection设为Continuous。CapsuleCollider2D的Size约为(0.59, 1.49)，Offset约为(0.11, 0.78)，Is Trigger保持关闭。")
    add_step(document, 4, "配置角色动画资源", "在Player的Animator组件中指定Assets/Art/Characters/Lumi/Animations/Lumi.controller。SpriteRenderer使用Lumi角色图集中的角色Sprite。")
    add_data_table(
        document,
        "表6-4  Player对象组件检查",
        ["组件", "关键配置", "用途"],
        [
            ["Rigidbody2D", "Dynamic；Freeze Rotation Z；Interpolate；Continuous", "执行角色物理运动"],
            ["CapsuleCollider2D", "Size约0.59×1.49；非Trigger", "与平台产生实体碰撞"],
            ["PlayerInputReader", "Input Actions指定XingYueInputActions", "读取Move、Jump和Interact"],
            ["PlayerPhysicsCheck", "Offset(0.1,0.02)；Radius 0.16；Ground", "检测角色是否落地"],
            ["PlayerMotor", "按当前场景参数填写", "控制移动、跳跃、滑翔与能量"],
            ["PlayerAnimation", "无需Inspector字段", "同步Animator参数"],
        ],
        widths=[Inches(1.65), Inches(2.9), Inches(2.0)],
        center_columns={0},
    )

    add_section_heading(document, "四", "添加互动感应子对象")
    add_step(document, 1, "创建InteractionSensor", "在Player下创建空子对象并命名为InteractionSensor，Local Position保持(0,0,0)。")
    add_step(document, 2, "添加感应碰撞体", "添加CircleCollider2D并勾选Is Trigger。当前场景Radius约为1.09，Offset约为(0.09,0.28)。该范围只负责寻找互动对象，不承担角色实体碰撞。")
    add_step(document, 3, "添加PlayerInteractor", "将PlayerInteractor挂载到InteractionSensor。脚本会从父对象取得PlayerInputReader和PlayerAnimation，并确保感应碰撞体是Trigger。")
    add_figure_placeholder(
        document,
        "图6-1  当前角色交互场景层级",
        "展示SampleScene中的Main Camera、InteractionDemo、Player/InteractionSensor、Grid/Platform以及Collectable下的5个EnergyShard，并在右侧列出主要组件。",
        "使用Unity Hierarchy与Inspector截图组合；用箭头标出Player父子关系以及Ground、Player、Collectable三个Layer。",
    )

    add_section_heading(document, "五", "配置Input Action Asset")
    add_step(document, 1, "打开输入资源", "在Assets/Settings/Input中选择XingYueInputActions.inputactions，双击进入Input Actions编辑器。")
    add_step(document, 2, "建立Gameplay Action Map", "确认存在名为Gameplay的Action Map，并包含Move、Jump和Interact三个Action。")
    add_step(document, 3, "配置Move", "将Action Type设为Value，Control Type设为Axis。添加1D Axis Composite，Negative绑定A，Positive绑定D；手柄绑定Left Stick X。")
    add_step(document, 4, "配置Jump", "将Action Type设为Button，键盘绑定Space，手柄绑定Button South。跳跃和滑翔共用Jump动作，代码通过按下、松开和持续按住三个阶段区分行为。")
    add_step(document, 5, "配置Interact", "将Action Type设为Button，键盘绑定E，手柄绑定Button West。保存输入资源。")
    add_data_table(
        document,
        "表6-5  Gameplay动作配置",
        ["Action", "类型", "键盘", "手柄", "代码用途"],
        [
            ["Move", "Value / Axis", "A、D", "Left Stick X", "输出-1到1的水平值"],
            ["Jump", "Button", "Space", "Button South", "地面跳跃或空中滑翔"],
            ["Interact", "Button", "E", "Button West", "与最近的可交互对象互动"],
        ],
        widths=[Inches(1.05), Inches(1.25), Inches(1.1), Inches(1.35), Inches(1.8)],
        center_columns={0, 1, 2, 3},
    )
    add_prompt_block(
        document,
        "提示词示例：检查Input Action配置",
        "环境：Unity 2022.3.62f3c1，Input System 1.14.2。Gameplay包含Move、Jump、Interact。Move使用A/D的一维轴，Jump使用Space，Interact使用E。请检查动作类型、Control Type、事件阶段和代码读取方式是否一致，只指出与该配置直接相关的问题。",
    )

    add_task(document, "任务二 实现移动跳跃滑翔与角色动画")
    add_styled_paragraph(document, "本任务按照输入事件、地面检测、物理运动和动画反馈的顺序实现Player。输入事件先记录请求，Rigidbody2D的速度和重力统一在FixedUpdate中更新。")

    add_section_heading(document, "一", "读取Gameplay输入")
    add_styled_paragraph(document, "创建PlayerInputReader.cs并挂载到Player。脚本通过InputActionAsset查找Gameplay、Move、Jump和Interact。Move持续读取数值，Jump和Interact使用事件通知其他组件。")
    add_code_block(
        document,
        "代码6-1  PlayerInputReader的输入接口",
        r'''public event Action JumpPressed;
public event Action JumpReleased;
public event Action InteractPressed;

public float MoveInput =>
    moveAction == null ? 0f : moveAction.ReadValue<float>();

public bool JumpHeld =>
    jumpAction != null && jumpAction.IsPressed();

private void OnEnable()
{
    jumpAction.started += OnJumpStarted;
    jumpAction.canceled += OnJumpCanceled;
    interactAction.started += OnInteractStarted;
    gameplayMap.Enable();
}

private void OnDisable()
{
    jumpAction.started -= OnJumpStarted;
    jumpAction.canceled -= OnJumpCanceled;
    interactAction.started -= OnInteractStarted;
    gameplayMap.Disable();
}''',
    )
    add_styled_paragraph(document, "started表示本次按下的开始，canceled表示松开。取消订阅与订阅成对出现，可以防止对象禁用后继续响应输入。JumpHeld用于滑翔期间确认Space是否仍被按住。")

    add_section_heading(document, "二", "检测角色是否落地")
    add_styled_paragraph(document, "创建PlayerPhysicsCheck.cs并挂载到Player。每个物理步在角色脚下建立一个小圆形检测区，只检查Ground层。")
    add_code_block(
        document,
        "代码6-2  地面检测",
        r'''[SerializeField]
private Vector2 groundOffset = new Vector2(0.1f, 0.02f);

[SerializeField]
private float groundRadius = 0.16f;

[SerializeField]
private LayerMask groundLayers;

public bool IsGrounded { get; private set; }

private void FixedUpdate()
{
    Vector2 point = (Vector2)transform.position + groundOffset;
    IsGrounded = Physics2D.OverlapCircle(
        point,
        groundRadius,
        groundLayers) != null;
}''',
    )
    add_styled_paragraph(document, "在Scene窗口选中Player时，OnDrawGizmosSelected会画出检测圆。若角色站在平台上仍显示未落地，先检查Platform是否在Ground层，再调整Offset和Radius，不要先修改跳跃代码。")

    add_section_heading(document, "三", "配置PlayerMotor参数")
    add_styled_paragraph(document, "创建PlayerMotor.cs并挂载到Player。脚本字段的初始值用于新组件，场景对象还可以保存覆盖值。当前脚本中的jumpVelocity初始值为9，但SampleScene中的Player已将Jump Velocity设置为12，运行时以场景序列化值为准。")
    add_data_table(
        document,
        "表6-6  SampleScene中的PlayerMotor参数",
        ["Inspector字段", "当前值", "作用"],
        [
            ["Move Speed", "5", "水平移动速度"],
            ["Jump Velocity", "12", "起跳时写入的垂直速度"],
            ["Normal Gravity Scale", "3", "普通跳跃和下落重力"],
            ["Glide Gravity Scale", "0.65", "滑翔时减小重力"],
            ["Maximum Glide Fall Speed", "2", "滑翔最大下落速度"],
            ["Maximum Glide Energy", "100", "滑翔能量上限"],
            ["Glide Energy Per Second", "25", "每秒滑翔消耗"],
            ["Grounded Recharge Per Second", "35", "落地后每秒恢复"],
        ],
        widths=[Inches(2.45), Inches(1.25), Inches(2.85)],
        center_columns={0, 1},
    )

    add_section_heading(document, "四", "实现水平移动和朝向")
    add_styled_paragraph(document, "FixedUpdate首先读取MoveInput，将输入值乘以moveSpeed后写入Rigidbody2D的x速度，同时保留原来的y速度。输入为负时翻转Transform的x缩放，输入为正时恢复正向。")
    add_code_block(
        document,
        "代码6-3  水平移动与角色朝向",
        r'''private void MoveHorizontally(float inputValue)
{
    body.velocity = new Vector2(
        inputValue * moveSpeed,
        body.velocity.y);

    if (Mathf.Abs(inputValue) <= 0.01f)
    {
        return;
    }

    Vector3 scale = transform.localScale;
    scale.x = Mathf.Abs(scale.x)
        * (inputValue < 0f ? -1f : 1f);
    transform.localScale = scale;
}''',
    )
    add_styled_paragraph(document, "运行测试时，A应向左移动，D应向右移动。松开按键后水平速度归零；左右切换时只改变角色朝向，不改变y速度。")

    add_section_heading(document, "五", "实现跳跃与滑翔输入规则")
    add_styled_paragraph(document, "Space同时承担跳跃和滑翔，但两者不能由同一次持续按住自动串联。当前规则如下。")
    add_data_table(
        document,
        "表6-7  Space输入状态规则",
        ["角色状态", "玩家操作", "结果"],
        [
            ["地面", "按下Space", "只执行跳跃，并等待本次Space松开"],
            ["起跳后仍长按", "不松开Space", "保持普通跳跃，不进入滑翔"],
            ["跳跃进入空中", "松开后再次按住Space", "能量大于0时进入滑翔"],
            ["从平台直接落下", "在空中按住Space", "能量大于0时进入滑翔"],
            ["滑翔中", "松开Space", "立即退出滑翔"],
            ["滑翔中", "能量耗尽或落地", "退出滑翔"],
        ],
        widths=[Inches(1.65), Inches(2.25), Inches(2.65)],
        center_columns={0},
    )
    add_code_block(
        document,
        "代码6-4  区分地面跳跃与空中滑翔",
        r'''private bool jumpRequested;
private bool waitingForJumpRelease;
private bool glideRequested;

private void FixedUpdate()
{
    bool grounded = physicsCheck.IsGrounded;
    MoveHorizontally(input.MoveInput);

    if (jumpRequested)
    {
        if (grounded)
        {
            StartJump();
            grounded = false;
        }
        else
        {
            TryStartGlide();
        }
    }

    jumpRequested = false;

    if (grounded)
        UpdateGroundedState();
    else
        UpdateAirborneState();
}''',
    )
    add_code_block(
        document,
        "代码6-5  跳跃后的松开限制",
        r'''private void StartJump()
{
    body.velocity = new Vector2(body.velocity.x, jumpVelocity);

    // 起跳使用的按键不能同时触发滑翔。
    waitingForJumpRelease = input.JumpHeld;
    glideRequested = false;
}

private void ReleaseJump()
{
    waitingForJumpRelease = false;
    glideRequested = false;
    SetGliding(false);
}

private void TryStartGlide()
{
    bool hasEnergy = currentGlideEnergy > 0f;

    if (!waitingForJumpRelease && hasEnergy)
    {
        glideRequested = true;
    }
}''',
    )
    add_styled_paragraph(document, "jumpRequested只在收到新的JumpPressed事件时为true。持续长按Space不会重复产生started事件，因此不会从跳跃自动进入滑翔。走出平台时没有等待松开的标记，空中第一次按下Space即可提出滑翔请求。")

    add_section_heading(document, "六", "更新滑翔物理和能量")
    add_code_block(
        document,
        "代码6-6  滑翔状态更新",
        r'''private void UpdateAirborneState()
{
    bool hasEnergy = currentGlideEnergy > 0f;
    bool canGlide = glideRequested
        && input.JumpHeld
        && hasEnergy;

    if (!canGlide)
    {
        SetGliding(false);
        return;
    }

    SetGliding(true);
    ConsumeEnergy(glideEnergyPerSecond * Time.fixedDeltaTime);

    if (body.velocity.y < -maximumGlideFallSpeed)
    {
        body.velocity = new Vector2(
            body.velocity.x,
            -maximumGlideFallSpeed);
    }

    if (currentGlideEnergy <= 0f)
    {
        glideRequested = false;
        SetGliding(false);
    }
}''',
    )
    add_styled_paragraph(document, "SetGliding根据状态切换gravityScale，并通过GlideStateChanged事件通知其他系统。所有能量变化最终进入SetEnergy，使用Mathf.Clamp把数值限制在0到maximumGlideEnergy之间。角色落地时停止滑翔并以每秒35点恢复能量。")

    add_section_heading(document, "七", "配置角色Animator")
    add_styled_paragraph(document, "打开Lumi.controller。Base Layer包含Idle、Move、Jump、Fall、Glide和Interact六个状态。Idle为默认状态。不要建立Any State到Jump、Fall或Glide的连线；这些状态必须由角色运动条件进入。Any State只连接Interact。")
    add_data_table(
        document,
        "表6-8  Lumi Animator参数",
        ["参数", "类型", "代码写入值", "用途"],
        [
            ["VelocityX", "Float", "abs(body.velocity.x)", "区分Idle与Move"],
            ["VelocityY", "Float", "body.velocity.y", "区分Jump与Fall"],
            ["IsGrounded", "Bool", "physicsCheck.IsGrounded", "判断地面与空中"],
            ["IsGliding", "Bool", "motor.IsGliding", "进入或退出Glide"],
            ["Interact", "Trigger", "PlayInteraction触发", "播放Interact"],
        ],
        widths=[Inches(1.35), Inches(1.0), Inches(2.35), Inches(1.85)],
        center_columns={0, 1},
    )
    add_data_table(
        document,
        "表6-9  角色Animator主要连线",
        ["起点", "终点", "条件"],
        [
            ["Idle", "Move", "IsGrounded=true；VelocityX>0.05"],
            ["Move", "Idle", "IsGrounded=true；VelocityX<0.05"],
            ["Idle或Move", "Jump", "IsGrounded=false；VelocityY>0.05"],
            ["Idle或Move", "Fall", "IsGrounded=false；VelocityY<0.05"],
            ["Jump", "Fall", "IsGrounded=false；IsGliding=false；VelocityY<0.05"],
            ["Jump或Fall", "Glide", "IsGrounded=false；IsGliding=true"],
            ["Glide", "Fall", "IsGrounded=false；IsGliding=false"],
            ["Fall或Glide", "Idle", "IsGrounded=true"],
            ["Any State", "Interact", "Interact Trigger"],
        ],
        widths=[Inches(1.45), Inches(1.45), Inches(3.65)],
        center_columns={0, 1},
    )
    add_styled_paragraph(document, "当前状态机没有Jump→Idle，因为正常跳跃会先由Jump进入Fall，再由Fall进入Idle；也没有Fall→Move。角色落地后先进入Idle，如果仍有水平速度，再通过Idle→Move切换。Glide→Idle保留，因为滑翔可以直接接触地面。")
    add_code_block(
        document,
        "代码6-7  PlayerAnimation同步Animator参数",
        r'''private void Update()
{
    animator.SetFloat(
        VelocityX,
        Mathf.Abs(body.velocity.x));

    animator.SetFloat(VelocityY, body.velocity.y);
    animator.SetBool(IsGrounded, physicsCheck.IsGrounded);
    animator.SetBool(IsGliding, motor.IsGliding);
}

public void PlayInteraction()
{
    animator.SetTrigger(Interact);
}''',
    )
    add_figure_placeholder(
        document,
        "图6-2  角色输入物理与动画的数据流",
        "从XingYueInputActions开始，依次连接PlayerInputReader、PlayerPhysicsCheck、PlayerMotor、Rigidbody2D和PlayerAnimation，并标出VelocityX、VelocityY、IsGrounded、IsGliding参数。",
        "绘制职责流程图；按输入、物理、状态、动画四层排列，突出Space按下、松开和持续按住三个阶段。",
    )

    add_task(document, "任务三 实现能量收集与场景互动")
    add_styled_paragraph(document, "本任务完成两种交互。EnergyShard使用碰撞触发自动收集；InteractionDemo进入感应范围后，需要玩家按E主动互动。两种行为分别使用独立脚本，避免把所有逻辑集中在PlayerMotor中。")

    add_section_heading(document, "一", "添加EnergyShard游戏对象")
    add_step(document, 1, "创建收集物父对象", "在Hierarchy创建空对象Collectable，用于整理场景中的全部可收集物。")
    add_step(document, 2, "创建EnergyShard", "在Collectable下创建EnergyShard，设置Tag为Collectable、Layer为Collectable，Scale设为(0.25,0.25,0.25)。SpriteRenderer使用PRP_EnergyShard_SpriteSheet中的Idle Sprite。")
    add_step(document, 3, "配置物理组件", "添加Rigidbody2D并设为Kinematic；添加PolygonCollider2D和CompositeCollider2D。两个Collider都勾选Is Trigger，PolygonCollider2D启用Used By Composite。")
    add_step(document, 4, "配置Animator", "指定EnergyShard.controller。创建Idle和Collected两个状态，Idle为默认状态；添加Trigger参数Collect，建立Idle→Collected，条件为Collect，关闭Has Exit Time并把Transition Duration设为0。Collected动画关闭Loop Time。")
    add_step(document, 5, "挂载EnergyShard脚本", "Energy Amount设为25，Collected Animation Duration设为0.5。需要多个晶体时复制对象并调整位置；当前SampleScene中共有5个EnergyShard。")
    add_data_table(
        document,
        "表6-10  EnergyShard组件配置",
        ["组件", "关键配置", "作用"],
        [
            ["SpriteRenderer", "EnergyShard Sprite；Scale 0.25", "显示晶体"],
            ["Animator", "EnergyShard.controller", "播放Idle和Collected"],
            ["Rigidbody2D", "Kinematic", "参与2D触发回调"],
            ["PolygonCollider2D", "Trigger；Used By Composite", "生成晶体轮廓"],
            ["CompositeCollider2D", "Trigger", "提供最终触发范围"],
            ["EnergyShard", "Energy 25；Duration 0.5", "恢复能量并处理销毁"],
        ],
        widths=[Inches(1.75), Inches(2.6), Inches(2.2)],
        center_columns={0},
    )

    add_section_heading(document, "二", "开放能量恢复接口")
    add_styled_paragraph(document, "EnergyShard不能直接修改PlayerMotor的私有字段，因此PlayerMotor提供RestoreGlideEnergy方法。方法拒绝非正数，并继续通过SetEnergy执行范围限制和事件通知。")
    add_code_block(
        document,
        "代码6-8  恢复滑翔能量",
        r'''public void RestoreGlideEnergy(float amount)
{
    if (amount <= 0f)
    {
        return;
    }

    SetEnergy(currentGlideEnergy + amount);
}

private void SetEnergy(float value)
{
    float clamped = Mathf.Clamp(
        value,
        0f,
        maximumGlideEnergy);

    if (Mathf.Approximately(clamped, currentGlideEnergy))
    {
        return;
    }

    currentGlideEnergy = clamped;
    GlideEnergyChanged?.Invoke(
        currentGlideEnergy,
        maximumGlideEnergy);
}''',
    )

    add_section_heading(document, "三", "实现EnergyShard收集流程")
    add_styled_paragraph(document, "EnergyShard在OnTriggerEnter2D中向碰撞体的父级查找PlayerMotor。找到玩家后只执行一次Collect：恢复能量、关闭全部Collider、触发Collected动画，并在0.5秒后销毁原物体。")
    add_code_block(
        document,
        "代码6-9  EnergyShard的关键收集逻辑",
        r'''private void OnTriggerEnter2D(Collider2D other)
{
    if (hasBeenCollected)
    {
        return;
    }

    PlayerMotor player =
        other.GetComponentInParent<PlayerMotor>();

    if (player == null)
    {
        return;
    }

    Collect(player);
}

private void Collect(PlayerMotor player)
{
    hasBeenCollected = true;
    player.RestoreGlideEnergy(energyAmount);

    Collider2D[] colliders = GetComponents<Collider2D>();
    foreach (Collider2D itemCollider in colliders)
    {
        itemCollider.enabled = false;
    }

    animator.SetTrigger(CollectTrigger);
    Destroy(gameObject, collectedAnimationDuration);
}''',
    )
    add_styled_paragraph(document, "先把hasBeenCollected设为true，再关闭碰撞体，可以同时防止同一物品在动画播放期间被重复结算。延时销毁使Collected动画能够在原物体上完整播放。")

    add_section_heading(document, "四", "建立通用场景互动")
    add_styled_paragraph(document, "自动收集和按键互动的规则不同。可交互对象实现IInteractable，PlayerInteractor只负责寻找目标并调用接口，因此以后可以在不修改PlayerMotor的情况下添加机关、对话点或投递点。")
    add_code_block(
        document,
        "代码6-10  IInteractable接口",
        r'''public interface IInteractable
{
    bool CanInteract { get; }

    void Interact(PlayerInteractor interactor);
}''',
    )
    add_step(document, 1, "创建InteractionDemo", "在场景根节点创建InteractionDemo，位置约为(-2.8,0.8,0)。添加BoxCollider2D，Size设为(0.8,1.2)，勾选Is Trigger。")
    add_step(document, 2, "添加BasicInteractable", "将BasicInteractable挂载到InteractionDemo。One Shot关闭时可以重复互动；打开后只允许成功一次。On Interact是UnityEvent，可在Inspector中添加需要执行的方法。")
    add_step(document, 3, "测试感应范围", "运行场景，把Player移动到InteractionDemo附近。InteractionSensor进入其Trigger后，PlayerInteractor把目标加入nearbyTargets；离开范围时移除。")
    add_step(document, 4, "按E互动", "按E触发InteractPressed。PlayerInteractor遍历有效目标，计算平方距离并选择最近对象，调用Interact后再通过PlayerAnimation播放Interact动画。")
    add_code_block(
        document,
        "代码6-11  选择最近的可交互对象",
        r'''private void InteractWithNearest()
{
    IInteractable nearest = null;
    float nearestDistance = float.PositiveInfinity;

    for (int i = nearbyTargets.Count - 1; i >= 0; i--)
    {
        IInteractable target = nearbyTargets[i];

        if (!(target is MonoBehaviour behaviour)
            || behaviour == null)
        {
            nearbyTargets.RemoveAt(i);
            continue;
        }

        if (!target.CanInteract)
        {
            continue;
        }

        float distance =
            (behaviour.transform.position
            - transform.position).sqrMagnitude;

        if (distance < nearestDistance)
        {
            nearestDistance = distance;
            nearest = target;
        }
    }

    if (nearest == null) return;

    nearest.Interact(this);
    playerAnimation?.PlayInteraction();
}''',
    )

    add_section_heading(document, "五", "按照验收路径测试")
    add_data_table(
        document,
        "表6-11  核心交互测试用例",
        ["编号", "操作", "预期结果"],
        [
            ["1", "按A或D", "分别向左或向右移动，角色朝向正确"],
            ["2", "地面按住Space不松开", "角色跳起，但不会自动进入Glide"],
            ["3", "跳起后松开Space，再在空中按住", "进入Glide并持续消耗能量"],
            ["4", "直接走出平台后按住Space", "只要有能量即可进入Glide"],
            ["5", "滑翔时松开Space", "立即退出Glide并恢复普通重力"],
            ["6", "滑翔能量耗尽", "退出Glide，能量保持0"],
            ["7", "滑翔接触地面", "进入Idle，停止滑翔并开始恢复能量"],
            ["8", "能量未满时触碰EnergyShard", "增加25点但不超过100，播放Collected后消失"],
            ["9", "Collected播放期间再次接触", "不重复增加能量"],
            ["10", "进入InteractionDemo范围后按E", "调用最近目标并播放Interact"],
            ["11", "离开互动范围后按E", "不触发InteractionDemo"],
        ],
        widths=[Inches(0.65), Inches(2.7), Inches(3.2)],
        center_columns={0},
    )
    add_styled_paragraph(document, "每次修改后先等待Unity完成编译，再检查Console。验收版本应没有脚本编译错误、Missing Script和损坏的Prefab引用。若出现多个错误，先处理最早出现且可以稳定复现的错误。")
    add_prompt_block(
        document,
        "提示词示例：检查滑翔误触发",
        "环境：Unity 2022.3.62f3c1，Jump由Space驱动。规则：地面按下只跳跃；必须松开后在空中再次按住才滑翔；走出平台后空中第一次按住可以滑翔。请根据PlayerInputReader和PlayerMotor现有代码定位为什么长按起跳会自动滑翔，只给出最小修改，并列出上述三条回归路径。",
    )
    add_figure_placeholder(
        document,
        "图6-3  收集与按键互动的两条流程",
        "左侧绘制Player碰到EnergyShard后恢复能量、禁用Collider、播放Collected和延时销毁；右侧绘制InteractionSensor记录目标、按E选择最近目标、调用IInteractable和播放Interact。",
        "使用并列流程图；自动触发与主动按键使用不同箭头样式，并标出防重复位置。",
    )

    add_task(document, "【项目实训】")
    add_task(document, "AI辅助角色基础交互功能搭建")
    add_styled_paragraph(document, "以当前SampleScene为目标，从空场景或工程副本中独立复现移动、跳跃、滑翔、能量收集和E键互动。实训只覆盖本章已经实现的系统，不增加战斗、UI或关卡结算。")
    add_data_table(
        document,
        "表6-12  项目实训任务书",
        ["任务模块", "主要任务", "必备成果"],
        [
            ["场景配置", "建立Platform、Player、InteractionSensor和Collectable", "Hierarchy与Inspector记录"],
            ["输入与运动", "配置Gameplay并实现移动、跳跃和滑翔", "4个角色脚本"],
            ["角色动画", "配置6个状态、5个参数和转换条件", "Lumi.controller截图"],
            ["能量收集", "制作EnergyShard并验证防重复", "收集脚本与动画配置"],
            ["场景互动", "实现接口、感应范围和最近目标互动", "3个Interaction脚本"],
            ["AI协作", "完成一次小范围审查并人工验证", "提示词、差异与测试结论"],
        ],
        widths=[Inches(1.55), Inches(3.05), Inches(1.95)],
        center_columns={0},
    )
    for number, text in enumerate(
        [
            "检查Unity版本、Input System版本、Layer和Tag。",
            "搭建Grid/Platform与Player，并完成刚体和碰撞体配置。",
            "建立XingYueInputActions，完成A、D、Space和E绑定。",
            "依次实现PlayerInputReader、PlayerPhysicsCheck、PlayerMotor和PlayerAnimation。",
            "整理Lumi Animator状态和连线，确认Any State只进入Interact。",
            "制作EnergyShard收集物和InteractionDemo互动对象。",
            "执行表6-11全部测试，并保存Console和关键Inspector证据。",
        ],
        start=1,
    ):
        add_styled_paragraph(document, f"步骤{number}. {text}", no_indent=True)

    add_data_table(
        document,
        "表6-13  项目实训提交材料清单",
        ["材料", "最低要求", "自检"],
        [
            ["Unity工程", "核心交互可运行，Console无未解释错误", "□"],
            ["场景配置", "对象、Layer、Tag、Collider和Animator完整", "□"],
            ["脚本", "职责清楚，命名与教程一致", "□"],
            ["Animator", "参数和连线符合表6-8、表6-9", "□"],
            ["测试记录", "表6-11每条路径均有实际结果", "□"],
            ["AI协作记录", "说明输入、输出、人工修改和验证", "□"],
        ],
        widths=[Inches(1.6), Inches(4.2), Inches(0.75)],
        center_columns={0, 2},
    )
    add_data_table(
        document,
        "表6-14  项目实训评价建议",
        ["评价维度", "权重", "优秀表现"],
        [
            ["功能正确性", "35%", "移动、跳跃、滑翔、收集和互动均符合规则"],
            ["场景与Animator配置", "20%", "组件、参数和状态转换完整且无冗余"],
            ["代码结构", "20%", "职责清楚，关键状态命名准确，注释适量"],
            ["调试与测试", "15%", "问题可复现，边界和回归证据充分"],
            ["AI协作质量", "10%", "请求范围明确，能够解释并验证建议"],
        ],
        widths=[Inches(1.75), Inches(1.0), Inches(3.8)],
        center_columns={0, 1},
    )

    add_label(document, "课后思考")
    questions = [
        "为什么输入事件先记录请求，再在FixedUpdate中修改Rigidbody2D？",
        "为什么起跳使用的Space必须先松开，才能在空中再次触发滑翔？",
        "为什么从平台落下时不需要先经历一次跳跃，也可以滑翔？",
        "为什么Jump不直接连接Idle，而Glide仍保留到Idle的连线？",
        "EnergyShard为什么既使用hasBeenCollected，又在收集后关闭Collider？",
        "PlayerInteractor为什么选择最近目标，而不是发现第一个对象就立即互动？",
        "脚本初始值与场景Inspector覆盖值不同时，运行时使用哪一个？",
        "AI生成代码能够编译，为什么仍不能证明输入时序和Animator转换正确？",
    ]
    for index, question in enumerate(questions, start=1):
        add_styled_paragraph(document, f"{index}. {question}", no_indent=True)

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    document.save(OUTPUT)
    print(OUTPUT)


if __name__ == "__main__":
    build_document()
