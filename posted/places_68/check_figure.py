#!/usr/bin/env python3
"""check_figure.py: check every element of the places figure (68 countries and territories) against the two repositories.

Re-reads elements.tsv and build/claims.tsv (this pack's own tables; see REPRODUCE.md, "Where this pack stands") (and build/inputs/record.tsv, which the elements name as their sources) and
checks, inside the analysis repository (--analysis) and the data repository (--data) only:
  - every element has its claims.tsv lines and every claims line its element; every record id an element names exists;
  - every place line is recounted from versions/2026-12-07c/catalogue_activities.tsv and method/checks/place_mapping.tsv (the
    catalogue's rule for cuts/places.tsv) and equals cuts/places.tsv and every drawn count, grade split and list entry; every
    country and territory line is drawn once; regions and groups as the table gives them;
  - every number in an element is a value of the record lines it names, and the headline counts are recounted (610, 327, 68,
    283, 236, 418, 11 programs, 45 parts; 391 from activities/pairs_kept_apart_or_merged.tsv);
  - every quoted line: inside its row's quotation (catalogue_rows.tsv; words broken at a line end joined as build/dehyph.py does)
    and on its page (text/<document>.txt), starting a sentence and ending a word there; its grade word = the row's grade = the
    activity's strongest grade; the activity a plain fit to some test; no activity the compiler ruled out; no row under the
    compiler's follow-up; document title and page = the row's; "(draft)" only with a basis found on the page or in the title; no
    two quoted activities a kept-apart pair; the United States line = two spans of the lead figure's element E020, each on p. 18;
  - the required sentences once; no wording the drawing lane's rules forbid (a count of the first version, "final", version b,
    "I read", "No page shows", "spent", a removal credited to USAID, what the public believes, "fixed rule", a person's name, a
    curly mark); the picture's size.
Its rules are the drawing lane's check.py; left out: the checks of the lane's texts that are not published (long post, claim,
caption facts, first lines), of Kevin's posted text, of the rendered HTML (build/build.py writes it; the trial compares it), and the
lane's planted false sentences.
Prints one line per element kind and a last line "CHECK PASS n elements" or the failures (exit 1).
--control: changes one number (Ukraine's count, 36 to 37) and one word of a quoted line ("Serbian youth" to "Serbian voters"),
each in a copy in memory; each must be reported; prints "CONTROL PASS" or "CONTROL FAIL".
Run:  python3 -I -B posted/places_68/check_figure.py --data <data repository> [--analysis <analysis repository>] [--control]
"""
import argparse, collections, copy, csv, hashlib, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, 'build'))
import dehyph  # noqa: E402
from build_select import find_analysis  # noqa: E402

GR = ['paid for', 'done', 'proposed', 'discussed']
GW = {'paid for': 'Paid for', 'done': 'Done', 'proposed': 'Proposed', 'discussed': 'Discussed'}
RULED_OUT = {'c1_04-a023', 'c1_06-a042', 'c1_06-a063', 'c1_03-a067'}
FOLLOW_UP = {'x1_01-055', 'x1_01-056', 'x1_01-057', 'x1_04-051', 'x1_04-052', 'x1_04-053', 'x1_05-060', 'x1_05-061', 'x1_05-062',
             'x1_22-023', 'x1_19-049', 'x1_35-031', 'x1_03-217', 'x1_02-026', 'x2_38-a012'}
FOOT_RULE = ['chosen by a written rule', 'skipping passages whose grade is under a follow-up check',
             'two spans of its page with our words between them, not one whole sentence']
REQUIRED = ["The administration chose which files to post, so nothing here is a share of USAID's work or budget.",
            '11 of the 610 activities are programs described as a whole whose 45 named parts are also counted.',
            'These are countries named in the quoted passages; an activity that names two counts under each, so the 68 rows add up to 418, not 327.',
            '283 of the 610 activities name no country or territory',
            'The United States line holds activities whose rows say they concern the United States; it is not the same as the U.S.-audiences test.']
FORBID = [(r'\bfixed rule\b', '"fixed rule"'), (r'\b410\b', 'a count of the first version'), (r'\bfinal\b', '"final"'), (r'2026-12-07b', 'version b'),
          (r'\bI (read|went through|combed through)\b', '"I read"'), (r'\bNo page (shows|says)\b', 'a negative not stated of the catalogue'),
          (r'\bspent\b', '"spent"'),
          (r'\bUSAID (removed|took down|deleted|disabled|deactivated)\b|\b(removed|taken down|disabled) by USAID\b', 'a removal credited to USAID'),
          (r'\b(the public|Americans|people) (believe|believes|think|thinks|know|knows)\b', 'a statement about what the public believes')]
