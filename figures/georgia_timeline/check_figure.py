#!/usr/bin/env python3
"""check_figure.py: re-reads the Georgia timeline's elements.tsv and claims.tsv and checks every element that carries a source against
the table cell, row quotation or page text it names, inside the two repositories only (this analysis repository and the data
repository, https://github.com/kevinnbass/usaid-files-data).

Run (from anywhere; the analysis repository is found from this file's place unless --analysis is given):
  python3 -I figures/georgia_timeline/check_figure.py --data <root of the data repository>
  python3 -I figures/georgia_timeline/check_figure.py --data <root of the data repository> --control
Prints one line per element kind, one per kind of claim line and one per figure-wide rule, then a last line `CHECK PASS <n> elements`
or the failures and `CHECK FAIL ...`. --control plants one changed number and one changed word (in memory, in both the element and
its record row, as a consistent but false figure would carry them) and must report each for its own reason; last line
`CONTROL PASS 2 of 2 planted changes reported` or `CONTROL FAIL ...`. Exit 0 only on PASS.

What an element's source is: elements.tsv names, for each element, its row of the figure's record (build/inputs/record.tsv), whose
`sources` column gives where its words and numbers come from:
  doc:<doc_id>:<page>        the page in the data repository's text/<doc_id>.txt (text layer and OCR, as the file marks them)
  table:places.tsv:<place>:<column>[=n]   the cell of versions/2026-12-07a/cuts/places.tsv; table:catalogue_activities.tsv:rows=n
                             the number of activities of versions/2026-12-07a/catalogue_activities.tsv
  catalogue:<file>           versions/2026-12-07a/<file>
  extract:<activity>|all|count_review=n   figures/sources/georgia_2026-12-07a.tsv (the Georgia extract of version 2026-12-07a)
  umbrella:versions/2026-12-07a/programs_and_parts.tsv:count=n|parts=n|<activity>   the programs and their named parts
  owner:<file>               a ruling of the compiler on wording (a working file, not in the repositories): the figure's own words
  saved:<page>               Facebook's own reports, saved from the web (not in the repositories): not checked here
Rules (from the drawing lane's verify.py and check.py, the checks of words and numbers against their sources): every double-quoted
span of an element and every `source_words` piece of its row stands in one of its sources; every count equals the table and is
printed; every number of a count sentence has a table source; the activity of a move is in the extract, a plain fit at the grade
under the test shown, the rows named are its rows and the pages cited are of its documents; every date printed in a date line
stands in its sources; an organisation named outside quotation marks stands in the move's sources; year marks come from the
moves' sort keys; moves are numbered 1 to N in the order of their sort keys; no two drawn activities are a kept-apart pair; a
program's note lists the moves of its parts (programs_and_parts.tsv); the negatives the figure states (no date on a document's
pages, no program named in the memo's sentence) hold on the pages. The claim table: each line's claim is the element's text, and
its quotation, date, grade, count, program part or title stands where the line says. Left out: the lane's planted false
sentences and its editorial rules (required and forbidden wordings, persons, layout), which are not checks against a source.
Licence of this script: MIT (LICENSE.md of the repository).
"""
import argparse, csv, re, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent          # figures/georgia_timeline
NAME = 'georgia_timeline'
VERSION = '2026-12-07a'
EXTRACT_REL = 'figures/sources/georgia_2026-12-07a.tsv'
REVIEW = 'publication-018'
QCH = '"\'‘’“”`´'
ORGS = ['Zinc Network', 'International Society for Fair Elections and Democracy', 'Facebook/Meta', 'Information Integrity Coalition',
        'Digital Forensic Research Lab', 'USAID/Georgia', 'Civil Georgia', 'Georgian Dream', 'IREX', 'Office of Security',
        'Office of Transition Initiatives', 'OTI', 'State Department', 'Internews', 'ABA ROLI', 'Europe and Eurasia', 'Google',
        'Twitter', 'YouTube', 'TikTok', 'Telegram', 'Espersona', 'Panda', 'NORC']
OUTSIDE = ('owner', 'saved')
csv.field_size_limit(10 ** 9)


