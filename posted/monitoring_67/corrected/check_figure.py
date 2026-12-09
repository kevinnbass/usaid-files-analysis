#!/usr/bin/env python3
"""check_figure.py: checks every element of the monitoring figure (posted/monitoring_67/: two images, the 67 activities that the
USAID Files show as paid for and a plain fit to "Monitoring what people, pages and outlets say") against the two repositories.

Re-reads elements.tsv and claims.tsv beside this file, and build/inputs/record.tsv, which the elements name as their sources, and
checks, inside the analysis repository (--analysis) and the data repository (--data) only:
  - every element has its claims.tsv line and every claims line its element; every record id an element names exists, and the
    element's text is the record's text (or the named part of it);
  - every count recounted from versions/2026-12-07c/catalogue_activities.tsv (the 610; the 235 under the test by grade and fit; the
    67; programs and parts; the sixth test; the classes; the red rows; the images' shares) and, by a second route, from the test's
    section header and entries in versions/2026-12-07c/CATALOGUE.md; every country line recounted through
    method/checks/place_mapping.tsv;
  - every quotation: inside the quotation of its row (catalogue_rows.tsv; "..." where words are left out, in order), a T2 row of its
    activity, 25 words or fewer, no dollar sum; its document title and page the row's; and placed on its page in the data
    repository (text/<document>.txt, the page's texts after its marker lines; words broken at a line end joined) where it can be:
    the count placed is printed, and a quotation not placed is listed (the data repository's README says that some quotations
    cannot be placed as a word sequence on their page);
  - each row's place: the catalogue's places string, each place once through the place mapping where the string gives two
    spellings of one place; each class from words inside the drawn words; social-media words in the activity's T2 passages agree
    with its class (one exception, named below);
  - the line under Kenya's quotation (element a.c1_01-a028.paid): its quoted words inside the quotation of row x1_05-038, a paid-for
    T2 row of the same activity, and on that row's page; its title and page that row's; drawn directly under the quotation;
  - the required sentences once on each image; no forbidden wording, person's name or curly mark; each picture's size.
Its rules are the drawing lane's check.py; left out: the checks of the lane's texts that are not published (the claim and the long
post), of the rendered HTML (build/build.py writes it; the trial compares it), and the lane's planted faults.
Prints one line per element kind and a last line "CHECK PASS n elements" or the failures (exit 1).
--control: changes one number (Ukraine's count, 15 to 16) and one word of a quotation ("social media monitoring reports" to "social
media monitoring notes"), each in a copy in memory; each must be reported; prints "CONTROL PASS" or "CONTROL FAIL".
Run:  python3 -I -B posted/monitoring_67/check_figure.py --data <data repository> [--analysis <analysis repository>] [--control]
"""
import argparse, collections, copy, csv, hashlib, os, re, struct, sys

HERE = os.path.dirname(os.path.abspath(__file__))
csv.field_size_limit(10**9)
PINS = {'versions/2026-12-07c/catalogue_activities.tsv': 'e1d9857b677701cc0b4a3f68ecdd290047c1afb06465be05427ae86fe725b9d0',
        'versions/2026-12-07c/catalogue_rows.tsv': 'e0c249ea1603527b5acb575c6a69f0e63cd6107dc721e26381b1e199c7b164bc',
        'versions/2026-12-07c/CATALOGUE.md': '31579e6b97bcabbadcb1c208cedca67fcbc813dc57ccef946223efa9a4b3b634',
        'versions/2026-12-07c/cuts/CUTS.md': '89c87b5386e39bd5881ea1225118a597515a71b5a210fcd223977aa5f4f39cb0',
        'method/checks/place_mapping.tsv': '887a232f5625246b5f7170c98ea8c83be1e3fe19769dd163ac046feac3ebe151'}
SIZES = {'monitoring_67_1.png': (3000, 7354), 'monitoring_67_2.png': (3000, 7015)}
PEOPLE = ['Samantha', 'Power', 'Wojcicki', 'Mohan', 'Coleman', 'Schiffer', 'Biden', 'Trump', 'Blinken', 'Musk', 'Rubio']
FORBID = [r'\bsurveillance\b', r'\bspying\b', r'\bspie[sd]\b', r'\bcensorship\b', r'\bspent\b', r'\bI read\b', r'\bfinal version\b',
          r'\bAmericans\b', r'\bin the United States were\b']