PERSONS = r'\b(Giammattei|Barrios|Samantha|Power|Coleman|Guilarte|Musk|Benz)\b|\b(President|Administrator|Ambassador|Judge|Senator|Minister) [A-Z][a-z]+'
PINS = {'versions/2026-12-07c/catalogue_activities.tsv': 'e1d9857b677701cc', 'versions/2026-12-07c/catalogue_rows.tsv': 'e0c249ea1603527b',
        'versions/2026-12-07c/cuts/places.tsv': 'faa9cd2bc8078d97', 'versions/2026-12-07c/cuts/CUTS.md': '89c87b5386e39bd5',
        'versions/2026-12-07c/CATALOGUE.md': '31579e6b97bcabba', 'versions/2026-12-07c/figure_elements_plain_fit.tsv': '8ed134c2616c5b3c',
        'method/checks/place_mapping.tsv': '887a232f5625246b', 'activities/pairs_kept_apart_or_merged.tsv': 'e93e0386d76a5de1'}
t = lambda p: list(csv.DictReader(open(p, newline='', encoding='utf-8'), delimiter='\t'))


def norm(s):
    s = (s.replace('“', '"').replace('”', '"').replace('‘', "'").replace('’', "'").replace('–', '-').replace('—', '-')
         .replace(' ', ' ').replace('​', ''))
    return ' '.join(s.split())


def load_static(A, D):
    S = {}
    for p, h in PINS.items():
        got = hashlib.sha256(open(os.path.join(A, p), 'rb').read()).hexdigest()[:16]
        if got != h:
            sys.exit(f'STOP: {p} has sha256 {got}, not {h}: not the tables this figure was drawn from')
    V = os.path.join(A, 'versions', '2026-12-07c')
    S['acts'] = t(V + '/catalogue_activities.tsv')
    S['rows'] = {r['row']: r for r in t(V + '/catalogue_rows.tsv')}
    S['places'] = t(V + '/cuts/places.tsv')
    S['mp'] = {r['string_as_recorded']: r for r in t(os.path.join(A, 'method/checks/place_mapping.tsv'))}
    md = t(os.path.join(A, 'activities/pairs_kept_apart_or_merged.tsv'))
    ids = {a['activity_id'] for a in S['acts']}
    alias = {}
    for r in md:
        if r['decision'] != 'keep':
            x, y = r['id_1'], r['id_2']
            if x in ids and y not in ids:
                alias[y] = x
            elif y in ids and x not in ids:
                alias[x] = y

    def res(x):
        for _ in range(10):
            if x in ids or x not in alias:
                break
            x = alias[x]
        return x
    S['keep'] = {frozenset((res(r['id_1']), res(r['id_2']))) for r in md if r['decision'] == 'keep'}
    par = {a: a for a in ids}

    def f(x):
        while par[x] != x:
            par[x] = par[par[x]]; x = par[x]
        return x
    for r in md:
        if r['decision'] == 'keep':
            x, y = res(r['id_1']), res(r['id_2'])
            if x in ids and y in ids:
                par[f(x)] = f(y)
    S['n391'] = len({f(a) for a in ids})
    PAGE = re.compile(r'^===== page (\d+) \[([^\]]*)\] =====$', re.M)
    raws = {}

    def raw(doc):
        if doc not in raws:
            tx = open(os.path.join(D, 'text', f'{doc}.txt'), encoding='utf-8').read()
            ms = list(PAGE.finditer(tx))
            raws[doc] = {int(m.group(1)): tx[m.end(): ms[i + 1].start() if i + 1 < len(ms) else len(tx)] for i, m in enumerate(ms)}
        return raws[doc]
    cache = {}

    def pages(doc):
        if doc not in cache:
            cache[doc] = {k: norm(dehyph.clean_page(v)) for k, v in raw(doc).items()}
        return cache[doc]
    S['pages'], S['raw'] = pages, raw
    S['e20'] = [e for e in t(V + '/figure_elements_plain_fit.tsv') if e['element'] == 'E020'][0]['text']
    S['dehyph_ok'] = dehyph.self_test()[0]
    return S


