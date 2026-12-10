"""check_figure.py: checks every element of the card on the passages by what each is about against its claims, the classed table,
the checked passages and the pages. Python only.

  python3 -I -B check_figure.py --data DATA [--control]

DATA is the data repository (DATA/usaid_files.sqlite, opened read-only: tables documents and pages). Reads elements.tsv, claims.tsv
and data/ beside this file. One line per rule; the run ends "CHECK PASS <n> elements" or "CHECK FAIL". The rules:
  V  every claim an element cites is in claims.tsv; every element cites one
  C  every count equals its recount from data/kinds.tsv (one line per distinct passage; a line's class is its merged_class where it
     has one, else its kind): a count by kind (claim kind count_kind, basis "<class>; distinct passages") only for a class the
     ruled table prints, never for "not decidable on the page" and never for "passing" alone; the passages whose page does not
     settle it a plain count; every count element prints its claim's value; the total is the number of lines
  W  every class is drawn in the ruler's words and only those (the list below); no element outside quotation marks says "worked
     together", "work together", "times", "contacts" or "meetings", or "passing" outside the merged class's words
  O  the rows stand in the ruler's order (guarding, together, asking, judging, its own work, neither) and the passages whose page
     does not settle it last, marked "no kind"
  F  the foot's list of how many of each count rest on the page's words equals the recount (from_the_words no), row by row, and
     the foot says a kind is what a passage is about, not that the thing was done
  Q1 every quotation stands word for word inside the quotation of the checked passage it names (data/rows.tsv), after folding
     (typographic quotation marks made plain, white space collapsed); a quotation in pieces joined by " ... " has every piece
     inside it, in order
  Q2 and on that passage's page (DATA table pages), the pieces in order
  Q3 a quotation has at most 25 words
  Q4 every run in quotation marks in any element is the text of a quotation claim that element cites
  S  a quotation of a passage that has a drawn_as stands inside ONE piece of it
  CL a quotation's class is the table's: its row is one of the rows of its passage in data/kinds_passages.tsv, that passage's
     class is the class of the row of the card it is drawn in
  G  every quotation names the GEC in its own words ("GEC" or "Global Engagement Center")
  R  no quotation repeats words an earlier card draws (data/earlier_cards.tsv): neither holds the other, and they share no run of
     8 words
  K  whose words: every quotation's whose_words is the column whose of its passage in data/rows.tsv and of data/quotes.tsv
  H  the headline and the kicker carry a year (2020 to 2024) where they name State, the GEC or the Global Engagement Center
  N  every name and role claim rests on a line of the names table (basis "NAMES line ..."); name and role stand on the page
  T  every file title drawn is the title on usaid.gov, whole
  D  every date's printed form stands on its page, inside its date line, and is the same day; a date element draws its claim's date
  A  where the card's words say what a briefer is for, the date of that meeting stands inside those words ("for the meeting of
     <date>"), the element cites that date's claim, and no date element follows them as if it were a date of the briefer
  M  how the passages were classed is said as it was done, one AI model reading each passage twice: the foot says "each classed twice
     by an AI model, the two readings blind to each other, every difference ruled on its page in a third reading."; REPRODUCE.md
     beside this file says "twice by an AI model, in two readings blind to each other" and "because the two readings did not agree
     on them at the bar"; neither the card nor REPRODUCE.md speaks of two AI models or of two readers
  PR no pronoun for a person outside quotation marks
  P  no word outside quotation marks says anyone ordered, directed, tasked, ran, coordinated, funded or instructed anything
  U  no row id (E-0000, Q-000, P-000) and no folder name (words joined by an underscore) is drawn
--control plants faults in memory, one at a time; each must be reported by its own rule.
"""
import argparse
import collections
import copy
import csv
import json
import re
import sqlite3
import sys
from pathlib import Path

