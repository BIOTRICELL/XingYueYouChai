from pathlib import Path
from zipfile import ZipFile
from lxml import etree
from copy import deepcopy
import json,hashlib,re
from docx import Document

BASE=Path(__file__).parent
SOURCE=Path(r'E:\写教材\1006改_AI+Unity游戏设计开发实战_目录.docx')
OUTPUT=BASE/'catalog_updated.docx'
NS={'w':'http://schemas.openxmlformats.org/wordprocessingml/2006/main'}
W='{'+NS['w']+'}'
plans=json.loads((BASE/'proposed_titles.json').read_text(encoding='utf-8'))
extensions={}
for ch in range(1,12):
    rows=json.loads((BASE/f'ch{ch:02d}.json').read_text(encoding='utf-8'))
    for i,row in enumerate(rows):
        if row['text']=='【拓展练习】':extensions[ch]=rows[i+1]['text']

with ZipFile(SOURCE) as z:
    original_members={n:z.read(n) for n in z.namelist()}
    root=etree.fromstring(z.read('word/document.xml'))
    info=z.infolist()
body=root.find('w:body',NS)
paras=body.findall('w:p',NS)
def ptext(p):return ''.join(p.itertext()) if False else ''.join(p.xpath('.//w:t/text()',namespaces=NS))
def prop(parent,tag,**attrs):
    e=parent.find(W+tag)
    if e is None:e=etree.SubElement(parent,W+tag)
    for k,v in attrs.items():e.set(W+k,str(v))
    return e
def paragraph(template,s,keep=False,indent=None):
    p=deepcopy(template)
    rpr=p.find('w:r/w:rPr',NS)
    if rpr is not None:rpr=deepcopy(rpr)
    ppr=p.find('w:pPr',NS)
    if ppr is None:ppr=etree.Element(W+'pPr');p.insert(0,ppr)
    # Numbering is written explicitly and consistently in the updated outline.
    for x in list(ppr):
        if x.tag in [W+'numPr',W+'keepNext',W+'pageBreakBefore']:ppr.remove(x)
    if keep:prop(ppr,'keepNext')
    if indent is not None:prop(ppr,'ind',left=indent,firstLine=0)
    for child in list(p):
        if child.tag!=W+'pPr':p.remove(child)
    if s:
        run=etree.SubElement(p,W+'r')
        if rpr is not None:run.append(rpr)
        t=etree.SubElement(run,W+'t');t.text=s
        if s[:1].isspace() or s[-1:].isspace():t.set('{http://www.w3.org/XML/1998/namespace}space','preserve')
    return p
templates={
 'title':paras[0], 'blank':paras[1], 'part':paras[2], 'project':paras[3],
 'label':paras[4], 'task':paras[7], 'section':paras[8], 'activity':paras[20]
}
sect=deepcopy(body.find('w:sectPr',NS))
for child in list(body):body.remove(child)
expected=[]
def add(role,s,keep=False,indent=None):
    body.append(paragraph(templates[role],s,keep,indent))
    if s:expected.append(s)
cn=['一','二','三','四','五','六','七','八','九','十','十一']
add('title','AI+Unity游戏设计开发实战')
add('blank','')
for ch in range(1,12):
    if ch in [1,3,11]:
        add('part',{1:'PART01 基础认知篇',3:'PART02 核心技能篇',11:'PART03 综合实战篇'}[ch],True)
    p=plans[str(ch)]
    add('project',p['title'],True)
    for label in ['【项目导读】','【学习目标】','【课时建议】']:add('label',label,True)
    for task in p['tasks']:
        add('task',task['title'],True)
        for i,s in enumerate(task['children']):add('section',cn[i]+'、'+s,indent=360)
    add('label','【项目实训】',True)
    add('activity',p['training'],indent=360)
    add('label','【拓展练习】',True)
    add('activity',extensions[ch],indent=360)
    add('label','【课后思考】')
    if ch<11:add('blank','')
body.append(sect)
document_xml=etree.tostring(root,xml_declaration=True,encoding='UTF-8',standalone=True)
with ZipFile(OUTPUT,'w') as z:
    for item in info:z.writestr(item,document_xml if item.filename=='word/document.xml' else original_members[item.filename])

# Check all text, order, section properties and all unaffected ZIP members.
d=Document(OUTPUT)
actual=[p.text.strip() for p in d.paragraphs if p.text.strip()]
assert actual==expected
assert sum(s.startswith('项目') for s in actual)==11
assert sum(bool(re.match(r'^任务[一二三四] ',s)) for s in actual)==34
assert sum(s=='【拓展练习】' for s in actual)==11
assert sum(bool(re.match(r'^[一二三]、',s)) for s in actual)==101
with ZipFile(OUTPUT) as z:
    assert set(z.namelist())==set(original_members)
    assert all(z.read(n)==v for n,v in original_members.items() if n!='word/document.xml')
for ch in range(1,12):
    start=actual.index(plans[str(ch)]['title'])
    end=actual.index(plans[str(ch+1)]['title']) if ch<11 else len(actual)
    chunk=actual[start:end]
    assert chunk.index('【项目实训】')<chunk.index('【拓展练习】')<chunk.index('【课后思考】')
report={'source':str(SOURCE),'source_sha256':hashlib.sha256(SOURCE.read_bytes()).hexdigest(),
        'output':str(OUTPUT),'output_sha256':hashlib.sha256(OUTPUT.read_bytes()).hexdigest(),
        'projects':11,'tasks':34,'sections':101,'extension_exercises':11,'nonempty_paragraphs':len(expected),
        'unchanged_package_parts':len(original_members)-1,'changed_package_part':'word/document.xml'}
(BASE/'catalog_update_validation.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(report,ensure_ascii=False,indent=2))
