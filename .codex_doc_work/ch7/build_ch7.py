from __future__ import annotations

import copy
import hashlib
import shutil
from pathlib import Path

from docx import Document
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT, WD_ROW_HEIGHT_RULE
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor


SOURCE = Path(r"E:\写教材\项目七_游戏角色控制与智能行为设计.docx")
OUTPUT = Path(r"E:\unitywork\XingYueYouChai\教材输出\项目七_游戏角色控制与智能行为设计_工程配置版.docx")
EXPECTED_SHA256 = "927cf9ff50f42520ce0d5d885595cf065308e77dd94a42042e86130f41185076"


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def set_run_font(run, east_asia="宋体", western="Times New Roman", size=10.5, bold=None):
    run.font.name = western
    run._element.get_or_add_rPr().rFonts.set(qn("w:eastAsia"), east_asia)
    run._element.get_or_add_rPr().rFonts.set(qn("w:ascii"), western)
    run._element.get_or_add_rPr().rFonts.set(qn("w:hAnsi"), western)
    run.font.size = Pt(size)
    if bold is not None:
        run.bold = bold


def set_repeat_table_header(row):
    tr_pr = row._tr.get_or_add_trPr()
    tbl_header = OxmlElement("w:tblHeader")
    tbl_header.set(qn("w:val"), "true")
    tr_pr.append(tbl_header)


def prevent_row_split(row):
    tr_pr = row._tr.get_or_add_trPr()
    cant_split = OxmlElement("w:cantSplit")
    tr_pr.append(cant_split)


def set_cell_shading(cell, fill):
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = tc_pr.find(qn("w:shd"))
    if shd is None:
        shd = OxmlElement("w:shd")
        tc_pr.append(shd)
    shd.set(qn("w:fill"), fill)


def set_cell_margins(cell, top=70, start=90, bottom=70, end=90):
    tc_pr = cell._tc.get_or_add_tcPr()
    tc_mar = tc_pr.first_child_found_in("w:tcMar")
    if tc_mar is None:
        tc_mar = OxmlElement("w:tcMar")
        tc_pr.append(tc_mar)
    for margin, value in (("top", top), ("start", start), ("bottom", bottom), ("end", end)):
        node = tc_mar.find(qn(f"w:{margin}"))
        if node is None:
            node = OxmlElement(f"w:{margin}")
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
        r = p.add_run(text)
        set_run_font(r)
    return p


def add_label(doc, text):
    p = doc.add_paragraph(style="Normal")
    p.paragraph_format.first_line_indent = Cm(0)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(text)
    set_run_font(r, bold=True)
    return p


def add_task(doc, text):
    p = doc.add_paragraph(style="任务")
    p.paragraph_format.keep_with_next = True
    r = p.add_run(text)
    set_run_font(r, east_asia="微软雅黑", western="Arial", size=15)
    return p


def add_subheading(doc, text):
    p = doc.add_paragraph(style="三级一、")
    p.paragraph_format.keep_with_next = True
    r = p.add_run(text)
    set_run_font(r, bold=True, size=12)
    return p


def add_step(doc, number, text):
    p = doc.add_paragraph(style="Normal")
    p.paragraph_format.first_line_indent = Cm(0)
    p.paragraph_format.keep_together = True
    lead = f"步骤{number}  "
    r1 = p.add_run(lead)
    set_run_font(r1, bold=True)
    r2 = p.add_run(text)
    set_run_font(r2)
    return p


def add_caption(doc, text):
    p = doc.add_paragraph(style="图样式")
    p.paragraph_format.keep_with_next = True
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run(text)
    set_run_font(r)
    return p


def add_table(doc, caption, headers, rows, widths=None):
    add_caption(doc, caption)
    table = doc.add_table(rows=1, cols=len(headers))
    table.style = "Normal Table"
    table.alignment = 1
    set_table_layout_fixed(table)
    set_table_borders(table)
    hdr = table.rows[0]
    set_repeat_table_header(hdr)
    prevent_row_split(hdr)
    for index, value in enumerate(headers):
        cell = hdr.cells[index]
        if widths:
            cell.width = Cm(widths[index])
        set_cell_shading(cell, "D9EAF7")
        set_cell_margins(cell)
        cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.first_line_indent = Cm(0)
        r = p.add_run(str(value))
        set_run_font(r, bold=True, size=10)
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
            r = p.add_run(str(value))
            set_run_font(r, size=9.5)
    doc.add_paragraph(style="Normal").paragraph_format.space_after = Pt(0)
    return table


def add_code(doc, caption, code):
    add_caption(doc, caption)
    table = doc.add_table(rows=1, cols=1)
    table.style = "Normal Table"
    table.alignment = 1
    prevent_row_split(table.rows[0])
    set_table_borders(table, color="B7B7B7", size="5")
    cell = table.cell(0, 0)
    set_cell_shading(cell, "F2F2F2")
    set_cell_margins(cell, top=120, start=130, bottom=120, end=130)
    p = cell.paragraphs[0]
    p.paragraph_format.first_line_indent = Cm(0)
    p.paragraph_format.line_spacing = 1.0
    p.paragraph_format.keep_together = True
    r = p.add_run(code.strip("\n"))
    set_run_font(r, east_asia="等线", western="Consolas", size=8.4)
    doc.add_paragraph(style="Normal").paragraph_format.space_after = Pt(0)
    return table


def add_figure_placeholder(doc, caption, description, advice):
    table = doc.add_table(rows=2, cols=1)
    table.style = "Normal Table"
    table.alignment = 1
    set_table_borders(table, color="B7B7B7", size="5")
    top = table.cell(0, 0)
    set_cell_shading(top, "F2F2F2")
    set_cell_margins(top, top=110, start=130, bottom=110, end=130)
    p = top.paragraphs[0]
    p.paragraph_format.first_line_indent = Cm(0)
    r1 = p.add_run("【配图位置】\n")
    set_run_font(r1, bold=True)
    r2 = p.add_run(description + "\n制作建议：" + advice)
    set_run_font(r2)
    cap = table.cell(1, 0)
    set_cell_margins(cap, top=70, start=90, bottom=70, end=90)
    p2 = cap.paragraphs[0]
    p2.paragraph_format.first_line_indent = Cm(0)
    p2.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r3 = p2.add_run(caption)
    set_run_font(r3)
    doc.add_paragraph(style="Normal").paragraph_format.space_after = Pt(0)
    return table


def add_bullets(doc, items):
    for item in items:
        add_body(doc, "• " + item, no_indent=True)


if sha256(SOURCE) != EXPECTED_SHA256:
    raise RuntimeError("原第七章文档已发生变化，请重新提取模板。")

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
set_run_font(p.add_run("项目七 游戏角色控制与智能行为设计"), east_asia="微软雅黑", size=16, bold=True)

