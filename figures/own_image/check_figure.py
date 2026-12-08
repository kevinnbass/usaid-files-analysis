#!/usr/bin/env python3
"""check_figure.py: re-reads the own-image figure's elements.tsv and claims.tsv and checks every element that carries a source
against the table cell, row quotation or page text it names, inside the two repositories only (this analysis repository and the
data repository, https://github.com/kevinnbass/usaid-files-data).

Run (from anywhere; the analysis repository is found from this file's place unless --analysis is given):
  python3 -I figures/own_image/check_figure.py --data <root of the data repository>
  python3 -I figures/own_image/check_figure.py --data <root of the data repository> --control
Prints one line per element kind, one per kind of claim line and one per figure-wide rule, then a last line `CHECK PASS <n> elements`
or the failures and `CHECK FAIL ...`. --control plants one changed number and one changed word (in memory, in both the element and
its record row, as a consistent but false figure would carry them) and must report each for its own reason; last line
`CONTROL PASS 2 of 2 planted changes reported` or `CONTROL FAIL ...`. Exit 0 only on PASS.

What an element's source is: elements.tsv names, for each element (E...: text; M...: a mark), its row of the figure's record
(build/inputs/record.tsv) and that row's source, in words. The check recomputes every number from the tables, never from the record:
  versions/2026-12-07a/figure_table.tsv      the row "Promoting USAID's own image" (total and the four grades)
  versions/2026-12-07a/figure_elements.tsv   the posted first figure's elements (E001 its title with 410; E025, E050, E080, E081)
  versions/2026-12-07a/programs_and_parts.tsv the programs and their parts (the field umbrella_of)
  figures/sources/T5_2026-12-07a.tsv         the owner's extract for the test (labels, first T5 grade and fit, kept-apart partners,
                                             rows, documents, pages, doc_status)
  figures/sources/baseline_usaid_own_statements.tsv  USAID's own sentences (quote_exact), their pages and capture dates
  text/<doc>.txt of the data repository      the pages (text layer and OCR, as the file marks them)
Rules (from the drawing lane's check.py, the checks of words and numbers against their sources): every element is the text of its
record row; every count equals the tables, and every number in a sentence with counts is a count of the tables; the count strip adds
to the total; the roster names the plain fits and only them, each with its catalogue label under its first T5 grade; the members of
a kept-apart group among the plain fits carry one number, numbers by first appearance, and stand together within a grade; the
dagger marks exactly the plain fits kept apart from a strained or split one; the program tags mark exactly the programs among the
plain fits; (i) and (ii) mark the activities of the two priced quotations; every quotation stands on its page (or, for USAID's own
sentences, is the table's quote_exact); every abbreviation is spelt out as its page prints it; every page number is the page the
quotation stands on; every date is the page's or the capture's; the grade words and definitions are the posted figure's; a document
called a draft has doc_status draft in the extract. The claim table: each line's claim is on the figure, and its value, quotation,
count, group, row, page or grade stands where the line says. Left out: the lane's planted false sentences and controls, its
editorial rules (required and forbidden wordings, persons, the side, straight quotation marks), its checks of the texts beside the
figure (not published) and of the layout (done by build/build.py, which refuses to save a figure whose text overlaps). The saved
usaid.gov pages behind the baseline table are not in the repositories: USAID's own sentences are checked against the table's
quote_exact and capture columns.
Licence of this script: MIT (LICENSE.md of the repository).
"""
import argparse, collections, csv, re, sys, unicodedata
from pathlib import Path

HERE = Path(__file__).resolve().parent          # figures/own_image
NAME = 'own_image'
VERSION = '2026-12-07a'
EXTRACT_REL = 'figures/sources/T5_2026-12-07a.tsv'
BASELINE_REL = 'figures/sources/baseline_usaid_own_statements.tsv'
TEST_LABEL = "Promoting USAID's own image"
GRADES = ['paid for', 'done', 'proposed', 'discussed']
GKEY = {'paid for': 'PAID', 'done': 'DONE', 'proposed': 'PROP', 'discussed': 'DISC'}
MONTHS = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December']
DATE = re.compile(r'\b(' + '|'.join(MONTHS) + r') (\d{1,2}), (\d{4})\b')
NUM = re.compile(r'\d{1,3}(?:,\d{3})+|\d+(?:\.\d+)?')
csv.field_size_limit(10 ** 9)


def norm(s):
    s = unicodedata.normalize('NFKC', s)
    s = s.translate({ord(c): "'" for c in '‘’`´'}).translate({ord(c): '"' for c in '“”'})
    for a, b in (('–', '-'), ('—', '-'), ('‑', '-'), ('‒', '-'), ('\xa0', ' '), ('­', ''), ('​', ''), ('‌', ''), ('‍', ''),
                 ('﻿', ''), ('○', ' '), ('●', ' '), ('■', ' ')):
        s = s.replace(a, b)
    return re.sub(r'\s+', ' ', s).strip()


