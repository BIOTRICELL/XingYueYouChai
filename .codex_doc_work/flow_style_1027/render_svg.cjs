const fs=require('fs');
const sharp=require('C:/Users/59689/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/sharp');
const path=require('path');
const base=__dirname;
const manifest=JSON.parse(fs.readFileSync(path.join(base,'image_manifest.json'),'utf8'));
(async()=>{for(const m of manifest.filter(m=>m.svg)){
 await sharp(Buffer.from(fs.readFileSync(m.svg,'utf8')),{limitInputPixels:false}).png().withMetadata({density:300}).toFile(m.png);
 console.log('Rendered',m.name);
}})().catch(e=>{console.error(e);process.exit(1)});
