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

REFDIR=SRC/'格式统一前备份_20261013_144857'
ref=REFDIR/'样章03.docx'
with ZipFile(ref) as z:
    refdata={n:z.read(n) for n in z.namelist()}
rd=E.fromstring(refdata['word/document.xml']);rs=E.fromstring(refdata['word/styles.xml']);rm=Model(rs)
rp=rd.find(W+'body').findall(W+'p')
with ZipFile(REFDIR/'样章02.docx') as z:
    rd2=E.fromstring(z.read('word/document.xml'));rm2=Model(E.fromstring(z.read('word/styles.xml')))
rp2=rd2.find(W+'body').findall(W+'p')
def findtext(ps,start):return next(p for p in ps if txt(p).strip().startswith(start))
templates={
 'project':next(p for p in rp if rm.para(p)[0]=='项目'),
 'task':next(p for p in rp if rm.para(p)[0]=='任务'),
 'third':next(p for p in rp if rm.para(p)[0]=='三级一、'),
 'body':rp[4], 'goal_heading':findtext(rp,'知识目标'),
 'goal_body':rp[rp.index(findtext(rp,'知识目标'))+1],
 'column':findtext(rp,'【项目导读】'),
 'table_caption':next(p for p in rp if re.match(r'^表3-',txt(p))),
}
rt=rd.find('.//w:tbl',N)
templates['cell_header']=rt.find('.//w:tr/w:tc/w:p',N)
templates['cell_body']=rt.findall(W+'tr')[1].find('.//w:p',N)
ref_layout={k:rm.para(p)[2] for k,p in templates.items()}
figure2=next(p for p in rp2 if re.match(r'^图2-',txt(p)))
ref_layout['figure']=rm2.para(figure2)[2]
fourth2=next(p for p in rp2 if rm2.para(p)[0]=='四级1.')
ref_layout['fourth']=rm2.para(fourth2)[2]
ref_column_layout={txt(p).strip():rm.para(p)[2] for p in rp if txt(p).strip().startswith('【')}
ref_cell=rt.find('.//w:tcPr',N)
layout_names={'spacing','ind','jc','snapToGrid','contextualSpacing','adjustRightInd','textAlignment','tabs','outlineLvl','keepNext','keepLines','widowControl'}
sizes={'project':32,'task':30,'third':24,'fourth':21,'body':21,'goal_heading':21,'goal_body':21,'column':21,'figure':21,'table_caption':21,'cell_header':21,'cell_body':21,'code':19}
def normalize_paragraph(p,role,oldmodel,alignment=None):
    if not txt(p).strip() and not p.xpath('.//w:fldChar',namespaces=N):return
    runs=list(p.xpath('./w:r|./w:hyperlink/w:r',namespaces=N))
    old=[oldmodel.run(p,r) for r in runs]
    oldstyle,_,oldpp=oldmodel.para(p)
    pp=ensure(p,'pPr')
    template=ref_column_layout.get(txt(p).strip(),ref_layout['column']) if role=='column' else ref_layout.get(role,ref_layout['body'])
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
        setchild(pp,'spacing',before=0 if role=='code' else 60,after=0 if role=='code' else 60,line=240 if role=='code' else 300,lineRule='auto')
        setchild(pp,'keepNext',val=1 if role=='cell_header' else 0)
        if role=='code':setchild(pp,'widowControl',val=1)
    if role=='table_caption':setchild(pp,'keepNext',val=1)
    if re.match(r'^代码\s*\d+[-－—]\d+',txt(p).strip()):setchild(pp,'keepNext',val=1)
    if role=='goal_body':setchild(pp,'keepNext',val=0)
    # Paragraph mark formatting is explicit too, so appended text stays consistent.
    mark=ensure(pp,'rPr')
    for r,rp_old in list(zip(runs,old))+[(None,{})]:
        rpr=mark if r is None else ensure(r,'rPr')
        for name in ['rStyle','rFonts','sz','szCs','color','spacing','w','position','kern']:
            for e in rpr.findall(W+name):rpr.remove(e)
        latin='Consolas' if role=='code' else 'Times New Roman'
        setchild(rpr,'rFonts',ascii=latin,hAnsi=latin,eastAsia='仿宋' if role=='fourth' else '宋体',cs=latin)
        setchild(rpr,'sz',val=sizes[role]);setchild(rpr,'szCs',val=sizes[role])
        setchild(rpr,'color',val='000000')
        if role=='column' and txt(p).strip()=='【拓展练习】':bold=False
        elif role in ['project','task','third','goal_heading','column','cell_header']:bold=True
        elif role in ['task','fourth','figure','table_caption','goal_body','code']:bold=False
        else:bold=truth(rp_old.get('b'))
        setchild(rpr,'b',val=int(bold));setchild(rpr,'bCs',val=int(bold))
        setchild(rpr,'highlight',val='none')