def found(needle, texts):
    """The needle in a text as read, or with a word broken over a line end joined back ("hard- earned" -> "hard-earned")."""
    n = norm(needle)
    return bool(n) and any(n in v for t in texts for v in (norm(t), re.sub(r'(\w)- (\w)', r'\1-\2', norm(t))))


def nums(s):
    return NUM.findall(s)


def quoted(s):
    return re.findall(r'"([^"]+)"', s)


def tsv(p):
    with open(p, encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f, delimiter='\t'))


class Repo:
    """The tables and pages, and every number and set the figure draws, recomputed from them."""

    def __init__(self, analysis, data):
        self.A, self.D = Path(analysis), Path(data)
        self.V = self.A / 'versions' / VERSION
        self._pages, self.files = {}, set()
        ex = self.read(self.A / EXTRACT_REL)
        self.rows = ex
        acts = collections.OrderedDict()
        for r in ex:
            a = acts.setdefault(r['activity_id'], dict(label=r['label'], tgf=r['tests_grade_fit'], kaf=r['kept_apart_from'].split(), rows=[]))
            a['rows'].append(r)
        for k, a in acts.items():
            t5 = [p.strip() for p in a['tgf'].split(';') if p.strip().startswith('T5 ')]
            m = re.match(r'T5 (paid for|done|proposed|discussed) \((plain|strained|split)\)$', t5[0])   # the FIRST grade for T5
            a['grade'], a['fit'] = m.group(1), m.group(2)
        self.acts = acts
        self.plain = [k for k, a in acts.items() if a['fit'] == 'plain']
        pset = set(self.plain)
        self.edges = {tuple(sorted((k, p))) for k, a in acts.items() for p in a['kaf']}
        inner = [e for e in self.edges if e[0] in pset and e[1] in pset]
        self.comps = [c for c in components(self.plain, inner) if len(c) > 1]
        self.dag = {x for e in self.edges for x in e if x in pset and any(y not in pset for y in e)}
        ft = [r for r in self.read(self.V / 'figure_table.tsv') if r['item'] == TEST_LABEL][0]
        self.fe = {r['element']: r for r in self.read(self.V / 'figure_elements.tsv')}
        pp = self.read(self.V / 'programs_and_parts.tsv')
        self.progs = collections.OrderedDict()
        for r in pp:
            self.progs.setdefault(r['program'], []).append(r['part'])
        self.printed = {k: [p for p in v if p in pset] for k, v in self.progs.items() if k in pset}
        self.base = {r['row_id']: r for r in self.read(self.A / BASELINE_REL)}
        bm = re.search(r'batches (\d+) and (\d+)', self.fe['E081']['text'])
        n410 = re.match(r'The USAID Files document (\d+) activities', self.fe['E001']['text']).group(1)
        self.values = {
            'N109': ft['total'], 'N_PAID': ft['Paid for'], 'N_DONE': ft['Done'], 'N_PROP': ft['Proposed'], 'N_DISC': ft['Discussed'],
            'N410': n410, 'N85': str(len(self.plain)), 'N24': str(len(acts) - len(self.plain)),
            'N83': str(len(components(list(acts), self.edges))), 'N64': str(len(components(self.plain, inner))),
            'N11': str(len(self.progs)), 'N45': str(sum(len(v) for v in self.progs.values())),
            'N_PROGS': str(len(self.printed)), 'N_PARTS': str(len({x for v in self.printed.values() for x in v})),
            'FX_B1': bm.group(1), 'FX_B2': bm.group(2), 'FX_VDAY': str(int(VERSION[8:10])), 'FX_VYEAR': VERSION[:4]}
        for g in GRADES:
            self.values['NP_' + GKEY[g]] = str(sum(1 for k in self.plain if acts[k]['grade'] == g))
        if int(ft['total']) != len(acts) or [int(ft[x]) for x in ('Paid for', 'Done', 'Proposed', 'Discussed')] != \
                [sum(1 for a in acts.values() if a['grade'] == g) for g in GRADES]:
            sys.exit('check: figure_table.tsv and the extract disagree')

    def read(self, p):
        self.files.add(str(p))
        return tsv(p)

    def pages(self, doc):
        """{page: [text layer, OCR]} from text/<doc>.txt, pages marked '===== page N [text layer|OCR of page image] ====='."""
        if doc not in self._pages:
            p = self.D / 'text' / f'{doc}.txt'
            self.files.add(str(p))
            t = p.read_text(encoding='utf-8')
            out = {}
            ms = list(re.finditer(r'^===== page (\d+) \[(.*?)\] =====$', t, re.M))
            for i, m in enumerate(ms):
                end = ms[i + 1].start() if i + 1 < len(ms) else len(t)
                out.setdefault(int(m.group(1)), []).append(t[m.end():end])
            self._pages[doc] = out
        return self._pages[doc]

    def on_page(self, doc, page, needle):
        return found(needle, self.pages(doc).get(int(page), []))

    def pages_with(self, doc, needle):
        return [p for p, L in sorted(self.pages(doc).items()) if found(needle, L)]


