"""check_figure.py: checks every element of these cards against its claims, the rows and the pages. Python only.

  python3 -I -B check_figure.py --data DATA [--control]

DATA is the data repository at release data-v1.2 (DATA/usaid_files.sqlite, opened read-only). Reads elements.tsv, claims.tsv and data/
beside this file. One line per rule; the run ends "CHECK PASS <n> elements" or "CHECK FAIL". The rules:
  V  every claim an element cites is in claims.tsv; every element cites one
  Q1 every quotation stands word for word inside its row's quotation (rows.quote or rows.quote2, as its claim says), after folding
     (typographic quotation marks made plain, white space collapsed); a quotation whose claim says page stands in no row: Q2 alone
  Q2 and on the page it names (table pages, the text layer or the reading of the page image)
  Q3 a quotation has at most 25 words; one (Q:vision) is drawn to the end of its clause, with the words that limit it: 32
  Q4 every run in quotation marks in any element is the text of a quotation that element cites
  G  every grade line and every mark prints the grade of the row it names, and the quotation beside it is of a row of that grade
  P  no word outside quotation marks says a proposed or discussed thing was done (the words: PAST below), in any element that rests
     on a quotation of such a row; and no element says anyone ordered, directed, ran or funded anything
  W  no element calls the words the White House's or the NSC's
  T  every file title drawn is the title on usaid.gov, whole
  D  every date with a printed form stands on its page in that form and is the same day
  N  a person's name outside quotation marks stands only in a name element; the name and
     the role stand on the page the claim gives
  PR no pronoun for a person
  B  every body named in the black column is spelled, part by part, inside a quotation, a posted title or page words its element cites
  W2 page words that stand in no row are on their page
  C  every count equals its recount
  U  no row id and no folder name (words joined by an underscore) is drawn
--control plants faults in memory, one at a time; each must be reported by its own rule.
"""
import argparse
import copy
import csv
import json
import re
import sqlite3
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
PAST = r'\b(did|built|launched|carried out|agreed|decided|approved|adopted|set up|implemented|established|put in place|began|ended|won|got)\b'
ACTS = r'\b(ordered|orders|directed|directs|ran|runs|funded|paid|tasked|commanded|told|instructed)\b'
PRON = r'\b(he|she|him|her|his|hers)\b'
MONTHS = 'January February March April May June July August September October November December'.split()

LONG = {'Q:vision': 32}


def tsv(p):
    with open(p, newline='', encoding='utf-8') as f:
        return list(csv.DictReader(f, delimiter='\t'))


def fold(t):
    for a, b in (('‘', "'"), ('’', "'"), ('“', '"'), ('”', '"'), ('–', '-'), ('—', '-'), ('​', '')):
        t = t.replace(a, b)
    return re.sub(r'\s+', ' ', t).strip()


def bare(t):
    return re.sub(r'"[^"]*"', '""', t)


def day(t):
    m = re.search(r'(\d{1,2})/(\d{1,2})/(\d{4})', t)
    if m:
        return int(m[3]), int(m[1]), int(m[2])
    m = re.search(r'\b([A-Za-z]{3})[A-Za-z]*\.? (\d{1,2}), (\d{4})', t)
    if not m:
        return None
    mm = [i for i, n in enumerate(MONTHS, 1) if n.lower().startswith(m[1].lower()[:3])]
    return (int(m[3]), mm[0], int(m[2])) if mm else None


class State:
    def __init__(self, data):
        con = sqlite3.connect((Path(data) / 'usaid_files.sqlite').resolve().as_uri() + '?mode=ro', uri=True)
        self.titles = dict(con.execute('select id, title_on_usaid_gov from documents'))
        self.rows = {r[0]: r for r in con.execute('select uid, doc_id, page, grade, quote, quote2, quote2_page from rows')}
        self.pages = {}
        for d, p, t in con.execute('select doc_id, page, text from pages'):
            self.pages.setdefault((d, int(p)), []).append(fold(t))
        con.close()
        self.elements = tsv(HERE / 'elements.tsv')
        self.claims = tsv(HERE / 'claims.tsv')
        self.people = tsv(HERE / 'data' / 'people.tsv')
        self.words = json.loads((HERE / 'data' / 'cards.json').read_text(encoding='utf-8'))['grade_words']