add_label(doc, "【项目导读】")
add_body(doc, "项目六已经完成《星跃邮差》的移动、跳跃、滑翔、能量收集和E键互动。本项目继续使用当前SampleScene，在不改动角色基础控制规则的前提下，为关卡补充能够追踪玩家的机械鸟、按时间循环的机关、具有方向性的吹风装置、可对话的向导、随机游走的背景居民和一次性邮箱投递。")
add_body(doc, "本章严格依据当前工程配置编写。Automaton Bird使用Patrol、Alert、Chase、Attack四种状态；Spike与vent通过协程控制危险窗口；Fan目前只表现叶片启停动画；BlowMachine用弱风和强风两种状态改变风区与速度；Guide和Mailbox实现IInteractable接口；三个Citizen共用CitizenWanderController。")
add_body(doc, "当前工程已经完成攻击或陷阱碰撞体的启用时机，但玩家受伤、生命值、无敌帧和失败流程尚未制作。因此本章只验证伤害检测区域是否在正确时段开启，不把“碰到后扣血”写成已完成结果。")
add_body(doc, "AI可以帮助整理状态表、检查Animator连线和生成边界测试，但对象层级、序列化参数、动画名称和运行结果必须以Unity工程为准。涉及动画片段时，本章只配置状态与转换，不改写已经完成的Sprite帧和关键帧。")

add_label(doc, "【学习目标】")
add_body(doc, "知识目标", bold_lead="知识目标", no_indent=True)
add_body(doc, "1. 理解有限状态机、感知范围、丢失目标计时、攻击锁定位置与冷却时间之间的关系。", no_indent=True)
add_body(doc, "2. 理解协程、Animator状态和Collider启用时机如何共同组成周期机关。", no_indent=True)
add_body(doc, "3. 理解IInteractable、PlayerInteractor、PlayerMotor与Animator之间的交互协作。", no_indent=True)
add_body(doc, "技能目标", bold_lead="技能目标", no_indent=True)
add_body(doc, "1. 能从空对象开始配置Automaton Bird，并完成巡逻、警觉、追逐、攻击和返回巡逻。", no_indent=True)
add_body(doc, "2. 能配置Spike、vent、Fan和BlowMachine，完成危险窗口与方向风力测试。", no_indent=True)
add_body(doc, "3. 能实现Guide对话、Citizen随机游走和Mailbox一次性投递。", no_indent=True)
add_body(doc, "素养目标", bold_lead="素养目标", no_indent=True)
add_body(doc, "1. 形成先画状态表、再连Animator、最后按边界路径验证的开发习惯。", no_indent=True)
add_body(doc, "2. 形成区分视觉表现、检测区域和最终结算接口的系统意识。", no_indent=True)
add_body(doc, "3. 形成不重复造轮子、优先复用接口与共享组件的代码维护意识。", no_indent=True)

add_label(doc, "【课时建议】")
add_body(doc, "本项目的教学环节、建议课时和主要内容如表7-1所示。")
add_table(doc, "表7-1  课时建议", ["教学环节", "建议课时", "主要内容"], [
    ["任务一", "7", "Automaton Bird状态机、感知、攻击与Animator"],
    ["任务二", "7", "Spike、vent、Fan与BlowMachine环境机制"],
    ["任务三", "6", "Guide、Citizens、Mailbox与通用交互"],
    ["项目实训", "4", "独立复现、边界测试与成果整理"],
    ["合计", "24", "场景配置、编码、动画连线、测试与复盘"],
], widths=[4.0, 3.0, 9.6])

# 任务一
add_task(doc, "任务一 实现Automaton Bird基础敌人AI")
add_body(doc, "Automaton Bird是当前关卡中的飞行危险对象。它不使用NavMesh，而是围绕出生点进行水平巡逻；发现玩家后先停下警觉，再追向玩家；接近后锁定玩家当时的位置并直线突进。玩家离开警觉范围后，机械鸟会在倒计时结束时回到原巡逻逻辑。")

add_subheading(doc, "一、搭建机械鸟对象与物理组件")
add_step(doc, 1, "在Hierarchy中创建空对象Enemy，再在其下创建Automaton Bird。将对象放到Enemy层，Transform Scale设为(0.8,0.8,0.8)。当前SampleScene中的起始位置约为(34.87,7.97,0)。")
add_step(doc, 2, "添加SpriteRenderer并指定机械鸟图集中的Patrol第一帧。当前SpriteRenderer位于独立于Platform的前景排序层，Sorting Order为0；Platform位于较后的排序层，因此机械鸟经过平台区域时仍显示在平台前方。")
add_step(doc, 3, "添加Rigidbody2D，将Body Type设为Kinematic，Gravity Scale设为0，Interpolation设为Interpolate，Collision Detection设为Continuous，并冻结Z轴旋转。机械鸟通过MovePosition飞行，不受重力影响。")
add_step(doc, 4, "添加CircleCollider2D作为机械鸟本体碰撞范围。飞行单位与同为Kinematic的平台不会形成普通动态刚体的阻挡效果，因此可以按预定飞行路线穿过平台；显示前后关系由Sorting Layer决定，而不是由Collider决定。")
add_step(doc, 5, "在机械鸟下创建AttackArea子对象，添加Collider2D并勾选Is Trigger。初始取消Enabled，将该Collider拖入AutomatonBirdController的Attack Collider字段。攻击脚本只在最后攻击帧附近短暂开启它。")
add_step(doc, 6, "给根对象添加Animator，指定Assets/Art/Characters/NPCs/Automaton Bird/Animations/Automaton Bird.controller，再挂载AutomatonBirdController.cs。注意不要选择目录中同名但未配置状态的AutomatonBird.controller。")
add_table(doc, "表7-2  Automaton Bird当前组件与关键配置", ["组件", "关键配置", "作用"], [
    ["SpriteRenderer", "前景排序层；Order 0", "保证飞行时显示在Platform前"],
    ["Rigidbody2D", "Kinematic；Gravity 0；Interpolate", "使用MovePosition执行飞行"],
    ["CircleCollider2D", "非Trigger", "表示机械鸟本体范围"],
    ["Animator", "Automaton Bird.controller", "播放Patrol、Alert、Chase、Attack"],
    ["AutomatonBirdController", "Player Layer=Player", "处理感知、移动与状态"],
    ["AttackArea", "Trigger；初始禁用", "只在攻击末尾形成判定窗口"],
], widths=[3.6, 6.0, 7.0])
add_figure_placeholder(doc, "图7-1  Automaton Bird对象层级与检测范围", "展示Enemy/Automaton Bird/AttackArea层级；在Scene视图中同时显示青色巡逻线、黄色警觉圆和红色攻击圆。", "使用当前SampleScene截图，在Inspector中同时露出Rigidbody2D、AutomatonBirdController和Attack Collider引用。")