csv.field_size_limit(10**9)
HERE = Path(__file__).resolve().parent
ORDER = ['guarding', 'together', 'asking', 'judging', 'its own work', 'neither']
WORDS = {'guarding': 'passages about USAID guarding its ground from the GEC',
         'together': 'passages about USAID and the GEC working with each other or passing each other information',
         'asking': 'passages about USAID asking the GEC for something',
         'judging': 'passages that judge the GEC or its work',
         'its own work': "passages about the GEC's own work",
         'neither': 'passages that only list or cite the GEC'}
UNDECIDED = ('not decidable on the page', 'passages whose page does not settle it', 'no kind')
UNIT = 'distinct passages'
METHOD_FOOT = 'each classed twice by an AI model, the two readings blind to each other, every difference ruled on its page in a third reading.'
METHOD_REPRODUCE = ('twice by an AI model, in two readings blind to each other', 'because the two readings did not agree on them at the bar')
NOT_THE_METHOD = r'\b(two|2) (AI )?models\b|\bAI models\b|\btwo readers\b|\bthe readers\b'
ACTS = r'\b(ordered|orders|directed|directs|tasked|tasks|ran|coordinated|coordinates|funded|instructed)\b'
PRON = r'\b(he|she|him|her|his|hers)\b'
BANNED = r'\b(worked together|work together|times|contacts|meetings)\b'
MONTHS = 'January February March April May June July August September October November December'.split()


def tsv(p):
    with open(p, newline='', encoding='utf-8') as f:
        return list(csv.DictReader(f, delimiter='\t'))


def fold(t):
    for a, b in (('‘', "'"), ('’', "'"), ('“', '"'), ('”', '"'), ('–', '-'), ('—', '-'), ('​', ''), (' ', ' ')):
        t = t.replace(a, b)
    return re.sub(r'\s+', ' ', t).strip()


def bare(t):
    return re.sub(r'"[^"]*"', '""', t)


def pieces(v):
    return [x.strip() for x in re.split(r'\s\.\.\.\s', v) if x.strip()]


def in_order(ps, text):
    at = 0
    for p in ps:
        j = text.find(fold(p), at)
        if j < 0:
            return False
        at = j + len(fold(p))
    return True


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
        self.kinds = tsv(HERE / 'data' / 'kinds.tsv')
        self.kp = tsv(HERE / 'data' / 'kinds_passages.tsv')
        self.quotes = tsv(HERE / 'data' / 'quotes.tsv')
        self.people = tsv(HERE / 'data' / 'people.tsv')
        self.earlier = tsv(HERE / 'data' / 'earlier_cards.tsv')
        self.elements = tsv(HERE / 'elements.tsv')
        self.claims = tsv(HERE / 'claims.tsv')
        rp = HERE / 'REPRODUCE.md'
        self.reproduce = rp.read_text(encoding='utf-8') if rp.exists() else ''


def cls(k):
    return k['merged_class'] or k['kind']


