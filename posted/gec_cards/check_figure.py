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
  R  no quotation drawn on these cards repeats words an earlier card draws (data/earlier_cards.tsv): neither holds the other, and
     they share no run of 8 words
  K  whose words: every quotation's whose_words is the column whose of its passage in data/rows.tsv (the GEC's own e-mail, a USAID
     official's chat, e-mail or memo, USAID's briefer under Red Flags, Background or Key Points, USAID's summary of a meeting); a
     quotation without it fails; a box of the GEC's voice holds only the GEC's words, a box of the summary's voice only the summary,
     a box of prepared words only Key Points, a box of USAID's voice only USAID's own words and statements; a label that says
     "in its own words" stands over a person's or body's own e-mail, chat or memo only
  C  every count equals its recount from data/rows.tsv: passages (column passage) each counted once, never rows; the year of a
     passage recounted from its rows' printed dates (a 20xx year, or a m/d/yy date; "none" where no row prints one; two years in
     one passage fail); passages by year; runs of words; files; every year the recount finds is drawn; every count element,
     kicker, headline and foot prints its counts
  X  the changes the check of the first cards required hold: card 1 draws no count by kind (no count claim but the totals and
     the years, and no number outside quotation marks on card 1 that is not a year or a count the element cites); none of the
     replaced wordings is drawn again ("every passage", "on an announcement:", "in its own words" or "in USAID's own words" over
     USAID's words, the memo of Oct. 2022's title or the action memo's title beside the chat of June 6, 2022, the old cut of the
     co-own quotation, the old lines on the DHS board and on Google; since the second check the bar's old label "the year their page prints",
     the foot's "Year: the year the page prints" and card 2's old kicker "Two USAID staff chats of 2022"); every required wording
     stands (the kickers of cards 1, 2 and 4, the headline and label of card 2, the label of card 3, the page words card 2 and card 3
     quote, and since the second check the bar's label, the foot's last sentence and card 2's kicker in the words the second check gave)
  H  every headline carries a year (2020 to 2024); any headline or kicker that names State, the GEC or the Global Engagement
     Center carries one
  N  every name claim rests on a line of the names table (basis "NAMES line ...") or on a ruling that stands in for one (basis
     "NAMES ruling ...") or is flagged (basis "WAITING: ...", and every
     element that draws it has its waiting column filled); the name and the role stand on the page the claim gives (each part of
     a role between ", " on the page); a person's surname outside quotation marks stands only in a name element, a title or page
     line, or an element that cites that person's name claim
  T  every file title drawn is the title on usaid.gov, whole
  D  every date's printed form stands on its page, inside its date line, and is the same day; a time drawn is the printed time;
     a date drawn always carries its day (a time alone fails); a date element draws its claim's date
  W2 page words that stand in no passage are on their page
  KW every line in the card's own words cites a card-words claim
  PR no pronoun for a person outside quotation marks
  P  no word outside quotation marks says anyone ordered, directed, tasked, ran, coordinated, funded or instructed anything
  U  no row id (E-0000, Q-000, P-000) and no folder name (words joined by an underscore) is drawn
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
YEAR = r'\b202[0-4]\b'
OWN_WORDS = ('gec_email', 'usaid_chat', 'usaid_email', 'usaid_memo', 'usaid_paper')
VOICE = {'gec': lambda w: w == 'gec_email',
         'summary': lambda w: w == 'usaid_summary',
         'prepared': lambda w: w == 'usaid_briefer_key_points',
         'usaid': lambda w: w in ('usaid_chat', 'usaid_email', 'usaid_memo', 'usaid_paper', 'usaid_briefer_red_flags', 'usaid_briefer_background'),
         'card': lambda w: w in ('usaid_chat', 'usaid_email', 'usaid_memo', 'usaid_paper')}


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
        ys |= set(re.findall(r'\b(20[12]\d)\b', d))
        ys |= {'20' + y for y in re.findall(r'\b\d{1,2}/\d{1,2}/(\d{2})\b', d)}
    return ys


def recount(rows):
    """an independent recount: passages from rows.tsv, each counted once; a passage's year from its rows' printed dates"""
    per = {}
    for r in rows:
        per.setdefault(r['passage'], []).append(r)
    year, bad = {}, []
    for p, rs in per.items():
        ys = year_of(r['date_printed'] for r in rs)
        if len(ys) > 1:
            bad.append(f'{p}: two years printed {sorted(ys)}')
        year[p] = sorted(ys)[0] if ys else 'none'
    want = {'n_pass': len(per), 'n_runs': len({r['run'] for r in rows}), 'n_docs': len({r['doc_id'] for r in rows})}
    ys = sorted(y for y in year.values() if y != 'none')
    want.update({'y0': ys[0], 'y1': ys[-1]})
    for p in per:
        want[f'y_all_{year[p]}'] = want.get(f'y_all_{year[p]}', 0) + 1
    return want, year, bad


# the replaced wordings (X): any of these drawn again fails
OLD = [(r'(?i)\bevery passage\b', 'the old kicker of card 1'), (r'(?i)on an announcement:', 'the old headline of card 2'),
       (r"(?i)in USAID's own words", 'the old kicker of card 2'), (r'(?i)USAID head of Information Resilience', 'the memo of Oct. 2022 title'),
       (r'^"USAID believes it should co-own', 'the old cut of the co-own quotation'), (r'(?i)Its next lines name the DHS', 'the old line on the DHS board'),
       (r'(?i)Google was asked', 'the old line on Google'), (r'(?i)worked with it, or planned to|guarded USAID|in passing', 'a kind of card 1'),
       (r'(?i)the year their page prints', 'the old label of card 1\'s bar (second check)'), (r'(?i)Year: the year the page prints', 'the old last sentence of card 1\'s foot (second check)'),
       (r'(?i)Two USAID staff chats of 2022', 'the old kicker of card 2 (second check)')]
NEED = [('1', 'kicker', "The checked passages of USAID's files on State's Global Engagement Center (GEC)", 'change 1'),
        ('2', 'headline', 'June 2022, a USAID official on announcing a USAID council: ', 'change 5'),
        ('2', 'label', "A USAID official's own words", 'change 7'), ('2', 'kicker', "in the staff's own words", 'change 7'),
        ('3', 'label', 'A USAID official, four days later, to ten colleagues', 'change 9'),
        ('4', 'kicker', "What USAID's own briefers for two meetings at the State Department", 'change 12'), ('4', 'kicker', 'say of its Global Engagement Center (GEC)', 'change 12'),
        ('2', 'quote', '"maany says the FO likes the idea of announcing', 'change 5'), ('2', 'quote', '"Also. I prefer information integrity and resilience council"', 'change 5'),
        ('2', 'quote', '"We are gonna get into way more trouble like DHS governance board."', 'change 6'),
        ('2', 'quote', '"It\'s better to just say work with tech', 'change 6'),
        ('2', 'quote', '"Request for Authorization to Establish the Information Resilience (IR) Council and Agency Coordinator"', 'change 8'),
        ('2', 'quote', '"we want it to be a council or something similar', 'change 8'),
        ('2', 'quote', '"USAID also does not intend to publicly announce the IR Council at this time."', 'change 8'),
        ('3', 'quote', '"I did ask Google to follow up with an updated list', 'change 10'),
        ('1', 'quote', '"while NSC would like State\'s Global Engagement Center to take on a coordinating role', 'change 3'),
        ('1', 'bar_label', 'The passages by the year their file prints for them', 'second check, change 1'),
        ('1', 'count_foot', 'Year: the year the file prints for the passage, on its page or another.', 'second check, change 1'),
        ('2', 'kicker', "A USAID staff chat of June 6, 2022 on announcing a USAID council, in the staff's own words, and what three other files show of it", 'second check, change 2')]
RULED = {'Vera Zakem': 'Senior Advisor for Tech and Democracy', 'Johnny Walsh': 'Deputy Assistant Administrator for Democracy, Human Rights, and Governance'}
TOTALS = ('n_pass', 'n_runs', 'n_docs', 'n_files', 'cards', 'y0', 'y1')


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
            if not (c['basis'].startswith('NAMES line') or c['basis'].startswith('NAMES ruling') or c['basis'].startswith('WAITING:')):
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

    # X: the changes required by the check of the first cards
    for i, c in cl.items():
        if c['kind'] == 'count' and i[2:] not in TOTALS and not i.startswith('C:y_all_'):
            bad['X'].append(f'{i}: a count that is neither a total nor a year (a count by kind)')
    for e in s.elements:
        t = e['text']
        for pat, what in OLD:
            if re.search(pat, t):
                bad['X'].append(f"{e['element']}: {what} drawn again: {t[:60]!r}")
        if e['kind'] == 'label' and re.search(r'(?i)in its own words', t) and e.get('whose_words') != 'gec':
            bad['X'].append(f"{e['element']}: \"in its own words\" over words that are not the GEC's: {t[:60]!r}")
        if e['card'] == '1' and e['kind'] not in ('date', 'source', 'pagenum', 'foot', 'role', 'name', 'mast'):
            vals = {cl[i]['value'] for i in e['claims'].split() if i in cl and cl[i]['kind'] == 'count'}
            for n in re.findall(r'(?<![\w.])\d+(?![\w.])', bare(fold(t))):
                if not re.fullmatch(r'202[0-4]', n) and n not in vals:
                    bad['X'].append(f"{e['element']}: the number {n} is neither a year nor a count the element cites")
    for card, kind, words, what in NEED:
        if not any(e['card'] == card and e['kind'] == kind and words in e['text'] for e in s.elements):
            bad['X'].append(f'card {card}: {what}: no {kind} holds {words[:60]!r}')
    for a_, b_ in zip(s.elements, s.elements[1:]):        # the chat of June 6, 2022: the titles ruled for it, never a later memo's
        ns = [cl[i] for i in a_['claims'].split() if i in cl and cl[i]['kind'] == 'name']
        if a_['kind'] == 'name' and b_['kind'] == 'role' and any(c['document'] == 'batch-2-042' for c in ns):
            nm = ns[0]['value']
            if RULED.get(nm) and b_['text'] != RULED[nm]:
                bad['X'].append(f"{b_['element']}: {nm} on the chat of June 6, 2022 drawn as {b_['text']!r}, not the ruled {RULED[nm]!r}")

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
            if 'GEC' in t and 'own words' in t and any(w != 'gec_email' for w in ws):
                bad['K'].append(f"{e['element']}: {t!r} over words not the GEC's")
        if kind == 'headline' and not re.search(YEAR, t):
            bad['H'].append(f"{e['element']}: no year")
        if kind in ('headline', 'kicker') and re.search(r"\bState\b|\bGEC\b|Global Engagement Center", out) and not re.search(YEAR, t):
            bad['H'].append(f"{e['element']}: State or the GEC without a year")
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
        if re.search(r'\b[EWQP]-\d{3,4}\b|[A-Za-z]_[A-Za-z]', t):
            bad['U'].append(e['element'])
    # C: passages by kind and year, recounted
    want, year, yb = recount(s.rows)
    bad['C'] += yb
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
        if e['kind'] in ('kicker', 'headline', 'count_foot', 'pagenum', 'foot', 'count', 'year_count'):
            for i in e['claims'].split():
                if i.startswith('C:') and i in cl and not re.search(r'(?<!\d)' + re.escape(cl[i]['value']) + r'(?!\d)', e['text']):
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

    def struck(s):        # a quotation that runs across a word the page prints struck through
        row(s, 'E-0059')['drawn_as'] = 'There cannot under any circumstances | have the words content moderation anywhere or the GEC.'

    def repeat(s):        # a quotation that repeats words an earlier card draws
        s.earlier.append({'pack': 'planted', 'document': 'batch-2-042', 'page': '2', 'words': 'have the words content moderation anywhere or the GEC'})

    def year_moved(s):    # a row's printed year changed: the passage's recounted year no longer matches the drawn counts
        for r in s.rows:
            if r['date_printed'] and '2023' in r['date_printed']:
                r['date_printed'] = r['date_printed'].replace('2023', '2021')
                break

    def lost_year(s):     # the passages of no printed year left out of the bar
        cm(s, 'C:y_all_none')['id'] = 'C:y_gone'

    def by_kind(s):       # a count by kind drawn again
        s.claims.append({'id': 'C:n_together', 'kind': 'count', 'value': '79', 'passage': '', 'document': '', 'page': '', 'where': '', 'printed_as': '', 'basis': 'kinds'})
        el(s, 'headline', '1')['claims'] += ' C:n_together'

    def role_after(name):
        def f(s):
            i = next(i for i, e in enumerate(s.elements) if e['kind'] == 'name' and e['text'].startswith(name) and 'N:' + ('zakem042' if name == 'Vera' else 'walsh042') in e['claims'])
            s.elements[i + 1]['text'] = ('USAID head of Information Resilience and DRG Senior Advisor' if name == 'Vera' else 'DDI/DAA Democracy, Human Rights, and Governance (DRG)')
        return f

    def need(card, kind, old, new):
        def f(s):
            e = next(e for e in s.elements if e['card'] == card and e['kind'] == kind and old in e['text'])
            e['text'] = e['text'].replace(old, new)
        return f

    def unflag(s):        # since the second check no name waits: the plant takes the basis off the name ruled last (zakem071)
        c = next(c for c in s.claims if c['id'] == 'N:zakem071')
        c['basis'] = ''

    def unflag_el(s):     # a name whose claim waits, drawn without its flag
        c = next(c for c in s.claims if c['id'] == 'N:zakem071')
        c['basis'] = 'WAITING: the names table has no line for Vera Zakem in batch-2-071'

    def gec_box(s):       # USAID's words under a box of the GEC's voice
        e = el(s, 'label', '3', 'Q:c3_attended')
        e['whose_words'] = 'gec'
    return [
        ('Q1', "words from the page but outside the passage's quotation", lambda s: qboth(s, 'Q:c3_share', 'Please feel free to share as appropriate. Vera')),
        ('Q1', 'one word of a quotation altered', lambda s: qboth(s, 'Q:c3_fewer', 'Alphabet emphasized that they had seen fewer foreign threats than expected during the 2022 Brazil elections.')),
        ('Q1', 'a quotation pointed at another passage', setc('Q:c5_expo', passage='E-0008')),
        ('Q2', 'a quotation pointed at another page', setc('Q:c4_happy', page='3')),
        ('Q1', 'a quotation of the released row altered', lambda s: qboth(s, 'Q:c2_fo', "maany says the FO likes the idea of announcing, as long as it doesn't upset congress.")),
        ('Q1', 'page words drawn as a quotation without the basis "word for word from the page"', setc('W:p110', basis='the paper')),
        ('Q1', 'a quotation with an empty passage that is no page-words line', lambda s: qboth(s, 'W:p042say', "It's better to just say work with tech")),
        ('K', 'page words of a chat drawn as a memo', sete('quote:usaid_chat', '2', 'W:p042pref', whose_words='usaid_memo')),
        ('Q3', 'a quotation run past 25 words', lambda s: qboth(s, 'Q:c4_unfair', cm(s, 'Q:c4_unfair')['value'] + ' word' * 10)),
        ('Q4', 'words in quotation marks that no claim carries', app('cardwords', '2', '', ' "no mention of the GEC at all"')),
        ('S', 'a quotation that runs across a word the page prints struck through', struck),
        ('R', 'a quotation that repeats words an earlier card draws', repeat),
        ('K', "USAID's chat drawn as the GEC's own e-mail", sete('quote:usaid_chat', '2', 'Q:k_keptout', whose_words='gec_email')),
        ('K', "USAID's summary drawn as USAID's chat", sete('quote:usaid_summary', '5', 'Q:c5_mou', whose_words='usaid_chat')),
        ('K', 'a quotation without its whose_words', sete('quote:gec_email', '3', 'Q:c3_inq', whose_words='')),
        ('K', "USAID's words in a box of the GEC's voice", gec_box),
        ('K', 'prepared Key Points in a box of USAID\'s own voice', sete('label', '4', 'Q:c4_happy', whose_words='usaid')),
        ('K', '"in its own words" over USAID\'s summary', sete('label', '5', 'Q:c5_appr', text='The Special Envoy, in its own words')),
        ('C', "a row's printed year changed under its passage", year_moved),
        ('C', 'a year the recount finds left out of the bar', lost_year),
        ('C', 'a count changed', setc('C:n_runs', value='207')),
        ('C', 'a count of a year changed', setc('C:y_all_2022', value='62')),
        ('C', 'the headline printing another number', sete('headline', '1', '', text="USAID's own files hold 230 checked passages on State's Global Engagement Center, 2020 to 2024")),
        ('X', 'change 2: "79" drawn on card 1 again', sete('headline', '1', '', text="USAID's files, 2020 to 2024: 79 passages on working with State's GEC, 16 on guarding USAID's programs from it")),
        ('X', 'change 2: "16" drawn beside a heading of card 1', app('heading', '1', '', ' (16)')),
        ('X', 'change 2: a count by kind among the claims', by_kind),
        ('X', 'change 1: "EVERY PASSAGE" in the kicker again', sete('kicker', '1', '', text="Every passage of USAID's files, 2020 to 2024, naming State's Global Engagement Center (GEC), by what its words say")),
        ('X', 'change 3: the old cut of the co-own quotation', need('1', 'quote', '"while NSC would like', '"USAID believes it should co-own foreign disinformation efforts because it overwhelmingly')),
        ('X', 'change 5: "on an announcement:" in the headline again', need('2', 'headline', 'on announcing a USAID council:', 'on an announcement:')),
        ('X', 'change 5: the line of 2:30 PM left out', need('2', 'quote', '"maany says', '"maany')),
        ('X', 'change 6: the old line on the DHS board', need('2', 'quote', '"We are gonna get into way more trouble like DHS governance board."', 'Its next lines name the DHS governance board.')),
        ('X', 'change 7: "IN ITS OWN WORDS" over a USAID official', need('2', 'label', "A USAID official's own words", 'USAID, in its own words')),
        ('X', "change 7: the kicker in USAID's own words", need('2', 'kicker', "in the staff's own words", "in USAID's own words")),
        ('X', "change 8: the NSC paper's sentence left out", need('2', 'quote', '"USAID also does not intend', '"USAID does not intend')),
        ('X', 'change 9: the old label of card 3', need('3', 'label', 'A USAID official, four days later, to ten colleagues', 'USAID, four days later, in its own words')),
        ('X', 'change 10: the old line on Google', need('3', 'quote', '"I did ask Google to follow up with an updated list', 'The same e-mail says Google was asked')),
        ('X', 'change 12: the old kicker of card 4', need('4', 'kicker', "What USAID's own briefers", "USAID's own briefers")),
        ('X', 'second check, change 1: the old label of the bar', need('1', 'bar_label', 'The passages by the year their file prints for them', 'The passages by the year their page prints')),
        ('X', 'second check, change 1: the old last sentence of the foot', need('1', 'count_foot', 'Year: the year the file prints for the passage, on its page or another.', 'Year: the year the page prints.')),
        ('X', 'second check, change 2: the old kicker of card 2', need('2', 'kicker', "A USAID staff chat of June 6, 2022 on announcing a USAID council, in the staff's own words, and what three other files show of it", "Two USAID staff chats of 2022 on announcing a USAID council, in the staff's own words")),
        ('X', 'titles: the Oct. 2022 title on June 6, 2022', role_after('Vera')),
        ('X', "titles: the action memo's title on June 6, 2022", role_after('Johnny')),
        ('H', 'a headline without its year', sete('headline', '3', '', text='State\'s GEC to USAID: Alphabet suggested "a red teaming/threat ideation/hackathon collaboration between State, USAID, and Alphabet."')),
        ('H', 'a kicker naming the GEC without a year', sete('kicker', '4', '', text="USAID's own briefers for two meetings with State's Global Engagement Center (GEC)")),
        ('N', 'a name without its table line and without a flag', unflag),
        ('N', 'a waiting name drawn without its flag', unflag_el),
        ('N', 'a role altered on the card', sete('role', '5', 'R:rubin004', text='Special Envoy, Global Engagement Center')),
        ('N', 'a role no page gives', setc('R:karan', value='Director, Democratic Resilience and Innovation Team')),
        ('N', 'a name altered by one letter', setc('N:frisbie', value='Alexis Frisbee', printed_as='Alexis Frisbee')),
        ('N', 'a surname drawn outside a name element', app('cardwords', '3', '', ' Frisbie sent it.')),
        ('T', 'a posted title shortened', setc('T:batch-2-004', value='Summary of Conclusions')),
        ('D', 'a date changed by one day', setc('D:d1209', value='Dec. 10, 2022')),
        ('D', 'a time changed', setc('D:d0606b', value='June 6, 2022, 5:35 PM')),
        ('D', 'a time drawn without its day', setc('D:d0606b', value='5:53 PM')),
        ('D', 'a date line no page prints', setc('D:d0919', where='Date: September 18, 2023')),
        ('W2', 'page words altered', setc('W:to116', value='To: Zakem, Vera (DRG)')),
        ('KW', "the card's words without their claim", sete('cardwords', '3', '', claims='F:none')),
        ('PR', 'a pronoun for a person', app('cardwords', '2', '', ' She wrote it.')),
        ('P', 'the GEC said to have directed it', app('label', '3', '', ': the GEC directed it')),
        ('U', 'a row id drawn', app('cardwords', '3', '', ' (E-0309)')),
        ('U', 'a folder name drawn', app('bar_label', '1', '', ' gec_cards')),
        ('V', 'an element without a claim', sete('label', '4', '', claims='')),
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
