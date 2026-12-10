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
  X  no count but the number of cards and of files; no share; no count by agency, kind or year
  R  no quotation drawn on these cards repeats words an earlier card draws (data/earlier_cards.tsv): neither holds the other, and
     they share no run of 8 words
  K  whose words: every quotation's whose_words is the column whose of its passage in data/rows.tsv, and a box's voice fits its words;
     "own words" stands only over a person's or a company's own e-mail, memo or guidance
  C  the number of cards and of files, recounted
  HW no claim rests on a held row or on a row still waiting for its page image (data/held_waiting.tsv), and no such row id is drawn
  IC "IC" is glossed as the intelligence community only on a line whose claim gives a page that prints "intelligence community"
  DEF no Defense, CIA, FBI or Justice Department name is drawn, in or out of quotation marks
  H  a year on every headline
  N  a name and a role stand on the page the claim gives, and rest on a line of the names table or on a checked row's actor_printed;
     (or a "PAGE:" basis that quotes the page); a surname outside quotation marks stands only in a name element, a title, or an
     element that cites that name
  T  every file title drawn is the title on usaid.gov, whole
  D  every date's printed form stands on its page, inside its date line, and is the same day; a time drawn is the printed time;
     a date drawn always carries its day (a time alone fails); a date element draws its claim's date; a date the page prints in
     figures (10/31/2022) has no date line and stands on its page as printed
  W2 page words that stand in no passage are on their page
  KW every line in the card's own words cites a card-words claim
  PR no pronoun for a person outside quotation marks
  P  no word outside quotation marks says anyone ordered, directed, tasked, ran, coordinated, funded or instructed anything
  U  no row id (N-0000, Q-000, P-000) and no folder name (words joined by an underscore) is drawn
  OC the keepers' check of the first build of these cards: each of its changes 1 to 12 stands on its card as a run of elements in the
     order drawn, and the replaced wording stands nowhere; D1: the two rows the keepers hold for their agency (N-0247, N-0173) are not
     in data/rows.tsv (data/held_waiting.tsv keeps them)
  Rule R gives way for one quotation the keepers' check asks to be drawn though an earlier pack drew it (Q:summit, the gdi_cards pack).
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
YEAR = r'\b(202[1-4])\b'
OWN_WORDS = ('usaid_email', 'usaid_memo', 'odni_email', 'unnamed_email')
VOICE = {'usaid': lambda w: w in ('usaid_email', 'usaid_memo', 'unnamed_email'), 'notes': lambda w: w == 'usaid_notes',
         'odni': lambda w: w == 'odni_email'}
DEFENSE = r'\b(DoD|DOD|Defense|Defence|Pentagon|SOCOM|CENTCOM|INDOPACOM|MISO|CIA|FBI|DOJ|Justice Department|Department of Justice)\b'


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
        self.hw = tsv(HERE / 'data' / 'held_waiting.tsv')
        self.elements = tsv(HERE / 'elements.tsv')
        self.claims = tsv(HERE / 'claims.tsv')


def numdate(t):
    m = re.search(r'\b(\d{1,2})/(\d{1,2})/(\d{4})\b', t)
    return (int(m[3]), int(m[1]), int(m[2])) if m else None