def check(s):
    out = collections.defaultdict(list)
    C = {c['id']: c for c in s.claims}
    R = {r['uid']: r for r in s.rows}
    E = s.elements
    # V
    for e in E:
        cl = e['claims'].split()
        if not cl:
            out['V'].append(f'{e["element"]} cites no claim')
        for c in cl:
            if c not in C:
                out['V'].append(f'{e["element"]} cites {c}, not in claims.tsv')
    # C
    n = collections.Counter(cls(k) for k in s.kinds)
    nw = collections.Counter(cls(k) for k in s.kinds if k['from_the_words'] == 'no')
    printable = {cls(k) for k in s.kinds if k['printable'] == 'yes'}
    for c in s.claims:
        if c['kind'] == 'count_kind':
            parts = [x.strip() for x in c['basis'].split(';')]
            if len(parts) != 2 or parts[1] != UNIT:
                out['C'].append(f'{c["id"]}: basis {c["basis"]!r} is not "<class>; {UNIT}"')
                continue
            k = parts[0]
            if k not in printable or k not in WORDS:
                out['C'].append(f'{c["id"]}: {k!r} is not a class the ruled table prints as a count')
            elif str(n[k]) != c['value']:
                out['C'].append(f'{c["id"]}: says {c["value"]}, the table counts {n[k]} of {k!r}')
        elif c['kind'] == 'count':
            m = re.match(r'C:nw_(.+)$', c['id'])
            if c['id'] == 'C:n_runs':
                want = len(s.kinds)
            elif c['id'] == 'C:n_undecided':
                want = n[UNDECIDED[0]]
            elif m:
                want = nw[m[1].replace('_', ' ')]
            elif c['id'] in ('C:y0', 'C:y1', 'C:n_files'):
                continue
            else:
                out['C'].append(f'{c["id"]}: a count this check does not know')
                continue
            if str(want) != c['value']:
                out['C'].append(f'{c["id"]}: says {c["value"]}, the recount is {want}')
    for e in E:
        if e['kind'] == 'count':
            cc = [C[c] for c in e['claims'].split() if c in C and C[c]['kind'] in ('count', 'count_kind')]
            if len(cc) != 1 or cc[0]['value'] != e['text']:
                out['C'].append(f'{e["element"]}: draws {e["text"]!r}, its count claim says {[x["value"] for x in cc]}')
    if sum(n.values()) != len(s.kinds):
        out['C'].append('the classes do not add up to the lines of the table')
    # W and O
    rows_drawn = []
    for e in E:
        if e['kind'] == 'class':
            ck = [C[c] for c in e['claims'].split() if c in C and C[c]['kind'] in ('count_kind', 'count')]
            k = ck[0]['basis'].split(';')[0].strip() if ck and ck[0]['kind'] == 'count_kind' else (UNDECIDED[0] if ck and ck[0]['id'] == 'C:n_undecided' else None)
            want = WORDS.get(k) or (UNDECIDED[1] if k == UNDECIDED[0] else None)
            if e['text'] != want:
                out['W'].append(f'{e["element"]}: class {k!r} drawn as {e["text"]!r}; the ruler gives {want!r}')
            rows_drawn.append((k, e['element']))
    for e in E:
        t = bare(e['text'])
        if re.search(BANNED, t, re.I):
            out['W'].append(f'{e["element"]}: {re.search(BANNED, t, re.I)[0]!r} outside quotation marks')
        if re.search(r'\bpassing\b', t, re.I) and WORDS['together'] not in t:
            out['W'].append(f'{e["element"]}: "passing" outside the merged class\'s words: {t[:80]!r}')
    if [k for k, _ in rows_drawn] != ORDER + [UNDECIDED[0]]:
        out['O'].append(f'rows drawn in the order {[k for k, _ in rows_drawn]}')
    else:
        last = rows_drawn[-1][1]
        i = [x['element'] for x in E].index(last)
        if i + 1 >= len(E) or E[i + 1]['kind'] != 'tag' or E[i + 1]['text'] != UNDECIDED[2]:
            out['O'].append('the passages whose page does not settle it are not marked "no kind"')
    # F
    feet = [e for e in E if e['kind'] == 'count_foot']
    want = ', '.join(str(nw[k]) for k in ORDER)
    if len(feet) != 1 or f'row by row: {want}.' not in feet[0]['text']:
        out['F'].append(f'the foot does not give, row by row, {want}')
    if not feet or 'A kind is what a passage is about, not that the thing was done.' not in feet[0]['text'] or f'{len(s.kinds)} in all' not in feet[0]['text']:
        out['F'].append('the foot does not say what a kind is, or the total')
    # quotations
    Q = {q['qid']: q for q in s.quotes}
    KP = {k['passage']: k for k in s.kp}
    row_of = {}
    cur = None
    for e in E:
        if e['kind'] == 'class':
            cur = [k for k, el in rows_drawn if el == e['element']][0]
        if e['kind'] == 'quote':
            row_of[e['element']] = cur
    for e in E:
        if e['kind'] != 'quote':
            continue
        qc = [C[c] for c in e['claims'].split() if c in C and C[c]['kind'] == 'quote']
        if len(qc) != 1:
            out['Q4'].append(f'{e["element"]}: cites {len(qc)} quotation claims')
            continue
        c = qc[0]
        q = Q.get(c['id'][2:])
        r = R.get(c['passage'])
        if not q or not r:
            out['Q1'].append(f'{c["id"]}: no quotes.tsv line or no checked passage {c["passage"]}')
            continue
        ps = pieces(c['value'])
        if not in_order(ps, fold(r['quote'])):
            out['Q1'].append(f'{c["id"]}: not word for word inside the quotation of {c["passage"]}')
        if r['doc_id'] != c['document'] or r['page'] != c['page']:
            out['Q1'].append(f'{c["id"]}: the passage stands on {r["doc_id"]} p. {r["page"]}, the claim says {c["document"]} p. {c["page"]}')
        if not any(in_order(ps, t) for t in s.pages.get((c['document'], int(c['page'])), [])):
            out['Q2'].append(f'{c["id"]}: not on {c["document"]} p. {c["page"]}')
        if sum(len(p.split()) for p in ps) > 25:
            out['Q3'].append(f'{c["id"]}: {sum(len(p.split()) for p in ps)} words')
        if r['drawn_as'] and not any(all(fold(p) in fold(x) for p in ps) for x in r['drawn_as'].split(' | ')):
            out['S'].append(f'{c["id"]}: not inside one piece of the drawn_as of {r["uid"]}')
        k = KP.get(q['passage'])
        if not k or c['passage'] not in k['uids'].split() or cls(k) != q['class'] or q['class'] != row_of.get(e['element']):
            out['CL'].append(f'{c["id"]}: row {c["passage"]}, passage {q["passage"]}: the table\'s class {cls(k) if k else None!r}, '
                             f'quotes.tsv {q["class"]!r}, drawn in the row of {row_of.get(e["element"])!r}')
        if not re.search(r'\bGEC\b|Global Engagement Center', c['value']):
            out['G'].append(f'{c["id"]}: the quotation does not name the GEC')
        for x in s.earlier:
            a, b = fold(x['words']).lower(), fold(c['value']).lower()
            w1, w2 = a.split(), b.split()
            g1 = {' '.join(w1[i:i + 8]) for i in range(len(w1) - 7)}
            if a and (a in b or b in a or any(' '.join(w2[i:i + 8]) in g1 for i in range(len(w2) - 7))):
                out['R'].append(f'{c["id"]}: repeats words the earlier card {x["pack"]} draws ({x["document"]} p. {x["page"]})')
                break
        if not e['whose_words'] or e['whose_words'] != r['whose'] or e['whose_words'] != q['whose']:
            out['K'].append(f'{e["element"]}: whose_words {e["whose_words"]!r}; rows.tsv {r["whose"]!r}; quotes.tsv {q["whose"]!r}')
    for e in E:
        runs = re.findall(r'"([^"]+)"', fold(e['text']))
        vals = [fold(C[c]['value']) for c in e['claims'].split() if c in C and C[c]['kind'] == 'quote']
        for run in runs:
            if run not in vals:
                out['Q4'].append(f'{e["element"]}: quoted run {run[:60]!r} is no quotation claim it cites')
    # H
    for e in E:
        if e['kind'] in ('headline', 'kicker') and re.search(r'State|GEC|Global Engagement Center', bare(e['text'])) and not re.search(r'\b202[0-4]\b', e['text']):
            out['H'].append(f'{e["element"]}: names State or the GEC without a year')
    # N
    for c in s.claims:
        if c['kind'] in ('name', 'role'):
            if not c['basis'].startswith('NAMES line '):
                out['N'].append(f'{c["id"]}: basis {c["basis"][:60]!r} is no line of the names table')
            pt = s.pages.get((c['document'], int(c['page'] or 0)), [])
            if not any(fold(c['printed_as']) in t for t in pt) or fold(c['value']) not in fold(c['printed_as']):
                out['N'].append(f'{c["id"]}: {c["value"]!r} (printed {c["printed_as"]!r}) not on {c["document"]} p. {c["page"]}')
    # T
    for c in s.claims:
        if c['kind'] == 'title' and s.titles.get(c['document']) != c['value']:
            out['T'].append(f'{c["id"]}: {c["value"]!r} is not the title on usaid.gov ({s.titles.get(c["document"])!r})')
    for e in E:
        if e['kind'] == 'source':
            tc = [C[c] for c in e['claims'].split() if c in C and C[c]['kind'] == 'title']
            if not tc or not e['text'].startswith(tc[0]['value'] + ', p. '):
                out['T'].append(f'{e["element"]}: {e["text"]!r} does not draw its title whole')
    # D
    for c in s.claims:
        if c['kind'] == 'date':
            pt = s.pages.get((c['document'], int(c['page'])), [])
            if not any(fold(c['where']) in t for t in pt) or fold(c['printed_as']) not in fold(c['where']) or day(c['printed_as']) != day(c['value']) or not day(c['value']):
                out['D'].append(f'{c["id"]}: {c["value"]!r} against {c["printed_as"]!r} in {c["where"]!r} on {c["document"]} p. {c["page"]}')
    for e in E:
        if e['kind'] == 'date':
            dc = [C[c] for c in e['claims'].split() if c in C and C[c]['kind'] == 'date']
            if len(dc) != 1 or dc[0]['value'] != e['text']:
                out['D'].append(f'{e["element"]}: draws {e["text"]!r}, not its claim\'s date')
    # A
    for i, e in enumerate(E):
        if e['kind'] == 'cardwords' and re.search(r'\bbriefer for\b', e['text']):
            dc = [C[c] for c in e['claims'].split() if c in C and C[c]['kind'] == 'date']
            m = re.search(r'\bbriefer for the meeting of ([A-Z][a-z]+\.? \d{1,2}, \d{4}) with\b', e['text'])
            if not m or len(dc) != 1 or dc[0]['value'] != m[1]:
                out['A'].append(f'{e["element"]}: the meeting\'s date does not stand inside the briefer\'s words as its date claim gives it')
            if i + 1 < len(E) and E[i + 1]['kind'] == 'date':
                out['A'].append(f'{e["element"]}: a date element ({E[i + 1]["text"]!r}) follows the briefer\'s words')
    # M
    feet = [e for e in E if e['kind'] == 'count_foot']
    if len(feet) != 1 or METHOD_FOOT not in feet[0]['text']:
        out['M'].append('the foot does not say how the passages were classed in the words of the method')
    for e in E:
        if re.search(NOT_THE_METHOD, bare(e['text']), re.I):
            out['M'].append(f'{e["element"]}: {re.search(NOT_THE_METHOD, bare(e["text"]), re.I)[0]!r}')
    rt = ' '.join(s.reproduce.split())
    for w in METHOD_REPRODUCE:
        if w not in rt:
            out['M'].append(f'REPRODUCE.md does not say {w!r}')
    if re.search(NOT_THE_METHOD, bare(rt), re.I):
        out['M'].append(f'REPRODUCE.md: {re.search(NOT_THE_METHOD, bare(rt), re.I)[0]!r}')
    # PR, P, U
    for e in E:
        t = bare(e['text'])
        if re.search(PRON, t, re.I):
            out['PR'].append(f'{e["element"]}: {re.search(PRON, t, re.I)[0]!r}')
        if re.search(ACTS, t, re.I):
            out['P'].append(f'{e["element"]}: {re.search(ACTS, t, re.I)[0]!r}')
        if re.search(r'\b[EPQ]-\d{3,4}\b|\w+_\w+', e['text']):
            out['U'].append(f'{e["element"]}: {re.search(r"[EPQ]-[0-9]{3,4}|[A-Za-z0-9]+_[A-Za-z0-9_]+", e["text"])[0]!r}')
    return out


