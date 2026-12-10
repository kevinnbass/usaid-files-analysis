"""check_figure.py: checks every element of this folder's scene card against its claims, the rows and the pages.

  python3 -I -B check_figure.py --data DATA [--elements E --claims C] [--names NAMES_TSV] [--sentences S_TSV] [--control]

DATA is the data repository at release data-v1.2 (DATA/usaid_files.sqlite, opened read-only). By default it reads elements.tsv
and claims.tsv beside this file and data/ of this folder. Python only.
Rules (one line of output per rule; the run ends "CHECK PASS <n> elements" or "CHECK FAIL"):
  V  every claim an element cites exists
  Q1 every quotation is on its page, word for word after folding (NFKC; zero-width characters and soft hyphens dropped; curly
     quotation marks straightened; dashes made one; white space collapsed), in the page part its record names (text layer or
     OCR); pieces joined by " ... " stand in that order; at most 25 words (company.json word_limit_lifted: exactly the
     number given there, for that quotation alone)
  Q2 every quotation lies within its row's own words (rows.quote, rows.quote2), or is listed in company.json
     page_words_outside_rows with its reason (for one listed in row_words_end_at, its words up to the marker must still lie
     within the row's own words)
  Q3 every quoted element draws exactly its claim; every string in quotation marks anywhere is a quotation claim of its element
  D1 every date claim: its header line stands on its page and prints that date; where the header and the quotation share a
     page, the header comes first (for a scene dated by the e-mail its reply answers, scenes.tsv date_of replied_to, the
     quotation comes first: a reply stands above the message it answers)
  D2 every date in an element's own words (outside quotation marks and outside a posted title it draws) is a date claim of that
     element (a month alone: a month of one; a date written as the page prints it, month/day/year, as well)
  G  every grade element prints its row's grade in plain words, as the data repository's rows give it; every no_grade element
     stands for a scene without a row, and every scene a card draws without a row has one; and a no_grade element passes only
     if no quotation its scene draws (a quote element citing that scene) stands, after folding, inside the quotation
     (rows.quote, rows.quote2) of any row of that quotation's page
  T  every file title drawn is the posted title, or "file <id>" where the title prints a held name form; a title printed off
     the scene's own pages is drawn with the page that prints it (role_src), and that page is the role claim's; a file and
     page given in brackets in running text (and, in a role_src line, "(the same file, p. <n>)" for a title on another page of
     the scene's own file), "(<title>, p. <n>)", is a title claim of the element and the page of one of
     its quotations; "(the same file, p. <n>)" names the title given in brackets just before it in the same element; every
     role an element draws from a page off its scene's own pages has a role_src line somewhere in the set naming that page
  R  every role claim: the printed role stands on each page named; the drawn role adds no word but a few glosses
  N1 no element prints a held name form (NAMES_HELD.tsv, print_name not yes)
  N3 every person drawn by name (print_name yes) has pages (name_at), and each of those pages prints the name word for word as
     drawn (name_on_page; any part of the page: text layer or OCR); every element that draws a person's role claim while
     that person's print_name is yes also draws the name
  N2 every run of capitalised words is an allowed name or made of words company.json lists as not names
  P1 no sentence outside quotation marks that rests on an offer, plan, promise, question or request says it was done
  P2 on scenes whose row's platforms fit is split, no sentence outside quotation marks says USAID acted on content
  P3 the pronoun rule: every pronoun basis of NAMES_HELD.tsv stands on its page and prints its pronoun; an element (or, with
     --sentences, a sentence of a text) that holds he, him, his, she or her outside quotation marks names in its scope
     only people drawn by role who have a basis, and one whose basis is that pronoun (scope: the people of the element's
     role claims; failing those, of the role claims of the elements of its card that share a scene with its scene or grade
     claims; in a
     sentence table, the column persons: the people its pronouns refer to). The two people named in company.json
     allowed_names (written with _ for a space in that column) are outside the rule.
     No role-held person without a basis has a pronoun in NAMES_HELD.tsv's own text or in the basis of a role claim.
     No form is left out of the test: every element and sentence is tested whole.
  C  every count drawn equals its recount from the claims and the data repository
With --control it plants faults in memory, one at a time, and each must be reported by its own rule: first, for every quotation
drawn, one word altered in its claim (Q1 must report it) and the same word altered where the card draws it (Q3); then the
faults listed in data/controls.tsv (rule, target, kind, old, new: kind is an element kind, with target the card, "c1"; or
claim, with target the claim id; or names or scene, with old the field and new its planted value; or remove:<kind>, removing
the element of that kind whose claims hold old; or as_round1, with target a scene that has a row: the scene drawn as in no row,
its grade element replaced by a no-grade line, which G's test of no-grade lines must refuse). It ends "CONTROL PASS: <n> of <n> changes reported" or "CONTROL FAIL".
This copy is the check of the Meta cards (posted/meta_cards/check_figure.py) with these changes: numeric dates (D1, D2), titles
left out of D2, the no_grade element (G, with its test against the rows of the page), and the controls read from data/controls.tsv with the one-word plants above.
"""
import argparse
import copy
import csv
import json
import re
import sqlite3
import sys
import unicodedata
from pathlib import Path

