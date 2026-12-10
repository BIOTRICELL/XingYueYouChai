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


SOURCE = Path(r"E:\写教材\项目八_AI辅助游戏声音设计与Unity音频实现.docx")
OUTPUT = Path(r"E:\unitywork\XingYueYouChai\教材输出\项目八_AI辅助游戏声音设计与Unity音频实现_工程配置版.docx")
EXPECTED_SHA256 = "08b4962fc686a8e368034d68970ae93c715f88723d8a69f8d941e847ec9778eb"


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


def clear_body(doc):
    body = doc._element.body
    for child in list(body):
        if child.tag != qn("w:sectPr"):
            body.remove(child)


def set_repeat_table_header(row):
    tr_pr = row._tr.get_or_add_trPr()
    header = OxmlElement("w:tblHeader")
    header.set(qn("w:val"), "true")
    tr_pr.append(header)


def prevent_row_split(row):
    tr_pr = row._tr.get_or_add_trPr()
    tr_pr.append(OxmlElement("w:cantSplit"))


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
    for name, value in (("top", top), ("start", start), ("bottom", bottom), ("end", end)):
        node = tc_mar.find(qn(f"w:{name}"))
        if node is None:
            node = OxmlElement(f"w:{name}")
            tc_mar.append(node)
        node.set(qn("w:w"), str(value))
        node.set(qn("w:type"), "dxa")


def set_table_borders(table, color="D9D9D9", size="6"):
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
    set_run_font(p.add_run(text), bold=True, size=12)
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
    table.alignment = 1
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
        set_run_font(p.add_run(str(value)), bold=True, size=10)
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
    set_run_font(p.add_run(code.strip("\n")), east_asia="等线", western="Consolas", size=8.4)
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
    set_run_font(p.add_run("【配图位置】\n"), bold=True)
    set_run_font(p.add_run(description + "\n制作建议：" + advice))
    cap = table.cell(1, 0)
    set_cell_margins(cap)
    p2 = cap.paragraphs[0]
    p2.paragraph_format.first_line_indent = Cm(0)
    p2.alignment = WD_ALIGN_PARAGRAPH.CENTER
    set_run_font(p2.add_run(caption))
    doc.add_paragraph(style="Normal").paragraph_format.space_after = Pt(0)
    return table


if sha256(SOURCE) != EXPECTED_SHA256:
    raise RuntimeError("原第八章文档已发生变化，请重新提取模板。")

OUTPUT.parent.mkdir(parents=True, exist_ok=True)
shutil.copy2(SOURCE, OUTPUT)
doc = Document(OUTPUT)
clear_body(doc)

# 标题与项目导读
p = doc.add_paragraph(style="项目")
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
set_run_font(p.add_run("PART02核心技能篇"), east_asia="微软雅黑", size=16, bold=True)
p = doc.add_paragraph(style="项目")
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
set_run_font(p.add_run("项目八 AI辅助游戏声音设计与Unity音频实现"), east_asia="微软雅黑", size=16, bold=True)

add_label(doc, "【项目导读】")
add_body(doc, "前面的项目已经完成《星跃邮差》的角色移动、滑翔、收集、NPC对话、邮箱投递、敌人、机关和界面系统。本项目为这些已能运行的功能补充声音，使玩家能够通过听觉判断按钮是否生效、角色是否离地、能量碎片是否收集、机械鸟是否发现玩家，以及场景机关当前是否处于有效阶段。")
add_body(doc, "本章先从声音传递的信息出发，围绕风、纸张、晶体、木质结构和轻金属建立统一的幻想蒸汽朋克听觉语言，再说明如何筛选音频、规划循环和空间层级。设计重点是让每个声音承担明确职责，避免用数量和响度掩盖重要反馈。")
add_body(doc, "当前工程只实装两首背景音乐：主菜单使用BGM_Menu_StarlitDeparture_Loop，游戏场景使用BGM_Level_CloudwayCourier_Loop。每类交互功能只选择一首代表音效，同类的其他编号文件保留为备用，不进行随机播放。音频统一为48 kHz、16-bit PCM、Stereo WAV。")
add_body(doc, "Unity端使用GameAudioController集中管理背景音乐、一次性音效与循环音效。角色、NPC、机械鸟和机关在状态改变时广播事件，声音控制器负责订阅和播放。当前设置界面通过AudioListener.volume调整全局音量，尚未创建Audio Mixer分组与快照；本章会说明这一实现边界，并把Mixer作为后续扩展。")
add_body(doc, "AI可以辅助整理听觉意象、生成提示词、制作候选素材和检查文件规格，但声音是否符合玩法、是否与动画同步、是否会遮蔽警觉提示，仍须在Unity场景中人工试听。本章配套素材为原创合成音频，不使用现有游戏的旋律、录音或品牌提示音。")

add_label(doc, "【学习目标】")
add_body(doc, "知识目标", bold_lead="知识目标", no_indent=True)
add_body(doc, "1. 理解背景音乐、动作音效、交互音效、界面音效与环境机关声音的不同职责。", no_indent=True)
add_body(doc, "2. 理解声音母题、信息优先级、循环边界、空间衰减和动态范围的基本原则。", no_indent=True)
add_body(doc, "3. 理解AudioClip、Audio Source、Audio Listener、事件订阅与集中式声音控制器之间的关系。", no_indent=True)
add_body(doc, "技能目标", bold_lead="技能目标", no_indent=True)
add_body(doc, "1. 能根据玩法事件制作声音需求表，并写出包含声源、时长、结构和禁止项的AI提示词。", no_indent=True)
add_body(doc, "2. 能按项目规范整理、命名、导入和检查背景音乐与音效资源。", no_indent=True)
add_body(doc, "3. 能在StartMenu与SampleScene中配置GameAudioController，完成2D、空间、一次性和循环声音的播放。", no_indent=True)
add_body(doc, "素养目标", bold_lead="素养目标", no_indent=True)
add_body(doc, "1. 形成先确定声音功能、再选择音色和素材的设计习惯。", no_indent=True)
add_body(doc, "2. 形成记录来源、保留原始副本、核查版权和避免模仿具体作品的规范意识。", no_indent=True)
add_body(doc, "3. 形成在低音量、静音、多声源重叠和不同播放设备下复测的质量意识。", no_indent=True)

