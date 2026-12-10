"""check_figure.py: checks every element of these cards against its claims, the checked passages and the pages. Python only.

  python3 -I -B check_figure.py --data DATA [--control]

DATA is the data repository (DATA/usaid_files.sqlite, opened read-only: tables documents and pages). Reads elements.tsv, claims.tsv
and data/ beside this file. One line per rule; the run ends "CHECK PASS <n> elements" or "CHECK FAIL". The rules:
  V  every claim an element cites is in claims.tsv; every element cites one
  Q1 every quotation stands word for word inside the quotation of the checked passage it names (data/rows.tsv), after folding
     (typographic quotation marks made plain, white space collapsed), on that passage's file and page
  Q2 and on that page (DATA table pages: the text layer or the reading of the page image)
  Q3 a quotation has at most 25 words
  Q4 every run in quotation marks in any element is the text of a quotation or page-words claim that element cites
  K  whose words (elements.tsv column whose_words, on every element of kind quote): a quotation drawn as the NSC's own words
     (nsc_staff_own_email) is of a passage of kind said in an NSC staff member's e-mail; one drawn from the notes
     (notes_of_a_meeting) is of kind said in the notes of the meeting; one drawn as USAID's words or an invitation (usaid,
     invitation) is of a passage NOT of kind said; a quotation without whose_words fails; a label that says "in its own words" stands over
     quotations of kind said only, and a label that says "USAID's" over none of kind said
  C  every count equals its recount from data/rows.tsv, counted by runs of words (column run), never by rows; e-mails are one per
     file and sent line; the kicker and the foot print each count; a foot that calls the count "passages" holds only while the
     passages of those e-mails (column passage) are as many as their runs of words
  H  every headline carries a year (2021 to 2024); any headline or kicker that says "White House" carries one
  N  every name claim rests on a line of the names table (basis "NAMES line ..."), on a ruling that passed it as drawn (basis
     "RULED: ...", with what the page prints), or is flagged (basis "WAITING: ...", and every element that draws it has its
     waiting column filled); the name and the role stand on the page the claim gives (each part of
     a role between ", " on the page); a person's surname outside quotation marks stands only in a name element
  TG every company or body drawn as a tag is named inside the quotation the tag cites
  T  every file title drawn is the title on usaid.gov, whole
  D  every date's printed form stands on its page, inside its date line, and is the same day
  W2 page words that stand in no passage are on their page
  KW every line in the card's own words cites a card-words claim
  PR no pronoun for a person outside quotation marks
  P  no word outside quotation marks says anyone ordered, directed, tasked, ran, coordinated, funded or instructed anything
  U  no row id (W-0000, Q-000, P-000) and no folder name (words joined by an underscore) is drawn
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
ACTS = r'\b(ordered|orders|directed|directs|tasked|tasks|ran|coordinated|coordinates|funded|instructed)\b'
PRON = r'\b(he|she|him|her|his|hers)\b'
MONTHS = 'January February March April May June July August September October November December'.split()
MON = ['Jan.', 'Feb.', 'March', 'April', 'May', 'June', 'July', 'Aug.', 'Sept.', 'Oct.', 'Nov.', 'Dec.']
YEAR = r'\b202[1-4]\b'


def tsv(p):
    with open(p, newline='', encoding='utf-8') as f:
        return list(csv.DictReader(f, delimiter='\t'))


def fold(t):
    for a, b in (('‘', "'"), ('’', "'"), ('“', '"'), ('”', '"'), ('–', '-'), ('—', '-'), ('​', ''), (' ', ' ')):
        t = t.replace(a, b)
    return re.sub(r'\s+', ' ', t).strip()


def bare(t):
    return re.sub(r'"[^"]*"', '""', t)


def day(t):
    m = re.search(r'\b([A-Za-z]{3})[A-Za-z]*\.? (\d{1,2}),? (\d{4})', t)
    mm = [i for i, n in enumerate(MONTHS, 1) if m and n.lower().startswith(m[1].lower())]
    return (int(m[3]), mm[0], int(m[2])) if mm else None


class State:
    def __init__(self, data):
        con = sqlite3.connect((Path(data) / 'usaid_files.sqlite').resolve().as_uri() + '?mode=ro', uri=True)
        self.titles = dict(con.execute('select id, title_on_usaid_gov from documents'))
        self.pages = {}
        for d, p, t in con.execute('select doc_id, page, text from pages'):
            self.pages.setdefault((d, int(p)), []).append(fold(t))
        con.close()
        self.rows = tsv(HERE / 'data' / 'rows.tsv')
        self.people = tsv(HERE / 'data' / 'people.tsv')
        self.elements = tsv(HERE / 'elements.tsv')
        self.claims = tsv(HERE / 'claims.tsv')


def recount(rows, n_shown):
    em = [r for r in rows if r['form'] == 'e-mail, NSC']
    mails = {(r['doc_id'], r['date_printed']) for r in em}
    posted = {(r['doc_id'], r['date_printed']) for r in em if r['posted_pack_same_page'] != 'none'}
    ds = sorted(day(r['date_printed']) for r in em)
    dd = lambda d: f'{MON[d[1] - 1]} {d[2]}, {d[0]}'
    return {'n_emails': len(mails), 'n_writers': len({r['writer'] for r in em}), 'n_runs': len({r['run'] for r in em}), 'first': dd(ds[0]),
            'last': dd(ds[-1]), 'n_posted': len(posted), 'n_shown': n_shown, 'n_other': len(mails) - n_shown - len(posted)}


def check(s):
    bad = {k: [] for k in ('V', 'Q1', 'Q2', 'Q3', 'Q4', 'K', 'C', 'H', 'N', 'TG', 'T', 'D', 'W2', 'KW', 'PR', 'P', 'U')}
    cl = {c['id']: c for c in s.claims}
    rows = {r['uid']: r for r in s.rows}

    def page(c):
        return s.pages.get((c['document'], int(c['page'] or 0)), [])

    for c in s.claims:
        i, k = c['id'], c['kind']
        if k == 'quote':
            r = rows.get(c['passage'])
            v = fold(c['value'])
            if not r or not v or v not in fold(r['quote']):
                bad['Q1'].append(f"{i}: not inside the quotation of the checked passage {c['passage']}")
            elif c['document'] != r['doc_id'] or str(c['page']) != str(r['page']):
                bad['Q1'].append(f"{i}: not the passage's file and page")
            if not any(v in t for t in page(c)):
                bad['Q2'].append(f"{i}: not on {c['document']} p. {c['page']}")
            if len(v.split()) > 25:
                bad['Q3'].append(f'{i}: {len(v.split())} words')
        elif k == 'title':
            if s.titles.get(c['document']) != c['value']:
                bad['T'].append(f'{i}: not the posted title')
        elif k == 'date':
            pa = fold(c['printed_as'])
            if not pa or pa not in fold(c['where']) or not any(fold(c['where']) in t for t in page(c)):
                bad['D'].append(f"{i}: {c['printed_as']!r} not on its page in its date line")
            if day(c['printed_as']) != day(c['value']):
                bad['D'].append(f"{i}: {c['value']} is not the printed {c['printed_as']}")
        elif k == 'page':
            if not any(fold(c['value']) in t for t in page(c)):
                bad['W2'].append(f"{i}: not on {c['document']} p. {c['page']}")
        elif k == 'name':
            if not (c['basis'].startswith('NAMES line') or c['basis'].startswith('RULED:') or c['basis'].startswith('WAITING:')):
                bad['N'].append(f'{i}: no line of the names table, no ruling and no waiting flag')
            if not any(fold(c['printed_as']) in t for t in page(c)):
                bad['N'].append(f"{i}: {c['printed_as']!r} not on {c['document']} p. {c['page']}")
            sur = next((p['surname'] for p in s.people if 'N:' + p['pid'] == i), '')
            if not sur or sur not in c['printed_as'] or sur not in c['value']:
                bad['N'].append(f'{i}: the surname is not the printed one')
        elif k == 'role':
            if c['printed_as']:
                for part in c['value'].split(', '):
                    if not any(fold(part) in t for t in page(c)):
                        bad['N'].append(f"{i}: role part {part!r} not on {c['document']} p. {c['page']}")

    sur = {p['surname']: p for p in s.people}
    card_q = {}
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
        kind = e['kind']
        for m in re.findall(r'"([^"]*)"', t):
            if m not in qs:
                bad['Q4'].append(f"{e['element']}: {m!r} has no quotation claim")
        # K: whose words
        if kind == 'quote':
            card_q.setdefault(e['card'], []).append(e)
            ww = e.get('whose_words', '')
            WANT = {'nsc_staff_own_email': lambda r: r.get('kind') == 'said' and r.get('form') == 'e-mail, NSC',
                    'notes_of_a_meeting': lambda r: r.get('kind') == 'said' and r.get('form') == 'notes of a meeting',
                    'usaid': lambda r: r.get('kind') != 'said', 'invitation': lambda r: r.get('kind') != 'said'}
            if ww not in WANT:
                bad['K'].append(f"{e['element']}: a quotation without whose_words ({ww!r})")
            for c in (cs if ww in WANT else []):
                r = rows.get(c['passage'], {})
                if not WANT[ww](r):
                    bad['K'].append(f"{e['element']}: drawn as {ww}, but {c['passage']} is of kind {r.get('kind')} ({r.get('form')})")
        if kind == 'label':
            kinds = {rows.get(c['passage'], {}).get('kind') for c in cs if c['kind'] == 'quote'}
            if 'own words' in t and kinds - {'said'}:
                bad['K'].append(f"{e['element']}: {t!r} over words not of kind said")
            if "USAID's" in t and 'said' in kinds:
                bad['K'].append(f"{e['element']}: {t!r} over words of kind said")
        # H
        if kind == 'headline' and not re.search(YEAR, t):
            bad['H'].append(f"{e['element']}: no year")
        if kind in ('headline', 'kicker') and 'White House' in t and not re.search(YEAR, t):
            bad['H'].append(f"{e['element']}: White House without a year")
        # N
        for n in sur:
            if re.search(r'(?<![\w-])' + re.escape(n) + r'\b', out) and kind not in ('source', 'subject', 'to'):
                if kind not in ('name', 'to_name'):
                    bad['N'].append(f"{e['element']}: {n} outside a name element")
        if kind in ('name', 'to_name'):
            ns = [c for c in cs if c['kind'] == 'name']
            if not ns or not all(c['value'] in e['text'] for c in ns):
                bad['N'].append(f"{e['element']}: does not draw its name claim")
            if any(c['basis'].startswith('WAITING:') for c in ns) and not e.get('waiting') and kind == 'name':
                bad['N'].append(f"{e['element']}: a waiting name drawn without its flag")
        if kind == 'role':
            for c in cs:
                if c['kind'] == 'role' and c['value'] != e['text']:
                    bad['N'].append(f"{e['element']}: does not draw {c['value']!r}")
        # TG
        if kind == 'tag':
            if not any(fold(e['text']) in fold(c['value']) for c in cs if c['kind'] == 'quote'):
                bad['TG'].append(f"{e['element']}: {e['text']!r} is in no quotation it cites")
        # T
        if kind == 'source':
            for c in cs:
                if c['kind'] == 'title' and c['value'] not in e['text']:
                    bad['T'].append(f"{e['element']}: {c['value']!r} not drawn whole")
        if kind == 'date':
            for c in cs:
                if c['kind'] == 'date' and c['value'] != e['text']:
                    bad['D'].append(f"{e['element']}: draws {e['text']!r}, its claim says {c['value']!r}")
        # KW
        if kind == 'cardwords' and not any(c['kind'] == 'card' for c in cs):
            bad['KW'].append(f"{e['element']}: the card's words without a card-words claim")
        m = re.search(PRON, out, re.I)
        if m:
            bad['PR'].append(f"{e['element']}: {m[0]!r}")
        m = re.search(ACTS, out, re.I)
        if m:
            bad['P'].append(f"{e['element']}: {m[0]!r}")
        if re.search(r'\b[WQP]-\d{3,4}\b|[A-Za-z]_[A-Za-z]', t):
            bad['U'].append(e['element'])
    # C: counts by runs of words
    n_shown = sum(1 for e in s.elements if e['card'] == '1' and e['kind'] == 'date')
    want = recount(s.rows, n_shown)
    want.update({'cards': len({e['card'] for e in s.elements}), 'n_files': len(s.titles)})
    for k, v in want.items():
        c = cl.get('C:' + k)
        if c and c['value'] != str(v):
            bad['C'].append(f"C:{k}: {c['value']}, recount {v}")
    em = [r for r in s.rows if r['form'] == 'e-mail, NSC']
    n_pass = len({r['passage'] for r in em})
    for e in s.elements:
        if e['kind'] == 'count_foot' and 'passages' in e['text'] and n_pass != want['n_runs']:
            bad['C'].append(f"{e['element']}: says passages, but the e-mails hold {n_pass} passages and {want['n_runs']} runs of words")
    for e in s.elements:
        if e['kind'] in ('kicker', 'count_foot', 'pagenum', 'foot'):
            for i in e['claims'].split():
                if i.startswith('C:') and i in cl and cl[i]['value'] not in e['text']:
                    bad['C'].append(f"{e['element']}: does not print {cl[i]['value']}")
    return bad


def el(s, kind, card, has=''):
    k, _, w = kind.partition(':')          # 'quote:usaid' picks a quotation by whose words
    return next(e for e in s.elements if e['kind'] == k and (not w or e.get('whose_words') == w) and e['card'] == card and has in e['claims'])


def cm(s, i):
    return next(c for c in s.claims if c['id'] == i)


def plants():
    def setc(i, **kw):
        return lambda s: cm(s, i).update(kw)

    def sete(k_, card, has, **kw):
        return lambda s: el(s, k_, card, has).update(kw)

    def app(k_, card, has, words):
        def f(s):
            el(s, k_, card, has)['text'] += words
        return f

    def qboth(s, i, v):
        old = cm(s, i)['value']
        cm(s, i)['value'] = v
        for e in s.elements:
            e['text'] = e['text'].replace('"' + old + '"', '"' + v + '"')

    def twin(s):          # a second file prints the same run of words: counted by rows the number grows, by runs it does not
        r = dict(next(r for r in s.rows if r['form'] == 'e-mail, NSC'))
        r['uid'] = r['uid'] + 'b'
        s.rows.append(r)
        cm(s, 'C:n_runs')['value'] = str(sum(1 for x in s.rows if x['form'] == 'e-mail, NSC'))

    def twin_passage(s):  # the same run of words printed in a second file: one more passage, the same runs
        r = dict(next(r for r in s.rows if r['form'] == 'e-mail, NSC'))
        r['uid'], r['passage'] = r['uid'] + 'b', r['passage'] + 'b'
        s.rows.append(r)

    def unflag(s):
        cm(s, 'N:power')['basis'] = ''
        for e in s.elements:
            if 'N:power' in e['claims']:
                e['waiting'] = ''
    return [
        ('Q1', "a quotation from the page but outside its passage's quotation", lambda s: qboth(s, 'Q:q234gec', 'Thank you.')),
        ('Q1', 'one word of a quotation altered', lambda s: qboth(s, 'Q:q150h2', 'this is not a White House thing')),
        ('Q1', 'a quotation pointed at another passage', setc('Q:q086', passage='W-0380')),
        ('Q2', 'a quotation pointed at another page', setc('Q:q177', page='1')),
        ('Q3', 'a quotation run past 25 words', lambda s: qboth(s, 'Q:q234ab', cm(s, 'Q:q234ab')['value'] + ' word' * 4)),
        ('Q4', 'words in quotation marks that no claim carries', app('cardwords', '5', '', ' "the White House asked for it"')),
        ('K', "a passage not of kind said drawn as the NSC's own words", sete('quote:usaid', '2', 'Q:q234jig', whose_words='nsc_staff_own_email')),
        ('K', 'the invitation drawn as the NSC staff\'s own e-mail', sete('quote:invitation', '3', '', whose_words='nsc_staff_own_email')),
        ('K', "the notes drawn as an NSC e-mail", sete('quote:notes_of_a_meeting', '4', 'Q:q195bb', whose_words='nsc_staff_own_email')),
        ('K', 'a quotation without its whose_words', sete('quote:nsc_staff_own_email', '5', 'Q:q150a', whose_words='')),
        ('K', "USAID's words under a label that says the NSC's own words", sete('label', '2', 'Q:q234bil', text='The NSC, in its own words')),
        ('C', 'a count made by rows instead of runs of words', twin),
        ('C', 'a count changed', setc('C:n_emails', value='17')),
        ('C', 'a second passage of the same words, so that passages and runs differ under a foot that says passages', twin_passage),
        ('C', 'the kicker printing another number', sete('kicker', '1', '', text='17 e-mails of 8 NSC staff')),
        ('H', 'a headline with "the White House" and no year', sete('headline', '4', '', text="USAID's notes of its talk with the White House")),
        ('H', 'a headline without its year', sete('headline', '1', '', text='National Security Council staff, in their own e-mails')),
        ('N', 'a name without its table line, a ruling or a flag', unflag),
        ('N', 'a role altered on the card', sete('role', '1', 'R:devermont', text='Senior Advisor for Africa, National Security Council')),
        ('N', 'a role no page gives', setc('R:michel', value='Deputy National Security Advisor')),
        ('N', 'a name altered by one letter', setc('N:bucci', value='Anthony P. Buci III', printed_as='Buci, Anthony P. III EOP/NSC')),
        ('N', 'a surname drawn outside a name element', app('cardwords', '3', '', ' Maurer wrote it.')),
        ('TG', 'a company tag the quoted words do not name', sete('tag', '1', 'Q:q234tw', text='Meta')),
        ('T', 'a posted title shortened', setc('T:publication-150', value='Anthropic')),
        ('D', 'a date changed by one day', setc('D:d150', value='Feb. 9, 2024')),
        ('D', 'a date line no page prints', setc('D:d086', where='Date: Fri, Jan 12, 2024 at 1:34 PM')),
        ('W2', 'page words altered', setc('W:s150', value='Re: Anthropic and OpenAI')),
        ('KW', "the card's words without their claim", sete('cardwords', '5', '', claims='F:none')),
        ('PR', 'a pronoun for a person', app('cardwords', '5', '', ' She answered.')),
        ('P', 'the NSC said to have ordered it', app('label', '3', '', ': the NSC ordered it')),
        ('U', 'a row id drawn', app('cardwords', '3', '', ' (W-0353)')),
        ('U', 'a folder name drawn', app('legend', '1', '', ' white_house_cards')),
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
    e0, c0, w0 = s.elements, s.claims, s.rows
    for rule, what, f in P:
        s.elements, s.claims, s.rows = copy.deepcopy(e0), copy.deepcopy(c0), copy.deepcopy(w0)
        f(s)
        r = check(s)[rule]
        hit += bool(r)
        print(f'control {rule}: {what}: ' + (f'reported ({r[0]})' if r else 'NOT REPORTED'))
    print(f'CONTROL {"PASS" if hit == len(P) else "FAIL"}: {hit} of {len(P)} changes reported')
    return 0 if hit == len(P) else 1


if __name__ == '__main__':
    sys.exit(main())