add_subheading(doc, "二、规划四种状态与优先级")
add_body(doc, "脚本中的BirdState枚举顺序与Animator整数参数State一一对应：Patrol为0，Alert为1，Chase为2，Attack为3。状态编号必须稳定，否则代码写入的整数会播放错误动画。")
add_table(doc, "表7-3  机械鸟有限状态机", ["状态", "持续行为", "主要进入条件", "主要退出条件"], [
    ["Patrol（0）", "在出生点左右端点间往返", "游戏开始；丢失玩家超时", "警觉范围发现Player"],
    ["Alert（1）", "停止移动并记录玩家位置", "Patrol发现玩家", "0.75秒后进入Chase"],
    ["Chase（2）", "以更快速度追向最后位置", "Alert结束；Attack结束", "进入攻击范围；丢失超时"],
    ["Attack（3）", "直线冲向锁定位置", "冷却结束且Player进入攻击半径", "位移与判定窗口均完成"],
], widths=[3.3, 4.5, 4.6, 4.2])
add_code(doc, "代码7-1  机械鸟状态定义与统一更新入口", r'''
private enum BirdState
{
    Patrol,
    Alert,
    Chase,
    Attack
}

private void FixedUpdate()
{
    if (attackCooldownTimer > 0f)
        attackCooldownTimer -= Time.fixedDeltaTime;

    switch (currentState)
    {
        case BirdState.Patrol: UpdatePatrol(); break;
        case BirdState.Alert:  UpdateAlert();  break;
        case BirdState.Chase:  UpdateChase();  break;
        case BirdState.Attack: UpdateAttack(); break;
    }
}
''')
add_body(doc, "状态切换统一通过ChangeState完成。该方法把stateTimer清零，并把枚举值写入Animator的State参数。这样移动逻辑只决定“当前是什么状态”，动画状态机只决定“这个状态播放哪个Clip”。")

add_subheading(doc, "三、实现巡逻、警觉和追逐")
add_body(doc, "Awake以出生点为中心，把patrolDistance平均分到左右两侧。当前场景Patrol Distance为6，Patrol Speed覆盖值为2.5，因此机械鸟在相距6个世界单位的两个端点间往返。")
add_code(doc, "代码7-2  建立巡逻端点并在端点间切换", r'''
Vector2 startPosition = transform.position;
float halfDistance = patrolDistance * 0.5f;
patrolLeftPoint = startPosition + Vector2.left * halfDistance;
patrolRightPoint = startPosition + Vector2.right * halfDistance;
patrolTarget = patrolRightPoint;

private void UpdatePatrol()
{
    MoveTowards(patrolTarget, patrolSpeed);

    if (Vector2.Distance(body.position, patrolTarget) < 0.05f)
    {
        patrolTarget = patrolTarget == patrolRightPoint
            ? patrolLeftPoint
            : patrolRightPoint;
    }

    Transform player = FindPlayer(alertRadius);
    if (player == null) return;

    lastKnownPlayerPosition = player.position;
    ChangeState(BirdState.Alert);
}
''')
add_body(doc, "FindPlayer使用Physics2D.OverlapCircleAll在指定半径内查找Player层，再向父对象查找PlayerMotor。警觉期间机械鸟不移动，但每个物理帧仍更新lastKnownPlayerPosition；0.75秒结束后才进入Chase，给玩家留下可见预警。")
add_code(doc, "代码7-3  丢失玩家后回到巡逻", r'''
Transform player = FindPlayer(alertRadius);

if (player != null)
{
    lastKnownPlayerPosition = player.position;
    lostPlayerTimer = 0f;
}
else
{
    lostPlayerTimer += Time.fixedDeltaTime;

    if (lostPlayerTimer >= losePlayerDelay)
    {
        ChangeState(BirdState.Patrol);
        return;
    }
}

MoveTowards(lastKnownPlayerPosition, chaseSpeed);
''')
add_body(doc, "这里的关键是超时后立即ChangeState并return。若只改变动画而继续执行后面的追逐与攻击判断，机械鸟到达最后记录点后就可能在Chase和Attack之间循环。切回Patrol后，原有patrolTarget仍指向巡逻线的一端，机械鸟会从当前位置飞回原巡逻路线。")

add_subheading(doc, "四、实现锁定位置攻击与冷却")
add_body(doc, "Chase中只有attackCooldownTimer小于等于0时才检查攻击半径。进入攻击范围后，StartAttack把玩家当时的位置复制到attackTarget。之后玩家即使改变方向，机械鸟也沿原直线冲刺，这样攻击具有预判与躲避空间。")
add_code(doc, "代码7-4  攻击位移、末帧判定与结束条件", r'''
private void UpdateAttack()
{
    stateTimer += Time.fixedDeltaTime;

    if (!reachedAttackTarget)
    {
        MoveTowards(attackTarget, attackSpeed);
        reachedAttackTarget =
            Vector2.Distance(body.position, attackTarget) < 0.05f;
    }

    if (stateTimer >= attackAnimationDuration)
    {
        attackCollider.enabled = true;
        attackFinalFrameTimer += Time.fixedDeltaTime;
    }

    bool hitWindowFinished =
        attackFinalFrameTimer >= attackHitDuration;

    if (reachedAttackTarget && hitWindowFinished)
        FinishAttack();
}
''')
add_body(doc, "Attack动画片段必须关闭Loop Time。脚本在attackAnimationDuration到达后开启攻击碰撞体；只要机械鸟还未到达attackTarget，非循环Clip就会保持最后一帧。位移完成且0.12秒判定窗口结束后，FinishAttack关闭Collider、开始2秒冷却并返回Chase。")
add_table(doc, "表7-4  AutomatonBirdController当前参数", ["Inspector字段", "当前值", "教学解释"], [
    ["Patrol Distance", "6", "出生点左右各3个单位"],
    ["Patrol Speed", "2.5", "巡逻速度；场景覆盖脚本默认2"],
    ["Alert Radius", "6", "进入范围触发警觉"],
    ["Alert Duration", "0.75", "警觉动画与停顿时间"],
    ["Chase Speed", "3.5", "追逐速度高于巡逻"],
    ["Lose Player Delay", "3", "离开警觉范围后的保留时间"],
    ["Attack Radius", "2.2", "可发起攻击的距离"],
    ["Attack Speed", "8", "直线冲刺速度"],
    ["Attack Animation Duration", "0.4", "到达攻击末帧的时间"],
    ["Attack Hit Duration", "0.12", "末帧碰撞判定窗口"],
    ["Attack Cooldown", "2", "下一次攻击前的等待"],
], widths=[5.2, 2.2, 9.2])