add_label(doc, "【课时建议】")
add_body(doc, "本项目的教学环节、建议课时和主要内容如表8-1所示。")
add_table(doc, "表8-1  课时建议", ["教学环节", "建议课时", "主要内容"], [
    ["任务一", "6", "听觉信息、风格母题、BGM与音效设计"],
    ["任务二", "6", "AI辅助生成、资源审核、命名与Unity导入"],
    ["任务三", "8", "集中式音频控制、事件绑定、空间与循环播放"],
    ["项目实训", "4", "完整复现、试听测试与成果整理"],
    ["合计", "24", "设计、制作、导入、编码、配置、测试与复盘"],
], widths=[4.0, 3.0, 9.6])

# 任务一
add_task(doc, "任务一 设计《星跃邮差》的声音体系")
add_body(doc, "游戏声音设计不是给每个对象简单配一段声音，而是决定玩家在什么时刻需要听到什么信息。对于《星跃邮差》，最重要的听觉反馈来自操作确认、危险预警和交互结果；配乐负责维持轻快、温暖的探索气氛，但不能遮住机械鸟警觉、角色受伤和机关启动。")

add_subheading(doc, "一、从玩法事件建立声音优先级")
add_body(doc, "先把场景中的功能按“玩家必须立刻知道”“有助于理解状态”“只负责氛围”分级。优先级越高，起音越清楚、持续越短、频率轮廓越容易辨认；优先级较低的循环声音则应更平稳，并给关键提示留下响度和频段空间。")
add_table(doc, "表8-2  当前工程的声音信息优先级", ["优先级", "对应事件", "设计目标", "视觉补充"], [
    ["最高", "受伤、死亡、机械鸟警觉", "第一时间说明危险和结果", "爱心、失败面板、警觉图标"],
    ["高", "跳跃、落地、收集、投递", "确认输入与规则结算", "角色动画、晶体消失、邮箱状态"],
    ["中", "滑翔、机械鸟攻击、地刺、vent", "说明持续状态和危险窗口", "动画、碰撞区域、能量条"],
    ["中", "BlowMachine、Fan", "提示风力等级与机关阶段", "气流动画、风区与叶片状态"],
    ["较低", "BGM与背景机械质感", "组织情绪并连接场景", "场景色彩、构图与运动"],
], widths=[2.4, 4.6, 5.3, 4.3])
add_body(doc, "声音不是关键状态的唯一线索。玩家关闭声音后，警觉图标、爱心、滑翔能量条和对象动画仍能传递结果；声音的作用是缩短识别时间，并让玩家不必始终盯住界面。")

add_subheading(doc, "二、建立幻想蒸汽朋克声音母题")
add_body(doc, "本项目的美术是清新的2D像素幻想风，并加入机械装置、铜件、邮包和飞行机关。声音不采用厚重工业噪声，而是把自然气流与轻巧机械结合：风提供空间与飞行感，纸张对应邮差身份，晶体提供魔法感，木质和轻金属说明装置结构。")
add_table(doc, "表8-3  声音母题与对象对应关系", ["母题", "主要对象", "声音结构", "需要避免"], [
    ["风", "滑翔、BlowMachine、vent、Fan", "宽频气流、柔和起伏、强弱层次", "持续尖啸和过强低频"],
    ["纸张", "邮包、邮箱投递", "短促摩擦、轻拍与翻页质感", "像撕纸或杂乱揉纸"],
    ["晶体", "EnergyShard与成功反馈", "明亮短音、快速衰减、少量上行音高", "长混响和刺耳高频"],
    ["轻金属", "机械鸟、地刺、机关", "齿轮、弹簧、薄金属瞬态", "沉重工厂轰鸣"],
    ["木质", "脚步、邮箱结构", "柔和敲击与空腔共鸣", "过硬撞击和夸张爆裂"],
], widths=[2.7, 4.4, 5.4, 4.1])
add_figure_placeholder(doc, "图8-1  《星跃邮差》声音母题关系图", "以玩家为中心连接风、纸张、晶体、轻金属和木质五种母题，再连接对应的角色动作、交互对象和场景机关。", "采用教材式关系图；用线条粗细表示使用频率，用少量蓝色区分自然声与机械声。")

add_subheading(doc, "三、设计两首背景音乐的功能差异")
add_body(doc, "主菜单与游戏场景需要不同的注意力密度。主菜单音乐负责建立第一印象，旋律可以更完整，但按钮确认声仍须清楚；游戏内音乐需要长时间循环，旋律密度和高频打击应更克制，给脚步、警觉与机关留出空间。")
add_table(doc, "表8-4  两首背景音乐的设计方案", ["文件", "时长", "设计思路", "循环与混音重点"], [
    ["BGM_Menu_StarlitDeparture_Loop.wav", "36.000秒", "温暖、轻快、带启程感；用明亮拨弦、柔和木管和少量钟音建立邮差与星空意象", "首尾节拍与和声保持一致；整体音量低于UI确认声"],
    ["BGM_Level_CloudwayCourier_Loop.wav", "36.571秒", "节奏稳定但不过密；用轻打击、拨弦、气流质感和克制低音支持平台移动", "循环边界无突跳；为警觉、受伤、收集和机关声音让位"],
], widths=[5.9, 2.1, 4.9, 3.7])
add_body(doc, "两首BGM都使用Audio Source循环播放，进入新场景时由新的GameAudioController接管。当前工程没有跨场景保留音乐对象，也没有战斗音乐，因此不会出现DontDestroyOnLoad对象重复播放或多个状态配乐相互切换的问题。")
add_body(doc, "试听时不要只判断旋律是否好听。应在角色移动、连续收集、机械鸟警觉和vent喷气同时发生时复听，确认音乐仍能提供节奏感，但不会掩盖高优先级提示。")