TOTALS = ('n_files', 'cards')
R_ALLOWED = {'Q:summit': 'gdi_cards'}          # drawn at the keepers' word (their check of these cards, change 8), though gdi_cards drew it
OUT_OF_ROWS = ('N-0247', 'N-0173')          # D1: held by the keepers for their agency; never in data/rows.tsv
MAST = 'The USAID Files · USAID, the intelligence community and DHS, 2022 to 2024'
MAST0 = 'The USAID Files · USAID and the intelligence community, 2022 to 2024'
T138 = 'Introduction at USAID on Democracy'
B002 = 'Briefer: Information Resilience Council Agency Kick-Off Meeting (Final)'
ODNI = '"Office of the Director of National Intelligence"'
# (change, card, the run drawn now, the run of the first build, the run that must stand nowhere)
OC = [('1', c, [MAST], [MAST0], [MAST0]) for c in '12345'] + [
    ('2', '1', ["USAID's files on the intelligence community and DHS, in the order written, 2022 to 2024"],
     ["USAID's files on the intelligence community, in the order written, 2022 to 2024"], None),
    ('3', '1', ['A writer whose name is blacked out, signing ', ODNI, ', to a Meta director about two USAID officials'],
     ['A writer whose name is blacked out, signing ', ODNI, ', to two USAID officials'], None),
    ('4', '2', ['Vera Zakem', " had written to those coming to a meeting with DA Coleman on the Agency's efforts to address disinformation. The answer from Security:"],
     ['Vera Zakem', " had invited offices to a meeting with DA Coleman on the Agency's efforts against disinformation. The answer from Security:"], None),
    ('5', '2', ['Feb. 2023: topline notes of a call', 'Sent by ', 'Shannon Maguire,', 'Senior Media Advisor, Europe & Eurasia Bureau', ' · ', 'Feb. 1, 2023'],
     ['Feb. 2023: topline notes of a call', 'Shannon Maguire,', 'Senior Media Advisor, Europe & Eurasia Bureau', ' · ', 'Feb. 1, 2023'], None),
    ('6', '3', ['The signature: a blacked-out name and two blacked-out lines, then', ODNI], ['The signature: a blacked-out name, then', ODNI], None),
    ('7', '3', ['June 2022: the same signature line, an introduction to the Global Disinformation Index'],
     ['June 2022: the same signature, an introduction to the Global Disinformation Index'], None),
    ('8', '3', ['Aug. 2, 2022', 'the Global Disinformation Index writes to both of a recent call and sends a concept note.', 'Sept. 26, 2022', ', ', 'Vera Zakem',
                ' to ', 'Johnny Walsh', ' on the note:', '"This is not what we need right now at all."', 'Feb. 13, 2023', ', to the Index:',
                '"this will need to wait until after the Summit for Democracy"', T138 + ', pp. 1, 14, 25, 42'],
     ['Aug. 2, 2022', 'the Global Disinformation Index writes to both of a recent call and sends a concept note.', T138 + ', p. 1 · ' + T138 + ', p. 14'], None),
    ('9', '4', ["USAID's Information Resilience Council, 2022: a memo, an e-mail on a chat, an e-mail thread"],
     ["USAID's Information Resilience Council, 2022: a briefer, a chat's notes, an e-mail thread"], None),
    ('10', '4', ["July 2022: an information memo for the Administrator, a USAID paper's own words"],
     ["June 2022: the briefer for the Council's kick-off, a USAID paper's own words"], None),
    ('11', '4', ['From ', 'Johnny Walsh,', 'DDI/DAA', ' · dated ', 'July 11, 2022', ' · on setting up a USAID body to lead on disinformation'],
     ['Approved ', 'June 16, 2022'], None),
    ('11', '4', [B002 + ', Tab 1, pp. 11, 14'], [B002 + ', pp. 14-15'], None),
    ('12', '4', ["writes of the Administrator's note", '"regarding a potential presentation on the Information Resilience Council at the next ACVFA meeting"'],
     ['asks about a presentation', '"regarding a potential presentation on the Information Resilience Council at the next ACVFA meeting"'], None)]


def runs_at(seq, run):
    return [i for i in range(len(seq) - len(run) + 1) if seq[i:i + len(run)] == run]


def words8(t):
    w = re.findall(r"[a-z0-9']+", fold(t).lower())
    return {tuple(w[i:i + 8]) for i in range(len(w) - 7)}