def norm(s):
    s = s.replace('​', '').replace('‌', '').replace('‍', '').replace('﻿', '').replace('\xa0', ' ')
    s = s.translate({ord(c): "'" for c in QCH})
    return re.sub(r'\s+', ' ', s).strip()


def found(piece, texts):
    p = norm(piece).rstrip(' .,;:')
    p2 = norm(piece)
    return any(p and (p in t or p2 in t) for t in texts)


def quoted_spans(text):
    idx = [m.start() for m in re.finditer('"', text)]
    if len(idx) % 2:
        return None
    return [text[idx[i] + 1: idx[i + 1]] for i in range(0, len(idx), 2)]


def tsv(p):
    with open(p, encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f, delimiter='\t'))


class Repo:
    def __init__(self, analysis, data):
        self.A, self.D = Path(analysis), Path(data)
        self.V = self.A / 'versions' / VERSION
        self.EX = tsv(self.A / EXTRACT_REL)
        self.PLACES = {r['place']: r for r in tsv(self.V / 'cuts' / 'places.tsv')}
        self.PP = tsv(self.V / 'programs_and_parts.tsv')
        self._pages, self._files = {}, {}

    def text_of(self, p):
        if p not in self._files:
            self._files[p] = Path(p).read_text(encoding='utf-8')
        return self._files[p]

    def pages(self, doc):
        """{page: {'text': ..., 'ocr': ...}} from text/<doc>.txt, pages marked '===== page N [text layer|OCR of page image] ====='."""
        if doc not in self._pages:
            t = self.text_of(self.D / 'text' / f'{doc}.txt')
            out = {}
            ms = list(re.finditer(r'^===== page (\d+) \[(.*?)\] =====$', t, re.M))
            for i, m in enumerate(ms):
                end = ms[i + 1].start() if i + 1 < len(ms) else len(t)
                layer = 'ocr' if 'OCR' in m.group(2) else 'text'
                out.setdefault(int(m.group(1)), {}).setdefault(layer, '')
                out[int(m.group(1))][layer] += t[m.end():end]
            self._pages[doc] = out
        return self._pages[doc]

    def page_texts(self, doc, pg):
        P = self.pages(doc).get(int(pg), {})
        return [norm(P.get('text', '')), norm(P.get('ocr', ''))]

    def source(self, spec):
        """(texts, {wanted number: number found}, outside) for one source spec."""
        nums = {}
        kind, _, rest = spec.partition(':')
        if kind in OUTSIDE:
            return [], nums, True
        if kind == 'doc':
            doc, _, pg = rest.partition(':')
            return self.page_texts(doc, pg), nums, False
        if kind == 'extract':
            if rest == 'all':
                return [norm(self.text_of(self.A / EXTRACT_REL))], nums, False
            if rest.startswith('count_review='):
                nums[int(rest.split('=')[1])] = len({r['activity_id'] for r in self.EX if r['document'] == REVIEW})
                return [], nums, False
            rows = [r for r in self.EX if r['activity_id'] == rest]
            return [norm(' '.join(' '.join(r.values()) for r in rows))], nums, False
        if kind == 'table':
            f, _, key = rest.partition(':')
            want = None
            if '=' in key:
                key, want = key.split('=')
            if f == 'places.tsv':
                place, col = key.split(':')
                got, txt = int(self.PLACES[place][col]), [norm(self.text_of(self.V / 'cuts' / 'places.tsv'))]
            elif f == 'catalogue_activities.tsv':
                got, txt = len(tsv(self.V / 'catalogue_activities.tsv')), []
            else:
                raise SystemExit(f'unknown table {f}')
            if want is not None:
                nums[int(want)] = got
            return txt, nums, False
        if kind == 'umbrella':
            _path, _, what = rest.rpartition(':')
            if what.startswith('count='):
                nums[int(what.split('=')[1])] = len({r['program'] for r in self.PP})
                return [], nums, False
            if what.startswith('parts='):
                nums[int(what.split('=')[1])] = len(self.PP)
                return [], nums, False
            rs = [r for r in self.PP if r['program'] == what]
            return ([norm(' '.join([what, rs[0]['program_label']] + [r['part'] for r in rs]))] if rs else []), nums, False
        if kind == 'catalogue':
            return [norm(self.text_of(self.V / rest))], nums, False
        raise SystemExit(f'unknown source kind {spec}')


