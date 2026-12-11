"""check_figure.py: checks every element of the card against its claims, the lines it draws from and the pages. Python only.

  python3 -I -B check_figure.py --data DATA [--control]

DATA is the data repository (DATA/usaid_files.sqlite, opened read-only: tables documents and pages). Reads elements.tsv, claims.tsv
and data/ beside this file. One line per rule; the run ends "CHECK PASS <n> elements" or "CHECK FAIL". The rules:
  V    every claim an element cites is in claims.tsv; every element cites one
  Q1   every quotation is its claim's words, and stands character for character inside the line it names: a checked passage of
       data/rows.tsv (on that passage's file and page) or a line of data/lines.tsv (the line as the check of this file prints it,
       on its page); quotations of page words read for the hypothetical example stand inside the page's text
  Q2   every quotation, page word, name, title line and date stands on the page its claim gives (DATA table pages, white space and
       typographic marks folded)
  Q3   a quotation has at most 25 words
  Q4   every run in quotation marks in any element lies inside a quotation or page-words claim that element cites
  W    a quotation drawn in part of its line leaves out only the words data/drawn_in_part.tsv names
  K    whose words: every quotation's whose_words is the column whose of data/quotes.tsv, and the presentation lines (whose
       presentation_notes_chioma_ayogu) stand only on the pages of the presentations (pp. 4 to 8)
  P10  no line of p. 10 is drawn as Chioma Ayogu's: a row whose who line names Chioma Ayogu draws no quotation of p. 10, and no
       quotation of p. 10 carries a presentation's whose
  YR   no year in the card's own words (every element but quotations and source lines); "July 4, 2024" printed nowhere on the card
  P15  nothing is drawn from pp. 1 to 5 but the lines data/lines.tsv gives for those pages (data/lines.tsv, pages 1 to 5)
  L5   wherever the question of p. 8 ("Why is USAID still asking ...") is drawn, the same row draws the words before it that make it a
       question inside a "Hypothetical example", and its second sentence
  HID  the card's own words never say that anyone hid, deleted, destroyed, withheld, concealed or covered up a record, or that USAID
       coerced a company
  MUST the lines the card must hold in type stand on it whole (cards.json "must": on this card the disclosure line)
  OFF  the row an earlier form of this card drew under "The same notes" (p. 6) is drawn nowhere: not its label, not its who line,
       not either of its two quotations ("Due to first amendment legal considerations ..." and "People are allowed to say bad
       things about USAID and its work."); REPRODUCE.md gives both under Limits
  NUM  no number in the card's own words
  PR   no pronoun for a person outside quotation marks
  U    no row id (M-0000), no line id (L00) and no folder name (words joined by an underscore) is drawn
  T    every file title drawn is the title on usaid.gov, whole
  S    each row's source line names the file of every quotation, name and title in that row and a page span that holds their pages
  N    the name and the title stand on the page the claim gives, as the element draws them
  KW   every line in the card's own words cites a card-words claim whose value is the line as drawn and is the line's drawn words in
       data/card_words.tsv
  RED  one red element on the card: the quotation cards.json names, one whole line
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
RULES = ('V', 'Q1', 'Q2', 'Q3', 'Q4', 'W', 'K', 'P10', 'YR', 'P15', 'L5', 'HID', 'MUST', 'OFF', 'NUM', 'PR', 'U', 'T', 'S', 'N', 'KW', 'RED')
OWN_KINDS = ('cardwords', 'kicker', 'headline', 'key', 'foot', 'mast', 'box')
HID_PAT = re.compile(r'\b(hid|hide|hidden|hiding|delet\w*|destroy\w*|withh[eo]ld\w*|conceal\w*|cover(ed)?[- ]up|shred\w*|coerc\w*|scrub\w*|buried|bury)\b', re.I)
PRES = 'presentation_notes_chioma_ayogu'
PRES_PAGES = {4, 5, 6, 7, 8}
L5_Q = 'Why is USAID still asking unless the intent is to coerce the tech company to do something.'
OFF_PAT = re.compile(r'the same notes|may not do|first amendment|viewpoint neutral|bad things about USAID', re.I)
L5_B = 'That is, USAID says it is not coercing tech companies, but do its actions say otherwise?'


def tsv(p):
    with open(p, newline='', encoding='utf-8') as f:
        return list(csv.DictReader(f, delimiter='\t'))


def fold(t):
    for a, b in (('‘', "'"), ('’', "'"), ('“', '"'), ('”', '"'), ('–', '-'), ('—', '-'), ('​', ''), ('\xa0', ' '), ('﻿', '')):
        t = t.replace(a, b)
    return re.sub(r'\s+', ' ', t).strip()


def nosp(t):
    return re.sub(r'\s+', '', fold(t))


def pages_of(t):
    m = re.fullmatch(r'(\d+)-(\d+)', t.strip())
    return set(range(int(m[1]), int(m[2]) + 1)) if m else {int(x) for x in re.findall(r'\d+', t)}


def unquoted(t):
    return re.sub(r'"[^"]*"', ' ', t)


class State:
    def __init__(self, data):
        self.el = tsv(HERE / 'elements.tsv')
        self.cl = {c['id']: c for c in tsv(HERE / 'claims.tsv')}
        self.rows = {r['uid']: r for r in tsv(HERE / 'data' / 'rows.tsv')}
        self.lead = {r['lid']: r for r in tsv(HERE / 'data' / 'lines.tsv')}
        self.q = {r['qid']: r for r in tsv(HERE / 'data' / 'quotes.tsv')}
        self.p = {r['pid']: r for r in tsv(HERE / 'data' / 'people.tsv')}
        self.k = {r['kid']: r for r in tsv(HERE / 'data' / 'card_words.tsv')}
        self.part = tsv(HERE / 'data' / 'drawn_in_part.tsv')
        self.spec = json.loads((HERE / 'data' / 'cards.json').read_text(encoding='utf-8'))
        con = sqlite3.connect((Path(data) / 'usaid_files.sqlite').resolve().as_uri() + '?mode=ro', uri=True)
        self.titles = dict(con.execute('select id, title_on_usaid_gov from documents'))
        self.pages = {}
        for doc, pg, txt in con.execute('select doc_id, page, text from pages'):
            self.pages[(doc, str(pg))] = self.pages.get((doc, str(pg)), '') + '\n' + txt
        con.close()


def qid_of(c):
    return c['id'][2:] if c['id'].startswith('Q:') else None


def rows_of(E):
    """the rows of the card: runs of elements from a box to a source line"""
    rows, cur = [], None
    for e in E:
        if e['kind'] == 'box':
            cur = [e]
            rows.append(cur)
        elif cur is not None:
            cur.append(e)
            if e['kind'] == 'source':
                cur = None
    return rows


def check(s):
    bad = {r: [] for r in RULES}
    cl, E = s.cl, s.el
    for e in E:
        ids = e['claims'].split()
        if not ids:
            bad['V'].append(f"{e['element']}: cites no claim")
        for c in ids:
            if c not in cl:
                bad['V'].append(f"{e['element']}: cites {c}, not in claims.tsv")
    quotes = [e for e in E if e['kind'] == 'quote']
    qclaims = {}
    for e in quotes:
        qc = [cl[c] for c in e['claims'].split() if c in cl and cl[c]['kind'] == 'quote']
        if not qc:
            bad['Q1'].append(f"{e['element']}: a quotation that cites no quotation claim")
            continue
        c = qc[0]
        qclaims[e['element']] = c
        q = s.q.get(qid_of(c), {})
        if e['text'] != '"' + c['value'] + '"':
            bad['Q1'].append(f"{e['element']}: drawn text is not its claim's words")
        if c['passage']:
            r = s.rows.get(c['passage'])
            if r is None or c['value'] not in r['quote'] or r['doc_id'] != c['document'] or str(r['page']) != str(c['page']):
                bad['Q1'].append(f"{e['element']}: not inside passage {c['passage']} on {c['document']} p. {c['page']}")
        else:
            ln = s.lead.get(q.get('source', ''))
            if ln is None:
                bad['Q1'].append(f"{e['element']}: names no line of data/lines.tsv")
            elif q['source'] == 'HYPO':          # the words of the hypothetical example: page words; data/lines.tsv gives their first two words
                if str(ln['page']) != str(c['page']) or ln['document'] != c['document']:
                    bad['Q1'].append(f"{e['element']}: the hypothetical example's words not on the line's page")
            elif c['value'] not in ln['text'] or ln['document'] != c['document'] or str(ln['page']) != str(c['page']):
                bad['Q1'].append(f"{e['element']}: not, character for character, inside the line {q['source']} on {ln['document']} p. {ln['page']} (the claim: {c['document']} p. {c['page']})")
        if q and q.get('text') != c['value']:
            bad['Q1'].append(f"{e['element']}: the claim's words are not data/quotes.tsv's")
        if nosp(c['value']) not in nosp(s.pages.get((c['document'], str(c['page'])), '')):
            bad['Q2'].append(f"{e['element']}: not on {c['document']} p. {c['page']}")
        if len(c['value'].split()) > 25:
            bad['Q3'].append(f"{e['element']}: {len(c['value'].split())} words")
        if q and e['whose_words'] != q['whose']:
            bad['K'].append(f"{e['element']}: whose_words {e['whose_words']!r}, data/quotes.tsv {q['whose']!r}")
        if e['whose_words'] == PRES and int(c['page']) not in PRES_PAGES:
            bad['K'].append(f"{e['element']}: a presentation's whose on p. {c['page']}")
        if str(c['page']) == '10' and e['whose_words'] == PRES:
            bad['P10'].append(f"{e['element']}: a line of p. 10 given to the presentations of Chioma Ayogu")
        if int(c['page']) <= 5 and not any(ln['document'] == c['document'] and str(ln['page']) == str(c['page']) and fold(c['value']) in fold(ln['text'])
                                           for ln in s.lead.values()):
            bad['P15'].append(f"{e['element']}: words of p. {c['page']} data/lines.tsv does not give")
    for c in cl.values():          # page words and names on their pages
        if c['kind'] == 'page' and nosp(c['value']) not in nosp(s.pages.get((c['document'], str(c['page'])), '')):
            bad['Q2'].append(f"{c['id']}: page words not on {c['document']} p. {c['page']}")
        if c['kind'] == 'page' and int(c['page']) <= 5:
            bad['P15'].append(f"{c['id']}: page words of p. {c['page']}")
    for e in E:
        qv = [fold(cl[c]['value']) for c in e['claims'].split() if c in cl and cl[c]['kind'] in ('quote', 'page')]
        for run in re.findall(r'"([^"]+)"', fold(e['text'])):
            if not any(run in v for v in qv):
                bad['Q4'].append(f"{e['element']}: quoted run in no quotation claim it cites: {run[:60]!r}")
    # W: a line drawn in part leaves out only what drawn_in_part.tsv names
    by = {}
    for e, c in ((e, qclaims.get(e['element'])) for e in quotes):
        if c:
            q = s.q.get(qid_of(c), {})
            by.setdefault(q.get('source') or c['passage'], []).append(c['value'])
    for src, vs in by.items():
        if src == 'HYPO':
            continue
        whole = s.rows[src]['quote'] if src in s.rows else s.lead.get(src, {}).get('text', '')
        left = [p['left_out'] for p in s.part if p['source'] == src]
        rest = fold(whole)
        for x in vs + left:
            rest = rest.replace(fold(x), ' ', 1)
        if re.sub(r'[\s.,;:-]+', '', rest):
            bad['W'].append(f'line {src}: drawn in part, the words left out are not those data/drawn_in_part.tsv names: {rest.strip()[:80]!r}')
    # P10, L5: by rows
    rows = rows_of(E)
    for r in rows:
        names = [e for e in r if e['kind'] == 'name']
        qs = [qclaims[e['element']] for e in r if e['element'] in qclaims]
        if any(n['text'].rstrip(',') == 'Chioma Ayogu' for n in names) and any(str(c['page']) == '10' for c in qs):
            bad['P10'].append(f"{r[0]['element']}: a row under the name Chioma Ayogu draws a line of p. 10")
        vals = [fold(c['value']) for c in qs]
        if any(fold(L5_Q) in v or 'still asking unless the intent' in v for v in vals):
            hyp = any(v.startswith('Hypothetical example') for v in vals)
            if not hyp or not any(fold(L5_B) in v for v in vals):
                bad['L5'].append(f"{r[0]['element']}: the question of p. 8 drawn without the hypothetical example's words or its second sentence")
    own = [e for e in E if e['kind'] in OWN_KINDS]
    for e in own:
        t = unquoted(e['text'])
        if HID_PAT.search(t):
            bad['HID'].append(f"{e['element']}: {HID_PAT.search(t).group(0)!r} in the card's own words")
        if re.search(r'\b(19|20)\d\d\b', t):
            bad['YR'].append(f"{e['element']}: a year in the card's own words")
        if re.search(r'\d', t):
            bad['NUM'].append(f"{e['element']}: a number in the card's own words: {t.strip()[:60]!r}")
    for e in E:
        if e['kind'] in ('name', 'role', 'cardwords') and re.search(r'\b(19|20)\d\d\b', e['text']):
            bad['YR'].append(f"{e['element']}: a year beside a name or in a who line")
        if 'July 4, 2024' in fold(e['text']) or 'July 4, 2024' in fold(' '.join(cl[c]['value'] for c in e['claims'].split() if c in cl)):
            bad['YR'].append(f"{e['element']}: the date of p. 16 that the card does not print")
        if e['kind'] != 'quote' and re.search(PRON, unquoted(e['text']), re.I):
            bad['PR'].append(f"{e['element']}: a pronoun outside quotation marks")
        if re.search(r'\b[MQPGL]-?\d{2,4}\b|\w+_\w+', e['text']):
            bad['U'].append(f"{e['element']}: a row id, line id or folder name drawn")
    for m in s.spec.get('must', []):
        t = '"' + s.q[m]['text'] + '"'
        if not any(e['text'] == t for e in quotes):
            bad['MUST'].append(f'not on the card in type: {t[:70]!r}')
    for e in E:
        if OFF_PAT.search(e['text']):
            bad['OFF'].append(f"{e['element']}: {OFF_PAT.search(e['text']).group(0)!r}, words of the row taken off the picture")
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
            bad['S'].append(f"{r[0]['element']}: a row without a source line")
            continue
        m = re.fullmatch(r'(.+), pp?\. ([\d-]+)', src[0]['text'])
        span = pages_of(m[2]) if m else set()
        need = set()
        for e in r:
            for c in e['claims'].split():
                c_ = cl.get(c, {})
                if c_.get('kind') in ('quote', 'name', 'role', 'page') and c_.get('page'):
                    need.add((c_['document'], int(c_['page'])))
        docs = {d for d, _ in need}
        if not m or len(docs) != 1 or s.titles.get(next(iter(docs))) != m[1] or not {p for _, p in need} <= span:
            bad['S'].append(f"{src[0]['element']}: {src[0]['text']!r} does not name the file and pages of its row ({sorted(need)})")
    for e in E:
        for c in e['claims'].split():
            c_ = cl.get(c)
            if not c_:
                continue
            if c_['kind'] == 'name':
                if nosp(c_['printed_as']) not in nosp(s.pages.get((c_['document'], str(c_['page'])), '')) or c_['value'] not in c_['printed_as']:
                    bad['N'].append(f"{e['element']}: {c_['printed_as']!r} not on {c_['document']} p. {c_['page']}")
                if e['kind'] == 'name' and e['text'].rstrip(',') != c_['value']:
                    bad['N'].append(f"{e['element']}: draws {e['text']!r}, the name {c_['value']!r}")
            if c_['kind'] == 'role':
                if nosp(c_['printed_as']) not in nosp(s.pages.get((c_['document'], str(c_['page'])), '')) or c_['value'] != c_['printed_as']:
                    bad['N'].append(f"{e['element']}: role {c_['value']!r} not as printed on {c_['document']} p. {c_['page']}")
                if e['kind'] == 'role' and e['text'] != c_['value']:
                    bad['N'].append(f"{e['element']}: draws {e['text']!r}, the role {c_['value']!r}")
    lines = {}
    for e in E:
        ks = [c for c in e['claims'].split() if c.startswith('K:')]
        if e['kind'] in ('cardwords', 'kicker', 'headline', 'key', 'box') and not ks:
            bad['KW'].append(f"{e['element']}: a line of the card's own words without a card-words claim")
        for c in ks:
            if c in cl:
                if cl[c]['value'] != s.k.get(c[2:], {}).get('drawn'):
                    bad['KW'].append(f"{c}: claim value is not the line's drawn words in data/card_words.tsv")
                lines.setdefault(c, set())
    for c in lines:
        idx = [i for i, e in enumerate(E) if c in e['claims'].split()]
        a, b = idx[0], idx[-1]
        while a > 0 and E[a - 1]['kind'] in ('name', 'role'):
            a -= 1
        drawn = ''
        for e in E[a:b + 1]:
            drawn += (' ' if e['kind'] == 'role' else '') + e['text']
        if c in cl and drawn != cl[c]['value']:
            bad['KW'].append(f"{c}: the line as drawn {drawn[:70]!r} is not its claim {cl[c]['value'][:70]!r}")
    red = s.spec.get('red')
    reds = [k for k in ('red',) if s.spec.get(k)]
    if len(reds) != 1 or red not in s.q or not any(e['text'] == '"' + s.q[red]['text'] + '"' for e in quotes):
        bad['RED'].append(f'red on {red!r}: one red element, a whole quotation drawn on the card, is the rule')
    if s.spec.get('red2'):
        bad['RED'].append('a second red element')
    return bad


def plants(s0):
    P = []

    def el(s, kind, has=''):
        return next(e for e in s.el if e['kind'] == kind and has in e['text'])

    def qc(s, qid):
        return s.cl['Q:' + qid]

    def first_q(s):
        return next(e for e in s.el if e['kind'] == 'quote' and qc(s, 'test')['value'] in e['text']) if 'test' in s.q else next(e for e in s.el if e['kind'] == 'quote')

    def p_word(s):          # a changed word in a quotation (element, claim and table alike)
        e = next(e for e in s.el if e['kind'] == 'quote' and 'pick up the phone' in e['text']) if 'phone' in s.q else next(e for e in s.el if e['kind'] == 'quote')
        c = s.cl[[x for x in e['claims'].split() if x.startswith('Q:')][0]]
        w = 'phone' if 'phone' in c['value'] else c['value'].split()[2]
        new = c['value'].replace(w, 'telephone' if w == 'phone' else w + 's', 1)
        e['text'] = '"' + new + '"'; c['value'] = new; s.q[c['id'][2:]]['text'] = new
    P.append(('Q1', 'a changed word', p_word))

    def p_page(s):
        c = s.cl[[x for x in first_q(s)['claims'].split() if x.startswith('Q:')][0]]
        c['page'] = str(int(c['page']) - 1)
    P.append(('Q1', 'a wrong page', p_page))

    def p_p10(s):          # a line of p. 10 given to Chioma Ayogu: drawn in the presentation row, with the presentation's whose
        e = next(e for e in s.el if e['kind'] == 'quote' and e['whose_words'] == PRES)
        t = "USAID can educate but it can't advocate."
        cid = 'Q:p10plant'
        s.cl[cid] = dict(id=cid, kind='quote', value=t, passage='', document='publication-123', page='10', where='text layer', printed_as='', basis='word for word from the page')
        s.q['p10plant'] = dict(qid='p10plant', source='L13', kind='line', document='publication-123', page='10', whose=PRES, text=t)
        s.lead['L13'] = dict(lid='L13', stands_in='checked line L13', document='publication-123', page='10', text=t)
        i = s.el.index(e)
        s.el.insert(i + 1, dict(element='c1.quote99', card='1', kind='quote', text='"' + t + '"', claims=cid, waiting='', whose_words=PRES))
    P.append(('P10', 'a line of p. 10 given to Chioma Ayogu', p_p10))

    def p_year(s):
        e = next(e for e in s.el if e['kind'] == 'cardwords' and s.cl[[x for x in e['claims'].split() if x.startswith('K:')][0]]['id'] in ('K:who2',))
        e['text'] = e['text'].replace(', USAID', ', USAID, July 8, 2024')
    P.append(('YR', 'a year put on a presentation', p_year))

    def p_july4(s):
        e = el(s, 'key')
        e['text'] = e['text'] + ' The injunction: July 4, 2024.'
    P.append(('YR', '"July 4, 2024" printed', p_july4))

    def p_l5(s):          # line 5 drawn without the words that make it a question inside a hypothetical example
        e = next(e for e in s.el if e['kind'] == 'quote' and e['whose_words'] == PRES)
        cid = 'Q:l5plant'
        s.cl[cid] = dict(id=cid, kind='quote', value=L5_Q, passage='', document='publication-123', page='8', where='text layer', printed_as='', basis='word for word from the page')
        s.q['l5plant'] = dict(qid='l5plant', source='L09', kind='line', document='publication-123', page='8', whose=PRES, text=L5_Q)
        s.lead['L09'] = dict(lid='L09', stands_in='checked line L09', document='publication-123', page='8', text=L5_Q + ' ' + L5_B)
        s.part.append(dict(source='L09', qid='l5plant', left_out=L5_B, what_it_is='plant'))
        i = s.el.index(e)
        s.el.insert(i + 1, dict(element='c1.quote98', card='1', kind='quote', text='"' + L5_Q + '"', claims=cid, waiting='', whose_words=PRES))
        # the hypothetical words, where the card draws them, taken off
        s.el = [x for x in s.el if not x['text'].startswith('"Hypothetical example')]
    P.append(('L5', 'line 5 without the words that make it a hypothetical question', p_l5))

    def p_hid(s):
        e = el(s, 'key')
        e['text'] = 'USAID hid these records from the Hill. ' + e['text']
    P.append(('HID', 'a line of the card\'s own saying a record was hidden or deleted', p_hid))

    def p_hid2(s):
        e = el(s, 'key')
        e['text'] = e['text'] + ' Staff deleted the e-mails.'
    P.append(('HID', 'a line of the card\'s own saying records were deleted', p_hid2))

    def p_must(s):
        m = s.spec['must'][0]
        t = '"' + s.q[m]['text'] + '"'
        s.el = [e for e in s.el if e['text'] != t]
    P.append(('MUST', 'the card without the viewpoint sentence' if 'view' in s0.spec.get('must', []) else 'the card without a line it must hold', p_must))

    def p_p15(s):          # a line from pp. 1 to 5 that data/lines.tsv does not give
        e = next(e for e in s.el if e['kind'] == 'quote')
        t = 'Persuasion (jawboning by government officals v. coercion (subject to strict scrutiny'
        cid = 'Q:p15plant'
        s.cl[cid] = dict(id=cid, kind='quote', value=t, passage='', document='publication-123', page='1', where='OCR', printed_as='', basis='word for word from the page')
        s.q['p15plant'] = dict(qid='p15plant', source='L30', kind='line', document='publication-123', page='1', whose='draft_topline_points', text=t)
        i = s.el.index(e)
        s.el.insert(i + 1, dict(element='c1.quote97', card='1', kind='quote', text='"' + t + '"', claims=cid, waiting='', whose_words='draft_topline_points'))
    P.append(('P15', 'a line from pp. 1 to 5 that data/lines.tsv does not give', p_p15))

    def p_q2(s):
        c = s.cl[[x for x in first_q(s)['claims'].split() if x.startswith('Q:')][0]]
        c['document'] = 'publication-083'
    P.append(('Q2', 'a quotation set on a file that does not print it', p_q2))

    def p_long(s):
        e = first_q(s); c = s.cl[[x for x in e['claims'].split() if x.startswith('Q:')][0]]
        t = c['value'] + ' ' + ' '.join(['and'] * 26)
        c['value'] = t; e['text'] = '"' + t + '"'
    P.append(('Q3', 'a quotation over 25 words', p_long))

    def p_q4(s):
        e = el(s, 'key'); e['text'] = e['text'] + ' "Delete it after reading."'
    P.append(('Q4', 'a quoted run in no quotation', p_q4))

    def p_whose(s):
        e = next(e for e in s.el if e['kind'] == 'quote' and e['whose_words'] == 'notes_writer_not_printed')
        e['whose_words'] = PRES
    P.append(('K', 'whose words wrong (a line of the notes given to the presentations)', p_whose))

    def p_num(s):
        e = el(s, 'key'); e['text'] = e['text'].replace('No page', 'None of the 19 pages')
    P.append(('NUM', 'a count in the card\'s own words', p_num))

    def p_pron(s):
        e = next(e for e in s.el if e['kind'] == 'cardwords' and 'K:who2' in e['claims'])
        e['text'] = e['text'] + ', in her own notes'
    P.append(('PR', 'a pronoun for Chioma Ayogu', p_pron))

    def p_uid(s):
        e = next(e for e in s.el if e['kind'] == 'source'); e['text'] = e['text'] + ' (L25)'
    P.append(('U', 'a line id drawn', p_uid))

    def p_title(s):
        s.cl['T:publication-123']['value'] = 'Injunction and Content Moderation Talking Points'
    P.append(('T', 'a title changed', p_title))

    def p_src(s):
        e = next(e for e in s.el if e['kind'] == 'source' and 'pp.' in e['text'])
        e['text'] = re.sub(r'pp\. \d+-\d+', 'p. 2', e['text'])
    P.append(('S', 'a wrong page on a source line', p_src))

    def p_role(s):
        el(s, 'role').__setitem__('text', 'Senior Counsel')
    P.append(('N', 'a title not the one p. 7 prints', p_role))

    def p_kw(s):
        e = next(e for e in s.el if e['kind'] == 'box'); e['text'] = e['text'] + ' (secret)'
    P.append(('KW', 'a line of the card\'s own words not its card-words row', p_kw))

    def p_v(s):
        e = el(s, 'mast'); e['claims'] = 'F:nowhere'
    P.append(('V', 'an element citing a claim that does not exist', p_v))

    def p_red(s):
        s.spec['red2'] = s.spec['must'][0]
    P.append(('RED', 'a second red element', p_red))

    def p_off_label(s):          # the fourth row's label drawn again, with its claim and its card-words row, all consistent
        i = max(i for i, e in enumerate(s.el) if e['kind'] == 'source') + 1
        t = 'The same notes'
        s.cl['K:box4'] = dict(id='K:box4', kind='card', value=t, passage='', document='publication-123', page='6', where='p. 6', printed_as='', basis='the card\'s own words')
        s.k['box4'] = dict(kid='box4', document='publication-123', page='6', what_the_page_says='p. 6', drawn=t)
        s.el[i:i] = [dict(element='c1.box96', card='1', kind='box', text=t, claims='K:box4', waiting='', whose_words=''),
                     dict(element='c1.source95', card='1', kind='source', text='Injunction and Content Moderation Talking points for the committee folks, p. 6', claims='T:publication-123', waiting='', whose_words='')]
    P.append(('OFF', 'the label of the row taken off the picture drawn again', p_off_label))

    def p_off_quote(s):          # one of the row's two quotations drawn again, in a row that stays, with its claim, quotation and line
        e = next(e for e in s.el if e['kind'] == 'quote' and e['whose_words'] == PRES)
        t = 'People are allowed to say bad things about USAID and its work.'
        s.cl['Q:bad'] = dict(id='Q:bad', kind='quote', value=t, passage='', document='publication-123', page='6', where='text layer', printed_as='', basis='word for word from the page')
        s.q['bad'] = dict(qid='bad', source='L05', kind='line', document='publication-123', page='6', whose=PRES, text=t)
        s.lead['L05'] = dict(lid='L05', stands_in='the check of this file, line L05', document='publication-123', page='6', text=t)
        i = s.el.index(e)
        s.el.insert(i + 1, dict(element='c1.quote94', card='1', kind='quote', text='"' + t + '"', claims='Q:bad', waiting='', whose_words=PRES))
    P.append(('OFF', 'a quotation of the row taken off the picture drawn again', p_off_quote))

    def p_stay_word(s):          # a changed word in a row that stays (the lawyer's notes): the element alone
        e = next(e for e in s.el if e['kind'] == 'quote' and 'Keep it factual' in e['text'])
        e['text'] = e['text'].replace('Keep it factual', 'Keep it plain')
    P.append(('Q1', 'a changed word in a row that stays', p_stay_word))

    def p_part(s):          # a line drawn in part, cut further than drawn_in_part.tsv says
        e = next(e for e in s.el if e['kind'] == 'quote' and len(e['text'].split()) > 8)
        c = s.cl[[x for x in e['claims'].split() if x.startswith('Q:')][0]]
        t = ' '.join(c['value'].split()[:-3])
        c['value'] = t; e['text'] = '"' + t + '"'; s.q[c['id'][2:]]['text'] = t
    P.append(('W', 'a line cut short', p_part))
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
