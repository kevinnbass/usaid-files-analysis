#!/usr/bin/env python3
"""check_figure.py: check every element of the quotation card "Facebook credited the USAID-supported ..." against the two
repositories. The card rests on version 2026-12-07a of the catalogue (versions/2026-12-07a/ of the analysis repository).

Re-reads build/elements.tsv and build/claims.tsv (this pack's own tables; see REPRODUCE.md, "Where this pack stands") and the card specification build/inputs/card_spec.json, and checks, inside
the analysis repository (--analysis) and the data repository (--data) only:
  - elements.tsv holds every string of the specification, in order, with the same text; claims.tsv carries, for every row, its
    quotation, grade word, red mark and citation as drawn, with the row's activity, catalogue row, document and page;
  - every row: the activity has a grade under the platforms test (T1) and its fit is plain; the grade word is the legend word of that
    grade; the catalogue row is that activity, document and page; the document's words stand on that page of text/<document>.txt
    (curly marks straightened, white space collapsed, the first letter's case free); the citation is the catalogue's title of the
    document and the page; the red mark stands inside the row's words and is its marked words, with at most one number; the place
    is the activity's country (or, for an activity with none, "NO COUNTRY NAMED" or "USAID STAFF, 2024"); every number in the
    description stands in the catalogue label; no two rows a kept-apart pair (activities/pairs_kept_apart_or_merged.tsv);
  - the headline: each quotation in it stands on the page its claims line names (and is that row's), and each number outside the
    quotations is printed on the page its claims line names ("2022": the memo's date);
  - the foot carries the selection sentence; no curly mark; no person's name (names in the cited documents' e-mail headers, and
    every run of two or more capitalised words must be a listed organisation, program, place, platform, document title or card
    word, as the lane listed them); no removal or funding said of USAID itself; nothing on what the public believes; no document
    called final; the picture is 3000 x 3000.
Its rules are the drawing lane's check.py (verify_spec and the checks of the card's headline); left out: the checks of the lane's
texts that are not published (its posts, claims, first lines), of Kevin's posted text, the voice checks, the lane's hand-read list
of staff names (the capitalised-run rule covers names on the card), and the lane's planted false sentences.
Prints one line per element kind and a last line "CHECK PASS n elements" or the failures (exit 1).
--control: changes one number ("23 posts" to "24 posts" in the Libya row) and one word ("credited" to "praised" in the Georgia
row), each in a copy in memory; each must be reported; prints "CONTROL PASS" or "CONTROL FAIL".
Run:  python3 -I -B posted/quote_card_facebook/check_figure.py --data <data repository> [--analysis <analysis repository>] [--control]
"""
import argparse, collections, copy, csv, hashlib, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
PINS = {'versions/2026-12-07a/CATALOGUE.md': '42f7f3d6ea8eb7b4', 'versions/2026-12-07a/catalogue_activities.tsv': 'b9125ab17c652fc9',
        'versions/2026-12-07a/catalogue_rows.tsv': '9f64a4b07f9ba7ed', 'versions/2026-12-07a/figure_table.tsv': '0e0080580237535c',
        'versions/2026-12-07a/figure_table_plain_fit.tsv': 'a816a595a79ba89b', 'activities/pairs_kept_apart_or_merged.tsv': 'e93e0386d76a5de1'}
