from pathlib import Path
from zipfile import ZipFile
from lxml import etree
from copy import deepcopy
from docx import Document
import re,json,hashlib

BASE=Path(__file__).parent
SOURCE=Path(r'E:\写教材\1013样章')
OUT=BASE/'updated';OUT.mkdir(exist_ok=True)
SNAP=BASE/'originals';SNAP.mkdir(exist_ok=True)
NS={'w':'http://schemas.openxmlformats.org/wordprocessingml/2006/main'}
W='{'+NS['w']+'}'
NUMS={'一':1,'二':2,'三':3,'四':4,'五':5,'六':6,'七':7,'八':8,'九':9,'十':10,'十一':11}
CN=list(NUMS)
def text(p):return ''.join(p.xpath('.//w:t/text()',namespaces=NS)).strip()
def sha(b):return hashlib.sha256(b).hexdigest()
catalog={};ch=None;task=None;pending=None;part=''
for p in Document(SOURCE/'1013改_AI+Unity游戏设计开发实战_目录.docx').paragraphs:
    s=p.text.strip()
    if not s:continue
    if s.startswith('PART'):part=s;continue
    m=re.match(r'^项目(十一|十|[一二三四五六七八九])\s*(.+)',s)
    if m:
        ch=NUMS[m[1]];catalog[ch]={'title':s,'part':part,'tasks':[]};task=None;pending=None
    elif ch:
        if s.startswith('【'):
            task=None;pending={'【项目实训】':'training','【拓展练习】':'extension'}.get(s)
        elif pending:catalog[ch][pending]=s;pending=None
        elif re.match(r'^任务[一二三四]\s',s):
            task={'title':s,'sections':[]};catalog[ch]['tasks'].append(task)
        elif task is not None and re.match(r'^[一二三四五六七八九十]+、',s):task['sections'].append(s)
assert sorted(catalog)==list(range(1,12))
assert sum(len(x['tasks']) for x in catalog.values())==34
assert sum(len(t['sections']) for x in catalog.values() for t in x['tasks'])==101
(BASE/'authoritative_catalog.json').write_text(json.dumps(catalog,ensure_ascii=False,indent=2),encoding='utf-8')

# Contiguous groups preserve the complete original order of text, tables,
# code listings and illustrations while matching the approved directory.
GROUPS={6:[[[0],[1,2,3],[4]],[[0,1,2,3],[4,5],[6]],[[0,1,2],[3],[4]]],
        7:[[[0,1],[2,3],[4,5]],[[0,1,2,3],[4,5],[6]],[[0,1],[2,3],[4,5,6]]],
        8:[[[0,1,2,3],[4],[5,6]],[[0,1],[2,3,4],[5]],[[0,1,2],[3,4,5,6,7],[8,9,10]]],
        9:[[[0,1],[2,3,4],[5]],[[0,1],[2,3],[4]],[[0,1,2,3,4],[5,6],[7]]]}

def getprop(p,tag):
    pp=p.find(W+'pPr')
    if pp is None:pp=etree.Element(W+'pPr');p.insert(0,pp)
    e=pp.find(W+tag)
    if e is None:e=etree.SubElement(pp,W+tag)
    return e
def setstyle(p,style,level):
    getprop(p,'pStyle').set(W+'val',style)
    getprop(p,'outlineLvl').set(W+'val',str(level))
def write_text(p,s):
    nodes=p.xpath('.//w:t',namespaces=NS)
    if nodes:
        nodes[0].text=s
        for t in nodes[1:]:t.text=''
    else:
        r=etree.SubElement(p,W+'r');etree.SubElement(r,W+'t').text=s
def clone_heading(p):
    p=deepcopy(p)
    for key in list(p.attrib):
        if key.endswith('paraId') or key.endswith('textId'):del p.attrib[key]
    for x in p.xpath('.//w:bookmarkStart | .//w:bookmarkEnd',namespaces=NS):x.getparent().remove(x)
    return p