add_subheading(doc, "五、连接机械鸟Animator")
add_step(doc, 1, "打开Automaton Bird.controller，确认只有一个Integer参数State，默认值为0。")
add_step(doc, 2, "建立Patrol、Alert、Chase和Attack四个状态，将Patrol设为默认状态。Patrol与Chase循环；Alert按现有动画播放；Attack关闭Loop Time。")
add_step(doc, 3, "连接Patrol→Alert，条件State Equals 1；Alert→Chase，条件State Equals 2；Chase→Patrol，条件State Equals 0；Chase→Attack，条件State Equals 3；Attack→Chase，条件State Equals 2。")
add_step(doc, 4, "所有连线关闭Has Exit Time，并使用很短的Transition Duration。状态持续时间由脚本控制，不再让Animator自行决定攻击何时结束。不要创建Any State连线。")
add_table(doc, "表7-5  机械鸟Animator主要连线", ["起点", "终点", "条件", "Has Exit Time"], [
    ["Patrol", "Alert", "State = 1", "关闭"],
    ["Alert", "Chase", "State = 2", "关闭"],
    ["Chase", "Patrol", "State = 0", "关闭"],
    ["Chase", "Attack", "State = 3", "关闭"],
    ["Attack", "Chase", "State = 2", "关闭"],
], widths=[4.0, 4.0, 4.5, 4.1])
add_figure_placeholder(doc, "图7-2  Automaton Bird状态机与State参数", "展示Patrol、Alert、Chase、Attack四个状态的单向与回路线，旁边放置State参数面板；不出现Any State连线。", "使用当前Controller截图，给每条线标注State整数值，并用颜色区分巡逻、预警、追逐和攻击。")

add_subheading(doc, "六、按状态序列测试机械鸟")
add_table(doc, "表7-6  机械鸟核心测试用例", ["编号", "操作", "预期状态序列", "重点观察"], [
    ["1", "玩家始终在警觉范围外", "Patrol", "在原左右端点间往返"],
    ["2", "玩家进入警觉范围并停留", "Patrol→Alert→Chase", "Alert期间停止移动"],
    ["3", "玩家在Alert期间移动", "Alert→Chase", "追向更新后的最后位置"],
    ["4", "玩家离开警觉范围超过3秒", "Chase→Patrol", "飞回原巡逻端点，不原地循环"],
    ["5", "追逐时进入攻击半径", "Chase→Attack→Chase", "锁定触发时位置并直线冲刺"],
    ["6", "冷却期内仍贴近机械鸟", "Chase", "不重复进入Attack"],
    ["7", "观察攻击末尾", "Attack", "AttackArea只短暂启用"],
], widths=[1.4, 5.0, 4.4, 5.8])
add_body(doc, "提示：当前Player尚未实现受伤接口。测试AttackArea时，应在Inspector调试模式、Scene视图或临时日志中确认Collider启用时机，不以玩家扣血作为验收条件。")

# 任务二
add_task(doc, "任务二 实现周期陷阱与方向吹风机制")
add_body(doc, "本任务包含两类环境对象。Spike和vent属于危险机关：动画状态决定何时打开DamageArea；Fan目前是纯动画背景机关；BlowMachine属于移动辅助机关：通过Trigger持续把风速写入PlayerMotor。四者都强调“状态与表现同步”，但Collider的职责不同。")

add_subheading(doc, "一、理解周期机关的通用结构")
add_body(doc, "周期机关通常分为等待、启动过渡、持续有效、收束过渡四个阶段。启动与收束动画只播放一遍，持续有效阶段可以循环或保持一帧；危险Collider只在持续有效阶段开启。这样既能给玩家预警，也能让判定时间独立于动画总长度。")
add_table(doc, "表7-7  周期机关阶段与职责", ["阶段", "动画表现", "Collider", "计时来源"], [
    ["Default/Shutdown", "机关关闭或收起", "关闭", "inactiveDuration或动画Exit Time"],
    ["Extend", "一次性启动过渡", "关闭", "等待Animator进入Active"],
    ["Active", "保持或循环有效表现", "开启", "activeDuration"],
    ["Retract", "一次性收束过渡", "关闭", "等待Animator回到Default"],
], widths=[4.0, 4.8, 2.6, 5.2])

add_subheading(doc, "二、配置Spike地刺")
add_step(doc, 1, "在场景机关父对象下创建Spike，设置到Hazard层，添加SpriteRenderer、Animator和SpikeTrap。当前Scale为(0.4,0.4,0.4)。")
add_step(doc, 2, "为Spike创建DamageArea子对象，添加CircleCollider2D或与地刺尖端相符的Collider2D，勾选Is Trigger并取消Enabled。把它拖入SpikeTrap的Damage Area字段。")
add_step(doc, 3, "打开Spike.controller，确认参数IsActive为Bool。状态按Default→Extend→Active→Retract→Default连接：Default→Extend条件为IsActive=true；Active→Retract条件为IsActive=false；Extend→Active与Retract→Default使用Has Exit Time。")
add_step(doc, 4, "Default、Extend和Retract关闭Loop Time。Active可以是完全伸出的单帧或短循环。本章不修改现有动画帧，脚本通过等待进入Active来确定地刺已经完全伸出。")
add_step(doc, 5, "在Inspector中设置Inactive Duration=2、Active Duration=1，并指定DamageArea。运行后观察地刺先等待2秒，再伸出并保持1秒判定，随后缩回。")
add_code(doc, "代码7-5  SpikeTrap的周期协程", r'''
private IEnumerator Start()
{
    while (true)
    {
        yield return new WaitForSeconds(inactiveDuration);

        animator.SetBool(IsActiveParameter, true);
        yield return new WaitUntil(IsActiveAnimationPlaying);

        damageArea.enabled = true;
        yield return new WaitForSeconds(activeDuration);

        damageArea.enabled = false;
        animator.SetBool(IsActiveParameter, false);
        yield return new WaitUntil(IsDefaultAnimationPlaying);
    }
}
''')
add_body(doc, "将完全伸出的画面独立为Active状态，比在Extend的第三帧上通过修改播放速度“暂停”更清楚。协程只负责状态时间，Animator负责过渡帧，DamageArea负责检测范围，三个职责彼此独立。")