def element_problems(R, els, rec):
    """Returns (problems, per-kind counts {kind: [elements, checked, own wording, outside only]})."""
    P, kinds = [], {}
    by = {r['id']: r for r in rec if r['shown'] == 'yes'}
    drawn_ids = {e['record_id'] for e in els}
    for r in by.values():
        if r['id'] not in drawn_ids:
            P.append(f'{r["id"]}: RECORD ROW NOT DRAWN (no element names it)')
    EXA = {}
    for e in R.EX:
        EXA.setdefault(e['activity_id'], []).append(e)
    for e in els:
        k = kinds.setdefault(e['kind'], [0, 0, 0, 0])
        k[0] += 1
        eid, text = e['element'], e['text']
        if eid.startswith('yr.'):
            _, y, mv = eid.split('.')
            if text != y or by.get(mv + '.num', {}).get('sort', '')[:4] != y:
                P.append(f'{eid}: YEAR MARK NOT FROM A SORT KEY')
            k[1] += 1
            continue
        r = by.get(e['record_id'])
        if r is None:
            P.append(f'{eid}: NO RECORD ROW {e["record_id"]}')
            continue
        if norm(r['text']) != norm(text):
            P.append(f'{eid}: ELEMENT TEXT DIFFERS FROM ITS RECORD ROW')
        texts, nums, outside, inside = [], {}, False, False
        specs = [s for s in r['sources'].split(';') if s]
        for spec in specs:
            t, n, o = R.source(spec)
            texts += t
            nums.update(n)
            outside |= o
            inside |= not o
        spans = quoted_spans(text)
        if spans is None:
            P.append(f'{eid}: odd number of quotation marks')
            spans = []
        unchecked = 0
        for s in spans:
            if not found(s, texts):
                if outside:
                    unchecked += 1
                else:
                    P.append(f'{eid}: QUOTATION NOT FOUND in {r["sources"]}: {s[:90]}')
        for w in [w for w in r['source_words'].split('|') if w]:
            if not found(w, texts):
                if outside:
                    unchecked += 1
                else:
                    P.append(f'{eid}: SOURCE WORDS NOT FOUND in {r["sources"]}: {w[:90]}')
        for want, got in nums.items():
            if want != got:
                P.append(f'{eid}: COUNT {want} but the table gives {got}')
            if str(want) not in text:
                P.append(f'{eid}: COUNT {want} not in the text')
        if r['kind'] == 'count':
            for n in re.findall(r'\b\d+\b', text):
                if re.fullmatch(r'(19|20)\d\d', n):
                    continue
                if int(n) not in nums:
                    P.append(f'{eid}: NUMBER {n} in the text has no table source')
        act = r['activity_id']
        if act:
            ex = EXA.get(act, [])
            if not ex:
                P.append(f'{eid}: activity {act} not in the extract')
            else:
                if f"{r['test']} {r['grade']} (plain)" not in ex[0]['tests_grade_fit']:
                    P.append(f"{eid}: {act} is not '{r['test']} {r['grade']} (plain)' in the extract ({ex[0]['tests_grade_fit']})")
                rows = {x['row'] for x in ex}
                for rw in r['rows'].split():
                    if rw not in rows:
                        P.append(f'{eid}: row {rw} does not belong to {act}')
                docs = {x['document'] for x in ex}
                for spec in specs:
                    if spec.startswith('doc:') and spec.split(':')[1] not in docs:
                        P.append(f'{eid}: cites {spec}, not a document of {act}')
        if inside and not (outside and unchecked):
            k[1] += 1
        elif not inside and all(s.startswith('owner:') for s in specs) and not spans:
            k[2] += 1
        else:
            k[3] += 1
    return P, kinds