def components(ids, edges):
    par = {i: i for i in ids}

    def find(i):
        while par[i] != i:
            par[i] = par[par[i]]
            i = par[i]
        return i
    for x, y in edges:
        if x in par and y in par:
            par[find(x)] = find(y)
    comp = collections.OrderedDict()
    for i in ids:
        comp.setdefault(find(i), []).append(i)
    return list(comp.values())


def roster_of(els):
    """The roster as elements.tsv lists it, in order: [{act, grade (the group heading above it), pair, attached record ids}]."""
    items, grade, pair, att = [], None, None, []
    heads = {'G_' + GKEY[g]: g for g in GRADES}
    heads['G_PROP2'] = 'proposed'
    for e in els:                               # an item's pair number, tags, dagger and program tag come before its label
        if not e['element'].startswith('E'):
            continue
        k, rid = e['kind'], e['record_id']
        if k == 'group heading':
            grade, pair, att = heads[rid], None, []
        elif k == 'pair number':
            pair = rid
        elif k in ('roster tag', 'roster dagger', 'program tag'):
            att.append(rid)
        elif k == 'roster label':
            items.append(dict(act=rid[2:], grade=grade, pair=pair, att=att))
            pair, att = None, []
        if k == 'group heading' and rid == 'G_PROP2':
            items.append(None)                     # a column break inside the proposed group
    return items


# the quotations and where they must stand (record id -> [(document, page)])
QUOTE_AT = {'Q1': [('batch-2-104', 2), ('batch-2-204', 2)], 'Q2': [('batch-2-165', 7)], 'Q2_CTX': [('batch-2-165', 6)]}
FIG_EL = {'GD_PAID': 'E050', 'GD_DONE': 'E050', 'GD_PROP': 'E050', 'GD_DISC': 'E050', 'W_LEG_TITLE': 'E025', 'W_FOOT_FIT': 'E080'}
BASE_ROWS = {'S_MISSION': ['P170', 'P171', 'P172', 'P178'], 'S_WWD': ['P169'], 'S_MISSION_CITE': ['P170', 'P171', 'P172', 'P178'],
             'S_WWD_CITE': ['P169']}


