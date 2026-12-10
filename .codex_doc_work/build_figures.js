const fs = require('fs');
const path = require('path');
const sharp = require('sharp');

const outDir = path.resolve('.codex_doc_work/figures');
fs.mkdirSync(outDir, {recursive:true});
const W=1600,H=700;
const C={ink:'#26343d',muted:'#64727b',line:'#aebbc2',blue:'#3e7599',pale:'#e4f0f6',light:'#f5f7f8',white:'#ffffff',gray:'#e9ecee'};
const esc=s=>String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&apos;'}[c]));
const lines=(s,max=11)=>{
  if(Array.isArray(s)) return s;
  const v=String(s).split('/');
  if(v.length>1) return v;
  let a=[],t=''; for(const ch of v[0]){t+=ch;if(t.length>=max){a.push(t);t='';}} if(t)a.push(t); return a;
};
function txt(x,y,s,size=34,color=C.ink,anchor='middle',weight=500){return `<text x="${x}" y="${y}" text-anchor="${anchor}" fill="${color}" font-family="Microsoft YaHei,SimHei,Noto Sans CJK SC,sans-serif" font-size="${size}" font-weight="${weight}">${esc(s)}</text>`}
function label(x,y,s,size=34,color=C.ink,lh=47){let ls=lines(s,13),start=y-(ls.length-1)*lh/2;return ls.map((v,i)=>txt(x,start+i*lh,v,size,color)).join('')}
function rect(x,y,w,h,fill=C.white,stroke=C.line,r=18){return `<rect x="${x}" y="${y}" width="${w}" height="${h}" rx="${r}" fill="${fill}" stroke="${stroke}" stroke-width="3"/>`}
function arrow(x1,y1,x2,y2,color=C.blue){return `<line x1="${x1}" y1="${y1}" x2="${x2}" y2="${y2}" stroke="${color}" stroke-width="5" marker-end="url(#arr)"/>`}
function pathArrow(d,color=C.blue){return `<path d="${d}" fill="none" stroke="${color}" stroke-width="5" marker-end="url(#arr)"/>`}
function box(x,y,w,h,title,sub='',accent=false){return rect(x,y,w,h,accent?C.pale:C.white,accent?C.blue:C.line)+label(x+w/2,y+58,title,35,C.ink)+ (sub?label(x+w/2,y+h-36,sub,25,C.muted,33):'')}
function base(id,title,note='教学示意'){return `<svg xmlns="http://www.w3.org/2000/svg" width="${W}" height="${H}" viewBox="0 0 ${W} ${H}"><defs><marker id="arr" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="10" markerHeight="10" orient="auto-start-reverse"><path d="M 0 0 L 10 5 L 0 10 z" fill="${C.blue}"/></marker></defs><rect width="1600" height="700" fill="white"/><rect x="2" y="2" width="1596" height="696" fill="none" stroke="${C.line}" stroke-width="3"/>${txt(55,62,`《星跃邮差》 · ${title}`,34,C.ink,'start',600)}${txt(1545,62,note,25,C.muted,'end',400)}<line x1="55" y1="85" x2="1545" y2="85" stroke="${C.line}" stroke-width="2"/>`}
function end(){return '</svg>'}

function flow(spec){let ss=base(spec.id,spec.title,spec.note||'流程示意');const a=spec.steps,n=a.length,cols=n<=5?n:Math.ceil(n/2),rows=n<=5?1:2,gap=30,w=(1460-(cols-1)*gap)/cols,h=150;
  const coords=[];
  a.forEach((step,i)=>{const row=i<cols?0:1,col=row?2*cols-1-i:i,x=70+col*(w+gap),y=row?430:215;coords.push({x,y});ss+=box(x,y,w,h,`${String(i+1).padStart(2,'0')}  ${step}`, '',i===0||i===n-1);});
  for(let i=0;i<n-1;i++){const p=coords[i],q=coords[i+1]; if(p.y===q.y){ss+=arrow(p.x+(q.x>p.x?w:0),p.y+h/2,q.x+(q.x>p.x?0:w),q.y+h/2)}else{ss+=pathArrow(`M ${p.x+w/2} ${p.y+h} L ${q.x+w/2} ${q.y-10}`)}}
  if(spec.footer)ss+=txt(800,646,spec.footer,26,C.muted);return ss+end();}
