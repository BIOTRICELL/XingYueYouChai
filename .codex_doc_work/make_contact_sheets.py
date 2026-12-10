from PIL import Image, ImageOps, ImageDraw
from pathlib import Path

root=Path('E:/unitywork/XingYueYouChai/.codex_doc_work/qa_release')
for folder in root.iterdir():
    if not folder.is_dir():
        continue
    pages=sorted(folder.glob('page-*.png'))
    if not pages:
        continue
    thumb_w=420
    thumbs=[]
    for i,path in enumerate(pages,1):
        im=Image.open(path).convert('RGB')
        h=round(im.height*thumb_w/im.width)
        im=im.resize((thumb_w,h))
        card=Image.new('RGB',(thumb_w+16,h+42),'white')
        card.paste(im,(8,30))
        ImageDraw.Draw(card).text((8,6),f'page {i}',fill='black')
        thumbs.append(card)
    cols=3
    rows=(len(thumbs)+cols-1)//cols
    cell_h=max(i.height for i in thumbs)
    sheet=Image.new('RGB',(cols*(thumb_w+16),rows*cell_h),(220,220,220))
    for i,card in enumerate(thumbs):
        sheet.paste(card,((i%cols)*(thumb_w+16),(i//cols)*cell_h))
    out=folder/'contact_sheet.png'
    sheet.save(out)
    print(out)