def element_problems(R, els, rec):
    """Returns (problems, per-kind counts {kind: [elements, checked, own wording, outside only]})."""
    P, kinds = [], {}
    V = R.values
    for e in els:
        k = kinds.setdefault(e['kind'], [0, 0, 0, 0])
        k[0] += 1
        eid, text, rid = e['element'], e['text'], e['record_id']
        r = rec.get(rid)
        if r is None:
            P.append(f'{eid}: NO RECORD ROW {rid}')
            continue
        if e['source'] != r['source']:
            P.append(f'{eid}: SOURCE DIFFERS FROM ITS RECORD ROW')
        bad, checked = [], True
        if eid.startswith('M'):                                      # marks: the value drawn
            kk = e['kind']
            if kk == 'mark: roster marker':
                if text != R.acts.get(rid[2:], {}).get('grade'):
                    bad.append(f'MARKER drawn as {text}, the first T5 grade of {rid[2:]} is {R.acts.get(rid[2:], {}).get("grade")}')
            elif kk == 'mark: count strip segment':
                if text != V.get(rid):
                    bad.append(f'COUNT STRIP {rid}: {text} drawn, the tables give {V.get(rid)}')
            elif kk == 'mark: legend swatch':
                if text not in GRADES or rid != 'G_' + GKEY[text]:
                    bad.append(f'SWATCH {text} under {rid}')
            P += [f'{eid}: {b}' for b in bad]
            k[1] += 1
            continue
        if norm(r['text']) != norm(text):
            P.append(f'{eid}: ELEMENT TEXT DIFFERS FROM ITS RECORD ROW {rid}')
        kind = r['kind']
        if kind == 'count':
            if text != V.get(rid):
                bad.append(f'COUNT: {text} drawn, the tables give {V.get(rid)}')
        elif kind == 'wording':
            if r['refs']:
                want = [V.get(x) for x in r['refs'].split(';')]
                if nums(text) != want:
                    bad.append(f'NUMBERS {nums(text)} in the text, the tables give {want}')
            elif nums(text):
                bad.append('a number with no source')
            if rid in FIG_EL:                                        # "A strained fit is X." where the posted foot has "strained fit (X"
                m = re.match(r'A (\w+ fit) is (.*)\.$', text)
                if not m or not found(f'{m.group(1)} ({m.group(2)}', [R.fe[FIG_EL[rid]]['text']]):
                    bad.append(f'NOT THE POSTED FIGURE\'S WORDS ({FIG_EL[rid]})')
            elif rid == 'W_SOURCES':
                if not text.startswith(R.fe['E081']['text'].split('; YouGov')[0]):
                    bad.append('THE SOURCES LINE DOES NOT OPEN AS THE POSTED FIGURE\'S (E081)')
            elif not r['refs']:
                checked = False
        elif kind in ('grade definition', 'legend title'):
            if not found(text, [R.fe[FIG_EL[rid]]['text']]):
                bad.append(f'NOT IN THE POSTED FIGURE\'S {FIG_EL[rid]}')
        elif kind == 'grade word':
            if rid == 'W_PROPOSED':
                if text != 'PROPOSED' or any(R.acts[a]['grade'] != 'proposed' or R.acts[a]['fit'] != 'plain' for a in ('c1_05-a001', 'c1_05-a003')):
                    bad.append('PROPOSED is not the first T5 grade of the two priced activities')
            elif rid == 'G_PROP2':
                if not text.startswith(rec['G_PROP']['text']):
                    bad.append('the continued heading is not the grade word')
            elif not found(text + ':', [R.fe['E050']['text']]) or text.lower() not in GRADES:
                bad.append('GRADE WORD not as the posted figure defines it (E050)')
        elif kind == 'count' or rid in V:
            pass
        elif kind == 'label':
            a = R.acts.get(rid[2:])
            if not a or text != a['label']:
                bad.append(f'LABEL is not the catalogue label of {rid[2:]}')
            elif a['fit'] != 'plain':
                bad.append(f'{rid[2:]} is named but is a {a["fit"]} fit')
        elif kind == 'statement':
            want = {norm(R.base[x]['quote_exact']) for x in BASE_ROWS[rid]}
            if quoted(text) != [q for q in quoted(text)] or len(want) != 1 or [norm(q) for q in quoted(text)] != list(want):
                bad.append(f'STATEMENT is not the quote_exact of {BASE_ROWS[rid]}')
        elif kind == 'citation':
            if rid in BASE_ROWS:
                caps = sorted(re.search(r'capture (\d{4}-\d{2}-\d{2})', R.base[x]['capture']).group(1) for x in BASE_ROWS[rid])
                ds = sorted(f'{y}-{MONTHS.index(m) + 1:02d}-{int(d):02d}' for m, d, y in DATE.findall(text))
                if ds != caps:
                    bad.append(f'DATES {ds}, the captures {caps}')
                for q in quoted(text):
                    if not any(f'""{q}""' in R.base[x]['source'] or f'"{q}"' in R.base[x]['source'] for x in BASE_ROWS[rid]):
                        bad.append(f'PAGE NAME "{q}" is not in the source column of {BASE_ROWS[rid]}')
            elif rid == 'Q1_SRC':
                t = re.search(r'"([^"]+),"', text)
                if not t or not all(R.on_page(d, 1, t.group(1)) for d in ('batch-2-104', 'batch-2-204')):
                    bad.append('the document title is not on p. 1 of the two drafts')
                pg = re.findall(r'p\. (\d+)', text)
                for d in ('batch-2-104', 'batch-2-204'):
                    if pg != [str(p) for p in R.pages_with(d, quoted(rec['Q1']['text'])[0])]:
                        bad.append(f'PAGE {pg} is not the page Q1 stands on in {d}')
                if 'draft' in text.lower() and {x['doc_status'] for x in R.rows if x['document'] in ('batch-2-104', 'batch-2-204')} != {'draft'}:
                    bad.append('CALLED A DRAFT, but the extract\'s doc_status is not draft')
            elif rid == 'Q2_SRC':
                t = re.search(r'"([^"]+),"', text)
                if not t or not R.on_page('batch-2-165', 1, t.group(1)):
                    bad.append('the document title is not on p. 1 of the talking points')
                for m, d, y in DATE.findall(text):
                    if not R.on_page('batch-2-165', 1, f'{m} {d}, {y}'):
                        bad.append(f'"{m} {d}, {y}" is not the date on p. 1 of the talking points')
                if re.search(r'(?i)draft', text):
                    bad.append('the talking points are called a draft')
                pg = re.findall(r'p\. (\d+)', text)
                if pg != [str(p) for p in R.pages_with('batch-2-165', quoted(rec['Q2']['text'])[0])]:
                    bad.append(f'PAGE {pg} is not the page Q2 stands on')
        elif kind == 'quotation':
            for q in quoted(text):
                for d, p in QUOTE_AT[rid]:
                    if not R.on_page(d, p, q):
                        bad.append(f'QUOTATION NOT ON {d} p. {p}: "{q[:60]}"')
            if rid == 'Q2_CTX':
                pg = re.findall(r'p\. (\d+)', text)
                if pg != [str(p) for p in R.pages_with('batch-2-165', quoted(text)[0])]:
                    bad.append(f'PAGE {pg} is not the page the quotation stands on')
        elif kind == 'amount':
            q = rid.replace('_AMT', '')
            if text not in rec[q]['text'] or not all(R.on_page(d, p, text) for d, p in QUOTE_AT[q]):
                bad.append(f'AMOUNT not inside {q} or not on its page')
        elif kind == 'abbreviation':
            m = re.match(r'(batch-\d-\d+) p\. (\d+)', r['source'])
            ab, ex = text.split(': ', 1)
            if not m or not R.on_page(m.group(1), m.group(2), r['source_words']) or ex not in norm(r['source_words']) \
                    or f'({ab})' not in r['source_words']:
                bad.append(f'ABBREVIATION not as {r["source"]} spells it out')
        elif kind == 'pair number':
            n = int(rid.split('_')[1])
            if text != str(n) or n > len(R.comps):
                bad.append(f'PAIR NUMBER {text} is not a kept-apart group')
            elif r['source'].split('connected members ')[1].split() != R.comps_numbered[n - 1]:
                bad.append(f'PAIR {n} names other members than the extract\'s group {R.comps_numbered[n - 1]}')
        elif kind == 'mark':                                         # the dagger (its placement: figure rule)
            if set(r['source'].split(': ')[-1].split()) != R.dag:
                bad.append(f'DAGGER rests on {r["source"].split(": ")[-1]}, the extract gives {sorted(R.dag)}')
        elif kind == 'program':
            if rid[5:] not in R.printed or r['source_words'].split() != R.progs[rid[5:]]:
                bad.append(f'PROGRAM TAG of {rid[5:]} does not trace to programs_and_parts.tsv')
        elif kind == 'tag':
            checked = False                                          # (i) and (ii): the figure's marks; placement is a figure rule
        else:
            checked = False
        P += [f'{eid}: {b}' for b in bad]
        if checked:
            k[1] += 1
        else:
            k[2] += 1
    return P, kinds


