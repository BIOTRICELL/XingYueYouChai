from copy import deepcopy
from pathlib import Path
import re
import zipfile

from docx import Document
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Pt
from docx.text.paragraph import Paragraph

ROOT=Path('E:/unitywork/XingYueYouChai')
SRC=Path('E:/写教材/样章05~11')
OUT=ROOT/'教材输出'
REF=Document('E:/写教材/0831样章/样章01.docx')
OUT.mkdir(exist_ok=True)

FILES={
    '六':'项目六_AI辅助游戏交互逻辑开发_工程配置版.docx',
    '七':'项目七_游戏角色控制与智能行为设计_工程配置版.docx',
    '八':'项目八_AI辅助游戏声音设计与Unity音频实现_工程配置版.docx',
    '九':'项目九_游戏UI交互与用户界面设计_工程配置版.docx',
}

EXERCISES={
    '六':(
        '输入与交互的异常路径复测',
        '在已完成的移动、滑翔、拾取和交互功能基础上，设计一组容易暴露输入时序问题的测试路径。每项判断以Unity运行结果和Console记录为准。',
        [
            '复制SampleScene作为练习场景，记录PlayerInputReader、PlayerMotor、EnergyShard和PlayerInteractor的关键Inspector参数。',
            '分别测试落地前后快速按Space、按住Space不松开、能量耗尽后继续滑翔，并记录角色状态与能量条变化。',
            '在两个可交互对象距离接近的位置连续按E，核对最近目标选择、交互提示和一次性触发规则。',
            '把一次异常现象写成“前置条件—操作—预期—实际—可能原因”，请AI提出排查顺序，再逐项验证。',
            '只修改一个输入或交互参数，重跑原用例和正常操作路径，比较修复前后的证据。',
        ],
        '提交练习场景、输入与交互测试表、Console或运行截图，以及一份说明修改依据和回归结果的简短报告。'
    ),
    '七':(
        '机械鸟与环境机关的组合挑战',
        '利用工程中的Automaton Bird、Spike、vent、Fan或BlowMachine制作一段短路线，让玩家能识别危险状态、选择行动时机并到达安全落点。',
        [
            '复制现有场景，先画出玩家路线、机械鸟巡逻范围和一个机关的安全窗口，标出可以等待的位置。',
            '放置机械鸟与机关，核对Collider2D、Trigger、Animator状态和脚本引用，确认没有将装饰物误设为伤害区。',
            '测试Patrol、Alert、Chase、Attack及返回Patrol的状态序列，同时记录机关启动、保持和停止的时点。',
            '邀请至少3名同学试玩，记录他们首次发现危险提示的时刻、失败位置和是否理解下一步动作。',
            '依据观察只调整一项提示或参数，复测后说明挑战是否更清楚，以及是否产生新的无解路径。',
        ],
        '提交场景、状态与路线标注图、完整状态序列测试记录、试玩观察表和修改前后对照。'
    ),
    '八':(
        '交互音效的优先级与停播验证',
        '在《星跃邮差》的一段连续玩法中，让BGM、滑翔、风区、机械鸟和投递音效按事件正确播放，并检查声音之间的遮蔽与重复。',
        [
            '从Audio_Catalog选取本练习所需音源，记录文件路径、用途、循环方式和AudioSource归属。',
            '设计一条“菜单进入—滑翔—经过风区—机械鸟警觉—邮箱投递—暂停返回”的固定测试路径。',
            '逐节点记录声音的开始、停止、音量和空间位置；特别检查离开风区、停止滑翔和退出场景后的循环音。',
            '在正常音量、低音量和静音三种设置下复测，记录被BGM遮蔽或重复播放的事件。',
            '选择一处问题调整音量、衰减或事件绑定，再沿同一路径复测，说明为何采纳该修改。',
        ],
        '提交声音事件清单、固定路径录屏或录音、问题与复测表，以及最终的AudioSource配置截图。'
    ),
    '九':(
        '多屏幕比例下的界面复核',
        '使用现有StartMenu与SampleScene界面，检查菜单、HUD、世界空间提示和暂停设置在不同画面比例下是否清楚且可操作。',
        [
            '建立16:9、4:3和超宽三种Game视图比例，记录Canvas Scaler、锚点与Sorting Order的当前设置。',
            '从StartMenu进入SampleScene，依次观察生命、滑翔能量、碎片计数、交互提示、NPC对话和机械鸟警觉提示。',
            '在每种比例下打开暂停与设置界面，验证按钮焦点、返回路径、时间恢复和长文本显示。',
            '对裁切、重叠或提示偏离目标的问题保存同一状态的前后截图，并写出锚点或布局修改依据。',
            '请另一名同学按测试表复核，确认三个比例下的核心操作均可完成。',
        ],
        '提交三种比例的界面截图、交互流程测试表、问题与修改记录，以及最终Canvas层级和关键Inspector配置。'
    ),
}

