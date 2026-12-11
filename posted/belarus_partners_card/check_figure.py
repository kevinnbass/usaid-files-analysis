"""check_figure.py: checks every element of the card against its claims, the checked passages and the pages. Python only.

  python3 -I -B check_figure.py --data DATA [--control]

DATA is the data repository (DATA/usaid_files.sqlite, opened read-only: tables documents and pages). Reads elements.tsv, claims.tsv
and data/ beside this file. One line per rule; the run ends "CHECK PASS <n> elements" or "CHECK FAIL". The rules:
  V   every claim an element cites is in claims.tsv; every element cites one
  Q1  every quotation stands word for word inside the quotation of the checked passage it names (data/rows.tsv), after folding
      (typographic quotation marks and dashes made plain, white space collapsed), on that passage's file and page
  Q2  and on that page (DATA table pages: every source of the page, text layer or OCR)
  Q3  a quotation has at most 25 words; the anchor's sentence (passage M-3707), drawn whole, has its own 28
  Q4  every run in quotation marks in any element lies inside a quotation claim that element cites
  W   the quotations of each passage drawn, in page order, give the passage whole; where data/drawn_in_part.tsv has a line for a
      passage, whole but for the words that line names, never more
  K   whose words: every quotation's whose_words is the column whose of its passage
  USB "US-backed" stands only inside the anchor's sentence, drawn whole with "According to our anchor in Belarus," in it
  OPP no element calls either group "opposition"
  FUND the card's own words (every element but quotations) never say fund, funds, funded or funding
  X   the card's own words never say what Facebook or Google did: no company name followed in the same sentence by restored,
      reinstated, unblocked, fixed, lifted, removed, reviewed, investigated, approved, activated, resolved, helped, took
  SUM the words of the group's own summary (publication-232 p. 1, from "Summary:" on) stand only in an element whose whose_words is
      group_summary, never in a line given to Joshua Machleder
  NT  no title beside Mike Bradow, Vera Zakem or Josh Blumenfeld (their files print none): no role element in their lines and none
      of the titles the platforms table knows for them in any element
  AG  the box in type stands on the card: both ask a company to look into a group's trouble on its platform; neither asks that
      anything be taken down; no page shows what Facebook or Google then did; and no element says more than the pages of what was
      asked: none says "back onto", "back in front of", "restored" or "unblocked"
  TH  two thread headings, the first to Facebook, the second to Google, each above its dated lines
  ORG every capitalised word in the card's own words is a word of the lexicon below (the people, their titles, the posted titles,
      the groups and places the pages name, the months)
  NUM no number in the card's own words but the days of the date lines and the years 2021 and 2022
  PR  no pronoun for a person outside quotation marks
  U   no row id (M-0000) and no folder name (words joined by an underscore) is drawn
  T   every file title drawn is the title on usaid.gov, whole
  S   each dated line's source line names the file of every quotation in that line and a page span that holds the quotation's page,
      the name's page and the title's page
  D   every date's line stands on its page; the day it prints is the day drawn; a date element draws its claim's date; the dated
      lines run in order of their days
  N   a name and a role stand on the page the claim gives (the role on its role page); the element draws them as the claim gives them
  KW  every line in the card's own words cites a card-words claim whose value is the line as drawn and is the line's drawn words in
      data/card_words.tsv
  RED one red element on the card: Facebook's reply of June 21, 2021 (cards.json "red", on one row only), a whole sentence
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
RULES = ('V', 'Q1', 'Q2', 'Q3', 'Q4', 'W', 'K', 'USB', 'OPP', 'FUND', 'X', 'SUM', 'NT', 'AG', 'TH', 'ORG', 'NUM', 'PR', 'U', 'T', 'S', 'D', 'N', 'KW', 'RED')
AG_TEXT = ["Both ask a company to look into a group's trouble on its platform: a page's reach that fell after a warning, an advertising account that is blocked.", 'Neither asks that anything be taken down.',
           'No page shows what Facebook or Google then did.']
AG_MORE = re.compile(r"\bback (onto|in front of)\b|\brestored\b|\bunblocked\b", re.I)
X_PAT = re.compile(r"\b(Facebook|Google|YouTube|Meta|Mike Bradow|Josh Blumenfeld|the company|the companies|the contacts?)\b[^.]{0,60}?\b(restored|reinstated|unblocked|fixed|lifted|removed|reviewed|investigated|approved|activated|resolved|helped|took)\b", re.I)
FUND_PAT = re.compile(r"\bfund(s|ed|ing)?\b", re.I)
USB_PAT = re.compile(r"U\.?S\.?-backed", re.I)
ANCHOR_UID = 'M-3707'
UNTITLED = {'Mike Bradow': ['Content & Product Policy Manager', 'Misinformation'],
            'Vera Zakem': ['Chief Digital Democracy and Rights Officer', 'Senior Technology and Democracy Advisor', 'Senior Technology and Policy Advisor', 'Senior Advisor'],
            'Josh Blumenfeld': ['Government Affairs and Public Policy', 'Gov Affairs', 'Manager']}
LEXICON = set('''The USAID USAID's Files Facebook Facebook's Google Google's Each A No Source June July To Two Both Neither Belarus Rabochy Ruh
Joshua Machleder Mike Bradow Vera Zakem Josh Blumenfeld Senior Media Internet Freedom Advisor Re YT
pp p'''.split())
OWN_KINDS = ('cardwords', 'kicker', 'headline', 'key', 'foot', 'mast', 'thread', 'against')
CW_KINDS = ('cardwords', 'kicker', 'headline', 'key', 'thread', 'against')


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
        if len(c['value'].split()) > (28 if c['passage'] == ANCHOR_UID and fold(c['value']) == fold(s.rows.get(ANCHOR_UID, {}).get('quote', '')) else 25):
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
    # USB: "US-backed" only inside the anchor's sentence, whole, with its attribution
    anchor = fold(s.rows.get(ANCHOR_UID, {}).get('quote', ''))
    for e in E:
        if USB_PAT.search(e['text']):
            qv = [cl[c] for c in e['claims'].split() if c in cl and cl[c]['kind'] == 'quote']
            if e['kind'] != 'quote' or not qv or qv[0]['passage'] != ANCHOR_UID or fold(e['text']) != '"' + anchor + '"' or 'According to our anchor in Belarus,' not in e['text']:
                bad['USB'].append(f"{e['element']}: \"US-backed\" outside the anchor's sentence drawn whole")
    # OPP: no element calls either group "opposition"
    for e in E:
        if re.search(r'\bopposition', e['text'], re.I):
            bad['OPP'].append(f"{e['element']}: \"opposition\" drawn")
    own = [e for e in E if e['kind'] in OWN_KINDS]
    for e in own:
        t = unquoted(e['text'])
        if X_PAT.search(t):
            bad['X'].append(f"{e['element']}: {X_PAT.search(t).group(0)!r}: the card's own words say what a company did")
        if FUND_PAT.search(t):
            bad['FUND'].append(f"{e['element']}: {FUND_PAT.search(t).group(0)!r} in the card's own words")
        for w in re.findall(r"\b[A-Z][\w'-]*", t):
            if w not in LEXICON and w not in s.titles.values():
                bad['ORG'].append(f"{e['element']}: {w!r} is no word of the lexicon (an organization named?)")
        tt = re.sub(r'\b(?:Jan|Feb|March|April|May|June|July|Aug|Sept|Oct|Nov|Dec)[a-z]*\.? \d{1,2}(?: and \d{1,2})?, 202[12]\b', ' ', t)
        tt = re.sub(r'\b202[12]\b', ' ', tt)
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
        if e['kind'] == 'date':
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
        m = re.fullmatch(r'(.+), pp?\. ([\d-]+)', src[0]['text'])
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
            if not c_ or c_['kind'] != 'date':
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
        if e['kind'] in CW_KINDS and not ks:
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
        while a > 0 and seq[a - 1]['kind'] in ('name', 'role') and seq[a]['kind'] not in ('thread', 'against'):
            a -= 1
        while b + 1 < len(seq) and seq[b + 1]['kind'] in ('name', 'role'):
            b += 1
        drawn = ''
        for e in seq[a:b + 1]:
            drawn += (' ' if e['kind'] == 'role' else '') + e['text']
        if c in cl and drawn != cl[c]['value']:
            bad['KW'].append(f"{c}: the line as drawn {drawn[:70]!r} is not its claim {cl[c]['value'][:70]!r}")
    # SUM: the group's own summary (publication-232 p. 1, from "Summary:" on) is the group's, never Joshua Machleder's
    p1 = s.pages.get(('publication-232', '1'), '')
    sw = fold(p1[p1.find('Summary:'):]).lower().split() if 'Summary:' in p1 else []
    grams = {' '.join(sw[i:i + 6]) for i in range(len(sw) - 5)}
    for r in rows:
        who = ' '.join(e['text'] for e in r if e['kind'] in ('cardwords', 'name', 'role'))
        for e in r:
            ws = fold(unquoted(e['text']) if e['kind'] != 'quote' else e['text']).lower().replace('"', '').split()
            if any(' '.join(ws[i:i + 6]) in grams for i in range(len(ws) - 5)):
                if e['whose_words'] != 'group_summary' or "the group's own summary" not in who or (e['kind'] != 'quote' and 'Machleder' in e['text']):
                    bad['SUM'].append(f"{e['element']}: words of the group's own summary drawn as the line of {who[:60]!r}")
    # NT: no title for the people whose files print none
    for r in rows + [[e] for e in E if e['kind'] not in ('quote',)]:
        for i, e in enumerate(r):
            if e['kind'] == 'name' and e['text'].rstrip(',') in UNTITLED and i + 1 < len(r) and r[i + 1]['kind'] == 'role':
                bad['NT'].append(f"{r[i + 1]['element']}: a title beside {e['text'].rstrip(',')}, whose file prints none")
            for nm, ts in UNTITLED.items():
                if e['kind'] != 'quote' and any(t_ in e['text'] for t_ in ts) and (nm in e['text'] or any(nm in x['text'] for x in r)):
                    bad['NT'].append(f"{e['element']}: a title of {nm} drawn, whose file prints none")
    # AG: the box in type
    ag = [e for e in E if e['kind'] == 'against']
    if len(ag) != 1 or any(t_ not in ag[0]['text'] for t_ in AG_TEXT):
        bad['AG'].append('the box in type on what the requests are and what no page shows is not on the card whole')
    for e in E:
        if e['kind'] != 'quote' and AG_MORE.search(e['text']):
            bad['AG'].append(f"{e['element']}: says more than the pages of what was asked ({AG_MORE.search(e['text']).group(0)!r})")
    # TH: two thread headings, to Facebook then to Google, each before its dated lines
    th = [(i, e) for i, e in enumerate(E) if e['kind'] == 'thread']
    dates = [i for i, e in enumerate(E) if e['kind'] == 'date']
    if len(th) != 2 or not th[0][1]['text'].startswith('To Facebook') or not th[1][1]['text'].startswith('To Google') or not dates or th[0][0] > dates[0] or not any(th[0][0] < d < th[1][0] for d in dates) or not any(d > th[1][0] for d in dates):
        bad['TH'].append(f'thread headings: {[e["text"][:30] for _, e in th]}')
    # RED
    reds = [r for r in s.spec['rows'] if r.get('red')]
    if len(reds) != 1 or reds[0]['red'] != 'task' or reds[0]['did'] != 'd0621' or s.q.get('task', {}).get('uid') != 'M-3705' or not re.match(r'^[A-Z].*[.?!]$', s.q['task']['text']):
        bad['RED'].append(f'red on {[(r["did"], r.get("red")) for r in reds]}: one red element, Facebook\'s reply of June 21, 2021, a whole sentence, is the rule')
    return bad


def plants(s0):
    P = []

    def el(s, kind, has=''):
        return next(e for e in s.el if e['kind'] == kind and has in e['text'])

    def qclaim(s, qid):
        return s.cl['Q:' + qid]

    def p_word(s):          # a changed word in a quotation (element and claim alike)
        e = el(s, 'quote', 'internal task'); e['text'] = e['text'].replace('internal', 'urgent')
        c = qclaim(s, 'task'); c['value'] = c['value'].replace('internal', 'urgent')
    P.append(('Q1', 'a changed word in a quotation', p_word))

    def p_date(s):
        el(s, 'date', 'July 18').__setitem__('text', 'July 17, 2022')
    P.append(('D', 'a wrong date', p_date))

    def p_page(s):
        qclaim(s, 'help')['page'] = '2'
    P.append(('Q1', 'a wrong page for a quotation', p_page))

    def p_page_src(s):
        el(s, 'source', 'support with paid').__setitem__('text', 'Re: support with paid promotion on YT, p. 2')
    P.append(('S', 'a wrong page on a source line', p_page_src))

    def p_usb(s):          # "US-backed" in the card's own words, outside the anchor's sentence
        e = el(s, 'thread', 'To Facebook'); e['text'] = e['text'].replace('a group in Belarus', 'a US-backed group in Belarus')
    P.append(('USB', '"US-backed" outside the anchor\'s sentence', p_usb))

    def p_usb_cut(s):          # the anchor's sentence cut so that "US-backed" stands without "According to our anchor in Belarus,"
        e = el(s, 'quote', 'According to our anchor'); c = qclaim(s, 'anchor')
        t = '[ePramova] is a prominent and well-respected US-backed organization'
        e['text'] = '"' + t + '"'; c['value'] = t
    P.append(('USB', 'the anchor\'s sentence cut before "US-backed", its attribution gone', p_usb_cut))

    def p_opp(s):
        e = el(s, 'thread', 'To Google'); e['text'] = e['text'].replace('a partner that works in Belarus', 'an opposition partner that works in Belarus')
    P.append(('OPP', '"opposition" in the card\'s own words', p_opp))

    def p_fund(s):
        e = el(s, 'thread', 'To Facebook'); e['text'] = e['text'].replace('a group in Belarus', 'a group USAID funds in Belarus')
    P.append(('FUND', 'the card\'s own words say USAID funds the group', p_fund))

    def p_sum(s):          # a line of the group's summary given to Joshua Machleder
        a = el(s, 'quote', 'My OTI colleagues')
        t = 'On May 14, we received a notification from Facebook that 1 (one) of the posts does not adhere to the community standards.'
        s.el.insert(s.el.index(a) + 1, dict(a, element='c1.quote99', text='"' + t + '"', claims='Q:sum99', whose_words='usaid_email'))
        s.cl['Q:sum99'] = dict(s.cl['Q:grp'], id='Q:sum99', value=t, passage='M-1929', document='publication-232', page='1')
    P.append(('SUM', 'a line of the group\'s summary given to Joshua Machleder', p_sum))

    def p_title(s):          # a title added where the pages print none
        e = el(s, 'cardwords', ', from a usaid.gov address, to ')
        e['text'] = ', Chief Digital Democracy and Rights Officer' + e['text']
    P.append(('NT', 'a title added where the pages print none', p_title))

    def p_did(s):          # a line saying what Facebook or Google did
        e = el(s, 'against'); e['text'] = e['text'] + ' Facebook restored the page\'s reach.'
    P.append(('X', 'a line saying what Facebook or Google did', p_did))

    def p_ag_old(s):          # the box's first wording put back (withdrawn: it said more than the pages)
        e = el(s, 'against'); e['text'] = ("Both are requests to get a partner back onto a platform: a page's reach restored, an advertising account unblocked. "
                                           "Neither asks that anything be taken down. No page shows what Facebook or Google then did.")
    P.append(('AG', 'the box with the withdrawn wording put back ("back onto a platform", "restored", "unblocked")', p_ag_old))

    def p_ag_word(s):          # one withdrawn word put back alone, the new opening otherwise kept
        e = el(s, 'against'); e['text'] = e['text'] + " Both ask that a page's reach be restored."
    P.append(('AG', 'a withdrawn word put back beside the box\'s new words, which stay whole ("restored")', p_ag_word))

    def p_noag(s):          # the card without the box on what the requests are
        s.el = [e for e in s.el if e['kind'] != 'against']
    P.append(('AG', 'the card without the box on what the requests are', p_noag))

    def p_ag_cut(s):
        e = el(s, 'against'); e['text'] = e['text'].replace(' No page shows what Facebook or Google then did.', '')
    P.append(('AG', 'the box without "No page shows what Facebook or Google then did."', p_ag_cut))

    def p_th(s):
        el(s, 'thread', 'To Google')['text'] = 'To YouTube, 2022: Rabochy Ruh, a partner that works in Belarus'
    P.append(('TH', 'a thread heading changed', p_th))

    def p_org(s):
        e = el(s, 'thread', 'To Google'); e['text'] = e['text'].replace('works in Belarus', 'works in Belarus with Solidarnosc')
    P.append(('ORG', 'an organization the pages do not name', p_org))

    def p_pron(s):
        e = el(s, 'cardwords', ', from an fb.com address, to '); e['text'] = e['text'].replace(', to ', ', to his colleague ')
    P.append(('PR', 'a pronoun for a person', p_pron))

    def p_num(s):
        e = el(s, 'against'); e['text'] = e['text'].replace('Both ask a company', 'Both of the 2 ask a company')
    P.append(('NUM', 'a count in the card\'s own words', p_num))

    def p_uid(s):
        e = el(s, 'source', 'question about belarus'); e['text'] = e['text'] + ' (M-3705)'
    P.append(('U', 'a row id drawn', p_uid))

    def p_ttl(s):
        s.cl['T:publication-233']['value'] = 'Re: support with paid promotion on YouTube'
    P.append(('T', 'a title changed', p_ttl))

    def p_role(s):
        el(s, 'role', 'Senior Media').__setitem__('text', 'Senior Media Advisor')
    P.append(('N', 'a title not as its file prints it', p_role))

    def p_q4(s):
        e = el(s, 'cardwords', ', from a google.com address, to '); e['text'] = e['text'] + ' "the account was unblocked"'
    P.append(('Q4', 'a quoted run in no quotation', p_q4))

    def p_v(s):
        e = el(s, 'mast'); e['claims'] = 'F:nowhere'
    P.append(('V', 'an element citing a claim that does not exist', p_v))

    def p_red(s):
        next(r for r in s.spec['rows'] if r.get('did') == 'd0719')['red'] = 'engage'
    P.append(('RED', 'a second red element', p_red))

    def p_long(s):
        e = el(s, 'quote', 'But we don'); c = qclaim(s, 'limit')
        t = c['value'] + " so I think an initial conversation between FB's Belarus / Eastern Europe PoC and our in-country anchor would be a helpful next step."
        c['value'] = t; e['text'] = '"' + t + '"'
    P.append(('Q3', 'a quotation over 25 words', p_long))

    def p_whose(s):
        el(s, 'quote', 'According to our anchor')['whose_words'] = 'usaid_email'
    P.append(('K', 'whose words wrong (the anchor\'s sentence given as the writer\'s own)', p_whose))

    def p_kw(s):
        e = el(s, 'cardwords', ', from an fb.com address, to '); e['text'] = e['text'].replace('from an fb.com', 'from a Facebook')
    P.append(('KW', 'a line of the card\'s own words not its card-words row', p_kw))

    def p_order(s):
        a = el(s, 'date', 'July 19'); a['text'] = 'July 17, 2022'
    P.append(('D', 'a date out of order', p_order))

    def p_qpage(s):
        c = qclaim(s, 'engage'); c['document'] = 'publication-232'
        s.rows['M-1937'] = dict(s.rows['M-1937'], doc_id='publication-232')
    P.append(('Q2', 'a quotation set on a page that does not print it', p_qpage))

    def p_part(s):          # a passage cut further than data/drawn_in_part.tsv says
        e = el(s, 'quote', 'and has received advisory'); c = qclaim(s, 'adv')
        s.el = [x for x in s.el if x is not e]
    P.append(('W', 'a piece of a passage left out that data/drawn_in_part.tsv does not name', p_part))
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