add_subheading(doc, "三、配置vent喷气口")
add_body(doc, "vent与Spike使用相同的协程结构，但表现要求不同：Extend和Retract只播放一遍，Active是循环喷气动画并持续开启伤害碰撞体。当前动画片段与关键帧已经重新设置，本章不再修改任何Sprite帧、采样率或Animation Event。")
add_step(doc, 1, "在Hierarchy中选择vent，确认SpriteRenderer、Animator和VentTrap已挂载，并在其下创建DamageArea Trigger。")
add_step(doc, 2, "将Vent.controller指定给Animator。IsActive=false时停留Default；变为true后依次播放Extend并进入Active；变为false后播放Retract并回到Default。")
add_step(doc, 3, "将Inactive Duration设为3，Active Duration设为1.2，把DamageArea拖入脚本字段。DamageArea在Awake中被关闭，防止场景一开始就产生误判。")
add_table(doc, "表7-8  Spike与vent当前配置对比", ["对象", "关闭时长", "有效时长", "Active表现", "判定区域"], [
    ["Spike", "2秒", "1秒", "完全伸出并保持", "地刺尖端DamageArea"],
    ["vent", "3秒", "1.2秒", "循环喷气", "喷口上方DamageArea"],
], widths=[3.0, 3.0, 3.0, 3.8, 3.8])
add_figure_placeholder(doc, "图7-3  Spike与vent的四阶段Animator", "并列展示两个Controller中的Default、Extend、Active、Retract及IsActive条件；标出Active期间DamageArea启用。", "用当前Animator截图，不调整现有动画Clip；在图外用时间轴标出等待、过渡、有效、收束四段。")
add_body(doc, "注意：Layer Overrides决定哪些层能产生回调，但不会自动完成扣血。当前DamageArea只提供伤害检测窗口，后续制作PlayerDamageReceiver或生命值系统时，再在Trigger回调中调用统一受伤接口。")

add_subheading(doc, "四、说明Fan当前实现边界")
add_body(doc, "场景中的Fan挂载Fan.controller，包含Active和Shutdown两个动画状态，二者通过Has Exit Time自动交替。它没有独立脚本、DamageArea或PlayerMotor风力调用，因此当前只表示风扇叶片的间歇启停，不会单独击伤或吹动玩家。")
add_step(doc, 1, "选择Fan，确认SpriteRenderer与Animator存在，并指定Fan.controller。")
add_step(doc, 2, "确认Active和Shutdown都使用当前已制作的Clip；两条Transition启用Has Exit Time，Transition Duration保持0.25，Exit Time保持0.75。")
add_step(doc, 3, "运行场景，观察两个状态按动画时长自动切换。若后续需要精确可调的启停秒数，可再参照SpikeTrap增加脚本参数；当前章节不擅自增加工程中不存在的逻辑。")

add_subheading(doc, "五、搭建BlowMachine对象")
add_body(doc, "BlowMachine不是伤害机关，而是平台跳跃辅助装置。玩家进入风区后，小风逐渐把沿风向的速度推向目标值，大风立即把沿风向速度提升到较高值。装置旋转时，风力方向使用transform.up同步旋转。")
add_step(doc, 1, "在Hierarchy根节点创建BlowMachine，添加SpriteRenderer、Animator、BoxCollider2D、CapsuleCollider2D和BlowMachineController。当前Scale为(0.8,0.8,0.8)。")
add_step(doc, 2, "BoxCollider2D保持非Trigger，只表示风扇机座的实体范围；CapsuleCollider2D勾选Is Trigger并只包含Player层，作为实际风区。不要把两个Collider的作用互换。")
add_step(doc, 3, "在BlowMachine下创建weakWindVisual与heavyWindVisual两个子对象，分别配置小风气流和大风气流的动画。把两个对象拖入脚本对应字段。脚本切换风级时只激活其中一个。")
add_step(doc, 4, "给父对象Animator指定BlowMachine.controller。参数IsHeavyWind为Bool；false播放LowSpeed，true播放HighSpeed。视觉子对象与父对象动画参数同时切换。")
add_step(doc, 5, "将CapsuleCollider2D拖入Wind Area。当前小风范围Offset=(0,4.6)、Size=(2.3,8)；大风范围Offset=(0,13.1)、Size=(3.9,23.5)。")
add_table(doc, "表7-9  BlowMachine当前参数", ["参数", "当前值", "作用"], [
    ["Weak Wind Duration", "3", "小风持续3秒"],
    ["Heavy Wind Duration", "2", "大风持续2秒"],
    ["Weak Wind Speed", "7", "小风沿风向目标速度"],
    ["Heavy Wind Speed", "15", "大风沿风向目标速度"],
    ["Lift Acceleration", "30", "小风接近目标速度的加速度"],
    ["Show Wind Range", "开启", "选中对象时显示Gizmo范围"],
    ["Preview Heavy Wind Range", "关闭", "编辑状态下切换预览大风范围"],
], widths=[5.0, 3.0, 8.6])

add_subheading(doc, "六、实现弱风强风切换与方向风力")
add_code(doc, "代码7-6  切换视觉对象和风区尺寸", r'''
private void SetWindState(bool useHeavyWind)
{
    isHeavyWind = useHeavyWind;

    weakWindVisual.SetActive(!isHeavyWind);
    heavyWindVisual.SetActive(isHeavyWind);

    windArea.offset = isHeavyWind
        ? heavyAreaOffset : weakAreaOffset;
    windArea.size = isHeavyWind
        ? heavyAreaSize : weakAreaSize;

    animator.SetBool(IsHeavyWindParameter, isHeavyWind);
}
''')
add_body(doc, "使用同一个CapsuleCollider2D作为风区，比在两个子对象上分别建立Trigger更容易避免重复回调。状态切换时只修改offset和size，进入区域的玩家始终由同一个BlowMachineController管理。")
add_code(doc, "代码7-7  把风向与BlowMachine旋转绑定", r'''
private void OnTriggerStay2D(Collider2D other)
{
    if (other.isTrigger) return;

    PlayerMotor player =
        other.GetComponentInParent<PlayerMotor>();
    if (player == null) return;

    Vector2 windDirection = transform.up;
    float targetSpeed = isHeavyWind
        ? heavyWindSpeed : weakWindSpeed;

    player.SetWind(
        gameObject,
        windDirection,
        targetSpeed,
        liftAcceleration,
        isHeavyWind);
}
''')
add_body(doc, "transform.up是对象局部Y轴在世界空间中的方向。BlowMachine旋转90°后，它会指向水平方向；PlayerMotor通过点积取得玩家沿风向的当前速度，只调整这一分量并保留垂直于风向的速度。因此风向不再固定向上。")
add_code(doc, "代码7-8  PlayerMotor中的小风渐变与大风即时推力", r'''
float currentWindSpeed =
    Vector2.Dot(body.velocity, windDirection);

float newWindSpeed = useImmediateWind
    ? Mathf.Max(currentWindSpeed, windTargetSpeed)
    : Mathf.MoveTowards(
        currentWindSpeed,
        windTargetSpeed,
        windAcceleration * Time.fixedDeltaTime);

float speedChange = newWindSpeed - currentWindSpeed;
body.velocity += windDirection * speedChange;
''')
add_body(doc, "大风把newWindSpeed立即提高到至少heavyWindSpeed，所以玩家一进入大风区就会被迅速吹离；小风使用Mathf.MoveTowards逐步接近目标速度，保留较柔和的漂浮感。玩家离开Trigger时，ClearWind只清除来自当前风源的影响。")

