from pathlib import Path
import json,hashlib
BASE=Path(__file__).parent; ROOT=Path(r'E:\写教材\1013样章')
read=lambda n:json.loads((BASE/n).read_text('utf-8'))
inventory=read('inventory.json'); images=read('image_manifest.json'); docs=read('document_manifest.json')
orig={f['path']:f['sha256'] for item in inventory for f in item['files']}
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
assets=[]
for m in images:
 if not m['changed']:continue
 assets.append({'kind':'png','new':m['png'],'destination':m['source'],'original_sha256':orig[m['source']],'sha256':sha(m['png'])})
 if m.get('editable_source'):
  dest=str(Path(m['source']).with_suffix('.svg'))
  if dest in orig:assets.append({'kind':'svg','new':m['svg'],'destination':dest,'original_sha256':orig[dest],'sha256':sha(m['svg'])})
for d in docs:assets.append({'kind':'docx','new':d['new'],'destination':d['source'],'original_sha256':d['original_sha256'],'sha256':d['sha256']})
assert len({a['destination'] for a in assets})==len(assets)==84
for a in assets:assert sha(a['destination'])==a['original_sha256'],a['destination']
plan={'root':str(ROOT),'documents':[{'path':d['doc'],'sha256':d['doc_sha256']} for d in inventory],'assets':assets,'png_count':60,'arrows':329}
(BASE/'delivery_plan.json').write_text(json.dumps(plan,ensure_ascii=False,indent=2),'utf-8')
old=BASE.parent/'flow_style_1027'/'install.ps1'
script=old.read_text('utf-8-sig').replace('flow_style_1027','arrow_alignment_1027').replace('流程图风格统一前备份_','箭头对齐修正前备份_')
script=script.replace('Diagrams=73;Redrawn=17;MatchingDesigns=56','Diagrams=60;Arrows=329')
script=script.replace('73 figures in image folders and matching embedded media in 10 chapters','60 diagrams with 329 arrows in image folders and matching embedded media in 10 chapters')
(BASE/'install.ps1').write_text(script,'utf-8-sig')
print('Delivery ready: 60 PNG, 14 SVG, 10 DOCX; 11 documents to back up.')