def check(s):
    bad = {k: [] for k in ('V', 'Q1', 'Q2', 'Q3', 'Q4', 'G', 'P', 'W', 'T', 'D', 'N', 'PR', 'B', 'W2', 'C', 'U')}
    cl = {c['id']: c for c in s.claims}

    def page(c):
        return s.pages.get((c['document'], int(c['page'] or 0)), [])

    for c in s.claims:
        i, k = c['id'], c['kind']
        if k == 'quote':
            whole = c['where'] == 'page' and not c['passage']
            r = s.rows.get(c['passage'])
            src = fold(str(r[5 if c['where'] == 'quote2' else 4] or '')) if r else ''
            v = fold(c['value'])
            if whole:
                pass
            elif not v or v not in src:
                bad['Q1'].append(f"{i}: not inside the quotation of row {c['passage']}")
            elif c['document'] != r[1] or str(c['page']) != str(r[6] if c['where'] == 'quote2' else r[2]):
                bad['Q1'].append(f'{i}: not the row\'s file and page')
            if not any(v in t for t in page(c)):
                bad['Q2'].append(f"{i}: not on {c['document']} p. {c['page']}")
            if len(v.split()) > LONG.get(i, 25):
                bad['Q3'].append(f'{i}: {len(v.split())} words')
        elif k == 'grade':
            if s.words[s.rows[c['passage']][3]] != c['value']:
                bad['G'].append(f"{i}: the row's grade is {s.rows[c['passage']][3]}")
        elif k == 'title':
            if s.titles.get(c['document']) != c['value']:
                bad['T'].append(f'{i}: not the posted title')
        elif k == 'date':
            if c['printed_as']:
                if not any(fold(c['printed_as']) in t for t in page(c)):
                    bad['D'].append(f"{i}: {c['printed_as']!r} not on its page")
                if day(c['printed_as']) != day(c['value']):
                    bad['D'].append(f"{i}: {c['value']} is not the printed {c['printed_as']}")
            else:
                bad['D'].append(f'{i}: no printed form')
        elif k == 'page':
            if not any(fold(c['value']) in t for t in page(c)):
                bad['W2'].append(f"{i}: not on {c['document']} p. {c['page']}")
        elif k in ('name', 'role'):
            rule = 'N'
            if not any(fold(c['printed_as']) in t for t in page(c)):
                bad[rule].append(f"{i}: {c['printed_as']!r} not on {c['document']} p. {c['page']}")
            if k == 'name' and c['printed_as'] not in c['value']:
                bad['N'].append(f'{i}: {c["value"]} is not the name as printed')

    lasts = {p['name'].split()[-1] for p in s.people}
    card_q, card_g = {}, {}
    for e in s.elements:
        ids = e['claims'].split()
        for i in ids:
            if i not in cl:
                bad['V'].append(f"{e['element']}: {i}")
        if not ids:
            bad['V'].append(f"{e['element']}: no claim")
        cs = [cl[i] for i in ids if i in cl]
        qs = {fold(c['value']) for c in cs if c['kind'] in ('quote', 'page')}
        t, out = fold(e['text']), bare(fold(e['text']))
        for m in re.findall(r'"([^"]*)"', t):
            if e['kind'] != 'source' and m not in qs:
                bad['Q4'].append(f"{e['element']}: {m!r} has no quotation claim")
        if e['kind'] in ('mark', 'grade'):
            gs = [c for c in cs if c['kind'] == 'grade']
            for c in gs:
                if not re.search(rf"\b{s.words[s.rows[c['passage']][3]]}\b", t):
                    bad['G'].append(f"{e['element']}: {t!r}, but the row's grade is {s.words[s.rows[c['passage']][3]]}")
                card_g.setdefault(e['card'], set()).add(c['passage'])
            if not gs:
                bad['G'].append(f"{e['element']}: no grade claim")
        for c in cs:
            if c['kind'] == 'quote' and c['passage']:
                card_q.setdefault(e['card'], set()).add(c['passage'])
        if e['kind'] not in ('mark', 'grade', 'legend', 'key', 'source', 'name', 'body'):
            g = {s.rows[c['passage']][3] for c in cs if c['kind'] in ('quote', 'grade') and c['passage'] in s.rows}
            m = re.search(PAST, out, re.I)
            if m and g & {'C_proposed', 'D_discussed'}:
                bad['P'].append(f"{e['element']}: {m[0]!r}")
            m = re.search(ACTS, out, re.I)
            if m:
                bad['P'].append(f"{e['element']}: {m[0]!r}")
        if re.search(r"(White House|NSC|National Security Council)('s)? (said|says|wrote|writes|words|paper|memo)\b", out) and "not the White House's" not in out:
            bad['W'].append(f"{e['element']}: {out!r}")
        for n in lasts:
            if re.search(r'\b' + re.escape(n) + r'\b', out) and e['kind'] != 'source':
                if e['kind'] != 'name':
                    bad['N'].append(f"{e['element']}: {n} outside a name element")
                elif not {'name', 'role'} <= {c['kind'] for c in cs}:
                    bad['N'].append(f"{e['element']}: no name and role claim")
        if e['kind'] == 'name':
            for c in cs:
                if c['value'] not in e['text']:
                    bad['N'].append(f"{e['element']}: does not draw {c['value']!r}")
        if e['kind'] == 'source':
            for c in cs:
                if c['value'] not in e['text']:
                    bad['T' if c['kind'] == 'title' else 'D'].append(f"{e['element']}: {c['value']!r} not drawn whole")
        if re.search(PRON, out, re.I):
            bad['PR'].append(f"{e['element']}: {re.search(PRON, out, re.I)[0]!r}")
        if re.search(r'\b[xr]\d_\d\d-|\w_\w', t):
            bad['U'].append(e['element'])
        if e['kind'] == 'body':
            src = [fold(c['value']).lower() for c in cs if c['kind'] in ('quote', 'title', 'page')]
            for part in t.split(', '):
                if not any(part.lower() in v for v in src):
                    bad['B'].append(f"{e['element']}: {part} in no words it cites")
    for c in card_q:
        for u in card_q[c] - card_g.get(c, set()):
            bad['G'].append(f'card {c}: words of {u} without a grade')
    one = card_g.get('1', set())
    want = {'C:n_docs': len({s.rows[u][1] for u in one}), 'C:n_quotes': sum(1 for e in s.elements if e['card'] == '1' and e['kind'] == 'quote'),
            'C:cards': len({e['card'] for e in s.elements}), 'C:n_files': len(s.titles)}
    for i, n in want.items():
        if cl.get(i, {}).get('value') != str(n):
            bad['C'].append(f"{i}: {cl.get(i, {}).get('value')}, recount {n}")
    for e in s.elements:
        if e['kind'] in ('kicker', 'pagenum', 'foot'):
            for i in e['claims'].split():
                word = {'C:n_docs': ' papers', 'C:n_quotes': ' quotations'}.get(i, '')
                if i.startswith('C:') and not re.search(rf"\b{cl[i]['value']}{word}\b", e['text']):
                    bad['C'].append(f"{e['element']}: does not print {cl[i]['value']}")
    return bad


