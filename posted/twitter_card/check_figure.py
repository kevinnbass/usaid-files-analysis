"""check_figure.py: checks every element of this card against its claims, the checked passages and the pages. Python only.

  python3 -I -B check_figure.py --data DATA [--control] [--also FILE ...]

DATA is the data repository (DATA/usaid_files.sqlite, opened read-only: tables documents and pages). Reads elements.tsv, claims.tsv
and data/ beside this file. One line per rule; the run ends "CHECK PASS <n> elements" or "CHECK FAIL". The rules:
  V  every claim an element cites is in claims.tsv; every element cites one
  Q1 every quotation stands word for word inside the quotation of the checked passage it names (data/rows.tsv), after folding
     (typographic quotation marks made plain, dashes plain, white space collapsed), on that passage's file and page
  Q2 and on that page (DATA table pages)
  Q3 a quotation has at most 25 words
  Q4 every run in quotation marks in any element lies inside a quotation or page-words claim that element cites (a quotation
     may hold the page's own inner quotation marks: "different way", "carousel")
  W  the drawn quotations of each passage, in page order, with the page's word "until" between two of them for the draft, give
     the passage whole: Google's remark keeps its condition ("If Twitter takes", "there may be consideration"); the draft's second
     sentence is never drawn without its first
  K  whose words: every quotation's whose_words is the column whose of its passage; a box's voice fits its words
  X  no number on the card but dates and page numbers; never drawn: "(SBU)"; a year, month or season on the undated draft; a name
     beside "new leadership"; Twitter's owner by name; a word that the government threatened, punished, pressed, pressured,
     coerced, forced or demanded (outside quotation marks); a line that USAID asked Twitter or X for anything; a gloss of the
     "carousel"; the readout said to be USAID's, State's or the GEC's; the files said to be two ("in two files": the text of more files
     names Twitter); a room no page names ("the room"); "bureaus" (no page's word for the list); "only" of the draft's time (the draft
     prints "in Myanmar in 2017" and "Since then" on p. 1); a tie of the draft to the approved guidance that no page makes
  H  the headline carries a year or the word "undated"
  N  a name and a role stand on the page the claim gives, and rest on page words or a line of the names table; a surname outside
     quotation marks stands only in a name element or one that cites that name
  T  every file title drawn is the title on usaid.gov, whole
  D  every date's printed form stands on its page, inside its date line, and is the same day; a date element draws its claim's date
  W2 page words that stand in no passage are on their page
  KW every line in the card's own words cites a card-words claim
  PR no pronoun for a person outside quotation marks
  U  no row id (M-0000, Q-000, P-000) and no folder name (words joined by an underscore) is drawn
  O  a source outside the files: every row of data/outside_sources.tsv names a file saved in data/outside_sources/ whose sha256 is the
     row's, an EDGAR address that holds its accession number, and sentences each found word for word in the file's text (tags taken
     out); every element and every sentence of an --also file that rests on such a source (it names Musk or Elon, a Form 8-K, a purchase
     or a merger, or prints a day of a month the source's dates fall in) gives only days the cited sentences print or the day filed, and
     only names the cited sentences print; on the card such an element cites the source's O: claim, and the claim is the row. A
     saved list of filings (.json) is read for the row's accession number: each "key value" the row cites is that record's; the day
     filed of a filing's row is the day a list's row gives for the same accession number. No filing is named "Form 8-K of" a day it
     does not print (on the card, in REPRODUCE.md, in data/card_words.tsv or in an --also file): the day filed is named as "filed".
--also FILE ...: texts set beside the card, read for rule O sentence by sentence.
--control plants faults in memory, one at a time; each must be reported by its own rule; it ends "CONTROL PASS: n of n changes reported".
"""
import argparse
import copy
import csv
import hashlib
import html
import json
import re
import sqlite3
import sys
from pathlib import Path

