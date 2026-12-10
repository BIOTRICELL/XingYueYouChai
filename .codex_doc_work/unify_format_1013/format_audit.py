from pathlib import Path
from zipfile import ZipFile
from lxml import etree
from collections import Counter,defaultdict
import json,re,hashlib

BASE=Path(__file__).parent
SRC=Path(__file__).parent/'updated'
NS={'w':'http://schemas.openxmlformats.org/wordprocessingml/2006/main','a':'http://schemas.openxmlformats.org/drawingml/2006/main'}
W='{'+NS['w']+'}'
def attrs(e):return {k.split('}')[-1]:v for k,v in e.attrib.items()} if e is not None else {}
def props(e):return {x.tag.split('}')[-1]:attrs(x) for x in e} if e is not None else {}
def merge(a,b):
    a={k:dict(v) for k,v in a.items()}
    for k,v in b.items():a.setdefault(k,{}).update(v)
    return a
def normalizebool(v):return v not in ['0','false','off']
def txt(p):return ''.join(p.xpath('.//w:t/text()',namespaces=NS)).strip()
def value(p,k,default=None):return p.get(k,{}).get('val',default)
def role(p,style):
    s=txt(p)
    if s.startswith('PART'):return '篇标题'
    if style=='项目':return '项目标题'
    if style=='任务':return '任务及实训标题'
    if style=='三级一、':return '三级标题'
    if style=='四级1.':return '四级标题'
    if style=='步骤':return '步骤正文'
    if style=='图样式':return '图表题注'
    if s.startswith('【'):return '栏目标题'
    if style=='Title':return '示例日志标题'
    return '正文'
def psummary(p):
    spacing=p.get('spacing',{});indent=p.get('ind',{})
    return {'alignment':value(p,'jc','left'),'before':spacing.get('before','0'),'after':spacing.get('after','0'),
            'beforeLines':spacing.get('beforeLines'),'afterLines':spacing.get('afterLines'),
            'line':spacing.get('line'),'lineRule':spacing.get('lineRule','auto'),
            'left':indent.get('left','0'),'right':indent.get('right','0'),'firstLine':indent.get('firstLine','0'),
            'firstLineChars':indent.get('firstLineChars'),'hanging':indent.get('hanging')}
def fontkey(r):
    f=r.get('rFonts',{})
    return {'ea':f.get('eastAsia',f.get('eastAsiaTheme','未指定')),
            'latin':f.get('ascii',f.get('asciiTheme','未指定')),
            'size':float(value(r,'sz','22'))/2,
            'bold':normalizebool(value(r,'b','1')) if 'b' in r else False,
            'color':value(r,'color','auto')}
def packed(v):return json.dumps(v,ensure_ascii=False,sort_keys=True)
def summarize(counter,limit=8):return [{'value':json.loads(k),'count':v} for k,v in counter.most_common(limit)]