CURLY = '‘’“”„‟′″«»'
GRADE_WORD = {'paid for': 'Paid for', 'done': 'Done', 'proposed': 'Proposed', 'discussed': 'Discussed'}
SELECTION = 'the administration chose which files to post'
NO_SHARE = "nothing here is a share of USAID's work or budget"
SELF_ACT = re.compile(r"\bUSAID (?:itself )?(?:removed|took down|deleted|censored|shut down|banned|deplatformed|paid|funded)\b")
PUBLIC_BELIEF = re.compile(r"\b(?:the public|most people|people|Americans|voters|everyone)\b[^.!?]{0,40}?\b(?:think|thinks|believe|believes|know|knows|assume|assumes)\b", re.I)
FINAL_DOC = re.compile(r"\bfinal (?:memo|version|document|report|review|paper|guidance|draft|text)\b|\b(?:memo|document|report|review|paper|guidance) (?:is|was) final\b", re.I)
# capitalised runs the card may hold, as the drawing lane listed them (each an organisation, program, place, platform, title or card word)
ORG_OK = {"USAID", "International Society", "Fair Elections", "Democracy", "Facebook", "Instagram", "Kyrgyz Republic", "Media-K",
          "KAFA", "Wagner Group", "Libyan", "Information Memo", "Disinformation Across Bureaus", "Response", "DRG-KER II Program Review",
          "Information Integrity", "Resilience Activities", "Trusted Flagger Program", "Trusted Flagger", "Re", "Google Meeting Follow-up",
          "Google", "USAID STAFF", "NO COUNTRY NAMED", "GEORGIA", "KYRGYZ REPUBLIC", "LIBYA", "WHERE", "WHAT", "GRADE", "THE DOCUMENT'S WORDS",
          "IN ITS WORDS", "MORE", "THAN", "PAGES", "HUNDREDS", "POSTS", "TRUSTED", "FLAGGER", "USAID Files", "Paid", "Done", "Oct", "March",
          "May", "Georgia", "Libya", "ISFED", "Wagner"}
STOP = set("A An And As At By For From If In It Its Of On Or So Some The This That These Those To What When Where Which Who With Each "
           "USAID's".split())
t = lambda p: list(csv.DictReader(open(p, newline='', encoding='utf-8'), delimiter='\t'))


def find_analysis(start):
    d = os.path.abspath(start)
    while True:
        if os.path.isfile(os.path.join(d, 'TESTS.md')) and os.path.isdir(os.path.join(d, 'versions', '2026-12-07a')):
            return d
        if os.path.dirname(d) == d:
            return None
        d = os.path.dirname(d)


def straighten(s):
    s = s.translate(dict.fromkeys(map(ord, '​‌‍﻿­'), None))
    for a, b in (('‘', "'"), ('’', "'"), ('“', '"'), ('”', '"'), (' ', ' '), ("''", '"')):
        s = s.replace(a, b)
    return s


def fold(s):
    return re.sub(r'\s+', ' ', straighten(s)).strip().replace('"', "'")


def ws(s):
    return re.sub(r'\s+', ' ', s).strip()


class Repos:
    def __init__(self, A, D):
        for p, h in PINS.items():
            got = hashlib.sha256(open(os.path.join(A, p), 'rb').read()).hexdigest()[:16]
            if got != h:
                sys.exit(f'STOP: {p} has sha256 {got}, not {h}: not the tables this card was checked on')
        V = os.path.join(A, 'versions', '2026-12-07a')
        self.acts = {a['activity_id']: a for a in t(V + '/catalogue_activities.tsv')}
        self.rows = {r['row']: r for r in t(V + '/catalogue_rows.tsv')}
        self.titles = {}
        for r in self.rows.values():
            if r.get('document') and r.get('document_title'):
                self.titles.setdefault(r['document'], r['document_title'])
        self.pairs = [(r['id_1'], r['id_2']) for r in t(os.path.join(A, 'activities/pairs_kept_apart_or_merged.tsv')) if r['decision'] == 'keep']
        self.D = D
        self._p = {}

    def raw_pages(self, doc):
        if doc not in self._p:
            raw = open(os.path.join(self.D, 'text', f'{doc}.txt'), encoding='utf-8').read()
            ms = list(re.finditer(r'^===== page (\d+) \[([^\]]*)\] =====$', raw, re.M))
            out = {}
            for i, m in enumerate(ms):
                end = ms[i + 1].start() if i + 1 < len(ms) else len(raw)
                out.setdefault(int(m.group(1)), []).append(raw[m.end():end])
            self._p[doc] = {k: '\n'.join(v) for k, v in out.items()}
        return self._p[doc]

    def on_page(self, q, doc, page):
        tx = fold(self.raw_pages(doc).get(int(page), ''))
        return any(f in tx for f in {fold(q), fold(q[:1].swapcase() + q[1:])})