add_subheading(doc, "七、使用Gizmo预览风区并完成测试")
add_body(doc, "Scene视图中的绿色或青色大方框来自OnDrawGizmosSelected，不是额外Collider。Show Wind Range、Preview Heavy Wind Range、Weak/Heavy Area Offset与Size以及两种颜色都已暴露在Inspector，可直接调整。OnValidate会在编辑参数时同步CapsuleCollider2D。")
add_table(doc, "表7-10  环境机关测试用例", ["对象", "操作", "预期结果"], [
    ["Spike", "观察一个完整周期", "DamageArea只在完全伸出后开启1秒"],
    ["vent", "观察Extend、Active、Retract", "只有Active循环期间开启DamageArea"],
    ["Fan", "不接触玩家，仅观察动画", "Active与Shutdown自动交替"],
    ["BlowMachine小风", "玩家进入弱风区", "沿装置朝向逐步加速"],
    ["BlowMachine大风", "玩家进入强风区", "立即获得较高沿风向速度"],
    ["BlowMachine旋转", "把Z旋转改为90°", "玩家被水平吹动，不再只向上"],
    ["风区退出", "玩家离开Capsule Trigger", "当前风源被清除"],
], widths=[4.0, 5.4, 7.2])
add_figure_placeholder(doc, "图7-4  BlowMachine碰撞体、Gizmo与风向", "展示非Trigger的BoxCollider2D、Trigger的CapsuleCollider2D、绿色/青色Gizmo范围和transform.up箭头；并给出旋转0°与90°的对比。", "使用Scene与Inspector组合截图，标出Weak/Heavy Area Offset和Size字段。")

# 任务三
add_task(doc, "任务三 实现NPC交互与邮箱投递")
add_body(doc, "本任务在项目六的E键互动基础上扩展三种对象：Guide需要进入范围打招呼并逐句对话；Citizen作为不阻挡玩家的背景角色随机待机与游走；Mailbox只允许一次投递，并联动玩家Deliver动画。")

add_subheading(doc, "一、复用IInteractable与PlayerInteractor")
add_body(doc, "可交互对象统一实现IInteractable。CanInteract表示当前是否允许互动，Interact接收发起互动的PlayerInteractor。PlayerInteractor挂在Player的InteractionSensor上，记录附近对象，并在按E时选择距离最近且CanInteract为true的目标。")
add_code(doc, "代码7-9  通用交互接口", r'''
public interface IInteractable
{
    bool CanInteract { get; }

    void Interact(PlayerInteractor interactor);
}
''')
add_code(doc, "代码7-10  按E选择最近的有效对象", r'''
private void InteractWithNearest()
{
    IInteractable nearest = null;
    float nearestDistance = float.PositiveInfinity;

    foreach (IInteractable target in nearbyTargets)
    {
        if (!(target is MonoBehaviour behaviour)
            || behaviour == null
            || !target.CanInteract)
            continue;

        float distance =
            (behaviour.transform.position
            - transform.position).sqrMagnitude;

        if (distance < nearestDistance)
        {
            nearestDistance = distance;
            nearest = target;
        }
    }

    nearest?.Interact(this);
}
''')
add_body(doc, "InteractionSensor的Trigger可能与交互对象本体或其子碰撞体相交，因此FindInteractable会逐级向父对象查找接口。Guide和Mailbox都能复用这一入口，PlayerMotor不需要知道具体互动对象。")

add_subheading(doc, "二、搭建Guide并配置Animator")
add_step(doc, 1, "在NPC父对象下创建Guide，设置到NPC层。添加SpriteRenderer并指定Idle第一帧，避免进入Play Mode前或Animator尚未采样时显示为空。当前Scale可按场景视觉尺寸调整。")
add_step(doc, 2, "添加Animator并指定Guide.controller。状态包含Idle、Greet和Speak；参数Greet、Speak均为Trigger。Idle为默认状态。")
add_step(doc, 3, "添加CircleCollider2D并勾选Is Trigger，当前Offset约为(0.16,1.11)、Radius约为1.10。这个范围既用于接近打招呼，也使PlayerInteractor能够发现Guide。")
add_step(doc, 4, "挂载GuideInteraction.cs。Dialogue Lines默认包含四句，可在Inspector中修改文本，但本章运行时仍输出到Console，不创建对话UI。")
add_step(doc, 5, "连接Idle→Greet，条件Greet；Greet播放完通过Has Exit Time回Idle。Idle、Greet和Speak都允许由Speak触发进入Speak，Speak结束后通过Has Exit Time回Idle，使连续按E时每句都有说话反馈。")
add_table(doc, "表7-11  Guide Animator参数与连线", ["参数", "类型", "触发位置", "动画结果"], [
    ["Greet", "Trigger", "第一个Player碰撞体进入范围", "播放Greet一次后回Idle"],
    ["Speak", "Trigger", "每次有效E键互动", "播放Speak一次后回Idle"],
], widths=[3.6, 3.0, 5.2, 4.8])

add_subheading(doc, "三、实现朝向、打招呼与逐句对话")
add_code(doc, "代码7-11  Guide始终面向Player", r'''
private void FacePlayer()
{
    if (player == null) return;

    float direction =
        player.transform.position.x - transform.position.x;

    if (Mathf.Abs(direction) > 0.01f)
        spriteRenderer.flipX = direction < 0f;
}
''')
add_body(doc, "当前Guide素材默认朝右，因此玩家在左侧时flipX=true。只翻转SpriteRenderer，不改变Collider和对象坐标，避免交互范围跟着缩放符号发生变化。")
add_body(doc, "玩家本体Collider与InteractionSensor都可能进入Guide范围。GuideInteraction使用HashSet<Collider2D>保存进入的碰撞体，只有集合从0变为1时触发Greet，避免一次接近播放两次打招呼。最后一个Collider离开时结束对话并恢复移动。")
add_code(doc, "代码7-12  每按一次E输出一句并锁定角色", r'''
public void Interact(PlayerInteractor interactor)
{
    if (!CanInteract || dialogueLines.Length == 0)
        return;

    if (!isTalking)
    {
        isTalking = true;
        dialogueIndex = 0;
        player.SetMovementLocked(true);
    }

    animator.SetTrigger(Speak);
    Debug.Log("[Guide] " + dialogueLines[dialogueIndex], this);
    dialogueIndex++;

    if (dialogueIndex >= dialogueLines.Length)
        EndDialogue();
}
''')
add_table(doc, "表7-12  Guide默认对话内容", ["次数", "Console输出"], [
    ["第1次E", "你好，年轻的邮差！欢迎来到星跃驿站。"],
    ["第2次E", "这封信要送到山坡另一侧那座亮着蓝灯的邮箱。"],
    ["第3次E", "前面的平台很高，可以借助喷气口和滑翔能力通过。"],
    ["第4次E", "沿着星屑指引前进吧，祝你投递顺利！"],
], widths=[3.2, 13.4])
add_body(doc, "第一次互动把PlayerMotor的movementLocked设为true，FixedUpdate会把速度清零并停止移动、跳跃与滑翔。第四句输出后EndDialogue立即解锁；玩家中途离开范围或Guide被禁用时也会解锁，避免角色永久失去控制。")