HERE = Path(__file__).resolve().parent
GRADE_WORDS = {'A_funded': 'paid for', 'B_done': 'done', 'C_proposed': 'proposed', 'D_discussed': 'discussed'}
MONTHS = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December']
MABBR = {m[:3]: i + 1 for i, m in enumerate(MONTHS)}
GLOSS = {"usaid's", "meta's", 'the', 'a', 'of', 'white', 'house', 'national', 'security', 'council', 'official', 'usaid', 'meta'}
NOT_NATURES = {'offer', 'plan', 'promise', 'question', 'request'}
NEG = re.compile(r"\b(?:not|no|none|nothing|never)\b", re.I)
PRON = {'he': 'he', 'him': 'he', 'his': 'he', 'himself': 'he', 'she': 'she', 'her': 'she', 'hers': 'she', 'herself': 'she'}
PRON_RE = re.compile(r"\b(" + '|'.join(PRON) + r")\b", re.I)


def pronouns(t):
    return {PRON[m.group(1).lower()] for m in PRON_RE.finditer(outside_quotes(t))}


def fold(s):
    s = unicodedata.normalize('NFKC', s)
    s = re.sub('[­​‌‍﻿]', '', s)
    s = s.replace('‘', "'").replace('’', "'").replace('“', '"').replace('”', '"')
    s = re.sub('[‐‑‒–—―−]', '-', s)
    return re.sub(r'\s+', ' ', s).strip()


def tsv(path):
    with open(path, newline='', encoding='utf-8') as f:
        return list(csv.DictReader(f, delimiter='\t'))


def outside_quotes(t):
    return re.sub(r'"[^"]*"', ' ', t)


def sentences(t):
    return [x for x in re.split(r'(?<=[.;:!?])\s+', t) if x.strip()]


def parse_date(s):
    n = re.search(r'\b(\d{1,2})/(\d{1,2})/(\d{4})\b', s)
    if n:
        return f'{int(n.group(3)):04d}-{int(n.group(1)):02d}-{int(n.group(2)):02d}'
    m = re.search(r'\b(' + '|'.join(MONTHS) + r'|' + '|'.join(MABBR) + r')\.?\s+(\d{1,2}),?\s+(?:at\s+)?(\d{4})\b', s)
    if not m:
        return None
    mon = MABBR[m.group(1)[:3]]
    return f'{int(m.group(3)):04d}-{mon:02d}-{int(m.group(2)):02d}'


class Data:
    def __init__(self, data, names, sentences=None):
        db = Path(data) / 'usaid_files.sqlite'
        con = sqlite3.connect(db.resolve().as_uri() + '?mode=ro', uri=True)
        self.pages = {}
        for d, p, s, t in con.execute('select doc_id, page, source, text from pages'):
            self.pages.setdefault((d, int(p)), []).append((s, t))
        self.titles = dict(con.execute('select id, title_on_usaid_gov from documents'))
        self.rows = {r[0]: r[1:] for r in con.execute('select uid, grade, quote, quote2 from rows')}
        self.row_words_at = {}  # (document, page) -> the quotations of the rows of that page, folded
        for d, p, q, p2, q2 in con.execute('select doc_id, page, quote, quote2_page, quote2 from rows'):
            if q:
                self.row_words_at.setdefault((d, int(p)), []).append(fold(q))
            if q2:
                self.row_words_at.setdefault((d, int(p2 if p2 not in (None, '') else p)), []).append(fold(q2))
        con.close()
        d = HERE / 'data'
        self.company = json.loads((d / 'company.json').read_text(encoding='utf-8'))
        self.people = tsv(names or d / 'NAMES_HELD.tsv')
        self.scenes = {r['scene']: r for r in tsv(d / 'scenes.tsv')}
        self.sentences = tsv(sentences) if sentences else []

    def page_text(self, doc, page, source=None):
        parts = self.pages.get((doc, int(page)), [])
        if source:
            want = 'text layer' if source.startswith('text layer') else 'OCR of page image'
            parts = [p for p in parts if p[0] == want]
        return fold(' '.join(t for _, t in parts))


