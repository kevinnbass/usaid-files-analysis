"""Recount the figure and check the printed forms and examples in data-v1.2.

L   Official listing, release, file identity and provenance.
P   Each selected name, PDF page, review category, original location and citation.
C   Distinct documents, names, overlap and alternative treatment of labels.
Q   The example passages, their locations and exact page words.
E   Claims, strings in the SVG and their connections.
B   Visible bar lengths, bounding boxes, rules and PNG size.
I   Fixed inputs and reproduced output files.
"""
import argparse
from collections import Counter, defaultdict
from contextlib import closing
from copy import deepcopy
import csv
from hashlib import sha256
from itertools import combinations
from pathlib import Path
import re
import sqlite3
import struct
import unicodedata
from urllib.parse import quote
from xml.etree import ElementTree

ROOT = Path(__file__).resolve().parent
TABLES = ('release','references','names','counts','union','geometry','labels','context')
PATTERNS = {
    'White House': r'(?i)\bwhite house\b',
    'Joe Biden': r'(?i)\bbiden',
    'Vladimir Putin': r'(?i)\bputin\b',
    'WHO': r'\bWHO\b|World Health Organi[sz]ation',
    'NATO': r'\bNATO\b|North Atlantic Treaty Organization',
    'CIA': r'\bCIA\b|Central Intelligence Agency',
    'CDC': r'\bCDC\b|Centers? for Disease Control',
    'Bill Gates': r'(?i)\bbill gates\b',
}
LABELS = {'country label','administration label','policy headline','regime label'}
SOURCE = 'https://raw.githubusercontent.com/kevinnbass/usaid-files-data/main/'
OUTPUTS = {
    'card/card-1.html':'figure.html','card/card-1.png':'usaid_names_01.png',
    'card/claims.tsv':'claims.tsv','card/elements.tsv':'elements.tsv',
    'card/geometry.tsv':'data/geometry.tsv','card/union.tsv':'data/union.tsv',
    'card/counts.tsv':'data/counts.tsv',
}


def read(path):
    with path.open(encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f, delimiter='\t'))


def sha(path):
    return sha256(path.read_bytes()).hexdigest()


def normalize(text):
    return ' '.join(unicodedata.normalize('NFKC',text).replace('\u200b','').replace('\u00ad','').split())


def test(ok, code, why):
    if not ok:
        raise ValueError(code + ' ' + why)


def keyed(rows, key, code):
    mapping = {r[key]:r for r in rows}
    test(len(rows)==len(mapping),code,'duplicate '+key)
    return mapping


def load(data):
    obj = {k:read(ROOT/'data'/(k+'.tsv')) for k in TABLES}
    obj.update({k:read(ROOT/(k+'.tsv')) for k in ['claims','elements']})
    dbpath = data.resolve()/'usaid_files.sqlite'
    with closing(sqlite3.connect(dbpath.as_uri()+'?mode=ro&immutable=1',uri=True)) as db:
        db.row_factory = sqlite3.Row
        obj['docs'] = {r['id']:dict(r) for r in db.execute('SELECT * FROM documents')}
        pages = defaultdict(list)
        for doc,number,text in db.execute('SELECT doc_id,page,text FROM pages'):
            pages[doc,number].append(normalize(text))
        obj['pages'] = dict(pages)
    obj['official'] = keyed(read(data/'proof/official_listing.tsv'),'id','L')
    obj['proof'] = keyed(read(data/'proof/verification.tsv'),'id','L')
    obj['originals'] = {i:sha(data/obj['docs'][i]['file_in_this_repository'])
                        for i in {r['doc_id'] for r in obj['references']}}
    html = (ROOT/'figure.html').read_text(encoding='utf-8')
    svg = ElementTree.fromstring(html[html.index('<svg '):html.index('</svg>')+6])
    nodes = [n for n in svg if n.get('id')]
    obj['svg'] = {n.get('id'):n for n in nodes}
    test(len(nodes)==len(obj['svg']), 'E','repeated SVG identifier')
    obj['size'] = struct.unpack('>II', (ROOT/'usaid_names_01.png').read_bytes()[16:24])
    return obj