def check(B, S):
    F = collections.defaultdict(list)
    rec = B['record']
    E = {e['element']: e for e in B['elements']}
    def fail(k, msg):
        F[E[k]['kind'] if k in E else 'structure'].append(f'{k}: {msg}')
    refs = {k: [x for x in e['record_ids'].split(' ; ') if x] for k, e in E.items()}
    # 1. elements and claims; record ids
    cel = collections.Counter(c['element'] for c in B['claims'])
    for k in E:
        if not cel[k]:
            fail(k, 'has no claims.tsv line')
        for r in refs[k]:
            if r != 'LAYOUT' and r not in rec:
                fail(k, f'names a record line that does not exist: {r}')
    for k in cel:
        if k not in E:
            F['structure'].append(f'claims.tsv names {k}, which elements.tsv lacks')
    # 2. independent recount of the places
    per = collections.defaultdict(list)
    for a in S['acts']:
        for p in ({S['mp'][s.strip()]['place'] for s in a['countries'].split(';') if s.strip()} or {'no place named'}):
            per[p].append(a)
    tab = {l['place']: l for l in S['places']}
    for p, l in tab.items():
        got = [len(per[p])] + [sum(1 for a in per[p] if a['strongest_grade'] == g) for g in GR]
        want = [int(l['activities'])] + [int(l['strongest_grade_' + g.replace(' ', '_')]) for g in GR]
        if got != want:
            F['structure'].append(f'recount of {p} {got} differs from cuts/places.tsv {want}')
    cplaces = [p for p, l in tab.items() if l['kind'] in ('country', 'territory')]
    drawn = collections.Counter()
    for k, e in E.items():
        if e['kind'] == 'place':
            drawn[e['text']] += 1
            c = E.get(k[:-1] + 'c')
            if not c or int(c['text']) != len(per[e['text']]):
                fail(k[:-1] + 'c' if c else k, f'drawn count of {e["text"]} is not its recount ({len(per[e["text"]])})')
            s = E.get(k[:-1] + 's')
            if s:
                want = ([] if any(a['strongest_grade'] == 'paid for' for a in per[e['text']]) else ['none paid for']) + \
                       [f"{sum(1 for a in per[e['text']] if a['strongest_grade'] == g)} {g}" for g in GR if any(a['strongest_grade'] == g for a in per[e['text']])]
                if s['text'] != ' · '.join(want):
                    fail(k[:-1] + 's', f'grade split of {e["text"]} is not its recount')
        if e['kind'] == 'place list':
            for p in e['text'].split(', '):
                drawn[p] += 1
                n = {'E017': 2, 'E019': 1}.get(k)
                if n and len(per[p]) != n:
                    fail(k, f'{p} is listed under {n} each but its recount is {len(per[p])}')
        if e['kind'] == 'region list':
            for item in e['text'].split(' · '):
                p, n = item.rsplit(' ', 1)
                if tab.get(p, {}).get('kind') != 'region' or int(n) != len(per[p]):
                    fail(k, f'region item {item} is not a region line of the table with its count')
        if e['kind'] == 'group list':
            for p in e['text'].split(' · '):
                if tab.get(p, {}).get('kind') != 'group not named by country':
                    fail(k, f'group item {p} is not a group line of the table')
    for p in cplaces:
        if drawn[p] != 1:
            F['structure'].append(f'{p} is drawn {drawn[p]} times')
    for p in drawn:
        if p not in cplaces:
            F['structure'].append(f'{p} is drawn as a country but is not a country or territory line')
    # 3. numbers against their record lines; headline counts recounted
    for k, e in E.items():
        vals = ' '.join(rec[r]['value'] + ' ' + rec[r]['what'] for r in refs[k] if r in rec)
        allowed = set(re.findall(r'\d+(?:,\d{3})*', vals))
        if k == 'E032':
            allowed |= {'1', '2', '7', '2026'}
        for n in re.findall(r'\d+(?:,\d{3})*', e['text'] if e['kind'] != 'quotation' else ''):
            if n not in allowed:
                fail(k, f'number {n} is not in its record lines')
    n327 = sum(1 for a in S['acts'] if any(S['mp'][s.strip()]['kind'] in ('country', 'territory', 'part of a country') for s in a['countries'].split(';') if s.strip()))
    heads = {'N:610': len(S['acts']), 'N:327': n327, 'N:68': len(cplaces), 'N:283': len(S['acts']) - n327, 'N:236': len(per['no place named']),
             'N:418': sum(len(per[p]) for p in cplaces), 'N:11programs': sum(1 for a in S['acts'] if a['umbrella_of']),
             'N:45parts': sum(1 for a in S['acts'] if a['part_of']), 'N:391': S['n391']}
    for k, v in heads.items():
        if int(rec[k]['value']) != v:
            F['structure'].append(f'record {k} {rec[k]["value"]} differs from the recount {v}')
    for k, e in E.items():   # each drawn element that names a head count shows the recounted value
        for r in refs[k]:
            if r in heads and str(heads[r]) not in e['text']:
                fail(k, f'does not show the recount {heads[r]} of {r}')
    # 4. quoted lines
    chosen = []
    A = {a['activity_id']: a for a in S['acts']}
    for k, e in E.items():
        if e['kind'] != 'quotation':
            continue
        rid = refs[k][0]
        row = S['rows'].get(re.search(r'row (\S+) ', rec[rid]['source']).group(1))
        if row is None:
            fail(k, 'not a quotation of a row'); continue
        if row['row'] in FOLLOW_UP:
            fail(k, f'a passage of a row whose grade is under the compiler\'s follow-up ({row["row"]})')
        pg = S['pages'](row['document']).get(int(row['page']), '')
        if rec.get(rid + ':form', {}).get('value') == 'spans':
            spans = [rec[x]['value'] for x in sorted(r for r in refs[k] if re.match(r'Q:[^:]+:span\d$', r))]
            if len(spans) != 2 or e['text'] != f'UkraineNow, a campaign USAID "{spans[0]}", which "{spans[1]}"':
                fail(k, 'the two-span line is not the spans with our words between them')
            for sp in spans:
                if sp not in S['e20'] or norm(sp) not in pg:
                    fail(k, f'a span is not in the lead figure\'s E020 or not on page {row["page"]}')
            i = -2
        else:
            q = e['text'][1:-1] if e['text'].startswith('"') and e['text'].endswith('"') else None
            if q is None:
                fail(k, 'not a quotation of a row'); continue
            if norm(q) not in norm(dehyph.clean_quote(row['quote'].replace('“', '"').replace('”', '"').replace('’', "'").replace('‘', "'"),
                                                      S['raw'](row['document']).get(int(row['page']), '').replace('’', "'").replace('“', '"').replace('”', '"'))):
                fail(k, f'the quotation is not inside the quotation of row {row["row"]}, character for character')
            i = pg.find(norm(q))
        if i == -1:
            fail(k, f'the quotation is not on page {row["page"]} of text/{row["document"]}.txt')
        elif i >= 0:
            before = pg[:i].rstrip()
            if before and before[-1] not in '.!?:' and not before.endswith(rid[2:]):
                fail(k, 'the quotation does not start a sentence on its page')
            after = pg[i + len(norm(q)):]
            if after and not after.startswith(' '):
                fail(k, 'the quotation ends inside a word on its page')
        a = A[row['activity_id']]
        g = E.get(k[:-1] + 'g')
        if not g or g['text'] != GW[row['grade']] or row['grade'] != a['strongest_grade']:
            fail(k[:-1] + 'g' if g else k, 'the grade word is not the passage\'s grade or not the activity\'s strongest grade')
        if not any(a[f'T{x}_fit'] == 'plain' for x in range(1, 7)):
            fail(k, 'the activity is not a plain fit to any test')
        if a['activity_id'] in RULED_OUT:
            fail(k, 'an activity the compiler ruled out')
        d = E.get(k[:-1] + 'd')
        title = row['document_title'].replace('’', "'")
        if not d or not d['text'].startswith(title) or not d['text'].endswith(f'p. {row["page"]}') or \
                (row['doc_status'] == 'draft' and 'D:' + row['document'] in rec and 'draft' not in d['text'].lower()):
            fail(k[:-1] + 'd' if d else k, 'its document, page or draft mark differs from the row')
        chosen.append(a['activity_id'])
    for x in range(len(chosen)):
        for y in range(x + 1, len(chosen)):
            if frozenset((chosen[x], chosen[y])) in S['keep']:
                F['structure'].append(f'both members of a kept-apart pair are quoted: {chosen[x]} and {chosen[y]}')
    titles = {r['document']: r['document_title'] for r in S['rows'].values()}
    BASES = {'publication-022': [(4, r'Cell: \w+\s+Comment:'), (37, r'Cell: \w+\s+Comment:')], 'batch-2-177': [(1, r'PRE-DECISIONAL DRAFT')], 'batch-2-095': ['TITLE']}
    for k, e in E.items():
        if e['kind'] == 'document and page' and 'draft' in e['text'].lower():
            doc = re.search(r'document (\S+) ', rec[refs[k][0]]['source']).group(1)
            ok = bool(e.get('draft_basis')) and 'D:' + doc in rec and e['draft_basis'] == rec['D:' + doc]['value'] and doc in BASES
            for it in BASES.get(doc, []):
                if it == 'TITLE':
                    ok = ok and 'draft' in titles[doc].lower()
                else:
                    ok = ok and bool(re.search(it[1], S['raw'](doc).get(it[0], '')))
            if not ok:
                fail(k, '"draft" beside a source without a basis found on the page or in the posted title')
    if not S['dehyph_ok']:
        F['structure'].append('the line-end hyphen self-test (with its controls) fails')
    # 5. wordings
    fig = ' '.join(e['text'] for e in B['elements'])
    for w in FOOT_RULE:
        if fig.count(w) != 1:
            F['foot'].append(f'the foot does not say once: {w}')
    for r in REQUIRED:
        if fig.count(r) != 1:
            F['foot'].append(f'required sentence present {fig.count(r)} times: {r[:50]}')
    for rx, what in FORBID:
        if re.search(rx, fig):
            F['wording'].append(f'forbidden on the figure: {what}')
    if re.search(PERSONS, fig):
        F['wording'].append('an individual person is named')
    if re.search('[“”‘’]', fig):
        F['wording'].append('a curly quotation mark')
    try:
        from PIL import Image
        with Image.open(os.path.join(HERE, 'places_68.png')) as im:
            if not (2500 <= im.width <= 2800 and im.height <= 1.6 * im.width):
                F['structure'].append(f'places_68.png is {im.size}')
    except ImportError:
        F['structure'].append('Pillow is not installed: the picture size was not checked')
    return F