csv.field_size_limit(10**9)
HERE = Path(__file__).resolve().parent
PRON = r'\b(he|she|him|her|his|hers)\b'
MONTHS = 'January February March April May June July August September October November December'.split()
VOICE = {'readout': lambda w: w == 'readout', 'usaid': lambda w: w in ('usaid_draft',), 'card': lambda w: False}
RULES = ('V', 'Q1', 'Q2', 'Q3', 'Q4', 'W', 'K', 'X', 'H', 'N', 'T', 'D', 'W2', 'KW', 'PR', 'U', 'O')


def tsv(p):
    with open(p, newline='', encoding='utf-8') as f:
        return list(csv.DictReader(f, delimiter='\t'))


def fold(t):
    for a, b in (('‘', "'"), ('’', "'"), ('“', '"'), ('”', '"'), ('–', '-'), ('—', '-'), ('​', ''), (' ', ' ')):
        t = t.replace(a, b)
    return re.sub(r'\s+', ' ', t).strip()


def bare(t):
    """the element's own words: every run in quotation marks cut (outer marks pair at the start of a quotation and its end)"""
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
        self.pwords = tsv(HERE / 'data' / 'page_words.tsv')
        self.people = tsv(HERE / 'data' / 'people.tsv')
        self.elements = tsv(HERE / 'elements.tsv')
        self.claims = tsv(HERE / 'claims.tsv')
        osp = HERE / 'data' / 'outside_sources.tsv'
        self.outside = tsv(osp) if osp.exists() else []
        self.ofiles = {r['file_in_pack']: (HERE / r['file_in_pack']).read_bytes() for r in self.outside if (HERE / r['file_in_pack']).is_file()}
        self.also = {}
        self.packtext = {n: (HERE / n).read_text(encoding='utf-8') for n in ('REPRODUCE.md', 'data/card_words.tsv') if (HERE / n).exists()}


def htm_text(b):
    """a saved HTML filing's text: tags taken out, entities read, white space collapsed"""
    x = html.unescape(re.sub(r'(?s)<[^>]+>', ' ', b.decode('utf-8', 'replace')))
    return re.sub(r'\s+', ' ', x.replace('\xa0', ' ')).strip()


def iso_day(t):
    m = re.fullmatch(r'(\d{4})-(\d\d)-(\d\d)', t.strip())
    return (int(m[1]), int(m[2]), int(m[3])) if m else None


ALL_DAYS = r'\b(?:Jan|Feb|March|April|May|June|July|Aug|Sept|Oct|Nov|Dec)[a-z]*\.? \d{1,2},? \d{4}\b'
OUT_WORDS = r'(?i)\b(Musk|Elon|8-K|purchase[ds]?|merger)\b'