add_subheading(doc, "四、为每种功能选择一首代表音效")
add_body(doc, "素材库中保留了同类变体和未实装候选，但当前教学工程采取“一类功能一首”的方案。这样便于学生理解事件与声音的对应关系，也减少随机播放、并发限制和状态复位带来的额外代码。后续需要降低重复感时，再引入音高扰动或多变体随机。")
add_table(doc, "表8-5  玩家与交互功能的实装音效", ["功能", "实装文件", "听觉意图", "触发时机"], [
    ["脚步", "SFX_Player_Footstep_Wood_01.wav", "短、轻、不过度抢占注意", "落地且水平移动时按0.32秒间隔"],
    ["跳跃", "SFX_Player_Jump_01.wav", "快速上行并确认离地", "PlayerMotor.StartJump"],
    ["落地", "SFX_Player_LandLight_01.wav", "柔和着地，不把普通落地做成撞击", "空中状态重新接地"],
    ["滑翔", "SFX_Player_Glide_Loop.wav", "稳定气流，说明滑翔仍在持续", "GlideStateChanged为true至false"],
    ["受伤与死亡", "SFX_Player_Hurt_01 / Death_01", "区分一次扣血与生命归零", "HealthChanged下降；Died"],
    ["EnergyShard", "SFX_EnergyShard_Collect_01.wav", "明亮晶体短音，确认收集成功", "计数事件增加"],
    ["可互动提示", "SFX_Interact_Available_01.wav", "低强度提示，避免反复催促", "CurrentTarget由空变为有效对象"],
    ["Guide对话", "SFX_Guide_Speak_01.wav", "短促拟声，不使用可识别语音", "打招呼和每句对话"],
    ["邮箱完成", "SFX_Mailbox_Complete_01.wav", "纸张、机构与明亮完成感", "Mailbox进入Delivered"],
], widths=[2.7, 6.5, 4.2, 3.2])
add_table(doc, "表8-6  敌人与机关的实装音效", ["功能", "实装文件", "播放方式", "空间设计"], [
    ["机械鸟警觉", "SFX_AutomatonBird_Alert_01.wav", "一次性", "以机械鸟位置播放，清楚但不刺耳"],
    ["机械鸟攻击", "SFX_AutomatonBird_AttackDash_01.wav", "一次性", "进入Attack时锁定并播放"],
    ["地刺启动", "SFX_Spike_Extend_01.wav", "一次性", "在Spike位置播放"],
    ["vent有效阶段", "SFX_Vent_Active_Loop.wav", "循环", "Active期间播放，离开状态即停止"],
    ["BlowMachine风力", "SFX_BlowMachine_HeavyWind_Loop.wav", "循环并调整pitch/volume", "弱风较低较轻，大风恢复正常音高并提高音量"],
    ["Fan转动", "SFX_Fan_Active_Loop.wav", "循环", "Animator处于Active状态时播放"],
], widths=[3.0, 6.8, 2.7, 4.1])

add_subheading(doc, "五、控制时机、循环与空间层级")
add_body(doc, "一次性音效对应动作边沿或结算结果，适合PlayOneShot；持续状态音效对应“仍在发生”的信息，必须在进入状态时Play，在离开、耗尽、落地或对象禁用时Stop。循环声若只启动而不停止，会在场景中留下与画面不一致的声音。")
add_table(doc, "表8-7  播放方式与停止条件", ["类型", "本项目示例", "启动条件", "停止条件"], [
    ["一次性2D", "UI、跳跃、收集、受伤", "事件发生一次", "自然播放结束"],
    ["角色循环2D", "滑翔", "IsGliding变为true", "松开Space、能量耗尽或落地"],
    ["场景一次性空间声", "机械鸟、地刺、邮箱", "对象状态进入", "自然播放后销毁临时声源"],
    ["场景循环空间声", "vent、BlowMachine、Fan", "有效状态开始", "有效状态结束或对象禁用"],
    ["背景音乐2D", "菜单与关卡BGM", "场景控制器Start", "切换或卸载场景"],
], widths=[3.6, 4.0, 4.4, 4.6])
add_body(doc, "GameAudioController把UI、BGM和玩家关键反馈设为2D声音；敌人和机关使用0.75至0.85的Spatial Blend，并设置Min Distance为2、Max Distance为18、Linear Rolloff。近处机关清楚，远处逐渐减弱，但不会因为摄像机移动而突然完全消失。")
add_figure_placeholder(doc, "图8-2  动作事件与声音时间对齐", "用时间轴并列展示Jumped、GlideStateChanged、HealthChanged、AlertChanged、ActiveChanged与对应的Play、PlayOneShot、Stop节点。", "使用统一时间刻度，重点标出循环声的结束节点以及一次性音效只响应事件边沿。")

add_subheading(doc, "六、编写AI声音提示词并进行人工筛选")
add_body(doc, "提示词应先说明游戏事件，再描述声源与时间结构。只写“生成一个好听的蒸汽朋克音效”无法控制长度、起音、循环和混音位置，也容易得到过度戏剧化的结果。对短音效，可按“事件—材质—动作—时长—情绪—空间—禁止项”组织。")
add_table(doc, "表8-8  AI声音提示词字段", ["字段", "Guide对话音示例", "作用"], [
    ["事件", "NPC每说一句话时播放", "限定触发和使用频率"],
    ["声源", "轻木管气息、纸张轻响、柔和机械咔嗒", "建立项目母题"],
    ["时间", "0.5秒，快速起音和自然短尾", "避免拖慢逐句对话"],
    ["情绪", "友善、可靠、轻快", "匹配向导角色"],
    ["空间", "近距离、少量房间感", "为Unity空间衰减保留余地"],
    ["禁止项", "无语言、无品牌旋律、无尖锐高频", "控制版权与听觉风险"],
], widths=[2.7, 8.0, 5.9])
add_code(doc, "提示词示例8-1  机械鸟警觉音效需求", r'''
为2D像素幻想平台游戏设计一段0.6秒左右的机械鸟警觉音效。
声音由轻金属弹簧、短促齿轮咔嗒和略微上扬的晶体音组成，
起音清楚，尾音快速收束，能够从轻快背景音乐中被辨认。
保持清新蒸汽朋克气质，不使用鸟类真实尖叫、语音、品牌提示音、
具体影视或游戏旋律，不加入强低频爆炸和长混响。
''')
add_body(doc, "生成后至少检查四项：是否一听就能理解用途，是否与画面关键帧同步，是否与已有作品具有明显相似性，是否在与BGM叠加时仍能辨认。若候选只在单独试听时好听，但进入游戏后听不清或过分突出，应继续修改。")