def check(s):
    release = keyed(s['release'],'doc_id','L')
    docs, pages = s['docs'],s['pages']
    test(len(release)==459 and release.keys()==docs.keys()==s['official'].keys()==s['proof'].keys(),'L','release IDs')
    units = Counter(doc for doc,num in pages)
    for i,r in release.items():
        d,source,proof = docs[i],s['official'][i],s['proof'][i]
        test(d['filename']==source['filename']==proof['filename'],'L','filename '+i)
        test(str(d['batch'])==r['batch']==source['batch']==proof['batch'],'L','batch '+i)
        test(d['sha256']==r['sha256']==proof['sha256'] and proof['verdict']==r['proof'],'L','copy proof '+i)
        test(r['type']==Path(d['filename']).suffix[1:].lower(),'L','format '+i)
        test(units[i]==int(r['pages_sheets_or_segments']),'L','unit count '+i)
    test(Counter(r['batch'] for r in release.values())=={'1':248,'2':211},'L','batch split')
    test(Counter(r['type'] for r in release.values())=={'pdf':453,'xlsx':3,'mp4':3},'L','formats')
    test(Counter(r['proof'] for r in release.values())=={'VERIFIED_OFFICIAL':456,'VERIFIED_NAME_HASH':3},'L','provenance')
    test(len(pages)==3315,'L','number of units')
    names = keyed(s['names'],'name','P')
    test(list(names)==list(PATTERNS),'P','name roster')
    byname,byfile = defaultdict(set),defaultdict(set)
    alternative = defaultdict(set)
    refs = {}
    for row in s['references']:
        i,n,page = row['doc_id'],row['name'],int(row['pdf_page'])
        test(i in release and n in names and (i,n) not in refs,'P','unknown or duplicate reference '+i)
        test(release[i]['type']=='pdf' and (i,page) in pages,'P','PDF page '+i)
        test(row['sha256']==docs[i]['sha256']==s['originals'].get(i),'P','original hash '+i)
        pdf = SOURCE + quote(docs[i]['file_in_this_repository'],safe='/') + '#page=' + str(page)
        test(pdf==row['saved_pdf'] and docs[i]['address_on_usaid_gov']==row['agency_address'],'P','file link '+i)
        test(any(re.search(PATTERNS[n],t) for t in pages[i,page]),'P','no selected form at page '+i)
        byname[n].add(i)
        byfile[i].add(n)
        refs[i,n] = (page,row['form'])
        if row['form'] not in LABELS:
            alternative[n].add(i)
    test(refs.get(('publication-045','Joe Biden'))==(6,'personal reference'),'P','Biden page')
    test(refs.get(('publication-049','Vladimir Putin'))==(83,'personal reference'),'P','Putin page')
    test(refs.get(('publication-064','CDC'))==(15,'logo on slide'),'P','logo')
    test(refs.get(('publication-049','CIA'))==(45,'photograph of a sign'),'P','sign')
    test(byfile.get('publication-043')=={'NATO','CIA'},'P','one document under two names')
    test(byname['Bill Gates']=={'publication-049','publication-003'},'P','two files with repeated examples')
    test({i for i in byfile if release[i]['proof']=='VERIFIED_NAME_HASH'}=={'publication-164'},'P','provenance in selected files')
    test(len(refs)==96 and len(byfile)==len(set(s['originals'].values()))==69,'C','distinct identities')
    test(Counter(release[i]['batch'] for i in byfile)=={'1':38,'2':31},'C','positive batch split')
    test(Counter(map(len,byfile.values()))=={1:53,2:11,3:2,4:1,5:1,6:1},'C','overlap distribution')
    type_ids = {k:set().union(*(byname[n] for n in names if names[n]['kind']==k)) for k in ('body','person')}
    test([len(type_ids['person']),len(type_ids['body']),len(type_ids['body']&type_ids['person'])]==[28,53,12],'C','people and institutions')
    test(len(set().union(*alternative.values()))==61 and sum(map(len,alternative.values()))==84,'C','without standalone labels')
    test([len(alternative[n]) for n in ('Joe Biden','Vladimir Putin')]==[11,8],'C','narrower file groups')
    test([len(byname[n]) for n in names]==[28,19,12,11,11,7,6,2],'C','published counts')
    counts = keyed(s['counts'],'name','C')
    union = keyed(s['union'],'doc_id','C')
    test(list(counts)==list(names) and union.keys()==byfile.keys(),'C','file and name lists')
    for n,row in counts.items():
        test(int(row['files'])==len(byname[n]) and int(row['files_without_standalone_labels'])==len(alternative[n]),'C',n)
        test(row['doc_ids'].split(' | ')==sorted(byname[n]),'C','IDs for '+n)
    for i,row in union.items():
        test(int(row['number_of_names'])==len(byfile[i]) and row['names'].split(' | ')==[n for n in names if n in byfile[i]],'C','file '+i)
    notes = keyed(s['context'],'id','Q')
    test(len(notes)==36,'Q','example citations')
    for key,row in notes.items():
        page = (row['document'],int(row['page']))
        test(page in pages and page[0] in byfile,'Q','unknown page '+key)
        test(row['kind']=='page' and row['passage']=='' and row['where'] and row['basis'],'Q','page attribution '+key)
        test(any(normalize(row['value']) in t for t in pages[page]),'Q','words on page '+key)
    test(notes['W:accurate']['value']=='factually accurate information that could be misrepresented to discredit the US','Q','misrepresentation qualification')
    test(notes['W:ethiopia']['page']=='1' and notes['W:violence']['page']=='2' and notes['W:pilot']['page']=='1','Q','distinct examples')
    quantities = dict(union=len(byfile),files=len(release),overlap=sum(len(v)>1 for v in byfile.values()),names=len(names))
    claim_values = {'C:'+k:str(v) for k,v in quantities.items()}
    labels = keyed(s['labels'],'element','E')
    texts,links = {},{}
    other={'title':['C:names'],'total':['C:union','C:files'],'lead':['C:union'],'overlap':['C:overlap']}
    for k,row in labels.items():
        texts[k]=row['text'].format(**quantities)
        claim_values['F:'+k]=row['text']
        links[k]=other.get(k,[])+['F:'+k]
    for j,n in enumerate(names,1):
        for key,value,code in [('name'+str(j),names[n]['label'],'F:'),('files'+str(j),str(len(byname[n])),'C:')]:
            texts[key]=value
            claim_values[code+key]=value
            links[key]=[code+key]
    claims = keyed(s['claims'],'id','E')
    test(claims.keys()==claim_values.keys(),'E','claim set')
    for key,value in claim_values.items():
        test(claims[key]['kind']==('count' if key.startswith('C:') else 'fixed'),'E','claim type '+key)
        test(value==claims[key]['value'] and claims[key]['basis'],'E','claim value '+key)
    elements = keyed(s['elements'],'element','E')
    test(len(elements)==len(texts)==28,'E','visible text count')
    for key,value in texts.items():
        el=elements.get('c1.'+key)
        test(el and el['card']=='1' and el['text']==value and not el['waiting'],'E','visible label '+key)
        test(el['claims'].split()==links[key] and el['whose_words']=='','E','claim connection '+key)
        test(key in s['svg'] and s['svg'][key].text==value,'E','SVG text '+key)
    boxes=keyed(s['geometry'],'element','B')
    test(s['size']==(3000,3000) and boxes.keys()==s['svg'].keys(),'B','picture size and node list')
    coords={}
    for key,box in boxes.items():
        left,top,right,bottom=(int(box[k]) for k in ['left','top','right','bottom'])
        test(127<=left<right<=2873 and 0<top<bottom<3000,'B','margins '+key)
        coords[key]=(left,top,right,bottom)
        node=s['svg'][key]
        if key in texts:
            test(int(node.get('font-size'))>=70,'B','text size '+key)
        else:
            test((left,top,right-left,bottom-top)==tuple(int(node.get(k)) for k in ['x','y','width','height']),'B','rule or bar '+key)
    for a,b in combinations(coords,2):
        x,y,r,f=coords[a]
        u,v,w,h=coords[b]
        test(r<=u or x>=w or f<=v or y>=h,'B','overlap '+a+' and '+b)
    peak=max(map(len,byname.values()))
    for j,n in enumerate(names,1):
        key='bar'+str(j)
        x,y,r,f=coords[key]
        test(x==1170 and f-y==46 and r-x==round(1386*len(byname[n])/peak),'B','bar scale '+n)
    return len(elements)


