"""check_figure.py: checks every element of the card against its claims, the checked passages and the pages. Python only.

  python3 -I -B check_figure.py --data DATA [--control]

DATA is the data repository (DATA/usaid_files.sqlite, opened read-only: tables documents and pages). Reads elements.tsv, claims.tsv
and data/ beside this file. One line per rule; the run ends "CHECK PASS <n> elements" or "CHECK FAIL". The rules:
  V   every claim an element cites is in claims.tsv; every element cites one
  Q1  every quotation stands word for word inside the quotation of the checked passage it names (data/rows.tsv), after folding
      (typographic quotation marks and dashes made plain, white space collapsed), on that passage's file and page
  Q2  and on that page (DATA table pages: every source of the page, text layer or OCR)
  Q3  a quotation has at most 25 words
  Q4  every run in quotation marks in any element lies inside a quotation claim that element cites
  W   the quotations of each passage drawn, in page order, give the passage whole; where data/drawn_in_part.tsv has a line for a
      passage, whole but for the words that line names, never more: the caravans item is drawn whole, in the list and in the draft
  INF the e-mail of March 20, 2021 stands with its own limits in type: "I have an informal inquiry for FB." and "I'm curious (again this is
      not a formal question from the U.S. Government) if FB has policies governing groups like these.", each whole
  CAU USAID's own caution stands on the card: at least one line of the notes of Sept. 7, 2023 (M-2209 or M-2211) and the GC guidance of
      April 9, 2024 ("Per GC guidance, this meeting should not discuss specific Meta content or posts.")
  K   whose words: every quotation's whose_words is the column whose of its passage
  X   the card's own words (every element but quotations) never say that USAID asked Meta to remove anything, that Meta or Facebook
      removed anything, that the list was sent, or that the meeting planned for September took place
  VERA "Vera" carries no surname anywhere on the card
  FOOT no element rests on a file and page of the three rows at the foot of the lead (publication-232 p. 2, publication-233 p. 1,
      publication-141 pp. 1 to 3), and no such row is in data/rows.tsv
  LET the letters are printed as the pages print them: the card's own words gloss none of DGO, MO, LAC, DAA, B/IOs; GC only in the one line
      that cites the page of the same file that spells it out (card words "gloss", p. 6)
  ORG no organization is named in the card's own words: every capitalised word in them is a word of the lexicon below
  NUM no number in the card's own words but the days of the date lines, the years 2021 to 2024 and page numbers ("p. 6")
  PR  no pronoun for a person outside quotation marks
  U   no row id (M-0000) and no folder name (words joined by an underscore) is drawn
  T   every file title drawn is the title on usaid.gov, whole
  S   each line's source line names the file of every quotation in that line and a page span that holds the quotation's page,
      the name's page and the title's page
  D   every date's line stands on its page; the day it prints (in words, or as month/day/year) is the day drawn; a date element draws its
      claim's date; the dated lines run in order of their days; a box without a day is the card's own words ("No date", "2023")
  N   a name and a role stand on the page the claim gives (the role on its role page); the element draws them as the claim gives them
  KW  every line in the card's own words cites a card-words claim whose value is the line as drawn and is the line's drawn words in
      data/card_words.tsv
  RED one red element on the card: the caravans item of the undated list (cards.json "red", on one row only)
  STRUCK no element and no line of data/cards.json draws the heading "DRAFT PREDECISIONAL": the 2023 file's text carries it, but every one of
      its 15 pages prints it struck through, and a struck word is not drawn; the card calls the file a draft on its reviewers' comments
      ("Commented [1]:" on p. 1)
--control plants faults in memory, one at a time; each must be reported by its own rule; it ends "CONTROL PASS: n of n changes reported".
"""
import argparse
import copy
import csv
import json
import re
import sqlite3
import sys
from pathlib import Path

