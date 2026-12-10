from pathlib import Path
import json,re,runpy

BASE=Path(__file__).parent
state=runpy.run_path(str(BASE/'compare.py'))
catalog=state['catalog'];actual=state['actual'];ext=state['ext'];norm=state['norm'];table=state['table']
proposal=json.loads(json.dumps(catalog,ensure_ascii=False))
proposal={int(k):v for k,v in proposal.items()}
for ch,obj in proposal.items():
    obj['title']=re.sub(r'^(项目[一二三四五六七八九十]+)\s*',r'\1 ',obj['title'])
    for t in obj['tasks']:
        t['children']=[re.sub(r'^[一二三四五六七八九十]+、','',s) for s in t['children']]
proposal[2]['tasks']=[
    {'title':'任务一 开发环境搭建与工程配置','children':['Unity Hub安装与版本配置','Unity项目创建与基础配置','脚本编辑器配置与VS Code应用']},
    {'title':'任务二 编辑器核心操作与资源管理','children':['Unity界面布局与场景视图操作','资源导入与项目组织规范']},
    {'title':'任务三 游戏对象与组件系统','children':['GameObject与场景层级组织','Transform组件与空间关系','常用核心组件的添加与配置']},
    {'title':'任务四 场景基础元素与开发规范','children':['2D场景元素与摄像机设置','预制体创建与资源复用','项目开发规范与过程记录']}]
proposal[2]['training']='Unity 2D基础场景搭建与项目规范实践'
proposal[4]['tasks'][1]['children'][1]='AI生成2D场景概念与道具资源'

# Each mapping names a proposed unit and indexes the actual sample's procedural
# headings. Those headings remain available as subordinate operations.
groups={
6:[
 ('任务一 Unity脚本基础与交互环境配置',[
  ('工程配置与脚本应用基础',[0]),
  ('游戏对象与交互组件配置',[1,2,3]),
  ('输入系统与操作映射',[4])]),
 ('任务二 核心交互逻辑与角色动画实现',[
  ('输入读取与角色移动控制',[0,2,3]),
  ('碰撞检测与跳跃滑翔实现',[1,4,5]),
  ('Animator动画状态与交互反馈',[6])]),
 ('任务三 物体交互与程序调试',[
  ('能量收集与对象状态管理',[0,1,2]),
  ('通用交互接口与场景互动',[3]),
  ('程序调试与交互功能验证',[4])])],
7:[
 ('任务一 角色行为控制与动画系统',[
  ('敌人行为类型与状态规划',[0,1]),
  ('巡逻追踪与攻击行为实现',[2,3]),
  ('Animator状态机连接与行为测试',[4,5])]),
 ('任务二 环境机关状态与交互机制',[
  ('周期机关结构与状态控制',[0,1,2,3]),
  ('方向风力与辅助机关实现',[4,5]),
  ('机关范围预览与运行验证',[6])]),
 ('任务三 NPC基础行为与交互拓展',[
  ('NPC功能定位与交互接口',[0,1]),
  ('NPC对话与随机游走行为',[2,3]),
  ('邮箱投递与交互状态验证',[4,5,6])])],
8:[
 ('任务一 游戏声音设计基础与AI辅助创意',[
  ('游戏音效、配乐与环境声的功能',[0,2,3]),
  ('声音反馈与场景听觉设计',[1,4]),
  ('AI声音提示词与素材筛选',[5,6])]),
 ('任务二 声音资源制作与导入规范',[
  ('声音资源的格式与命名规范',[0,1]),
  ('Unity声音资源导入与试听检查',[2,3,4]),
  ('声音素材来源与版本管理',[5])]),
 ('任务三 Unity音频系统与交互声音实现',[
  ('Audio Source、Audio Listener与声音控制结构',[0,1,2]),
  ('音效触发、循环播放与空间参数',[3,4,5,6,7]),
  ('音量控制与场景声音验证',[8,9,10])])],
9:[
 ('任务一 交互反馈与UI系统基础',[
  ('Canvas类型与界面层级',[0]),
  ('核心UI组件与游戏状态反馈',[2,3,4]),
  ('UI缩放布局与状态显示验证',[1,5])]),
 ('任务二 交互提示与核心功能界面实现',[
  ('通用交互信息与按键提示',[0,1]),
  ('NPC对话与警觉信息界面',[2,3]),
  ('世界空间UI与显示适配',[4])]),
 ('任务三 系统界面实现与AI辅助适配优化',[
  ('主菜单、暂停菜单与系统设置',[0,1,2,3,4]),
  ('UI输入与界面适配测试',[5,6]),
  ('AI辅助交互问题分析与优化',[7])])]
}
for ch,tasks in groups.items():
    proposal[ch]['tasks']=[]
    for i,(title,units) in enumerate(tasks):
        proposal[ch]['tasks'].append({'title':title,'children':[u for u,inds in units]})
        inds=[n for u,ids in units for n in ids]
        assert sorted(inds)==list(range(len(actual[ch]['tasks'][i]['children']))),(ch,i,inds)
proposal[6]['training']='AI辅助玩家核心交互逻辑开发'
proposal[7]['training']='角色动画与智能行为综合实践'
proposal[8]['training']='AI辅助游戏声音方案设计与Unity声音反馈实现'
proposal[9]['training']='游戏UI系统设计与界面适配实践'