add_subheading(doc, "七、记录原创、来源与发布边界")
add_body(doc, "每个声音应记录文件名、用途、生成或录制方式、日期、工具版本、提示词、人工处理和许可条件。当前配套音频是程序化原创合成素材，工程内使用副本位于Assets/Art/Audio，原始副本保存在E盘codex cache目录，便于工程损坏或误覆盖后恢复。")
add_table(doc, "表8-9  声音资源审核记录", ["检查项目", "合格标准", "本项目做法"], [
    ["来源", "能够说明录制、生成或授权途径", "标记为程序化原创合成"],
    ["相似性", "无具体作品旋律、品牌声或语音水印", "只使用通用材质与功能描述"],
    ["音质", "无削波、明显爆音和异常直流偏移", "导出后进行波形和峰值检查"],
    ["循环", "首尾听感连续，无节拍和噪声突跳", "对BGM及机关循环逐一复听"],
    ["备份", "原始副本与Unity工作副本分离", "E盘codex cache与Assets双份保存"],
], widths=[3.4, 6.4, 6.8])

# 任务二
add_task(doc, "任务二 制作并导入声音资源")
add_body(doc, "完成设计后，需要把候选素材整理成可维护的项目资源。文件名要让学生在Inspector中直接判断用途；目录要区分BGM、玩家、交互、敌人与机关；音频规格和循环属性要在导入后再次核对。")

add_subheading(doc, "一、规划音频目录与命名规则")
add_body(doc, "当前工程把声音放在Assets/Art/Audio下。BGM单独存放，音效按功能拆分为UI、Player、Collectible、Interaction、Enemy、Hazards和Environment。Hazards再按Spike、Vent、BlowMachine和Fan分目录，避免同一文件夹出现大量难以定位的资源。")
add_table(doc, "表8-10  当前音频目录结构", ["目录", "主要内容", "已实装示例"], [
    ["Audio/BGM", "主菜单与关卡背景音乐", "BGM_Menu_StarlitDeparture_Loop"],
    ["Audio/SFX/UI", "按钮、下拉框与设置界面反馈", "SFX_UI_Confirm_01"],
    ["Audio/SFX/Player", "脚步、跳跃、滑翔、受伤和死亡", "SFX_Player_Glide_Loop"],
    ["Audio/SFX/Collectible", "EnergyShard收集", "SFX_EnergyShard_Collect_01"],
    ["Audio/SFX/Interaction", "交互提示、Guide与Mailbox", "SFX_Mailbox_Complete_01"],
    ["Audio/SFX/Enemy", "机械鸟警觉与攻击", "SFX_AutomatonBird_AttackDash_01"],
    ["Audio/SFX/Hazards", "Spike、Vent、BlowMachine与Fan", "SFX_Vent_Active_Loop"],
    ["Audio/SFX/Environment", "未实装的环境循环候选", "AMB_WindHighAltitude_Loop"],
], widths=[5.0, 6.1, 5.5])
add_body(doc, "命名前缀说明资源类别：BGM表示循环背景音乐，SFX表示交互或状态音效，AMB表示环境循环；文件名中的Loop说明播放端必须勾选循环；末尾01、02表示同类变体，不表示固定播放顺序。")

add_subheading(doc, "二、统一导出规格并检查文件时长")
add_body(doc, "配套音频统一导出为48 kHz、16-bit PCM、Stereo WAV。统一规格便于检查和替换，也避免同一类别因采样率与声道差异造成明显音质变化。短音效保留自然尾音，循环素材则优先保证首尾相位、节拍和噪声底连续。")
add_table(doc, "表8-11  代表资源的规格与时长", ["资源", "时长", "规格", "检查重点"], [
    ["菜单BGM", "36.000秒", "48 kHz / 16-bit / Stereo", "循环首尾与UI可辨性"],
    ["关卡BGM", "36.571秒", "48 kHz / 16-bit / Stereo", "长时循环与多声源遮蔽"],
    ["脚步", "0.160秒", "48 kHz / 16-bit / Stereo", "连续播放不刺耳"],
    ["跳跃", "0.450秒", "48 kHz / 16-bit / Stereo", "起音与离地同步"],
    ["收集", "0.590秒", "48 kHz / 16-bit / Stereo", "短尾音不拖延销毁"],
    ["机械鸟警觉", "0.625秒", "48 kHz / 16-bit / Stereo", "可穿透BGM但不过响"],
    ["vent循环", "3.000秒", "48 kHz / 16-bit / Stereo", "循环边界与状态停止"],
    ["滑翔循环", "5.000秒", "48 kHz / 16-bit / Stereo", "长按时无明显重复点"],
], widths=[4.0, 2.6, 5.4, 4.6])

add_subheading(doc, "三、把工作副本放入Unity工程")
add_step(doc, 1, "在Project窗口中展开Assets/Art。如果Audio目录不存在，创建Audio，再创建BGM与SFX。")
add_step(doc, 2, "在SFX下建立UI、Player、Collectible、Interaction、Enemy、Hazards和Environment目录；在Hazards下继续建立Spike、Vent、BlowMachine与Fan。")
add_step(doc, 3, "把需要使用的WAV工作副本拖入对应目录。不要直接把外部原始文件作为Unity工程唯一副本，避免重新导入、版本控制或误删时无法恢复。")
add_step(doc, 4, "等待Unity生成.meta文件。移动资源时应在Unity的Project窗口中操作，使音频文件与.meta一起移动并保持GUID不变。")
add_step(doc, 5, "打开Assets/Art/Audio/Audio_Catalog.csv，核对文件类别、是否循环、推荐音量、Spatial Blend与触发事件。README_AudioNaming.md记录命名规则和当前实装清单。")
add_figure_placeholder(doc, "图8-3  Unity中的音频目录与资源清单", "展示Assets/Art/Audio目录树、两个BGM文件、SFX分类目录，以及Audio_Catalog.csv与README_AudioNaming.md。", "使用Project窗口截图；展开Hazards子目录，并用标注区分已实装声音和备用候选。")

