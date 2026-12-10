const fs=require('fs'),path=require('path');
const sharp=require('C:/Users/59689/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/sharp');
const items=JSON.parse(fs.readFileSync(path.join(__dirname,'image_manifest.json'),'utf8'));
(async()=>{for(const m of items.filter(m=>m.changed && (!process.argv[2] || m.name.startsWith(process.argv[2])))){
 await sharp(fs.readFileSync(m.svg),{limitInputPixels:false}).png().withMetadata({density:300}).toFile(m.png);
 console.log('Rendered',m.name);
}})().catch(e=>{console.error(e);process.exit(1)});