def el(s, kind, card='1', has=''):
    return next(e for e in s.elements if e['kind'] == kind and e['card'] == card and has in e['claims'])


def cm(s, i):
    return next(c for c in s.claims if c['id'] == i)


def plants():
    def setc(i, **kw):
        return lambda s: cm(s, i).update(kw)

    def sete(kind, card, has, **kw):
        return lambda s: el(s, kind, card, has).update(kw)

    def app(kind, card, has, words):
        def f(s):
            e = el(s, kind, card, has)
            e['text'] += words
        return f

    def qboth(s, i, v):
        old = cm(s, i)['value']
        cm(s, i)['value'] = v
        for e in s.elements:
            e['text'] = e['text'].replace('"' + old + '"', '"' + v + '"')
    return [
        ('Q1', "a quotation from the page but outside its row's quotation", lambda s: qboth(s, 'Q:fringe_s', 'the reach risk scale also neglects considerations')),
        ('Q1', 'one word of a quotation altered', lambda s: qboth(s, 'Q:incl_us', 'multiple countries excluding the United States')),
        ('Q1', 'a quotation pointed at another row', setc('Q:policy', passage='x1_24-072')),
        ('Q2', 'a quotation pointed at another page', setc('Q:organic', page='10')),
        ('Q3', 'a quotation run past 25 words', lambda s: qboth(s, 'Q:decide', cm(s, 'Q:decide')['value'] + ' word' * 10)),
        ('Q4', 'words in quotation marks that no quotation claim carries', app('lead', '1', 'Q:partner', ' "the White House ordered it"')),
        ('G', 'a proposed row drawn as done (the mark)', sete('mark', '1', 'G:x2_03-a015', text='done')),
        ('G', 'a proposed row drawn as done (the grade line)', sete('grade', '3', 'G:r1_25-001', text='In the record: done.')),
        ('G', 'a grade claim changed', setc('G:x1_10-086', value='done')),
        ('G', 'a grade line taken off a card', lambda s: s.elements.remove(el(s, 'grade', '3'))),
        ('P', 'a proposal worded as carried out', app('limit', '4', '', ' The companies agreed.')),
        ('P', 'a headline that says the thing was adopted', sete('headline', '2', '', text='The Deputies Committee adopted the policy')),
        ('P', 'the White House said to have ordered', app('headline', '1', '', ', and the White House ordered it')),
        ('W', "USAID's words called the White House's", app('label', '5', '', '. The White House said')),
        ('T', 'a posted title shortened', lambda s: (setc('T:batch-2-066', value='Deputies Committee Briefer')(s))),
        ('T', 'a posted title shortened on the card only', sete('source', '3', '', text='Summary of Conclusions, p. 2')),
        ('D', 'a date changed by one day', setc('D:mar1', value='March 2, 2022')),
        ('D', 'a date no page prints', setc('D:feb7', printed_as='')),
        ('N', 'a role altered on the card', sete('name', '4', 'N:chelius', text='Michael Chelius, Division Chief, USAID Asia Bureau')),
        ('Q1', 'a quotation pointed at no row', setc('Q:vision', passage='')),
        ('Q2', 'words of the later paper altered', lambda s: qboth(s, 'Q:suite', 'The President pulled it down')),
        ('N', 'a name drawn in another line', app('limit', '3', '', ' It is Zakem who writes.')),
        ('N', 'a name altered by one letter', lambda s: (setc('N:willis', value='Garth Wills', printed_as='Garth Wills')(s))),
        ('N', 'a role no page gives', setc('R:coleman', printed_as='Administrator of everything')),
        ('PR', 'a pronoun for a person', app('limit', '4', '', ' She wrote again.')),
        ('B', 'a body misspelled', sete('body', '1', 'T:batch-2-066', text='Deputy Committee')),
        ('B', 'a body that no cited words name', sete('body', '1', 'T:publication-043', text='National Security Council')),
        ('W2', 'page words altered', setc('W:responses', value="USAID's Orders from the NSC")),
        ('W2', 'page words pointed at another page', setc('W:wh_nsc', page='2')),
        ('C', 'a count changed', setc('C:n_docs', value='13')),
        ('C', 'the count of quotations changed on the card', sete('kicker', '1', '', text='12 papers, 13 quotations')),
        ('U', 'a row id drawn', app('limit', '3', '', ' (r1_25-001)')),
        ('U', 'a folder name drawn', app('lead', '1', 'Q:wh_tie', ' midterms_email_oct_7_2022')),
        ('V', 'an element without a claim', sete('label', '2', '', claims='')),
    ]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--data', required=True)
    ap.add_argument('--control', action='store_true')
    a = ap.parse_args()
    s = State(a.data)
    if not a.control:
        bad = check(s)
        for k, v in bad.items():
            print(f'{k}: ' + ('ok' if not v else f'{len(v)} faults'))
            for x in v:
                print('   ', x)
        n = sum(map(len, bad.values()))
        print(f'CHECK PASS {len(s.elements)} elements' if not n else 'CHECK FAIL')
        return 1 if n else 0
    hit, P = 0, plants()
    e0, c0 = s.elements, s.claims
    for rule, what, f in P:
        s.elements, s.claims = copy.deepcopy(e0), copy.deepcopy(c0)
        f(s)
        r = check(s)[rule]
        hit += bool(r)
        print(f'control {rule}: {what}: ' + (f'reported ({r[0]})' if r else 'NOT REPORTED'))
    print(f'CONTROL {"PASS" if hit == len(P) else "FAIL"}: {hit} of {len(P)} changes reported')
    return 0 if hit == len(P) else 1


if __name__ == '__main__':
    sys.exit(main())