def outside_check(s, bad):
    """rule O"""
    rows = {r['source_id']: r for r in s.outside}
    days, names = {}, {}
    for r in s.outside:
        i = r['source_id']
        b = s.ofiles.get(r['file_in_pack'])
        if b is None or not r['file_in_pack'].startswith('data/outside_sources/'):
            bad['O'].append(f'{i}: no saved file {r["file_in_pack"]!r}'); continue
        if hashlib.sha256(b).hexdigest() != r['sha256']:
            bad['O'].append(f'{i}: the saved file is not the sha256 the row gives')
        if (r['edgar_address'] != f"https://data.sec.gov/submissions/CIK{int(r['filer_cik']):010d}.json") if r['file_in_pack'].endswith('.json') else \
                (r['accession_number'].replace('-', '') not in r['edgar_address'] or not r['edgar_address'].startswith('https://www.sec.gov/Archives/edgar/data/' + r['filer_cik'] + '/')):
            bad['O'].append(f'{i}: the EDGAR address does not hold the filer and the accession number')
        sents = [x.strip() for x in r['sentences'].split(' || ') if x.strip()]
        if r['file_in_pack'].endswith('.json'):
            try:
                rec = json.loads(b)['filings']['recent']
                k = rec['accessionNumber'].index(r['accession_number'])
                for x in sents:
                    key, _, val = x.partition(' ')
                    if str(rec.get(key, [None] * (k + 1))[k]) != val:
                        bad['O'].append(f'{i}: the saved list does not give {x!r} for {r["accession_number"]}')
                if rec['filingDate'][k] != r['day_filed']:
                    bad['O'].append(f'{i}: the day filed is not the saved list\'s')
            except (ValueError, KeyError, TypeError) as ex:
                bad['O'].append(f'{i}: the saved list cannot be read for its accession number ({ex.__class__.__name__})')
            sents = [x.split(' ', 1)[1] for x in sents if x.startswith(('filingDate ', 'reportDate '))]
            days[i] = {iso_day(x) for x in sents} | {iso_day(r['day_filed'])}
            names[i] = set()
            continue
        ft = htm_text(b)
        for x in sents:
            if x not in ft:
                bad['O'].append(f'{i}: a cited sentence is not in the saved file: {x[:70]!r}')
        days[i] = {day(m) for x in sents for m in re.findall(ALL_DAYS, x)} | {iso_day(r['day_filed'])}
        names[i] = {w.lower() for x in sents for w in re.findall(r'\b(Musk|Elon)\b', x)}
    months = {(d[0], d[1]) for v in days.values() for d in v if d}
    lists = [r for r in s.outside if r['file_in_pack'].endswith('.json')]
    for r in s.outside:
        if not r['file_in_pack'].endswith('.json') and not any(x['accession_number'] == r['accession_number'] and x['day_filed'] == r['day_filed'] for x in lists):
            bad['O'].append(f"{r['source_id']}: its day filed rests on no saved list of filings for its accession number")
    named = [('elements', ' '.join(e['text'] for e in s.elements))] + list(s.packtext.items()) + list(s.also.items())
    for nm, txt in named:
        if re.search(r'Form 8-K of (?:Jan|Feb|March|April|May|June|July|Aug|Sept|Oct|Nov|Dec)', fold(txt)):
            bad['O'].append(f'{nm}: a filing named "Form 8-K of" a day it does not print (the day filed is named as "filed")')

    def rests(t):
        return re.search(OUT_WORDS, t) or any(day(m) and day(m)[:2] in months for m in re.findall(ALL_DAYS, t))

    def judge(where, t, ids):
        ok_days = set().union(*[days.get(i, set()) for i in ids]) if ids else set()
        ok_names = set().union(*[names.get(i, set()) for i in ids]) if ids else set()
        for m in re.findall(ALL_DAYS, t):
            if day(m) not in ok_days and day(m) and day(m)[:2] in months:
                bad['O'].append(f'{where}: {m!r} is no day the cited sentences of the source print and not the day filed')
        for w in re.findall(r'\b(Musk|Elon)\b', t):
            if w.lower() not in ok_names:
                bad['O'].append(f'{where}: {w!r} is no name the cited sentences of the source print')
    cl = {c['id']: c for c in s.claims}
    for c in s.claims:
        if c['kind'] == 'outside':
            r = rows.get(c['id'][2:])
            if not r or c['value'] != r['sentences'] or c['document'] != r['file_in_pack'] or c['printed_as'] != r['day_filed']:
                bad['O'].append(f"{c['id']}: the claim is not its row of data/outside_sources.tsv")
    for e in s.elements:
        t = fold(e['text'])
        if not rests(t):
            continue
        ids = [i[2:] for i in e['claims'].split() if cl.get(i, {}).get('kind') == 'outside']
        if not ids:
            bad['O'].append(f"{e['element']}: rests on a source outside the files and cites none")
        judge(e['element'], t, ids)
    for name, text in s.also.items():
        for n, line in enumerate(text.split('\n'), 1):
            for x in re.split(r'(?<=[.!?])\s+(?=[A-Z"(])', fold(line)):
                if rests(x):
                    judge(f'{name}:{n}', x, list(rows))