RULES = ['V', 'C', 'W', 'O', 'F', 'Q1', 'Q2', 'Q3', 'Q4', 'S', 'CL', 'G', 'R', 'K', 'H', 'N', 'T', 'D', 'A', 'M', 'PR', 'P', 'U']


def plants(s):
    """each plant: (name, the rule that must report it, a function that changes a deep copy of the state)"""
    def el(s, kind, i=0):
        return [e for e in s.elements if e['kind'] == kind][i]

    def cl(s, cid):
        return [c for c in s.claims if c['id'] == cid][0]

    def qrow(s, qid):
        return [q for q in s.quotes if q['qid'] == qid][0]

    def briefer_dated_apart(s):
        e = el(s, 'cardwords')
        d = [c for c in e['claims'].split() if c.startswith('D:')][0]
        e.update(text=re.sub(r'for the meeting of [A-Z][a-z]+\.? \d{1,2}, \d{4} with', 'for a meeting with', e['text']),
                 claims=' '.join(c for c in e['claims'].split() if not c.startswith('D:')))
        s.elements.insert(s.elements.index(e) + 1, {'element': 'c1.date08', 'card': '1', 'kind': 'date', 'text': cl(s, d)['value'],
                                                    'claims': d, 'waiting': '', 'whose_words': ''})
    P = [
        ('a count by kind off by one', 'C', lambda s: cl(s, 'CK:together').update(value=str(int(cl(s, 'CK:together')['value']) + 1))),
        ('a count element that differs from its claim', 'C', lambda s: el(s, 'count', 1).update(text='43')),
        ('a count of "passing" alone', 'C', lambda s: s.claims.append(dict(cl(s, 'CK:together'), id='CK:passing', basis='passing; distinct passages', value='7'))),
        ('the passages whose page does not settle it as a count by kind', 'C', lambda s: s.claims.append(dict(cl(s, 'CK:together'), id='CK:nd', basis='not decidable on the page; distinct passages', value='28'))),
        ('the merged class in other words', 'W', lambda s: el(s, 'class', 1).update(text='passages about USAID and the GEC working together')),
        ('a class word changed', 'W', lambda s: el(s, 'class', 3).update(text='passages that criticize the GEC or its work')),
        ('"times" in the headline', 'W', lambda s: el(s, 'headline').update(text=el(s, 'headline')['text'].replace('42 passages', '42 times'))),
        ('"passing" alone in the foot', 'W', lambda s: el(s, 'count_foot').update(text=el(s, 'count_foot')['text'] + ' 7 of them on passing.')),
        ('two rows swapped', 'O', lambda s: (lambda a, b: (a.update(text=b['text'], claims=b['claims']), None))(el(s, 'class', 2), copy.deepcopy(el(s, 'class', 3)))),
        ('the undecided row without "no kind"', 'O', lambda s: el(s, 'tag').update(text='kind')),
        ('the foot list off in one place', 'F', lambda s: el(s, 'count_foot').update(text=el(s, 'count_foot')['text'].replace('0, 10, 3', '0, 11, 3'))),
        ('the foot without what a kind is', 'F', lambda s: el(s, 'count_foot').update(text=el(s, 'count_foot')['text'].replace('A kind is what a passage is about, not that the thing was done. ', ''))),
        ('a word of a quotation changed', 'Q1', lambda s: cl(s, 'Q:q_together').update(value=cl(s, 'Q:q_together')['value'].replace('temporarily', 'permanently'))),
        ('a quotation on another page', 'Q2', lambda s: (cl(s, 'Q:q_judging').update(page='3'), [r.update(page='3') for r in s.rows if r['uid'] == 'E-0051'])),
        ('a quotation over 25 words', 'Q3', lambda s: [x.update(value=x['value'] + ' since its inception in March 2016,') for x in (cl(s, 'Q:q_judging'),)]),
        ('an element quoting words of no claim it cites', 'Q4', lambda s: el(s, 'cardwords').update(text='USAID\'s briefer: "we decided"')),
        ('a quotation outside the one piece of its drawn_as', 'S', lambda s: [r.update(drawn_as='While the GEC receives | appropriations') for r in s.rows if r['uid'] == 'E-0277']),
        ('a quotation of another class beside a row', 'CL', lambda s: (qrow(s, 'q_judging').update(uid='E-0094', passage='P-049', **{'class': 'together'}), cl(s, 'Q:q_judging').update(passage='E-0094'))),
        ('a quotation whose row is not in its passage', 'CL', lambda s: qrow(s, 'q_guarding').update(passage='P-048')),
        ('a quotation that does not name the GEC', 'G', lambda s: cl(s, 'Q:q_together').update(value='to temporarily detail Ms. Rebecca Webb to DDI\'s DRG Center.')),
        ('a quotation an earlier card draws', 'R', lambda s: s.earlier.append({'pack': 'planted', 'document': 'publication-039', 'page': '1', 'words': 'USAID developed the attached MOU with the Department of State\'s GEC'})),
        ('a memo drawn as the briefer', 'K', lambda s: el(s, 'quote', 1).update(whose_words='usaid_briefer_red_flags')),
        ('a kicker without a year', 'H', lambda s: el(s, 'kicker').update(text=re.sub(r', 2020 to 2024', '', el(s, 'kicker')['text']))),
        ('a name claim without its table line', 'N', lambda s: cl(s, 'N:fickenscher').update(basis='as printed')),
        ('a role the page does not print', 'N', lambda s: cl(s, 'R:walsh020').update(value='Deputy Administrator', printed_as='Johnny Walsh, Deputy Administrator')),
        ('a title cut short', 'T', lambda s: cl(s, 'T:publication-039').update(value='Rebecca Webb Memo')),
        ('a date a day off', 'D', lambda s: cl(s, 'D:d_together').update(value='April 21, 2022')),
        ('a pronoun outside quotation marks', 'PR', lambda s: el(s, 'cardwords').update(text=el(s, 'cardwords')['text'] + '; she wrote it')),
        ('an act stated outside quotation marks', 'P', lambda s: el(s, 'class', 4).update(text="passages about the GEC's own work it funded")),
        ('a row id drawn', 'U', lambda s: el(s, 'source').update(text=el(s, 'source')['text'] + ' (E-0277)')),
        ('an element citing a claim that is not there', 'V', lambda s: el(s, 'mast').update(claims='F:nothing_here')),
        ('the briefer\'s words without the meeting\'s date, and the date after them as an element of its own', 'A', briefer_dated_apart),
        ('the foot\'s method words as "two AI models blind to each other"', 'M', lambda s: el(s, 'count_foot').update(
            text=el(s, 'count_foot')['text'].replace(METHOD_FOOT[:-1], 'each classed by two AI models blind to each other, every difference ruled on its page'))),
        ('REPRODUCE.md: "by two AI models working blind to each other"', 'M', lambda s: setattr(s, 'reproduce', s.reproduce.replace(
            'twice by an AI model, in two readings blind to each other', 'by two AI models working blind to each other'))),
        ('REPRODUCE.md: "because the two readers could not tell them apart at the bar"', 'M', lambda s: setattr(s, 'reproduce', s.reproduce.replace(
            'because the two readings did not agree on them at the bar', 'because the two readers could not tell them apart at the bar'))),
    ]
    return P


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--data', required=True)
    ap.add_argument('--control', action='store_true')
    a = ap.parse_args()
    s = State(a.data)
    if not a.control:
        out = check(s)
        for r in RULES:
            print(f'{r}: ' + ('ok' if not out[r] else 'FAIL ' + '; '.join(out[r][:4])))
        bad = sum(len(v) for v in out.values())
        print(f'CHECK PASS {len(s.elements)} elements' if not bad else f'CHECK FAIL ({bad})')
        sys.exit(1 if bad else 0)
    base = check(s)
    if any(base.values()):
        print('the card itself fails: no control')
        sys.exit(1)
    P = plants(s)
    ok = 0
    for name, rule, f in P:
        t = copy.deepcopy(s)
        f(t)
        got = check(t)
        hit = bool(got[rule])
        ok += hit
        print(f'{"reported" if hit else "NOT REPORTED"} by {rule}: {name}')
    print(f'CONTROL PASS: {ok} of {len(P)} changes reported' if ok == len(P) else f'CONTROL FAIL: {ok} of {len(P)} changes reported')
    sys.exit(0 if ok == len(P) else 1)


if __name__ == '__main__':
    main()
