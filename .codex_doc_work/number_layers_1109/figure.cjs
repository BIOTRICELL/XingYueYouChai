const fs = require('fs');
const path = require('path');
const sharp = require(path.join(process.argv[2], 'sharp'));
const art = 'Assets/Art/';
const uri = p => 'data:image/png;base64,' + fs.readFileSync(art+p).toString('base64');
const bg = name => uri('Environments/Background/Parallax/'+name+'.png');
const tile = uri('Environments/Platform/ENV_Platform_Tileset.png');
const mail = uri('Interactable/Mail/PRP_Mailbox_SpriteSheet.png');
const image = (href,x,y,w,h) => `<image href="${href}" x="${x}" y="${y}" width="${w}" height="${h}" preserveAspectRatio="none"/>`;
const crop = (href,x,y,w,h,view,iw,ih) => `<svg x="${x}" y="${y}" width="${w}" height="${h}" viewBox="${view}" overflow="hidden">${image(href,0,0,iw,ih)}</svg>`;
const land = (x,y,count) => Array.from({length:count},(_,i)=>crop(tile,x+i*34,y,34,34,`${i===0?40:i===count-1?120:80} 40 40 40`,1261,1247)).join('');
const guide = (x,y,w) => `<path d="M${x} ${y}h${w}" stroke="#247c9f" stroke-width="2" stroke-dasharray="7 5"/>`;
const platforms = land(70,188,5)+land(278,145,7)+guide(70,185,170)+guide(278,142,238);
const object = crop(mail,399,84,64,64,'0 0 362 362',1448,1086)+guide(278,142,238);
const panel = (x,y,title,sub,contents) => `<g transform="translate(${x},${y})"><rect width="594" height="355" rx="16" fill="#fff" stroke="#adbdc6" stroke-width="2"/><rect x="1" y="1" width="592" height="70" rx="15" fill="#e1f1f7"/><text x="20" y="31" font-size="26" font-weight="bold">${title}</text><text x="20" y="57" font-size="18">${sub}</text><svg x="12" y="78" width="570" height="264" viewBox="0 0 570 264" overflow="hidden"><rect width="570" height="264" fill="#f0f4f7"/>${contents}</svg></g>`;
const svg = `<svg xmlns="http://www.w3.org/2000/svg" width="1276" height="838" viewBox="0 0 1276 838"><rect width="1276" height="838" fill="white"/><g fill="#293c46" font-family="Microsoft YaHei, sans-serif">
${panel(28,20,'01　远景层','天空与远处群岛，提供空间背景',image(bg('BG_Sky_Panorama'),0,0,570,264)+image(bg('BG_FloatingIslands_Mid'),0,74,570,190))}
${panel(654,20,'02　可玩平台层','平台承担碰撞，虚线标出可落脚面',platforms)}
${panel(28,395,'03　交互物层','邮箱放在右侧平台上，虚线用于对齐',object)}
${panel(654,395,'04　近景装饰层','云层用于视差，布置时避开平台和邮箱',image(bg('BG_Clouds_Near'),0,100,570,190))}
<text x="638" y="800" text-anchor="middle" font-size="24" font-weight="bold">同一视窗下的四层示意 · 平台和邮箱共同构成可玩区域</text></g></svg>`;
sharp(Buffer.from(svg),{density:144}).png().toFile(path.join(__dirname,'layers.png'));

