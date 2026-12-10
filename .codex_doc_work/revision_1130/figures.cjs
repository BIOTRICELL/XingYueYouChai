const path=require('path');
const sharp=require(path.join(process.argv[2],'sharp'));
const blue='#247c9f';
const ink='#293c46';
function card(x,y,w,h,title,sub,active=false) {
  return `<rect x="${x}" y="${y}" width="${w}" height="${h}" rx="16" stroke="${active?blue:'#adbdc6'}" stroke-width="2.5" fill="${active?'#e1f1f7':'#fff'}"/>
  <text x="${x+w/2}" y="${y+h*(sub?0.42:0.60)}" font-size="31" font-weight="bold">${title}</text>
  ${sub?`<text x="${x+w/2}" y="${y+h*0.74}" font-size="22">${sub}</text>`:''}`;
}
function arrow(x,y,X,Y){
  const l=Math.hypot(X-x,Y-y),ux=(X-x)/l,uy=(Y-y)/l,bx=X-17*ux,by=Y-17*uy;
  const p=(a,b,w)=>[a-uy*w,b+ux*w].join(',');
  return `<polygon fill="${blue}" points="${[p(x,y,2.4),p(bx,by,2.4),p(bx,by,8),[X,Y],p(bx,by,-8),p(bx,by,-2.4),p(x,y,-2.4)].join(' ')}"/>`;
}
function svg(w,h,contents){
 return `<svg xmlns="http://www.w3.org/2000/svg" width="${w}" height="${h}" viewBox="0 0 ${w} ${h}"><rect width="100%" height="100%" fill="white"/><g font-family="Microsoft YaHei, sans-serif" text-anchor="middle" fill="${ink}">${contents}</g></svg>`;
}
function loop(){
  const positions=[[44,50],[450,50],[856,50],[856,505],[450,505],[44,505]];
  const steps=[['观察路线','识别平台、风区和邮箱'],['选择落点','判断距离和安全边缘'],['移动与跳跃','向下一处平台前进'],['收集能量并滑翔','补充能量，穿过较宽间隙'],['到达邮箱并按E','在互动范围内确认'],['获得投递反馈','播放投递动作与音效']];
  const boxes=steps.map(([a,b],i)=>card(...positions[i],300,142,a,b,i===0||i===5)).join('');
  const links=[[353,121,441,121],[759,121,847,121],[1006,201,1006,496],[847,576,759,576],[441,576,353,576]].map(p=>arrow(...p)).join('');
  return svg(1200,704,boxes+links+`<text x="600" y="333" font-size="42" font-weight="bold">单关核心玩法</text><text x="600" y="391" font-size="27">每段跳跃都经历观察、选点与执行</text><text x="600" y="439" font-size="27">一次投递完成本轮目标</text>`);
}
function twoFlows(){
 const rows=[
  [['接触能量碎片','进入EnergyShard的触发区域'],['恢复滑翔能量','数值不超过能量上限'],['关闭碰撞并播动画','播放Collected，防止重复拾取'],['移除碎片','收集动画结束后销毁对象']],
  [['接近InteractionDemo','进入感应范围后登记目标'],['按E确认','PlayerInteractor查找最近有效目标'],['调用目标的Interact','BasicInteractable触发On Interact'],['观察互动结果','用Console日志核对调用次数']]
 ];
 let content='';
 for (let c=0;c<2;c++){
  const x=44+c*552, center=x+252;
  content+=card(x,34,504,106,c===0?'碰触后自动收集':'靠近后主动互动',c===0?'配套场景对象 EnergyShard':'测试场景对象 InteractionDemo',true);
  rows[c].forEach(([a,b],i)=>{
   const y=177+i*164;
   content+=arrow(center,y-31,center,y-5)+card(x,y,504,126,a,b);
  });
 }
 content+=`<text x="572" y="867" font-size="25" font-weight="bold">配套场景中的Guide与Mailbox也由同一接口派发互动。</text>`;
 return svg(1144,938.08,content);
}
function tree(){
 const levels=[
  card(48,82,460,95,'Gameplay','玩法对象分组'),
  card(48,226,460,95,'Player','角色根对象',true),
  card(48,370,460,95,'PlayerVisual','角色显示子对象')
 ];
 const arrows=[arrow(278,181,278,222),arrow(278,325,278,366),arrow(517,274,598,274),arrow(517,418,598,418)];
 return svg(1100,582,levels.join('')+arrows.join('')+
  card(608,226,444,95,'Rigidbody2D、Collider2D','后续添加到角色根对象')+
  card(608,370,444,95,'Sprite Renderer','保留在显示子对象'));
}
function coordinates(after,w,h){
 const position=after?'(2, 0, 0)':'(0, 0, 0)';
 const x=(w-3*290)/4;
 const y=(h-145)/2;
 let parts='<text x="'+w/2+'" y="'+(y-38)+'" font-size="36" font-weight="bold">'+(after?'移动后：Player沿世界X轴移动2个单位':'移动前：Player位于世界原点')+'</text>';
 parts+=card(x,y,290,145,'Player世界坐标',position,true);
 parts+=card(2*x+290,y,290,145,'子对象本地坐标','(0, 0, 0)');
 parts+=card(3*x+580,y,290,145,'子对象世界坐标',position);
 parts+='<text x="'+w/2+'" y="'+(y+197)+'" font-size="29">'+(after?'PlayerVisual随父对象移动，本地Position保持不变。':'PlayerVisual与父对象的起始位置重合。')+'</text>';
 return svg(w,h,parts);
}
Promise.all([
 sharp(Buffer.from(tree()),{density:143}).png().toFile(path.join(__dirname,'chapter2_tree.png')),
 sharp(Buffer.from(coordinates(false,1100,391)),{density:132}).png().toFile(path.join(__dirname,'chapter2_before.png')),
 sharp(Buffer.from(coordinates(true,1100,507)),{density:132}).png().toFile(path.join(__dirname,'chapter2_after.png')),
 sharp(Buffer.from(loop()),{density:230}).png().toFile(path.join(__dirname,'chapter3_loop.png')),
 sharp(Buffer.from(twoFlows()),{density:188}).png().toFile(path.join(__dirname,'chapter6_interaction.png'))
]).catch(error=>{console.error(error);process.exitCode=1;});

