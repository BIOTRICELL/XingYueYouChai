const fs = require('fs');
const vm = require('vm');
const p = 'E:/unitywork/XingYueYouChai/.codex_doc_work/';
const s = fs.readFileSync(p+'build_figures.js','utf8');
const a = s.slice(s.indexOf('const S=[')+8,s.indexOf('const renderers')).trim().replace(/;$/,'');
fs.writeFileSync(p+'restyle_05_11/specs.json',JSON.stringify(vm.runInNewContext('('+a+')'),null,2));
