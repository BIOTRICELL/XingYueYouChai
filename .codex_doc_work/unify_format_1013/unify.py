from pathlib import Path
from zipfile import ZipFile
from lxml import etree as E
from copy import deepcopy as dc
from collections import Counter
import json, re, hashlib

BASE=Path(__file__).parent
SRC=Path(r'E:\写教材\1013样章')
OUT=BASE/'updated';OUT.mkdir(parents=True,exist_ok=True)
ORIG=BASE/'originals';ORIG.mkdir(exist_ok=True)
N={'w':'http://schemas.openxmlformats.org/wordprocessingml/2006/main'}
W='{'+N['w']+'}'
def tag(e):return e.tag.split('}')[-1]
def txt(e):return ''.join(e.xpath('.//w:t/text()',namespaces=N))
def elem(name,**attrs):
    e=E.Element(W+name)
    for k,v in attrs.items():e.set(W+k,str(v))
    return e
def ensure(e,name):
    c=e.find(W+name)
    if c is None:c=elem(name);e.insert(0,c)
    return c
def setchild(parent,name,node=None,**attrs):
    for c in parent.findall(W+name):parent.remove(c)
    if node is not None:parent.append(dc(node))
    elif attrs:parent.append(elem(name,**attrs))
def merge(a,b):
    result={k:dc(v) for k,v in a.items()}
    for k,v in b.items():
        if k in result:result[k].attrib.update(v.attrib)
        else:result[k]=dc(v)
    return result
def props(e):return {tag(c):dc(c) for c in e} if e is not None else {}
def val(e,default=None):return e.get(W+'val',default) if e is not None else default
def truth(e):return e is not None and val(e,'1') not in ['0','false','off']
orders={
    'pPr':'pStyle keepNext keepLines pageBreakBefore framePr widowControl numPr suppressLineNumbers pBdr shd tabs suppressAutoHyphens kinsoku wordWrap overflowPunct topLinePunct autoSpaceDE autoSpaceDN bidi adjustRightInd snapToGrid spacing ind contextualSpacing mirrorIndents suppressOverlap jc textDirection textAlignment textboxTightWrap outlineLvl divId cnfStyle rPr sectPr pPrChange',
    'rPr':'rStyle rFonts b bCs i iCs caps smallCaps strike dstrike outline shadow emboss imprint noProof snapToGrid vanish webHidden color spacing w kern position sz szCs highlight u effect bdr shd fitText vertAlign rtl cs em lang eastAsianLayout specVanish oMath rPrChange',
    'tcPr':'cnfStyle tcW gridSpan hMerge vMerge tcBorders shd noWrap tcMar textDirection tcFitText vAlign hideMark headers cellIns cellDel cellMerge tcPrChange',
    'tblPr':'tblStyle tblpPr tblOverlap bidiVisual tblStyleRowBandSize tblStyleColBandSize tblW jc tblCellSpacing tblInd tblBorders shd tblLayout tblCellMar tblLook tblCaption tblDescription tblPrChange',
    'trPr':'cnfStyle divId gridBefore gridAfter wBefore wAfter cantSplit trHeight tblHeader tblCellSpacing jc hidden ins del trPrChange',
}
def canonicalize(root):
    for name,sequence in orders.items():
        order={n:i for i,n in enumerate(sequence.split())}
        for p in root.iter(W+name):p[:]=sorted(p,key=lambda e:order.get(tag(e),999))
class Model:
    def __init__(self,styles):
        self.styles=styles
        self.sm={s.get(W+'styleId'):s for s in styles.findall(W+'style')}
        self.names={k:val(s.find(W+'name')) for k,s in self.sm.items()}
        self.ids={v:k for k,v in self.names.items()}
        self.default=next(k for k,s in self.sm.items() if s.get(W+'type')=='paragraph' and s.get(W+'default')=='1')
        self.dr=props(styles.find('w:docDefaults/w:rPrDefault/w:rPr',N))
        self.dp=props(styles.find('w:docDefaults/w:pPrDefault/w:pPr',N))
    def style(self,sid):
        s=self.sm.get(sid)
        if s is None:return {},{}
        parent=val(s.find(W+'basedOn'));r,p=self.style(parent) if parent else ({},{})
        return merge(r,props(s.find(W+'rPr'))),merge(p,props(s.find(W+'pPr')))
    def para(self,p):
        pp=p.find(W+'pPr');sid=val(pp.find(W+'pStyle') if pp is not None else None,self.default)
        r,pr=self.style(sid)
        return self.names.get(sid,''),merge(self.dr,r),merge(merge(self.dp,pr),props(pp))
    def run(self,p,r):
        _,rp,_=self.para(p);direct=props(r.find(W+'rPr'));cs=val(direct.get('rStyle'))
        return merge(merge(rp,self.style(cs)[0]) if cs else rp,direct)