def report(B, F):
    kinds = collections.Counter(e['kind'] for e in B['elements'])
    lines = []
    for kd in sorted(kinds):
        f = F.get(kd, [])
        lines.append(f'{kd}: {kinds[kd]} elements, {len(f)} failures' + ''.join('\n  FAIL ' + x for x in f))
    for kd in ('structure', 'wording'):
        f = F.get(kd, [])
        lines.append(f'({kd} of the whole figure): {len(f)} failures' + ''.join('\n  FAIL ' + x for x in f))
    return lines, sum(len(v) for v in F.values())


def main():
    ap = argparse.ArgumentParser(description='check every element of the places figure against the two repositories')
    ap.add_argument('--analysis')
    ap.add_argument('--data', required=True)
    ap.add_argument('--control', action='store_true')
    a = ap.parse_args()
    A = a.analysis or find_analysis(HERE)
    if not A:
        sys.exit('STOP: the analysis repository was not found above this file; give --analysis')
    S = load_static(A, a.data)
    B = {'elements': t(os.path.join(HERE, 'elements.tsv')), 'claims': t(os.path.join(HERE, 'build', 'claims.tsv')),
         'record': {r['id']: r for r in t(os.path.join(HERE, 'build', 'inputs', 'record.tsv'))}}
    F = check(B, S)
    lines, nf = report(B, F)
    print('\n'.join(lines))
    n = len(B['elements'])
    if not a.control:
        print(f'CHECK PASS {n} elements' if nf == 0 else f'CHECK FAIL: {nf} failures in {n} elements')
        sys.exit(0 if nf == 0 else 1)
    base = {x for v in F.values() for x in v}
    ok = 0
    ukr = next(e['element'] for e in B['elements'] if e['kind'] == 'place' and e['text'] == 'Ukraine')[:-1] + 'c'
    srb = next(e['element'] for e in B['elements'] if e['kind'] == 'place' and e['text'] == 'Serbia')[:-1] + 'q'
    for what, eid, old, new in (('one number changed', ukr, '36', '37'), ('one word of a quoted line changed', srb, 'Serbian youth', 'Serbian voters')):
        T = copy.deepcopy(B)
        hit = 0
        for e in T['elements']:
            if e['element'] == eid and old in e['text']:
                e['text'] = e['text'].replace(old, new, 1); hit += 1
        got = [x for v in check(T, S).values() for x in v if x not in base and x.startswith(eid + ':')]
        ok += bool(hit and got)
        print(f'control: {what} ({eid}: "{old}" -> "{new}"): ' + (f'REPORTED: {got[0]}' if hit and got else 'NOT REPORTED' if hit else 'NOT APPLIED'))
    print(f'CONTROL PASS: {ok} of 2 changes reported' if ok == 2 else f'CONTROL FAIL: {ok} of 2 changes reported')
    sys.exit(0 if ok == 2 and nf == 0 else 1)


if __name__ == '__main__':
    main()