def check(s):
    bad = {k: [] for k in ('V', 'Q1', 'Q2', 'Q3', 'Q4', 'S', 'R', 'K', 'X', 'C', 'HW', 'IC', 'DEF', 'H', 'N', 'T', 'D', 'W2', 'KW', 'PR', 'P', 'U', 'OC')}
    # OC: the keepers' check of the first build: every change stands; the replaced wording stands nowhere; D1
    seqs = {c: [e['text'] for e in s.elements if e['card'] == c] for c in '12345'}
    for ch, card, now, first, never in OC:
        if not runs_at(seqs[card], now):
            bad['OC'].append(f'change {ch}: card {card} does not draw {" | ".join(now)[:90]!r}')
        for c in '12345':
            if runs_at(seqs[c], never or first):
                bad['OC'].append(f'change {ch}: card {c} draws the replaced wording {" | ".join(never or first)[:90]!r}')
    for r in s.rows:
        if r['uid'] in OUT_OF_ROWS:
            bad['OC'].append(f"D1: data/rows.tsv holds {r['uid']}, held by the keepers for its agency")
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
            if not c['where'] and numdate(pa):          # printed in figures: no date line; the printed form stands on its page
                if not any(pa in t for t in page(c)):
                    bad['D'].append(f"{i}: {c['printed_as']!r} not on its page")
                if numdate(pa) != day(c['value']):
                    bad['D'].append(f"{i}: {c['value']} is not the printed {c['printed_as']}")
            elif not pa or pa not in fold(c['where']) or not any(fold(c['where']) in t for t in page(c)):
                bad['D'].append(f"{i}: {c['printed_as']!r} not on its page in its date line")
            if not (not c['where'] and numdate(pa)) and day(c['printed_as']) != day(c['value']):
                bad['D'].append(f"{i}: {c['value']} is not the printed {c['printed_as']}")
            if not day(c['value']):
                bad['D'].append(f"{i}: {c['value']!r} draws no day (a time alone is not a date)")
            if hm(c['value']) and hm(c['value']) != hm(c['where']):
                bad['D'].append(f"{i}: the time {c['value']!r} is not the printed {c['where']!r}")
        elif k == 'page':
            if not any(fold(c['value']) in t for t in page(c)):
                bad['W2'].append(f"{i}: not on {c['document']} p. {c['page']}")
        elif k == 'name':
            if not c['basis'].startswith(('NAMES line', 'ROW ', 'WAITING:', 'PAGE:')):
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
                    if not any(fold(part) in t or fold(part) in re.sub(r'(\w)- (\w)', r'\1-\2', t) for t in page(c)):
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
            if R_ALLOWED.get(i) == pk:
                continue
            if v in ew or (len(ew) > 20 and ew in v) or (w8 & e8):
                bad['R'].append(f'{i}: repeats words of the earlier pack {pk}: {ew[:60]!r}')
                break

    # X: a count that is not the number of cards or files (a count by agency, kind or year); a share
    for i, c in cl.items():
        if c['kind'] == 'count' and i[2:] not in TOTALS:
            bad['X'].append(f'{i}: a count that is not the number of cards or of files')
    for e in s.elements:
        if re.search(r'\d+ ?%|percent|\bshare of\b', bare(fold(e['text']))):
            bad['X'].append(f"{e['element']}: {e['text'][:60]!r}")
        if e['kind'] not in ('foot', 'mast', 'pagenum', 'source', 'date', 'quote', 'role', 'headline') and re.search(r'(?<![\d/.,])\d{1,3}(?![\d/,])(?! (?:p\.|pp\.))', bare(fold(e['text']))) \
                and not re.search(r'(?i)(jan|feb|mar|apr|may|june?|july?|aug|sept?|oct|nov|dec)\w*\.? \d', fold(e['text'])):
            bad['X'].append(f"{e['element']}: a number drawn: {e['text'][:60]!r}")
    # HW: held and waiting rows
    hw = {r['uid']: r['state'] for r in s.hw}
    for i, c in cl.items():
        if c['passage'] in hw:
            bad['HW'].append(f"{i}: rests on {c['passage']}, a row {hw[c['passage']]}")
        for u in hw:
            if u in c['basis'] or u in c['where']:
                bad['HW'].append(f"{i}: names {u}, a row {hw[u]}")
    for e in s.elements:
        for u in hw:
            if u in e['text']:
                bad['HW'].append(f"{e['element']}: names {u}, a row {hw[u]}")
    # IC: the gloss only where the page prints the words
    for e in s.elements:
        if re.search(r'\bIC\b', bare(fold(e['text']))) and re.search(r'(?i)intelligence community', bare(fold(e['text']))):
            cs = [cl[i] for i in e['claims'].split() if i in cl and cl[i]['document']]
            ok = False
            for c in cs:
                for pg in re.findall(r'\d+', str(c['page'])):
                    if any('intelligence community' in t.lower() for t in s.pages.get((c['document'], int(pg)), [])):
                        ok = True
            if not ok:
                bad['IC'].append(f"{e['element']}: IC glossed, and no page it cites prints \"intelligence community\"")
    # DEF: lead C is not drawn
    for e in s.elements:
        m = re.search(DEFENSE, fold(e['text']))
        if m:
            bad['DEF'].append(f"{e['element']}: {m[0]!r}")
    for i, c in cl.items():
        r = rows.get(c['passage'])
        if c['kind'] == 'quote' and r and re.search(DEFENSE, fold(c['value'])):
            bad['DEF'].append(f"{i}: a quotation that names {re.search(DEFENSE, fold(c['value']))[0]}")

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
        if re.search(r'\b[EWQPMN]-\d{3,4}\b|[A-Za-z]_[A-Za-z]', t):
            bad['U'].append(e['element'])
    # C: the number of cards and of files, recounted
    want = {'cards': len({e['card'] for e in s.elements}), 'n_files': len(s.titles)}
    for k, v in want.items():
        c = cl.get('C:' + k)
        if c and c['value'] != str(v):
            bad['C'].append(f"C:{k}: {c['value']}, recount {v}")
    for e in s.elements:
        if e['kind'] in ('kicker', 'headline', 'foot', 'pagenum'):
            for i in e['claims'].split():
                if i.startswith('C:') and i in cl and not re.search(r'(?<!\d)' + re.escape(cl[i]['value']) + r'(?!\d)', e['text'].replace(',', '')):
                    bad['C'].append(f"{e['element']}: does not print {cl[i]['value']}")
    return bad