DATE_WORDS = r'\b(?:Jan|Feb|March|April|May|June|July|Aug|Sept|Oct|Nov|Dec)[a-z]*\.? (?:\d{1,2}, )?\d{4}\b'
NOT_DRAWN = [(r'\(SBU\)|\bSBU\b', 'the marking "(SBU)", struck through on the page'),
             (r'(?i)\b(Musk|Elon)\b', "Twitter's owner by name"),
             (r'(?i)\b(threat(en)?(ed|s)?|punish(ed|es|ment)?|press(ed|es|ured?|uring)|pressure|coerc(ed|e|ion|ive)|forced?|demand(ed|s)?|retaliat\w*)\b', 'a word of threat or pressure'),
             (r"(?i)USAID (asked|requested|urged|wanted|told|pushed)|asked by USAID|at USAID.s request|because USAID", 'a line that USAID asked for something'),
             (r'(?i)carousel', 'a gloss of the carousel outside its quotation'),
             (r"(?i)(USAID's|State's|the State Department's|the GEC's|GEC) readout|readout (by|of|from) (USAID|State|the GEC|the State)", 'whose readout it is'),
             (r'(?i)new leadership', '"new leadership" outside its quotation'),
             (r'(?i)\bin two files\b', 'the files said to be two (the text of more files names Twitter)'),
             (r'(?i)\bthe room\b', 'a room no page names'),
             (r'(?i)\bbureaus?\b', 'a word for the list that no page prints'),
             (r'(?i)\bonly clock\b|\bits only\b', '"only" of the draft\'s time'),
             (r'(?i)approved guidance', 'a tie of the draft to the approved guidance that no page makes')]


