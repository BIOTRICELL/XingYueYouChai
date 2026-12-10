from pathlib import Path
import re,json,unicodedata

BASE=Path(__file__).parent
SRC=Path(r'E:\写教材\1007样章')
nums={'一':1,'二':2,'三':3,'四':4,'五':5,'六':6,'七':7,'八':8,'九':9,'十':10,'十一':11}
def norm(s):
    s=unicodedata.normalize('NFKC',s)
    s=re.sub(r'^[一二三四五六七八九十]+、','',s)
    return re.sub(r'\s+','',s)
catrows=json.loads((BASE/'catalog.json').read_text(encoding='utf-8'))
catalog={};order=[];cur=None;task=None
for row in catrows:
    s=row['text']
    m=re.match(r'^项目(十一|十|[一二三四五六七八九])\s*(.+)',s)
    if m:
        cur=nums[m[1]];order.append(cur);task=None
        catalog[cur]={'title':s,'tasks':[],'training':''};continue
    if cur is None:continue
    if re.match(r'^任务[一二三四]\s',s):
        task={'title':s,'children':[]};catalog[cur]['tasks'].append(task);continue
    if s.startswith('【'):
        task=None
        if s=='【项目实训】':catalog[cur]['training']=catrows[catrows.index(row)+1]['text']
        continue
    if task is not None:task['children'].append(s)

actual={};ext={}
for ch in range(1,12):
    rows=json.loads((BASE/f'ch{ch:02d}.json').read_text(encoding='utf-8'))
    obj={'title':'','tasks':[],'training':''};task=None
    for i,row in enumerate(rows):
        s=row['text'];style=row['style']
        if re.match(r'^项目(十一|十|[一二三四五六七八九])',s) and style=='项目':obj['title']=s
        if style=='任务' and re.match(r'^任务[一二三四]',s):
            task={'title':s,'children':[]};obj['tasks'].append(task)
        elif s=='【项目实训】':
            task=None
            if ch==1:obj['training']='AI辅助游戏创意生成与提示词优化'
            elif ch==2:obj['training']='Unity 2D基础场景搭建与项目规范实践'
            else:obj['training']=rows[i+1]['text']
        elif s=='【拓展练习】':ext[ch]=rows[i+1]['text']
        elif task is not None and style=='三级一、':task['children'].append(s)
    actual[ch]=obj

def taskdiff(a,b):return norm(a['title'])!=norm(b['title']) or [norm(x) for x in a['children']]!=[norm(x) for x in b['children']]
def joined(items):return '<br>'.join(items)
def clean(s):return s.replace('|','\\|')
def table(header,rows):
    return '\n'.join(['| '+' | '.join(header)+' |','| '+' | '.join(['---']*len(header))+' |']+
                     ['| '+' | '.join(clean(str(x)) for x in row)+' |' for row in rows])

out=['# 样章01至样章11与1006目录的标题差异核对','',
     '核对范围为项目总标题、任务标题、任务下的“一、二、三……”小节标题、项目实训名称和拓展练习。已读取11份样章正文及表格；空格、全角半角和目录中未写出的小节序号不计作主题差异。步骤、图题、表题、题目及学习目标条目不计入章节小节。',
     '', '核对依据：[1006改_AI+Unity游戏设计开发实战_目录.docx](E:/写教材/1006改_AI+Unity游戏设计开发实战_目录.docx)。样章位于 [1007样章](E:/写教材/1007样章)。本次仅核对，未修改原文档。',
     '', '## 1 总体结果','',
     '11个项目总标题均与目录一致。任务标题共34个，其中第六、七、八、九章的12个任务标题全部改变。目录有102个任务下小节，样章正文有145个；样章02过程日志内另外7个子标题单独列于后文，不计入这145个。',
     '', '目录实际项目顺序为：**1 → 2 → 3 → 4 → 6 → 7 → 9 → 8 → 5 → 10 → 11**。若按项目编号编排，应改为1至11顺序；项目五现放在项目八后，项目九现放在项目八前。', '']
