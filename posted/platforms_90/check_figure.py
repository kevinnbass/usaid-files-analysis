#!/usr/bin/env python3
"""check_figure.py: check every element of the platforms figure (90 activities, two images) against the two repositories.

Re-reads build/elements.tsv and build/claims.tsv (this pack's own tables; see REPRODUCE.md, "Where this pack stands") (and build/inputs/record.tsv, for the layout facts of each card: its company
group and grade) and checks, inside the analysis repository (--analysis) and the data repository (--data) only:
  - elements.tsv, claims.tsv and the record hold the same elements with the same text, both ways;
  - every count is recomputed from versions/2026-12-07c/ (catalogue_activities.tsv, catalogue_rows.tsv, figure_table*.tsv,
    cuts/platforms.tsv, cuts/overlaps.tsv), the audience line from row_tests.tsv, the cards drawn from the card rule
    (build/select_cards.py, run here);
  - every card: grade word = the catalogue's T1 grade, place = the activity's countries, a plain fit, the company group = the first
    company its quoted words name, no proposal told as paid for, never both members of a kept-apart pair, every candidate of the
    rule drawn or kept apart from a drawn one;
  - every quotation: each piece inside its row's quotation (catalogue_rows.tsv) and on a page it cites (text/<document>.txt);
    a line quoting another activity's row only where the compiler ruled it (the Georgia briefer, p. 17);
  - every date on a card stands on a page the card cites; every actor named in a card's lead stands on the card's pages;
  - "draft" only with a basis found on the page or in the posted title;
  - the required sentences once per image; no wording the drawing lane's rules forbid (a count of the first version, "final",
    version b, "I read", a removal credited to USAID, "No page shows", "spent", what the public believes, a curly mark, a person's
    name from the cited pages' headers); the pictures' sizes.
Its rules are the drawing lane's check.py; left out: the checks of the lane's texts that are not published (its long post, claim,
caption facts), of Kevin's posted text, of the compiler's check messages (in neither repository: the ten wordings the compiler
required were compared there, not here), and the lane's planted false sentences.
Prints one line per element kind and a last line "CHECK PASS n elements" or the failures (exit 1).
--control: changes one number (the Meta strip count, 41 to 42) and one word of a quotation ("inauthentic" to "suspicious"), each in
a copy in memory; each must be reported; prints "CONTROL PASS" or "CONTROL FAIL".
Run:  python3 -I -B posted/platforms_90/check_figure.py --data <data repository> [--analysis <analysis repository>] [--control]
"""
import argparse, collections, copy, csv, hashlib, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, 'build'))
import select_cards as SC  # noqa: E402

TEST = 'Asking platforms to remove, restrict or flag content'
SEL = "The administration chose which files to post, so nothing here is a share of USAID's work or budget."
CUTS = 'This shows which company the quoted passage names, not what the company did.'
PROG = '11 of the 610 activities are programs described as a whole whose 45 named parts are also counted (of the 363: 11 programs, 37 parts).'
NONE = SC.NONE
MON = {m: i + 1 for i, m in enumerate(['jan', 'feb', 'mar', 'apr', 'may', 'jun', 'jul', 'aug', 'sep', 'oct', 'nov', 'dec'])}
ACTORS = ['USAID/Libya', 'USAID/Nepal', 'NDI', 'Facebook', 'Meta', 'Google', 'YouTube', 'Twitter', 'ABA ROLI', 'Tahra', 'KAFA', 'LOFIM', 'GDI',
          'Office of Transition Initiatives', 'Media-K', 'Belarusian', 'Information Resilience Council', 'troll-hunting']
DRAFT_BASES = {
    'publication-247': [(1, r'DRAFT PREDECISIONAL'), (3, r'DRAFT PREDECISIONAL'), (13, r'DRAFT PREDECISIONAL'), (1, r'Commented \[1\]')],
    'publication-102': ['TITLE', (1, r'DRAFT -- Partnership Language')],
    'publication-241': [(3, r'Commented \[1\]'), (4, r'Commented \[2\]'), (8, r'DRAFT FOLLOW-UP EMAIL')],
    'batch-2-020': [(1, r'PREDECISIONAL')],
    'batch-2-097': ['TITLE', (1, r'FINAL DRAFT')]}
