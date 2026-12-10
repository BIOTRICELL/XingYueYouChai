const fs = require('fs');
const path = require('path');
const sharp = require(path.join(process.argv[2], 'sharp'));
const source = fs.readFileSync('E:/写教材/1027样章/样章04-图/图4-7 2D场景分层与可玩区域关系.png').toString('base64');
const nodes = [
 {title:'01　角色起点',hint:'先看清角色与前进方向', x:340, tip:[613,327]},
 {title:'02　主要落点',hint:'识别连续的平台上沿', x:750, tip:[828,413]},
 {title:'03　邮箱目标',hint:'凭轮廓辨认投递位置', x:1160, tip:[1038,307]},
];
const labels = nodes.map(({title,hint,x})=>`<g transform="translate(${x-178},20)">
<rect width="356" height="105" rx="18" fill="#e1f1f7" stroke="#247c9f" stroke-width="2.5"/>
<text x="178" y="43" font-size="32" font-weight="bold">${title}</text>
<text x="178" y="78" font-size="23">${hint}</text></g>`).join('');
function arrow({x,tip:[tx,ty]}) {
 const start=[x,131], bend=[tx,ty-47];
 const shape=`M${start} L${bend} L${tx},${ty-18}`;
 return `<path d="${shape}" stroke="white" stroke-width="9" fill="none" stroke-linejoin="round"/>
 <path d="${shape}" stroke="#247c9f" stroke-width="4.5" fill="none" stroke-linejoin="round"/>
 <path d="M${tx-10},${ty-21}H${tx+10}L${tx},${ty}Z" fill="#247c9f" stroke="white" stroke-width="2" paint-order="stroke"/>
 <circle cx="${tx}" cy="${ty+9}" r="6.5" fill="#247c9f" stroke="white" stroke-width="2.5"/>`;
}
const svg=`<svg xmlns="http://www.w3.org/2000/svg" width="1500" height="950" viewBox="0 0 1500 950">
<defs><clipPath id="scene"><rect x="34" y="153" width="1432" height="701" rx="17"/></clipPath></defs>
<rect width="1500" height="950" fill="#fff"/>
<image x="34" y="-57" width="1432" height="940.46" href="data:image/png;base64,${source}" clip-path="url(#scene)"/>
<rect x="34" y="153" width="1432" height="701" rx="17" fill="none" stroke="#adbdc6" stroke-width="2"/>
${nodes.map(arrow).join('')}
<g font-family="Microsoft YaHei, sans-serif" text-anchor="middle" fill="#293c46">${labels}
<text x="750" y="910" font-size="29" font-weight="bold">保持落点边缘和目标轮廓清晰，在角色前方留出行动空间。</text></g>
</svg>`;
sharp(Buffer.from(svg),{density:144}).png().toFile(path.join(__dirname,'figure.png'));