def check(s):
    bad = {k: [] for k in RULES}
    cl = {c['id']: c for c in s.claims}
    rows = {r['uid']: r for r in s.rows}

    def whose_of(c):
        return rows.get(c['passage'], {}).get('whose', '') if c['passage'] else ''

    def page(c):
        try:
            return s.pages.get((c['document'], int(c['page'] or 0)), [])
        except ValueError:
            return []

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
            if day(c['printed_as']) != day(c['value']) or not day(c['value']):
                bad['D'].append(f"{i}: {c['value']} is not the printed {c['printed_as']}")
        elif k == 'page':
            if not any(fold(c['value']) in t for t in page(c)):
                bad['W2'].append(f"{i}: not on {c['document']} p. {c['page']}")
        elif k == 'name':
            if not (c['basis'].startswith('NAMES line') or c['basis'].startswith('ROW ') or c['basis'].startswith('PAGE WORDS:')):
                bad['N'].append(f'{i}: no line of the names table and no page words')
            if not any(fold(c['printed_as']) in t for t in page(c)):
                bad['N'].append(f"{i}: {c['printed_as']!r} not on {c['document']} p. {c['page']}")
            sur = next((p['surname'] for p in s.people if 'N:' + p['pid'] == i), '')
            if not sur or sur not in c['printed_as'] or sur not in c['value']:
                bad['N'].append(f'{i}: the surname is not the printed one')
        elif k == 'role':
            if not c['printed_as'] or not any(fold(c['printed_as']) in t for t in page(c)) or fold(c['value']) not in fold(c['printed_as']):
                bad['N'].append(f"{i}: role {c['value']!r} not as printed on {c['document']} p. {c['page']}")

    sur = {p['surname'] for p in s.people}
    for e in s.elements:
        ids = e['claims'].split()
        for i in ids:
            if i not in cl:
                bad['V'].append(f"{e['element']}: {i}")
        if not ids:
            bad['V'].append(f"{e['element']}: no claim")
        cs = [cl[i] for i in ids if i in cl]
        qv = [fold(c['value']) for c in cs if c['kind'] in ('quote', 'page')]
        t, out, kind = fold(e['text']), bare(fold(e['text'])), e['kind']
        for m in re.findall(r'"([^"]*)"', t):
            if m.strip(' ,.') and not any(m in v for v in qv):
                bad['Q4'].append(f"{e['element']}: {m!r} has no quotation claim")
        if kind == 'quote':
            ww = e.get('whose_words', '')
            if not ww:
                bad['K'].append(f"{e['element']}: a quotation without whose_words")
            for c in cs:
                if c['kind'] == 'quote' and ww and whose_of(c) != ww:
                    bad['K'].append(f"{e['element']}: drawn as {ww}, but {c['passage']} is {whose_of(c)!r}")
        if kind == 'label':
            voice = e.get('whose_words', '')
            ws = [whose_of(c) for c in cs if c['kind'] == 'quote']
            if voice not in VOICE:
                bad['K'].append(f"{e['element']}: a box without its voice ({voice!r})")
            elif any(not VOICE[voice](w) for w in ws):
                bad['K'].append(f"{e['element']}: a box of the voice {voice} over words that are {sorted(set(ws))}")
            if 'own words' in t:
                bad['K'].append(f"{e['element']}: \"own words\" over a readout or a draft")
        if kind == 'headline' and not re.search(r'\b20\d\d\b|\bundated\b', t, re.I):
            bad['H'].append(f"{e['element']}: no year and not undated")
        # X: no number but a date or a page number
        nums = re.sub(DATE_WORDS, '', out)
        nums = re.sub(r'\b(pp?\.|Form) [\d-]+( and \d+)?\b|\b8-K\b|\d{8} Alphabet|\bp\. \d\b', '', nums)
        if re.search(r'\d', nums):
            bad['X'].append(f"{e['element']}: a number that is no date and no page: {e['text'][:60]!r}")
        for pat, what in NOT_DRAWN:          # a quotation is held to its row by Q1; its inner quotation marks leave page words outside bare()
            if kind in ('quote', 'quote_page') and not what.startswith('the marking'):
                continue
            src = t if what.startswith('the marking') else out
            if re.search(pat, src):
                bad['X'].append(f"{e['element']}: {what}: {e['text'][:60]!r}")
        if kind in ('label', 'who', 'title', 'cardwords', 'source') and re.search(r'(?i)undated|draft', t) and re.search(r'\b20\d\d\b|\b(spring|summer|autumn|fall|winter)\b', out) and 'approved guidance' not in t and 'after' not in t:
            bad['X'].append(f"{e['element']}: a time put on the undated draft: {e['text'][:60]!r}")
        for n in sur:
            if re.search(r'(?<![\w-])' + re.escape(n) + r'\b', out) and kind not in ('source', 'title'):
                if kind != 'name' and not any(c['kind'] == 'name' and n in c['value'] for c in cs):
                    bad['N'].append(f"{e['element']}: {n} outside a name element and with no name claim")
        if kind == 'name':
            ns = [c for c in cs if c['kind'] == 'name']
            if not ns or not all(c['value'] in e['text'] for c in ns):
                bad['N'].append(f"{e['element']}: does not draw its name claim")
        if kind == 'role':
            for c in cs:
                if c['kind'] == 'role' and c['value'] != e['text']:
                    bad['N'].append(f"{e['element']}: does not draw {c['value']!r}")
        if kind in ('source', 'title'):
            for c in cs:
                if c['kind'] == 'title' and c['value'] not in e['text']:
                    bad['T'].append(f"{e['element']}: {c['value']!r} not drawn whole")
        if kind == 'date':
            for c in cs:
                if c['kind'] == 'date' and c['value'] != e['text']:
                    bad['D'].append(f"{e['element']}: draws {e['text']!r}, its claim says {c['value']!r}")
        if kind == 'cardwords' and not any(c['kind'] in ('card', 'fixed') for c in cs):
            bad['KW'].append(f"{e['element']}: the card's own words without a card-words claim")
        m = re.search(PRON, out, re.I)
        if m:
            bad['PR'].append(f"{e['element']}: {m[0]!r}")
        if re.search(r'\b[EWQPM]-\d{3,4}\b|[A-Za-z]_[A-Za-z]', t):
            bad['U'].append(e['element'])
    # W: each passage drawn whole, in page order; the condition kept; the second sentence with the first
    drawn = ' '.join(fold(e['text']) for e in s.elements if e['kind'] in ('quote', 'cardwords') and e['card'] in ('1', 1))
    for r in s.rows:
        qs = [fold(e['text']).strip('"') for e in s.elements if e['kind'] == 'quote'
              and any(cl.get(i, {}).get('passage') == r['uid'] for i in e['claims'].split())]
        joined = re.sub(r'\s+', ' ', ' '.join(qs))
        whole = fold(r['quote'])
        if r['uid'] == 'M-0049':
            joined = joined.replace('issues new leadership', 'issues until new leadership')
        if whole not in joined:
            bad['W'].append(f"{r['uid']}: its drawn quotations, joined in order, do not give the passage whole")
        if r['uid'] == 'M-0454':
            for e in s.elements:
                v = fold(e['text'])
                if 'may be consideration' in v and not any('If Twitter takes' in fold(x['text']) for x in s.elements if x['element'] != e['element'] and x['kind'] == 'quote') and 'If Twitter takes' not in v:
                    bad['W'].append(f"{e['element']}: the consequence drawn without its condition")
        if r['uid'] == 'M-0049' and 'Since then, civil society' in drawn and 'Twitter had a reputation' not in drawn:
            bad['W'].append('M-0049: the second sentence drawn without the first')
    # X, beside "new leadership": no name within the element that quotes it
    for e in s.elements:
        if 'new leadership' in e['text'] and re.search(r'\b[A-Z][a-z]+ [A-Z][a-z]+\b', bare(fold(e['text'])).replace('Twitter was', '')):
            names = [m for m in re.findall(r'\b[A-Z][a-z]+ [A-Z][a-z]+\b', bare(fold(e['text']))) if m not in ('An undated',)]
            if names:
                bad['X'].append(f"{e['element']}: a name beside \"new leadership\": {names}")
    outside_check(s, bad)
    return bad