CONTEXT_ROWS_ALLOWED = {('c1_01-a020', 'batch-2-066', 17)}   # the compiler's ruling: the Georgia briefer's lines beside the Georgia cards
PINS = {'versions/2026-12-07c/CATALOGUE.md': '31579e6b97bcabba', 'versions/2026-12-07c/catalogue_activities.tsv': 'e1d9857b677701cc',
        'versions/2026-12-07c/catalogue_rows.tsv': 'e0c249ea1603527b', 'versions/2026-12-07c/figure_table.tsv': '0c29504dfe94ccdf',
        'versions/2026-12-07c/figure_table_plain_fit.tsv': 'd42116e7d716a2e1', 'versions/2026-12-07c/cuts/platforms.tsv': '6394ff2b4898bda5',
        'versions/2026-12-07c/cuts/overlaps.tsv': 'f1a6e925060ac57a', 'row_tests.tsv': '32d10e2ea2f9ff4a',
        'activities/pairs_kept_apart_or_merged.tsv': 'e93e0386d76a5de1'}
PICS = {'1': 'platforms_90_1.png', '2': 'platforms_90_2.png'}


def tsv(p):
    return list(csv.DictReader(open(p, newline='', encoding='utf-8'), delimiter='\t'))


def norm(s):
    s = s.replace('’', "'").replace('‘', "'").replace('“', '"').replace('”', '"')
    return re.sub(r'\s+', ' ', s).strip()


def dates_in(s):
    out = set()
    for m in re.finditer(r'\b(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\.? (\d{1,2}), (\d{4})', s, re.I):
        out.add((int(m.group(3)), MON[m.group(1).lower()[:3]], int(m.group(2))))
    for m in re.finditer(r'\b(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\.? (\d{4})\b', s, re.I):
        out.add((int(m.group(2)), MON[m.group(1).lower()[:3]], None))
    for m in re.finditer(r'\b(\d{1,2})/(\d{1,2})/(\d{2})\b', s):
        out.add((2000 + int(m.group(3)), int(m.group(1)), int(m.group(2))))
    return out


def date_found(d, pool):
    return any(p[0] == d[0] and p[1] == d[1] and (d[2] is None or p[2] == d[2]) for p in pool)


class Repos:
    def __init__(self, A, D):
        self.A, self.D = A, D
        for p, h in PINS.items():
            got = hashlib.sha256(open(os.path.join(A, p), 'rb').read()).hexdigest()[:16]
            if got != h:
                sys.exit(f'STOP: {p} has sha256 {got}, not {h}: not the tables this figure was drawn from')
        V = os.path.join(A, 'versions', '2026-12-07c') + '/'
        self.acts = {a['activity_id']: a for a in tsv(V + 'catalogue_activities.tsv')}
        self.rows = {r['row']: r for r in tsv(V + 'catalogue_rows.tsv')}
        self.sel = SC.Selection(A).run()
        self.ft = {r['item']: r for r in tsv(V + 'figure_table.tsv')}
        self.ftp = {r['item']: r for r in tsv(V + 'figure_table_plain_fit.tsv')}
        self.plat = tsv(V + 'cuts/platforms.tsv')
        self.over = {(r['test_a'], r['test_b']): int(r['activities']) for r in tsv(V + 'cuts/overlaps.tsv') if r['line'] == 'activities that meet both'}
        self.attr = {r['uid']: r['attribution'] for r in tsv(os.path.join(A, 'row_tests.tsv'))}
        self.cat_md = open(V + 'CATALOGUE.md', encoding='utf-8').read()
        self.ukr = collections.defaultdict(set)
        for r in tsv(os.path.join(A, 'figures/ukraine_timeline/claims.tsv')):
            if r['document'] and r['page']:
                for d, p in zip(r['document'].split(), r['page'].split()):
                    self.ukr[r['element']].add((d, int(p)))
        self.nfiles = len([f for f in os.listdir(os.path.join(D, 'text')) if f.endswith('.txt')])
        self._pg = {}

    def pages(self, doc):
        if doc not in self._pg:
            t = open(os.path.join(self.D, 'text', f'{doc}.txt'), encoding='utf-8').read()
            parts = re.split(r'===== page (\d+) \[[^\]]*\] =====', t)
            d = collections.defaultdict(list)
            for i in range(1, len(parts), 2):
                d[int(parts[i])].append(norm(parts[i + 1]))
            self._pg[doc] = d
        return self._pg[doc]

    def on_page(self, doc, page, s):
        return any(s in b for b in self.pages(doc).get(int(page), []))