MON = r'(?:January|February|March|April|May|June|July|August|September|October|November|December)'
DATE_RX = MON + r' \d{1,2}, \d{4}|' + MON + r' \d{4}|' + MON + r' \d{1,2}\b|\d{1,2}/\d{4}-\d{1,2}/\d{4}|\b(?:19|20)\d\d\b'


def figure_problems(R, els, rec):
    """The figure-wide rules; returns {rule: [problems]}."""
    out = {}
    shown = [r for r in rec if r['shown'] == 'yes']
    text_of = {e['record_id']: e['text'] for e in els}
    T = lambda r: text_of.get(r['id'], r['text'])                     # the element's text where drawn
    by = {r['id']: r for r in shown}
    moves = sorted([r for r in shown if r['kind'] == 'num'], key=lambda r: int(T(r)))
    p = out.setdefault('moves numbered 1 to N in the order of their sort keys', [])
    keys = [r['sort'] for r in moves]
    if keys != sorted(keys) or len(set(keys)) != len(keys):
        p.append('NUMBERING DOES NOT FOLLOW THE SORT KEYS')
    if [int(T(r)) for r in moves] != list(range(1, len(moves) + 1)):
        p.append('MOVES NOT NUMBERED 1..N')
    p = out.setdefault('every date printed in a date line stands in its sources', [])
    for r in shown:
        if r['kind'] != 'date':
            continue
        texts, outside = [], False
        for s in r['sources'].split(';'):
            if s:
                t, _, o = R.source(s)
                texts += t
                outside |= o
        if outside and not any(not s.startswith(OUTSIDE) for s in r['sources'].split(';') if s):
            continue                                                  # Facebook's date: its source is outside the repositories
        blob = ' '.join(texts)
        for m in re.finditer(DATE_RX, T(r)):
            d = m.group(0).strip(' ,')
            if not d or d == 'May':
                continue
            parts = re.findall(r'[A-Za-z]+|\d+', d)
            ok = found(d, texts) or found(d.upper(), texts) or all(x in blob for x in parts) and (
                not re.search(r'\d{4}', d) or re.search(r'\d{4}', d).group(0) in blob)
            if not ok:
                p.append(f'{r["id"]}: DATE NOT IN ITS SOURCE: {d}')
            if re.fullmatch(MON + r' \d{1,2}, \d{4}', d):
                mon, day, yr = re.findall(r'[A-Za-z]+|\d+', d)
                if not (found(d, texts) or found(f'{day} {mon} {yr}', texts) or found(f'{mon} {day}', texts) and yr in blob
                        or found(f'{mon} {int(day)}th', texts) and yr in blob):
                    p.append(f'{r["id"]}: DATE NOT IN ITS SOURCE (exact day): {d}')
    p = out.setdefault('an organisation named outside quotation marks stands in the move\'s sources', [])
    for r in shown:
        if r['kind'] not in ('label', 'own') or not r['activity_id']:
            continue
        mv = r['id'].split('.')[0]
        texts = []
        for x in shown:
            if x['id'].startswith(mv + '.'):
                for s in x['sources'].split(';'):
                    if s:
                        texts += R.source(s)[0]
        texts += R.source('extract:' + r['activity_id'])[0]
        bare = re.sub(r'"[^"]*"', ' ', T(r))
        for o in ORGS:
            if re.search(r'\b' + re.escape(o) + r'\b', bare) and not found(o, texts):
                p.append(f'{r["id"]}: WRONG ACTOR: names "{o}", which its sources do not')
    p = out.setdefault('no two drawn activities are a kept-apart pair (extract column kept_apart_from)', [])
    drawn = {r['activity_id'] for r in shown if r['activity_id']}
    for e in R.EX:
        if e['activity_id'] in drawn:
            for k in e['kept_apart_from'].split():
                if k in drawn:
                    p.append(f'KEPT-APART PAIR DRAWN: {e["activity_id"]} with {k}')
    p = out.setdefault('a program\'s note lists the moves of its drawn parts (programs_and_parts.tsv)', [])
    parts_of = {}
    for x in R.PP:
        parts_of.setdefault(x['program'], []).append(x['part'])
    num_of = {r['activity_id']: int(T(r)) for r in moves}
    undated = {r['activity_id'] for r in shown if r['id'].startswith('u1.')}
    umb = {r['id'].split('.')[0]: r for r in shown if r['kind'] == 'umbrella'}
    for r in moves:
        parts = [x for x in parts_of.get(r['activity_id'], []) if x in num_of or x in undated]
        mv = r['id'].split('.')[0]
        if parts and mv not in umb:
            p.append(f'UMBRELLA NOT SAID: move {T(r)} ({r["activity_id"]}) has parts drawn: {parts}')
        if mv in umb:
            t = T(umb[mv])
            nums = set()
            for m in re.finditer(r'(\d+) to (\d+)|(\d+)', t.split(':', 1)[1] if ':' in t else t):
                nums |= set(range(int(m.group(1)), int(m.group(2)) + 1)) if m.group(1) else {int(m.group(3))}
            want = {num_of[x] for x in parts if x in num_of}
            if nums != want:
                p.append(f'UMBRELLA NOTE LISTS THE WRONG MOVES: move {T(r)}: says {sorted(nums)}, the table gives {sorted(want)}')
            if any(x in undated for x in parts) != ('undated item' in t):
                p.append(f'UMBRELLA NOTE AND THE UNDATED ITEM DISAGREE: move {T(r)}')
    for mv in umb:
        if not any(x in num_of or x in undated for x in parts_of.get(by[mv + '.num']['activity_id'], [])):
            p.append(f'UMBRELLA NOTE ON A MOVE WITH NO PARTS DRAWN: {mv}')
    p = out.setdefault('the negatives the figure states hold on the pages', [])
    memo = norm(' '.join(R.pages('publication-003')[24].values()))
    if 'In Georgia, Facebook credited' not in memo:
        p.append('the memo sentence "In Georgia, Facebook credited" is not on publication-003 p. 24')
    else:
        sent = memo.split('In Georgia, Facebook credited')[1].split('disinformation.')[0]
        if re.search(r'(19|20)\d\d', memo.split('In Georgia, Facebook credited')[1].split('.')[0]):
            p.append('fb.t2 says "the memo gives no date", but its sentence on p. 24 carries a year')
        if re.search(r'(?i)program|project|activity|GIIP', sent):
            p.append('m02 says the memo does not say which program supported the group, but its sentence names one')
    PAT = re.compile(MON + r'\s+\d{1,2},?\s+(?:19|20)\d\d|' + MON + r'\s+(?:19|20)\d\d|Date:|\d{1,2}/\d{1,2}/\d{2,4}')
    hits = [m.group(0) for L in R.pages('publication-237').values() for t in L.values() for m in PAT.finditer(t)]
    if hits or not PAT.search('Date: February 22, 2022'):
        p.append(f'm04.date says its pages print no date, but publication-237 prints {hits[:3]}')
    B = R.pages('batch-2-153')
    own = [m.group(0) for t in B[1].values() for m in PAT.finditer(t)] + [m.group(0) for L in B.values() for t in L.values() for m in re.finditer('Date:', t)]
    if own:
        p.append(f'the undated item: batch-2-153 prints a date of its own: {own[:3]}')
    return out