def figure_problems(R, els, rec):
    """The figure-wide rules; returns {rule: [problems]}."""
    out = {}
    items = roster_of(els)
    flat = [i for i in items if i]
    p = out.setdefault('the roster names the 85 plain fits and only them, each once, under the heading of its first T5 grade', [])
    seen = [i['act'] for i in flat]
    if sorted(seen) != sorted(R.plain) or len(seen) != len(set(seen)):
        p.append(f'ROSTER holds {len(seen)} entries ({len(set(seen))} distinct), not the {len(R.plain)} plain fits')
    for i in flat:
        if i['act'] in R.acts and i['grade'] != R.acts[i['act']]['grade']:
            p.append(f'GRADE: {i["act"]} under {i["grade"]}, its first T5 grade is {R.acts[i["act"]]["grade"]}')
    p = out.setdefault('the members of a kept-apart group carry one number, numbered by first appearance, together within a grade', [])
    comp_of = {x: n for n, c in enumerate(R.comps) for x in c}
    first = []
    for i in flat:
        if i['act'] in comp_of and comp_of[i['act']] not in first:
            first.append(comp_of[i['act']])
    R.comps_numbered = [R.comps[n] for n in first]
    for n, c in enumerate(R.comps_numbered, 1):
        b = {i['pair'] for i in flat if i['act'] in c}
        if b != {f'PAIR_{n}'}:
            p.append(f'PAIR: group {c} carries {sorted(map(str, b))}, not PAIR_{n}')
        for g in GRADES:
            pos = [j for j, i in enumerate(items) if i and i['act'] in c and i['grade'] == g]
            if pos and pos != list(range(pos[0], pos[0] + len(pos))):
                p.append(f'PAIR: members {[items[j]["act"] for j in pos]} of one grade do not stand together')
    for i in flat:
        if i['act'] not in comp_of and i['pair']:
            p.append(f'PAIR: {i["act"]} carries {i["pair"]} but has no kept-apart partner among the plain fits')
    p = out.setdefault('the dagger marks the plain fits kept apart from a strained or split one, and only them', [])
    for i in flat:
        if ('DAGGER' in i['att']) != (i['act'] in R.dag):
            p.append(f'DAGGER {"drawn on" if "DAGGER" in i["att"] else "missing from"} {i["act"]}')
    p = out.setdefault('the program tags mark the programs among the plain fits, and only them', [])
    tagged = {i['act'] for i in flat if f'PROG_{i["act"]}' in i['att']}
    if tagged != set(R.printed) or any(x.startswith('PROG_') and x != f'PROG_{i["act"]}' for i in flat for x in i['att']):
        p.append(f'PROGRAM tags on {sorted(tagged)}; programs_and_parts.tsv gives {sorted(R.printed)}')
    p = out.setdefault('(i) and (ii) mark the activities of the two priced quotations', [])
    tags = {i['act']: [x for x in i['att'] if x.startswith('TAG_')] for i in flat}
    if tags.get('c1_05-a001') != ['TAG_1'] or tags.get('c1_05-a003') != ['TAG_2'] or sum(len(x) for x in tags.values()) != 2:
        p.append('the (i) and (ii) marks are not on c1_05-a001 and c1_05-a003 only')
    rows = {x['row']: x for x in R.rows}
    for q, a, rws in (('Q1', 'c1_05-a001', ('x1_06-064', 'x1_11-002')), ('Q2', 'c1_05-a003', ('x1_09-045',))):
        if any(rows.get(x, {}).get('activity_id') != a for x in rws) or not any(
                found(quoted(rec[q]['text'])[0][:60], [rows[x]['quotation']]) or rows[x]['document'] in [d for d, _ in QUOTE_AT[q]]
                for x in rws if x in rows):
            p.append(f'{q} is not of {a} in the extract')
    p = out.setdefault('the count strip adds to the total; PROPOSED is drawn twice', [])
    strip = [e for e in els if e['kind'] == 'mark: count strip segment']
    if sum(int(e['text']) for e in strip) != int(R.values['N109']) or len(strip) != 4:
        p.append('the count strip does not add to the total')
    if sum(1 for e in els if e['record_id'] == 'W_PROPOSED') != 2 or sum(1 for e in els if e['kind'] == 'callout amount') != 2:
        p.append('PROPOSED is not drawn twice beside the two amounts')
    return out