add_subheading(doc, "四、检查Unity音频导入设置")
add_body(doc, "选择一个WAV后，Inspector显示AudioClip导入设置。当前工程保留Unity生成的导入配置，循环由运行时Audio Source控制，而不是写入音频文件。学生需要理解导入设置会影响内存与解码，但不要为了追求统一而一次性修改全部素材。")
add_table(doc, "表8-12  AudioClip导入检查项目", ["设置", "本项目检查方式", "常见问题"], [
    ["Force To Mono", "当前立体声资源保持关闭", "误勾选后空间与音乐宽度变化"],
    ["Load Type", "当前资源保留导入值；构建前再做性能测试", "长BGM解压后占用内存较高"],
    ["Compression Format", "以听测和平台构建结果为准", "低质量压缩造成高频毛刺"],
    ["Preload Audio Data", "根据场景首次播放是否延迟检查", "关闭后第一次播放可能等待"],
    ["Sample Rate Setting", "保持Preserve Sample Rate", "不必要重采样改变音色"],
], widths=[3.5, 7.1, 6.0])
add_body(doc, "在小型教学工程中，先保证触发正确与音质稳定，再做平台性能优化。若后续BGM时长显著增加，可把长音乐改为Streaming，并在目标平台检查场景切换、暂停和循环边界。")

add_subheading(doc, "五、试听循环边界与相对响度")
add_step(doc, 1, "在Project窗口选中BGM，使用Inspector预览反复播放，重点听首尾是否出现节拍断裂、瞬时爆音或噪声底变化。")
add_step(doc, 2, "分别预览SFX_Player_Glide_Loop、SFX_Vent_Active_Loop、SFX_BlowMachine_HeavyWind_Loop与SFX_Fan_Active_Loop，确认连续播放时无法轻易指出循环点。")
add_step(doc, 3, "进入SampleScene，让BGM、风机和角色滑翔同时播放，再触发机械鸟警觉。警觉音应能被听清，但不需要通过极高音量压过全部声音。")
add_step(doc, 4, "降低系统或设置滑块音量，确认跳跃、受伤和UI确认在低音量下仍可分辨。随后静音测试，确认视觉UI与动画能够替代关键信息。")
add_table(doc, "表8-13  导入后试听记录", ["场景", "检查内容", "通过标准", "可能调整"], [
    ["主菜单", "BGM与按钮确认", "按钮音清楚，音乐不抢焦点", "降低musicSource音量"],
    ["正常移动", "脚步、跳跃、落地", "节奏清楚且不机械刺耳", "调整脚步间隔或音量"],
    ["滑翔", "循环开始和停止", "进入无延迟，落地立即停止", "检查GlideStateChanged"],
    ["敌人与机关重叠", "警觉、Attack、vent、地刺", "高优先级提示仍可辨认", "降低循环声或缩短距离"],
    ["低音量与静音", "关键信息可达性", "低音量可听，静音可看懂", "补充UI或动画提示"],
], widths=[3.4, 5.1, 4.7, 3.4])

add_subheading(doc, "六、保留原始副本与工程工作副本")
add_body(doc, "工程内音频位于E:\\unitywork\\XingYueYouChai\\Assets\\Art\\Audio，便于Unity导入和引用；原始副本位于E:\\codex cache\\XingYueYouChai\\Audio。两处文件的职责不同：Assets是随工程工作的版本，codex cache保存可恢复的原始输出。")
add_body(doc, "后续重新生成或编辑声音时，不要直接覆盖已被场景引用的文件并删除.meta。可以先在缓存目录生成新候选，完成听测后再替换Assets中的WAV；若希望保留旧版，则使用新的变体编号并在资源清单中记录替换关系。")

# 任务三
add_task(doc, "任务三 在Unity中实现音乐与交互音效")
add_body(doc, "当前工程不在每个对象上手工配置不同播放脚本，而是在StartMenuCanvas和GameCanvas上各挂载一个GameAudioController。功能脚本只广播“发生了什么”，声音控制器决定“播放哪一段声音、用2D还是空间方式、是否循环以及何时停止”。")

add_subheading(doc, "一、理解集中式声音控制结构")
add_table(doc, "表8-14  GameAudioController的职责划分", ["模块", "主要职责", "对应对象"], [
    ["BGM", "创建循环Audio Source并播放当前场景音乐", "StartMenuCanvas、GameCanvas"],
    ["通用一次性声源", "PlayOneShot播放UI与玩家关键反馈", "按钮、下拉框、Player"],
    ["角色循环声源", "播放与停止滑翔循环", "PlayerMotor"],
    ["空间一次性声音", "在对象位置临时创建Audio Source", "Guide、Mailbox、机械鸟、Spike"],
    ["机关循环声源", "随Active或风力状态播放、停止和调节", "vent、BlowMachine、Fan"],
    ["事件管理", "Start订阅，OnDestroy取消订阅", "所有广播事件的脚本"],
], widths=[3.8, 7.2, 5.6])
add_figure_placeholder(doc, "图8-4  游戏事件到声音播放的连接关系", "左侧为PlayerMotor、PlayerHealth、PlayerCollectibles、GuideInteraction、Mailbox、AutomatonBirdController和机关脚本，中间为事件，右侧为GameAudioController内的不同Audio Source。", "使用从左到右的流程图；用实线表示一次性声音，用双线表示循环声音。")

add_subheading(doc, "二、创建GameAudioController并配置声源")
add_step(doc, 1, "在Assets/Scripts下创建Audio文件夹，新建GameAudioController.cs，并使用XingYueYouChai.Audio命名空间。脚本集中保存18个AudioClip字段，按背景音乐、界面、玩家、交互、敌人与机关分组。")
add_step(doc, 2, "在Awake中创建musicSource、oneShotSource与glideSource。三个声源都关闭Play On Awake；musicSource与glideSource勾选循环，oneShotSource保持非循环。")
add_step(doc, 3, "把musicSource音量设为0.45，把glideSource音量设为0.4。不要在Inspector中再手工添加重复Audio Source，运行时由脚本创建。")
add_step(doc, 4, "使用CreateSource统一设置playOnAwake、loop、spatialBlend、Min Distance、Max Distance与Linear Rolloff，避免每个机关使用不同的默认参数。")
add_code(doc, "代码8-1  创建统一Audio Source并播放BGM", r'''
private void Awake()
{
    musicSource = CreateSource(gameObject, false, 0f);
    oneShotSource = CreateSource(gameObject, false, 0f);
    glideSource = CreateSource(gameObject, true, 0f);

    musicSource.loop = true;
    musicSource.volume = 0.45f;
    glideSource.clip = playerGlideLoop;
}

private void PlayBackgroundMusic()
{
    if (backgroundMusic == null) return;
    musicSource.clip = backgroundMusic;
    musicSource.Play();
}
''')
add_body(doc, "Start先调用PlayBackgroundMusic，再绑定UI与玩法事件。背景音乐字段为空时直接返回，因此同一个控制器脚本可以同时用于StartMenu和SampleScene，而不必为两个场景写两份代码。")