overview=[]
for ch in range(1,12):
    ca=catalog[ch];ac=actual[ch]
    a=sum(len(t['children']) for t in ca['tasks']);b=sum(len(t['children']) for t in ac['tasks'])
    if ch in [1,3,5,10,11]:status='任务及小节标题一致'
    elif ch==2:status='4个任务名一致；任务内标题重组'
    elif ch==4:status='任务二第2小节改名'
    else:status='3个任务名全部改变，小节整体重组'
    overview.append([f'样章{ch:02d}',len(ac['tasks']),a,b,status])
out.append(table(['文档','任务数','目录小节数','样章小节数','核对结果'],overview))
out+=['','## 2 第二章的逐项差异','',
      '项目总标题及4个任务标题一致。下表按所在任务列出完整的小节对照；同一行表示同一任务，不代表其中每一项是一对一改名。','']
for i,(ca,ac) in enumerate(zip(catalog[2]['tasks'],actual[2]['tasks']),1):
    out+=['### '+ac['title'],'',table(['目录小节','样章小节'],[[joined(ca['children']),joined(ac['children'])]]),'']
    notes={1:'第1小节由“Unity Hub安装与版本选择”改为“Unity Hub安装与编辑器配置”；第3小节由通用脚本编辑器及AI辅助工具改为VS Code安装与外部编辑器绑定。第2小节一致。',
           2:'原3个小节合并重组为2个：界面布局与Scene／Game视图操作合并讲解，资源管理单列。',
           3:'原“GameObject与Transform基础”拆为对象层级与Transform两个小节；常用组件改为第3小节。“组件间通信与对象控制”不再以独立小节标题出现。',
           4:'场景元素改为2D场景搭建，预制体改为Prefab创建与复用；“项目协作与版本管理基础”改为“项目开发规范与过程记录”。'}
    out+=[notes[i],'']
out+=['### 第二章另有7个日志子标题','',
      '任务四“三、项目开发规范与过程记录”中插入了“《太空垃圾回收》Unity 2D项目开发过程记录日志示例”，其下有：项目基本信息、资源目录与命名记录、Level01场景结构记录、核心对象与组件记录、Prefab创建与复用记录、2D URP检查与问题处理记录、AI辅助记录。目录未列出这些示例子标题。它们在Word中使用Heading 1样式，自动生成目录时可能与主章节层级混淆；按内容应归属日志示例，而非新增任务。',
      '', '## 3 第四章的差异','',table(['位置','目录','样章'],[['任务二／第二小节','AI生成场景２DTilemap资源','二、AI生成场景概念与道具设计']]),'',
      '这是主题范围变化：目录强调2D Tilemap资源，样章强调场景概念与道具。其余任务、小节及项目实训名称一致。','',
      '## 4 第六至九章的完整单元对照','',
      '这4章属于任务结构重组。下表保留双方的真实标题，按任务序号并列，不能将其理解为同一主题的简单换名。','']
themes={6:'目录采用“脚本基础—核心交互—AI编程规范”，样章改为“场景与输入—角色运动与动画—收集与互动”。原第七章目录中的角色运动与Animator主题，现在集中到第六章；“镜头跟随”、AI编程与C#基础不再保留原目录中的同名独立小节。',
        7:'目录采用“角色控制与动画—NPC行为与寻路—AI智能体拓展”，样章改为“机械鸟敌人AI—周期机关与风力—NPC与投递”。样章正文明确机械鸟不使用NavMesh，因此目录中的“NavMesh寻路与追踪实现”与实际教学方案不一致。',
        8:'目录采用“声音基础—AI声音设计—Unity音频系统”，样章改为具体游戏的声音体系、资源导入和事件驱动声音实现。目录中的“Audio Mixer与场景声音层次管理”不再作为独立小节；正文明确当前工程尚未创建Mixer分组与快照，把它们列为后续扩展。',
        9:'目录采用“UI基础—核心界面—AI优化与多平台适配”，样章改为“HUD—交互提示与世界空间UI—菜单与设置”。AI检查与适配测试并入任务三的小节；不再保留原目录中同名的“AI辅助优化与多平台适配”任务。'}