ref=SRC/'样章01.docx'
with ZipFile(ref) as z:
    refdata={n:z.read(n) for n in z.namelist()}
rd=E.fromstring(refdata['word/document.xml']);rs=E.fromstring(refdata['word/styles.xml']);rm=Model(rs)
rp=rd.find(W+'body').findall(W+'p')
templates={
    'project':next(p for p in rp if txt(p).startswith('项目一')),
    'task':next(p for p in rp if rm.para(p)[0]=='任务'),
    'third':next(p for p in rp if rm.para(p)[0]=='三级一、'),
    'body':rp[3], 'goal_heading':rp[6], 'goal_body':rp[7],
    'column':rp[2],
    'figure':next(p for p in rp if txt(p).startswith('图1-1')),
    'table_caption':next(p for p in rp if txt(p).startswith('表1-1')),
}
rt=rd.find('.//w:tbl',N)
templates['cell_header']=rt.find('.//w:tr/w:tc/w:p',N)
templates['cell_body']=rt.findall(W+'tr')[1].find('.//w:p',N)
ref_layout={k:rm.para(p)[2] for k,p in templates.items()}
ref_layout['fourth']=merge(rm.dp,rm.style(rm.ids['四级1.'])[1])
ref_layout['fourth']['ind']=elem('ind',left=0,right=0,firstLine=0)
ref_layout['fourth']['keepNext']=elem('keepNext')
ref_layout['fourth']['spacing']=elem('spacing',before=0,after=0,line=360,lineRule='auto')
ref_layout['fourth']['jc']=elem('jc',val='left')

layout_names={'spacing','ind','jc','snapToGrid','contextualSpacing','adjustRightInd','textAlignment','tabs','outlineLvl','keepNext','keepLines','widowControl'}
sizes={'project':32,'task':30,'third':24,'fourth':19,'body':21,'goal_heading':22,'goal_body':22,'column':21,'figure':21,'table_caption':21,'cell_header':21,'cell_body':21,'code':19}
def normalize_paragraph(p,role,oldmodel,alignment=None):
    if not txt(p).strip() and not p.xpath('.//w:fldChar',namespaces=N):return
    runs=list(p.xpath('./w:r|./w:hyperlink/w:r',namespaces=N))
    old=[oldmodel.run(p,r) for r in runs]
    oldstyle,_,oldpp=oldmodel.para(p)
    pp=ensure(p,'pPr')
    template=ref_layout.get(role,ref_layout['body'])
    for name in layout_names:
        for e in pp.findall(W+name):pp.remove(e)
        if name in template:pp.append(dc(template[name]))
    # Do not carry an accidental Title or heading style into ordinary text.
    desired={'project':'项目','task':'任务','third':'三级一、','fourth':'四级1.','figure':'图样式','table_caption':'图样式'}.get(role,'Normal')
    if desired in oldmodel.ids:setchild(pp,'pStyle',val=oldmodel.ids[desired])
    if oldstyle=='步骤':
        setchild(pp,'pStyle',val=oldmodel.ids['步骤'])
        for name in ['numPr','ind','tabs']:
            if name in oldpp:setchild(pp,name,oldpp[name])
    if alignment:setchild(pp,'jc',val=alignment)
    if role in ['cell_header','cell_body','code']:
        setchild(pp,'ind',left=0,right=0,firstLine=0)
        setchild(pp,'spacing',before=0,after=0,line=240 if role=='code' else 300,lineRule='auto')
        setchild(pp,'keepNext',val=0)
    if role=='goal_body':setchild(pp,'keepNext',val=0)
    # Paragraph mark formatting is explicit too, so appended text stays consistent.
    mark=ensure(pp,'rPr')
    for r,rp_old in list(zip(runs,old))+[(None,{})]:
        rpr=mark if r is None else ensure(r,'rPr')
        for name in ['rStyle','rFonts','sz','szCs','color','spacing','w','position','kern']:
            for e in rpr.findall(W+name):rpr.remove(e)
        latin='Consolas' if role=='code' else '宋体'
        setchild(rpr,'rFonts',ascii=latin,hAnsi=latin,eastAsia='宋体',cs=latin)
        setchild(rpr,'sz',val=sizes[role]);setchild(rpr,'szCs',val=sizes[role])
        setchild(rpr,'color',val='000000')
        if role=='column' and txt(p).strip()=='【拓展练习】':bold=False
        elif role in ['project','third','goal_heading','column','cell_header']:bold=True
        elif role in ['task','fourth','figure','table_caption','goal_body','code']:bold=False
        else:bold=truth(rp_old.get('b'))
        setchild(rpr,'b',val=int(bold));setchild(rpr,'bCs',val=int(bold))
        setchild(rpr,'highlight',val='none')