def counts(R):
    G = ['paid for', 'done', 'proposed', 'discussed']
    A = R.acts
    T1 = [a for a in A.values() if a['T1_grade']]
    PLAIN = [a for a in T1 if a['T1_fit'] == 'plain']
    ANYP = [a for a in A.values() if any(a[f'T{i}_fit'] == 'plain' for i in range(1, 7))]
    C = dict(n610=len(A), n90=len(T1), g90={g: sum(1 for a in T1 if a['T1_grade'] == g) for g in G}, n47=len(PLAIN),
             g47={g: sum(1 for a in PLAIN if a['T1_grade'] == g) for g in G}, n363=len(ANYP),
             prog=(sum(1 for a in A.values() if a['umbrella_of']), sum(1 for a in A.values() if a['part_of']),
                   sum(1 for a in ANYP if a['umbrella_of']), sum(1 for a in ANYP if a['part_of'])),
             prog90=(sum(1 for a in T1 if a['umbrella_of']), sum(1 for a in T1 if a['part_of'])),
             t1t6=sum(1 for a in T1 if a['T6_grade']), t1t3=sum(1 for a in T1 if a['T3_grade']),
             us=sum(1 for a in T1 if 'United States' in a['countries']), nfiles=R.nfiles)
    C['plat'] = {}
    for name, _ in SC.PLAT + [(NONE, None)]:
        xs = [a for a in T1 if name in R.sel.act_named(a['activity_id'])]
        if xs:
            C['plat'][name] = [len(xs)] + [sum(1 for a in xs if a['T1_grade'] == g) for g in G]
    aud = set()
    for a in T1:
        if a['T3_grade']:
            v = [R.attr.get(r['row']) for r in R.rows.values() if r['activity_id'] == a['activity_id'] and 'T3' in r['tests'].split()]
            aud.add('told' if 'shown' in v else 'said to be hidden' if 'not_shown' in v else 'not stated')
    C['aud'] = aud
    # the tables agree with the recount (figure_table, figure_table_plain_fit, platforms.tsv, overlaps.tsv, CATALOGUE.md)
    bad = []
    if int(R.ft[TEST]['total']) != C['n90'] or [int(R.ft[TEST][x]) for x in ('Paid for', 'Done', 'Proposed', 'Discussed')] != [C['g90'][g] for g in G]:
        bad.append('versions/2026-12-07c/figure_table.tsv: the platforms line differs from catalogue_activities.tsv')
    if int(R.ftp[TEST]['total']) != C['n47'] or [int(R.ftp[TEST][x]) for x in ('Paid for', 'Done', 'Proposed', 'Discussed')] != [C['g47'][g] for g in G]:
        bad.append('versions/2026-12-07c/figure_table_plain_fit.tsv: the platforms line differs from catalogue_activities.tsv')
    for r in R.plat:
        if C['plat'].get(r['platform_named']) != [int(r['activities_under_the_platforms_test'])] + [int(r[g.replace(' ', '_')]) for g in G]:
            bad.append(f'cuts/platforms.tsv line {r["platform_named"]} differs from the recount')
    if R.over[(TEST, 'Reaching or concerning audiences in the United States')] != C['t1t6'] or \
            R.over[(TEST, 'Paid or unattributed messaging to shift what audiences believe')] != C['t1t3']:
        bad.append('cuts/overlaps.tsv differs from the recount')
    if f'{C["n90"]} activities: {C["g90"]["paid for"]} paid for, {C["g90"]["done"]} done, {C["g90"]["proposed"]} proposed, {C["g90"]["discussed"]} discussed.' not in R.cat_md:
        bad.append('CATALOGUE.md: the platforms line differs')
    return C, bad