add_subheading(doc, "三、在两个场景中指定背景音乐与音效")
add_step(doc, 1, "打开Assets/Scenes/StartMenu.unity，选择StartMenuCanvas，添加GameAudioController。Background Music指定BGM_Menu_StarlitDeparture_Loop，UI Confirm指定SFX_UI_Confirm_01，其余玩法字段保持为空。")
add_step(doc, 2, "打开Assets/Scenes/SampleScene.unity，选择GameCanvas，添加GameAudioController。Background Music指定BGM_Level_CloudwayCourier_Loop。")
add_step(doc, 3, "依次指定Player Footstep、Player Jump、Player Land、Player Glide Loop、Player Hurt和Player Death，文件均取自Audio/SFX/Player。")
add_step(doc, 4, "指定Energy Shard Collect、Interact Available、Guide Speak与Mailbox Complete，再指定Enemy Alert、Enemy Attack、Spike Activate、Vent Active Loop、Blow Machine Wind Loop与Fan Active Loop。")
add_step(doc, 5, "确认StartMenu和SampleScene已经加入Build Settings，StartMenu索引为0，SampleScene索引为1。进入游戏时菜单控制器随场景卸载，关卡控制器重新创建并播放关卡BGM。")
add_table(doc, "表8-15  两个场景的Inspector赋值", ["场景对象", "必须指定", "保持为空"], [
    ["StartMenuCanvas", "菜单BGM、UI Confirm", "全部玩家、交互、敌人与机关字段"],
    ["GameCanvas", "关卡BGM及17个功能音效", "无；本章所列字段全部指定"],
], widths=[4.0, 7.5, 5.1])
add_figure_placeholder(doc, "图8-5  两个场景中的声音控制器配置", "左侧展示StartMenuCanvas只设置菜单BGM和UI Confirm；右侧展示GameCanvas完整的玩家、交互、敌人与机关AudioClip字段。", "使用两个Inspector截图并排排版，字段名和音频文件名保持可读。")

add_subheading(doc, "四、通过事件播放玩家与UI声音")
add_body(doc, "PlayerMotor新增Jumped与Landed事件，原有GlideStateChanged继续表示滑翔开始和结束；PlayerHealth提供HealthChanged与Died；PlayerCollectibles在收集后广播EnergyShardCountChanged。声音控制器只订阅这些结果，不重新计算游戏规则。")
add_code(doc, "代码8-2  订阅玩家声音事件", r'''
playerMotor = FindFirstObjectByType<PlayerMotor>();
if (playerMotor != null)
{
    playerMotor.Jumped += OnPlayerJumped;
    playerMotor.Landed += OnPlayerLanded;
    playerMotor.GlideStateChanged += OnGlideStateChanged;
}

if (playerHealth != null)
{
    playerHealth.HealthChanged += OnHealthChanged;
    playerHealth.Died += OnPlayerDied;
}
''')
add_body(doc, "跳跃和落地使用PlayOneShot，滑翔使用独立循环声源。角色死亡时先停止滑翔声，再播放死亡音效，防止Game Over画面仍残留持续风声。受伤事件只有在当前生命值低于上一次且仍大于0时播放Hurt，生命归零单独播放Death。")
add_code(doc, "代码8-3  按移动状态控制脚步间隔", r'''
bool isWalking = playerBody != null &&
    playerPhysicsCheck != null &&
    playerPhysicsCheck.IsGrounded &&
    Mathf.Abs(playerBody.velocity.x) > 0.1f;

if (!isWalking)
{
    footstepTimer = 0f;
    return;
}

footstepTimer -= Time.deltaTime;
if (footstepTimer <= 0f)
{
    PlayOneShot(playerFootstep, 0.35f);
    footstepTimer = 0.32f;
}
''')
add_body(doc, "当前脚步不使用Animation Event，而是检查接地状态和水平速度。优点是实现直观且不需要修改已有Animation Clip；限制是声音节奏不一定精确对应左右脚。若以后角色步态更复杂，可改用动画事件，但应保证事件只负责通知，不在Clip中写入完整音频逻辑。")
add_body(doc, "BindUIControls会查找场景中的Button和Dropdown，为它们添加统一确认声。ResumeButton不在通用按钮列表中重复绑定，因为ResumeGame还会触发PauseChanged；这样可以避免点击“返回游戏”时播放两次确认音。")

add_subheading(doc, "五、为交互对象广播声音事件")
add_body(doc, "Guide、Mailbox与机械鸟原本已经有明确的状态切换点，因此只需增加简短事件。Guide在第一次进入范围时广播Greeted，每句对话广播DialogueLineChanged；Mailbox完成投递后广播Delivered；机械鸟进入Attack时广播AttackStarted。")
add_code(doc, "代码8-4  功能脚本只广播已发生的状态", r'''
// Mailbox完成一次性投递
hasDelivered = true;
animator.SetTrigger(Deliver);
Delivered?.Invoke(this);

// Automaton Bird锁定攻击位置并进入Attack
attackTarget = playerPosition;
ChangeState(BirdState.Attack);
AttackStarted?.Invoke(this);
''')
add_body(doc, "事件中传回当前对象this，使声音控制器能够读取transform并在正确位置播放。功能脚本不引用AudioClip，也不决定音量；更换声音只需修改GameCanvas上的字段，不会影响邮箱或敌人的玩法逻辑。")

add_subheading(doc, "六、播放一次性空间音效")
add_body(doc, "Guide、Mailbox、机械鸟与Spike使用空间一次性声音。GameAudioController在事件发生位置创建临时对象，添加Audio Source并播放；等待AudioClip时长后再销毁临时对象。等待使用WaitForSecondsRealtime，所以暂停菜单把Time.timeScale设为0时，临时声音对象仍能正常清理。")
add_code(doc, "代码8-5  在事件对象位置播放空间音效", r'''
private void PlayWorldSound(AudioClip clip, Transform source, float volume)
{
    if (clip == null || source == null) return;

    GameObject soundObject = new GameObject("Temporary World Sound");
    soundObject.transform.position = source.position;

    AudioSource audioSource = CreateSource(soundObject, false, 0.8f);
    audioSource.clip = clip;
    audioSource.volume = volume;
    audioSource.Play();

    StartCoroutine(
        DestroySoundAfterPlaying(soundObject, clip.length));
}
''')
add_body(doc, "这种写法适合数量较少、时长很短的教学项目。若以后关卡中大量对象高频触发声音，应改为Audio Source对象池，避免频繁创建和销毁GameObject。")