manifest=[]
for ch in range(1,12):
    source=SRC/f'样章{ch:02d}.docx';blob=source.read_bytes();(ORIG/source.name).write_bytes(blob)
    if ch==1:
        (OUT/source.name).write_bytes(blob)
        manifest.append({'chapter':ch,'source':str(source),'new':str(OUT/source.name),'original_sha256':hashlib.sha256(blob).hexdigest(),'sha256':hashlib.sha256(blob).hexdigest(),'changed':False})
        continue
    with ZipFile(source) as z:
        contents={i.filename:z.read(i.filename) for i in z.infolist()};infos=z.infolist()
    d=E.fromstring(contents['word/document.xml']);styles=E.fromstring(contents['word/styles.xml']);om=Model(styles)
    counts=Counter();in_goals=False
    for p in d.find(W+'body').findall(W+'p'):
        t=txt(p).strip();style=om.para(p)[0]
        if t=='【学习目标】':in_goals=True
        elif t.startswith('【') and t!='【学习目标】':in_goals=False
        if not t:
            # Center image paragraphs, preserving image size/anchor and explicit page breaks.
            if p.xpath('.//w:drawing|.//w:pict',namespaces=N):
                pp=ensure(p,'pPr');setchild(pp,'jc',val='center');setchild(pp,'ind',left=0,right=0,firstLine=0)
            continue
        if t.startswith('PART') or style=='项目':role='project'
        elif style=='任务':role='task'
        elif style=='三级一、':role='third'
        elif style in ['四级1.','Title']:role='fourth'
        elif re.match(r'^图\s*\d+[-－—]\d+',t):role='figure'
        elif re.match(r'^表\s*\d+[-－—]\d+',t):role='table_caption'
        elif t.startswith('【') and t.endswith('】'):role='column'
        elif in_goals:role='goal_heading' if t in ['知识目标','技能目标','素养目标'] else 'goal_body'
        else:role='body'
        normalize_paragraph(p,role,om);counts[role]+=1
    for table in d.findall('.//w:tbl',N):
        rows=table.findall(W+'tr');single=len(rows)==1 and len(rows[0].findall(W+'tc'))==1
        tt=txt(table)
        code=single and bool(re.search(r'\b(private|public|protected|SerializeField|IEnumerator|void|using)\b|=>',tt)) and not tt.startswith('提示词')
        tp=ensure(table,'tblPr')
        setchild(tp,'tblCellMar',rt.find('w:tblPr/w:tblCellMar',N))
        # Same thin black grid as sample 01, retaining each table's column widths.
        bd=elem('tblBorders')
        for edge in ['top','left','bottom','right','insideH','insideV']:bd.append(elem(edge,val='single',color='000000',sz=4,space=0))
        setchild(tp,'tblBorders',bd)
        for i,row in enumerate(rows):
            trp=ensure(row,'trPr')
            for h in trp.findall(W+'trHeight'):
                if h.get(W+'hRule')=='exact':h.set(W+'hRule','atLeast')
            if i==0 and not single:setchild(trp,'tblHeader',val=1)
            for cell in row.findall(W+'tc'):
                cp=ensure(cell,'tcPr');setchild(cp,'vAlign',val='center')
                setchild(cp,'tcBorders',bd)
                # tcBorders uses cell edge names; discard table-only interior edges.
                cb=cp.find(W+'tblBorders')
                if cb is not None:cp.remove(cb)
                cb=elem('tcBorders')
                for edge in ['top','left','bottom','right']:cb.append(elem(edge,val='single',color='000000',sz=4,space=0))
                setchild(cp,'tcBorders',cb)
                setchild(cp,'shd',val='clear',color='auto',fill='BEBEBE' if i==0 and not single else 'FFFFFF')
                for p in cell.findall(W+'p'):
                    oldalign=val(om.para(p)[2].get('jc'),'left')
                    role='code' if code else 'cell_body' if single or i else 'cell_header'
                    normalize_paragraph(p,role,om,alignment='center' if role=='cell_header' else oldalign)
                    counts[role]+=1
    # Match named base style geometry, while preserving numbering bindings and IDs.
    for name,sid in om.ids.items():
        if name not in rm.ids:continue
        os=om.sm[sid];refst=rm.sm[rm.ids[name]]
        for part in ['pPr','rPr']:
            oldpart=os.find(W+part);np=dc(refst.find(W+part))
            if np is None:continue
            if part=='pPr':
                num=oldpart.find(W+'numPr') if oldpart is not None else None
                for e in np.findall(W+'numPr'):np.remove(e)
                if num is not None:np.append(dc(num))
            setchild(os,part,np)
    # Resolve legacy Mac font names in styles for any secondary roles.
    for f in styles.findall('.//w:rFonts',N):
        for attr in ['ascii','hAnsi','eastAsia','cs']:
            if f.get(W+attr) in ['Songti SC','Heiti SC','仿宋','黑体']:f.set(W+attr,'宋体')
    for member in list(contents):
        if re.match(r'word/(header|footer)\d+\.xml$',member):
            x=E.fromstring(contents[member])
            for f in x.findall('.//w:rFonts',N):
                for attr in ['ascii','hAnsi','eastAsia','cs']:
                    if f.get(W+attr) in ['Songti SC','Heiti SC','仿宋','黑体']:f.set(W+attr,'宋体')
            contents[member]=E.tostring(x,xml_declaration=True,encoding='UTF-8',standalone=True)
    canonicalize(d);canonicalize(styles)
    contents['word/document.xml']=E.tostring(d,xml_declaration=True,encoding='UTF-8',standalone=True)
    contents['word/styles.xml']=E.tostring(styles,xml_declaration=True,encoding='UTF-8',standalone=True)
    target=OUT/source.name
    with ZipFile(target,'w') as z:
        for info in infos:z.writestr(info,contents[info.filename])
    with ZipFile(source) as before,ZipFile(target) as after:
        bdoc=E.fromstring(before.read('word/document.xml'));adoc=E.fromstring(after.read('word/document.xml'))
        assert bdoc.xpath('.//w:t/text()',namespaces=N)==adoc.xpath('.//w:t/text()',namespaces=N),(ch,'text changed')
        changed=[n for n in before.namelist() if before.read(n)!=after.read(n)]
        assert all(n in ['word/document.xml','word/styles.xml'] or re.match(r'word/(header|footer)\d+\.xml$',n) for n in changed)
        assert bdoc.xpath('count(.//w:drawing)',namespaces=N)==adoc.xpath('count(.//w:drawing)',namespaces=N)
    item={'chapter':ch,'source':str(source),'new':str(target),'original_sha256':hashlib.sha256(blob).hexdigest(),'sha256':hashlib.sha256(target.read_bytes()).hexdigest(),'changed':True,'counts':dict(counts),'changed_parts':changed}
    manifest.append(item);print(ch,dict(counts))
(BASE/'manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),'utf-8')
(BASE/'artifact.md').write_text('''# 格式统一执行约定
参考 E:\\写教材\\1013样章\\样章01.docx；基准文件保持原样。
页面A4，沿用基准页边距、页眉页脚距离和网格。项目标题宋体16磅粗体居中；任务宋体15磅常规居中，段前10磅段后3磅、无首行缩进；三级宋体12磅粗体、2倍行距、段前后0；四级依据基准命名样式使用9.5磅、1.5倍行距。正文宋体10.5磅；目标11磅。图题段后4磅，表题段前4磅段后2磅，居中无缩进。表格文字10.5磅、1.25倍行距，普通表头BEBEBE，细黑边框，单元格上下72左右108twip。代码保留缩进，Consolas/宋体9.5磅。
仅更改格式；所有正文文本、标题用词、图片、关系、编号定义以及非格式包部件保持原样。字体和段落属性按角色覆盖，避免直接格式覆盖样式。工作副本渲染、逐页检查后，先备份全部11份原文件，再替换样章02至11。\n''','utf-8')
print('Created working copies; text and media integrity passed.')