def nums(d):
    return f'{d["paid for"]} paid for, {d["done"]} done, {d["proposed"]} proposed, {d["discussed"]} discussed'


def person_names(R, docs):
    names = {'Ria Strasser-Galvis', 'Daniella Burgi-Pallomino', 'Josh Blumenfeld', 'Susan Wojcicki', 'Yassmin Barrios'}
    for d in docs:
        t = open(os.path.join(R.D, 'text', f'{d}.txt'), encoding='utf-8').read()
        names |= set(re.findall(r'@[\w.]+\.(?:gov|com|org)>?\s+([A-Z][a-z]+ [A-Z][A-Za-z\-]+)', t))
        names |= set(re.findall(r'(?:From|To|Cc): ([A-Z][a-z]+ [A-Z][A-Za-z\-]+) <', t))
    return {n for n in names if not re.search(r'USAID|Office|Team|Field|Press|Troika|Outreach|Command|Mail', n)}


def srcs_of(R, src):
    """(document, page) pairs a source string cites: doc:/page:text/<doc>.txt:<page>, or a Ukraine timeline element."""
    out = [(m.group(1), int(m.group(2))) for m in re.finditer(r'(?:doc|page):text/([a-z0-9\-]+)\.txt:(\d+)', src)]
    for m in re.finditer(r'figures/ukraine_timeline/claims\.tsv:([\w.]+)', src):
        out += sorted(R.ukr[m.group(1)])
    return out