def el(s, kind, has=''):
    return next(e for e in s.elements if e['kind'] == kind and has in e['text'])


def cm(s, i):
    return next(c for c in s.claims if c['id'] == i)


def earlier_notin(s):
    e = el(s, 'cardwords', "The draft's sentence on Twitter")
    e['text'] = "The draft's sentence on Twitter is not in the approved guidance, the action memo of "


def name_out(s, whole):
    """the name taken out of the cited sentences (whole: every sentence that names the buyer dropped), in the row and its claim alike"""
    for r in s.outside:
        xs = r['sentences'].split(' || ')
        xs = [x for x in xs if 'Musk' not in x] if whole else [x.replace(' by Mr. Musk.', '.') for x in xs]
        r['sentences'] = ' || '.join(xs)
        for c in s.claims:
            if c['id'] == 'O:' + r['source_id']:
                c['value'] = r['sentences']


def also_day(s):
    hit = [k for k, v in s.also.items() if 'Oct. 27, 2022' in v]
    assert hit, 'no text set beside the card prints Oct. 27, 2022'
    for k in hit:
        s.also[k] = s.also[k].replace('Oct. 27, 2022', 'Oct. 28, 2022')


def also_of(s):
    hit = [k for k, v in s.also.items() if 'Form 8-K, filed Oct. 31, 2022,' in v]
    assert hit
    s.also[hit[0]] = s.also[hit[0]].replace('Form 8-K, filed Oct. 31, 2022,', 'Form 8-K of Oct. 31, 2022,', 1)