add_subheading(doc, "四、让三种Citizen随机待机与游走")
add_body(doc, "三个Citizen功能完全相同，只是Sprite与Animator Controller不同，因此不需要为了“看起来面向对象”而先写一个抽象父类。让三个对象共同挂载一个CitizenWanderController，比建立没有差异的继承层级更直接。")
add_step(doc, 1, "在NPC父对象下创建Citizen1、Citizen2和Citizen3，分别指定各自Idle第一帧和Citizen1/2/3.controller。必须给SpriteRenderer设置有效Sprite，避免停止运行或Animator重置后显示为空。")
add_step(doc, 2, "每个对象添加Rigidbody2D、Animator、SpriteRenderer与CitizenWanderController。脚本会在Awake把Rigidbody2D设为Kinematic、Gravity Scale设为0，并禁用Citizen自身Collider，使其不阻挡Player。")
add_step(doc, 3, "三个Controller都只需要Bool参数IsWandering，Idle为默认状态。Idle→Wander条件为true，Wander→Idle条件为false，关闭Has Exit Time，Transition Duration约为0.1。")
add_step(doc, 4, "保持默认Move Speed=0.8、Wander Distance=2.5、Idle Duration=(1.5,4)、Wander Duration=(2,5)、Background Sorting Order=-5。背景排序使Citizen显示在主要可玩对象之后。")
add_code(doc, "代码7-13  随机切换Citizen的Idle与Wander", r'''
private void SetWandering(bool value)
{
    isWandering = value;
    animator.SetBool(IsWandering, isWandering);

    if (isWandering)
    {
        moveDirection = Random.value < 0.5f ? -1 : 1;
        stateTimer = Random.Range(
            wanderDuration.x, wanderDuration.y);
    }
    else
    {
        stateTimer = Random.Range(
            idleDuration.x, idleDuration.y);
    }
}
''')
add_body(doc, "Start随机决定初始状态和方向，三个Citizen不会整齐同步。游走时只改变X坐标；到达出生点左右各wanderDistance的位置后反向，并通过flipX改变朝向。OnDrawGizmosSelected会画出青色游走线，便于检查范围。")
add_table(doc, "表7-13  Citizen共享脚本的职责", ["处理内容", "当前做法", "原因"], [
    ["状态切换", "随机Idle/Wander时长", "避免背景动作同步"],
    ["移动范围", "以出生点为中心左右2.5", "不走出背景布置区"],
    ["物理", "Kinematic、Gravity 0、禁用Collider", "不坠落也不阻挡玩家"],
    ["显示", "Sorting Order=-5", "作为背景板降低视觉干扰"],
    ["代码复用", "三个对象挂同一组件", "相同功能无需额外父类"],
], widths=[3.6, 6.0, 7.0])
add_figure_placeholder(doc, "图7-5  Guide与Citizens对象配置", "左侧展示Guide的Circle Trigger、Greet/Speak参数和四句Dialogue Lines；右侧展示三个Citizen共用脚本、青色游走线和不同Controller。", "使用Hierarchy、Scene和Inspector三联截图，标注Guide为可交互NPC，Citizen为不阻挡玩家的背景NPC。")

add_subheading(doc, "五、实现Mailbox一次性投递")
add_step(doc, 1, "在场景创建Mailbox，添加SpriteRenderer、Animator、CircleCollider2D和Mailbox.cs。CircleCollider2D勾选Is Trigger，当前Radius约为1.81。")
add_step(doc, 2, "指定Mail.controller。创建Closed、Delivering和Delivered三个状态，Closed为默认状态；参数Deliver为Trigger。")
add_step(doc, 3, "连接Closed→Delivering，条件Deliver，关闭Has Exit Time；连接Delivering→Delivered，启用Has Exit Time，等待投递动画播放完成。Delivered保持最终外观。")
add_step(doc, 4, "运行场景，让Player进入Mailbox范围并按E。Mailbox把hasDelivered设为true，之后CanInteract返回false，因此重复按E不会再次投递。")
add_code(doc, "代码7-14  Mailbox触发双方投递动画", r'''
public void Interact(PlayerInteractor interactor)
{
    if (!CanInteract) return;

    hasDelivered = true;
    animator.SetTrigger(Deliver);
    interactor.PlayDeliveryAnimation();
}
''')
add_body(doc, "Mailbox只负责自己的状态和通知PlayerInteractor。PlayerInteractor再调用PlayerAnimation.PlayDelivery，使Player播放Deliver并临时锁定移动。职责分离后，邮箱不需要直接查找PlayerMotor或Player Animator。")
add_code(doc, "代码7-15  Player投递期间锁定移动", r'''
private IEnumerator PlayDeliveryRoutine()
{
    motor.SetMovementLocked(true);
    animator.SetTrigger(Deliver);

    while (!animator.GetCurrentAnimatorStateInfo(0)
        .IsName("Deliver"))
        yield return null;

    while (animator.GetCurrentAnimatorStateInfo(0)
        .IsName("Deliver"))
        yield return null;

    motor.SetMovementLocked(false);
    deliveryRoutine = null;
}
''')
add_body(doc, "玩家Animator中的互动动作已经改名为Deliver。Any State可以通过Deliver Trigger进入Deliver，播放结束后回到基础移动状态。协程等到真正进入并离开Deliver后才恢复控制，避免用一个与动画长度不一致的固定秒数。")

add_subheading(doc, "六、完成NPC与投递测试")
add_table(doc, "表7-14  NPC交互与投递测试用例", ["编号", "操作", "预期结果"], [
    ["1", "从Guide右侧走到左侧", "Guide始终朝向Player"],
    ["2", "第一次进入Guide范围", "只播放一次Greet"],
    ["3", "在Guide前连续按E四次", "逐句输出；每次播放Speak；对话期间不能移动"],
    ["4", "对话中途离开范围", "立即结束对话并恢复移动"],
    ["5", "运行并观察三个Citizen", "随机Idle/Wander，不同步且不阻挡Player"],
    ["6", "Citizen到达游走边界", "反向并保持在出生点左右范围"],
    ["7", "进入Mailbox范围按E", "Player播放Deliver；邮箱Delivering后进入Delivered"],
    ["8", "再次按E", "邮箱不重复触发"],
], widths=[1.5, 6.0, 9.1])
add_body(doc, "若Guide或Citizen在运行一次后Sprite变为空，先检查SpriteRenderer是否手动指定了有效Idle第一帧，再检查Animator默认状态是否有Motion、Animation Clip是否引用有效Sprite。不要通过在Update中反复设置Sprite来掩盖资源引用问题。")