def el(s, kind, card, has=''):
    k, _, w = kind.partition(':')          # 'quote:usaid_chat' picks a quotation by whose words
    return next(e for e in s.elements if e['kind'] == k and (not w or e.get('whose_words') == w) and e['card'] == card and has in e['claims'])


def cm(s, i):
    return next(c for c in s.claims if c['id'] == i)


def first_again(card, now, first):
    """a plant: the run drawn now replaced, in place, by the run the first build drew"""
    def f(s):
        idx = [k for k, e in enumerate(s.elements) if e['card'] == card]
        seq = [s.elements[k]['text'] for k in idx]
        i = runs_at(seq, now)[0]
        a, b = idx[i], idx[i + len(now) - 1]
        new = [dict(s.elements[a], element=s.elements[a]['element'] + f'_first{j}', text=t) for j, t in enumerate(first)]
        s.elements[a:b + 1] = new
    return f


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

    def repeat(s):
        s.earlier.append({'pack': 'planted', 'document': '', 'page': '', 'words': 'we did have a number of classified briefings'})

    def by_agency(s):
        s.claims.append({'id': 'C:n_odni', 'kind': 'count', 'value': '15', 'passage': '', 'document': '', 'page': '', 'where': '', 'printed_as': '', 'basis': 'agency'})

    def held_named(s):
        el(s, 'cardwords', '2', '')['text'] += ' (N-0247)'

    def held_quoted(s):
        cm(s, 'Q:lens')['passage'] = 'N-0173'

    def waiting_drawn(s):
        cm(s, 'Q:fiorg')['passage'] = 'N-0304'

    def ic_gloss(s):
        el(s, 'cardwords', '3', '')['text'] += ' IC: the intelligence community.'

    def ic_gloss_c1(s):
        e = el(s, 'quote', '1', 'Q:analyst')
        e['text'] += ' (IC: the intelligence community)'

    def unflag(s):
        cm(s, 'N:zakem006')['basis'] = ''

    return [
        ('Q1', "words from the page but outside the passage's quotation", lambda s: qboth(s, 'Q:caps', 'The intelligence community has its own capabilities here, which are best discussed elsewhere')),
        ('Q1', 'one word of a quotation altered', lambda s: qboth(s, 'Q:fate', "Only real concern was about avoiding DHS' fate at any cost")),
        ('Q1', 'a quotation pointed at another passage', setc('Q:combo', passage='N-0215')),
        ('Q1', 'page words without their reading', setc('W:agran', basis='')),
        ('Q2', 'a quotation pointed at another page', setc('Q:nscic', page='3')),
        ('Q2', 'page words pointed at another page', setc('W:friend', page='2')),
        ('Q3', 'a quotation run past 25 words', lambda s: qboth(s, 'Q:benefit', cm(s, 'Q:benefit')['value'] + ' word' * 20)),
        ('Q4', 'words in quotation marks that no claim carries', app('cardwords', '2', '', ' "bring in the IC"')),
        ('R', 'a quotation that repeats words an earlier card draws', repeat),
        ('K', "the ODNI writer's words drawn as USAID's", sete('quote:odni_email', '3', 'Q:useful', whose_words='usaid_email')),
        ('K', 'notes drawn as an e-mail', sete('quote:usaid_notes', '5', 'Q:nscic', whose_words='usaid_email')),
        ('K', 'a quotation without its whose_words', sete('quote:usaid_memo', '4', 'Q:guard', whose_words='')),
        ('K', "the notes in a box of a USAID official's own words", sete('label', '5', 'Q:briefings', whose_words='usaid')),
        ('K', "talking points drawn as an e-mail", sete('quote:usaid_tp', '1', 'Q:connected', whose_words='usaid_email')),
        ('C', 'the number of files changed', setc('C:n_files', value='460')),
        ('X', 'a count by agency among the claims', by_agency),
        ('X', 'a share', app('cardwords', '2', '', ', 62%')),
        ('X', 'a number of rows drawn', app('cardwords', '1', '', ' 44 passages name the IC.')),
        ('HW', 'a held row named', held_named),
        ('HW', 'a quotation resting on a held row', held_quoted),
        ('HW', 'a row waiting for its page image drawn', waiting_drawn),
        ('IC', '"IC" glossed on a line whose page lacks the words', ic_gloss),
        ('IC', '"IC" glossed beside the analyst e-mail (publication-060 p. 12 lacks the words)', ic_gloss_c1),
        ('DEF', 'the Department of Defense drawn', app('cardwords', '5', '', ' The DoD was there.')),
        ('DEF', 'the CIA drawn', app('cardwords', '3', '', ' CIA')),
        ('H', 'a headline without its year', sete('headline', '5', '', text='A USAID official, in the notes')),
        ('N', 'a name without its table line', unflag),
        ('N', 'a role altered on the card', sete('role', '2', 'R:voorhees', text='USAID, Deputy Director of Security')),
        ('N', 'a role no page gives', setc('R:runyan', value='Asia Bureau')),
        ('N', 'a name altered by one letter', setc('N:maguire', value='Shannon Mcguire', printed_as='Shannon Mcguire')),
        ('N', 'a surname drawn outside a name element', app('cardwords', '3', '', ' Voorhees wrote back.')),
        ('T', 'a posted title shortened', setc('T:publication-138', value='Re: Introduction')),
        ('D', 'a date changed by one day', setc('D:d0912', value='Sept. 13, 2022')),
        ('D', 'a date line no page prints', setc('D:d0818', where='On Fri, Aug 19, 2022 at 4:59 PM John Voorhees')),
        ('D', 'a date in figures moved by one day', setc('D:d1031', value='Oct. 30, 2022')),
        ('D', 'a date in figures the page does not print', setc('D:d1031', printed_as='10/30/2022')),
        ('KW', "the card's words without their claim", sete('cardwords', '4', '', claims='F:none')),
        ('PR', 'a pronoun for a person', app('cardwords', '2', '', ' He wrote it.')),
        ('P', 'USAID said to have directed it', app('label', '3', '', ': USAID directed it')),
        ('U', 'a row id drawn', app('cardwords', '3', '', ' (N-0215)')),
        ('U', 'a folder name drawn', app('cardwords', '1', '', ' security_cards')),
        ('V', 'an element without a claim', sete('label', '4', '', claims='')),
        ('R', 'the allowed quotation drawn against another earlier pack', lambda s: s.earlier.append({'pack': 'planted', 'document': '', 'page': '', 'words': 'this will need to wait until after the Summit for Democracy'})),
    ] + [('OC', f'change {ch}, card {card}: the wording of the first build drawn again', first_again(card, now, first)) for ch, card, now, first, _ in OC] + [
        ('OC', 'D1: a held row (N-0247) back in data/rows.tsv', lambda s: s.rows.append(dict(s.rows[0], uid='N-0247'))),
        ('OC', 'D1: a held row (N-0173) back in data/rows.tsv', lambda s: s.rows.append(dict(s.rows[0], uid='N-0173')))]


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
    base = {k: getattr(s, k) for k in ('elements', 'claims', 'rows', 'earlier', 'people', 'hw')}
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