def expected_elements(spec):
    E = [('E001', 'title', spec['headline']), ('E002', 'column head', spec['left_head']), ('E003', 'column head', spec['mid_head']),
         ('E004', 'column head', spec['right_head'])]
    for i, r in enumerate(spec['rows'], 1):
        k = f'R{i}'
        E += [(k + '.place', 'row place', r['place']), (k + '.desc', 'row description', r['desc']), (k + '.grade', 'row grade', r['grade']),
              (k + '.words', 'row quotation', '"' + r['words'] + '"'), (k + '.cite', 'row citation', r['cite']),
              (k + '.mark', 'red mark', re.sub(r'\s+', ' ', re.sub(r'<br>', ' ', r['big'])).strip())]
    E.append(('E005', 'foot', spec['foot']))
    return E


def persons(R, docs):
    names = set()
    pat = [re.compile(r"[\w.\-]+@(?:usaid\.gov|state\.gov|google\.com|fb\.com)\s+([A-Z][a-z]+(?:[ \-][A-Z][a-zA-Z'\-]+)+)"),
           re.compile(r"([A-Z][a-z]+ [A-Z][a-zA-Z'\-]+) <[^>]*@"), re.compile(r"^(?:From|To|Cc):\s+([A-Z][a-z]+ [A-Z][a-zA-Z'\-]+)", re.M),
           re.compile(r"([A-Z][a-zA-Z'\-]+), ([A-Z][a-z]+) <")]
    for d in docs:
        raw = '\n'.join(R.raw_pages(d).values())
        for p in pat:
            for m in p.finditer(raw):
                nm = ' '.join(m.groups()) if len(m.groups()) > 1 else m.group(1)
                names.add(nm)
                if len(nm.split()[-1]) >= 4:
                    names.add(nm.split()[-1])
    return names


def names_problems(R, text, names):
    bad = []
    s = straighten(text)
    for nm in names:
        if nm not in ORG_OK and re.search(rf'(?<![\w-]){re.escape(nm)}(?![\w-])', s):
            bad.append(f"a person's name: {nm!r}")
    for m in re.finditer(r"(?:[A-Z][\w'/\-]*(?:[ \t]+|$)){2,}", s):
        run = [w.strip(".,;:'") for w in m.group().split()]
        run = [w for w in run if w and w not in STOP]
        phrase = ' '.join(run)
        if len(run) < 2 or phrase in ORG_OK or all(w in ORG_OK or w.upper() == w or w in STOP for w in run):
            continue
        if any(phrase in straighten(tt) for tt in R.titles.values()):
            continue
        if not any(phrase in k or k in phrase for k in ORG_OK if len(k.split()) >= 2) and not all(any(w in k.split() for k in ORG_OK) for w in run):
            bad.append(f'capitalised run not listed as an organisation, place or title: {phrase!r}')
    return bad


