from pathlib import Path
import json,pdfplumber
base=Path(__file__).parent
old=base.parent/'flow_style_1027'
results=json.loads((base/'render_results.json').read_text('utf-8-sig'))
report=[]
for r in results:
 ch=r['Chapter']; p=Path(r['Pdf']); before=old/'render'/f'ch{ch:02d}'/'document.pdf'
 with pdfplumber.open(before) as a,pdfplumber.open(p) as b:
  assert len(a.pages)==len(b.pages)==r['Pages'],ch
  for idx,(x,y) in enumerate(zip(a.pages,b.pages),1):
   get=lambda page:[(c['text'],round(c['x0'],2),round(c['top'],2),round(c['size'],2)) for c in page.chars]
   assert get(x)==get(y),(ch,idx,'text geometry changed')
 report.append({'chapter':ch,'pages':r['Pages'],'identical_text_positions':True})
(base/'layout_qa.json').write_text(json.dumps(report,indent=2),'utf-8')
print('Verified identical pagination, text and text positions:',sum(r['pages'] for r in report),'pages across',len(report),'documents.')