def controls(obj):
    cases = [('release',0,'batch','3','L'),('release',2,'proof','unknown','L'),
             ('references',0,'pdf_page','999','P'),('references',0,'saved_pdf','broken','P'),
             ('references',0,'sha256','incomplete','P'),('counts',0,'files','27','C'),
             ('counts',1,'files_without_standalone_labels','19','C'),
             ('counts',2,'doc_ids','one file','C'),('union',0,'number_of_names','2','C'),
             ('context',0,'value','wording absent on this page','Q'),
             ('context',1,'passage','attributed to a different passage','Q'),
             ('claims',1,'value','96','E'),('elements',3,'text','96 of 459 files','E'),
             ('elements',6,'claims','C:union','E'),('geometry',0,'left','-5','B')]
    for table,pos,col,value,rule in cases:
        sample=dict(obj)
        sample[table]=deepcopy(obj[table])
        sample[table][pos][col]=value
        try:
            check(sample)
        except ValueError as error:
            test(str(error).startswith(rule+' '),'control',str(error))
        else:
            raise ValueError('control missed '+table+' '+col)
    return len(cases)


def files(data):
    for row in read(ROOT/'build/INPUTS.tsv'):
        p=(ROOT if row['where']=='this pack' else data)/row['input']
        test(sha(p)==row['sha256'],'I','input '+row['input'])
    lines=(ROOT/'build/EXPECTED.sha256').read_text().splitlines()
    published={n:h for h,n in (line.split('  ',1) for line in lines)}
    test(published.keys()==OUTPUTS.keys(),'I','output names')
    for name,path in OUTPUTS.items():
        test(sha(ROOT/path)==published[name],'I','output '+path)


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--data',type=Path,required=True)
    ap.add_argument('--control',action='store_true')
    args=ap.parse_args()
    files(args.data)
    obj=load(args.data)
    total=check(obj)
    print('L 459 files matched to the official listing and the data release')
    print('P 69 original PDFs and 96 printed references matched')
    print('C 69 distinct files, 16 with more than one name, 61 without standalone labels')
    print('Q 36 supporting passages checked against their pages')
    print('E 28 strings and 32 claims matched to the figure')
    print('B Eight bars and all 54 positions checked')
    print('I Input and output hashes agree')
    if args.control:
        n=controls(obj)
        print(f'CONTROL PASS: {n} of {n} changes reported')
    else:
        print(f'CHECK PASS {total} elements')


if __name__=='__main__':
    main()