csv.field_size_limit(10**9)
HERE = Path(__file__).resolve().parent
PRON = r'\b(he|she|him|her|his|hers|himself|herself)\b'
MONTHS = 'January February March April May June July August September October November December'.split()
RULES = ('V', 'Q1', 'Q2', 'Q3', 'Q4', 'W', 'INF', 'CAU', 'K', 'X', 'VERA', 'FOOT', 'LET', 'ORG', 'NUM', 'PR', 'U', 'T', 'S', 'D', 'N', 'KW', 'RED', 'STRUCK')
STRUCK_WORDS = re.compile(r'PREDECISIONAL', re.I)          # printed struck through on every page of publication-247: never drawn
INF_TEXT = ['I have an informal inquiry for FB.',
            "I'm curious (again this is not a formal question from the U.S. Government) if FB has policies governing groups like these."]
CARAVANS = 'Engagement around mitigating the use of Meta products in the formation of mass migrant movements (Caravans) and cross-national migrant movements.'
GC_TEXT = 'Per GC guidance, this meeting should not discuss specific Meta content or posts.'
X_PAT = re.compile(r"asked (Meta|Facebook|FB) to (remove|take|cancel|delete)|to remove the|(Meta|Facebook|FB) (removed|took down|deleted|cancel+ed)|"
                   r"\bremoved\b|took down|taken down|was sent|were sent|sent (it )?to Meta|went to Meta|reached Meta|took place|was held|met with", re.I)
NOT_YET = {('publication-232', '2'), ('publication-233', '1'), ('publication-141', '1'), ('publication-141', '2'), ('publication-141', '3')}
GLOSS = re.compile(r"Democracy and Governance|Mission Office|Deputy Assistant Administrator|Latin America|International Organi|Bureau for|"
                   r"DGO \(|MO \(|DAA \(|LAC \(|B/IOs \(|\bGC \(|General Counsel|lawyer", re.I)
LEXICON = set('''The USAID USAID's USAID/Guatemala Files Meta Meta's Each A No Source March Sept April Notes GC LAC/ LAC DAA Grey Green
Guatemala GUATEMALA Anupama Rajaraman Mission Director Vera Mileydi Guilarte Facebook Migrant General Counsel It MIGRANTS META USAID/GUATEMALA
AND TO THE FILES pp p'''.split())
OWN_KINDS = ('cardwords', 'kicker', 'headline', 'key', 'foot', 'mast', 'undate')


def tsv(p):
    with open(p, newline='', encoding='utf-8') as f:
        return list(csv.DictReader(f, delimiter='\t'))


def fold(t):
    for a, b in (('‘', "'"), ('’', "'"), ('“', '"'), ('”', '"'), ('–', '-'), ('—', '-'), ('​', ''), ('\xa0', ' '), ('﻿', '')):
        t = t.replace(a, b)
    return re.sub(r'\s+', ' ', t).strip()


def nosp(t):
    return re.sub(r'\s+', '', fold(t))


def day(t):
    n = re.fullmatch(r'\s*(\d{1,2})/(\d{1,2})/(\d{2})\s*', t or '')
    if n:
        return (2000 + int(n[3]), int(n[1]), int(n[2]))
    m = re.search(r'\b([A-Za-z]{3})[A-Za-z]*\.? (\d{1,2}),? (\d{4})', t)
    mm = [i for i, n in enumerate(MONTHS, 1) if m and n.lower().startswith(m[1].lower())]
    return (int(m[3]), mm[0], int(m[2])) if mm else None


def pages_of(t):
    """the pages a source span names: "5-7" -> {5, 6, 7}; "2" -> {2}"""
    m = re.fullmatch(r'(\d+)-(\d+)', t.strip())
    return set(range(int(m[1]), int(m[2]) + 1)) if m else {int(x) for x in re.findall(r'\d+', t)}


def unquoted(t):
    return re.sub(r'"[^"]*"', ' ', t)