def claim_problems(R, els, rec, claims):
    """Returns (problems, {line_kind: [lines, checked, outside]})."""
    P, kinds = [], {}
    by_el = {e['element']: e for e in els}
    by_rec = {r['id']: r for r in rec}
    EXA = {}
    for e in R.EX:
        EXA.setdefault(e['activity_id'], []).append(e)
    pp = {(x['program'], x['part']) for x in R.PP}
    for i, c in enumerate(claims, 2):
        lk = c['line_kind']
        k = kinds.setdefault(lk, [0, 0, 0])
        k[0] += 1
        where = f'claims.tsv line {i} ({c["element"]})'
        e = by_el.get(c['element'])
        if e is None:
            P.append(f'{where}: names an element that is not in elements.tsv')
            continue
        if norm(c['claim']) != norm(e['text']):
            P.append(f'{where}: CLAIM IS NOT THE ELEMENT\'S TEXT')
        v = c['value_or_quotation']
        if lk.startswith('outside source'):
            k[2] += 1
            continue
        ok = True
        if lk.startswith("count from the owner's table"):
            r = by_rec.get(e['record_id'], {})
            nums = {}
            for s in r.get('sources', '').split(';'):
                if s:
                    nums.update(R.source(s)[1])
            if int(v) not in nums or nums[int(v)] != int(v) or not re.search(r'\b' + v + r'\b', e['text']):
                ok = False
                P.append(f'{where}: COUNT {v} is not a table count of this element printed in its text')
        elif lk == 'organisation named outside quotation marks':
            r = by_rec.get(e['record_id'], {})
            specs = [s for s in r.get('sources', '').split(';') if s]
            mv = e['record_id'].split('.')[0]
            if r.get('activity_id'):
                specs += [s for x in rec if x['id'].startswith(mv + '.') for s in x['sources'].split(';') if s]
                specs.append('extract:' + r['activity_id'])
            texts = [t for s in specs for t in R.source(s)[0]]
            if c['document'] and c['page']:
                texts += R.page_texts(c['document'], c['page'])
            low = [t.lower() for t in texts]                       # a name as a slide or heading prints it ("ZINC NETWORK")
            if any(s.startswith(OUTSIDE) for s in specs) and not found(v.lower(), low):
                k[2] += 1
                continue
            if not found(v.lower(), low) or v.lower() not in e['text'].lower():
                ok = False
                P.append(f'{where}: ORGANISATION "{v}" not in the element or not in its sources')
        elif lk.startswith('date as printed'):
            stands = [x for x in re.split(r'; (?=(?:doc|extract|catalogue|saved|table):\S+ prints )', c['date_stands']) if x]
            n_checked = 0
            for st in stands:
                m = re.match(r'(\S+) prints (.*)$', st)
                if not m:
                    ok = False
                    P.append(f'{where}: cannot read date_stands item {st[:60]!r}')
                    continue
                texts, _, outside = R.source(m.group(1))
                if outside:
                    continue
                n_checked += 1
                if not found(m.group(2), texts):
                    ok = False
                    P.append(f'{where}: DATE WORDS NOT IN {m.group(1)}: {m.group(2)[:60]}')
            if c['document'] and c['page']:
                n_checked += 1
                if not found(v, R.page_texts(c['document'], c['page'])):
                    ok = False
                    P.append(f'{where}: DATE "{v[:60]}" NOT ON {c["document"]} p. {c["page"]}')
            elif not any(found(v, R.source(re.match(r'(\S+) prints', st).group(1))[0]) for st in stands if re.match(r'(\S+) prints', st)):
                ok = False
                P.append(f'{where}: DATE "{v[:60]}" not in the sources its line names')
            if not n_checked:
                k[2] += 1
                continue
        elif lk.startswith('grade word'):
            ex = EXA.get(c['activity_id'], [])
            if not ex or f"{c['test']} {c['grade']} ({c['fit']})" not in ex[0]['tests_grade_fit'] or v != c['grade'].upper() \
                    or v != e['text']:
                ok = False
                P.append(f'{where}: GRADE WORD {v} is not the extract\'s grade of {c["activity_id"]} under {c["test"]}')
        elif lk == 'catalogue row quotation':
            ex = {x['row']: x for x in EXA.get(c['activity_id'], [])}
            rows = c['row'].split()
            if not rows or any(rw not in ex for rw in rows):
                ok = False
                P.append(f'{where}: ROW {c["row"]} is not a row of {c["activity_id"]} in the extract')
            elif not any(found(v, [norm(ex[rw]['quotation'])]) for rw in rows):
                ok = False
                P.append(f'{where}: QUOTATION not in the extract\'s quotation of row {c["row"]}')
            if not found(v, R.page_texts(c['document'], c['page'])):
                ok = False
                P.append(f'{where}: QUOTATION NOT ON {c["document"]} p. {c["page"]}: {v[:60]}')
            if not found(v, [norm(e['text'])]):
                ok = False
                P.append(f'{where}: QUOTATION NOT IN THE ELEMENT')
        elif lk.startswith('context quotation'):
            if not found(v, R.page_texts(c['document'], c['page'])):
                ok = False
                P.append(f'{where}: QUOTATION NOT ON {c["document"]} p. {c["page"]}: {v[:60]}')
            if not found(v, [norm(e['text'])]):
                ok = False
                P.append(f'{where}: QUOTATION NOT IN THE ELEMENT')
        elif lk.startswith('umbrella: part listed in umbrella_of of '):
            prog = lk.rsplit(' ', 1)[1]
            if (prog, v) not in pp or c['activity_id'] != prog:
                ok = False
                P.append(f'{where}: {v} is not a part of {prog} in programs_and_parts.tsv')
        elif lk == 'document title as the catalogue gives it':
            ex = EXA.get(c['activity_id'], [])
            if not any(found(v, [norm(x['document_title'])]) for x in ex) or not found(v, [norm(e['text'])]):
                ok = False
                P.append(f'{where}: TITLE "{v}" is not a document title of {c["activity_id"]} in the extract')
        else:
            ok = False
            P.append(f'{where}: unknown kind of claim line {lk!r}')
        k[1] += ok
    return P, kinds


