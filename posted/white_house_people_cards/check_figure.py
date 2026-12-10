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
  S  a quotation of a passage that has a drawn_as (words the page prints struck through, or a page image read as pieces) stands
     inside ONE piece of it: a struck word is never drawn and a quotation never runs across one
  R  no quotation drawn on these cards repeats words an earlier card draws (data/earlier_cards.tsv): neither holds the other, and
     they share no run of 8 words
  K  whose words (column whose_words of every quotation): one drawn as a person's own e-mail (own_email) is of a passage of kind
     said whose form is e-mail; one drawn from the notes (notes_of_a_meeting) is of kind said in the notes; one drawn as USAID's
     words (usaid) is NOT of kind said; a quotation without whose_words fails; a label that says "in its own words" stands over
     quotations of kind said only, and a label that says "USAID's" over none of kind said
  C  every count equals its recount from data/rows.tsv: persons, ranks and counts by runs of words (column run), never by rows or
     passages, of rows of kind said only, of the forms that are a person's own words (e-mail, notes of a meeting, press article);
     the top row's e-mails one per file and sent line; every count element, kicker, headline and foot prints its counts; a foot
     that calls the count "passages" holds only while those rows hold as many passages as runs
  H  every headline carries a year (2021 to 2024); any headline or kicker that says "White House" carries one
  N  every name claim rests on a line of the names table (basis "NAMES line ...") or is flagged (basis "WAITING: ...", and every
     element that draws it has its waiting column filled); the name and the role stand on the page the claim gives (each part of
     a role between ", " on the page); a person's surname outside quotation marks stands only in a name element or in an element
     that cites that person's name claim (a headline that names the person)
  TG every company or body drawn as a tag is named inside the quotation the tag cites, a quotation of that person's own rows;
     a red tag (kind tag) is a company or platform, a pale tag (kind tag_body) a body of government; no tag reads USAID, and
     no roster row carries a tag for the person's own office (NSC on a row whose role names the NSC)
  T  every file title drawn is the title on usaid.gov, whole
  D  every date's printed form stands on its page, inside its date line, and is the same day; a date element or a span draws its
     claims' dates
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
import re
import sqlite3
import sys
from pathlib import Path

csv.field_size_limit(10**9)
HERE = Path(__file__).resolve().parent
ACTS = r'\b(ordered|orders|directed|directs|tasked|tasks|ran|coordinated|coordinates|funded|instructed)\b'
PRON = r'\b(he|she|him|her|his|hers)\b'
MONTHS = 'January February March April May June July August September October November December'.split()
MON = ['Jan.', 'Feb.', 'March', 'April', 'May', 'June', 'July', 'Aug.', 'Sept.', 'Oct.', 'Nov.', 'Dec.']
YEAR = r'\b202[1-4]\b'
OWN = ('e-mail', 'notes of a meeting', 'press article')
FK = {'e-mail': 'e', 'notes of a meeting': 'n', 'press article': 'p'}


COMPANIES = {'Meta', 'FB', 'YouTube', 'Google', 'Google/YouTube', 'Twitter', 'Meduza', 'TV Rain'}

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
        self.earlier = tsv(HERE / 'data' / 'earlier_cards.tsv')
        self.elements = tsv(HERE / 'elements.tsv')
        self.claims = tsv(HERE / 'claims.tsv')


def recount(rows):
    """an independent recount: persons and their runs of words, kind said only, a person's own forms only"""
    per = {}
    for r in rows:
        if r['kind'] == 'said' and r['person'] and r['form'] in OWN:
            per.setdefault(r['person'], []).append(r)
    rk = sorted(per, key=lambda p: (-len({r['run'] for r in per[p]}), p))
    want = {}
    for i, p in enumerate(rk, 1):
        want[f'runs_{p}'] = len({r['run'] for r in per[p]})
        want[f'rank_{p}'] = i
        for f in OWN:
            n = len({r['run'] for r in per[p] if r['form'] == f})
            if n:
                want[f'form_{p}_{FK[f]}'] = n
    said = [r for r in rows if r['kind'] == 'said']
    own = [r for r in said if r['person'] and r['form'] in OWN]
    nr = lambda f: len({r['run'] for r in said if r['form'] == f})
    b = [r for r in said if r['person'] == 'berschinski' and r['form'] == 'e-mail']
    want.update({'n_persons': len(rk), 'n_runs': len({r['run'] for r in own}), 'n_pass': len({r['passage'] for r in own}),
                 'n_docs': len({r['doc_id'] for r in own}), 'top_runs': want.get(f'runs_{rk[0]}', 0) if rk else 0,
                 'n_relayed': nr('relayed, writer not named'), 'n_gloss': nr('glossary definition'), 'n_both': nr('notes, under both guests'),
                 'n_b_emails': len({(r['doc_id'], r['date_printed']) for r in b})})
    return want