def claim_problems(R, els, rec, claims):
    """Returns (problems, {line kind: [lines, checked, outside]}). The claim table has no kind column: a line's kind is read from
    the cells it fills."""
    P, kinds = [], {}
    V = R.values
    texts = [e['text'] for e in els if e['element'].startswith('E')]
    num_rows = {k: r['source'] for k, r in rec.items() if k in V}
    for i, c in enumerate(claims, 2):
        v, doc, act = c['value_or_quotation'], c['document'], c['activity_id']
        ids = re.findall(r'c\d_\d\d-a\d{3}', act)
        if c['claim'].startswith('pair number '):
            lk = 'pair number (kept-apart group)'
        elif v == 'a program; its campaigns are also listed':
            lk = 'program tag (programs_and_parts.tsv)'
        elif re.fullmatch(r'[\d ]+', v):
            lk = 'count from the tables'
        elif doc.startswith(BASELINE_REL):
            lk = "USAID's own sentence or its citation (baseline table)"
        elif c['row'] and ':' in c['page']:
            lk = 'roster label (catalogue label of the activity)'
        elif c['row']:
            lk = 'priced quotation, amount or citation (page text)'
        elif re.fullmatch(r'batch-\d-\d+', doc) and c['page'].isdigit():
            lk = 'abbreviation as the page spells it out'
        else:
            lk = 'unknown'
        k = kinds.setdefault(lk, [0, 0, 0])
        k[0] += 1
        where = f'claims.tsv line {i}'
        bad = []
        if lk == 'pair number (kept-apart group)':
            n = int(v)
            if n > len(R.comps_numbered) or set(ids) != set(R.comps_numbered[n - 1]) or not any(e['record_id'] == f'PAIR_{n}' for e in els):
                bad.append(f'PAIR {v}: the group {ids} is not the extract\'s group numbered {v}')
        elif lk == 'program tag (programs_and_parts.tsv)':
            m = re.match(r'umbrella_of: (.*); printed parts: (.*)$', c['row'])
            if not m or m.group(1).split() != R.progs.get(act, []) or set(m.group(2).split()) != set(R.printed.get(act, ['@'])):
                bad.append(f'PROGRAM {act}: its parts are not those of programs_and_parts.tsv')
            if act in R.acts and (c['grade'] != R.acts[act]['grade'] or c['fit'] != R.acts[act]['fit']):
                bad.append('GRADE or fit is not the extract\'s')
        elif lk == 'count from the tables':
            named = {key: V[key] for key, s in num_rows.items() if s and s in doc}
            got = v.split()
            if not named or sorted(got) != sorted(set(named.values())) and sorted(got) != sorted(named.values()):
                bad.append(f'COUNTS {got}: the tables named give {named}')
            if nums(c['claim']) and [x for x in nums(c['claim']) if x in got] != [x for x in got if x in nums(c['claim'])]:
                bad.append('the numbers are not printed in the claim')
            if not all(x in nums(c['claim']) for x in got) and c['claim'] not in got:
                bad.append(f'COUNT {v} is not printed in the claim')
            want = None
            if c['grade'] and c['fit'] == 'plain' and 'first T5 grade is' in doc:
                want = {a for a in R.plain if R.acts[a]['grade'] == c['grade']}
            elif c['fit'] == 'strained or split':
                want = set(R.acts) - set(R.plain)
            elif 'Kept apart from one of the' in c['claim']:
                want = R.dag
            elif ' | parts: ' in act:
                want = set(R.printed) | {x for y in R.printed.values() for x in y}
            elif 'umbrella_of is not empty' in doc:
                want = set(R.progs)
            if want is not None and set(ids) != set(want):
                bad.append(f'ACTIVITIES listed are not the {len(want)} the tables give')
        elif lk == "USAID's own sentence or its citation (baseline table)":
            rws = re.findall(r'P\d{3}', doc.split(' column')[0])
            if 'quote_exact' in doc:
                if any(norm(v) != norm(R.base[x]['quote_exact']) for x in rws):
                    bad.append(f'the sentence is not the quote_exact of {rws}')
            else:
                if [norm(x) for x in v.split(' | ')] != [norm(R.base[x]['source'] + ' ' + R.base[x]['capture']) for x in rws]:
                    bad.append(f'the citation is not the source and capture of {rws}')
        elif lk == 'roster label (catalogue label of the activity)':
            a = R.acts.get(act)
            rows = {x['row']: x for x in R.rows}
            pairs_ = list(zip(c['row'].split(), c['page'].split()))     # each row with its document:page
            if not a or v != a['label'] or c['claim'] != v:
                bad.append(f'LABEL is not the catalogue label of {act}')
            elif len(c['row'].split()) != len(c['page'].split()) or any(
                    rw not in rows or rows[rw]['activity_id'] != act or f'{rows[rw]["document"]}:{rows[rw]["page"]}' != pg
                    for rw, pg in pairs_) or set(c['document'].split()) != {pg.split(':')[0] for _, pg in pairs_}:
                bad.append(f'ROWS {c["row"][:40]} with their pages are not rows of {act} in the extract')
            elif (c['grade'], c['fit']) != (a['grade'], a['fit']) or c['test'] != 'T5':
                bad.append(f'GRADE {c["grade"]} ({c["fit"]}) is not the first T5 grade of {act}')
        elif lk == 'priced quotation, amount or citation (page text)':
            a = R.acts.get(act)
            rws = [x for x in R.rows if x['row'] in c['row'].split()]
            if not a or len(rws) != len(c['row'].split()) or any(x['activity_id'] != act for x in rws):
                bad.append(f'ROWS {c["row"]} are not rows of {act}')
            elif (c['grade'], c['fit']) != (a['grade'], a['fit']):
                bad.append(f'GRADE {c["grade"]} ({c["fit"]}) is not the first T5 grade of {act}')
            pieces = quoted(v) or [v]
            for d in doc.split():
                for q in pieces:
                    if not any(R.on_page(d, pg, q.rstrip(' .,;:')) for pg in c['page'].split()):
                        bad.append(f'"{q[:50]}" is not on {d} p. {c["page"]}')
                for m_, dd, y in DATE.findall(v):
                    if not any(R.on_page(d, pg, f'{m_} {dd}, {y}') for pg in c['page'].split()):
                        bad.append(f'DATE {m_} {dd}, {y} is not on {d}')
        elif lk == 'abbreviation as the page spells it out':
            ab, ex = c['claim'].split(': ', 1)
            if not R.on_page(doc, c['page'], v) or ex not in norm(v) or f'({ab})' not in v:
                bad.append(f'ABBREVIATION {ab} is not spelt out so on {doc} p. {c["page"]}')
        else:
            bad.append('cannot tell what kind of line this is')
        if lk not in ('pair number (kept-apart group)', 'program tag (programs_and_parts.tsv)'):
            if not any(norm(c['claim']) == norm(t) for t in texts) and not (lk == 'count from the tables' and c['claim'] in V.values()):
                bad.append('THE CLAIM IS NOT A TEXT ON THE FIGURE')
        else:
            if not c['claim'].startswith(f'pair number {v} ') and not c['claim'].startswith(v):
                bad.append('THE CLAIM DOES NOT NAME ITS VALUE')
        P += [f'{where}: {b}' for b in bad]
        k[1] += not bad
    return P, kinds


