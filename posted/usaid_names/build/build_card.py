"""Rebuild the USAID Files name count and its square chart offline."""
import argparse
import base64
from collections import Counter, defaultdict
import csv
from functools import lru_cache
from hashlib import sha256
from html import escape
import io
from pathlib import Path
from urllib.parse import unquote
import re
import sqlite3
from contextlib import closing

from PIL import Image, ImageDraw, ImageFont

BUILD = Path(__file__).resolve().parent
ROOT = BUILD.parent
SIZE = 3000
LEFT, RIGHT = 135, 2865
PICTURE = 'card-1.png'
STYLE = {
    'paper':'#faf9f5', 'ink':'#141413', 'secondary':'#4a4843', 'muted':'#77736a',
    'line':'#e1dcd0', 'accent':'#c96442', 'warm':'#9a3e20',
    'kicker':('inter',75,650,'muted'), 'title':('newsreader',192,650,'ink'),
    'total':('newsreader',336,650,'ink'), 'lead':('inter',111,610,'ink'),
    'head':('inter',83,650,'secondary'), 'name':('inter',103,540,'ink'),
    'number':('inter',110,650,'ink'), 'point':('inter',94,650,'warm'),
    'explain':('inter',83,470,'secondary'), 'principle':('inter',83,620,'ink')
}
PDF_PREFIX = 'https://raw.githubusercontent.com/kevinnbass/usaid-files-data/main/originals/'
LABELS = {'administration label', 'policy headline', 'country label', 'regime label'}


def require(condition, explanation):
    if not condition:
        raise ValueError(explanation)


def table(head, rows):
    buffer = io.StringIO(newline='')
    writer = csv.writer(buffer, delimiter='\t', lineterminator='\n')
    writer.writerow(head.split())
    writer.writerows(rows)
    return buffer.getvalue().encode('utf-8')


def read(name):
    raw = (ROOT / 'data' / (name + '.tsv')).read_text(encoding='utf-8')
    rows = list(csv.DictReader(io.StringIO(raw), delimiter='\t'))
    require(rows and all(None not in row and all(row.values()) for row in rows), name + ' cell')
    return rows


def index(rows, key):
    result = {row[key]: row for row in rows}
    require(len(result) == len(rows), 'duplicate ' + key)
    return result


def count(release, references, names):
    files = index(release, 'doc_id')
    selected = index(names, 'name')
    require(len(selected) == len({r['label'] for r in names}) == 8, 'names')
    require(Counter(r['kind'] for r in names) == {'person':3,'body':5}, 'roster types')
    require(Counter(r['batch'] for r in release) == {'1':248,'2':211}, 'batch totals')
    require(Counter(r['type'] for r in release) == {'pdf':453,'xlsx':3,'mp4':3}, 'formats')
    require(Counter(r['proof'] for r in release) == {'VERIFIED_OFFICIAL':456, 'VERIFIED_NAME_HASH':3}, 'proof')
    for row in release:
        require(re.fullmatch('[0-9a-f]{64}', row['sha256']), 'invalid file digest')
        require(int(row['pages_sheets_or_segments']) > 0, 'empty file')
    by_name = defaultdict(set)
    by_doc = defaultdict(set)
    narrower = defaultdict(set)
    locations = {}
    for row in references:
        name, doc, page = row['name'], row['doc_id'], int(row['pdf_page'])
        require(name in selected and doc in files, 'unknown name or file')
        require(name not in by_doc[doc], 'duplicate name and file')
        source = files[doc]
        require(source['sha256'] == row['sha256'] and source['type'] == 'pdf', 'PDF digest')
        require(1 <= page <= int(source['pages_sheets_or_segments']), 'PDF page')
        link = row['saved_pdf']
        require(link.startswith(PDF_PREFIX + 'batch' + source['batch'] + '/'), 'source folder')
        require(link.endswith('#page=' + str(page)), 'source page')
        require(row['agency_address'].startswith('https://www.usaid.gov/'), 'agency URL')
        path = unquote(link.split('#')[0])
        require(locations.setdefault(doc, path) == path, 'inconsistent document URL')
        by_name[name].add(doc)
        by_doc[doc].add(name)
        if row['form'] not in LABELS:
            narrower[name].add(doc)
    require(len({files[doc]['sha256'] for doc in by_doc}) == len(set(locations.values())) == len(by_doc), 'distinct originals')
    totals = dict(union=len(by_doc), files=len(files), entries=len(names), pairs=len(references),
                  overlap=sum(len(group) > 1 for group in by_doc.values()),
                  fewer=len(set().union(*narrower.values())))
    require(totals == dict(union=69, files=459, entries=8, pairs=96, overlap=16, fewer=61), 'published totals')
    require(Counter(files[doc]['batch'] for doc in by_doc) == {'1':38,'2':31}, 'positive batches')
    require([len(by_name[n]) for n in selected] == [28,19,12,11,11,7,6,2], 'per-name counts')
    require(len(narrower['Joe Biden']) == 11 and len(narrower['Vladimir Putin']) == 8, 'narrower labels')
    return totals, by_name, by_doc, narrower