def words8(t):
    w = re.findall(r"[a-z0-9']+", fold(t).lower())
    return {tuple(w[i:i + 8]) for i in range(len(w) - 7)}


def check(s):
    bad = {k: [] for k in ('V', 'Q1', 'Q2', 'Q3', 'Q4', 'S', 'R', 'K', 'C', 'H', 'N', 'TG', 'T', 'D', 'W2', 'KW', 'PR', 'P', 'U')}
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
            if r and r.get('drawn_as') and not any(v in fold(x) for x in r['drawn_as'].split(' | ')):
                bad['S'].append(f"{i}: not inside ONE piece of the drawn_as of {c['passage']} (a struck word or a join of pieces)")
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
            if not (c['basis'].startswith('NAMES line') or c['basis'].startswith('WAITING:')):
                bad['N'].append(f'{i}: no line of the names table and no waiting flag')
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

    # R: no drawn quotation repeats an earlier card's words
    early = [(fold(e['words']), words8(e['words']), e['pack']) for e in s.earlier]
    drawn_q = {i for e in s.elements if e['kind'] in ('quote', 'headline') for i in e['claims'].split() if i.startswith('Q:')}
    for i in sorted(drawn_q):
        c = cl.get(i)
        if not c:
            continue
        v, w8 = fold(c['value']), words8(c['value'])
        for ew, e8, pk in early:
            if v in ew or (len(ew) > 20 and ew in v) or (w8 & e8):
                bad['R'].append(f'{i}: repeats words of the earlier pack {pk}: {ew[:60]!r}')
                break

    sur = {p['surname']: p for p in s.people}
    tagq = {}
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
        if kind == 'quote':
            ww = e.get('whose_words', '')
            WANT = {'own_email': lambda r: r.get('kind') == 'said' and r.get('form') == 'e-mail',
                    'notes_of_a_meeting': lambda r: r.get('kind') == 'said' and r.get('form', '').startswith('notes'),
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
        if kind == 'headline' and not re.search(YEAR, t):
            bad['H'].append(f"{e['element']}: no year")
        if kind in ('headline', 'kicker') and 'White House' in t and not re.search(YEAR, t):
            bad['H'].append(f"{e['element']}: White House without a year")
        for n in sur:
            if re.search(r'(?<![\w-])' + re.escape(n) + r'\b', out) and kind not in ('source', 'subject', 'to', 'source_pages'):
                if kind not in ('name', 'to_name') and not any(c['kind'] == 'name' and n in c['value'] for c in cs):
                    bad['N'].append(f"{e['element']}: {n} outside a name element and with no name claim")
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
        if kind in ('tag', 'tag_body'):
            if not any(fold(e['text']) in fold(c['value']) for c in cs if c['kind'] == 'quote'):
                bad['TG'].append(f"{e['element']}: {e['text']!r} is in no quotation it cites")
            if (kind == 'tag') != (e['text'] in COMPANIES):
                bad['TG'].append(f"{e['element']}: {e['text']!r} drawn as {kind}, but it is {'a company' if e['text'] in COMPANIES else 'not a company'}")
            if e['text'].upper() == 'USAID':
                bad['TG'].append(f"{e['element']}: a USAID tag (every passage stands in USAID's files)")
            tagq.setdefault(e['card'], []).append(e)
        if kind in ('source', 'source_pages'):
            for c in cs:
                if c['kind'] == 'title' and kind == 'source' and c['value'] not in e['text']:
                    bad['T'].append(f"{e['element']}: {c['value']!r} not drawn whole")
        if kind == 'date':
            for c in cs:
                if c['kind'] == 'date' and c['value'] != e['text']:
                    bad['D'].append(f"{e['element']}: draws {e['text']!r}, its claim says {c['value']!r}")
        if kind == 'span':
            for c in cs:
                if c['kind'] == 'date' and c['value'] not in e['text']:
                    bad['D'].append(f"{e['element']}: does not draw {c['value']!r}")
        if kind == 'cardwords' and not any(c['kind'] in ('card', 'fixed') for c in cs):
            bad['KW'].append(f"{e['element']}: the card's words without a card-words claim")
        m = re.search(PRON, out, re.I)
        if m:
            bad['PR'].append(f"{e['element']}: {m[0]!r}")
        m = re.search(ACTS, out, re.I)
        if m:
            bad['P'].append(f"{e['element']}: {m[0]!r}")
        if re.search(r'\b[WQP]-\d{3,4}\b|[A-Za-z]_[A-Za-z]', t):
            bad['U'].append(e['element'])
    # TG, second half: a roster tag cites a quotation of the very person of its row
    cur = None; currole = ''
    for e in s.elements:
        if e['card'] != '1':
            continue
        if e['kind'] == 'rank':
            cur = next((i[len('C:rank_'):] for i in e['claims'].split() if i.startswith('C:rank_')), None); currole = ''
        if e['kind'] == 'role':
            currole = e['text']
        if e['kind'] in ('tag', 'tag_body') and e['text'] == 'NSC' and re.search(r'NSC|National Security Council', currole):
            bad['TG'].append(f"{e['element']}: a tag for the person's own office")
        if e['kind'] in ('tag', 'tag_body') and cur:
            for i in e['claims'].split():
                c = cl.get(i)
                if c and c['kind'] == 'quote' and rows.get(c['passage'], {}).get('person') != cur:
                    bad['TG'].append(f"{e['element']}: {e['text']!r} cites words of another person ({c['passage']})")
    # C: counts by runs of words, kind said only
    want = recount(s.rows)
    want.update({'cards': len({e['card'] for e in s.elements}), 'n_files': len(s.titles)})
    for k, v in want.items():
        c = cl.get('C:' + k)
        if c and c['value'] != str(v):
            bad['C'].append(f"C:{k}: {c['value']}, recount {v}")
    for i, c in cl.items():
        if c['kind'] == 'count' and i[2:] not in want:
            bad['C'].append(f'{i}: a count with no recount (a person or form that is not counted)')
    for e in s.elements:
        if e['kind'] == 'count_foot' and 'passages' in e['text'] and want['n_pass'] != want['n_runs']:
            bad['C'].append(f"{e['element']}: says passages, but the rows hold {want['n_pass']} passages and {want['n_runs']} runs of words")
        if e['kind'] in ('kicker', 'headline', 'count_foot', 'pagenum', 'foot', 'count', 'form_count', 'rank'):
            for i in e['claims'].split():
                if i.startswith('C:') and i in cl and not re.search(r'(?<!\d)' + re.escape(cl[i]['value']) + r'(?!\d)', e['text']):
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
        r = dict(next(r for r in s.rows if r['person'] == 'maurer'))
        r['uid'] = r['uid'] + 'b'
        s.rows.append(r)
        cm(s, 'C:runs_maurer')['value'] = str(sum(1 for x in s.rows if x['person'] == 'maurer' and x['kind'] == 'said'))

    def not_said(s):      # a row of another kind given to a person and counted as their own words: the card prints 3, the recount 2
        r = next(r for r in s.rows if r['kind'] != 'said')
        r['person'], r['form'] = 'michel', 'e-mail'
        cm(s, 'C:runs_michel')['value'] = str(len({x['run'] for x in s.rows if x['person'] == 'michel'}))

    def struck(s):        # a quotation that runs across a word the page prints struck through
        r = next(r for r in s.rows if r['uid'] == 'W-0561')
        r['drawn_as'] = "I'll jump on both the issue of Russian | disinfo in Slovakia and sanctions on corrupt Moldovan oligarchs"

    def repeat(s):        # a quotation that repeats words an earlier card draws
        s.earlier.append({'pack': 'planted', 'document': 'publication-140', 'page': '1', 'words': "I had a chat with my usual contact on Meta's security team"})

    def twin_passage(s):
        r = dict(next(r for r in s.rows if r['person'] == 'maurer'))
        r['uid'], r['passage'] = r['uid'] + 'b', r['passage'] + 'b'
        s.rows.append(r)

    def unflag(s):
        cm(s, 'N:power')['basis'] = ''

    def usaidtag(s):      # a tag reading USAID, its quotation naming USAID
        e = el(s, 'tag_body', '1', 'Q:t_r_rok')
        e['text'] = 'USAID'
        cm(s, 'Q:t_r_rok')['value'] += ' USAID'

    def nsctag(s):        # NSC drawn on the row of an NSC staffer, its quotation naming the NSC
        e = el(s, 'tag_body', '1', 'Q:t_r_rok')
        e['text'] = 'NSC'
        cm(s, 'Q:t_r_rok')['value'] += ' NSC'

    def othertag(s):      # a roster tag that cites another person's words
        e = el(s, 'tag_body', '1', 'Q:t_r_rok')
        e['claims'] = 'Q:t_m_twitter'
        e['text'] = 'Twitter'
    return [
        ('Q1', "a quotation from the page but outside its passage's quotation", lambda s: qboth(s, 'Q:m_take', 'Thanks, Rob')),
        ('Q1', 'one word of a quotation altered', lambda s: qboth(s, 'Q:y_same', "Josh indicated that that's essentially YouTube's view as well.")),
        ('Q1', 'a quotation pointed at another passage', setc('Q:m_down', passage='W-0560')),
        ('Q2', 'a quotation pointed at another page', setc('Q:m_anne', page='1')),
        ('Q3', 'a quotation run past 25 words', lambda s: qboth(s, 'Q:m_one', cm(s, 'Q:m_one')['value'] + ' word' * 10)),
        ('Q4', 'words in quotation marks that no claim carries', app('cardwords', '3', '', ' "the White House asked for it"')),
        ('S', 'a quotation that runs across a word the page prints struck through', struck),
        ('R', 'a quotation that repeats words an earlier card draws', repeat),
        ('K', "a passage not of kind said drawn as an official's own e-mail", sete('quote:usaid', '5', 'Q:n_tweak', whose_words='own_email')),
        ('K', 'USAID\'s paper drawn as the NSC\'s own words', sete('quote:usaid', '5', 'Q:n_paper2', whose_words='own_email')),
        ('K', 'a quotation without its whose_words', sete('quote:own_email', '3', 'Q:m_chat', whose_words='')),
        ('K', "USAID's words under a label that says the NSC's own words", sete('label', '5', 'Q:n_tweak', text='The NSC, in its own words')),
        ('C', 'a count made by rows instead of runs of words', twin),
        ('C', 'a row not of kind said counted as a person\'s own words', not_said),
        ('C', 'a count changed', setc('C:n_runs', value='53')),
        ('C', 'a rank changed', setc('C:rank_maurer', value='4')),
        ('C', 'a second passage of the same words, so that passages and runs differ under a foot that says passages', twin_passage),
        ('C', 'the headline printing another number', sete('headline', '1', '', text='11 White House staff of 2021 to 2024 speak in their own words. One NSC official holds 25 of the 52 passages.')),
        ('H', 'a headline with "the White House" and no year', sete('headline', '4', '', text='The White House on a call from YouTube')),
        ('H', 'a headline without its year', sete('headline', '2', '', text='Robert G. Berschinski, National Security Council: from Slovakia and Meta to a call from YouTube')),
        ('N', 'a name without its table line and without a flag', unflag),
        ('N', 'a role altered on the card', sete('role', '1', 'R:devermont', text='Senior Advisor for Africa, National Security Council')),
        ('N', 'a role no page gives', setc('R:michel', value='Deputy National Security Advisor')),
        ('N', 'a name altered by one letter', setc('N:green', value='Eric F. Grene', printed_as='Grene, Eric F. EOP/NSC')),
        ('N', 'a surname drawn outside a name element', app('cardwords', '3', '', ' Berschinski wrote it.')),
        ('TG', 'a company tag the quoted words do not name', sete('tag', '1', 'Q:t_m_twitter', text='Meta')),
        ('TG', "a roster tag that cites another person's words", othertag),
        ('TG', 'a body of government drawn as a red company tag', sete('tag_body', '1', 'Q:t_m_gec', kind='tag')),
        ('TG', 'a company drawn as a pale tag', sete('tag', '1', 'Q:t_m_twitter', kind='tag_body')),
        ('TG', 'a USAID tag', usaidtag),
        ('TG', "an NSC tag on an NSC staffer's row", nsctag),
        ('T', 'a posted title shortened', setc('T:publication-140', value='Slovakia')),
        ('D', 'a date changed by one day', setc('D:d0426', value='April 27, 2022')),
        ('D', 'a date line no page prints', setc('D:d0906', where='On Tue, Sep 7, 2022 at 11:09 AM Berschinski, Robert G. EOP/NSC')),
        ('W2', 'page words altered', setc('W:p2_120', value='mollifying value with the Russian population.')),
        ('KW', "the card's words without their claim", sete('cardwords', '3', '', claims='F:none')),
        ('PR', 'a pronoun for a person', app('cardwords', '3', '', ' He answered.')),
        ('P', 'the NSC said to have ordered it', app('label', '3', '', ': the NSC ordered it')),
        ('U', 'a row id drawn', app('cardwords', '3', '', ' (W-0560)')),
        ('U', 'a folder name drawn', app('legend', '1', '', ' white_house_cards')),
        ('V', 'an element without a claim', sete('label', '3', '', claims='')),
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
    e0, c0, w0, x0 = s.elements, s.claims, s.rows, s.earlier
    for rule, what, f in P:
        s.elements, s.claims, s.rows, s.earlier = copy.deepcopy(e0), copy.deepcopy(c0), copy.deepcopy(w0), copy.deepcopy(x0)
        f(s)
        r = check(s)[rule]
        hit += bool(r)
        print(f'control {rule}: {what}: ' + (f'reported ({r[0]})' if r else 'NOT REPORTED'))
    print(f'CONTROL {"PASS" if hit == len(P) else "FAIL"}: {hit} of {len(P)} changes reported')
    return 0 if hit == len(P) else 1


if __name__ == '__main__':
    sys.exit(main())
