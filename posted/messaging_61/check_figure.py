#!/usr/bin/env python3
"""check_figure.py: checks every element of the messaging figure (posted/messaging_61/: two images, the 61 activities that the
USAID Files show as paid for and a plain fit to "Paid or unattributed messaging to shift what audiences believe") against the two
repositories.

Re-reads elements.tsv and claims.tsv beside this file, and build/inputs/record.tsv, which the elements name as their sources, and
checks, inside the analysis repository (--analysis) and the data repository (--data) only:
  - every element has its claims.tsv line and every claims line its element; every record id an element names exists, and the
    element's text is the record's text (or the named part of it);
  - every count recounted from versions/2026-12-07c/catalogue_activities.tsv (the 610; the 214 under the test by grade and fit; the
    61; programs and parts; the classes; the images' shares), by a second route from the test's section in
    versions/2026-12-07c/CATALOGUE.md; the attribution counts by the rule of cuts/CUTS.md ("audience.tsv": row_tests.tsv over the rows
    that carry T3) and by a second route from the catalogue's column attribution_of_messaging, and against cuts/audience.tsv; every
    country line recounted through method/checks/place_mapping.tsv;
  - every quotation: inside the quotation of its row (catalogue_rows.tsv; "..." where words are left out, in order), a T3 row of its
    activity graded paid for, 25 words or fewer, no dollar sum; its document title and page the row's, as the file is posted
    (a posted title is printed as it stands, a person's name in it included); placed on its page in the data repository (text/<document>.txt) where it can be;
  - each row's place; each class from words inside the drawn words; the program marks;
  - the attribution sentence word for word as the data owner wrote it, once on each image, and its three counts in the strip;
    the selection and programs sentences word for word from cuts/CUTS.md, once on each image;
  - no forbidden wording ("covert", "hidden", "secret", "propaganda", "spent", "the pages do not say", and "unattributed" outside the
    test's own name; the attribution sentence and quotations excepted), no person's name outside a document title, no curly mark; each picture's size.
Prints one line per element kind and a last line "CHECK PASS n elements" or the failures (exit 1).
--control: changes one number (Georgia's count, 11 to 12) and one word of a quotation ("social networks" to "social circles"), each in
a copy in memory; each must be reported; prints "CONTROL PASS" or "CONTROL FAIL".
Run:  python3 -I -B posted/messaging_61/check_figure.py --data <data repository> [--analysis <analysis repository>] [--control]
"""
import argparse, collections, copy, csv, hashlib, os, re, struct, sys

HERE = os.path.dirname(os.path.abspath(__file__))
csv.field_size_limit(10**9)
PINS = {'versions/2026-12-07c/catalogue_activities.tsv': 'e1d9857b677701cc0b4a3f68ecdd290047c1afb06465be05427ae86fe725b9d0',
        'versions/2026-12-07c/catalogue_rows.tsv': 'e0c249ea1603527b5acb575c6a69f0e63cd6107dc721e26381b1e199c7b164bc',
        'versions/2026-12-07c/CATALOGUE.md': '31579e6b97bcabbadcb1c208cedca67fcbc813dc57ccef946223efa9a4b3b634',
        'versions/2026-12-07c/cuts/CUTS.md': '89c87b5386e39bd5881ea1225118a597515a71b5a210fcd223977aa5f4f39cb0',
        'versions/2026-12-07c/cuts/audience.tsv': '88fb26e44b3b45a23a9ae33ad1968ddef553a4d3c91328f8a4267a844dcf68df',
        'method/checks/place_mapping.tsv': '887a232f5625246b5f7170c98ea8c83be1e3fe19769dd163ac046feac3ebe151',
        'row_tests.tsv': '32d10e2ea2f9ff4a61c1eb7885936fe36fafc946813b2cbccd31af04c749ce25'}
SIZES = {'messaging_61_1.png': (3000, 6965), 'messaging_61_2.png': (3000, 6792)}
TEST = 'Paid or unattributed messaging to shift what audiences believe'
ATTRIBUTION = ('For 6 of the 61 a passage shows the audience was told that USAID or the U.S. government was behind the messaging. '
               'The catalogue has no passage showing an audience was not told. For the other 55 the passages do not address it, '
               'which is not a finding that the source was hidden.')