allstats=[];details=[]
for ch in range(1,12):
    file=SRC/f'样章{ch:02d}.docx'
    with ZipFile(file) as z:
        xml=etree.fromstring(z.read('word/document.xml'))
        styles=etree.fromstring(z.read('word/styles.xml'))
        default_r=props(styles.find('w:docDefaults/w:rPrDefault/w:rPr',NS))
        default_p=props(styles.find('w:docDefaults/w:pPrDefault/w:pPr',NS))
        stylemap={s.get(W+'styleId'):s for s in styles.findall(W+'style')}
        default_id=next((k for k,s in stylemap.items() if s.get(W+'type')=='paragraph' and s.get(W+'default')=='1'),'Normal')
        names={k:(s.find(W+'name').get(W+'val') if s.find(W+'name') is not None else k) for k,s in stylemap.items()}
        cache={}
        def resolve(sid):
            if sid in cache:return cache[sid]
            s=stylemap.get(sid)
            if s is None:return {},{}
            parent=s.find(W+'basedOn');rp,pp=resolve(parent.get(W+'val')) if parent is not None else ({},{})
            result=(merge(rp,props(s.find(W+'rPr'))),merge(pp,props(s.find(W+'pPr'))));cache[sid]=result
            return result
        counters=defaultdict(lambda:{'fonts':Counter(),'paragraphs':Counter(),'samples':[]})
        samples=[]
        def analyze(p,category=None):
            s=txt(p)
            if not s:return
            ppr=p.find(W+'pPr');sid=value(props(ppr),'pStyle',default_id)
            st_r,st_p=resolve(sid);pp=merge(merge(default_p,st_p),props(ppr))
            cat=category or role(p,names.get(sid,''))
            record={'chapter':ch,'role':cat,'style':names.get(sid,sid),'text':s[:180],'paragraph':psummary(pp),'runs':[]}
            counters[cat]['paragraphs'][packed(record['paragraph'])]+=1
            for r in p.findall(W+'r'):
                rt=''.join(r.xpath('.//w:t/text()',namespaces=NS))
                if not rt.strip():continue
                rpr=props(r.find(W+'rPr'))
                charid=value(rpr,'rStyle');char_r=resolve(charid)[0] if charid else {}
                rp=merge(merge(merge(default_r,st_r),char_r),rpr)
                fk=fontkey(rp);record['runs'].append({'text':rt[:80],**fk})
                # Measure Chinese and Latin font slots only when the run actually
                # contains those scripts; unused font slots are not visual differences.
                if re.search(r'[\u3400-\u9fff]',rt):counters[cat]['fonts'][packed({'script':'中文','font':fk['ea'],'size':fk['size'],'bold':fk['bold']})]+=len(rt)
                if re.search(r'[A-Za-z]',rt):counters[cat]['fonts'][packed({'script':'西文','font':fk['latin'],'size':fk['size'],'bold':fk['bold']})]+=len(rt)
            samples.append(record)
        body=xml.find(W+'body')
        for p in body.findall(W+'p'):analyze(p)
        fills=Counter();borders=Counter()
        for table in body.findall(W+'tbl'):
            tp=table.find(W+'tblPr');borders[packed(props(tp.find(W+'tblBorders') if tp is not None else None))]+=1
            for i,row in enumerate(table.findall(W+'tr')):
                for cell in row.findall(W+'tc'):
                    shd=cell.find('w:tcPr/w:shd',NS)
                    fills[packed({'row':'表头' if i==0 else '表体',**attrs(shd)})]+=1
                    for p in cell.findall(W+'p'):analyze(p,'表头文字' if i==0 else '表体文字')
        sections=[]
        for s in xml.xpath('.//w:sectPr',namespaces=NS):
            sections.append({'page':attrs(s.find(W+'pgSz')),'margins':attrs(s.find(W+'pgMar')),
                             'columns':attrs(s.find(W+'cols')),'grid':attrs(s.find(W+'docGrid'))})
        for member in z.namelist():
            if re.match(r'word/(header|footer)\d+\.xml$',member):
                x=etree.fromstring(z.read(member))
                for p in x.findall('.//'+W+'p'):analyze(p,'页眉' if 'header' in member else '页脚')
        stat={'chapter':ch,'sha256':hashlib.sha256(file.read_bytes()).hexdigest(),'sections':sections,
              'roles':{k:{'fonts':summarize(v['fonts'],20),'paragraphs':summarize(v['paragraphs'],10)} for k,v in counters.items()},
              'fills':summarize(fills,25),'borders':summarize(borders,8)}
        allstats.append(stat);details.extend(samples)
(BASE/'format_statistics.json').write_text(json.dumps(allstats,ensure_ascii=False,indent=2),encoding='utf-8')
(BASE/'format_details.json').write_text(json.dumps(details,ensure_ascii=False,indent=2),encoding='utf-8')
for stat in allstats:
    print('\nCHAPTER',stat['chapter'],'PAGE',stat['sections'])
    for category in ['项目标题','任务及实训标题','三级标题','四级标题','正文','图表题注','表头文字','表体文字']:
        v=stat['roles'].get(category)
        if not v:continue
        fonts=[x for x in v['fonts'] if x['value']['script']=='中文'][:4]
        print(category,'FONTS',fonts,'PARA',v['paragraphs'][:2])
    print('FILLS',stat['fills'][:5])
