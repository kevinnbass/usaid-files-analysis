"""check_figure.py: checks every element of the card set "USAID and Meta, by date" against its claims, the rows and the pages.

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
  D2 every date in an element's own words (outside quotation marks) is a date claim of that element (a month alone: a month of one)
  G  every grade element prints its row's grade in plain words, as the data repository's rows give it
  T  every file title drawn is the posted title, or "file <id>" where the title prints a held name form; a title printed off
     the scene's own pages is drawn with the page that prints it (role_src), and that page is the role claim's; a file and
     page given in brackets in running text, "(<title>, p. <n>)", is a title claim of the element and the page of one of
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
With --control it plants faults in memory, one at a time, and each must be reported by its own rule; it ends
"CONTROL PASS: <n> of <n> changes reported" or "CONTROL FAIL".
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
        for m in mre.finditer(outside_quotes(e['text'])):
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
    for e in elements:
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


PLANTS = [
    ('Q3', 'c2', 'quote', lambda t: t.replace('could and would do', 'should and would do')),
    ('Q1', 'Q:s01.c', 'claim', lambda t: t.replace('could and would do', 'should and would do')),
    ('P1', 'c2', 'headline', lambda t: t.replace('USAID offered Meta cooperation on', 'USAID expanded, for Meta, work on')),
    ('N2', 'c4', 'headline', lambda t: t + ' and Mark Zuckerberg'),
    ('N1', 'p_techdem', 'names', lambda r: r.update(print_name='no')),
    ('N3', 'p_nsc', 'names', lambda r: r.update(name_on_page='Berschinski, Robert F.')),
    ('N3', 'c8', 'who', lambda t: t.replace('Vera Zakem, ', '')),
    ('R', 'R:p_meta_dc:a', 'claim', lambda t: t.replace('former DOS', 'former senior DOS')),
    ('D2', 'c3', 'kicker', lambda t: t.replace('February 18, 2022', 'February 19, 2022')),
    ('G', 'c5', 'grade', lambda t: t.replace('proposed', 'done')),
    ('P2', 'c6', 'headline', lambda t: 'After USAID flagged posts, ' + t),
    ('T', 'c5', 'role_src', lambda t: t.replace(', p. 3', ', p. 2')),
    ('D1', 's12', 'scene', lambda t: 'replied_to'),
    ('P3', 'c10', 'who', lambda t: t.replace('writing to the Administrator.', 'writing to the Administrator after his call.')),
    ('P3', 'c5', 'who', lambda t: t.replace('(the page prints no title), in a reply', '(the page prints no title), in his reply')),
    ('Q1', 'Q:s13.b', 'claim', lambda t: t.replace('their company broke the world.', 'their company broke the whole world.')),
    ('Q2', 'Q:s13.b', 'claim', lambda t: t.replace('was striking,', 'was very striking,')),
    ('T', 'c10', 'not_show', lambda t: t.replace('(Re: Slovakia disinfo, p. 2)', '(Re: Slovakia disinfo, p. 3)')),
    ('T', 'c10', 'not_show', lambda t: t.replace('(the same file, p. 1)', '(the same file, p. 3)')),
    ('P3', 'c10', 'role_src', lambda t: t.replace('prints the name (', 'prints him (')),
    ('P3', 'c10', 'role_src', lambda t: t.replace('prints the name (', 'prints his name (')),
    ('T', 'c10', 'remove:role_src', None),
    ('P3', 'p_media', 'names', lambda r: r.update(pronoun_at='batch-2-167:1')),
    ('P3', 'p_lac_aa', 'names', lambda r: r.update(role_a_where=r['role_a_where'].replace('the signature', 'her signature'))),
]


def control(D, elements, claims):
    hit = 0
    for rule, card, kind, f in PLANTS:
        el, cl = copy.deepcopy(elements), copy.deepcopy(claims)
        if kind == 'names':
            keep = D.people
            D.people = copy.deepcopy(keep)
            f(next(r for r in D.people if r['person_id'] == card))
            fails = check(D, el, cl, verbose=False)
            D.people = keep
            ok = rule in fails
            hit += ok
            print(f"control {rule}: NAMES_HELD.tsv changed for {card}: {'reported' if ok else 'NOT REPORTED'}" + (f" ({fails[rule][0][:80]})" if ok else ''))
            continue
        if kind == 'scene':
            sc = D.scenes[card]
            old = sc.get('date_of', '')
            sc['date_of'] = f(old)
            fails = check(D, el, cl, verbose=False)
            sc['date_of'] = old
            ok = rule in fails
            hit += ok
            print(f"control {rule}: scene {card} marked a reply dated by the e-mail it answers: {'reported' if ok else 'NOT REPORTED'}"
                  + (f" ({fails[rule][0][:80]})" if ok else ''))
            continue
        if kind.startswith('remove:'):
            k = kind.split(':')[1]
            target = next((e for e in el if e['element'].startswith(card + '.' + k) and 'R:p_nsc:' in e['claims']), None)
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
    n = len(PLANTS)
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