TITLE_EDIT = {}   # every title is checked equal to the row's title as posted
PEOPLE = ['Samantha', 'Power', 'Coleman', 'Zakem', 'Vera', 'Biden', 'Trump', 'Blinken', 'Musk', 'Rubio', 'Stalin', 'Maglov', 'Milan']
FORBID = [r'\bcovert\b', r'\bhidden\b', r'\bsecret\b', r'\bpropaganda\b', r'\bspent\b', r'the pages do not say', r'\bunattributed\b',
          r'\bI read\b', r'\bconceal']
COUNTRY_KINDS = ('country', 'territory', 'part of a country')
CKEYS = ['ads', 'creators', 'outlets', 'partners', 'social', 'campaigns', 'notsaid']
IMG1 = ('ads', 'creators', 'outlets')
t = lambda p: list(csv.DictReader(open(p, newline='', encoding='utf-8'), delimiter='\t'))


def find_analysis():
    p = HERE
    for _ in range(8):
        if os.path.exists(os.path.join(p, 'versions', '2026-12-07c', 'catalogue_activities.tsv')):
            return p
        p = os.path.dirname(p)
    sys.exit('STOP: the analysis repository was not found above this file; give --analysis')


def norm(s):
    s = s.replace('​', '').replace(' ', ' ')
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
    joined = re.sub(r'(\w)-\n(\w)', r'\1\2', raw)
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
    Al = t(V + '/catalogue_activities.tsv')
    return {'A': {a['activity_id']: a for a in Al}, 'Alist': Al, 'R': t(V + '/catalogue_rows.tsv'),
            'MD': open(V + '/CATALOGUE.md', encoding='utf-8').read(), 'CUTS': open(V + '/cuts/CUTS.md', encoding='utf-8').read(),
            'AUD': {r['line']: r for r in t(V + '/cuts/audience.tsv')},
            'ATTR': {r['uid']: r['attribution'] for r in t(os.path.join(A, 'row_tests.tsv'))},
            'MAP': {r['string_as_recorded']: r for r in t(os.path.join(A, 'method/checks/place_mapping.tsv'))}}


def load_pack(base=HERE):
    return {'els': t(os.path.join(base, 'elements.tsv')), 'claims': t(os.path.join(base, 'claims.tsv')),
            'rec': t(os.path.join(base, 'build', 'inputs', 'record.tsv')), 'base': base}


def strip_allowed(x):
    return x.replace(TEST, '').replace(TEST.upper(), '').replace(ATTRIBUTION, '')


