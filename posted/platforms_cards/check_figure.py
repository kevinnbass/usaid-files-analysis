"""check_figure.py: checks every element of these cards against its claims, the checked passages and the pages. Python only.

  python3 -I -B check_figure.py --data DATA [--control]

DATA is the data repository (DATA/usaid_files.sqlite, opened read-only: tables documents and pages). Reads elements.tsv, claims.tsv
and data/ beside this file. One line per rule; the run ends "CHECK PASS <n> elements" or "CHECK FAIL". The rules:
  V  every claim an element cites is in claims.tsv; every element cites one
  Q1 every quotation stands word for word inside the quotation of the checked passage it names (data/rows.tsv) or of the row of
     the published data release it names (data/released_rows.tsv), after folding (typographic quotation marks made plain, white
     space collapsed), on that row's file and page; a quotation in no row has an empty passage, a basis that says "word for word
     from the page", and is a line of data/page_words.tsv (same file, page and words) with its whose words
  Q2 and on that page (DATA table pages: the text layer or the reading of the page image)
  Q3 a quotation has at most 25 words
  Q4 every run in quotation marks in any element is the text of a quotation or page-words claim that element cites (or the page
     words of two pages that element cites, joined by a space: one sentence across a page break)
  S  a quotation of a passage that has a drawn_as (words the page prints struck through, or a page image read as pieces) stands
     inside ONE piece of it: a struck word is never drawn and a quotation never runs across one
  X  no count but the totals, the companies and the years; no share; no company said to act because USAID asked; none of the
     replaced wordings is drawn again, each of which said more than its page (OLD below: whose notes the YouTube notes are, the
     rule dated to 2024, the label "(GC/RLO)" over GC's FAQ, the Sudan line not in the e-mail's words, card 3's first source
     line without p. 6, Internews said to have carried out the Ukraine program, the report dated 2023, Internews called a media
     group, the conditional said as a fact); every wording that replaces one stands where it should (NEED below)
  R  no quotation drawn on these cards repeats words an earlier card draws (data/earlier_cards.tsv): neither holds the other, and
     they share no run of 8 words
  K  whose words: every quotation's whose_words is the column whose of its passage in data/rows.tsv, and a box's voice fits its words;
     "own words" stands only over a person's or a company's own e-mail, memo or guidance
  C  card 1's counts, recounted passage by passage from data/rows.tsv: totals, companies, years
  H  a year on every headline
  N  a name and a role stand on the page the claim gives, and rest on a line of the names table or on a checked row's actor_printed;
     a surname outside quotation marks stands only in a name element, a title, or an element that cites that name
  T  every file title drawn is the title on usaid.gov, whole
  D  every date's printed form stands on its page, inside its date line, and is the same day; a time drawn is the printed time;
     a date drawn always carries its day (a time alone fails); a date element draws its claim's date
  W2 page words that stand in no passage are on their page
  KW every line in the card's own words cites a card-words claim
  PR no pronoun for a person outside quotation marks
  P  no word outside quotation marks says anyone ordered, directed, tasked, ran, coordinated, funded or instructed anything
  U  no row id (M-0000, Q-000, P-000) and no folder name (words joined by an underscore) is drawn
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
YEAR = r'\b(2013|202[0-4])\b'
COMPANIES = ('Meta', 'Google', 'Twitter', 'Microsoft')
OWN_WORDS = ('usaid_email', 'usaid_memo', 'usaid_counsel', 'partner_email', 'company_email')
VOICE = {'usaid': lambda w: w in ('usaid_email', 'usaid_memo', 'usaid_draft', 'usaid_notes'),
         'counsel': lambda w: w == 'usaid_counsel', 'partner': lambda w: w == 'partner_email', 'company': lambda w: w == 'company_email'}


def tsv(p):
    with open(p, newline='', encoding='utf-8') as f:
        return list(csv.DictReader(f, delimiter='\t'))


def fold(t):
    for a, b in (('‘', "'"), ('’', "'"), ('“', '"'), ('”', '"'), ('–', '-'), ('—', '-'), ('​', ''), (' ', ' ')):
        t = t.replace(a, b)
    return re.sub(r'\s+', ' ', t).strip()


def bare(t):
    return re.sub(r'"[^"]*"', '""', t)


def day(t):
    m = re.search(r'\b([A-Za-z]{3})[A-Za-z]*\.? (\d{1,2}),? (\d{4})', t)
    mm = [i for i, n in enumerate(MONTHS, 1) if m and n.lower().startswith(m[1].lower())]
    return (int(m[3]), mm[0], int(m[2])) if mm else None


def hm(t):
    m = re.search(r'\b(\d{1,2}):(\d{2})(?::\d{2})? ?([AP]M)', t)
    return (int(m[1]), m[2], m[3]) if m else None


class State:
    def __init__(self, data):
        con = sqlite3.connect((Path(data) / 'usaid_files.sqlite').resolve().as_uri() + '?mode=ro', uri=True)
        self.titles = dict(con.execute('select id, title_on_usaid_gov from documents'))
        self.pages = {}
        for d, p, t in con.execute('select doc_id, page, text from pages'):
            self.pages.setdefault((d, int(p)), []).append(fold(t))
        con.close()
        self.rows = tsv(HERE / 'data' / 'rows.tsv')
        self.released = tsv(HERE / 'data' / 'released_rows.tsv')
        self.pwords = tsv(HERE / 'data' / 'page_words.tsv')
        self.people = tsv(HERE / 'data' / 'people.tsv')
        self.earlier = tsv(HERE / 'data' / 'earlier_cards.tsv')
        self.elements = tsv(HERE / 'elements.tsv')
        self.claims = tsv(HERE / 'claims.tsv')


def year_of(dates):
    ys = set()
    for d in dates:
        ys |= set(re.findall(r'\b(20[012]\d)\b', d))
        ys |= {'20' + y for y in re.findall(r'\b\d{1,2}/\d{1,2}/(\d{2})\b', d)}
    return ys


def recount(rows):
    """an independent recount, passage by passage: totals, years (one year printed by every row of the passage, else none), companies"""
    per = {}
    for r in rows:
        per.setdefault(r['passage'], []).append(r)
    want = {'n_pass': len(per), 'n_runs': len({r['run'] for r in rows}), 'n_docs': len({r['doc_id'] for r in rows})}
    for y in list(range(2013, 2025)) + ['none']:
        want[f'y_all_{y}'] = 0
    for c in COMPANIES:
        want['co_' + c] = 0
    seen = set()
    for rs in per.values():
        ys = [tuple(sorted(year_of([r['date_printed']]))) for r in rs]
        y = ys[0][0] if len(set(ys)) == 1 and len(ys[0]) == 1 else 'none'
        want[f'y_all_{y}'] = want.get(f'y_all_{y}', 0) + 1
        if y != 'none':
            seen.add(y)
        named = {c.strip() for r in rs for c in r['company'].split(';')}
        for c in COMPANIES:
            want['co_' + c] += c in named
    want.update({'y0': min(seen), 'y1': max(seen)})
    return want


TOTALS = ('n_pass', 'n_runs', 'n_docs', 'n_files', 'cards', 'y0', 'y1')
# X: wordings replaced because they said more than the page; any of these drawn again fails (outside quotation marks)
OLD = [(r"(?i)USAID's notes of a call", "card 1: whose notes (the file is headed \"Notes from USG Meeting with YouTube\"; no page says whose)"),
       (r"(?i)lawyers' rule of 2024", 'card 2: the rule dated to 2024 (drafted October 2023, light edits September 2024)'),
       (r'lawyers \(GC/RLO\)', "card 2: the label (GC/RLO) over the FAQ, which is GC's"),
       (r'(?i)falsely called them CIA', "card 2: the Sudan line not in the e-mail's words"),
       (r'Re: Trusted Partners, p\. 5(?!-)', "card 3: the source line without p. 6, on which the box's line rests"),
       (r'(?i)Internews carried out a USAID media program', "card 3: the program's sheet, written at its start, said as what was done"),
       (r'(?i)\b(19|20)\d\d report then faulted', 'card 3: a year for the report, which no page gives'),
       (r'(?i)a media group', 'card 5: Internews called a media group, which no page of the files does'),
       (r'(?i)with nothing new to ask', 'card 5: the conditional of the page said as a fact')]
NEED = [('1', 'heading', 'April 2023: notes of a U.S. government call with YouTube'),
        ('2', 'kicker', "Requests to Facebook in 2013 and 2022, and USAID's lawyers' rule as it stood in Sept. 2024"),
        ('2', 'label', "The rule by Sept. 27, 2024: USAID's lawyers (GC)"),
        ('2', 'cardwords', "The e-mail says a Facebook post had named 38 staff of USAID's partner Chemonics, with a picture, falsely accusing them of being CIA operatives, and that this put them in danger:"),
        ('3', 'source', 'Re: Trusted Partners, pp. 5-6'),
        ('3', 'cardwords', "Internews was the implementer of USAID's Media Program in Ukraine, set for 2018 to 2023."),
        ('3', 'cardwords', "Its report then faulted Meta's program. Meta cut its ties with Internews, a USAID adviser wrote in April 2024."),
        ('5', 'cardwords', 'Internews had faulted the program that lets chosen groups report posts to Meta.'),
        ('5', 'cardwords', 'If USAID asks nothing new, the risk is that')]


def words8(t):
    w = re.findall(r"[a-z0-9']+", fold(t).lower())
    return {tuple(w[i:i + 8]) for i in range(len(w) - 7)}


def check(s):
    bad = {k: [] for k in ('V', 'Q1', 'Q2', 'Q3', 'Q4', 'S', 'R', 'K', 'X', 'C', 'H', 'N', 'T', 'D', 'W2', 'KW', 'PR', 'P', 'U')}
    cl = {c['id']: c for c in s.claims}
    rows = {r['uid']: r for r in s.rows}
    rows.update({r['uid']: dict(r, drawn_as='') for r in s.released})
    pwq = {(w['document'], str(w['page']), fold(w['text'])): w['whose'] for w in s.pwords if w['whose']}

    def whose_of(c):
        if c['passage']:
            return rows.get(c['passage'], {}).get('whose', '')
        return pwq.get((c['document'], str(c['page']), fold(c['value'])), '')

    def page(c):
        return s.pages.get((c['document'], int(c['page'] or 0)), [])

    def pieces(r):
        return r['drawn_as'].split(' | ') if r.get('drawn_as') else [r['quote']]

    for c in s.claims:
        i, k = c['id'], c['kind']
        if k == 'quote' and not c['passage']:          # page words drawn as a quotation: in no row
            v = fold(c['value'])
            if 'word for word from the page' not in c['basis'] or not whose_of(c):
                bad['Q1'].append(f"{i}: a quotation in no row that is not a page-words line with its whose words")
            if not any(v in t for t in page(c)):
                bad['Q2'].append(f"{i}: not on {c['document']} p. {c['page']}")
            if len(v.split()) > 25:
                bad['Q3'].append(f'{i}: {len(v.split())} words')
        elif k == 'quote':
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
            if not day(c['value']):
                bad['D'].append(f"{i}: {c['value']!r} draws no day (a time alone is not a date)")
            if hm(c['value']) and hm(c['value']) != hm(c['where']):
                bad['D'].append(f"{i}: the time {c['value']!r} is not the printed {c['where']!r}")
        elif k == 'page':
            if not any(fold(c['value']) in t for t in page(c)):
                bad['W2'].append(f"{i}: not on {c['document']} p. {c['page']}")
        elif k == 'name':
            if not (c['basis'].startswith('NAMES line') or c['basis'].startswith('ROW ') or c['basis'].startswith('WAITING:')):
                bad['N'].append(f'{i}: no line of the names table and no waiting flag')
            if not any(fold(c['printed_as']) in t for t in page(c)):
                bad['N'].append(f"{i}: {c['printed_as']!r} not on {c['document']} p. {c['page']}")
            sur = next((p['surname'] for p in s.people if 'N:' + p['pid'] == i), '')
            plain = lambda t: re.sub('[^a-z]', '', t.lower())          # an e-mail address prints a surname without its hyphen and capitals
            if not sur or plain(sur) not in plain(c['printed_as']) or sur not in c['value']:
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

    # X: a count that is no total, no company and no year (a count by kind); a wording the record does not bear
    for i, c in cl.items():
        if c['kind'] == 'count' and i[2:] not in TOTALS and not i.startswith(('C:y_all_', 'C:co_')):
            bad['X'].append(f'{i}: a count that is neither a total, a company nor a year')
    for e in s.elements:
        if re.search(r'(?i)because USAID asked|at USAID.s request|\bX Corp|\bMusk\b|\d+ ?%|percent', bare(fold(e['text']))):
            bad['X'].append(f"{e['element']}: {e['text'][:60]!r}")
        for pat, what in OLD:
            if re.search(pat, bare(fold(e['text']))):
                bad['X'].append(f"{e['element']}: drawn again, {what}: {e['text'][:60]!r}")
    for card, kind, words in NEED:
        if not any(e['card'] == card and e['kind'] == kind and words in e['text'] for e in s.elements):
            bad['X'].append(f'card {card}: no {kind} holds {words[:60]!r}')

    sur = {p['surname'] for p in s.people}
    for e in s.elements:
        ids = e['claims'].split()
        for i in ids:
            if i not in cl:
                bad['V'].append(f"{e['element']}: {i}")
        if not ids:
            bad['V'].append(f"{e['element']}: no claim")
        cs = [cl[i] for i in ids if i in cl]
        qs = {fold(c['value']) for c in cs if c['kind'] in ('quote', 'page')}
        pw_ = [c for c in cs if c['kind'] == 'page' or (c['kind'] == 'quote' and not c['passage'])]
        qs |= {fold(a_['value'] + ' ' + b_['value']) for a_, b_ in zip(pw_, pw_[1:]) if a_['document'] == b_['document'] and int(b_['page']) == int(a_['page']) + 1}
        t, out = fold(e['text']), bare(fold(e['text']))
        kind = e['kind']
        for m in re.findall(r'"([^"]*)"', t):
            if m not in qs:
                bad['Q4'].append(f"{e['element']}: {m!r} has no quotation claim")
        if kind == 'quote':
            ww = e.get('whose_words', '')
            if not ww:
                bad['K'].append(f"{e['element']}: a quotation without whose_words")
            for c in cs:
                if c['kind'] == 'quote' and ww and whose_of(c) != ww:
                    bad['K'].append(f"{e['element']}: drawn as {ww}, but {c['passage'] or c['id']} is {whose_of(c)!r}")
        if kind == 'label':
            voice = e.get('whose_words', '')
            ws = [whose_of(c) for c in cs if c['kind'] == 'quote']
            if voice not in VOICE:
                bad['K'].append(f"{e['element']}: a box without its voice ({voice!r})")
            elif any(not VOICE[voice](w) for w in ws):
                bad['K'].append(f"{e['element']}: a box of the voice {voice} over words that are {sorted(set(ws))}")
            if 'own words' in t and any(w not in OWN_WORDS for w in ws):
                bad['K'].append(f"{e['element']}: {t!r} over words that are no one's own e-mail, chat or memo")
        if kind == 'headline' and not re.search(YEAR, t):
            bad['H'].append(f"{e['element']}: no year")
        if kind in ('headline', 'kicker') and re.search(r"\bUSAID\b", out) and kind == 'headline' and not re.search(YEAR, t):
            bad['H'].append(f"{e['element']}: USAID without a year")
        for n in sur:
            if re.search(r'(?<![\w-])' + re.escape(n) + r'\b', out) and kind not in ('source', 'subject', 'to'):
                if kind != 'name' and not any(c['kind'] == 'name' and n in c['value'] for c in cs):
                    bad['N'].append(f"{e['element']}: {n} outside a name element and with no name claim")
        if kind == 'name':
            ns = [c for c in cs if c['kind'] == 'name']
            if not ns or not all(c['value'] in e['text'] for c in ns):
                bad['N'].append(f"{e['element']}: does not draw its name claim")
            if any(c['basis'].startswith('WAITING:') for c in ns) and not e.get('waiting'):
                bad['N'].append(f"{e['element']}: a waiting name drawn without its flag")
        if kind == 'role':
            for c in cs:
                if c['kind'] == 'role' and c['value'] != e['text']:
                    bad['N'].append(f"{e['element']}: does not draw {c['value']!r}")
        if kind == 'source':
            for c in cs:
                if c['kind'] == 'title' and c['value'] not in e['text']:
                    bad['T'].append(f"{e['element']}: {c['value']!r} not drawn whole")
        if kind == 'date':
            for c in cs:
                if c['kind'] == 'date' and c['value'] != e['text']:
                    bad['D'].append(f"{e['element']}: draws {e['text']!r}, its claim says {c['value']!r}")
        if kind == 'cardwords' and not any(c['kind'] in ('card', 'fixed') for c in cs):
            bad['KW'].append(f"{e['element']}: the card's words without a card-words claim")
        m = re.search(PRON, out, re.I)
        if m:
            bad['PR'].append(f"{e['element']}: {m[0]!r}")
        m = re.search(ACTS, out, re.I)
        if m:
            bad['P'].append(f"{e['element']}: {m[0]!r}")
        if re.search(r'\b[EWQPM]-\d{3,4}\b|[A-Za-z]_[A-Za-z]', t):
            bad['U'].append(e['element'])
    # C: passages by kind and year, recounted
    want = recount(s.rows)
    want.update({'cards': len({e['card'] for e in s.elements}), 'n_files': len(s.titles)})
    for k, v in want.items():
        c = cl.get('C:' + k)
        if c and c['value'] != str(v):
            bad['C'].append(f"C:{k}: {c['value']}, recount {v}")
    for i, c in cl.items():
        if c['kind'] == 'count' and i[2:] not in want:
            bad['C'].append(f'{i}: a count with no recount')
    for k in [x for x in want if x.startswith('y_all_')]:
        if 'C:' + k not in cl:
            bad['C'].append(f'C:{k}: a year the recount finds and the card does not draw')
    for e in s.elements:
        if e['kind'] in ('kicker', 'headline', 'count_foot', 'pagenum', 'foot', 'count', 'year_count', 'co_count'):
            for i in e['claims'].split():
                if i.startswith('C:') and i in cl and not re.search(r'(?<!\d)' + re.escape(cl[i]['value']) + r'(?!\d)', e['text'].replace(',', '')):
                    bad['C'].append(f"{e['element']}: does not print {cl[i]['value']}")
    return bad


def el(s, kind, card, has=''):
    k, _, w = kind.partition(':')          # 'quote:usaid_chat' picks a quotation by whose words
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

    def row(s, u):
        return next(r for r in s.rows if r['uid'] == u)

    def repeat(s):
        s.earlier.append({'pack': 'planted', 'document': '', 'page': '', 'words': 'a lot of staff around the world to flag issues to the platforms'})

    def year_moved(s):
        next(r for r in s.rows if '2023' in r['date_printed'])['date_printed'] = 'Jan 1, 2021'

    def co_moved(s):
        next(r for r in s.rows if r['company'] == 'Meta')['company'] = 'Twitter'

    def lost_year(s):
        cm(s, 'C:y_all_none')['id'] = 'C:y_gone'

    def by_kind(s):
        s.claims.append({'id': 'C:n_takedowns', 'kind': 'count', 'value': '79', 'passage': '', 'document': '', 'page': '', 'where': '', 'printed_as': '', 'basis': 'kinds'})

    def back(new, old):           # one replaced wording drawn again in place of the wording that replaced it
        def f(s):
            hit = [e for e in s.elements if new in e['text']]
            assert len(hit) == 1, new
            hit[0]['text'] = hit[0]['text'].replace(new, old)
        return f

    def unflag(s):
        cm(s, 'N:zakem')['basis'] = ''

    return [
        ('Q1', "words from the page but outside the passage's quotation", lambda s: qboth(s, 'Q:room', 'Given this, it seems')),
        ('Q1', 'one word of a quotation altered', lambda s: qboth(s, 'Q:coer', "USAID's repeated pointed questions about the same program are viewed as coercive.")),
        ('Q1', 'a quotation pointed at another passage', setc('Q:comf', passage='M-1295')),
        ('Q2', 'a quotation pointed at another page', setc('Q:rule', page='3')),
        ('S', 'a quotation that joins the pieces of a page read in pieces', lambda s: qboth(s, 'Q:press', 'the purpose(s) and USAID? What level of aggregation')),
        ('Q3', 'a quotation run past 25 words', lambda s: qboth(s, 'Q:room', cm(s, 'Q:room')['value'] + ' word' * 10)),
        ('Q4', 'words in quotation marks that no claim carries', app('cardwords', '2', '', ' "take it down now"')),
        ('R', 'a quotation that repeats words an earlier card draws', repeat),
        ('K', "Facebook's words drawn as USAID's", sete('quote:company_email', '3', 'Q:four', whose_words='usaid_email')),
        ('K', 'a quotation without its whose_words', sete('quote:usaid_counsel', '5', 'Q:tread', whose_words='')),
        ('K', "a USAID lawyer's words in the box of a company", sete('label', '5', 'Q:tread', whose_words='company')),
        ('C', "a row's printed year changed", year_moved),
        ('C', 'a company changed in one row', co_moved),
        ('C', 'a year left out of the chart', lost_year),
        ('C', 'a count changed', setc('C:n_runs', value='1904')),
        ('C', 'the passages drawn as the rows', sete('count', '1', 'C:n_pass', text='1,904')),
        ('C', 'a count of a year changed', setc('C:y_all_2022', value='679')),
        ('X', 'a count by kind among the claims', by_kind),
        ('X', 'a company said to act because USAID asked', app('cardwords', '2', '', ' Facebook did it because USAID asked.')),
        ('X', 'a share', app('bar_label', '1', '', ', 62%')),
        ('H', 'a headline without its year', sete('headline', '5', '', text='A USAID lawyer')),
        ('N', 'a name without its table line', unflag),
        ('N', 'a role altered on the card', sete('role', '5', 'R:ayogu', text='General Counsel')),
        ('N', 'a role no page gives', setc('R:nealon', value='Director for Sudan')),
        ('N', 'a name altered by one letter', setc('N:luff', value='Sandra Luft', printed_as='Sandra Luft')),
        ('N', 'a surname drawn outside a name element', app('cardwords', '3', '', ' Copeland wrote it.')),
        ('T', 'a posted title shortened', setc('T:publication-105', value='FAQ on Communications')),
        ('D', 'a date changed by one day', setc('D:dsud', value='Aug. 17, 2022')),
        ('D', 'a date line no page prints', setc('D:d0305', where='Saturday, May 4, 2024')),
        ('KW', "the card's words without their claim", sete('cardwords', '3', '', claims='F:none')),
        ('PR', 'a pronoun for a person', app('cardwords', '2', '', ' She wrote it.')),
        ('P', 'USAID said to have directed it', app('label', '3', '', ': USAID directed it')),
        ('U', 'a row id drawn', app('cardwords', '3', '', ' (M-1045)')),
        ('U', 'a folder name drawn', app('bar_label', '1', '', ' platforms_cards')),
        ('V', 'an element without a claim', sete('label', '4', '', claims='')),
        ('X', "card 1: the second quotation's old heading drawn again", back('April 2023: notes of a U.S. government call with YouTube', "April 2023: USAID's notes of a call with YouTube")),
        ('X', "card 2: the old kicker drawn again", back("lawyers' rule as it stood in Sept. 2024", "lawyers' rule of 2024")),
        ('X', "card 2: the old label of the third box drawn again", back("USAID's lawyers (GC)", "USAID's lawyers (GC/RLO)")),
        ('X', "card 2: the old Sudan line drawn again", back("The e-mail says a Facebook post had named 38 staff of USAID's partner Chemonics, with a picture, falsely accusing them of being CIA operatives, and that this put them in danger:", "A Facebook post had named 38 staff of USAID's partner Chemonics, with a picture, and falsely called them CIA. It put them in danger, the e-mail says, and:")),
        ('X', "card 3: the old source line of the first box drawn again", back('Re: Trusted Partners, pp. 5-6', 'Re: Trusted Partners, p. 5')),
        ('X', "card 3: the old line on the Ukraine program drawn again", back("Internews was the implementer of USAID's Media Program in Ukraine, set for 2018 to 2023.", 'Internews carried out a USAID media program in Ukraine from 2018 to 2023.')),
        ('X', "card 3: the report's old year drawn again", back("Its report then faulted", "Its 2023 report then faulted")),
        ('X', "card 5: the old first line of the first box drawn again", back('Internews had faulted', 'Internews, a media group, had faulted')),
        ('X', "card 5: the old line before the warning drawn again", back('If USAID asks nothing new, the risk is that', 'With nothing new to ask, the risk is that')),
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
    base = {k: getattr(s, k) for k in ('elements', 'claims', 'rows', 'earlier', 'people')}
    for rule, what, f in P:
        for k, v in base.items():
            setattr(s, k, copy.deepcopy(v))
        f(s)
        r = check(s)[rule]
        hit += bool(r)
        print(f'control {rule}: {what}: ' + (f'reported ({r[0]})' if r else 'NOT REPORTED'))
    print(f'CONTROL {"PASS" if hit == len(P) else "FAIL"}: {hit} of {len(P)} changes reported')
    return 0 if hit == len(P) else 1


if __name__ == '__main__':
    sys.exit(main())
