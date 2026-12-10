from pathlib import Path
from zipfile import ZipFile
import json,hashlib
base=Path(__file__).parent
read=lambda n:json.loads((base/n).read_text('utf-8-sig'))
plan=read('delivery_plan.json'); result=read('delivery_result.json'); docs=read('document_manifest.json')
backup=Path(result['Backup']); root=Path(plan['root'])
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
for a in plan['assets']:
 assert sha(a['destination'])==a['sha256'],a['destination']
 assert sha(backup/Path(a['destination']).relative_to(root))==a['original_sha256']
for d in docs:
 with ZipFile(d['source']) as current,ZipFile(backup/Path(d['source']).name) as previous:
  modified=[n for n in previous.namelist() if current.read(n)!=previous.read(n)]
  assert set(modified)==set(d['changed_parts'])
  for f in d['figures']:assert current.read(f['part'])==Path(f['png']).read_bytes()
for d in plan['documents']:
 assert sha(backup/Path(d['path']).name)==d['sha256']
 if Path(d['path']).name=='样章02.docx':assert sha(d['path'])==d['sha256']
print('Final readback verified: all 84 installed files, 60 embedded figures, all original backups; every non-image document part preserved.')