class State:
    def __init__(self, data):
        self.el = tsv(HERE / 'elements.tsv')
        self.cl = {c['id']: c for c in tsv(HERE / 'claims.tsv')}
        self.rows = {r['uid']: r for r in tsv(HERE / 'data' / 'rows.tsv')}
        self.q = {r['qid']: r for r in tsv(HERE / 'data' / 'quotes.tsv')}
        self.d = {r['did']: r for r in tsv(HERE / 'data' / 'dates.tsv')}
        self.p = {r['pid']: r for r in tsv(HERE / 'data' / 'people.tsv')}
        self.k = {r['kid']: r for r in tsv(HERE / 'data' / 'card_words.tsv')}
        self.part = {r['passage']: r for r in tsv(HERE / 'data' / 'drawn_in_part.tsv')}
        self.spec = json.loads((HERE / 'data' / 'cards.json').read_text(encoding='utf-8'))
        con = sqlite3.connect((Path(data) / 'usaid_files.sqlite').resolve().as_uri() + '?mode=ro', uri=True)
        self.titles = dict(con.execute('select id, title_on_usaid_gov from documents'))
        self.pages = {}
        for doc, pg, txt in con.execute('select doc_id, page, text from pages'):
            self.pages[(doc, str(pg))] = self.pages.get((doc, str(pg)), '') + '\n' + txt
        con.close()