def first(prefix):
    return next(p for p in REF.paragraphs if p.text.startswith(prefix))

TEMPLATES={
    'part':first('PART01'), 'project':first('项目一'), 'task':first('任务一'),
    'sub':next(p for p in REF.paragraphs if p.style.name=='三级一、'),
    'caption':next(p for p in REF.paragraphs if p.style.name=='图样式'),
    'exp_head':first('【拓展练习】'), 'exp_title':first('小型游戏创意的可行性预演'),
    'exp_intro':first('在项目实训形成游戏概念方案的基础上'),
    'exp_req':first('练习要求：'), 'exp_step':first('1.从自己的游戏概念方案中'),
    'exp_result':first('成果要求：'), 'exp_outcome':first('提交“游戏创意可行性分析表”'),
}

def set_ppr(target, template):
    style_name=target.style.name
    old=target._p.pPr
    if old is not None: target._p.remove(old)
    if template._p.pPr is not None:
        target._p.insert(0,deepcopy(template._p.pPr))
    # Style IDs differ by chapter; resolve by the target document's style name.
    target.style=style_name

def set_songti(run, clear_size=True, clear_bold=False):
    run.font.name='宋体'
    if clear_size: run.font.size=None
    if clear_bold: run.bold=None
    rpr=run._element.get_or_add_rPr()
    fonts=rpr.rFonts
    if fonts is None:
        fonts=OxmlElement('w:rFonts')
        rpr.insert(0,fonts)
    for key in ('ascii','hAnsi','eastAsia','cs'):
        fonts.set(qn('w:'+key),'宋体')

def clone_style(target_style, ref_style):
    for tag in ('pPr','rPr'):
        old=target_style._element.find(qn('w:'+tag))
        if old is not None: target_style._element.remove(old)
        src=ref_style._element.find(qn('w:'+tag))
        if src is not None: target_style._element.append(deepcopy(src))

def set_fill(cell, value):
    tcpr=cell._tc.get_or_add_tcPr()
    shd=tcpr.find(qn('w:shd'))
    if shd is None:
        shd=OxmlElement('w:shd');tcpr.append(shd)
    shd.set(qn('w:fill'),value)

def set_borders(table):
    tblpr=table._tbl.tblPr
    borders=tblpr.find(qn('w:tblBorders'))
    if borders is None:
        borders=OxmlElement('w:tblBorders');tblpr.append(borders)
    for side in ('top','bottom','left','right','insideH','insideV'):
        edge=borders.find(qn('w:'+side))
        if edge is None:
            edge=OxmlElement('w:'+side);borders.append(edge)
        for key,value in [('val','single'),('sz','4'),('color','000000')]:
            edge.set(qn('w:'+key),value)

def normalize_tables(doc):
    for table in doc.tables:
        is_data=len(table.columns)>=2 and len(table.rows)>=2
        if is_data: set_borders(table)
        for ri,row in enumerate(table.rows):
            for cell in row.cells:
                set_fill(cell,'BEBEBE' if is_data and ri==0 else 'FFFFFF')
                cell.vertical_alignment=WD_CELL_VERTICAL_ALIGNMENT.CENTER
                for p in cell.paragraphs:
                    if is_data:
                        p.paragraph_format.space_before=Pt(0)
                        p.paragraph_format.space_after=Pt(0)
                    for run in p.runs:
                        if run.font.name=='Consolas': continue
                        set_songti(run)
                        if is_data and ri==0: run.bold=True