def check(P, S, D, sizes=True):
    fails = collections.defaultdict(list)
    whole = []
    rec = {r['id']: r for r in P['rec']}
    T = lambda i: rec[i]['text'] if i in rec else None
    A, rows = S['A'], {r['row']: r for r in S['R']}
    els = P['els']
    kind_of = {}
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
    # counts, first route
    t3 = [a for a in S['Alist'] if a['T3_grade']]
    U = [a for a in t3 if a['T3_grade'] == 'paid for' and a['T3_fit'] == 'plain']
    uids = {a['activity_id'] for a in U}
    g = collections.Counter(a['T3_grade'] for a in t3); f = collections.Counter(a['T3_fit'] for a in t3)
    want = {'n.all': len(S['Alist']), 'n.t3': len(t3), 'n.u': len(U),
            'n.t3.paid_for': g['paid for'], 'n.t3.done': g['done'], 'n.t3.proposed': g['proposed'], 'n.t3.discussed': g['discussed'],
            'n.t3.plain': f['plain'], 'n.t3.strained': f['strained'], 'n.t3.split': f['split'],
            'n.u.programs': sum(1 for a in U if a['umbrella_of'].split()), 'n.u.parts': sum(1 for a in U if a['part_of'].split()),
            'n.u.parts_with_program_in_u': sum(1 for a in U if set(a['part_of'].split()) & uids)}
    for i, v in want.items():
        if T(i) != str(v):
            whole.append(f'{i} = {T(i)}, recount {v}')
    # second route: CATALOGUE.md
    sec = S['MD'].split('\n## ' + TEST + '\n', 1)[1].split('\n## ', 1)[0]
    m = re.search(r'(\d+) activities: (\d+) paid for, (\d+) done, (\d+) proposed, (\d+) discussed\. Called a strained fit by all their readers: (\d+); by some of them: (\d+)\.', sec)
    n, pf, dn, pr, di, st, sp = map(int, m.groups())
    for i, v in (('n.t3', n), ('n.t3.paid_for', pf), ('n.t3.done', dn), ('n.t3.proposed', pr), ('n.t3.discussed', di),
                 ('n.t3.strained', st), ('n.t3.split', sp), ('n.t3.plain', n - st - sp)):
        if T(i) != str(v):
            whole.append(f'{i} = {T(i)}, CATALOGUE.md gives {v}')
    entries = re.split(r'\n- \*\*', sec)[1:]
    univ_md = [x for x in entries if re.match(r'.+?\*\* \(paid for;', x.split('\n')[0]) and '*Strained fit' not in x]
    if len(univ_md) != len(U):
        whole.append(f'CATALOGUE.md entries paid for and plain: {len(univ_md)}; the table gives {len(U)}')
    # attribution: the rule of CUTS.md over row_tests.tsv, a second route through the catalogue's column, and audience.tsv
    rows_of = collections.defaultdict(list)
    for r in S['R']:
        rows_of[r['activity_id']].append(r)
    def line(aid):
        vals = {S['ATTR'].get(r['row'], '') for r in rows_of[aid] if 'T3' in r['tests'].split()}
        return 'told' if 'shown' in vals else 'said to be hidden' if 'not_shown' in vals else 'not stated'
    lc = collections.Counter(line(a['activity_id']) for a in U)
    col = collections.Counter('told' if re.search(r'\bshown\b', a['attribution_of_messaging']) else
                              'said to be hidden' if 'not_shown' in a['attribution_of_messaging'] else 'not stated' for a in U)
    for i, k in (('n.u.told', 'told'), ('n.u.hidden', 'said to be hidden'), ('n.u.notstated', 'not stated')):
        if T(i) != str(lc[k]):
            whole.append(f'{i} = {T(i)}, recount by the CUTS.md rule {lc[k]}')
        if T(i) != str(col[k]):
            whole.append(f'{i} = {T(i)}, the column attribution_of_messaging gives {col[k]}')
    allt = collections.Counter(line(a['activity_id']) for a in t3)
    for k in ('told', 'said to be hidden', 'not stated'):
        if str(allt[k]) != S['AUD'][k]['activities']:
            whole.append(f'audience.tsv {k} {S["AUD"][k]["activities"]}, recount over the 214 {allt[k]}')
    if int(T('n.u.told')) > int(S['AUD']['told']['paid_for']):
        whole.append('more told in the universe than audience.tsv gives for paid for')
    if T('t.attribution') != ATTRIBUTION:
        whole.append('t.attribution is not the data owner\'s sentence word for word')
    # rows
    acts = sorted({k.split('.')[1] for k in rec if k.startswith('a.') and k.endswith('.q')})
    if set(acts) != uids:
        whole.append(f'drawn activities {len(acts)} are not the {len(uids)} paid for and plain')
    cls_n = collections.Counter(); pc = collections.Counter(); nocountry = 0
    placed = [0, 0]; not_placed = []
    for i in acts:
        meta = T(f'a.{i}.meta').split('\t'); r = rows.get(meta[0])
        if not r or r['activity_id'] != i or 'T3' not in r['tests'].split():
            fails['quotation'].append(f'{i}: row {meta[0]} is not a T3 row of the activity'); continue
        if r['grade'] != 'paid for':
            fails['quotation'].append(f'a.{i}.q: row {r["row"]} is graded {r["grade"]}, not paid for')
        q = norm(r['quote']); x = T(f'a.{i}.q')
        if not in_order(x, q):
            fails['quotation'].append(f'a.{i}.q: not inside the quotation of row {r["row"]}')
        if words(x) > 25:
            fails['quotation'].append(f'a.{i}.q: over 25 words')
        if re.search(r'\$|\d ?(million|billion)|\bUSD\b|\d+K\b', x):
            fails['quotation'].append(f'a.{i}.q: a dollar sum')
        pt = page_text(D, r['document'], r['page'])
        placed[1] += 1
        if pt and (in_order(x, pt[0]) or in_order(x, pt[1])):
            placed[0] += 1
        else:
            not_placed.append(f'a.{i}.q ({r["document"]} p. {r["page"]})')
        title = norm(r['document_title'])
        for a_, b_ in TITLE_EDIT.items():
            title = title.replace(a_, b_)
        if T(f'a.{i}.doc') != f'{title}, p. {r["page"]}':
            fails['document'].append(f'a.{i}.doc is not the row\'s title and page')
        pl = A[i]['countries'].strip() or 'No place named'
        pl = 'Global' if pl == 'global' else pl
        mapped = [S['MAP'][y.strip()]['place'] for y in A[i]['countries'].split(';') if y.strip()]
        if len(set(mapped)) < len(mapped):
            pl = '; '.join(dict.fromkeys(mapped))
        if T(f'a.{i}.place') != pl:
            fails['place'].append(f'a.{i}.place {T(f"a.{i}.place")!r}, catalogue {pl!r}')
        cs = {S['MAP'][y.strip()]['place'] for y in A[i]['countries'].split(';') if y.strip() and S['MAP'][y.strip()]['kind'] in COUNTRY_KINDS}
        pc.update(cs); nocountry += not cs
        tags = T(f'a.{i}.tags').split()
        dec = {}
        for part in [y for y in rec[f'a.{i}.class']['support'].split(';') if y]:
            k, _, v = part.partition('=')
            dec[k] = [w for w in v.split('|') if w]
        if tags != [k for k in CKEYS if k in dec] or T(f'a.{i}.class') != (tags[0] if tags else None):
            fails['class'].append(f'a.{i}: class or classes not as their deciding words give them')
        for k, ws in dec.items():
            if k != 'notsaid' and not ws:
                fails['class'].append(f'a.{i}: class {k} without deciding words')
            for w in ws:
                if norm(w).lower() not in x.lower():
                    fails['class'].append(f'a.{i}: deciding words {w!r} not in the drawn words')
        cls_n[T(f'a.{i}.class')] += 1
        if A[i]['umbrella_of'].split():
            if T(f'a.{i}.prog') != 'A program described as a whole; its named parts are also counted':
                fails['program_mark'].append(f'a.{i}.prog')
        elif A[i]['part_of'].split():
            inu = bool(set(A[i]['part_of'].split()) & uids)
            if T(f'a.{i}.prog') != ('A named part of a program also drawn here' if inu else 'A named part of a program not drawn here'):
                fails['program_mark'].append(f'a.{i}.prog')
        elif T(f'a.{i}.prog') is not None:
            fails['program_mark'].append(f'a.{i}.prog: a mark without a program')
    for k in CKEYS:
        if T(f'n.class.{k}') != str(cls_n[k]):
            whole.append(f'n.class.{k} = {T(f"n.class.{k}")}, recount {cls_n[k]}')
    if T('n.img1') != str(sum(cls_n[k] for k in IMG1)) or T('n.img2') != str(len(acts) - sum(cls_n[k] for k in IMG1)):
        whole.append('n.img1 or n.img2')
    if T('n.u.countries') != str(len(pc)) or T('n.u.no_country') != str(nocountry):
        whole.append('country counts')
    for r in P['rec']:
        if re.fullmatch(r'n\.u\.place\d+', r['id']):
            nm, n_ = r['text'].split('\t')
            if pc.get(nm) != int(n_):
                whole.append(f'{r["id"]}: {nm} {n_}, recount {pc.get(nm)}')
    counts = {r['text'] for r in P['rec'] if r['kind'] == 'count'} | {r['text'].split('\t')[1] for r in P['rec'] if re.fullmatch(r'n\.u\.place\d+', r['id'])}
    for e in els:
        if e['kind'] == 'text' and not e['element'].startswith(('t.foot.src', 't.foot.grades', 't.foot.classes', 't.foot.programs', 't.sub', 't.kicker')):
            for n_ in re.findall(r'(?<![\w.-])\d[\d,]*(?![\w-])', e['text']):
                if n_.replace(',', '') not in counts:
                    fails['text'].append(f'{e["element"]}: number {n_} is no record count')
    # required sentences, words, sizes
    cutsflat = ' '.join(S['CUTS'].split())
    for sid in ('t.selection', 't.programs'):
        if T(sid) not in cutsflat:
            whole.append(f'{sid} is not word for word in cuts/CUTS.md')
    for img in SIZES:
        texts = [e['text'] for e in els if e['image'] == img]
        if not texts:
            whole.append(f'{img}: no elements'); continue
        allx = ' '.join(texts)
        for need in (T('t.selection'), T('t.programs'), ATTRIBUTION):
            if allx.count(need) != 1:
                whole.append(f'{img}: a required sentence stands {allx.count(need)} times: {need[:50]}')
        if sizes:
            p = os.path.join(P['base'], img)
            if not os.path.exists(p) or png_size(p) != SIZES[img]:
                whole.append(f'{img}: missing or not {SIZES[img]}')
    strip = {e['element']: e['text'] for e in els if e['image'] == 'messaging_61_1.png'}
    for k in ('n.u.told', 'n.u.hidden', 'n.u.notstated'):
        if strip.get(k + '.att') != T(k):
            whole.append(f'the attribution strip lacks {k} or differs from it')
    for e in els:
        x = e['text']; quoted = e['element'].endswith('.q')
        if not quoted:
            for fb in FORBID:
                if re.search(fb, strip_allowed(x), re.I):
                    fails[e['kind']].append(f'{e["element"]}: forbidden wording {fb}')
        for p in PEOPLE:
            if e['element'].endswith('.doc'):
                break   # a document title is checked above equal to the row's title as posted, a name in it included
            if re.search(r'\b' + p + r'\b', x):
                fails[e['kind']].append(f'{e["element"]}: a person named ({p})')
        if re.search('[‘’“”]', x):
            fails[e['kind']].append(f'{e["element"]}: a curly mark')
    return fails, whole, placed, not_placed, kind_of