def plants(s0):
    def qboth(s, i, v):
        old = cm(s, i)['value']
        cm(s, i)['value'] = v
        for e in s.elements:
            e['text'] = e['text'].replace(old, v)

    def add(kind, text, claims='F:x', whose=''):
        def f(s):
            s.elements.append({'element': 'c1.planted', 'card': '1', 'kind': kind, 'text': text, 'claims': claims, 'waiting': '', 'whose_words': whose})
            if claims == 'F:x':
                s.claims.append({'id': 'F:x', 'kind': 'fixed', 'value': text, 'passage': '', 'document': '', 'page': '', 'where': '', 'printed_as': '', 'basis': 'plant'})
        return f

    def drop_cond(s):          # the condition cut from Google's remark: the "If Twitter takes ..." quotation taken off the card
        e = el(s, 'quote', 'If Twitter takes')
        s.elements.remove(e)

    def drop_first(s):          # the draft's second sentence drawn without its first
        for h in ('For example, Twitter', 'new leadership cut most'):
            for e in [x for x in s.elements if x['kind'] in ('quote', 'headline') and h in x['text']]:
                s.elements.remove(e)

    def sbu(s):
        e = el(s, 'quote', 'When asked about Twitter')
        e['text'] = '(SBU) ' + e['text']

    def name_lead(s):
        e = el(s, 'quote', 'new leadership cut')
        e['text'] = e['text'] + ' (Elon Musk)'

    def name_lead2(s):
        e = el(s, 'headline')
        e['text'] = e['text'].replace('An undated USAID draft:', 'An undated USAID draft on Jack Dorsey and Twitter:')

    def readout_usaid(s):
        e = el(s, 'label', 'readout')
        e['text'] = e['text'].replace('a readout of a briefing', "USAID's readout of a briefing")

    def year_draft(s):
        e = el(s, 'label', 'Undated')
        e['text'] = 'Undated, from 2023: a USAID draft; no writer printed'

    return [
        ('W', 'the condition cut from Google\'s remark', drop_cond),
        ('X', 'the marking "(SBU)" drawn', sbu),
        ('X', 'a name put beside "new leadership" (Twitter\'s owner)', name_lead),
        ('X', 'a name put beside "new leadership" in the headline', name_lead2),
        ('W', "the draft's second sentence without the first", drop_first),
        ('X', 'a count on the card', add('cardwords', 'The files hold 75 passages that name Twitter.', 'K:noask')),
        ('X', 'a line that USAID asked Twitter for something', add('cardwords', 'USAID asked Twitter to restore its staff.', 'K:noask')),
        ('X', 'a line that the government pressured Twitter', add('cardwords', 'The government pressured Twitter.', 'K:noask')),
        ('X', 'a gloss of the carousel', add('cardwords', 'The carousel is the box of news at the top of a search.', 'K:goes')),
        ('X', 'the readout said to be USAID\'s', readout_usaid),
        ('X', 'a year put on the undated draft', year_draft),
        ('Q1', 'one word of a quotation altered', lambda s: qboth(s, 'Q:may', "there will be consideration to revisit Twitter's inclusion in the Google search \"carousel\" updating process.")),
        ('Q1', 'a quotation pointed at the other passage', lambda s: cm(s, 'Q:since').update(passage='M-0454')),
        ('Q2', 'a quotation pointed at another page', lambda s: cm(s, 'Q:asked').update(page='3')),
        ('Q3', 'a quotation run past 25 words', lambda s: qboth(s, 'Q:since', cm(s, 'Q:since')['value'] + ' word' * 10)),
        ('Q4', 'words in quotation marks that no claim carries', lambda s: el(s, 'cardwords', 'Who asked').update(text=el(s, 'cardwords', 'Who asked')['text'] + ' "we asked them"')),
        ('K', "the draft's words drawn as the readout's", lambda s: el(s, 'quote', 'Since then').update(whose_words='readout')),
        ('K', 'the readout in the box of the draft', lambda s: el(s, 'label', 'readout').update(whose_words='usaid')),
        ('H', 'a headline with no year and not undated', lambda s: el(s, 'headline').update(text=el(s, 'headline')['text'].replace('An undated USAID draft', 'A USAID draft'))),
        ('N', 'a name on a page that does not print it', lambda s: cm(s, 'N:zakem').update(page='4')),
        ('N', 'a role that is not the printed one', lambda s: cm(s, 'R:zakem').update(value='Chief Digital Democracy and Rights Officer')),
        ('T', 'a title not the posted one', lambda s: cm(s, 'T:batch-2-068').update(value='IIR Mission Guidance: Trust and Safety Section')),
        ('D', 'a date not the printed day', lambda s: cm(s, 'D:d1207').update(value='December 8, 2022')),
        ('W2', 'page words not on their page', lambda s: cm(s, 'W:clock').update(page='1')),
        ('KW', "the card's own words without a claim", lambda s: el(s, 'cardwords', 'Who asked').update(claims='T:batch-2-068')),
        ('PR', 'a pronoun for a person', lambda s: el(s, 'cardwords', 'Who asked').update(text='Who asked about Twitter, she does not say.')),
        ('U', 'a row id drawn', lambda s: el(s, 'source', 'Draft').update(text=el(s, 'source', 'Draft')['text'] + ' (M-0049)')),
        ('V', 'a claim cited that does not exist', lambda s: el(s, 'cardwords', 'Who asked').update(claims='K:nothing')),
        ('X', 'the earlier mast: "Twitter in two files"', lambda s: el(s, 'mast').update(text=el(s, 'mast')['text'].replace('in two of the files', 'in two files'))),
        ('X', 'the earlier line of those present: "In the room ... bureaus of State"', lambda s: el(s, 'cardwords', 'Attendees').update(text='In the room, as p. 1 lists it: bureaus of State; USAID, ')),
        ('X', 'the earlier line of the draft\'s time: "Its only clock"', lambda s: el(s, 'cardwords', 'On p. 3').update(text='Its only clock, on p. 3:')),
        ('X', 'the earlier line on the guidance: "not in the approved guidance"', earlier_notin),
        ('O', 'the day changed to Oct. 28 on the card', lambda s: [e.update(text=e['text'].replace('Oct. 27, 2022', 'Oct. 28, 2022')) for e in s.elements]),
        ('O', "the name taken out of the filing's cited sentence", lambda s: name_out(s, False)),
        ('O', 'the saved filing changed by one byte', lambda s: s.ofiles.update({k: v.replace(b'consummated', b'Consummated', 1) for k, v in s.ofiles.items()})),
        ('O', 'a line on the filing\'s day that cites no row of the outside sources', lambda s: el(s, 'cardwords', 'No passage').update(claims='K:noask')),
        ('O', 'the filing\'s row pointed at a file that is not saved', lambda s: s.outside[0].update(file_in_pack='data/outside_sources/missing.htm')),
        ('O', 'the filing named "Form 8-K of Oct. 31, 2022" on the card', lambda s: el(s, 'source', 'Form 8-K').update(text=el(s, 'source', 'Form 8-K')['text'].replace('Form 8-K, filed Oct. 31, 2022, gives', 'Form 8-K of Oct. 31, 2022 gives'))),
        ('O', 'the filing named "Form 8-K of Oct. 31, 2022" in REPRODUCE.md', lambda s: s.packtext.update({'REPRODUCE.md': s.packtext['REPRODUCE.md'].replace('Form 8-K, filed Oct. 31, 2022,', 'Form 8-K of Oct. 31, 2022')})),
        ('O', 'the day filed changed in the saved list of filings', lambda s: s.ofiles.update({k: v.replace(b'"2022-10-31"', b'"2022-10-30"') for k, v in s.ofiles.items() if k.endswith('.json')})),
        ('O', "the filing's row given a day filed that no saved list gives", lambda s: s.outside[0].update(day_filed='2022-10-28')),
    ] + ([
        ('O', 'the day changed to Oct. 28 in a text set beside the card', also_day),
        ('O', 'a text set beside the card naming "Form 8-K of Oct. 31, 2022"', also_of),
        ('O', 'the sentences that name the buyer taken out of the filing\'s row', lambda s: name_out(s, True)),
    ] if s0.also else [])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--data', required=True)
    ap.add_argument('--control', action='store_true')
    ap.add_argument('--also', nargs='*', default=[])
    a = ap.parse_args()
    s = State(a.data)
    s.also = {Path(x).name: Path(x).read_text(encoding='utf-8') for x in a.also}
    if not a.control:
        bad = check(s)
        for k in RULES:
            print(f'{k}: ' + ('ok' if not bad[k] else 'FAIL ' + '; '.join(bad[k][:6])))
        n = sum(len(v) for v in bad.values())
        print(f'CHECK PASS {len(s.elements)} elements' if not n else f'CHECK FAIL {n}')
        sys.exit(1 if n else 0)
    base = check(s)
    assert not sum(len(v) for v in base.values()), 'the pack fails before any plant: run without --control'
    got = 0
    P = plants(s)
    for rule, what, f in P:
        s2 = copy.deepcopy(s)
        f(s2)
        b = check(s2)
        ok = bool(b[rule])
        got += ok
        print(f"{'reported' if ok else 'MISSED'} by {rule}: {what}" + (f" ({b[rule][0][:100]})" if ok else ''))
    print(f'CONTROL PASS: {got} of {len(P)} changes reported' if got == len(P) else f'CONTROL FAIL: {got} of {len(P)} changes reported')
    sys.exit(0 if got == len(P) else 1)


if __name__ == '__main__':
    main()