def copy_chrome(doc):
    src=REF.sections[0]
    for sec in doc.sections:
        for prop in ('page_width','page_height','top_margin','bottom_margin','left_margin','right_margin','header_distance','footer_distance'):
            setattr(sec,prop,getattr(src,prop))
        for kind in ('header','footer'):
            parent=getattr(sec,kind)._element
            for child in list(parent): parent.remove(child)
        hp=sec.header.add_paragraph()
        hp.style=doc.styles['Header']
        hpr=hp._p.get_or_add_pPr()
        border=OxmlElement('w:pBdr')
        edge=OxmlElement('w:bottom')
        for key,value in [('val','single'),('color','000000'),('sz','4'),('space','0')]:
            edge.set(qn('w:'+key),value)
        border.append(edge);hpr.append(border)
        fp=sec.footer.add_paragraph()
        fp.style=doc.styles['Footer']
        fp.alignment=WD_ALIGN_PARAGRAPH.CENTER
        for kind,value in [('begin',None),(None,' PAGE '),('separate',None),(None,'1'),('end',None)]:
            run=fp.add_run()
            run.font.name='Times New Roman';run.font.size=Pt(9)
            if kind:
                field=OxmlElement('w:fldChar');field.set(qn('w:fldCharType'),kind)
                run._r.append(field)
            elif value==' PAGE ':
                instr=OxmlElement('w:instrText')
                instr.set('{http://www.w3.org/XML/1998/namespace}space','preserve')
                instr.text=value;run._r.append(instr)
            else:
                run.text=value

def make_paragraph(template,text):
    el=deepcopy(template._p)
    p=Paragraph(el,template._parent)
    if p.runs:
        p.runs[0].text=text
        for run in p.runs[1:]: run.text=''
    else:
        set_songti(p.add_run(text))
    return el

def add_expansion(doc,chapter):
    if any(p.text.strip()=='【拓展练习】' for p in doc.paragraphs):
        raise RuntimeError('expansion already exists')
    target=next(p._p for p in doc.paragraphs if p.text.strip()=='【课后思考】')
    title,intro,steps,outcome=EXERCISES[chapter]
    parts=[('【拓展练习】',TEMPLATES['exp_head']),
           (title,TEMPLATES['exp_title']),
           (intro,TEMPLATES['exp_intro']),
           ('练习要求：',TEMPLATES['exp_req'])]
    parts.extend((f'{i}.{s}',TEMPLATES['exp_step']) for i,s in enumerate(steps,1))
    parts.extend([('成果要求：',TEMPLATES['exp_result']),
                  (outcome,TEMPLATES['exp_outcome'])])
    for text,template in parts:
        target.addprevious(make_paragraph(template,text))

def normalize_paragraphs(doc):
    for p in doc.paragraphs:
        if not p.text.strip(): continue
        if p.text.strip()=='【项目实训】':
            p.style=doc.styles['任务']
        name=p.style.name
        if name=='项目':
            set_ppr(p,TEMPLATES['part' if p.text.startswith('PART') else 'project'])
            p.alignment=WD_ALIGN_PARAGRAPH.CENTER
        elif name=='任务':
            set_ppr(p,TEMPLATES['task'])
            p.alignment=WD_ALIGN_PARAGRAPH.CENTER
        elif name=='三级一、': set_ppr(p,TEMPLATES['sub'])
        elif name=='图样式': set_ppr(p,TEMPLATES['caption'])
        elif p.text.startswith(('【项目导读】','【学习目标】','【课时建议】','【课后思考】')):
            try: set_ppr(p,first(p.text[:p.text.index('】')+1]))
            except (StopIteration,ValueError): pass
        for run in p.runs:
            set_songti(run,clear_size=True,clear_bold=name in ('项目','任务','三级一、'))
    for p in doc.paragraphs:
        if p.text.startswith('PART02核心技能篇'):
            if p.runs: p.runs[0].text=p.runs[0].text.replace('PART02核心技能篇','PART02 核心技能篇')

for chapter,filename in FILES.items():
    doc=Document(SRC/filename)
    for name in ('项目','任务','三级一、','Normal','图样式'):
        clone_style(doc.styles[name],REF.styles[name])
    normalize_paragraphs(doc)
    normalize_tables(doc)
    copy_chrome(doc)
    add_expansion(doc,chapter)
    out=OUT/filename.replace('_工程配置版.docx','_样章格式版.docx')
    doc.save(out)
    with zipfile.ZipFile(out) as z:
        if z.testzip(): raise RuntimeError('corrupt docx: '+str(out))
    chk=Document(out)
    if sum(p.text.strip()=='【拓展练习】' for p in chk.paragraphs)!=1:
        raise RuntimeError('wrong expansion count')
    print(out, 'paragraphs',len(chk.paragraphs),'tables',len(chk.tables))