def check(S, R, C):
    """S: dict(els=[...], claims=[...], rec=[...]). Returns {kind: [failures]} and the count of elements."""
    F = collections.defaultdict(list)
    els, claims, rec = S['els'], S['claims'], S['rec']
    by = {r['id']: r for r in rec}
    ek = {(e['image'], e['element']): e for e in els}
    ck = collections.defaultdict(list)
    for c in claims:
        ck[(c['where'], c['element'])].append(c)
    kind = {(e['image'], e['element']): e['kind'] for e in els}
    def fail(key, msg):
        F[kind.get(key, 'structure')].append(f'{key[1]} ({key[0]}): {msg}')
    # 1. elements, claims and record: the same elements with the same text, both ways
    for key, e in ek.items():
        r = by.get(e['record_id'])
        if not r or r['text'] != e['text'] or PICS[r['image']] != e['image']:
            fail(key, 'differs from its record line')
        cs = ck.get(key, [])
        if len(cs) != 1 or cs[0]['claim'] != e['text']:
            fail(key, 'its claims.tsv line is missing or differs')
    for key in ck:
        if key not in ek:
            F['structure'].append(f'claims.tsv line {key} is no element')
    for r in rec:
        if r['kind'] != 'hidden' and (PICS[r['image']], r['id']) not in ek:
            F['structure'].append(f'record line {r["id"]} is not drawn')
    def text(img, eid):
        return ek.get((PICS[str(img)], eid), {}).get('text')
    def k(img, eid):
        return (PICS[str(img)], eid)
    # 2. counts recomputed
    pln = C['plat']
    KEY = {'Facebook, Instagram, WhatsApp (Meta)': 'meta', 'Google, YouTube': 'goog', 'Twitter': 'tw', NONE: 'none'}
    DISP = {'Facebook, Instagram, WhatsApp (Meta)': 'Facebook, Instagram or WhatsApp (Meta)', 'Google, YouTube': 'Google or YouTube', 'Twitter': 'Twitter',
            NONE: 'No company named in the quoted words'}
    for img in (1, 2):
        exp = {f'i{img}.sub1': f'Of the {C["n610"]} activities that the published version of the catalogue (2026-12-07c) finds in the {C["nfiles"]} files posted on usaid.gov as the "USAID Files", the {C["n90"]} under this test: {nums(C["g90"])}.',
               f'i{img}.sub2': f'{C["n47"]} of the {C["n90"]} are a plain fit to the test ({nums(C["g47"])}), and so among the {C["n363"]} activities the readers found a plain fit to a test; every card comes from those {C["n47"]}.',
               f'f{img}.prog': PROG if C['prog'] == (11, 45, 11, 37) else 'programs recount differs',
               f'f{img}.prog90': f'Of the {C["n90"]} under this test, {C["prog90"][0]} is a program described as a whole and {C["prog90"][1]} are named parts of programs; the Sri Lanka list of April 2013 is a named part of the work the June 2013 e-mail to Facebook describes as a whole, and both are drawn.',
               f'f{img}.sel': SEL, f'f{img}.cuts': CUTS}
        for eid, v in exp.items():
            if text(img, eid) != v:
                fail(k(img, eid), 'differs from the recount')
        aud = text(img, f'f{img}.aud') or ''
        if not (f'None of the {C["n90"]} meets' in aud and C['t1t6'] == 0 and C['us'] == 0 and f'for the {C["t1t3"]} of the {C["n90"]} among them it gives "not stated"' in aud and C['aud'] == {'not stated'}):
            fail(k(img, f'f{img}.aud'), 'the audience line differs from the recount (overlaps.tsv, countries, row_tests.tsv attribution)')
    if text(1, 'i1.title') != f'{C["n90"]} activities in the USAID Files meet "{TEST}", counting every fit':
        fail(k(1, 'i1.title'), 'the count differs')
    if text(2, 'i2.title') != f'The same {C["n90"]} activities, continued: the quoted words of {pln["Google, YouTube"][0]} name Google or YouTube, {pln["Twitter"][0]} Twitter, and {pln[NONE][0]} no company':
        fail(k(2, 'i2.title'), 'the counts differ from cuts/platforms.tsv')
    for name, v in pln.items():
        kk = KEY[name]
        if text(1, f's1.{kk}.n') != str(v[0]):
            fail(k(1, f's1.{kk}.n'), f'strip count differs from cuts/platforms.tsv ({v[0]})')
        if text(1, f's1.{kk}.g') != f'{v[1]} paid for · {v[2]} done · {v[3]} proposed · {v[4]} discussed':
            fail(k(1, f's1.{kk}.g'), 'strip grades differ from cuts/platforms.tsv')
        if text(1, f's1.{kk}.lab') != DISP[name]:
            fail(k(1, f's1.{kk}.lab'), 'strip label is not the company line of cuts/platforms.tsv')
    sl = text(2, 'i2.strip.line') or ''
    want_sl = (f'Which company their quoted words name, of all {C["n90"]}: Facebook, Instagram or WhatsApp (Meta) {pln["Facebook, Instagram, WhatsApp (Meta)"][0]} (image 1), '
               f'Google or YouTube {pln["Google, YouTube"][0]}, Twitter {pln["Twitter"][0]}, no company {pln[NONE][0]}. An activity whose quoted words name two companies counts under each, so the four add to more than {C["n90"]}.')
    if sl != want_sl:
        fail(k(2, 'i2.strip.line'), 'differs from cuts/platforms.tsv')
    if text(1, 'i1.strip.note') != f'An activity whose quoted words name two companies counts under each, so the four add to more than {C["n90"]}.':
        fail(k(1, 'i1.strip.note'), 'differs from the count')
    # the drawn cards against the card rule (select_cards.py, run here)
    sel = {o[0]: o for o in R.sel.out}
    cards = sorted({r['id'].split('.')[0] for r in rec if re.fullmatch(r'c\d\d\.meta', r['id'])})
    img_of = {c: by[c + '.meta']['image'] for c in cards}
    drawn = {by[c + '.meta']['activity_id']: c for c in cards}
    if set(drawn) != set(sel):
        F['structure'].append(f'the cards drawn are not the cards of the rule: only drawn {sorted(set(drawn) - set(sel))}, only by the rule {sorted(set(sel) - set(drawn))}')
    nd = R.sel.notdrawn
    n_notplain = sum(1 for _, w in nd if w.startswith('fit')); n_disc = sum(1 for _, w in nd if w == 'graded discussed'); n_kept = sum(1 for _, w in nd if w.startswith('kept apart'))
    for img in (1, 2):
        if text(img, f'f{img}.drawn') != (f'In all, {len(sel)} of the {C["n90"]} are drawn on the two images; the other {C["n90"] - len(sel)} ({n_notplain} not a plain fit, {n_disc} plain fits only discussed, {n_kept} kept apart from a drawn activity as possibly the same one) are listed in the published catalogue.'):
            fail(k(img, f'f{img}.drawn'), 'differs from the card rule run here')
        mine = [c for c in cards if img_of[c] == str(img)]
        ms = sum(1 for c in mine if sel.get(by[c + '.meta']['activity_id'], [''] * 4)[3] != 'proposed'); mp = len(mine) - ms
        want = (f'The {len(mine)} drawn whose quoted words name Facebook, Instagram or WhatsApp: {ms} paid for or done, then {mp} proposals' if img == 1
                else f'The {len(mine)} drawn under the other three heads: {ms} paid for or done, {mp} proposals')
        if text(img, f'i{img}.sec') != want:
            fail(k(img, f'i{img}.sec'), 'differs from the cards drawn')
    for name in [r['platform_named'] for r in R.plat]:
        kk, img = KEY[name], (1 if name == 'Facebook, Instagram, WhatsApp (Meta)' else 2)
        under = [a for a, o in sel.items() if o[1] == name]
        if not under:
            continue
        elsewhere = [a for a, o in sel.items() if o[1] != name and name in o[2].split('; ')]
        want = f'{len(under)} of the {pln[name][0]} drawn' + (f' here; {len(elsewhere)} more on image 1 also names it' if elsewhere else '') + ('; the page around a passage may name one' if kk == 'none' else '')
        if text(img, f'g{img}.{kk}.sub') != want:
            fail(k(img, f'g{img}.{kk}.sub'), 'differs from the cards of the rule')
        if text(img, f'g{img}.{kk}') != DISP[name].upper():
            fail(k(img, f'g{img}.{kk}'), 'group head is not the company line of cuts/platforms.tsv')
    # 3. cards
    for c in cards:
        img = img_of[c]
        aid = by[c + '.meta']['activity_id']
        a = R.acts.get(aid)
        meta = json.loads(by[c + '.meta']['text'])
        if not a or a['T1_fit'] != 'plain' or a['T1_grade'] not in ('paid for', 'done', 'proposed'):
            fail(k(img, c + '.badge'), 'not a plain fit graded paid for, done or proposed'); continue
        if text(img, c + '.badge') != a['T1_grade'].upper():
            fail(k(img, c + '.badge'), f'grade word differs from the catalogue ({a["T1_grade"]})')
        if meta['grade'] != a['T1_grade'] or meta['group'] != R.sel.act_named(aid)[0]:
            fail(k(img, c + '.badge'), 'its group or grade differs from the catalogue and the company its quoted words name first')
        place = ', '.join(x.strip() for x in a['countries'].split(';') if x.strip()) or 'No place named'
        if text(img, c + '.place') != place:
            fail(k(img, c + '.place'), 'place differs from the catalogue')
        if meta['grade'] == 'proposed' and re.search(r'\b(paid for|PAID FOR)\b', ' '.join(e['text'] for (im, eid), e in ek.items() if eid.startswith(c + '.'))):
            fail(k(img, c + '.badge'), 'a proposal told as paid for')
    da = list(drawn)
    for i, x in enumerate(da):
        for y in da[i + 1:]:
            if y in R.sel.keep[x]:
                F['structure'].append(f'kept-apart pair drawn: {x} and {y}')
    # 4. quotations, 5. dates and actors, 6. draft
    cl = {(c['where'], c['element']): c for c in claims}
    for key, e in ek.items():
        c = cl.get(key)
        if not c:
            continue
        r = by.get(e['record_id'], {})
        kd = r.get('kind', '')
        if kd in ('quote', 'red', 'ctx', 'owner') and '"' in e['text']:
            t = e['text']
            st = t.rindex(': "') + 3 if (kd != 'quote' and ': "' in t) else t.index('"') + 1
            body = t[st: t.rindex('"')]
            parts = []
            for seg in body.split('"; "'):
                parts += [x.strip() for x in re.split(r' \.\.\. ', seg.strip().strip('.').strip() if seg.endswith('...') or seg.startswith('...') else seg)]
            parts = [x[3:].strip() if x.startswith('...') else x for x in parts]
            parts = [x[:-3].strip() if x.endswith('...') else x for x in parts]
            srcs = srcs_of(R, c['source'])
            rowq = norm(R.rows[r['row']]['quote']) if kd == 'quote' and r.get('row') in R.rows else None
            for x in parts:
                if not x:
                    continue
                if rowq is not None and x not in rowq:
                    fail(key, f'quotation not in row {r["row"]}: "{x[:50]}"')
                if not any(R.on_page(d, p, x) for d, p in srcs):
                    fail(key, f'quotation not on a page it cites: "{x[:50]}"')
            if kd in ('red', 'ctx', 'owner'):
                for d, p in srcs:
                    for rr in R.rows.values():
                        if rr['document'] == d and int(rr['page']) == p and rr['activity_id'] != r['activity_id'] and \
                                any(norm(x) in norm(rr['quote']) for x in parts if len(x) > 30) and (rr['activity_id'], d, p) not in CONTEXT_ROWS_ALLOWED:
                            fail(key, f'quotes row {rr["row"]} of another activity ({rr["activity_id"]}) without a ruling')
    for cid in cards:
        img = img_of[cid]
        srcs = set()
        for (im, eid), c in cl.items():
            if eid.startswith(cid + '.'):
                srcs |= set(srcs_of(R, c['source']))
        pool = set()
        for d, p in srcs:
            for b in R.pages(d).get(p, []):
                pool |= dates_in(b)
        for (im, eid), e in ek.items():
            if eid.startswith(cid + '.') and by.get(e['record_id'], {}).get('kind') in ('date', 'label', 'red', 'ctx', 'owner') and not eid.endswith('.tag'):
                for d in dates_in(e['text']):
                    if not date_found(d, pool):
                        fail((im, eid), f'date {d} not on a page the card cites')
        lead = text(img, cid + '.lead') or ''
        alltxt = ' '.join(b for d, p in srcs for b in R.pages(d).get(p, []))
        for act in ACTORS:
            alias = {'Facebook': ['facebook', 'fb.com', ' fb ', "fb's"], 'YouTube': ['youtube', ' yt ']}.get(act, [act.lower()])
            if re.search(r'\b' + re.escape(act) + r'\b', lead) and not any(x in ' ' + alltxt.lower() + ' ' for x in alias):
                fail(k(img, cid + '.lead'), f'actor "{act}" is not on the card\'s pages')
    titles = {r['document']: norm(r['document_title']) for r in R.rows.values()}
    for key, e in ek.items():
        r = by.get(e['record_id'], {})
        if r.get('kind') == 'grade_def' or not re.search(r'(?i)\bdraft\b', e['text']):
            continue
        doc = (e.get('draft_basis') or '').split(':')[0]
        ok = bool(e.get('draft_basis')) and doc in DRAFT_BASES and (r.get('row') not in R.rows or R.rows[r['row']]['document'] == doc)
        for it in DRAFT_BASES.get(doc, []):
            if it == 'TITLE':
                ok = ok and 'draft' in titles[doc].lower()
            else:
                ok = ok and any(re.search(it[1], b) for b in R.pages(doc).get(it[0], []))
        if not ok:
            fail(key, '"draft" without a basis found on the page or in the posted title')
    # 7. wordings
    docs = {d for c in claims for d, _ in srcs_of(R, c['source'])}
    names = person_names(R, docs)
    for img in (1, 2):
        tx = ' '.join(e['text'] for (im, _), e in ek.items() if im == PICS[str(img)])
        for s, nm in ((SEL, 'selection sentence'), (CUTS, 'the CUTS.md sentence'), (PROG, 'programs sentence')):
            if tx.count(s) != 1:
                F['required'].append(f'image {img}: {nm} {tx.count(s)} times')
        own = re.sub(r'"[^"]*"', '""', tx)
        checks = [(re.search(r'(?i)\bfinal\b', tx.replace('Program Review: FINAL DRAFT', '')), '"final"'), (re.search(r'\b410\b', tx), 'a count of the first version (410)'),
                  ('2026-12-07b' in tx, 'version b'), (re.search(r'\bI read\b|\bI went through\b', tx), '"I read"'),
                  (re.search(r'\bUSAID\b[^."]{0,25}\b(removed|took down|takes down|removes|disabled|deleted|deactivated)\b', own), 'a removal credited to USAID'),
                  (re.search(r'\bNo page shows\b', tx), '"No page shows"'), (re.search(r'\bspent\b', own), '"spent"'),
                  (re.search(r'(?i)\b(the public|Americans) (believe|believes|think|thinks|know|knows)\b', own), 'what the public believes'),
                  (re.search('[‘’“”]', tx), 'a curly quotation mark')]
        for hit, what in checks:
            if hit:
                F['wording'].append(f'image {img}: {what}')
        for nm in names:
            if nm in tx:
                F['wording'].append(f'image {img}: a person named ({nm})')
    # 8. sizes
    try:
        from PIL import Image
        for p in PICS.values():
            with Image.open(os.path.join(HERE, p)) as im:
                w, h = im.size
            if w != 2600 or h > 1.6 * w:
                F['structure'].append(f'{p} is {w} x {h}')
    except ImportError:
        F['structure'].append('Pillow is not installed: the picture sizes were not checked')
    return F