add_subheading(doc, "七、整理当前系统边界与常见错误")
add_table(doc, "表7-15  常见问题排查", ["现象", "优先检查", "原因或修正"], [
    ["机械鸟追到最后位置后循环攻击", "丢失超时分支是否ChangeState后return", "防止继续执行Chase剩余逻辑"],
    ["机械鸟被平台遮住", "SpriteRenderer Sorting Layer", "显示层与物理碰撞是两套规则"],
    ["Attack无法让Player扣血", "当前是否已有受伤接口", "现阶段只实现判定Collider窗口"],
    ["Spike/vent一开始就伤害", "DamageArea初始Enabled", "Awake应关闭判定区域"],
    ["vent过渡动画循环", "Extend/Retract的Loop Time", "过渡Clip只播放一次"],
    ["风总是向上", "是否使用transform.up", "不要写死Vector2.up"],
    ["大风仍缓慢加速", "SetWind的immediate参数", "大风状态应传true"],
    ["Guide一次接近打招呼两次", "是否对多Collider去重", "使用HashSet记录进入的Collider"],
    ["Citizen阻挡玩家", "Collider是否禁用", "背景NPC不参与实体碰撞"],
    ["Mailbox可重复投递", "hasDelivered和CanInteract", "成功后立即锁定一次性状态"],
], widths=[4.8, 5.2, 6.6])

# 项目实训
add_task(doc, "【项目实训】")
add_task(doc, "游戏角色智能行为与环境机制实现")
add_body(doc, "以当前SampleScene为目标，从工程副本或空测试场景中独立复现Automaton Bird、两种周期危险机关、Fan动画、BlowMachine、Guide、三个Citizen和Mailbox。实训必须沿用本章现有状态与接口，不增加战斗、生命值或对话UI。")
add_table(doc, "表7-16  项目实训任务书", ["任务模块", "主要任务", "必备成果"], [
    ["敌人AI", "实现巡逻、警觉、追逐、攻击和丢失返回", "机械鸟对象、脚本、Animator与测试序列"],
    ["周期机关", "配置Spike、vent与Fan", "状态机、DamageArea时序与运行记录"],
    ["方向风力", "配置弱风/强风、范围与旋转方向", "BlowMachine参数与多角度测试"],
    ["NPC", "实现Guide与Citizen行为", "对话日志、随机游走与排序证据"],
    ["投递", "实现Mailbox与Player Deliver联动", "一次性投递完整演示"],
], widths=[3.5, 7.0, 6.1])
add_step(doc, 1, "建立Enemy、Hazard与NPC对象层级，先完成Layer、Collider、Rigidbody2D和Animator引用。")
add_step(doc, 2, "按表7-3实现机械鸟四状态并连接State参数，不使用Any State。")
add_step(doc, 3, "按Default、Extend、Active、Retract结构完成Spike与vent，记录DamageArea启用时段。")
add_step(doc, 4, "完成Fan的Active/Shutdown动画交替，再建立BlowMachine两个风级、风区预览和方向测试。")
add_step(doc, 5, "复用IInteractable实现Guide与Mailbox；给三个Citizen挂载同一CitizenWanderController。")
add_step(doc, 6, "执行表7-6、表7-10和表7-14的全部路径，保存Console、Animator参数与Scene Gizmo证据。")
add_figure_placeholder(doc, "图7-6  第七章实训成果结构", "以SampleScene为中心，连接Automaton Bird、Hazards、BlowMachine、Guide、Citizens、Mailbox、PlayerInteractor和PlayerMotor，标出状态参数与Collider引用。", "制作工程结构图或使用Hierarchy与脚本关系组合图；用不同颜色区分敌人、危险机关、辅助机关和NPC交互。")
add_table(doc, "表7-17  项目实训提交材料清单", ["材料", "最低要求", "自检"], [
    ["场景层级", "对象命名、父子关系、Layer与组件完整", "□"],
    ["机械鸟", "四状态、检测范围、攻击冷却与返航正确", "□"],
    ["周期机关", "Spike和vent判定窗口准确，Fan动画正常", "□"],
    ["吹风装置", "弱风/强风、范围、旋转方向均可验证", "□"],
    ["NPC交互", "Guide对话、Citizen游走、Mailbox投递完成", "□"],
    ["测试记录", "包含状态序列、边界问题、修改与复测", "□"],
    ["AI协作记录", "保留提示词、人工判断和最终验证", "□"],
], widths=[4.0, 10.5, 2.1])
add_table(doc, "表7-18  项目实训评价建议", ["评价维度", "权重", "优秀表现"], [
    ["敌人状态机", "25%", "状态可解释，攻击与丢失返回无循环卡死"],
    ["机关时序", "20%", "动画、计时和Collider窗口严格同步"],
    ["方向风力", "15%", "不同旋转角度均沿装置方向生效"],
    ["NPC与投递", "20%", "交互锁定、随机游走和一次性投递完整"],
    ["代码可读性", "10%", "脚本职责清楚，注释解释关键时序"],
    ["测试与证据", "10%", "边界测试可重复，Console无未解释错误"],
], widths=[4.0, 3.0, 9.6])

add_label(doc, "【课后思考】")
questions = [
    "1. 为什么机械鸟在Alert期间停止移动，却仍要更新lastKnownPlayerPosition？",
    "2. 玩家离开警觉范围后，为什么要先计时再返回Patrol，而不是立刻返回？",
    "3. Attack为什么锁定触发瞬间的位置，而不是每帧继续追踪Player？",
    "4. 为什么Attack动画需要保持最后一帧到位移结束？",
    "5. Spike与vent为什么把Active独立成状态，而不是暂停Extend中的某一帧？",
    "6. Fan与BlowMachine在当前工程中分别负责什么，为什么不能把动画变化当成物理风力？",
    "7. transform.up如何让BlowMachine在旋转后仍沿正确方向吹动玩家？",
    "8. 为什么三个Citizen更适合共享同一组件，而不是建立一个没有差异的父类？",
    "9. Guide为什么使用HashSet记录进入范围的Collider？",
    "10. Mailbox为什么通过PlayerInteractor通知PlayerAnimation，而不是直接控制Player对象？",
    "11. DamageArea已经能检测Player，为什么仍不能说明受伤系统已经完成？",
    "12. AI生成的状态机代码能够编译，为什么还必须执行完整状态序列测试？",
]
for q in questions:
    add_body(doc, q, no_indent=True)

# 文档属性与最终保存
doc.core_properties.title = "项目七 游戏角色控制与智能行为设计（工程配置版）"
doc.core_properties.subject = "《星跃邮差》敌人AI、周期机关、方向风力、NPC交互与邮箱投递教程"
doc.core_properties.keywords = "Unity, 2D, 有限状态机, Automaton Bird, Trap, NPC, Mailbox"
doc.save(OUTPUT)

if sha256(SOURCE) != EXPECTED_SHA256:
    raise RuntimeError("保存过程中原始参考文档被意外改动。")

print(OUTPUT)
