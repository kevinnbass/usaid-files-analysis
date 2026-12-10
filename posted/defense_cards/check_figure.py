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
  C3 correction 1 of the keepers' reading of lead C: no quotation ends in the words "in this" (N-0170 stops there in mid-sentence)
  GL the letters SOLIC, DTRA, SP and RIG are never glossed outside quotation marks: no page that prints them spells them out
  TP correction 3: outside quotation marks no line puts Tampa beside SOCOM, and none says the visit of the paper took place
  YR correction 2: outside quotation marks and the source lines, the conference is never "2023": its year is the announcement's
     ("the 2024 DoD Global Information Conference") or the subject is quoted as it stands
  H  a year on every headline
  N  a name and a role stand on the page the claim gives, and rest on a line of the names table or on a checked row's actor_printed;
     (or a "PAGE:" basis that quotes the page); a surname outside quotation marks stands only in a name element, a title, or an
     element that cites that name
  T  every file title drawn is the title on usaid.gov, whole
  D  every date's printed form stands on its page, inside its date line, and is the same day; a time drawn is the printed time;
     a date drawn always carries its day (a time alone fails); a date element draws its claim's date; a date the page prints in
     figures (10/31/2022) has no date line and stands on its page as printed
  W2 page words that stand in no passage are on their page; page words only (never a row's quotation) not found on the page's text
     are looked for once more with every line that ends in a slash joined to the next line without a space: found so, a note
  KW every line in the card's own words cites a card-words claim
  PR no pronoun for a person outside quotation marks
  P  no word outside quotation marks says anyone ordered, directed, tasked, ran, coordinated, funded or instructed anything
  U  no row id (N-0000, Q-000, P-000) and no folder name (words joined by an underscore) is drawn
  D1 no row of the keepers' held table is in data/rows.tsv (data/held_waiting.tsv keeps them)
  OC the keepers' check of these cards: each of its changes 1 to 3 stands on its card as a run of elements whose texts, joined, are
     its "after" words letter for letter (card 3's last box with its source line; card 2's two lines); the earlier wording stands on no
     card, and no element holds the words the check took back ("No page shows the trip", "lines naming", "their names", "names none
     of the crew"); outside quotation marks no line says SP is the Administrator, and a line that speaks of the memo of this chat
     says that no page says so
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
OWN_WORDS = ('usaid_email', 'usaid_memo', 'usaid_chat')
VOICE = {'usaid': lambda w: w in ('usaid_email', 'usaid_memo', 'usaid_chat'), 'notes': lambda w: w == 'usaid_notes',
         'card': lambda w: True}          # 'card': the dashed box of what the pages do not show, in the card's own words, quoting any file
GLOSS = r'\b(SOLIC|DTRA|SP|RIG)\b ?(\(|:|-|\u2014|,? (?:stands for|means|is short for|that is))|Special Operations and Low-Intensity Conflict|Defense Threat Reduction Agency|Russian Information Group'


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
        self.pages, self.joined = {}, {}
        for d, p, t in con.execute('select doc_id, page, text from pages'):
            self.pages.setdefault((d, int(p)), []).append(fold(t))
            self.joined.setdefault((d, int(p)), []).append(fold(re.sub(r'/[ \t]*\n[ \t]*', '/', t)))          # a line ending in a slash joined to the next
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
# OC: the keepers' check of these cards (changes 1 to 3): (change, card, the run drawn now, the earlier run, the earlier words that must stand nowhere)
AFTER1 = ("Neither page ties the letters SP to a name, and neither says whether the trip or the briefing took place. Another file is an "
          "information memo for Administrator Power on USAID's response to disinformation, dated February 22, 2022. It opens \"In response to "
          "your request\", it does not name SOCOM, and no page says it is the memo of this chat.")
SRC1 = 'Staff Chat Log, pp. 1-2 · Information Memo: USAID\u2019s Response to Disinformation Across Bureaus, p. 1'
OC = [('1', '3', ['Neither page ties the letters SP to a name, and neither says whether the trip or the briefing took place. ',
                  "Another file is an information memo for Administrator Power on USAID's response to disinformation, dated ", 'February 22, 2022',
                  '. It opens ', '"In response to your request"', ', it does not name SOCOM, and no page says it is the memo of this chat.', SRC1],
       ['Neither page ties the letters SP to a name. No page shows the trip, the memo or the briefing.', 'Staff Chat Log, pp. 1-2'],
       ['Neither page ties the letters SP to a name. No page shows the trip, the memo or the briefing.']),
      ('2', '2', ['Then a list of eight items, blacked out.'], ['Then eight lines naming the crew, blacked out.'], None),
      ('3', '2', ["The list of the crew is blacked out. The e-mail's occasion is a welcome to a new colleague."],
       ['The e-mail names none of the crew: their names are blacked out. Its occasion is a welcome to a new colleague.'], None)]
AFTER = {'1': AFTER1 + SRC1, '2': 'Then a list of eight items, blacked out.', '3': "The list of the crew is blacked out. The e-mail's occasion is a welcome to a new colleague."}
TAKEN_BACK = ('No page shows the trip', 'lines naming', 'their names', 'names none of the crew')
R_ALLOWED = {}


def runs_at(seq, run):
    return [i for i in range(len(seq) - len(run) + 1) if seq[i:i + len(run)] == run]


def words8(t):
    w = re.findall(r"[a-z0-9']+", fold(t).lower())
    return {tuple(w[i:i + 8]) for i in range(len(w) - 7)}


NOTES = []


def check(s):
    NOTES.clear()
    bad = {k: [] for k in ('V', 'Q1', 'Q2', 'Q3', 'Q4', 'S', 'R', 'K', 'X', 'C', 'HW', 'IC', 'C3', 'GL', 'TP', 'YR', 'H', 'N', 'T', 'D', 'W2', 'KW', 'PR', 'P', 'U', 'D1', 'OC')}
    seqs = {c: [e['text'] for e in s.elements if e['card'] == c] for c in '12345'}
    for ch, card, now, first, never in OC:
        if ''.join(now) != AFTER[ch]:
            bad['OC'].append(f'change {ch}: the run does not join to the after words')
        if not runs_at(seqs[card], now):
            bad['OC'].append(f'change {ch}: card {card} does not draw {"".join(now)[:80]!r}')
        for c in '12345':
            if runs_at(seqs[c], never or first):
                bad['OC'].append(f'change {ch}: card {c} draws the earlier wording {"".join(never or first)[:80]!r}')
    for e in s.elements:
        for w in TAKEN_BACK:
            if w in e['text']:
                bad['OC'].append(f"{e['element']}: holds words the keepers took back: {w!r}")
        for sent in re.split(r'(?<=[.;:!?])\s+', bare(fold(e['text']))):
            if re.search(r'\bSP\b[^.]*\b(is|was|means)\b[^.]*\bAdministrator\b', sent) and not re.search(r'(?i)\bno page says\b', sent):
                bad['OC'].append(f"{e['element']}: SP said to be the Administrator: {sent[:70]!r}")
            if re.search(r'(?i)\bthe memo (of this chat|SP wanted|of the chat)\b', sent) and not re.search(r'(?i)\bno page says\b', sent):
                bad['OC'].append(f"{e['element']}: the memo of the chat said to be found: {sent[:70]!r}")
    held = {r['uid'] for r in s.hw if r['state'] == 'held'}
    for r in s.rows:
        if r['uid'] in held:
            bad['D1'].append(f"data/rows.tsv holds {r['uid']}, a row of the keepers' held table")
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

    def on_page_words(c):
        """page words (never a row's quotation): on the page's text, or else with every line that ends in a slash joined to the next
        line without a space (a note, never a fault)"""
        v = fold(c['value'])
        if any(v in t for t in page(c)):
            return True
        if any(v in t for t in s.joined.get((c['document'], int(c['page'] or 0)), [])):
            NOTES.append(f"{c['id']}: found with a line break after a slash joined ({c['document']} p. {c['page']})")
            return True
        return False

    def pieces(r):
        return r['drawn_as'].split(' | ') if r.get('drawn_as') else [r['quote']]

    for c in s.claims:
        i, k = c['id'], c['kind']
        if k == 'quote' and not c['passage']:          # page words drawn as a quotation: in no row
            v = fold(c['value'])
            if 'word for word from the page' not in c['basis'] or not whose_of(c):
                bad['Q1'].append(f"{i}: a quotation in no row that is not a page-words line with its whose words")
            if not on_page_words(c):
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
            if not on_page_words(c):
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
    # C3: no quotation ends "in this"; GL: no gloss of the letters; TP: Tampa never SOCOM, the visit never done; YR: the conference year
    for i, c in cl.items():
        if c['kind'] in ('quote', 'page') and re.search(r'\bin this\W*$', fold(c['value'])):
            bad['C3'].append(f"{i}: a quotation that ends \"in this\"")
    for e in s.elements:
        t = fold(e['text'])
        for m in re.findall(r'"([^"]*)"', t):
            if re.search(r'\bin this\W*$', m):
                bad['C3'].append(f"{e['element']}: draws words ending \"in this\"")
        out = bare(t)
        m = re.search(GLOSS, out)
        if m:
            bad['GL'].append(f"{e['element']}: {m[0]!r}")
        for sent in re.split(r'(?<=[.;:!?])\s+', out):
            if re.search(r'(?i)\btampa\b', sent) and re.search(r'(?i)SOCOM|Special Operations Command', sent):
                bad['TP'].append(f"{e['element']}: Tampa beside SOCOM: {sent[:70]!r}")
            if re.search(r'(?i)\bvisited\b|\bvisit\b[^.]*\b(took place|happened|was made)\b', sent) and not re.search(r'(?i)\b(no|not|neither|never)\b', sent):
                bad['TP'].append(f"{e['element']}: the visit said done: {sent[:70]!r}")
        if e['kind'] != 'source' and re.search(r'2023 (?:DoD|DOD) Global Information Conference', out):
            bad['YR'].append(f"{e['element']}: the conference printed as 2023 outside a quotation of the subject")
        for m in re.findall(r'"([^"]*)"', t):
            if re.search(r'2023 (?:DoD|DOD) Global Information Conference', m) and m != 'FYI: 2023 DOD Global Information Conference':
                bad['YR'].append(f"{e['element']}: a quotation that gives the conference as 2023 and is not the subject as it stands")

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
        s.earlier.append({'pack': 'planted', 'document': '', 'page': '', 'words': 'they want to focus the next OSD SOLIC conversation'})

    def earlier_again(card, now, first):
        def f(s):
            idx = [k for k, e in enumerate(s.elements) if e['card'] == card]
            i = runs_at([s.elements[k]['text'] for k in idx], now)[0]
            s.elements[idx[i]:idx[i + len(now) - 1] + 1] = [dict(s.elements[idx[i]], text=x) for x in first]
        return f

    def by_agency(s):
        s.claims.append({'id': 'C:n_dod', 'kind': 'count', 'value': '15', 'passage': '', 'document': '', 'page': '', 'where': '', 'printed_as': '', 'basis': 'agency'})

    return [
        ('Q1', "words from the page but outside the passage's quotation", lambda s: qboth(s, 'Q:ussocom', 'Vera is planning to visit USSOCOM in the new year to best synergize our efforts; she and others from DRG')),
        ('Q1', 'one word of a quotation altered', lambda s: qboth(s, 'Q:carte', "I have reservations with giving the DoD carte blanch to do what they're doing")),
        ('Q1', 'a quotation pointed at another passage', setc('Q:solic', passage='N-0199')),
        ('Q1', 'page words without their reading', setc('W:cmc', basis='')),
        ('Q2', 'a quotation pointed at another page', setc('Q:carte', page='3')),
        ('Q2', 'page words pointed at another page', setc('W:hook', page='1')),
        ('Q3', 'a quotation run past 25 words', lambda s: qboth(s, 'Q:miso', cm(s, 'Q:miso')['value'] + ' word' * 10)),
        ('Q4', 'words in quotation marks that no claim carries', app('cardwords', '2', '', ' "run the relationship"')),
        ('S', 'a quotation of N-0307 run across its black box', lambda s: qboth(s, 'Q:free', 'Feel free to email me on and then I can also talk with Johnny')),
        ('R', 'a quotation that repeats words an earlier card draws', repeat),
        ('K', 'a chat drawn as a paper', sete('quote:usaid_chat', '4', 'Q:solic', whose_words='usaid_memo')),
        ('K', 'a quotation without its whose_words', sete('quote:usaid_memo', '5', 'Q:miso', whose_words='')),
        ('K', "drafted content drawn as an official's e-mail", sete('quote:usaid_draft', '1', 'Q:dtra', whose_words='usaid_email')),
        ('K', "the e-mail in a box of notes", sete('label', '2', 'Q:crew', whose_words='notes')),
        ('C', 'the number of files changed', setc('C:n_files', value='460')),
        ('X', 'a count by agency among the claims', by_agency),
        ('X', 'a share', app('cardwords', '2', '', ', 62%')),
        ('X', 'a count by agency drawn', app('cardwords', '1', '', ' 31 passages name the DoD.')),
        ('HW', 'a held row named', app('cardwords', '2', '', ' (N-0247)')),
        ('HW', 'a quotation resting on a held row', setc('Q:solic', passage='N-0173')),
        ('HW', 'a row waiting for its page image drawn', setc('Q:centcom', passage='N-0304')),
        ('HW', 'the other waiting row drawn', setc('Q:brief', passage='N-0191')),
        ('IC', '"IC" glossed on a line whose page lacks the words', app('cardwords', '3', '', ' IC: the intelligence community.')),
        ('C3', 'the row\'s words ending "in this" drawn', lambda s: qboth(s, 'Q:run', 'We run the USAID relationship with DOD and our folks in DC, the Pentagon, and at each of the COCOMs are working on USAID and DOD interests in this')),
        ('W2', 'the sentence whole with one word turned (the slash join finds the true words only)', lambda s: qboth(s, 'W:whole', cm(s, 'W:whole')['value'].replace('governance space', 'governance spaces'))),
        ('Q2', "a row's quotation is never looked for with the slash join", lambda s: qboth(s, 'Q:run', 'interests in this disinformation/technology/security/governance space every day.')),
        ('C3', 'a card line quoting words that end "in this"', app('cardwords', '2', '', ' "are working on USAID and DOD interests in this"')),
        ('GL', 'SOLIC glossed', app('cardwords', '4', '', ' SOLIC: Special Operations and Low-Intensity Conflict.')),
        ('GL', 'DTRA glossed', app('cardwords', '1', '', ' DTRA (Defense Threat Reduction Agency)')),
        ('GL', 'SP glossed', app('cardwords', '3', '', ' SP (the Administrator)')),
        ('GL', 'RIG glossed', app('cardwords', '1', '', ' RIG: the Russian Information Group')),
        ('TP', 'the Tampa trip said to be SOCOM', app('cardwords', '5', '', ' The trip to Tampa was the visit to USSOCOM.')),
        ('TP', 'the visit said to have taken place', app('cardwords', '5', '', ' The visit took place early in 2023.')),
        ('TP', 'the visit said done in one word', app('cardwords', '5', '', ' Vera Zakem visited.')),
        ('YR', 'the conference year printed against the correction', app('cardwords', '1', '', ' at the 2023 DoD Global Information Conference')),
        ('YR', 'a quotation cut from the subject to give the year', app('cardwords', '1', '', ' "2023 DOD Global Information Conference"')),
        ('H', 'a headline without its year', sete('headline', '5', '', text='A USAID paper for the Administrator')),
        ('N', 'a name without its table line', setc('N:knudsen030', basis='')),
        ('N', 'a role altered on the card', sete('role', '2', 'R:knudsen030', text='CMC Deputy Director')),
        ('N', 'a role no page gives', setc('R:zakem190', value='Chief Information Officer')),
        ('N', 'a name altered by one letter', setc('N:parzik079', value='Diana Parzick', printed_as='Diana Parzick')),
        ('N', 'a surname drawn outside a name element', app('cardwords', '3', '', ' Karan wrote back.')),
        ('T', 'a posted title shortened', setc('T:publication-079', value='Chat Log')),
        ('T', 'the conference file given another title', setc('T:batch-2-073', value='FYI: 2024 DOD Global Information Conference')),
        ('D', 'a date changed by one day', setc('D:d0511', value='May 12, 2022')),
        ('D', 'a date line no page prints', setc('D:d1217', where='mkaran@usaid.gov Meral Karan Friday, December 18, 2021 at 10:14:12 AM Eastern Standard Time')),
        ('D', 'a date in figures moved by one day', setc('D:d1031', value='Oct. 30, 2022')),
        ('D', 'a date in figures the page does not print', setc('D:d0306', printed_as='3/7/2023')),
        ('KW', "the card's words without their claim", sete('cardwords', '4', '', claims='F:none')),
        ('PR', 'a pronoun for a person', app('cardwords', '2', '', ' She wrote it.')),
        ('PR', 'a pronoun for the drafter', app('cardwords', '5', '', ' His plan.')),
        ('P', 'USAID said to have directed it', app('label', '3', '', ': USAID directed it')),
        ('U', 'a row id drawn', app('cardwords', '3', '', ' (N-0184)')),
        ('U', 'a folder name drawn', app('cardwords', '1', '', ' defense_cards')),
        ('V', 'an element without a claim', sete('label', '4', '', claims='')),
        ('D1', 'a held row (N-0247) back in data/rows.tsv', lambda s: s.rows.append(dict(s.rows[0], uid='N-0247'))),
        ('D1', 'a held row (N-0173) back in data/rows.tsv', lambda s: s.rows.append(dict(s.rows[0], uid='N-0173')))] + [
        ('OC', f'change {ch}, card {card}: the earlier wording drawn again', earlier_again(card, now, first)) for ch, card, now, first, _ in OC] + [
        ('OC', 'change 1: one word of the after words turned', sete('cardwords', '3', 'K:neg055', text='Neither page ties the letters SP to a name, and neither says if the trip or the briefing took place. ')),
        ('OC', 'change 1: the source line without the memo', sete('source', '3', 'T:publication-003', text='Staff Chat Log, pp. 1-2')),
        ('OC', 'the words taken back, in another line', app('cardwords', '4', '', ' No page shows the trip, the memo or the briefing.')),
        ('OC', 'SP said to be the Administrator', app('cardwords', '3', '', ' SP is Administrator Power.')),
        ('OC', 'the memo of February 22, 2022 said to be the memo of the chat', app('cardwords', '3', 'K:memo003', ' This is the memo of this chat.'))]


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
        for x in NOTES:
            print('note', x)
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