def run(R, els, rec, claims, quiet=False):
    fig = figure_problems(R, els, rec)                       # first: it numbers the kept-apart groups as the roster shows them
    probs, kinds = element_problems(R, els, rec)
    cprobs, ckinds = claim_problems(R, els, rec, claims)
    if not quiet:
        for k, (n, chk, own, out) in kinds.items():
            ids = {e['element'] for e in els if e['kind'] == k}
            bad = sum(1 for p in probs if p.split(':')[0] in ids)
            print(f'element kind {k}: {n} elements; {chk} checked against a source in the two repositories; {own} the figure\'s own '
                  f'wording or mark (no source to check); {out} resting on a source outside both repositories; {bad} failures')
        for lk, (n, chk, out) in ckinds.items():
            print(f'claim lines "{lk}": {n}; {chk} checked; {out} outside both repositories (not checked here)')
        for rule, ps in fig.items():
            print(f'rule: {rule}: {"holds" if not ps else f"{len(ps)} failures"}')
    allp = probs + cprobs + [x for ps in fig.values() for x in ps]
    return allp, kinds, ckinds


def main():
    ap = argparse.ArgumentParser(description="Check every element of the own-image figure against its source in the two repositories.")
    ap.add_argument('--analysis', default=str(HERE.parent.parent), help='root of the analysis repository (default: found from this file)')
    ap.add_argument('--data', default=None, help='root of the data repository (default: usaid-files-data beside the analysis repository)')
    ap.add_argument('--control', action='store_true', help='plant one changed number and one changed word; each must be reported')
    a = ap.parse_args()
    root = Path(a.analysis).resolve()
    data = Path(a.data).resolve() if a.data else root.parent / 'usaid-files-data'
    if not (data / 'text').is_dir():
        sys.exit(f'check: no text/ folder in {data}: give --data <root of the data repository>')
    pack = root / 'figures' / NAME
    els = tsv(pack / 'elements.tsv')
    claims = tsv(pack / 'claims.tsv')
    rec = collections.OrderedDict((r['id'], r) for r in tsv(pack / 'build' / 'inputs' / 'record.tsv'))
    R = Repo(root, data)
    if a.control:
        plants = [('N109', '109', '110', r'^E\d+: COUNT: 110 drawn, the tables give 109'),
                  ('Q1', 'reputation', 'image', r'^E\d+: QUOTATION NOT ON batch-2-104 p\. 2')]
        hit = 0
        for rid, old, new, rx in plants:
            els2 = [dict(e, text=e['text'].replace(old, new)) if e['record_id'] == rid and e['element'].startswith('E') else e for e in els]
            rec2 = collections.OrderedDict((k, dict(r, text=r['text'].replace(old, new)) if k == rid else r) for k, r in rec.items())
            if els2 == els:
                sys.exit(f'control: {old!r} not found in the element of {rid}')
            probs, _, _ = run(R, els2, rec2, claims, quiet=True)
            m = [p for p in probs if re.search(rx, p)]
            hit += bool(m)
            print(f'control: the element of {rid} changed from {old!r} to {new!r} in the element and its record row: '
                  + (f'REPORTED: {m[0]}' if m else f'NOT REPORTED for its own reason (found: {probs[:2]})'))
        print(f'CONTROL PASS {hit} of {len(plants)} planted changes reported' if hit == len(plants)
              else f'CONTROL FAIL {hit} of {len(plants)} planted changes reported')
        sys.exit(0 if hit == len(plants) else 1)
    probs, kinds, ckinds = run(R, els, rec, claims)
    n = len(els)
    chk = sum(v[1] for v in kinds.values())
    own = sum(v[2] for v in kinds.values())
    out = sum(v[3] for v in kinds.values())
    print(f'elements: {n}; {chk} checked against a table cell, row quotation or page text in the two repositories; {own} the figure\'s '
          f'own wording or marks; {out} resting on a source outside both repositories')
    print(f'claim lines: {sum(v[0] for v in ckinds.values())}; {sum(v[1] for v in ckinds.values())} checked; '
          f'{sum(v[2] for v in ckinds.values())} outside both repositories')
    print(f'files read: {len(R.files)} (versions/{VERSION}, {EXTRACT_REL}, {BASELINE_REL}, text/ of the data repository)')
    if probs:
        for p in probs:
            print('FAIL', p)
        print(f'CHECK FAIL {len(probs)} failures in {n} elements')
        sys.exit(1)
    print(f'CHECK PASS {n} elements')


if __name__ == '__main__':
    main()