SOCIAL = re.compile(r'social media|social listening|social network|facebook|twitter|instagram|youtube|telegram|online|accounts?\b|posts\b|\bFB\b|\bIG\b|\bYT\b', re.I)
SOCIAL_EXCEPT = {'c1_01-a049'}   # Libya: its words name the platforms its partners "coordinate action with"; drawn under hate speech
PASSAGE = 'A passage shows what a document says was paid for, not what was then done with what was watched.'
COUNTRY_KINDS = ('country', 'territory', 'part of a country')
t = lambda p: list(csv.DictReader(open(p, newline='', encoding='utf-8'), delimiter='\t'))


def find_analysis():
    p = HERE
    for _ in range(8):
        if os.path.exists(os.path.join(p, 'versions', '2026-12-07c', 'catalogue_activities.tsv')):
            return p
        p = os.path.dirname(p)
    sys.exit('STOP: the analysis repository was not found above this file; give --analysis')


def norm(s):
    s = s.replace('​', '')
    for a, b in (('‘', "'"), ('’', "'"), ('“', '"'), ('”', '"')):
        s = s.replace(a, b)
    return re.sub(r'\s+', ' ', s).strip()


def in_order(ex, src):
    pos = 0
    for seg in [x.strip() for x in ex.split('...') if x.strip()]:
        i = src.find(seg, pos)
        if i < 0:
            return False
        pos = i + len(seg)
    return True


def words(s):
    return len([w for w in s.replace('...', ' ').split() if re.search(r'\w', w)])


def page_text(D, doc, page):
    p = os.path.join(D, 'text', doc + '.txt')
    if not os.path.exists(p):
        return None
    out, cur = [], None
    for line in open(p, encoding='utf-8'):
        m = re.match(r'===== page (\d+) \[', line)
        if m:
            cur = m.group(1)
            continue
        if cur == str(page):
            out.append(line)
    raw = ''.join(out)
    joined = re.sub(r'(\w)-\n(\w)', r'\1\2', raw)        # a word broken at a line end, joined
    return norm(raw.replace('~~', '')), norm(joined.replace('~~', ''))


def png_size(p):
    with open(p, 'rb') as f:
        h = f.read(24)
    return struct.unpack('>II', h[16:24])


def load_static(A):
    for rel, h in PINS.items():
        got = hashlib.sha256(open(os.path.join(A, rel), 'rb').read()).hexdigest()
        if got != h:
            sys.exit(f'STOP: {rel} has sha256 {got}, not {h}: not the tables this figure was drawn from')
    V = os.path.join(A, 'versions', '2026-12-07c')
    return {'A': {a['activity_id']: a for a in t(V + '/catalogue_activities.tsv')}, 'Alist': t(V + '/catalogue_activities.tsv'),
            'R': t(V + '/catalogue_rows.tsv'), 'MD': open(V + '/CATALOGUE.md', encoding='utf-8').read(),
            'CUTS': open(V + '/cuts/CUTS.md', encoding='utf-8').read(),
            'MAP': {r['string_as_recorded']: r for r in t(os.path.join(A, 'method/checks/place_mapping.tsv'))}}


def load_pack(corrected=None):
    cp = corrected or os.path.join(HERE, 'build', 'inputs', 'corrected_words.tsv')   # the data owner's corrected words of a row, given as an input
    return {'els': t(os.path.join(HERE, 'elements.tsv')), 'claims': t(os.path.join(HERE, 'claims.tsv')),
            'rec': t(os.path.join(HERE, 'build', 'inputs', 'record.tsv')),
            'corr': {(c['uid'], c['field']): norm(c['corrected_words']) for c in t(cp)} if os.path.exists(cp) else {}}