function hub(spec){let ss=base(spec.id,spec.title,spec.note||'结构示意'),items=spec.items;ss+=box(570,284,460,150,spec.center,spec.sub||'',true);let pos=[[65,155],[65,360],[1145,155],[1145,360],[370,520],[815,520],[370,125],[815,125]];items.forEach((v,i)=>{let [x,y]=pos[i],w=i<4?390:360,h=100;ss+=box(x,y,w,h,v,'',false);let x1=x+w/2,y1=y+h/2;ss+=arrow(x1,y1,800,359,C.line)});if(spec.footer)ss+=txt(800,659,spec.footer,25,C.muted);return ss+end()}
function loop(spec){let ss=base(spec.id,spec.title,spec.note||'闭环示意'),a=spec.steps,n=a.length,cx=800,cy=365,rx=580,ry=210,coords=[];a.forEach((v,i)=>{let theta=-Math.PI/2+i*2*Math.PI/n,x=cx+rx*Math.cos(theta),y=cy+ry*Math.sin(theta);coords.push([x,y]);});coords.forEach(([x,y],i)=>{let q=coords[(i+1)%n];ss+=arrow(x+(q[0]-x)*0.18,y+(q[1]-y)*0.18,q[0]-(q[0]-x)*0.18,q[1]-(q[1]-y)*0.18,C.line)});a.forEach((v,i)=>{let [x,y]=coords[i];ss+=box(x-160,y-48,320,96,v,'',i===0)});ss+=box(600,318,400,94,spec.center||'记录 → 验证 → 决定','',true);return ss+end()}
function timeline(spec){let ss=base(spec.id,spec.title,spec.note||'时间轴示意'),a=spec.steps,n=a.length,x0=125,x1=1475,y=405;ss+=`<line x1="${x0}" y1="${y}" x2="${x1}" y2="${y}" stroke="${C.blue}" stroke-width="8" marker-end="url(#arr)"/>`;a.forEach((v,i)=>{let x=x0+i*(x1-x0)/(n-1),up=i%2===0,by=up?205:490;ss+=`<circle cx="${x}" cy="${y}" r="15" fill="${C.blue}"/>`;ss+=`<line x1="${x}" y1="${y}" x2="${x}" y2="${up?by+100:by}" stroke="${C.line}" stroke-width="3"/>`;ss+=box(x-118,by,236,100,v,'',i===0||i===n-1)});if(spec.footer)ss+=txt(800,659,spec.footer,26,C.muted);return ss+end()}
function wireframe(spec){let ss=base(spec.id,spec.title,spec.note||'版式示意');ss+=rect(95,120,1410,530,C.light,C.line,12);ss+=box(135,150,1330,82,spec.header||'项目概览与目标','',true);let a=spec.items||[];let pos=[[135,255,420,145],[575,255,420,145],[1015,255,450,145],[135,425,640,185],[795,425,670,185]];a.slice(0,5).forEach((v,i)=>{let [x,y,w,h]=pos[i];ss+=box(x,y,w,h,v,'',false)});return ss+end()}
function kanban(spec){let ss=base(spec.id,spec.title,spec.note||'协作看板示意');const a=spec.steps,w=278,gap=25;a.forEach((v,i)=>{let x=55+i*(w+gap);ss+=rect(x,145,w,470,i===0?C.pale:C.light,C.line,10);ss+=rect(x,145,w,85,i===0?C.pale:C.gray,C.line,8)+label(x+w/2,196,v,34);ss+=box(x+23,270,w-46,125,spec.cards[i]||'任务卡','负责人 / 版本',i===2);ss+=box(x+23,425,w-46,125,'验收与依赖','证据 / AI标记',false)});return ss+end()}
function layers(spec){let ss=base(spec.id,spec.title,spec.note||'场景分层示意'),a=spec.items;let y=125;a.forEach((v,i)=>{ss+=rect(110,y,1380,112,i%2===0?C.light:C.white,C.line,12);ss+=rect(110,y,245,112,i===1?C.pale:C.gray,C.line,12);ss+=label(233,y+65,v[0],37);ss+=label(915,y+64,v[1],34);if(i<3)ss+=arrow(800,y+114,800,y+140,C.line);y+=137});return ss+end()}
function tree(spec){let ss=base(spec.id,spec.title,spec.note||'工程结构示意');ss+=rect(70,135,660,500,C.light,C.line,12)+rect(770,135,760,500,C.white,C.line,12);ss+=txt(105,185,'Hierarchy',36,C.ink,'start',600)+txt(805,185,'Scene 视图对应',36,C.ink,'start',600);let a=spec.items; a.forEach((v,i)=>{let y=250+i*73;ss+=txt(115,y,'├─ '+v[0],32,C.ink,'start')+arrow(640,y-12,820,y-12,C.line)+box(845,y-46,600,65,v[1],'',i===0)});return ss+end()}
function level(spec){let ss=base(spec.id,spec.title,spec.note||'灰盒关卡示意');ss+=`<rect x="95" y="145" width="1410" height="470" fill="${C.light}" stroke="${C.line}" stroke-width="3" stroke-dasharray="18 10"/>`;let platforms=[[145,475,240],[465,425,250],[795,365,265],[1160,455,275]];platforms.forEach(([x,y,w],i)=>{ss+=rect(x,y,w,42,C.gray,C.muted,5)+txt(x+w/2,y+95,(spec.items||['起点','教学平台','风区落点','邮箱'])[i],31,C.ink)});ss+=`<rect x="730" y="270" width="350" height="205" fill="${C.pale}" stroke="${C.blue}" stroke-width="3" stroke-dasharray="12 10"/>`+txt(905,308,'风区 / 滑翔',31,C.blue);ss+=`<circle cx="612" cy="350" r="25" fill="${C.blue}"/>`+txt(612,315,'能量',27,C.blue);ss+=pathArrow('M 270 460 Q 430 260 575 405')+pathArrow('M 585 415 Q 800 230 900 350')+pathArrow('M 915 360 Q 1140 235 1280 440');ss+=`<rect x="170" y="185" width="370" height="275" fill="none" stroke="${C.muted}" stroke-width="3" stroke-dasharray="10 10"/>`+txt(355,220,'镜头可见范围',26,C.muted);if(spec.footer)ss+=txt(800,660,spec.footer,25,C.muted);return ss+end()}
function chart(spec){let ss=base(spec.id,spec.title,spec.note||'设计曲线示意');let x0=140,y0=570,x1=1480,y1=150;ss+=arrow(x0,y0,x1,y0,C.muted)+arrow(x0,y0,x0,y1,C.muted);let vals=[470,430,335,235,445],a=spec.steps;let pts=vals.map((v,i)=>[230+i*290,v]);ss+=`<polyline points="${pts.map(p=>p.join(',')).join(' ')}" fill="none" stroke="${C.blue}" stroke-width="9"/>`;pts.forEach((p,i)=>{ss+=`<circle cx="${p[0]}" cy="${p[1]}" r="16" fill="${C.blue}"/>`+txt(p[0],620,a[i],32,C.ink)});ss+=txt(810,664,'关卡进程 →',27,C.muted)+txt(96,325,'操\n作\n压\n力',25,C.muted);return ss+end()}
function event(spec){let ss=base(spec.id,spec.title,spec.note||'事件与状态示意');let input=spec.inputs,output=spec.outputs;ss+=box(610,275,380,160,spec.center,'统一判定 / 防重复',true);input.forEach((v,i)=>{let y=165+i*145;ss+=box(80,y,390,95,v,'',false)+arrow(470,y+48,600,355,C.line)});output.forEach((v,i)=>{let y=165+i*145;ss+=box(1130,y,390,95,v,'',false)+arrow(1000,355,1120,y+48,C.line)});return ss+end()}