def report(P, S, D, quiet=False, sizes=True):
    fails, whole, placed, not_placed, kind_of = check(P, S, D, sizes)
    n = collections.Counter(kind_of.values())
    if not quiet:
        for k in sorted(set(n) | set(fails)):
            print(f'{k}: {n[k]} elements, {len(fails[k])} failures')
            for x in fails[k]:
                print('  FAIL', x)
        print(f'(counts and wording of the whole figure): {len(whole)} failures')
        for x in whole:
            print('  FAIL', x)
        print(f'(quotations placed on their page in the data repository): {placed[0]} of {placed[1]}; inside their row\'s quotation: all checked above')
        for x in not_placed:
            print('  not placed as a word sequence on its page (inside its row\'s quotation):', x)
    return sum(len(v) for v in fails.values()) + len(whole), fails, whole


def controls(P, S, D):
    got = 0
    P1 = copy.deepcopy(P)
    for e in P1['els']:
        if e['element'] == 'n.u.place1.n':
            e['text'] = str(int(e['text']) + 1)
    _, f1, _ = report(P1, S, D, quiet=True)
    msg = [x for v in f1.values() for x in v if 'n.u.place1.n' in x]
    print(f'control: one number changed (n.u.place1.n: Georgia 11 -> 12): {"REPORTED: " + msg[0] if msg else "NOT REPORTED"}')
    got += bool(msg)
    P2 = copy.deepcopy(P)
    for r in P2['rec']:
        if r['id'] == 'a.c1_05-a031.q':
            r['text'] = r['text'].replace('social networks', 'social circles')
    for e in P2['els']:
        if e['element'] == 'a.c1_05-a031.q':
            e['text'] = e['text'].replace('social networks', 'social circles')
    _, f2, _ = report(P2, S, D, quiet=True)
    msg = [x for v in f2.values() for x in v if 'a.c1_05-a031.q' in x and 'inside the quotation' in x]
    print(f'control: one word of a quotation changed (a.c1_05-a031.q: "networks" -> "circles"): {"REPORTED: " + msg[0] if msg else "NOT REPORTED"}')
    got += bool(msg)
    return got


def main():
    ap = argparse.ArgumentParser(description='check every element of the messaging figure')
    ap.add_argument('--analysis'); ap.add_argument('--data', required=True); ap.add_argument('--control', action='store_true')
    a = ap.parse_args()
    A = os.path.abspath(a.analysis) if a.analysis else find_analysis()
    D = os.path.abspath(a.data)
    S = load_static(A); P = load_pack()
    bad, _, _ = report(P, S, D)
    if not a.control:
        print(f'CHECK PASS {len(P["els"])} elements' if not bad else f'CHECK FAIL {bad} failures in {len(P["els"])} elements')
        sys.exit(0 if not bad else 1)
    got = controls(P, S, D)
    print(f'CONTROL PASS: {got} of 2 changes reported' if got == 2 and not bad else f'CONTROL FAIL: {got} of 2 changes reported; {bad} failures in the real files')
    sys.exit(0 if got == 2 and not bad else 1)


if __name__ == '__main__':
    main()