for ch in range(6,10):
    out+=['### 样章%02d'%ch,'',themes[ch],'']
    for i,(ca,ac) in enumerate(zip(catalog[ch]['tasks'],actual[ch]['tasks']),1):
        out+=[table(['层级','提供的目录','样章正文'],[
            ['任务标题',ca['title'],ac['title']],
            ['全部小节',joined(ca['children']),joined(ac['children'])]]),'']

out+=['## 5 项目实训名称差异','',table(['样章','目录名称','样章实际名称'],[
    ['02',catalog[2]['training'],actual[2]['training']],
    *[[f'{ch:02d}',catalog[ch]['training'],actual[ch]['training']] for ch in range(6,10)]
]),'',
    '样章01的“AI辅助游戏创意生成与提示词优化”写在表1-10的“项目名称”中，与目录一致，但正文未另设这一名称的独立标题。样章02的实训名称同样写在表格中；其标题比目录增加“2D”。其余章节的实训名称一致。','',
    '## 6 公共栏目与拓展练习差异','',
    '全部11份样章均已包含【拓展练习】，提供的目录均未列出。若目录展示各章完整教学环节，应在【项目实训】后、【课后思考】前补列。','',
    table(['样章','新增的拓展练习题名'],[[f'{ch:02d}',ext[ch]] for ch in range(1,12)]),'',
    '另有公共栏目顺序差异：目录为【项目导读】→【课时建议】→【学习目标】，11份样章实际为【项目导读】→【学习目标】→【课时建议】。标题本身相同，顺序需要统一。','',
    '## 7 建议优先处理的目录项','',
    '1. 先修正项目五至项目九的排列顺序。',
    '2. 按最终教学方案确定第六至九章采用旧目录结构还是现有工程步骤结构，再同步全部任务及小节标题。',
    '3. 同步第二章的小节重组及第四章场景资源小节标题。',
    '4. 同步第二章、第六至九章的项目实训名称。',
    '5. 为11章补列【拓展练习】，统一学习目标与课时建议顺序。',
    '6. 第二章过程日志的Heading 1样式应与任务／小节层级区分，避免更新自动目录时多出7个同层标题。','',
    '上述“未列为独立标题”只说明目录结构差异；除已明确引用的NavMesh与Audio Mixer实现边界外，不据此认定正文完全未讲解相关知识。']

target=ROOT=Path(r'E:\unitywork\XingYueYouChai\教材输出\样章01至11与1006目录标题差异核对.md')
target.parent.mkdir(exist_ok=True)
target.write_text('\n'.join(out),encoding='utf-8')
summary={'order':order,'catalog_tasks':sum(len(x['tasks']) for x in catalog.values()),'actual_tasks':sum(len(x['tasks']) for x in actual.values()),
         'changed_task_titles':sum(norm(c['title'])!=norm(a['title']) for ch in range(1,12) for c,a in zip(catalog[ch]['tasks'],actual[ch]['tasks'])),
         'catalog_subsections':sum(len(t['children']) for x in catalog.values() for t in x['tasks']),
         'actual_subsections':sum(len(t['children']) for x in actual.values() for t in x['tasks']),
         'main_titles_equal':all(norm(catalog[ch]['title'])==norm(actual[ch]['title']) for ch in range(1,12)),
         'training_differences':[ch for ch in range(1,12) if norm(catalog[ch]['training'])!=norm(actual[ch]['training'])]}
assert summary['main_titles_equal']
assert summary['catalog_tasks']==summary['actual_tasks']==34
assert summary['changed_task_titles']==12
assert summary['catalog_subsections']==102 and summary['actual_subsections']==145
for ch in [1,3,5,10,11]:
    assert all(not taskdiff(c,a) for c,a in zip(catalog[ch]['tasks'],actual[ch]['tasks']))
assert sum(taskdiff(c,a) for c,a in zip(catalog[4]['tasks'],actual[4]['tasks']))==1
(BASE/'summary.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(summary,ensure_ascii=False,indent=2))
print(target)