const S=[
{id:'5-1',type:'layers',title:'场景功能分层',items:[['系统层','状态管理、触发器与边界'],['操作层','角色、平台、危险与邮箱'],['信息层','目标提示、风线与能量HUD'],['氛围层','天空、远岛与装饰元素']]},
{id:'5-2',type:'tree',title:'场景层级与Tilemap组织',items:[['Environment / Grid','平台Tilemap与碰撞'],['Background','远景、中景、前景'],['Gameplay','Player、风区、碎片、邮箱'],['Systems / UI','镜头、HUD与关卡状态']]},
{id:'5-3',type:'level',title:'关卡动线与能力范围',items:['出生点','宽平台教学','风区与补给','投递终点'],footer:'平台间距须根据 PlayerMotor 实测，而非凭图推定'},
{id:'5-4',type:'flow',title:'单关任务流程',steps:['进入关卡','移动教学','穿过风区','拾取能量','邮箱投递','完成反馈'],footer:'检查点与结算界面为教学扩展模块'},
{id:'5-5',type:'chart',title:'关卡难度与节奏曲线',steps:['教学','练习','组合','测试','恢复']},
{id:'5-6',type:'level',title:'场景引导与操作反馈',items:['起点提示','可见落点','风线与能量','邮箱目标'],footer:'平台边缘、风向与HUD分别回答“去哪、怎么走、还能走多久”'},
{id:'5-7',type:'flow',title:'AI创意到灰盒验证',steps:['输入约束','生成候选','人工筛选','灰盒搭建','试玩验证','版本归档'],footer:'未通过则回到约束或灰盒阶段'},
{id:'5-8',type:'loop',title:'试玩证据驱动迭代',steps:['事实记录','原因假设','单项修改','同条件复测','保留或撤销'],center:'问题卡与证据链'},
{id:'5-9',type:'flow',title:'场景性能诊断',steps:['复现问题','Profiler采样','锁定模块','单变量修改','构建复测','记录结论'],footer:'AI建议只能形成假设，不能跳过测量'},
{id:'5-10',type:'hub',title:'关卡实训成果包',center:'Level05_Practice',items:['角色能力数据','Tilemap与Prefab','关卡流程图','试玩记录','AI分析记录','前后对照','Profiler证据','版本日志']},
{id:'10-1',type:'flow',title:'全流程测试路径',steps:['StartMenu','SampleScene','移动与滑翔','碎片与风区','受损与暂停','邮箱与退出'],footer:'检查点、重生和结算按实际实现单列测试'},
{id:'10-2',type:'loop',title:'Profiler分析与优化闭环',steps:['固定路径','采样基线','定位异常帧','提出假设','单项修改','同条件复测'],center:'保留或撤销'},
{id:'10-3',type:'flow',title:'AI辅助测试与缺陷分析',steps:['输入功能规格','补充用例草案','人工去重','执行与复现','修复与回归','归档证据'],footer:'日志、版本和真实功能是AI分析的前提'},
{id:'10-4',type:'flow',title:'Unity PC构建验证',steps:['冻结工程','Player Settings','场景列表','输出构建','独立路径冒烟','候选归档'],footer:'StartMenu 与 SampleScene 是当前启用的构建场景'},
{id:'10-5',type:'flow',title:'线上平台发布工作流',steps:['候选构建','文案与截图','许可审核','平台配置','上传审核','上线监控'],footer:'发布规则以目标平台当时的官方要求为准'},
{id:'10-6',type:'loop',title:'版本更新维护闭环',steps:['接收反馈','稳定复现','风险分级','修复回归','候选发布','监控回滚'],center:'版本与证据'},
{id:'10-7',type:'timeline',title:'项目开发全流程复盘',steps:['策划','美术','关卡','逻辑','UI与声音','测试发布'],footer:'在里程碑旁记录决策、返工与证据链接'},
{id:'10-8',type:'wireframe',title:'作品集项目页结构',header:'项目概览 · 本人职责 · 核心玩法',items:['关键问题','设计与技术过程','运行成果','测试与性能证据','AI协作与反思']},
{id:'10-9',type:'kanban',title:'小型游戏协作看板',steps:['待办','进行','评审','完成','阻塞'],cards:['关卡灰盒','音量设置','构建验收','复盘归档','素材许可']},
{id:'10-10',type:'hub',title:'发布实训成果包',center:'PC发布候选包',items:['测试计划','缺陷库','Profiler','构建设置','发布材料','资源许可','项目复盘','作品集']},
{id:'11-1',type:'wireframe',title:'综合项目一页简报',header:'项目主题 · 目标用户 · 核心循环',items:['体验关键词','单关流程','目标平台','必须项与禁止项','成功指标与证据']},
{id:'11-2',type:'hub',title:'模块依赖与责任分工',center:'LevelFlow / 关卡状态',items:['PlayerMotor','PlayerHealth','PlayerCollectibles','Mailbox.Delivered','UI显示','声音反馈','资源整合','构建与测试'],footer:'实线为已有组件，关卡流程为教学扩展'},
{id:'11-3',type:'timeline',title:'综合项目进度与关键路径',steps:['需求冻结','灰盒可玩','核心循环','内容完成','功能冻结','发布交付'],footer:'每个里程碑以可运行成果和退出条件验收'},
{id:'11-4',type:'flow',title:'完整关卡垂直切片',steps:['菜单进入','跳跃教学','风区与碎片','危险反馈','邮箱投递','结算恢复'],footer:'UI与声音在每个节点接收真实状态'},
{id:'11-5',type:'event',title:'道具事件与胜负判定',center:'LevelFlow（拟新增）',inputs:['碎片收集','PlayerHealth.Died','Mailbox.Delivered'],outputs:['成功 / 失败','UI与声音反馈','重生或锁定']},
{id:'11-6',type:'flow',title:'美术音效资源整合',steps:['占位资源','候选审核','规格导入','Prefab绑定','场景验证','冻结发布'],footer:'不通过则返回审核或替换'},
{id:'11-7',type:'flow',title:'AI建议的变更控制',steps:['AI建议','问题单','风险分级','负责人审查','分支修改','回归与合并'],footer:'未经验证的建议不得进入发布候选'},
{id:'11-8',type:'hub',title:'综合项目交付文档',center:'最终候选构建',items:['操作说明','技术接口','资源许可','测试缺陷','AI协作','变更日志','项目复盘','审核签核']},
{id:'11-9',type:'timeline',title:'最终展示与答辩台本',steps:['核心玩法','设计依据','技术结构','测试优化','交付证据','问答复盘'],footer:'现场构建与备用录屏均指向同一候选版本'},
{id:'11-10',type:'hub',title:'综合实训成果包',center:'最终PC候选',items:['Unity工程','源资源','资源许可','测试与Profiler','AI协作记录','操作说明','展示视频','个人贡献']},
];
const renderers={flow,hub,loop,timeline,wireframe,kanban,layers,tree,level,chart,event};
(async()=>{for(const spec of S){let svg=renderers[spec.type](spec);let f=path.join(outDir,`fig-${spec.id}.png`);await sharp(Buffer.from(svg)).png().toFile(f);console.log(f)} })().catch(e=>{console.error(e);process.exit(1)});