manifest=[]
for ch in range(4,12):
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
        code_lines=len(table.xpath('.//w:br',namespaces=N))+tt.count('\n')+len(table.findall('.//w:p',N))
        tp=ensure(table,'tblPr')
        setchild(tp,'tblCellMar',rt.find('w:tblPr/w:tblCellMar',N))
        setchild(tp,'jc',val='center')
        # Same thin black grid as sample 01, retaining each table's column widths.
        bd=elem('tblBorders')
        for edge in ['top','left','bottom','right','insideH','insideV']:bd.append(elem(edge,val='single',color='7F7F7F',sz=6,space=0))
        setchild(tp,'tblBorders',bd)
        for i,row in enumerate(rows):
            trp=ensure(row,'trPr')
            if not code or code_lines<=48:setchild(trp,'cantSplit',val=1)
            for h in trp.findall(W+'trHeight'):
                if h.get(W+'hRule')=='exact':h.set(W+'hRule','atLeast')
            if i==0 and not single:setchild(trp,'tblHeader',val=1)
            for cell in row.findall(W+'tc'):
                cp=ensure(cell,'tcPr');setchild(cp,'vAlign',val='center')
                setchild(cp,'tcMar',ref_cell.find(W+'tcMar'))
                setchild(cp,'tcBorders',bd)
                # tcBorders uses cell edge names; discard table-only interior edges.
                cb=cp.find(W+'tblBorders')
                if cb is not None:cp.remove(cb)
                cb=elem('tcBorders')
                for edge in ['top','left','bottom','right']:cb.append(elem(edge,val='single',color='7F7F7F',sz=6,space=0))
                setchild(cp,'tcBorders',cb)
                setchild(cp,'shd',val='clear',color='auto',fill='D9D9D9' if i==0 and not single else 'FFFFFF')
                for p in cell.findall(W+'p'):
                    oldalign=val(om.para(p)[2].get('jc'),'left')
                    role='code' if code else 'cell_body' if single or i else 'cell_header'
                    normalize_paragraph(p,role,om,alignment='center' if role=='cell_header' else oldalign)
                    if code and code_lines<=48:setchild(ensure(p,'pPr'),'keepLines',val=1)
                    counts[role]+=1
    # Keep existing pictures and their following captions together.
    children=list(d.find(W+'body'))
    for i,p in enumerate(children):
        if p.tag!=W+'p' or not p.xpath('.//w:drawing|.//w:pict',namespaces=N):continue
        chain=[p]
        for nxt in children[i+1:i+5]:
            if nxt.tag!=W+'p':break
            if not txt(nxt).strip():chain.append(nxt);continue
            if re.match(r'^图\s*\d+[-－—]\d+',txt(nxt).strip()):
                for q in chain:setchild(ensure(q,'pPr'),'keepNext',val=1)
            break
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
(BASE/'artifact.md').write_text('# 样章04至11按备份版02和03复核格式\n参考文件位于 E:\\写教材\\1013样章\\格式统一前备份_20261013_144857。用户已选择03为主、02补充。参考文件及正文图片全部保留。\n03主要规则：中文宋体、西文Times New Roman；项目16磅粗体居中；任务15磅粗体居中，段前10磅段后3磅；三级12磅粗体，段前6磅段后0，2倍行距；普通正文和学习目标10.5磅、1.25倍行距、首行420twip；目标类别加粗；栏目按03相同名称逐项复制。普通表格表头D9D9D9、0.75磅7F7F7F边框、文字10.5磅、1.25倍行距、段前后3磅，单元格上下80左右90twip。表题按03，截图图题按02：居中、首行0、段后4磅。四级操作标题按02现有四级段落实例：仿宋10.5磅。代码使用Consolas/宋体9.5磅保留缩进。\n只改格式，不改文字和媒体，按哈希及XML文本确认。先渲染检查，再备份和替换04至11；不修改01至03及用户提供的备份版02、03。\n','utf-8')
print('Created working copies; text and media integrity passed.')