def check(D, elements, claims, verbose=True):
    C = {c['id']: c for c in claims}
    fails = {}

    def fail(rule, msg):
        fails.setdefault(rule, []).append(msg)

    counted = {k: 0 for k in ['V', 'Q1', 'Q2', 'Q3', 'D1', 'D2', 'G', 'T', 'R', 'N1', 'N3', 'N2', 'P1', 'P2', 'P3', 'C']}
    for e in elements:
        for cid in e['claims'].split():
            if cid not in C:
                fail('V', f"{e['element']}: claim {cid} missing")
        counted['V'] += 1
    cited = {cid for e in elements for cid in e['claims'].split()}
    outside = D.company.get('page_words_outside_rows', {})
    # Q1, Q2: quotation claims
    for c in claims:
        if c['kind'] != 'quote' or c['id'] not in cited:
            continue
        counted['Q1'] += 1
        pieces = [fold(p) for p in c['value'].split(' ... ')]
        words = len(re.findall(r"\S+", c['value'].replace(' ... ', ' ')))
        lifted = D.company.get('word_limit_lifted', {}).get(c['id'][2:])
        if (lifted is None and words > 25) or (lifted is not None and words != lifted):
            fail('Q1', f"{c['id']}: {words} words" + (f' (its lifted limit is exactly {lifted})' if lifted is not None else ''))
        txt = D.page_text(c['document'], c['page'], c['page_source'])
        pos = 0
        for p in pieces:
            i = txt.find(p, pos)
            if i < 0:
                fail('Q1', f"{c['id']}: not on {c['document']} p. {c['page']} ({c['page_source']}): {p[:60]!r}")
                break
            pos = i + len(p)
        counted['Q2'] += 1
        qid = c['id'][2:]
        if c['row']:
            r = D.rows.get(c['row'])
            if not r:
                fail('Q2', f"{c['id']}: row {c['row']} not in the data repository")
                continue
            rowtxt = fold((r[1] or '') + ' ' + (r[2] or ''))
            if not all(p in rowtxt for p in pieces) and qid not in outside:
                fail('Q2', f"{c['id']}: not within row {c['row']}'s words and not listed in page_words_outside_rows")
            mark = D.company.get('row_words_end_at', {}).get(qid)
            if mark:
                head = fold(c['value'])
                k = head.find(fold(mark))
                if k < 0 or head[:k + len(fold(mark))] not in rowtxt:
                    fail('Q2', f"{c['id']}: its words up to {mark!r} are not within row {c['row']}'s words")
        elif qid not in outside:
            fail('Q2', f"{c['id']}: no row, and not listed in page_words_outside_rows")
    # Q3
    for e in elements:
        qcl = [C[x] for x in e['claims'].split() if x in C and C[x]['kind'] == 'quote']
        vals = {fold(q['value']) for q in qcl}
        if e['kind'] in ('quote', 'entry_quote'):
            counted['Q3'] += 1
            if len(qcl) != 1 or fold(e['text']) != fold('"' + qcl[0]['value'] + '"'):
                fail('Q3', f"{e['element']}: drawn text is not its quotation claim")
        for span in re.findall(r'"([^"]*)"', e['text']):
            counted['Q3'] += 1
            if fold(span) not in vals:
                fail('Q3', f"{e['element']}: words in quotation marks without a quotation claim: {span[:50]!r}")
    # D1
    for c in claims:
        if c['kind'] != 'date':
            continue
        counted['D1'] += 1
        txt = D.page_text(c['document'], c['page'])
        h = fold(c['header_line'])
        i = txt.find(h)
        if i < 0:
            fail('D1', f"{c['id']}: header line not on {c['document']} p. {c['page']}")
            continue
        if parse_date(c['header_line']) != c['value']:
            fail('D1', f"{c['id']}: header prints {parse_date(c['header_line'])}, claim {c['value']}")
        sc = D.scenes.get(c['id'][2:])
        for q in claims:
            if q['kind'] == 'quote' and q['id'] in cited and q['document'] == c['document'] and q['page'] == c['page'] and q['id'][2:].split('.')[0] == c['id'][2:]:
                j = txt.find(fold(q['value'].split(' ... ')[0]))
                if sc and sc.get('date_of') == 'replied_to':
                    if not 0 <= j < i:
                        fail('D1', f"{c['id']}: the reply's quotation {q['id']} does not stand above the header it answers")
                elif 0 <= j < i:
                    fail('D1', f"{c['id']}: quotation {q['id']} stands before the header line")
    # D2
    mre = re.compile(r'\b(' + '|'.join(MONTHS) + r')\b(?:\s+(\d{1,2}),)?(?:\s+(\d{4}))?')
    for e in elements:
        dcl = [C[x] for x in e['claims'].split() if x in C and C[x]['kind'] == 'date']
        isos = {d['value'] for d in dcl}
        own = outside_quotes(e['text'])
        for x in e['claims'].split():
            if x in C and C[x]['kind'] == 'title':
                own = own.replace(C[x]['value'], ' ')
        for m in re.finditer(r'\b(\d{1,2})/(\d{1,2})/(\d{4})\b', own):
            counted['D2'] += 1
            if f'{int(m.group(3)):04d}-{int(m.group(1)):02d}-{int(m.group(2)):02d}' not in isos:
                fail('D2', f"{e['element']}: date {m.group(0)!r} is no date claim of the element")
        for m in mre.finditer(own):
            counted['D2'] += 1
            mon = MONTHS.index(m.group(1)) + 1
            if m.group(2) and m.group(3):
                iso = f'{int(m.group(3)):04d}-{mon:02d}-{int(m.group(2)):02d}'
                ok = iso in isos
            elif m.group(3):
                ok = any(x.startswith(f'{int(m.group(3)):04d}-{mon:02d}') for x in isos)
            else:
                ok = any(int(x[5:7]) == mon for x in isos)
            if not ok:
                fail('D2', f"{e['element']}: date {m.group(0)!r} is no date claim of the element")
    # G
    drawn_sc = {x[2:] for e in elements for x in e['claims'].split() if x.startswith('S:')}
    ng_sc = {x[2:] for e in elements if e['kind'] == 'no_grade' for x in e['claims'].split() if x.startswith('S:')}
    for sc in sorted(drawn_sc):
        if sc in D.scenes and not D.scenes[sc]['row']:
            counted['G'] += 1
            if sc not in ng_sc:
                fail('G', f"scene {sc}: drawn without a row and no no_grade line says so")
    for e in elements:
        if e['kind'] == 'no_grade':
            counted['G'] += 1
            s = [x[2:] for x in e['claims'].split() if x.startswith('S:')]
            if len(s) != 1 or s[0] not in D.scenes or D.scenes[s[0]]['row']:
                fail('G', f"{e['element']}: a no-grade line for a scene that has a row ({s})")
            if any(C[x]['kind'] == 'grade' for x in e['claims'].split() if x in C):
                fail('G', f"{e['element']}: a no-grade line with a grade claim")
            if len(s) == 1:  # no quotation the scene draws may stand inside the quotation of a row of its page
                drawn_q = {x for q in elements if q['kind'] in ('quote', 'entry_quote') and f'S:{s[0]}' in q['claims'].split()
                           for x in q['claims'].split() if x.startswith('Q:') and x in C}
                for x in sorted(drawn_q):
                    words = fold(C[x]['value'])
                    inside = [w for w in D.row_words_at.get((C[x]['document'], int(C[x]['page'])), []) if words in w]
                    if inside:
                        fail('G', f"{e['element']}: {x} stands inside the quotation of a row of {C[x]['document']} p. {C[x]['page']}; a no-grade line is false")
            continue
        if e['kind'] != 'grade':
            continue
        counted['G'] += 1
        g = [C[x] for x in e['claims'].split() if x in C and C[x]['kind'] == 'grade']
        m = re.match(r'In the record: (paid for|done|proposed|discussed)\b', e['text'])
        if len(g) != 1 or not m:
            fail('G', f"{e['element']}: no grade")
            continue
        truth = GRADE_WORDS[D.rows[g[0]['row']][0]]
        if m.group(1) != truth or g[0]['value'] != truth:
            fail('G', f"{e['element']}: prints {m.group(1)!r}, the row's grade is {truth!r}")
    # T
    for e in elements:
        if e['kind'] not in ('qsource', 'file_title', 'role_src'):
            continue
        counted['T'] += 1
        t = [C[x] for x in e['claims'].split() if x in C and C[x]['kind'] == 'title']
        if len(t) != 1:
            fail('T', f"{e['element']}: no title claim")
            continue
        doc = t[0]['document']
        real = D.titles[doc]
        shown = e['text'] if e['kind'] == 'file_title' else re.sub(r', pp?\. [\d, ]+$', '', e['text'])
        if e['kind'] == 'role_src':
            m = re.search(r'(?:: the title as printed in |\()([^()]+), p\. \d+\)?$', e['text'])
            shown = re.sub(r', pp?\. [\d, ]+$', '', m.group(1)) if m else e['text']
            if shown == 'the same file':  # the title on another page of the scene's own file
                own_docs = {D.scenes[x[2:]]['document'] for x in e['claims'].split() if x.startswith('S:') and x[2:] in D.scenes}
                shown = real if own_docs == {doc} else shown
            rc = [C[x] for x in e['claims'].split() if x in C and C[x]['kind'] == 'role']
            pg = re.search(r', p\. (\d+)\)?$', e['text'])
            if len(rc) != 1 or not pg or f"{doc}:{pg.group(1)}" not in rc[0]['document'].split():
                fail('T', f"{e['element']}: the page named is not a page that prints the role")
        if shown != real and not shown.startswith(f'file {doc}'):
            fail('T', f"{e['element']}: {shown!r} is not the posted title {real!r}")
        if e['kind'] == 'qsource':
            qs = [C[x] for x in e['claims'].split() if x in C and C[x]['kind'] == 'quote']
            pg = re.search(r', pp?\. ([\d, ]+)$', e['text'])
            if not qs or not pg or qs[0]['page'] not in [x.strip() for x in pg.group(1).split(',')]:
                fail('T', f"{e['element']}: page drawn is not the quotation's page")
    # T, a title printed off the scene's own pages: some element of the set draws its page (a role_src line with that role claim)
    srcd = {x for e in elements if e['kind'] == 'role_src' for x in e['claims'].split() if x.startswith('R:')}
    for e in elements:
        if e['kind'] == 'role_src':
            continue
        own = set()
        for x in e['claims'].split():
            if x.startswith('S:') and x[2:] in D.scenes:
                sc = D.scenes[x[2:]]
                own |= {f"{sc['document']}:{p}" for p in (sc['page'], sc.get('also_page', ''), sc.get('header_page', '')) if p}
        if not own:
            continue
        for x in e['claims'].split():
            if x.startswith('R:') and x in C and not (set(C[x]['document'].split()) & own):
                counted['T'] += 1
                if x not in srcd:
                    fail('T', f"{e['element']}: the role {x} is printed off the scene's pages ({C[x]['document']}) and no line of the set names that page")
    # T, file and page in brackets in running text
    for e in elements:
        if e['kind'] in ('qsource', 'file_title', 'role_src'):
            continue
        last = None
        for m in re.finditer(r'\(([^()"]+), pp?\. (\d+)\)', outside_quotes(e['text'])):
            counted['T'] += 1
            title = last if m.group(1) == 'the same file' else m.group(1)
            last = title
            ts = [C[x] for x in e['claims'].split() if x in C and C[x]['kind'] == 'title' and D.titles.get(C[x]['document']) == title]
            qs = [C[x] for x in e['claims'].split() if x in C and C[x]['kind'] == 'quote']
            if len(ts) != 1 or not any(q['document'] == ts[0]['document'] and q['page'] == m.group(2) for q in qs):
                fail('T', f"{e['element']}: {m.group(0)!r} is not a posted title with the page of one of its quotations")
    # R
    for c in claims:
        if c['kind'] != 'role':
            continue
        counted['R'] += 1
        for at in c['document'].split():
            d, _, p = at.partition(':')
            if fold(c['header_line']).lower() not in D.page_text(d, p).lower():
                fail('R', f"{c['id']}: {c['header_line']!r} not on {d} p. {p}")
        printed = set(re.findall(r"[a-z]+", c['header_line'].lower())) | set(re.findall(r"[a-z']+", fold(c['header_line']).lower()))
        extra = [w for w in re.findall(r"[a-z']+", c['value'].lower()) if w not in printed and w not in GLOSS]
        if extra:
            fail('R', f"{c['id']}: drawn role adds {extra}")
    # N1
    held = []
    for p in D.people:
        if p['print_name'] != 'yes':
            held += [f for f in p['held_forms'].split('|') if f]
    for e in elements:
        counted['N1'] += 1
        for f in held:
            if re.search(r'(?<![\w@])' + re.escape(f) + r'(?![\w])', e['text']):
                fail('N1', f"{e['element']}: prints held name form {f!r}")
    # N3
    pid_on = {p['person_id']: p for p in D.people if p['print_name'] == 'yes'}
    for p in pid_on.values():
        counted['N3'] += 1
        at = p.get('name_at', '').split()
        if not at:
            fail('N3', f"{p['person_id']}: drawn by name, but no page is given (name_at)")
        for x in at:
            d, _, pg = x.partition(':')
            if not pg or fold(p['name_on_page']) not in D.page_text(d, pg):
                fail('N3', f"{p['person_id']}: {p['name_on_page']!r} not on {d} p. {pg}")
    for e in elements:
        for cid in e['claims'].split():
            if cid.startswith('R:') and cid.split(':')[1] in pid_on and e['kind'] != 'role_src':
                counted['N3'] += 1
                if pid_on[cid.split(':')[1]]['name_on_page'] not in e['text']:
                    fail('N3', f"{e['element']}: draws {cid.split(':')[1]} by role without the name")
    # N2
    allowed = list(D.company['allowed_names']) + [p['name_on_page'] for p in D.people if p['print_name'] == 'yes']
    known = set(D.company.get('not_names', []))
    for e in elements:
        t = e['text']
        for a in allowed:
            t = t.replace(a, ' ')
        toks = re.findall(r"[\w'@/\-\.]+", t)
        run = []
        for tok in toks + ['x']:
            core = tok.strip(".'")
            if core[:1].isupper() and not core.isupper():
                run.append(core)
                continue
            if core.isupper() and len(core) > 1:
                run.append(core)
                continue
            if len(run) >= 2:
                counted['N2'] += 1
                bad = [w for w in run if w not in known and not w.isupper()]
                if bad:
                    fail('N2', f"{e['element']}: capitalised words not known as not names: {bad}")
            run = []
    # P1, P2
    dw = re.compile(D.company['done_words'], re.I)
    cw = re.compile(D.company['content_action_words'], re.I)
    for e in elements:
        if e['kind'] in ('quote', 'entry_quote'):
            continue
        cl = [C[x] for x in e['claims'].split() if x in C]
        natures = {c['nature'] for c in cl if c['kind'] in ('scene', 'quote')}
        split = any(c['split'] == 'yes' for c in cl if c['kind'] in ('scene', 'quote'))
        if e['kind'] in ('not_show',):
            natures = NOT_NATURES  # the last card's lines speak of every scene
        for s in sentences(outside_quotes(e['text'])):
            if NEG.search(s):
                continue
            if natures & NOT_NATURES:
                counted['P1'] += 1
                if dw.search(s):
                    fail('P1', f"{e['element']}: worded as done: {s[:70]!r}")
            if split:
                counted['P2'] += 1
                if cw.search(s):
                    fail('P2', f"{e['element']}: says USAID acted on content: {s[:70]!r}")
    # P3 the pronoun rule
    people = {p['person_id']: p for p in D.people}
    for p in D.people:
        if p.get('pronoun', 'none') in ('he', 'she'):
            counted['P3'] += 1
            d, _, pg = p.get('pronoun_at', '').partition(':')
            pt = D.page_text(d, pg) if d else ''
            if not pt or fold(p['pronoun_printed_as']) not in pt or p['pronoun'] not in pronouns(p['pronoun_printed_as']):
                fail('P3', f"{p['person_id']}: the pronoun basis {p['pronoun_printed_as'][:50]!r} does not stand on {p.get('pronoun_at')} with {p['pronoun']!r}")
        else:
            counted['P3'] += 1
            own = ' '.join(p.get(k, '') for k in ('role_a_where', 'role_b_where', 'note'))
            if pronouns(own):
                fail('P3', f"{p['person_id']}: no basis, yet NAMES_HELD.tsv's text gives a pronoun: {sorted(pronouns(own))}")
    for c in claims:
        if c['kind'] == 'role':
            pid = c['id'].split(':')[1]
            if pid in people and people[pid].get('pronoun', 'none') not in ('he', 'she') and pronouns(c['basis']):
                counted['P3'] += 1
                fail('P3', f"{c['id']}: no basis for {pid}, yet the claim's basis gives a pronoun")

    def p3(label, text, scope):
        g = pronouns(text)
        if not g:
            return
        counted['P3'] += 1
        held = [people[x] for x in dict.fromkeys(scope) if x in people]
        named = [x for x in scope if x.replace('_', ' ') in D.company['allowed_names']]
        unknown = [x for x in scope if x not in people and x not in named]
        bad = [x['person_id'] for x in held if x.get('pronoun', 'none') not in ('he', 'she')] + unknown
        miss = [] if named else [k for k in g if not any(x.get('pronoun') == k for x in held)]
        if not (held or named) or bad or miss:
            fail('P3', f"{label}: pronoun {sorted(g)} with " + (f'people without a basis {bad}' if bad else f'no person in scope whose basis is {miss or sorted(g)}'))

    def rperson(e):
        return [x.split(':')[1] for x in e['claims'].split() if x.startswith('R:')]
    for e in elements:
        if e['kind'] in ('quote', 'entry_quote'):
            continue
        scope = rperson(e)
        if not scope and pronouns(e['text']):
            sc = {'S:' + x[2:] for x in e['claims'].split() if x[:2] in ('S:', 'G:')}
            scope = [pid for o in elements if o['card'] == e['card'] and sc & set(o['claims'].split()) for pid in rperson(o)]
        p3(e['element'], e['text'], scope)
    for r in D.sentences:
        p3('sentence ' + r.get('n', '?') + ' of ' + r.get('text_file', '?'), r['sentence'], (r.get('persons') or '').split())
    # C
    qs = [C[x] for x in dict.fromkeys(x for e in elements for x in e['claims'].split()) if x in C and C[x]['kind'] == 'quote']
    rec = {'all_files': len(D.titles), 'pages': len({(q['document'], q['page']) for q in qs}),
           'files': len({q['document'] for q in qs}),
           'scans': len({(q['document'], q['page']) for q in qs if q['page_source'].startswith('OCR')}),
           'scenes': len({q['id'][2:].split('.')[0] for q in qs if not q['id'].startswith('Q:pb')})}
    for c in claims:
        if c['kind'] != 'count':
            continue
        counted['C'] += 1
        k = c['id'][2:]
        if str(rec[k]) != c['value']:
            fail('C', f"{c['id']}: claim {c['value']}, recount {rec[k]}")
    for e in elements:
        for cid in e['claims'].split():
            if cid.startswith('C:') and cid in C:
                counted['C'] += 1
                if not re.search(r'(?<!\d)' + re.escape(C[cid]['value']) + r'(?!\d)', e['text']):
                    fail('C', f"{e['element']}: count {cid} = {C[cid]['value']} not drawn")
    if verbose:
        for k, n in counted.items():
            print(f'{k:3} {"FAIL" if k in fails else "ok  "} {n} checked' + (': ' + '; '.join(fails[k][:3]) if k in fails else ''))
    return fails