def check(s):
    bad = {r: [] for r in RULES}
    cl, E = s.cl, s.el
    # V
    for e in E:
        ids = e['claims'].split()
        if not ids:
            bad['V'].append(f"{e['element']}: cites no claim")
        for c in ids:
            if c not in cl:
                bad['V'].append(f"{e['element']}: cites {c}, not in claims.tsv")
    quotes = [e for e in E if e['kind'] == 'quote']
    for e in quotes:
        qc = [cl[c] for c in e['claims'].split() if c in cl and cl[c]['kind'] == 'quote']
        if not qc:
            bad['Q1'].append(f"{e['element']}: a quotation that cites no quotation claim")
            continue
        c = qc[0]
        r = s.rows.get(c['passage'])
        v = fold(c['value'])
        if fold(e['text']) != '"' + v + '"':
            bad['Q1'].append(f"{e['element']}: drawn text is not its claim's words")
        if r is None or v not in fold(r['quote']) or r['doc_id'] != c['document'] or str(r['page']) != str(c['page']):
            bad['Q1'].append(f"{e['element']}: not inside passage {c['passage']} on {c['document']} p. {c['page']}")
        if nosp(c['value']) not in nosp(s.pages.get((c['document'], str(c['page'])), '')):
            bad['Q2'].append(f"{e['element']}: not on {c['document']} p. {c['page']}")
        if len(c['value'].split()) > 25:
            bad['Q3'].append(f"{e['element']}: {len(c['value'].split())} words")
        if r is not None and e['whose_words'] != r['whose']:
            bad['K'].append(f"{e['element']}: whose_words {e['whose_words']!r}, the passage's {r['whose']!r}")
    # Q4
    for e in E:
        qv = [fold(cl[c]['value']) for c in e['claims'].split() if c in cl and cl[c]['kind'] == 'quote']
        for run in re.findall(r'"([^"]+)"', fold(e['text'])):
            if not any(run in v for v in qv):
                bad['Q4'].append(f"{e['element']}: quoted run in no quotation claim it cites: {run[:60]!r}")
    # W: each passage whole, in page order, but for the words data/drawn_in_part.tsv names
    by = {}
    for e in quotes:
        for c in e['claims'].split():
            if c in cl and cl[c]['kind'] == 'quote':
                by.setdefault(cl[c]['passage'], []).append(cl[c]['value'])
    for u, vs in by.items():
        whole = fold(s.rows[u]['quote']) if u in s.rows else ''
        pcs = vs + [x for x in s.part.get(u, {}).get('left_out', '').split(' || ') if x]
        pcs = sorted(pcs, key=lambda x: whole.find(fold(x)))
        at, ok = 0, True
        for x in pcs:
            i = whole.find(fold(x), at)
            if i < 0 or whole[at:i].strip():
                ok = False
                break
            at = i + len(fold(x))
        if not ok or whole[at:].strip():
            bad['W'].append(f'passage {u}: the quotations drawn (with the words left out in the open) do not give it whole, in page order')
    for u in s.rows:
        if u not in by:
            bad['W'].append(f'passage {u}: in data/rows.tsv but not drawn')
    # INF, CAU
    for x in INF_TEXT:
        if not any(fold(e['text']) == '"' + fold(x) + '"' for e in quotes):
            bad['INF'].append(f'the e-mail\'s own limit not drawn whole: {x[:50]!r}')
    cau_d = [e for e in quotes for c in e['claims'].split() if c in cl and cl[c].get('passage') in ('M-2209', 'M-2211')]
    if not cau_d:
        bad['CAU'].append('no line of the notes of Sept. 7, 2023 on the card')
    if not any(fold(e['text']) == '"' + fold(GC_TEXT) + '"' for e in quotes):
        bad['CAU'].append('the GC guidance of April 9, 2024 not on the card')
    car = [e for e in quotes if 'Caravans' in e['text']]
    if len(car) < 2 or any(fold(e['text']) != '"' + fold(CARAVANS) + '"' for e in car):
        bad['W'].append('the caravans item is not drawn whole twice (the list and the draft)')
    # VERA, FOOT, LET
    for e in E:
        if re.search(r"\bVera\s+(?!plans\b)[A-Z][a-z]", e['text']):
            bad['VERA'].append(f"{e['element']}: a surname after Vera: {e['text'][:60]!r}")
        for c in e['claims'].split():
            c_ = cl.get(c, {})
            if (c_.get('document'), str(c_.get('page'))) in NOT_YET:
                bad['FOOT'].append(f"{e['element']}: rests on {c_['document']} p. {c_['page']}, a row of the lead's foot")
    for p_ in s.p.values():
        if p_['pid'] == 'vera' and (p_['surname'] or p_['name'] != 'Vera'):
            bad['VERA'].append('people.tsv gives Vera a surname')
    for u, r in s.rows.items():
        if (r['doc_id'], str(r['page'])) in NOT_YET:
            bad['FOOT'].append(f'{u}: a row of the lead\'s foot in data/rows.tsv')
    own = [e for e in E if e['kind'] in OWN_KINDS]
    for e in own:
        t = unquoted(e['text'])
        if X_PAT.search(t):
            bad['X'].append(f"{e['element']}: {X_PAT.search(t).group(0)!r} in the card's own words")
        g = GLOSS.search(t)
        if g and not (e['kind'] == 'cardwords' and 'K:gloss' in e['claims'].split() and g.group(0) == 'General Counsel') and not (e['kind'] == 'headline' and g.group(0) == 'General Counsel'):
            bad['LET'].append(f"{e['element']}: {g.group(0)!r}: a gloss the page does not print")
        for w in re.findall(r"\b[A-Z][\w'-]*", t):
            if w not in LEXICON and w not in s.titles.values():
                bad['ORG'].append(f"{e['element']}: {w!r} is no word of the lexicon (an organization named?)")
        tt = re.sub(r'\b(?:Jan|Feb|March|April|May|June|July|Aug|Sept|Oct|Nov|Dec)[a-z]*\.? \d{1,2}, 20(21|23|24)\b', ' ', t)
        tt = re.sub(r'\b20(21|22|23|24)\b|\bpp?\. \d+\b', ' ', tt)
        if re.search(r'\d', tt):
            bad['NUM'].append(f"{e['element']}: a number in the card's own words: {tt.strip()[:60]!r}")
    for e in E:
        if e['kind'] != 'quote' and re.search(PRON, unquoted(e['text']), re.I):
            bad['PR'].append(f"{e['element']}: a pronoun outside quotation marks")
        if re.search(r'\b[MQPG]-\d{3,4}\b|\w+_\w+', e['text']):
            bad['U'].append(f"{e['element']}: a row id or folder name drawn")
    # T, S: the rows of the card are runs of elements from a date to a source line
    rows, cur = [], None
    for e in E:
        if e['kind'] in ('date', 'undate'):
            cur = [e]
            rows.append(cur)
        elif cur is not None:
            cur.append(e)
            if e['kind'] == 'source':
                cur = None
    for e in E:
        if e['kind'] == 'source':
            for c in e['claims'].split():
                if c.startswith('T:') and c in cl and cl[c]['value'] != s.titles.get(cl[c]['document']):
                    bad['T'].append(f"{e['element']}: {cl[c]['value']!r} is not the posted title")
                if c.startswith('T:') and c in cl and cl[c]['value'] not in e['text']:
                    bad['T'].append(f"{e['element']}: the title is not drawn whole")
    for r in rows:
        src = [e for e in r if e['kind'] == 'source']
        if not src:
            bad['S'].append(f"{r[0]['element']}: a dated line without a source line")
            continue
        m = re.fullmatch(r'(.+), pp?\. ([\d-]+(?: and \d+)?)', src[0]['text'])
        span = pages_of(m[2]) if m else set()
        need = set()
        for e in r:
            for c in e['claims'].split():
                c_ = cl.get(c, {})
                if c_.get('kind') in ('quote', 'name') and c_.get('page'):
                    need.add((c_['document'], int(c_['page'])))
                if c_.get('kind') == 'role' and c_.get('page'):
                    need.add((c_['document'], int(c_['page'])))
        docs = {d for d, _ in need}
        if not m or len(docs) != 1 or s.titles.get(next(iter(docs))) != m[1] or not {p for _, p in need} <= span:
            bad['S'].append(f"{src[0]['element']}: {src[0]['text']!r} does not name the file and pages of its line ({sorted(need)})")
    # D
    last = None
    for e in E:
        if e['kind'] != 'date':
            continue
        for c in e['claims'].split():
            c_ = cl.get(c)
            if not c_ or c_['kind'] not in ('date', 'date_numeric'):
                continue
            if e['text'] != c_['value']:
                bad['D'].append(f"{e['element']}: draws {e['text']!r}, the claim {c_['value']!r}")
            if nosp(c_['where']) not in nosp(s.pages.get((c_['document'], str(c_['page'])), '')) or fold(c_['printed_as']) not in fold(c_['where']):
                bad['D'].append(f"{e['element']}: date line not on {c_['document']} p. {c_['page']}")
            if day(c_['printed_as']) != day(c_['value']) or day(e['text']) != day(c_['value']):
                bad['D'].append(f"{e['element']}: the page prints {c_['printed_as']!r}, drawn {e['text']!r}")
            if last and day(e['text']) and day(e['text']) < last:
                bad['D'].append(f"{e['element']}: out of order")
            last = day(e['text']) or last
    # N
    for e in E:
        for c in e['claims'].split():
            c_ = cl.get(c)
            if not c_:
                continue
            if c_['kind'] == 'name':
                if nosp(c_['printed_as']) not in nosp(s.pages.get((c_['document'], str(c_['page'])), '')):
                    bad['N'].append(f"{e['element']}: {c_['printed_as']!r} not on {c_['document']} p. {c_['page']}")
                if e['kind'] == 'name' and e['text'].rstrip(',') != c_['value']:
                    bad['N'].append(f"{e['element']}: draws {e['text']!r}, the name {c_['value']!r}")
            if c_['kind'] == 'role':
                if nosp(c_['printed_as']) not in nosp(s.pages.get((c_['document'], str(c_['page'])), '')) or c_['value'] != c_['printed_as']:
                    bad['N'].append(f"{e['element']}: role {c_['value']!r} not as printed on {c_['document']} p. {c_['page']}")
                if e['kind'] == 'role' and e['text'] != c_['value']:
                    bad['N'].append(f"{e['element']}: draws {e['text']!r}, the role {c_['value']!r}")
    # KW: the card-words line as drawn (its elements in order, names and roles included) is the line's drawn words
    lines = {}
    for e in E:
        ks = [c for c in e['claims'].split() if c.startswith('K:')]
        if e['kind'] in ('cardwords', 'kicker', 'headline', 'key', 'undate') and not ks:
            bad['KW'].append(f"{e['element']}: a line of the card's own words without a card-words claim")
        for c in ks:
            if c in cl:
                if cl[c]['value'] != s.k.get(c[2:], {}).get('drawn'):
                    bad['KW'].append(f"{c}: claim value is not the line's drawn words in data/card_words.tsv")
                lines.setdefault(c, set())
    seq = []
    for e in E:
        seq.append(e)
    for c in lines:
        # the elements of the line: the run of name, role and card-words elements around the elements that cite c
        idx = [i for i, e in enumerate(seq) if c in e['claims'].split()]
        a, b = idx[0], idx[-1]
        while a > 0 and seq[a - 1]['kind'] in ('name', 'role'):
            a -= 1
        while b + 1 < len(seq) and seq[b + 1]['kind'] in ('name', 'role'):
            b += 1
        drawn = ''
        for e in seq[a:b + 1]:
            drawn += (' ' if e['kind'] == 'role' else '') + e['text']
        if c in cl and drawn != cl[c]['value']:
            bad['KW'].append(f"{c}: the line as drawn {drawn[:70]!r} is not its claim {cl[c]['value'][:70]!r}")
    # RED
    reds = [r for r in s.spec['rows'] if r.get('red')]
    if len(reds) != 1 or reds[0]['red'] != 'car' or reds[0].get('undated') != 'undated' or s.q.get('car', {}).get('uid') != 'M-0540':
        bad['RED'].append(f'red on {[(r.get("did") or r.get("undated"), r.get("red")) for r in reds]}: one red element, the caravans item of the list, is the rule')
    for e in E:
        if STRUCK_WORDS.search(e['text']):
            bad['STRUCK'].append(f"{e['element']}: draws the heading the pages print struck through")
    if STRUCK_WORDS.search(json.dumps(s.spec, ensure_ascii=False)):
        bad['STRUCK'].append('data/cards.json: a line holds the heading the pages print struck through')
    return bad