def check(S, R):
    F = collections.defaultdict(list)
    spec, els, claims = S['spec'], S['els'], S['claims']
    kind = {e['element']: e['kind'] for e in els}
    def fail(k, msg):
        F[kind.get(k, 'structure')].append(f'{k}: {msg}')
    exp = expected_elements(spec)
    got = [(e['element'], e['kind'], e['text']) for e in els]
    for x in exp:
        if x not in got:
            fail(x[0], 'the string of the specification is not in elements.tsv as drawn')
    for x in got:
        if x not in exp:
            fail(x[0], 'elements.tsv holds a string that is not the specification\'s')
    if [x[0] for x in got] != [x[0] for x in exp]:
        F['structure'].append('elements.tsv is not in the order of the card')
    E = {e['element']: e['text'] for e in els}
    # rows
    aids = []
    for i, r in enumerate(spec['rows'], 1):
        k = f'R{i}'
        a = R.acts.get(r['aid'])
        aids.append(r['aid'])
        if not a or a['T1_fit'] != 'plain' or a['T1_grade'] not in GRADE_WORD:
            fail(k + '.grade', f'activity {r["aid"]} is not a plain fit with a grade under the platforms test'); continue
        if E.get(k + '.grade') != GRADE_WORD[a['T1_grade']] or r['grade'] != GRADE_WORD[a['T1_grade']]:
            fail(k + '.grade', f'grade word is not the legend word of the catalogue\'s T1 grade ({a["T1_grade"]})')
        row = R.rows.get(r['row'])
        if not row or row['activity_id'] != r['aid'] or row['document'] != r['doc'] or str(row['page']) != str(r['page']):
            fail(k + '.words', f'catalogue row {r["row"]} is not {r["aid"]} {r["doc"]} p. {r["page"]}')
        w = E.get(k + '.words', '')[1:-1]
        if not R.on_page(w, r['doc'], r['page']):
            fail(k + '.words', f'the words are not on text/{r["doc"]}.txt p. {r["page"]}: {w[:50]!r}')
        if '"' in w:
            fail(k + '.words', 'a double mark inside the words')
        if E.get(k + '.cite') != f'{straighten(R.titles[r["doc"]])}, p. {r["page"]}':
            fail(k + '.cite', 'the citation is not the catalogue\'s title and page')
        mark = E.get(k + '.mark', '')
        if mark.lower() not in w.lower() or mark.lower() != ws(' '.join(r['mark_words'])).lower():
            fail(k + '.mark', 'the red mark is not inside the row\'s words or is not its marked words')
        if len(re.findall(r'\d+', mark)) > 1:
            fail(k + '.mark', 'more than one number in the red mark')
        countries = [c.strip().upper() for c in a['countries'].split(';') if c.strip()]
        pl = E.get(k + '.place', '')
        if (countries and pl not in countries) or (not countries and pl not in ('NO COUNTRY NAMED', 'USAID STAFF, 2024')):
            fail(k + '.place', f'place {pl!r} is not the activity\'s country {countries}')
        for n in re.findall(r'\d+', E.get(k + '.desc', '')):
            if n not in a['label']:
                fail(k + '.desc', f'number {n} in the description is not in the catalogue label')
        # claims.tsv carries the row as drawn
        mine = [c for c in claims if c['claim'].startswith('W1/card row:') and c['activity_id'] == r['aid'] and c['row'] in (r['row'], '')]
        vals = {c['value_or_quotation'] for c in mine}
        for want in (f'"{w}"', f'grade word: {E.get(k + ".grade")}', f'red mark: {mark}', f'cite: {E.get(k + ".cite")}'):
            if want not in vals:
                fail(k + '.words', f'claims.tsv lacks the line {want[:60]!r}')
        for c in mine:
            if c['row'] == r['row'] and (c['document'], c['page']) != (r['doc'], str(r['page'])):
                fail(k + '.words', f'claims.tsv line {c["value_or_quotation"][:40]!r} names another document or page')
    for x, y in R.pairs:
        if x in aids and y in aids:
            F['structure'].append(f'kept-apart pair on one card: {x}, {y}')
    # headline: quotations on their page; numbers outside quotations printed on the page their claims line names
    h = E.get('E001', '')
    hl = [c for c in claims if c['claim'].startswith('W1/card headline')]
    for q in re.findall(r'"([^"]*)"', h):
        cs = [c for c in hl if c['value_or_quotation'] == f'"{q}"']
        if not cs or not R.on_page(q, cs[0]['document'], cs[0]['page']):
            fail('E001', f'quotation not on the page its claims line names: {q[:50]!r}')
        elif cs[0]['row'] and (R.rows[cs[0]['row']]['document'], R.rows[cs[0]['row']]['page']) != (cs[0]['document'], cs[0]['page']):
            fail('E001', 'the quotation\'s row is not its document and page')
    outside = re.sub(r'"[^"]*"', '""', h)
    for n in re.findall(r'\d+', outside):
        ok = False
        for c in hl:
            m = re.search(r'\[source prints: ([^;\]]+); page\]', c['value_or_quotation'])
            if m and n in m.group(1) and c['value_or_quotation'].split(' [')[0] in outside and R.on_page(m.group(1), c['document'], c['page']):
                ok = True
        if not ok:
            fail('E001', f'number {n} outside the quotation is not printed on the page its claims line names')
    # foot and wording
    foot = E.get('E005', '')
    if SELECTION.lower() not in foot.lower() or NO_SHARE not in foot:
        fail('E005', 'the foot lacks the selection sentence')
    docs = {r['doc'] for r in spec['rows']} | {c['document'] for c in claims if c['document']}
    names = persons(R, docs)
    for k, tx in E.items():
        if any(ch in tx for ch in CURLY):
            fail(k, 'a curly mark')
        own = re.sub(r'"[^"]*"', '""', tx)
        if SELF_ACT.search(own):
            fail(k, 'a removal or funding said of USAID itself')
        if PUBLIC_BELIEF.search(own):
            fail(k, 'a sentence on what the public believes')
        if FINAL_DOC.search(tx):
            fail(k, 'a document called final')
        for p in names_problems(R, tx, names):
            fail(k, p)
    try:
        from PIL import Image
        with Image.open(os.path.join(HERE, 'quote_card_facebook.png')) as im:
            if im.size != (3000, 3000):
                F['structure'].append(f'quote_card_facebook.png is {im.size}')
    except ImportError:
        F['structure'].append('Pillow is not installed: the picture size was not checked')
    return F


