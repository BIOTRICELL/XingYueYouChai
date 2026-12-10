from pathlib import Path
import json,hashlib
BASE=Path(__file__).parent;ROOT=Path(r'E:\写教材\1013样章')
read=lambda name:json.loads((BASE/name).read_text('utf-8'))
inventory=read('inventory.json');images=read('image_manifest.json');docs=read('document_manifest.json')
orig={f['path']:f['sha256'] for item in inventory for f in item['files']}
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
assets=[]
for m in images:
 assets.append({'kind':'png','new':m['png'],'destination':m['source'],'original_sha256':orig[m['source']],'sha256':sha(m['png'])})
 if m.get('svg'):
  dest=str(Path(m['source']).with_suffix('.svg'))
  if dest in orig:assets.append({'kind':'svg','new':m['svg'],'destination':dest,'original_sha256':orig[dest],'sha256':sha(m['svg'])})
for d in docs:assets.append({'kind':'docx','new':d['new'],'destination':d['source'],'original_sha256':d['original_sha256'],'sha256':d['sha256']})
assert len({a['destination'] for a in assets})==len(assets)
for a in assets:assert sha(a['destination'])==a['original_sha256'],('source changed',a['destination'])
plan={'root':str(ROOT),'documents':[{'path':d['doc'],'sha256':d['doc_sha256']} for d in inventory],'assets':assets,'png_count':len(images),'redrawn':17,'matching':56}
(BASE/'delivery_plan.json').write_text(json.dumps(plan,ensure_ascii=False,indent=2),'utf-8')
print('Delivery plan:',len(assets),'files; 73 PNGs, 14 matching SVG sources, 10 DOCX files.')
print('Actual differing files:',sum(a['sha256']!=a['original_sha256'] for a in assets))