def check(P, S, D):
    fails = collections.defaultdict(list)    # element kind -> failures
    whole = []
    rec = {r['id']: r for r in P['rec']}
    T = lambda i: rec[i]['text'] if i in rec else None
    A, rows = S['A'], {r['row']: r for r in S['R']}
    els = P['els']
    kind_of = {}
    # 1. elements, claims and record
    cl = collections.Counter((c['where'], c['element']) for c in P['claims'])
    for e in els:
        k = e['kind']; kind_of[(e['image'], e['element'])] = k
        r = rec.get(e['record_id'])
        if cl[(e['image'], e['element'])] != 1:
            fails[k].append(f'{e["element"]}: {cl[(e["image"], e["element"])]} claims lines')
        if r is None:
            fails[k].append(f'{e["element"]}: record id {e["record_id"]} missing'); continue
        part = k.split(', part ')[1] if ', part ' in k else 'whole'
        want = {'whole': r['text'], 'name': r['text'].split('\t')[0], 'n': r['text'].split('\t')[-1]}.get(part)
        if part == 'grade':
            want = e['record_id'].split('.')[-1].replace('_', ' ')
        elif part == 'bucket':
            want = r['text']
        elif part == 'also':
            want = 'also names ' + ', '.join(T(f'c.{x}.also') for x in r['text'].split() if x != T(e['record_id'].replace('.tags', '.class')))
        if want is not None and e['text'] != want:
            fails[k].append(f'{e["element"]}: drawn text differs from record {e["record_id"]}')
    keys = {(e['image'], e['element']) for e in els}
    for c in P['claims']:
        if (c['where'], c['element']) not in keys:
            whole.append(f'claims line for {c["element"]} without its element')
    # 2. counts, first route
    t2 = [a for a in S['Alist'] if a['T2_grade']]
    U = [a for a in t2 if a['T2_grade'] == 'paid for' and a['T2_fit'] == 'plain']
    uids = {a['activity_id'] for a in U}
    g = collections.Counter(a['T2_grade'] for a in t2); f = collections.Counter(a['T2_fit'] for a in t2)
    want = {'n.all': len(S['Alist']), 'n.t2': len(t2), 'n.u': len(U),
            'n.t2.paid_for': g['paid for'], 'n.t2.done': g['done'], 'n.t2.proposed': g['proposed'], 'n.t2.discussed': g['discussed'],
            'n.t2.plain': f['plain'], 'n.t2.strained': f['strained'], 'n.t2.split': f['split'],
            'n.u.programs': sum(1 for a in U if a['umbrella_of'].split()), 'n.u.parts': sum(1 for a in U if a['part_of'].split()),
            'n.u.parts_with_program_in_u': sum(1 for a in U if set(a['part_of'].split()) & uids),
            'n.u.t6': sum(1 for a in U if a['T6_grade']),
            'n.programs_all': sum(1 for a in S['Alist'] if a['umbrella_of'].split()),
            'n.parts_all': len({p for a in S['Alist'] for p in a['umbrella_of'].split()})}
    for i, v in want.items():
        if T(i) != str(v):
            whole.append(f'{i} = {T(i)}, recount {v}')
    # second route: CATALOGUE.md
    md = S['MD']
    sec = md.split('## Monitoring what people, pages and outlets say', 1)[1].split('\n## ', 1)[0]
    m = re.search(r'(\d+) activities: (\d+) paid for, (\d+) done, (\d+) proposed, (\d+) discussed\. Called a strained fit by all their readers: (\d+); by some of them: (\d+)\.', sec)
    n235, pf, dn, pr, di, st, sp = map(int, m.groups())
    for i, v in (('n.t2', n235), ('n.t2.paid_for', pf), ('n.t2.done', dn), ('n.t2.proposed', pr), ('n.t2.discussed', di),
                 ('n.t2.strained', st), ('n.t2.split', sp), ('n.t2.plain', n235 - st - sp)):
        if T(i) != str(v):
            whole.append(f'{i} = {T(i)}, CATALOGUE.md gives {v}')
    entries = re.split(r'\n- \*\*', sec)[1:]
    univ_md = [x for x in entries if re.match(r'.+?\*\* \(paid for;', x.split('\n')[0]) and '*Strained fit' not in x]
    if len(univ_md) != len(U):
        whole.append(f'CATALOGUE.md entries paid for and plain: {len(univ_md)}; the table gives {len(U)}')
    heads = {h: int(n) for h, n in re.findall(r'\n## ([^\n]+)\n\n(\d+) activities', md)}
    if T('n.t2.largest') != ('yes' if max(heads.values()) == n235 else 'no'):
        whole.append('n.t2.largest is not what CATALOGUE.md shows')
    # 3. the 67 rows
    acts = sorted({k.split('.')[1] for k in rec if k.startswith('a.') and k.endswith('.q')})
    if set(acts) != uids:
        whole.append(f'drawn activities {len(acts)} are not the {len(uids)} paid for and plain')
    cls_n = collections.Counter(); red = 0; pc = collections.Counter(); nocountry = 0
    placed = [0, 0]; not_placed = []
    for i in acts:
        meta = T(f'a.{i}.meta').split('\t'); r = rows.get(meta[0])
        if not r or r['activity_id'] != i or 'T2' not in r['tests'].split():
            fails['quotation'].append(f'{i}: row {meta[0]} is not a T2 row of the activity'); continue
        q = norm(r['quote'])
        pt = page_text(D, r['document'], r['page'])
        for k in ('q', 'q2'):
            x = T(f'a.{i}.{k}')
            if x is None:
                continue
            kk = rec[f'a.{i}.{k}']['kind']
            cw = P.get('corr', {}).get((r['row'], 'quote'))
            if not in_order(x, q) and not (cw and in_order(x, cw)):
                fails[kk].append(f'a.{i}.{k}: not inside the quotation of row {r["row"]}')
            if words(x) > 25:
                fails[kk].append(f'a.{i}.{k}: over 25 words')
            if re.search(r'\$|\d ?(million|billion)|\bUSD\b', x):
                fails[kk].append(f'a.{i}.{k}: a dollar sum')
            placed[1] += 1
            if pt and (in_order(x, pt[0]) or in_order(x, pt[1])):
                placed[0] += 1
            else:
                not_placed.append(f'a.{i}.{k} ({r["document"]} p. {r["page"]})')
        if rec.get(f'a.{i}.q2', {}).get('kind') == 'quotation_red':
            red += 1
            if not re.search(r'removed|disabled|deactivated|taken down', T(f'a.{i}.q2')):
                fails['quotation_red'].append(f'a.{i}.q2: says no removal')
        if T(f'a.{i}.doc') != f'{norm(r["document_title"])}, p. {r["page"]}':
            fails['document'].append(f'a.{i}.doc is not the row\'s title and page')
        pl = A[i]['countries'].strip() or 'No place named'
        pl = 'Global' if pl == 'global' else pl
        mapped = [S['MAP'][x.strip()]['place'] for x in A[i]['countries'].split(';') if x.strip()]
        if len(set(mapped)) < len(mapped):
            pl = '; '.join(dict.fromkeys(mapped))
        if T(f'a.{i}.place') != pl:
            fails['place'].append(f'a.{i}.place {T(f"a.{i}.place")!r}, catalogue {pl!r}')
        cs = {S['MAP'][x.strip()]['place'] for x in A[i]['countries'].split(';') if x.strip() and S['MAP'][x.strip()]['kind'] in COUNTRY_KINDS}
        pc.update(cs); nocountry += not cs
        drawn = ((T(f'a.{i}.q') or '') + ' ' + (T(f'a.{i}.q2') or '')).lower()
        dec = [d for d in rec[f'a.{i}.class']['support'].split('|') if d]
        tags = T(f'a.{i}.tags').split()
        if T(f'a.{i}.class') not in tags:
            fails['class'].append(f'a.{i}: class not among its classes')
        for d in dec:
            if norm(d).lower() not in drawn:
                fails['class'].append(f'a.{i}: deciding words {d!r} not in the drawn words')
        if tags != ['notsaid'] and not dec:
            fails['class'].append(f'a.{i}: no deciding words')
        soc = any(rr['activity_id'] == i and 'T2' in rr['tests'].split() and SOCIAL.search(rr['quote']) for rr in S['R'])
        if ('social' in tags) != soc and i not in SOCIAL_EXCEPT:
            fails['class'].append(f'a.{i}: social-media words in its passages and its class disagree')
        cls_n[T(f'a.{i}.class')] += 1
        if A[i]['umbrella_of'].split():
            if T(f'a.{i}.prog') != 'A program described as a whole; its named parts are also counted':
                fails['program_mark'].append(f'a.{i}.prog')
        elif A[i]['part_of'].split():
            inu = bool(set(A[i]['part_of'].split()) & uids)
            if T(f'a.{i}.prog') != ('A named part of a program also drawn here' if inu else 'A named part of a program not drawn here'):
                fails['program_mark'].append(f'a.{i}.prog')
    for k, n in cls_n.items():
        if T(f'n.class.{k}') != str(n):
            whole.append(f'n.class.{k} = {T(f"n.class.{k}")}, recount {n}')
    if T('n.img1') != str(cls_n['social'] + cls_n['news']) or T('n.img2') != str(len(acts) - cls_n['social'] - cls_n['news']):
        whole.append('n.img1 or n.img2')
    if T('n.u.red') != str(red):
        whole.append(f'n.u.red = {T("n.u.red")}, recount {red}')
    if T('n.u.countries') != str(len(pc)) or T('n.u.no_country') != str(nocountry):
        whole.append('country counts')
    for r in P['rec']:
        if re.fullmatch(r'n\.u\.place\d+', r['id']):
            nm, n = r['text'].split('\t')
            if pc.get(nm) != int(n):
                whole.append(f'{r["id"]}: {nm} {n}, recount {pc.get(nm)}')
    # every drawn count element equals its record (checked above) and every number in a text element is a record count
    counts = {r['text'] for r in P['rec'] if r['kind'] == 'count'} | {r['text'].split('\t')[1] for r in P['rec'] if re.fullmatch(r'n\.u\.place\d+', r['id'])}
    for e in els:
        if e['kind'] == 'text' and not e['element'].startswith(('t.foot.src', 't.foot.grades', 't.foot.classes', 't.foot.programs', 't.sub')):
            for n in re.findall(r'(?<![\w.-])\d[\d,]*(?![\w-])', e['text']):
                if n.replace(',', '') not in counts:
                    fails['text'].append(f'{e["element"]}: number {n} is no record count')
    # 4. the line under Kenya's quotation
    ol = T('a.c1_01-a028.paid')
    r38 = rows.get('x1_05-038')
    if ol is None or not r38 or r38['activity_id'] != 'c1_01-a028' or r38['grade'] != 'paid for' or 'T2' not in r38['tests'].split():
        fails['owner_line'].append('the line or its row x1_05-038 (paid for, T2, the same activity) is missing')
    else:
        qm = re.findall(r'"([^"]+)"', ol)
        pt = page_text(D, r38['document'], r38['page'])
        if not qm or any(x not in norm(r38['quote']) for x in qm):
            fails['owner_line'].append('its quoted words are not inside the quotation of row x1_05-038')
        if not pt or any(x not in pt[0] and x not in pt[1] for x in qm):
            fails['owner_line'].append(f'its quoted words are not on {r38["document"]} p. {r38["page"]}')
        if f'({norm(r38["document_title"])}, p. {r38["page"]})' not in ol:
            fails['owner_line'].append('its title or page is not row x1_05-038\'s')
        order = [e['element'] for e in els if e['image'] == 'monitoring_67_1.png']
        if 'a.c1_01-a028.paid' not in order or order.index('a.c1_01-a028.paid') != order.index('a.c1_01-a028.q') + 1:
            fails['owner_line'].append('not drawn directly under Kenya\'s quotation on image 1')
    # 5. required sentences, words, sizes
    cutsflat = ' '.join(S['CUTS'].split())
    for sid in ('t.selection', 't.programs'):
        if T(sid) not in cutsflat:
            whole.append(f'{sid} is not word for word in cuts/CUTS.md')
    for img in SIZES:
        texts = [e['text'] for e in els if e['image'] == img]
        allt = ' '.join(texts)
        for need in (T('t.selection'), T('t.programs'), PASSAGE):
            if allt.count(need) != 1:
                whole.append(f'{img}: a required sentence stands {allt.count(need)} times: {need[:50]}')
        p = os.path.join(HERE, img)
        if not os.path.exists(p) or png_size(p) != SIZES[img]:
            whole.append(f'{img}: missing or not {SIZES[img]}')
    for e in els:
        x = e['text']; quoted = e['element'].endswith(('.q', '.q2'))
        for fb in FORBID:
            if re.search(fb, x, re.I) and not quoted:
                fails[e['kind']].append(f'{e["element"]}: forbidden wording {fb}')
        for p in PEOPLE:
            if re.search(r'\b' + p + r'\b', x):
                fails[e['kind']].append(f'{e["element"]}: a person named ({p})')
        if re.search('[‘’“”]', x):
            fails[e['kind']].append(f'{e["element"]}: a curly mark')
    return fails, whole, placed, not_placed, kind_of


