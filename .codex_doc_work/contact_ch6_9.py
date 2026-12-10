from pathlib import Path
from PIL import Image, ImageDraw

root=Path('E:/unitywork/XingYueYouChai/.codex_doc_work/ch6_9_qa')
for chapter in ('六','七','八','九'):
    pages=sorted(root.glob(f'final-{chapter}-*.png'))
    for batch in range((len(pages)+19)//20):
        chunk=pages[batch*20:(batch+1)*20]
        tw,th=330,470
        sheet=Image.new('RGB',(tw*4,(th+25)*5),'#edf1f3')
        draw=ImageDraw.Draw(sheet)
        for j,path in enumerate(chunk):
            im=Image.open(path).convert('RGB')
            im.thumbnail((tw-10,th-10))
            x=(j%4)*tw+5;y=(j//4)*(th+25)
            sheet.paste(im,(x,y))
            draw.text((x,y+th),path.stem.split('-')[-1],fill='black')
        out=root/f'contact-{chapter}-{batch+1}.png'
        sheet.save(out)
        print(out)