def report(S, F):
    kinds = collections.Counter(e['kind'] for e in S['els'])
    lines = []
    for kd in sorted(kinds):
        f = F.get(kd, [])
        lines.append(f'{kd}: {kinds[kd]} elements, {len(f)} failures' + ''.join('\n  FAIL ' + x for x in f))
    for kd in ('structure', 'required', 'wording'):
        if kd not in kinds:
            f = F.get(kd, [])
            lines.append(f'({kd} of the whole figure): {len(f)} failures' + ''.join('\n  FAIL ' + x for x in f))
    nf = sum(len(v) for v in F.values())
    return lines, nf


def main():
    ap = argparse.ArgumentParser(description='check every element of the platforms figure against the two repositories')
    ap.add_argument('--analysis')
    ap.add_argument('--data', required=True)
    ap.add_argument('--control', action='store_true')
    a = ap.parse_args()
    A = a.analysis or SC.find_analysis(HERE)
    if not A:
        sys.exit('STOP: the analysis repository was not found above this file; give --analysis')
    R = Repos(A, a.data)
    C, bad = counts(R)
    S = dict(els=tsv(os.path.join(HERE, 'build', 'elements.tsv')), claims=tsv(os.path.join(HERE, 'build', 'claims.tsv')), rec=tsv(os.path.join(HERE, 'build', 'inputs', 'record.tsv')))
    F = check(S, R, C)
    F['structure'] += bad
    lines, nf = report(S, F)
    print('\n'.join(lines))
    n = len(S['els'])
    if not a.control:
        print(f'CHECK PASS {n} elements' if nf == 0 else f'CHECK FAIL: {nf} failures in {n} elements')
        sys.exit(0 if nf == 0 else 1)
    base = {x for v in F.values() for x in v}
    ok = 0
    for what, eid, old, new in (('one number changed', 's1.meta.n', '41', '42'), ('one word of a quotation changed', 'c05.q', 'inauthentic accounts', 'suspicious accounts')):
        T = copy.deepcopy(S)
        hit = 0
        for e in T['els']:
            if e['element'] == eid and old in e['text']:
                e['text'] = e['text'].replace(old, new, 1); hit += 1
        for c in T['claims']:
            if c['element'] == eid:
                c['claim'] = c['claim'].replace(old, new, 1)
        for r in T['rec']:
            if r['id'] == eid:
                r['text'] = r['text'].replace(old, new, 1)
        new_f = [x for v in check(T, R, C).values() for x in v if x not in base]
        got = [x for x in new_f if x.startswith(eid + ' ')]
        ok += bool(hit and got)
        print(f'control: {what} ({eid}: "{old}" -> "{new}"): ' + (f'REPORTED: {got[0]}' if hit and got else 'NOT REPORTED' if hit else 'NOT APPLIED'))
    print(f'CONTROL PASS: {ok} of 2 changes reported' if ok == 2 else f'CONTROL FAIL: {ok} of 2 changes reported')
    sys.exit(0 if ok == 2 and nf == 0 else 1)


if __name__ == '__main__':
    main()