def run(R, els, rec, claims, quiet=False):
    probs, kinds = element_problems(R, els, rec)
    fig = figure_problems(R, els, rec)
    cprobs, ckinds = claim_problems(R, els, rec, claims)
    if not quiet:
        for k, (n, chk, own, out) in kinds.items():
            bad = sum(1 for p in probs if p.split(':')[0] in {e['element'] for e in els if e['kind'] == k})
            print(f'element kind {k}: {n} elements; {chk} checked against a source in the two repositories; {own} the figure\'s own '
                  f'wording (a ruling on wording, no source to check); {out} resting on a source outside both repositories; {bad} failures')
        for lk, (n, chk, out) in ckinds.items():
            print(f'claim lines "{lk}": {n}; {chk} checked; {out} outside both repositories (not checked here)')
        for rule, ps in fig.items():
            print(f'rule: {rule}: {"holds" if not ps else f"{len(ps)} failures"}')
    allp = probs + cprobs + [x for ps in fig.values() for x in ps]
    return allp, kinds, ckinds


def main():
    ap = argparse.ArgumentParser(description='Check every element of the Georgia timeline against its source in the two repositories.')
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
    rec = tsv(pack / 'build' / 'inputs' / 'record.tsv')
    R = Repo(root, data)
    if a.control:
        plants = [('h.sub1', '22 paid for', '23 paid for', r'^h\.sub1: (COUNT 22 not in the text|NUMBER 23 in the text has no table source)'),
                  ('m03.landed1', 'several MPs', 'many MPs', r'^m03\.landed1: QUOTATION NOT FOUND')]
        hit = 0
        for eid, old, new, rx in plants:
            els2 = [dict(e, text=e['text'].replace(old, new)) if e['element'] == eid else e for e in els]
            rec2 = [dict(r, text=r['text'].replace(old, new)) if r['id'] == eid else r for r in rec]
            if els2 == els:
                sys.exit(f'control: {old!r} not found in {eid}')
            probs, _, _ = run(R, els2, rec2, claims, quiet=True)
            m = [p for p in probs if re.search(rx, p)]
            hit += bool(m)
            print(f'control: {eid} changed from {old!r} to {new!r} in the element and its record row: '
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
          f'own wording; {out} resting on Facebook\'s saved reports, which are not in the repositories (not checked here)')
    print(f'claim lines: {sum(v[0] for v in ckinds.values())}; {sum(v[1] for v in ckinds.values())} checked; '
          f'{sum(v[2] for v in ckinds.values())} outside both repositories')
    print(f'files read: {len(R._files)} (versions/{VERSION}, {EXTRACT_REL}, text/ of the data repository)')
    if probs:
        for p in probs:
            print('FAIL', p)
        print(f'CHECK FAIL {len(probs)} failures in {n} elements')
        sys.exit(1)
    print(f'CHECK PASS {n} elements')


if __name__ == '__main__':
    main()