cn=['一','二','三','四','五','六','七','八','九','十','十一']
text=['# AI+Unity游戏设计开发实战章节标题折衷方案','',
      '本方案供目录与样章正文统一使用。11个项目总标题保持原目录名称；任务标题保留原目录的主要教学概念，并根据现有样章调整适用范围。第六至九章将具体对象配置、参数设置和运行测试归为下一级操作内容，使目录重新围绕主题组织。',
      '', '这是可实施的标题与层级方案，原目录及11份样章文件尚未写入这些调整。','',
      '## 一 标题协调原则','',
      '1. 保持三篇、11个项目和34个任务的总体结构，项目按一至十一排列。',
      '2. 优先沿用“核心交互逻辑”“角色控制与动画”“NPC基础行为”“声音设计基础”“Unity音频系统”“交互反馈与UI”等目录主题词。',
      '3. 目录采用概括性的知识与能力标题；Lumi、机械鸟、EnergyShard、Mailbox、GameAudioController等具体对象名称放在正文操作内容中。',
      '4. 第六至九章各任务设3个概括小节，现有操作内容全部保留并归入相应小节。第二章任务二保留现有2节，其余任务一般为3节。',
      '5. “C#核心语法”“NavMesh”“Audio Mixer”“多平台适配”等不宜仅通过改标题补足；按样章实际讲授范围命名，相关延伸保留在拓展说明。',
      '6. 公共栏目统一为【项目导读】→【学习目标】→【课时建议】→任务正文→【项目实训】→【拓展练习】→【课后思考】。','',
      '## 二 第六至九章任务标题折衷对照','']
rows=[]
for ch in range(6,10):
    for i in range(3):rows.append([f'{ch}章／任务{cn[i]}',catalog[ch]['tasks'][i]['title'],actual[ch]['tasks'][i]['title'],proposal[ch]['tasks'][i]['title']])
text+=[table(['位置','原目录','当前样章','统一建议'],rows),'',
       '第七章任务二需要保留环境机关主题：该任务实际讲授地刺、喷气口、风扇和吹风装置，若继续使用“NPC基础行为与寻路”，会与正文对象不符。原目录中的NPC主题由任务三承接。','',
       '第八章AI提示词和人工筛选已经放在任务一，因此任务一保留AI辅助创意；任务二使用“制作与导入规范”，对应真实资源流程。','',
       '第九章使用“界面适配”涵盖画面比例、缩放、布局和输入测试，避免以“多平台”表述尚未完成的跨平台交互实现。','',
       '## 三 可直接采用的完整目录标题','']
for ch in range(1,12):
    if ch in [1,3,11]:
        text+=['### '+{1:'PART01 基础认知篇',3:'PART02 核心技能篇',11:'PART03 综合实战篇'}[ch],'']
    obj=proposal[ch]
    text+=['### '+obj['title'],'']
    for t in obj['tasks']:
        text+=['**'+t['title']+'**','']
        for j,s in enumerate(t['children']):text.append(f'- {cn[j]}、{s}')
        text.append('')
    text+=['**【项目实训】** '+obj['training'],'', '**【拓展练习】** '+ext[ch],'','**【课后思考】**','']

text+=['## 四 第六至九章现有内容的归属表','',
       '下表用于实施标题调整。建议小节是目录层级，右栏是当前样章中应保留的操作内容。现有操作标题可改为四级标题或步骤名称，不删除其正文、代码、表格和配图；必要时在同一任务内调整分组顺序。','']
for ch,tasks in groups.items():
    text+=['### 项目'+cn[ch-1],'']
    for i,(title,units) in enumerate(tasks):
        text+=['**'+title+'**','']
        maps=[]
        for j,(u,inds) in enumerate(units):
            maps.append([cn[j]+'、'+u,'<br>'.join(actual[ch]['tasks'][i]['children'][k] for k in inds)])
        text+=[table(['建议小节标题','当前样章对应内容'],maps),'']

text+=['## 五 第二章与第四章的调整说明','',
       '第二章保留原目录的4个任务名称，小节用语向目录靠拢。任务二仍保留2节，分别涵盖界面／场景操作和资源管理，避免只为恢复原数量而拆出内容重复的第三节。任务四的7项过程日志继续作为示例子标题，使用低于主小节的层级。','',
       '第四章任务二第二节统一为“AI生成2D场景概念与道具资源”。保留原目录“AI生成”“2D场景”“资源”的主题词，同时涵盖当前样章的场景概念、道具功能族与状态变体内容。Tilemap的具体搭建仍由第五章承接。','',
       '## 六 实训标题协调','',table(['项目','统一建议'],[[cn[c-1],proposal[c]['training']] for c in [2,6,7,8,9]]),'',
       '第六章和第八章实训名称回到原目录用语，现有内容能够支撑。第七章用“角色动画与智能行为综合实践”同时涵盖机械鸟、NPC与机关状态；第九章以“界面适配实践”对应当前完成的UI功能与多比例测试。','',
       '## 七 实施时需要同步的引用','',
       '正文落地时，除了标题本身，还应同步目录、任务导语、课时分配表、实训任务书及“本任务／前一任务”等交叉引用。第六至九章的调整涉及小节归组，不能仅批量替换标题字符串。拓展练习题名沿用现有样章，不需要另行扩写。']
path=Path(r'E:\unitywork\XingYueYouChai\教材输出\AI_Unity教材章节标题折衷方案.md')
path.write_text('\n'.join(text),encoding='utf-8')
(BASE/'proposed_titles.json').write_text(json.dumps(proposal,ensure_ascii=False,indent=2),encoding='utf-8')
print('Proposed tasks:',sum(len(o['tasks']) for o in proposal.values()))
print('Proposed subsections:',sum(len(t['children']) for o in proposal.values() for t in o['tasks']))
print('All 80 existing subsections in chapters 6-9 mapped exactly once.')
print(path)