add_subheading(doc, "七、控制vent、BlowMachine与Fan循环声")
add_body(doc, "循环机关必须有稳定的开始和结束信号。VentTrap在进入Active并开启DamageArea时广播ActiveChanged(true)，关闭伤害区时广播false；BlowMachineController每次切换风级时广播WindStateChanged；Fan没有独立脚本事件，因此GameAudioController读取Animator当前是否处于Active。")
add_code(doc, "代码8-6  根据vent状态播放或停止循环", r'''
private void OnVentActiveChanged(VentTrap source, bool isActive)
{
    if (!ventSources.TryGetValue(source, out AudioSource audioSource))
        return;

    if (isActive && ventActiveLoop != null)
        audioSource.Play();
    else
        audioSource.Stop();
}
''')
add_body(doc, "每个vent与BlowMachine都拥有独立Audio Source，并通过Dictionary按组件找到对应声源。多个机关同时存在时，一个机关停止不会误停另一个机关的循环声。")
add_code(doc, "代码8-7  用同一风声表现弱风和强风", r'''
private void SetWindSound(AudioSource source, bool isHeavyWind)
{
    if (blowMachineWindLoop == null) return;

    source.pitch = isHeavyWind ? 1f : 0.78f;
    source.volume = isHeavyWind ? 0.55f : 0.25f;

    if (!source.isPlaying)
        source.Play();
}
''')
add_body(doc, "当前只实装一首BlowMachine循环音。弱风降低音高与音量，大风恢复正常音高并提高音量，使玩家无需增加第二个AudioClip也能听出风级变化。需要注意，音高变化过大会让同一材质听起来像完全不同的装置，因此这里只做小幅调整。")
add_body(doc, "Fan通过Animator状态名Active控制声音。该方法适合当前只有一个Fan的场景；若后续增加多个风扇或需要精确同步启停帧，应为Fan增加独立控制脚本与ActiveChanged事件，而不是继续用GameObject.Find查找名称。")

add_subheading(doc, "八、理解2D声音与空间声音的参数")
add_table(doc, "表8-16  当前Audio Source播放参数", ["声音类型", "Spatial Blend", "音量起始值", "说明"], [
    ["BGM", "0", "0.45", "全局2D，不随摄像机距离改变"],
    ["UI确认", "0", "PlayOneShot 0.55", "所有菜单与下拉选择统一反馈"],
    ["滑翔", "0", "0.40", "角色关键状态，保持稳定可听"],
    ["Guide", "0.8", "0.55", "从NPC位置播放"],
    ["机械鸟警觉/攻击", "0.8", "0.90", "高优先级危险提示"],
    ["Spike", "0.8", "0.80", "位置明确的一次性机关声"],
    ["vent/BlowMachine", "0.85", "0.50左右", "距离越远越弱的循环声"],
    ["Fan", "0.75", "0.25", "低优先级背景机关"],
], widths=[4.0, 3.0, 3.7, 5.9])
add_body(doc, "空间声源统一使用Linear Rolloff，Min Distance为2，Max Distance为18。这些数值是当前关卡的起始配置，不是固定标准。若镜头拉远、场景尺度改变或机关密集，应重新根据可见范围和移动速度试听。")