def report(S, F):
    kinds = collections.Counter(e['kind'] for e in S['els'])
    lines = []
    for kd in sorted(kinds):
        f = F.get(kd, [])
        lines.append(f'{kd}: {kinds[kd]} elements, {len(f)} failures' + ''.join('\n  FAIL ' + x for x in f))
    f = F.get('structure', [])
    lines.append(f'(structure of the whole card): {len(f)} failures' + ''.join('\n  FAIL ' + x for x in f))
    return lines, sum(len(v) for v in F.values())


def main():
    ap = argparse.ArgumentParser(description='check every element of the quotation card against the two repositories')
    ap.add_argument('--analysis')
    ap.add_argument('--data', required=True)
    ap.add_argument('--control', action='store_true')
    a = ap.parse_args()
    A = a.analysis or find_analysis(HERE)
    if not A:
        sys.exit('STOP: the analysis repository was not found above this file; give --analysis')
    R = Repos(A, a.data)
    S = dict(spec=json.load(open(os.path.join(HERE, 'build', 'inputs', 'card_spec.json'), encoding='utf-8')),
             els=t(os.path.join(HERE, 'build', 'elements.tsv')), claims=t(os.path.join(HERE, 'build', 'claims.tsv')))
    F = check(S, R)
    lines, nf = report(S, F)
    print('\n'.join(lines))
    n = len(S['els'])
    if not a.control:
        print(f'CHECK PASS {n} elements' if nf == 0 else f'CHECK FAIL: {nf} failures in {n} elements')
        sys.exit(0 if nf == 0 else 1)
    base = {x for v in F.values() for x in v}
    ok = 0
    for what, i, old, new in (('one number changed', 3, '23 posts', '24 posts'), ('one word changed', 1, 'Facebook credited', 'Facebook praised')):
        T = copy.deepcopy(S)
        r = T['spec']['rows'][i - 1]
        hit = int(old in r['words'])
        r['words'] = r['words'].replace(old, new, 1)
        r['mark_words'] = [m.replace(old.lower(), new.lower()) for m in r['mark_words']]
        r['big'] = r['big'].replace(old.split()[0], new.split()[0])
        for e in T['els']:
            if e['element'].startswith(f'R{i}.'):
                e['text'] = e['text'].replace(old, new).replace(old.upper(), new.upper())
        for c in T['claims']:
            c['value_or_quotation'] = c['value_or_quotation'].replace(old, new).replace(old.upper(), new.upper())
        got = [x for v in check(T, R).values() for x in v if x not in base and x.startswith(f'R{i}.')]
        ok += bool(hit and got)
        print(f'control: {what} (row {i}: "{old}" -> "{new}"): ' + (f'REPORTED: {got[0]}' if hit and got else 'NOT REPORTED' if hit else 'NOT APPLIED'))
    print(f'CONTROL PASS: {ok} of 2 changes reported' if ok == 2 else f'CONTROL FAIL: {ok} of 2 changes reported')
    sys.exit(0 if ok == 2 and nf == 0 else 1)


if __name__ == '__main__':
    main()
