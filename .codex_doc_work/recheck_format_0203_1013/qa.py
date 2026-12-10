from pathlib import Path
from PIL import Image,ImageOps,ImageDraw
import pdfplumber,json,re
base=Path(__file__).parent
qa=base/'qa3';qa.mkdir(exist_ok=True)
report=[]
for item in json.loads((base/'render_results.json').read_text('utf-8-sig')):
    ch=item['Chapter'];pdf=pdfplumber.open(item['Pdf']);folder=base/'render3'/f'ch{ch:02d}'
    pics=sorted(folder.glob('page-*.png'))
    for offset in range(0,len(pics),12):
        sheet=Image.new('RGB',(1200,1740),'#d7dce0');draw=ImageDraw.Draw(sheet)
        for i,p in enumerate(pics[offset:offset+12]):
            im=Image.open(p).convert('RGB');im.thumbnail((390,550))
            x=(i%3)*400+(400-im.width)//2;y=(i//3)*435+23
            # Fit to row height while retaining a full-page overview.
            im.thumbnail((390,407));x=(i%3)*400+(400-im.width)//2
            sheet.paste(im,(x,y));draw.text(((i%3)*400+12,(i//3)*435+5),f'Chapter {ch:02d} page {offset+i+1:02d}',fill='black')
        sheet.save(qa/f'ch{ch:02d}-{offset+1:03d}.jpg',quality=90)
    pages=[]
    for i,page in enumerate(pdf.pages):
        chars=page.chars;body=[c for c in chars if c['top']<page.height-65]
        outside=[w for w in chars if w['x0']<25 or w['x1']>page.width-15 or w['top']<15 or w['bottom']>page.height-15]
        pages.append({'page':i+1,'body_chars':len(body),'body_bottom':max((b['bottom'] for b in body),default=0),'outside_page':len(outside),'images':len(page.images)})
    report.append({'chapter':ch,'pages':len(pdf.pages),'page_checks':pages})
    pdf.close()
(qa/'page_checks.json').write_text(json.dumps(report,indent=2),'utf-8')
print('Contact sheets:',len(list(qa.glob('*.jpg'))))
for c in report:
    suspicious=[p for p in c['page_checks'] if p['outside_page'] or p['body_chars']<100]
    print(c['chapter'],c['pages'],'pages; inspect',suspicious)