add_subheading(doc, "九、连接设置界面的全局音量")
add_body(doc, "第九章的SettingsMenu把MusicVolumeSlider的0至1数值写入AudioListener.volume，并保存到PlayerPrefs的MusicVolume。虽然字段名和界面文字称为音乐音量，但当前实现实际控制所有声音，包括BGM、UI、玩家和机关。教材必须明确这一点，避免把它误写成只控制Music分组。")
add_code(doc, "代码8-8  当前工程的全局音量保存", r'''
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
add_body(doc, "如果后续需要分别调节Music、SFX和UI，应创建Audio Mixer与对应Mixer Group，把各Audio Source输出到正确分组，再把滑块映射到公开的分贝参数。这个方案属于后续扩展，不是当前工程已经完成的内容。")

add_subheading(doc, "十、取消订阅并完成运行测试")
add_body(doc, "GameAudioController在OnDestroy中移除Button、Dropdown和所有玩法事件监听。场景切换时旧控制器销毁，如果不取消订阅，静态事件或长期存在对象可能保留失效引用，导致重复播放或MissingReferenceException。")
add_table(doc, "表8-17  声音系统核心测试用例", ["编号", "操作", "预期声音", "重点检查"], [
    ["1", "启动StartMenu", "菜单BGM循环", "只播放一份，无重复声源"],
    ["2", "点击按钮并调整Dropdown", "统一UI确认声", "ResumeButton不重复播放"],
    ["3", "进入SampleScene", "菜单BGM停止，关卡BGM开始", "场景切换自然"],
    ["4", "移动、跳跃并落地", "脚步、Jump、Land", "脚步只在地面移动时出现"],
    ["5", "起跳后重新按住Space", "滑翔循环开始", "松开、耗尽或落地立即停止"],
    ["6", "收集EnergyShard", "Collect音效一次", "对象延迟销毁期间不重复结算"],
    ["7", "接近Guide并逐句对话", "打招呼和每句Speak", "声音来自Guide位置"],
    ["8", "向Mailbox投递", "Complete一次", "Delivered后重复E无声音"],
    ["9", "进入机械鸟范围并触发攻击", "Alert后播放Attack", "空间距离与状态同步"],
    ["10", "观察Spike和vent周期", "Spike一次声；vent Active循环", "DamageArea结束时循环停止"],
    ["11", "观察BlowMachine强弱风", "同一循环声音量与音高改变", "状态切换不中断或叠加"],
    ["12", "观察Fan Active/Shutdown", "Active播放，Shutdown停止", "状态名拼写正确"],
    ["13", "调整设置音量并重新运行", "全部声音同步改变并保存", "明确当前是全局音量"],
], widths=[1.3, 5.2, 4.5, 5.6])

add_subheading(doc, "十一、排查常见声音问题")
add_table(doc, "表8-18  常见问题与排查顺序", ["现象", "优先检查", "处理方法"], [
    ["完全没有BGM", "GameAudioController与Background Music字段", "确认组件挂在当前场景Canvas并指定AudioClip"],
    ["第一次播放后才有声音", "AudioClip导入、AudioListener与场景初始化", "确认监听器有效，等待Unity完成导入并重新运行"],
    ["同一按钮响两次", "重复监听或PauseChanged", "只保留一个绑定入口，ResumeButton跳过通用绑定"],
    ["滑翔声落地后不停", "GlideStateChanged(false)", "检查落地、松键和能量耗尽都调用SetGliding(false)"],
    ["多个vent互相停止", "是否共用一个Audio Source", "为每个VentTrap建立独立字典映射"],
    ["空间声音忽远忽近", "Spatial Blend与Min/Max Distance", "根据镜头和关卡尺度重新试听"],
    ["Fan无声音", "对象名称和Animator状态名", "确认对象名为Fan，状态名为Active"],
    ["设置滑块只想调音乐却影响全部", "AudioListener.volume", "当前是全局音量；分组控制需后续Audio Mixer"],
], widths=[4.2, 5.6, 6.8])

# 项目实训
add_task(doc, "【项目实训】")
add_task(doc, "《星跃邮差》声音设计与Unity实装复现")
add_body(doc, "以当前StartMenu和SampleScene为基础，完整复现两首BGM、玩家动作、交互、机械鸟和机关声音。实训成果既要说明声音为何这样设计，也要证明事件触发、空间层级、循环停止和音量保存能够正常运行。")
add_table(doc, "表8-19  项目实训任务书", ["任务模块", "主要任务", "必备成果"], [
    ["声音规划", "整理玩法事件、优先级与五类声音母题", "声音需求表与设计说明"],
    ["素材准备", "选择两首BGM和每类一首功能音效", "WAV资源、命名目录与备份"],
    ["Unity实现", "配置GameAudioController与事件", "可运行的两个场景"],
    ["空间与循环", "验证机关距离衰减和停止条件", "测试记录与问题截图"],
    ["设置与边界", "验证全局音量并说明Audio Mixer扩展", "设置结果与实现边界说明"],
], widths=[3.8, 7.2, 5.6])
add_step(doc, 1, "根据表8-2和表8-3写出当前关卡的声音需求表，标记最高优先级、循环声音与静音时的视觉替代。")
add_step(doc, 2, "整理Assets/Art/Audio目录，核对48 kHz、16-bit、Stereo WAV规格，并在Audio_Catalog.csv中记录用途与播放方式。")
add_step(doc, 3, "在StartMenuCanvas与GameCanvas上配置GameAudioController，按表8-15完成全部AudioClip字段。")
add_step(doc, 4, "检查PlayerMotor、PlayerHealth、PlayerCollectibles、GuideInteraction、Mailbox、AutomatonBirdController和机关脚本的事件是否在正确状态广播。")
add_step(doc, 5, "完成表8-17的13条运行路径，至少录制一次BGM、一次滑翔循环、一次机械鸟警觉与攻击、一次vent周期和一次邮箱投递。")
add_step(doc, 6, "分别用正常音量、低音量和静音测试。记录被BGM遮蔽、循环未停止、重复播放、距离衰减不合适等问题，并完成复测。")
add_step(doc, 7, "整理提示词、原始副本位置、Unity工作副本、事件映射、Inspector配置和测试证据，形成可追溯的声音成果包。")
add_figure_placeholder(doc, "图8-6  项目实训成果包结构", "中心为可运行的StartMenu与SampleScene，周围连接声音需求表、AI提示词、WAV原始副本、Unity AudioClip、GameAudioController、事件脚本和测试记录。", "使用统一文件夹名称和箭头表示依赖关系，明确区分原始副本、工程工作副本与运行证据。")
add_table(doc, "表8-20  项目实训提交材料清单", ["材料", "最低要求", "自检"], [
    ["声音设计说明", "包含母题、优先级、两首BGM和单音效选择理由", "□"],
    ["音频资源", "命名规范、目录清楚、规格一致、原始副本可恢复", "□"],
    ["Unity实现", "两个场景控制器与全部事件触发正确", "□"],
    ["循环与空间", "滑翔和机关能停止，敌人和机关有距离衰减", "□"],
    ["试听记录", "正常、低音量、静音和多声源重叠均有结果", "□"],
    ["AI与合规记录", "保留提示词、人工筛选、原创或许可说明", "□"],
], widths=[4.0, 10.8, 1.8])
add_table(doc, "表8-21  项目实训评价建议", ["评价维度", "权重", "优秀表现"], [
    ["声音设计", "30%", "每个声音职责明确，母题统一，关键提示层级清楚"],
    ["资源规范", "15%", "格式、命名、目录、备份和记录完整"],
    ["Unity实现", "30%", "事件、一次性与循环播放稳定，无重复和残留"],
    ["空间与混音", "15%", "距离衰减自然，多声源重叠仍能辨认重点"],
    ["测试与AI协作", "10%", "提示词、人工筛选、边界测试和复测证据清楚"],
], widths=[4.2, 2.4, 10.0])

add_label(doc, "【课后思考】")
add_body(doc, "1. 为什么主菜单BGM和游戏内BGM不能只通过改变音量来区分？", no_indent=True)
add_body(doc, "2. 当前工程为何让同类功能只使用一首音效？以后增加随机变体时要防止哪些问题？", no_indent=True)
add_body(doc, "3. 为什么滑翔、vent与Fan必须同时设计开始条件和停止条件？", no_indent=True)
add_body(doc, "4. 事件驱动播放声音相比在GameAudioController中重复判断玩法状态有什么优势？", no_indent=True)
add_body(doc, "5. 当前音量滑块为什么会同时影响音乐和音效？若要分别控制，应修改哪些资源和代码？", no_indent=True)
add_body(doc, "6. 当BGM、机械鸟警觉和机关循环同时出现时，应优先通过哪些方式解决遮蔽，而不是简单提高所有音量？", no_indent=True)

doc.save(OUTPUT)
print(OUTPUT)