def word_plant(t):
    """one word altered: the first word of four letters or more whose first two letters differ, those two letters swapped"""
    for m in re.finditer(r"\b[A-Za-z]{4,}\b", t):
        w = m.group(0)
        if w[0] != w[1]:
            return t[:m.start()] + w[1] + w[0] + w[2:] + t[m.end():]
    return t


def load_plants():
    out = []
    for r in tsv(HERE / 'data' / 'controls.tsv'):
        kind = r['kind']
        if kind in ('names', 'scene', 'company_outside', 'word_limit', 'as_round1') or kind.startswith('remove:'):
            out.append((r['rule'], r['target'], kind, (r['old'], r['new'])))
        else:
            out.append((r['rule'], r['target'], kind, (lambda o, n: (lambda t: t.replace(o, n)))(r['old'], r['new'])))
    return out


def control(D, elements, claims):
    hit = 0
    plants = []
    cited = {x for e in elements for x in e['claims'].split()}
    for c in claims:
        if c['kind'] == 'quote' and c['id'] in cited:
            plants.append(('Q1', c['id'], 'claim', word_plant))
            for e in elements:
                if c['id'] in e['claims'].split() and e['kind'] in ('quote', 'entry_quote'):
                    plants.append(('Q3', e['element'], 'element', word_plant))
                    break
    plants += load_plants()
    for rule, card, kind, f in plants:
        if kind == 'element':
            el, cl = copy.deepcopy(elements), copy.deepcopy(claims)
            target = next(e for e in el if e['element'] == card)
            target['text'] = f(target['text'])
            fails = check(D, el, cl, verbose=False)
            ok = rule in fails
            hit += ok
            print(f"control {rule}: one word altered in {card}: {'reported' if ok else 'NOT REPORTED'}" + (f" ({fails[rule][0][:80]})" if ok else ''))
            continue
        el, cl = copy.deepcopy(elements), copy.deepcopy(claims)
        if kind in ('company_outside', 'word_limit'):
            keep = D.company
            D.company = copy.deepcopy(keep)
            if kind == 'company_outside':
                D.company['page_words_outside_rows'].pop(card, None)
            else:
                D.company['word_limit_lifted'][card] = int(f[1])
            fails = check(D, el, cl, verbose=False)
            D.company = keep
            ok = rule in fails
            hit += ok
            print(f"control {rule}: company.json changed for {card} ({kind}): {'reported' if ok else 'NOT REPORTED'}" + (f" ({fails[rule][0][:80]})" if ok else ''))
            continue
        if '@' in kind:  # an element's words changed and its scene's field set, together: kind '<element kind>@<scene>.<field>=<value>'
            ek, _, rest = kind.partition('@')
            scn, _, fv = rest.partition('.')
            fld, _, val = fv.partition('=')
            target = next((e for e in el if e['element'].startswith(card + '.' + ek) and f(e['text']) != e['text']), None)
            if not target:
                print(f'control {rule}: no element to plant in ({card} {ek})')
                continue
            target['text'] = f(target['text'])
            old_v = D.scenes[scn][fld]
            D.scenes[scn][fld] = val
            for c in cl:
                if c['kind'] in ('scene', 'quote') and (c['id'] == 'S:' + scn or c['id'].startswith('Q:' + scn + '.')):
                    c[fld] = val
            fails = check(D, el, cl, verbose=False)
            D.scenes[scn][fld] = old_v
            ok = rule in fails
            hit += ok
            print(f"control {rule}: planted in {target['element']} with scene {scn} {fld} {val!r}: {'reported' if ok else 'NOT REPORTED'}" + (f" ({fails[rule][0][:80]})" if ok else ''))
            continue
        if kind == 'names':
            keep = D.people
            D.people = copy.deepcopy(keep)
            next(r for r in D.people if r['person_id'] == card)[f[0]] = f[1]
            fails = check(D, el, cl, verbose=False)
            D.people = keep
            ok = rule in fails
            hit += ok
            print(f"control {rule}: NAMES_HELD.tsv changed for {card}: {'reported' if ok else 'NOT REPORTED'}" + (f" ({fails[rule][0][:80]})" if ok else ''))
            continue
        if kind == 'scene':
            sc = D.scenes[card]
            old = sc.get(f[0], '')
            sc[f[0]] = f[1]
            fails = check(D, el, cl, verbose=False)
            sc[f[0]] = old
            ok = rule in fails
            hit += ok
            print(f"control {rule}: scene {card} with {f[0]} {f[1]!r}: {'reported' if ok else 'NOT REPORTED'}"
                  + (f" ({fails[rule][0][:80]})" if ok else ''))
            continue
        if kind == 'as_round1':  # the scene drawn as in no row: its grade element becomes a no-grade line
            sc = D.scenes[card]
            old_row = sc['row']
            sc['row'] = ''
            for c in cl:
                if c['id'] == 'S:' + card:
                    c['row'] = ''
            g = next(e for e in el if e['kind'] == 'grade' and f'G:{card}' in e['claims'].split())
            g['kind'], g['text'], g['claims'] = 'no_grade', D.company['no_grade_line'], f'S:{card} F:no_grade'
            fails = check(D, el, cl, verbose=False)
            sc['row'] = old_row
            ok = any('stands inside the quotation of a row' in m for m in fails.get('G', []))
            hit += ok
            print(f"control {rule}: scene {card} drawn as in no row, with a no-grade line: {'reported' if ok else 'NOT REPORTED'}"
                  + (f" ({fails['G'][0][:90]})" if ok else ''))
            continue
        if kind.startswith('remove:'):
            k = kind.split(':')[1]
            target = next((e for e in el if e['element'].startswith(card + '.' + k) and f[0] in e['claims']), None)
            if not target:
                print(f'control {rule}: no element to remove ({card} {k})')
                continue
            el.remove(target)
            fails = check(D, el, cl, verbose=False)
            ok = rule in fails
            hit += ok
            print(f"control {rule}: removed {target['element']}: {'reported' if ok else 'NOT REPORTED'}" + (f" ({fails[rule][0][:80]})" if ok else ''))
            continue
        if kind == 'claim':
            target = next((c for c in cl if c['id'] == card and f(c['value']) != c['value']), None)
            if not target:
                print(f'control {rule}: no claim to plant in ({card})')
                continue
            target['value'] = f(target['value'])
            target['element'] = card
        else:
            target = next((e for e in el if e['element'].startswith(card + '.' + kind) and f(e['text']) != e['text']), None)
            if not target:
                print(f'control {rule}: no element to plant in ({card} {kind})')
                continue
            target['text'] = f(target['text'])
        fails = check(D, el, cl, verbose=False)
        ok = rule in fails
        hit += ok
        print(f"control {rule}: planted in {target['element']}: {'reported' if ok else 'NOT REPORTED'}"
              + (f" ({fails[rule][0][:80]})" if ok else ''))
    n = len(plants)
    print(f'CONTROL PASS: {hit} of {n} changes reported' if hit == n else f'CONTROL FAIL: {hit} of {n} changes reported')
    return 0 if hit == n else 1


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--data', required=True)
    ap.add_argument('--elements', default=str(HERE / 'elements.tsv'))
    ap.add_argument('--claims', default=str(HERE / 'claims.tsv'))
    ap.add_argument('--names', default=None)
    ap.add_argument('--sentences', default=None, help='a table of text sentences (columns text_file, n, sentence, persons) for P3')
    ap.add_argument('--control', action='store_true')
    a = ap.parse_args()
    D = Data(a.data, a.names, a.sentences)
    elements, claims = tsv(a.elements), tsv(a.claims)
    if a.control:
        return control(D, elements, claims)
    fails = check(D, elements, claims)
    if fails:
        print('CHECK FAIL')
        return 1
    print(f'CHECK PASS {len(elements)} elements')
    return 0


if __name__ == '__main__':
    sys.exit(main())