def plants(s0):
    P = []

    def el(s, kind, has=''):
        return next(e for e in s.el if e['kind'] == kind and has in e['text'])

    def qclaim(s, qid):
        return s.cl['Q:' + qid]

    def p_word(s):          # a changed word in a quotation (element and claim alike)
        e = el(s, 'quote', 'cross the line'); e['text'] = e['text'].replace('directive', 'decision')
        c = qclaim(s, 'dir'); c['value'] = c['value'].replace('directive', 'decision')
    P.append(('Q1', 'a changed word in a quotation', p_word))

    def p_date(s):
        el(s, 'date', 'March 20').__setitem__('text', 'March 21, 2021')
    P.append(('D', 'a wrong date', p_date))

    def p_date_num(s):
        s.cl['D:d0907']['value'] = 'Sept. 9, 2023'; el(s, 'date', 'Sept. 7').__setitem__('text', 'Sept. 9, 2023')
    P.append(('D', 'a wrong date where the page prints it in figures', p_date_num))

    def p_page(s):
        qclaim(s, 'gc')['page'] = '2'
    P.append(('Q1', 'a wrong page for a quotation', p_page))

    def p_page_src(s):
        el(s, 'source', 'USAID Meta engagement, pp. 13-14').__setitem__('text', 'USAID Meta engagement, p. 12')
    P.append(('S', 'a wrong page on a source line', p_page_src))

    def p_remove(s):
        e = el(s, 'cardwords', 'in an e-mail to an fb.com address')
        e['text'] = e['text'].replace('on two Facebook groups it links', 'USAID asked Meta to remove two Facebook groups')
    P.append(('X', '"USAID asked Meta to remove" in the card\'s own words', p_remove))

    def p_removed(s):
        e = el(s, 'cardwords', 'no answer from Facebook'); e['text'] = 'Facebook removed both groups.'
    P.append(('X', '"Facebook removed" in the card\'s own words', p_removed))

    def p_sent(s):
        e = el(s, 'cardwords', 'no page in the files shows it sent'); e['text'] = 'It was sent to Meta.'
    P.append(('X', 'the list said to be sent', p_sent))

    def p_held(s):
        e = el(s, 'cardwords', 'Notes of a group meeting'); e['text'] = 'Notes of a group meeting, after the meeting with Meta took place:'
    P.append(('X', 'the planned meeting said to have taken place', p_held))

    def p_cut(s):          # the caravans item cut short
        e = el(s, 'quote', 'Caravans'); c = s.cl['Q:car']
        cut = 'Engagement around mitigating the use of Meta products in the formation of mass migrant movements (Caravans)'
        e['text'] = '"' + cut + '"'; c['value'] = cut
    P.append(('W', 'the caravans item cut short', p_cut))

    def p_inf(s):          # the e-mail's line without "informal"
        s.el = [e for e in s.el if 'informal inquiry' not in e['text']]
    P.append(('INF', 'the e-mail\'s line "an informal inquiry" taken off', p_inf))

    def p_formal(s):
        e = el(s, 'quote', "I'm curious"); c = qclaim(s, 'cur')
        x = "I'm curious if FB has policies governing groups like these."
        e['text'] = '"' + x + '"'; c['value'] = x
    P.append(('INF', 'the e-mail\'s question without "(again this is not a formal question ...)"', p_formal))

    def p_vera(s):
        e = el(s, 'name', 'Vera'); e['text'] = 'Vera Zakem'
    P.append(('VERA', 'a surname added to "Vera"', p_vera))

    def p_caution(s):          # a card without a line of the caution
        s.el = [e for e in s.el if not any(c in e['claims'].split() for c in ('Q:caut', 'Q:dir', 'Q:gc'))]
    P.append(('CAU', 'a card without a line of the caution', p_caution))

    def p_gc(s):
        s.el = [e for e in s.el if 'Q:gc' not in e['claims'].split()]
    P.append(('CAU', 'the GC guidance taken off', p_gc))

    def p_foot(s):          # a row of the lead's foot drawn
        s.cl['Q:foot'] = dict(id='Q:foot', kind='quote', value='a warning to a group', passage='M-9999', document='publication-232', page='2', where='', printed_as='', basis='')
        s.el.append(dict(element='c1.quote99', card='1', kind='quote', text='"a warning to a group"', claims='Q:foot', waiting='', whose_words='usaid_email'))
    P.append(('FOOT', 'a row of the lead\'s foot drawn', p_foot))

    def p_gloss(s):
        e = el(s, 'cardwords', 'A USAID briefer'); e['text'] = e['text'].replace('LAC/ DAA ', 'LAC/ DAA (Deputy Assistant Administrator) ')
    P.append(('LET', 'a gloss of letters the page does not gloss', p_gloss))

    def p_org(s):
        e = el(s, 'cardwords', 'no page in the files'); e['text'] = e['text'].replace('shows it sent.', 'shows it sent; Internews drafted it.')
    P.append(('ORG', 'an organization named', p_org))

    def p_pron(s):
        e = el(s, 'cardwords', 'with Meta:'); e['text'] = e['text'].replace('with Meta:', 'with Meta, her meeting:')
    P.append(('PR', 'a pronoun for a person', p_pron))

    def p_num(s):
        e = el(s, 'cardwords', 'no page in the files'); e['text'] = e['text'].replace('no writer', 'no writer, 12 items')
    P.append(('NUM', 'a count in the card\'s own words', p_num))

    def p_uid(s):
        e = el(s, 'source', 'Asks for Meta'); e['text'] = e['text'] + ' (M-0540)'
    P.append(('U', 'a row id drawn', p_uid))

    def p_title(s):
        s.cl['T:publication-093']['value'] = 'Asks for Meta from USAID Guatemala'
    P.append(('T', 'a title changed', p_title))

    def p_role(s):
        el(s, 'role', 'Mission Director').__setitem__('text', 'Mission Director of USAID')
    P.append(('N', 'a title not as its page prints it', p_role))

    def p_q4(s):
        e = el(s, 'cardwords', 'no answer from Facebook'); e['text'] = e['text'] + ' "the groups were taken down"'
    P.append(('Q4', 'a quoted run in no quotation', p_q4))

    def p_v(s):
        e = el(s, 'mast'); e['claims'] = 'F:nowhere'
    P.append(('V', 'an element citing a claim that does not exist', p_v))

    def p_red(s):
        next(r for r in s.spec['rows'] if r.get('did') == 'd0409')['red'] = 'gc'
    P.append(('RED', 'a second red element', p_red))

    def p_long(s):
        e = el(s, 'quote', 'Can a process'); c = qclaim(s, 'coy')
        t = c['value'] + ' Anything that makes it harder for coyote type scammers would be helpful.'
        c['value'] = t; e['text'] = '"' + t + '"'
    P.append(('Q3', 'a quotation over 25 words', p_long))

    def p_whose(s):
        el(s, 'quote', 'Per GC guidance')['whose_words'] = 'meta_email'
    P.append(('K', 'whose words wrong', p_whose))

    def p_kw(s):
        e = el(s, 'cardwords', 'Notes of a group meeting'); e['text'] = e['text'].replace('Notes of', 'Minutes of')
    P.append(('KW', 'a line of the card\'s own words not its card-words row', p_kw))

    def p_order(s):
        a = el(s, 'date', 'April 9'); a['text'] = 'April 9, 2023'; s.cl['D:d0409']['value'] = 'April 9, 2023'; s.cl['D:d0409']['printed_as'] = 'April 9, 2023'
    P.append(('D', 'a date out of order', p_order))

    def p_qpage(s):
        c = qclaim(s, 'inf'); c['document'] = 'publication-093'
        s.rows['M-2530'] = dict(s.rows['M-2530'], doc_id='publication-093')
    P.append(('Q2', 'a quotation set on a page that does not print it', p_qpage))

    def p_struck(s):          # the line as first drawn: the struck heading drawn as a heading the pages print
        e = el(s, 'cardwords', "reviewers' comments in its margins")
        e['text'] = 'A USAID draft, every page headed DRAFT PREDECISIONAL: a note signed '
        w = next(r for r in s.spec['rows'] if r.get('undated') == 'year2023')['who'][1][0]
        w[1] = e['text']
    P.append(('STRUCK', 'the struck heading put back on the card as a heading the pages print', p_struck))
    return P


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--data', required=True)
    ap.add_argument('--control', action='store_true')
    a = ap.parse_args()
    s0 = State(a.data)
    if not a.control:
        bad = check(s0)
        for r in RULES:
            print(f'{r}: ' + ('ok' if not bad[r] else 'FAIL ' + '; '.join(bad[r][:4])))
        n = sum(len(v) for v in bad.values())
        print(f'CHECK PASS {len(s0.el)} elements' if n == 0 else f'CHECK FAIL ({n} faults)')
        sys.exit(0 if n == 0 else 1)
    P = plants(s0)
    got = 0
    for rule, what, f in P:
        s = copy.deepcopy(s0)
        f(s)
        bad = check(s)
        hit = bool(bad[rule])
        got += hit
        print(f'{"reported" if hit else "MISSED"} by {rule}: {what}' + (f' ({bad[rule][0][:90]})' if hit else ''))
    print(f'CONTROL PASS: {got} of {len(P)} changes reported' if got == len(P) else f'CONTROL FAIL: {got} of {len(P)} changes reported')
    sys.exit(0 if got == len(P) else 1)


if __name__ == '__main__':
    main()