def report(P, S, D, quiet=False):
    fails, whole, placed, not_placed, kind_of = check(P, S, D)
    n = collections.Counter(k for k in kind_of.values())
    allk = sorted(set(n) | set(fails))
    if not quiet:
        for k in allk:
            print(f'{k}: {n[k]} elements, {len(fails[k])} failures')
            for x in fails[k]:
                print('  FAIL', x)
        print(f'(counts and wording of the whole figure): {len(whole)} failures')
        for x in whole:
            print('  FAIL', x)
        print(f'(quotations placed on their page in the data repository): {placed[0]} of {placed[1]}; inside their row\'s quotation: all checked above')
        for x in not_placed:
            print('  not placed as a word sequence on its page (inside its row\'s quotation):', x)
    bad = sum(len(v) for v in fails.values()) + len(whole)
    return bad, fails, whole


def main():
    ap = argparse.ArgumentParser(description='check every element of the monitoring figure')
    ap.add_argument('--analysis'); ap.add_argument('--data', required=True); ap.add_argument('--control', action='store_true')
    ap.add_argument('--corrected', help='corrected words (uid, field, corrected_words, table_sha256); default build/inputs/corrected_words.tsv')
    a = ap.parse_args()
    A = os.path.abspath(a.analysis) if a.analysis else find_analysis()
    D = os.path.abspath(a.data)
    S = load_static(A); P = load_pack(a.corrected)
    bad, _, _ = report(P, S, D)
    if not a.control:
        print(f'CHECK PASS {len(P["els"])} elements' if not bad else f'CHECK FAIL {bad} failures in {len(P["els"])} elements')
        sys.exit(0 if not bad else 1)
    got = 0
    P1 = copy.deepcopy(P)
    for e in P1['els']:
        if e['element'] == 'n.u.place1.n':
            e['text'] = str(int(e['text']) + 1)
    b1, f1, w1 = report(P1, S, D, quiet=True)
    msg = [x for v in f1.values() for x in v if 'n.u.place1.n' in x]
    print(f'control: one number changed (n.u.place1.n: Ukraine 15 -> 16): {"REPORTED: " + msg[0] if msg else "NOT REPORTED"}')
    got += bool(msg)
    P2 = copy.deepcopy(P)
    for r in P2['rec']:
        if r['id'] == 'a.c1_03-a063.q':
            r['text'] = r['text'].replace('social media monitoring reports', 'social media monitoring notes')
    for e in P2['els']:
        if e['element'] == 'a.c1_03-a063.q':
            e['text'] = e['text'].replace('social media monitoring reports', 'social media monitoring notes')
    b2, f2, w2 = report(P2, S, D, quiet=True)
    msg = [x for v in f2.values() for x in v if 'a.c1_03-a063.q' in x and 'inside the quotation' in x]
    print(f'control: one word of a quotation changed (a.c1_03-a063.q: "reports" -> "notes"): {"REPORTED: " + msg[0] if msg else "NOT REPORTED"}')
    got += bool(msg)
    for n, planted, what in ((3, 'activity to monitor inaccurate information', 'words in neither the stored nor the corrected words'),
                             (4, 'inaccurate information ... activity to track', 'three dots, parts out of order')):
        P3 = copy.deepcopy(P)
        for x in P3['rec'] + P3['els']:
            if x.get('id', x.get('element')) == 'a.c1_03-a013.q':
                x['text'] = planted
        b3, f3, w3 = report(P3, S, D, quiet=True)
        msg = [x for v in f3.values() for x in v if 'a.c1_03-a013.q' in x and 'inside the quotation' in x]
        print(f'control: a planted excerpt on the corrected row ({what}): {"REPORTED: " + msg[0] if msg else "NOT REPORTED"}')
        got += bool(msg)
    print(f'CONTROL PASS: {got} of 4 changes reported' if got == 4 and not bad else f'CONTROL FAIL: {got} of 4 changes reported; {bad} failures in the real files')
    sys.exit(0 if got == 4 and not bad else 1)


if __name__ == '__main__':
    main()