@lru_cache(None)
def face(family, size, weight):
    font = ImageFont.truetype(BUILD / 'fonts' / (family + '.woff2'), size)
    font.set_variation_by_axes([weight,36] if family == 'newsreader' else [18,weight])
    return font


def build(data):
    database = data.resolve() / 'usaid_files.sqlite'
    with closing(sqlite3.connect(database.as_uri() + '?mode=ro&immutable=1', uri=True)) as db:
        catalogue = {i:(str(batch),h) for i,batch,h in db.execute('SELECT id,batch,sha256 FROM documents')}
    release, refs, names, labels = map(read, ('release', 'references', 'names', 'labels'))
    require(catalogue == {r['doc_id']:(r['batch'],r['sha256']) for r in release}, 'data release')
    totals, by_name, by_doc, narrower = count(release, refs, names)
    label_rows = index(labels, 'element')
    words = {k:v['text'].format(**totals) for k,v in label_rows.items()}
    output = {}
    output['counts.tsv'] = table('name files files_without_standalone_labels doc_ids',
        [(n, len(by_name[n]), len(narrower[n]), ' | '.join(sorted(by_name[n]))) for n in by_name])
    output['union.tsv'] = table('doc_id number_of_names names',
        [(doc, len(group), ' | '.join(n['name'] for n in names if n['name'] in group))
         for doc, group in sorted(by_doc.items())])
    img = Image.new('RGB', (SIZE,SIZE), STYLE['paper'])
    pen = ImageDraw.Draw(img)
    elements, claims, geometry, svg = [], [], [], []
    def claim(key, kind, value, basis):
        claims.append((key,kind,str(value),'','','','','',basis))
    claim('C:names','count',len(names),'data/names.tsv | editorial selections')
    claim('C:union','count',len(by_doc),'data/union.tsv | distinct files')
    claim('C:files','count',len(release),'data/release.tsv | original listing')
    claim('C:overlap','count',totals['overlap'],'data/union.tsv | files with multiple names')
    for pos,r in enumerate(names,1):
        claim('C:files'+str(pos),'count',len(by_name[r['name']]),'data/counts.tsv | '+r['name'])
    extra = {'title':['C:names'], 'total':['C:union','C:files'],
             'lead':['C:union'], 'overlap':['C:overlap']}

    def add(key, kind, content, box, source='data/labels.tsv', evidence=''):
        left, top, right, bottom = box
        require(LEFT-8 <= left < right <= RIGHT+8 and 0 < top < bottom < SIZE, 'bounds ' + key + str(box))
        for prior, x, y, r, b in geometry:
            require(right <= x or left >= r or bottom <= y or top >= b, 'collision ' + prior + ' with ' + key)
        geometry.append((key, *box))
        if kind in ('bar','rule'):
            return
        if key.startswith('files'):
            linked = ['C:'+key]
        else:
            fixed = 'F:'+key
            basis = source + (' | '+evidence if evidence else '')
            claim(fixed,'fixed',label_rows[key]['text'] if key in label_rows else content,basis)
            linked = extra.get(key,[]) + [fixed]
        elements.append(('c1.'+key,1,kind,content,' '.join(linked),'',''))

    def text(key, style, x, y, text_value=None, align='left', limit=RIGHT-LEFT,
             source='data/labels.tsv', evidence='', kind='own'):
        content = words[key] if text_value is None else text_value
        family, size, weight, colour = STYLE[style]
        font = face(family, size, weight)
        while size > 77 and font.getlength(content) > limit:
            size -= 1
            font = face(family, size, weight)
        features = ['tnum'] if style == 'number' else []
        tracking = 6 if style == 'kicker' else 0
        width = font.getlength(content, features=features)
        if tracking:
            width = sum(font.getlength(c) for c in content) + tracking * (len(content)-1)
        require(width <= limit, 'wide text ' + key + ' ' + str(width))
        if align == 'right':
            x -= round(width)
        box = pen.textbbox((x,y),content,font=font,anchor='ls',features=features)
        if tracking:
            box = (x, box[1], x+round(width), box[3])
        add(key,kind,content,box,source,evidence)
        if tracking:
            cursor = x
            for c in content:
                pen.text((round(cursor),y),c,font=font,anchor='ls',fill=STYLE[colour])
                cursor += font.getlength(c) + tracking
        else:
            pen.text((x,y),content,font=font,anchor='ls',fill=STYLE[colour],features=features)
        variants='tabular-nums' if features else 'normal'
        optical = 36 if family == 'newsreader' else 18
        svg.append(f'<text id="{key}" x="{x}" y="{y}" fill="{STYLE[colour]}" font-family="{family}" font-size="{size}" font-weight="{weight}" style="letter-spacing:{tracking}px;font-variant-numeric:{variants};font-variation-settings:&quot;opsz&quot; {optical},&quot;wght&quot; {weight}" textLength="{width:.2f}" lengthAdjust="spacingAndGlyphs">{escape(content)}</text>')

    def bar(key, x, y, w, h, colour='line', source='build/build_card.py', evidence=''):
        add(key,'bar' if evidence else 'rule',str(w) + ' px', (x,y,x+w,y+h),source,evidence)
        pen.rectangle((x,y,x+w-1,y+h-1),fill=STYLE[colour])
        svg.append(f'<rect id="{key}" x="{x}" y="{y}" width="{w}" height="{h}" fill="{STYLE[colour]}"/>')

    text('source','kicker',LEFT,130,source='data/references.tsv',evidence='agency_address')
    text('dates','kicker',RIGHT,130,align='right',source='REPRODUCE.md',evidence='Two 2026 releases')
    bar('top',LEFT,175,RIGHT-LEFT,4)
    text('title','title',LEFT,410,source='data/names.tsv',evidence='8 selections',kind='count')
    bar('accent',LEFT,495,20,420,'accent')
    text('total','total',213,751,limit=RIGHT-213,kind='count',source='data/union.tsv | data/release.tsv',evidence='69 distinct IDs | 459 IDs')
    text('lead','lead',213,895,limit=RIGHT-213,source='data/union.tsv',evidence='at least one selected name per row')
    text('label','head',LEFT,1040)
    text('column','head',RIGHT,1040,align='right')
    bar('header',LEFT,1080,RIGHT-LEFT,4)
    bar_x, max_bar = 1170,1386
    peak = max(map(len,by_name.values()))
    for j,row in enumerate(names,1):
        name, label = row['name'],row['label']
        y = 1080 + 168*(j-1)
        num = len(by_name[name])
        value = f'{name} | {num} files'
        text('name'+str(j),'name',LEFT,y+120,label,limit=bar_x-LEFT-35,source='data/names.tsv',evidence=name)
        length = round(max_bar*num/peak)
        bar('bar'+str(j),bar_x,y+62,length,46,'ink','data/counts.tsv',value)
        if length < max_bar:
            bar('track'+str(j),bar_x+length,y+83,max_bar-length,4)
        text('files'+str(j),'number',RIGHT,y+122,str(num),align='right',kind='count',source='data/counts.tsv',evidence=value)
        bar('divider'+str(j),LEFT,y+168,RIGHT-LEFT,4)
    text('overlap','point',LEFT,2542,kind='count',source='data/union.tsv',evidence='16 IDs with at least two names')
    text('copy','explain',LEFT,2638,source='LIMITS.md',evidence='Separate file IDs')
    text('scope1','explain',LEFT,2734,source='data/references.tsv',evidence='form')
    text('scope2','explain',LEFT,2828,source='data/references.tsv',evidence='form')
    text('principle','principle',LEFT,2926,source='LIMITS.md',evidence='What a reference means')
    require(set(words).issubset({r[0][3:] for r in elements}), 'unused wording')
    png=io.BytesIO()
    img.save(png,format='PNG')
    output[PICTURE]=png.getvalue()
    output['elements.tsv']=table('element card kind text claims waiting whose_words',elements)
    output['claims.tsv']=table('id kind value passage document page where printed_as basis',claims)
    output['geometry.tsv']=table('element left top right bottom',geometry)
    fonts=[]
    for family in ('inter','newsreader'):
        encoded=base64.b64encode((BUILD/'fonts'/(family+'.woff2')).read_bytes()).decode('ascii')
        fonts.append(f'@font-face{{font-family:{family};font-weight:200 800;src:url(data:font/woff2;base64,{encoded}) format("woff2")}}')
    alt = ' '.join(e[3] for e in elements)
    html=f'''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{escape(words['title'])}</title><style>
{''.join(fonts)}
body{{margin:0;background:{STYLE['paper']}}}svg{{display:block;width:100%;max-width:1200px;margin:auto}}text{{white-space:pre}}
</style><body><svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {SIZE} {SIZE}" role="img" aria-label="{escape(alt)}">
<rect width="{SIZE}" height="{SIZE}" fill="{STYLE['paper']}"/>
{chr(10).join(svg)}
</svg></body></html>
'''
    output['card-1.html']=html.encode('utf-8')
    return output


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--data', type=Path, required=True, help='data-v1.2 root')
    parser.add_argument('--out', type=Path, required=True, help='new output directory')
    parser.add_argument('--png', action='store_true', help='include the square PNG')
    args=parser.parse_args()
    products=build(args.data)
    args.out.mkdir(parents=True, exist_ok=False)
    for name,raw in products.items():
        if name != PICTURE or args.png:
            (args.out/name).write_bytes(raw)
    print('69 of 459 files | 8 selections | 96 name and file pairs | 16 overlaps')
    if args.png:
        print('PNG SHA-256',sha256(products[PICTURE]).hexdigest())


if __name__=='__main__':
    main()