manifest=[];allchanges=[]
for ch in range(1,12):
    file=SOURCE/f'样章{ch:02d}.docx';raw=file.read_bytes();(SNAP/file.name).write_bytes(raw)
    with ZipFile(file) as z:members={n:z.read(n) for n in z.namelist()};infos=z.infolist()
    root=etree.fromstring(members['word/document.xml']);body=root.find('w:body',NS)
    doc=Document(file);styles={s.name:s.style_id for s in doc.styles}
    reverse={s.style_id:s.name for s in doc.styles}
    def sty(p):
        q=p.find('w:pPr/w:pStyle',NS)
        return reverse.get(q.get(W+'val'),'') if q is not None else 'Normal'
    ps=body.findall(W+'p');tasks=[];active=None
    for p in ps:
        s=text(p)
        if sty(p)=='任务' and re.match(r'^任务[一二三四]\s*',s):
            active={'p':p,'sections':[]};tasks.append(active)
        elif s=='【项目实训】':active=None
        elif active is not None and sty(p)=='三级一、' and s:active['sections'].append(p)
    assert len(tasks)==len(catalog[ch]['tasks']),(ch,len(tasks))
    editables=set()
    title_changes=[]
    def change(p,s,kind):
        before=text(p)
        if before==s:return
        editables.add(p);write_text(p,s)
        title_changes.append({'kind':kind,'before':before,'after':s})
    # Record original body children before modifications for exact preservation checks.
    original_children=list(body)
    original_xml={p:etree.tostring(p) for p in original_children}
    originals_text=[text(p) for p in ps]
    # Main chapter and part labels.
    project=next(p for p in ps if re.match(r'^项目(十一|十|[一二三四五六七八九])',text(p)) and sty(p)=='项目')
    change(project,catalog[ch]['title'],'project')
    for p in ps:
        if text(p).startswith('PART'):change(p,catalog[ch]['part'],'part')
    heading_template=tasks[0]['sections'][0]
    for i,(current,desired) in enumerate(zip(tasks,catalog[ch]['tasks'])):
        change(current['p'],desired['title'],'task')
        if ch not in GROUPS:
            assert len(current['sections'])==len(desired['sections']),(ch,i)
            for p,s in zip(current['sections'],desired['sections']):change(p,s,'section')
        else:
            groups=GROUPS[ch][i]
            assert [k for a in groups for k in a]==list(range(len(current['sections'])))
            for s,ids in zip(desired['sections'],groups):
                if len(ids)==1:
                    change(current['sections'][ids[0]],s,'section')
                else:
                    first=current['sections'][ids[0]]
                    new=clone_heading(heading_template);write_text(new,s)
                    setstyle(new,styles['三级一、'],2)
                    getprop(new,'keepNext')
                    body.insert(body.index(first),new)
                    title_changes.append({'kind':'new_section','before':'','after':s})
                    for j,idx in enumerate(ids,1):
                        p=current['sections'][idx]
                        old=text(p);sublabel=re.sub(r'^[一二三四五六七八九十]+、','',old)
                        change(p,f'{j}. {sublabel}','subordinate_operation')
                        editables.add(p);setstyle(p,styles['四级1.'],3)
                        getprop(p,'keepNext')
                        # Explicitly use the existing fourth-level typography.
                        rstyle=doc.styles['四级1.']._element.find(W+'rPr')
                        for r in p.findall(W+'r'):
                            rpr=r.find(W+'rPr')
                            if rpr is None:rpr=etree.Element(W+'rPr');r.insert(0,rpr)
                            for tag in ['b','bCs','sz','szCs']:
                                for oldprop in list(rpr.findall(W+tag)):rpr.remove(oldprop)
                            for tag in ['sz','szCs']:
                                pr=rstyle.find(W+tag) if rstyle is not None else None
                                if pr is not None:rpr.append(deepcopy(pr))
    # Activity names, including any exact matching titles inside task tables.
    ps=body.findall(W+'p')
    for label,key in [('【项目实训】','training'),('【拓展练习】','extension')]:
        p=next(p for p in ps if text(p)==label)
        desired=catalog[ch][key];after=p.getnext()
        while after is not None and after.tag==W+'p' and not text(after):after=after.getnext()
        if key=='training' and ch in [1,2]:
            new=clone_heading(current['p']);write_text(new,desired)
            body.insert(body.index(p)+1,new)
            title_changes.append({'kind':'new_training_title','before':'','after':desired})
        else:
            assert after is not None and after.tag==W+'p'
            previous=text(after);change(after,desired,key)
            if previous!=desired:
                for tp in body.xpath('.//w:tbl//w:p',namespaces=NS):
                    if text(tp)==previous:
                        write_text(tp,desired)
                        # The parent table is the unit checked by the preservation invariant.
                        top=tp
                        while top.getparent() is not body:top=top.getparent()
                        editables.add(top)
                        title_changes.append({'kind':'table_activity_title','before':previous,'after':desired})
    # Embedded example-log headings are subordinate to chapter 2's main sections.
    if ch==2:
        for p in body.findall(W+'p'):
            if sty(p)=='Heading 1':
                editables.add(p);setstyle(p,styles['四级1.'],3)
                title_changes.append({'kind':'example_log_level','before':text(p),'after':text(p)})

    # All original body elements remain in exactly the same order; all non-heading
    # body elements are byte-identical at XML level.
    surviving=[p for p in list(body) if p in original_xml]
    assert surviving==original_children
    for p in original_children:
        if p not in editables:assert etree.tostring(p)==original_xml[p],(ch,text(p)[:50])
    xml=etree.tostring(root,xml_declaration=True,encoding='UTF-8',standalone=True)
    out=OUT/file.name
    with ZipFile(out,'w') as z:
        for entry in infos:z.writestr(entry,xml if entry.filename=='word/document.xml' else members[entry.filename])
    with ZipFile(out) as z:
        assert all(z.read(n)==b for n,b in members.items() if n!='word/document.xml')
    d=Document(out);current_task=None;outline=[]
    for p in d.paragraphs:
        s=p.text.strip()
        if p.style.name=='任务' and re.match(r'^任务[一二三四]\s',s):
            current_task={'title':s,'sections':[]};outline.append(current_task)
        elif s=='【项目实训】':current_task=None
        elif current_task is not None and p.style.name=='三级一、' and s:current_task['sections'].append(s)
    assert outline==catalog[ch]['tasks'],(ch,outline)
    full=[p.text.strip() for p in d.paragraphs]
    for key in ['training','extension']:assert catalog[ch][key] in full
    item={'chapter':ch,'name':file.name,'source':str(file),'new':str(out),'source_sha256':sha(raw),
          'new_sha256':sha(out.read_bytes()),'changes':len(title_changes),'media_files':sum(n.startswith('word/media/') for n in members),
          'unchanged_non_document_parts':len(members)-1,'body_elements_preserved':len(original_children),
          'tables':len(d.tables),'images':len(d.inline_shapes)}
    manifest.append(item);allchanges.append({'chapter':ch,'changes':title_changes})
    print(json.dumps(item,ensure_ascii=False),flush=True)
(BASE/'manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8')
(BASE/'changes.json').write_text(json.dumps(allchanges,ensure_ascii=False,indent=2),encoding='utf-8')
print('Validated 11 chapters, 34 tasks, 101 sections; original body order and media preserved.')
