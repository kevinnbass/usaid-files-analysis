#!/usr/bin/env python3
"""check_figure.py: re-reads the Ukraine timeline's elements.tsv and claims.tsv and checks every element that carries a source against
the table cell, row quotation or page text it names, inside the two repositories only (this analysis repository and the data
repository, https://github.com/kevinnbass/usaid-files-data).

Run (from anywhere; the analysis repository is found from this file's place unless --analysis is given):
  python3 -I figures/ukraine_timeline/check_figure.py --data <root of the data repository>
  python3 -I figures/ukraine_timeline/check_figure.py --data <root of the data repository> --control
Prints one line per element kind, one per kind of claim line and one per figure-wide rule, then a last line `CHECK PASS <n> elements`
or the failures and `CHECK FAIL ...`. --control plants one changed number and one changed word (in memory, in both the element and
its record row, as a consistent but false figure would carry them) and must report each for its own reason; last line
`CONTROL PASS 2 of 2 planted changes reported` or `CONTROL FAIL ...`. Exit 0 only on PASS.

What an element's source is: elements.tsv names, for each element, its row of the figure's record (build/inputs/record.tsv), whose
`sources` column gives where its words and numbers come from:
  doc:<doc_id>:<page>        the page in the data repository's text/<doc_id>.txt (text layer and OCR, as the file marks them)
  table:places.tsv:<place>:<column>[=n]   the cell of versions/2026-12-07c/cuts/places.tsv; table:catalogue_activities.tsv:rows=n
                             the number of activities of versions/2026-12-07c/catalogue_activities.tsv
  catalogue:<file>           versions/2026-12-07c/<file>
  extract:<activity>|all|count_doc=<doc>=n   figures/sources/ukraine_2026-12-07c.tsv (the Ukraine extract of version 2026-12-07c)
  amount:<row>               the line of versions/2026-12-07c/cuts/amounts.tsv for that row
  umbrella:count=n|parts=n   the programs and their parts in the column umbrella_of of versions/2026-12-07c/catalogue_activities.tsv
  self:dates                 the figure's own date lines
  owner:<file>               a ruling of the compiler on wording (a working file, not in the repositories): the figure's own words
Rules (from the drawing lane's verify.py and check.py, the checks of words and numbers against their sources): every double-quoted
span of an element and every `source_words` piece of its row stands in one of its sources; every count equals the table and is
printed; every number of a count sentence has a table source; every dollar amount is a line of amounts.tsv, printed as the table
prints it, of the move's activity, with its scope said as the table gives it; the activity of a move is in the extract, a plain fit
at the grade under the test shown, the rows named are its rows and the pages cited are of its documents; no drawn activity is a
program or a part; every date printed in a date line stands in its sources; a date of the reporting document is worded as one
("Reported in", "Listed in", "Proposed in") and a date of the act is not; a year-only date is worded as one and placed after the
dated moves of its year; no move on the attached memo (publication-003 pp. 17-36) takes the cover memo's date; an organisation
named outside quotation marks stands in the move's sources; year marks come from the sort keys; moves are numbered 1 to N in the
order of their sort keys and moves sharing a date in the order of their pages; the marker's note names the moves below it that
are placed by a report date; no two drawn activities are a kept-apart pair (the extract's column and
activities/pairs_kept_apart_or_merged.tsv); every plain-fit Ukraine activity not drawn has a reason the foot states, and the
reason holds; the negatives the figure states hold on the pages. The claim table: each line's claim is the element's text, and its
quotation, date, grade, count, amount or move stands where the line says. Left out: the lane's planted false sentences, its
editorial rules (required and forbidden wordings, persons, accent, layout) and the position of the invasion marker on the page
(a matter of layout, checked by the lane against its rendered page).
Licence of this script: MIT (LICENSE.md of the repository).
"""
import argparse, csv, re, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent          # figures/ukraine_timeline
NAME = 'ukraine_timeline'
VERSION = '2026-12-07c'
EXTRACT_REL = 'figures/sources/ukraine_2026-12-07c.tsv'
PAIRS_REL = 'activities/pairs_kept_apart_or_merged.tsv'       # the kept-apart pairs of version 2026-12-07c
QCH = '"\'‘’“”`´'
ORGS = ['Chemonics International', 'Internews', 'Office of Transition Initiatives', 'OTI', 'USAID/Ukraine', 'Facebook', 'YouTube',
        'Google', 'Institute of Mass Information', 'Center for Analytics and Investigations', 'Bez Brekhni', 'Office of Security',
        'Sputnik', 'Center for Strategic Communications and Information Security', 'Office of the President', 'Meta', 'Twitter',
        'State Department', 'Detector Media', 'Zinc Network', 'NORC', 'Ukraine Mission', 'StopFake', 'VoxCheck', 'Texty']
SCOPE_WORDS = {'this activity': ("(the program's own budget)", "(the activity's own)"),
               'part': ('(part of the activity)',),
               'larger program or award': ('(the budget of a larger program or award it sits in)',)}
REPORT_LEADS = ('Reported in', 'Listed in', 'Proposed in')
REASON_WORDS = {'kept_apart': 'the second of each pair the catalogue keeps apart',
                'country_list': 'items that name Ukraine only in a list of countries',
                'room_partner': 'for room, the memo\'s line on thirty years of media support and other partners on the list of moves 11 and 12',
                'room_thirty_years': 'for room, the memo\'s line on thirty years of media support'}
OUTSIDE = ('owner',)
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
        self.AMOUNTS = tsv(self.V / 'cuts' / 'amounts.tsv')
        self.ACTS = {r['activity_id']: r for r in tsv(self.V / 'catalogue_activities.tsv')}
        self.PAIRS = tsv(self.A / PAIRS_REL)
        self.self_dates = []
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
            if rest.startswith('count_doc='):
                _, d, n = rest.split('=')
                nums[int(n)] = len({r['activity_id'] for r in self.EX if r['document'] == d})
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
                got, txt = len(self.ACTS), []
            else:
                raise SystemExit(f'unknown table {f}')
            if want is not None:
                nums[int(want)] = got
            return txt, nums, False
        if kind == 'umbrella':
            what, _, n = rest.partition('=')
            um = [a for a in self.ACTS.values() if a['umbrella_of'].strip()]
            if what == 'count':
                nums[int(n)] = len(um)
            elif what == 'parts':
                nums[int(n)] = sum(len(a['umbrella_of'].split()) for a in um)
            return [], nums, False
        if kind == 'amount':
            lines = [a for a in self.AMOUNTS if a['row'] == rest]
            return [norm(' '.join(' '.join(a.values()) for a in lines))], nums, False
        if kind == 'self' and rest == 'dates':
            return [norm(t) for t in self.self_dates], nums, False
        if kind == 'catalogue':
            return [norm(self.text_of(self.V / rest))], nums, False
        raise SystemExit(f'unknown source kind {spec}')


def element_problems(R, els, rec):
    """Returns (problems, per-kind counts {kind: [elements, checked, own wording, outside only]})."""
    P, kinds = [], {}
    by = {r['id']: r for r in rec if r['shown'] == 'yes'}
    text_of = {e['record_id']: e['text'] for e in els}
    R.self_dates = [text_of.get(r['id'], r['text']) for r in rec if r['kind'] == 'date' and r['shown'] == 'yes']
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
            _, y, key = eid.split('.')
            src = 'mk.date' if key == 'mk' else key + '.num'
            if text != y or by.get(src, {}).get('sort', '')[:4] != y:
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
                if n in ('14', '22', '24') and re.search(rf'February {n}, 2022', text):
                    continue                                          # the day of a memo's date, not a count
                if int(n) not in nums:
                    P.append(f'{eid}: NUMBER {n} in the text has no table source')
        if '$' in text:                                               # every amount is a line of amounts.tsv, with its scope said
            amt = [x for x in specs if x.startswith('amount:')]
            if not amt:
                P.append(f'{eid}: AMOUNT WITHOUT AN amounts.tsv LINE')
            for x in amt:
                lines = [a for a in R.AMOUNTS if a['row'] == x.split(':', 1)[1]]
                if not lines:
                    P.append(f'{eid}: {x} is not a line of amounts.tsv')
                    continue
                a_ = lines[0]
                if norm(a_['amount_as_printed']) not in norm(text):
                    P.append(f'{eid}: AMOUNT NOT AS PRINTED in amounts.tsv ({a_["amount_as_printed"]})')
                if a_['activity_id'] != r['activity_id']:
                    P.append(f'{eid}: amount line belongs to {a_["activity_id"]}, not {r["activity_id"]}')
                if not any(w in text for w in SCOPE_WORDS.get(a_['scope'], ('@@',))):
                    P.append(f'{eid}: AMOUNT SCOPE NOT SAID AS THE TABLE GIVES IT ({a_["scope"]})')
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


def date_ok(d, texts):
    """A date string on the figure stands in its sources: exactly, in capitals, or as its parts (abbreviated month allowed)."""
    blob = ' '.join(texts)
    if found(d, texts) or found(d.upper(), texts):
        return True
    m = re.fullmatch(MON + r' (\d{1,2}), (\d{4})', d)
    if m:
        mon, day, yr = d.split()[0], m.group(1), m.group(2)
        return any(found(f, texts) for f in (f'{mon} {day}, {yr}', f'{day} {mon} {yr}', f'{mon[:3]} {day}, {yr}', f'{mon} {day},{yr}'))
    if re.fullmatch(MON + r' (\d{4})', d) or re.fullmatch(r'(\d{1,2})/(\d{4})', d):
        return False
    if re.fullmatch(r'(19|20)\d\d', d):
        return d in blob
    return False


def figure_problems(R, els, rec):
    """The figure-wide rules; returns {rule: [problems]}."""
    out = {}
    shown = [r for r in rec if r['shown'] == 'yes']
    text_of = {e['record_id']: e['text'] for e in els}
    T = lambda r: text_of.get(r['id'], r['text'])                     # the element's text where drawn
    by = {r['id']: r for r in shown}
    moves = sorted([r for r in shown if r['kind'] == 'num'], key=lambda r: int(T(r)))
    D = lambda r: by[r['id'].replace('.num', '.date')]
    p = out.setdefault('moves numbered 1 to N in the order of their sort keys; moves sharing a date in the order of their pages', [])
    keys = [r['sort'] for r in moves]
    if keys != sorted(keys) or len(set(keys)) != len(keys):
        p.append('NUMBERING DOES NOT FOLLOW THE SORT KEYS')
    if [int(T(r)) for r in moves] != list(range(1, len(moves) + 1)):
        p.append('MOVES NOT NUMBERED 1..N')
    groups = {}
    for r in moves:
        if re.search(r'-[ab]$', r['sort']):
            groups.setdefault(r['sort'][:-2], []).append(r)
    for g, rs in groups.items():
        offs = []
        for r in rs:
            q = by[r['id'].replace('.num', '.q1')]
            spec = [x for x in q['sources'].split(';') if x.startswith('doc:')][0]
            _, doc, pg = spec.split(':')
            P_ = R.pages(doc)
            t = norm(P_[int(pg)].get('text', '') or P_[int(pg)].get('ocr', ''))
            span = quoted_spans(T(q))[0]
            offs.append((int(pg), t.find(norm(span)[:50])))
        if any(o[1] < 0 for o in offs) or offs != sorted(offs):
            p.append(f"MOVES SHARING A DATE NOT IN THE DOCUMENT'S ORDER: {[r['id'] for r in rs]} {offs}")
    p = out.setdefault('every date printed in a date line stands in its sources', [])
    for r in shown:
        if r['kind'] != 'date':
            continue
        texts = [t for x in r['sources'].split(';') if x for t in R.source(x)[0]]
        for m in re.finditer(MON + r' \d{1,2}, \d{4}|' + MON + r' \d{4}|\b\d{1,2}/\d{4}\b|\b(?:19|20)\d\d\b', T(r)):
            if not date_ok(m.group(0), texts):
                p.append(f'{r["id"]}: DATE NOT IN ITS SOURCE: {m.group(0)}')
    p = out.setdefault('a report date is worded as one, a date of the act is not; a year-only date is worded as one and comes '
                       'after the dated moves of its year; no move on the attached memo takes the cover memo\'s date', [])
    for r in moves:
        d = D(r)
        is_rep = T(d).startswith(REPORT_LEADS)
        if d['note'] == 'report' and not is_rep:
            p.append(f'REPORT DATE NOT WORDED AS ONE: {d["id"]}')
        if d['note'] in ('act', 'program') and is_rep:
            p.append(f'ACT DATE WORDED AS A REPORT DATE: {d["id"]}')
        if r['sort'].endswith('-13'):
            if not re.match(r'\d{4}, ', T(d)) or re.search(MON, T(d)):
                p.append(f'YEAR-ONLY DATE NOT WORDED AS ONE: {d["id"]}')
            if [x for x in moves if x['sort'][:4] == r['sort'][:4] and x['sort'] > r['sort']]:
                p.append(f'YEAR-ONLY DATE NOT AFTER THE DATED MOVES OF ITS YEAR: {d["id"]}')
        mv = r['id'].split('.')[0]
        pages = {int(x.split(':')[2]) for y in shown if y['id'].startswith(mv + '.') and y['kind'] in ('quote', 'num')
                 for x in y['sources'].split(';') if x.startswith('doc:publication-003:')}
        att = [q for q in pages if 17 <= q <= 36]
        if att and ('February 22' in T(d) or any(x in ('doc:publication-003:1', 'doc:publication-003:2') for x in d['sources'].split(';'))):
            p.append(f'DATE FROM THE COVER MEMO for a passage on the attached memo (pp. {sorted(att)}): {d["id"]}')
    p = out.setdefault("the marker's note names the moves below it that are placed by a report date", [])
    mk, mkn = by.get('mk.date'), by.get('mk.note')
    if mk and mkn:
        below = sorted(int(T(r)) for r in moves if r['sort'] > mk['sort'] and D(r)['note'] == 'report')
        said = sorted(int(n) for n in re.findall(r'\b(\d{1,2})\b', T(mkn).split(':', 1)[1].split('are placed')[0]))
        if said != below:
            p.append(f'MARKER NOTE NAMES THE WRONG MOVES: says {said}, report-dated moves below the marker are {below}')
    p = out.setdefault("an organisation named outside quotation marks stands in the move's sources", [])
    for r in shown:
        if r['kind'] not in ('label', 'own') or not r['activity_id']:
            continue
        mv = r['id'].split('.')[0]
        texts = [t for x in shown if x['id'].startswith(mv + '.') for y in x['sources'].split(';') if y for t in R.source(y)[0]]
        texts += R.source('extract:' + r['activity_id'])[0]
        bare = re.sub(r'"[^"]*"', ' ', T(r))
        for o in ORGS:
            if re.search(r'\b' + re.escape(o) + r'\b', bare) and not found(o.lower(), [t.lower() for t in texts]):   # a heading may print it in capitals
                p.append(f'{r["id"]}: WRONG ACTOR: names "{o}", which its sources do not')
    p = out.setdefault('no two drawn activities are a kept-apart pair; no drawn activity is a program or a part', [])
    drawn = {r['activity_id'] for r in shown if r['activity_id']}
    for m in R.PAIRS:
        if m['decision'] == 'keep' and m['id_1'] in drawn and m['id_2'] in drawn:
            p.append(f'KEPT-APART PAIR DRAWN: {m["id_1"]} with {m["id_2"]}')
    for e in R.EX:
        if e['activity_id'] in drawn:
            for k in e['kept_apart_from'].split():
                if k in drawn:
                    p.append(f'KEPT-APART (extract column) DRAWN: {e["activity_id"]} with {k}')
    for a in drawn:
        x = R.ACTS.get(a, {})
        if x.get('umbrella_of', '').strip() or x.get('part_of', '').strip():
            p.append(f'PROGRAM OR PART DRAWN: {a}')
    p = out.setdefault('every plain-fit Ukraine activity not drawn has a reason the foot states, and the reason holds', [])
    plain = {e['activity_id'] for e in R.EX if '(plain)' in e['tests_grade_fit']}
    reasons = {r['activity_id']: r['note'] for r in rec if r['kind'] == 'reason'}
    foot = ' '.join(T(r) for r in shown if r['element'] == 'foot')
    for a in sorted(plain - drawn):
        why = reasons.get(a)
        if not why:
            p.append(f'PLAIN-FIT ACTIVITY NOT DRAWN WITHOUT A STATED REASON: {a}')
            continue
        if REASON_WORDS.get(why, '@@') not in foot:
            p.append(f'REASON NOT STATED IN THE FOOT: {a} ({why})')
        ex = [e for e in R.EX if e['activity_id'] == a]
        if why == 'kept_apart':
            partners = set(ex[0]['kept_apart_from'].split()) | {m['id_1'] if m['id_2'] == a else m['id_2'] for m in R.PAIRS
                                                               if m['decision'] == 'keep' and a in (m['id_1'], m['id_2'])}
            if not partners & drawn:
                p.append(f'REASON DOES NOT HOLD: {a} is kept apart from no drawn activity')
        elif why == 'country_list':
            if len([c for c in R.ACTS[a]['countries'].split(';') if c.strip()]) < 3:
                p.append(f'REASON DOES NOT HOLD: {a} names fewer than three places')
        elif why == 'room_partner':
            m11 = {r['activity_id'] for r in moves if T(r) in ('11', '12')}
            if {e['document'] for e in ex} != {'publication-245'} or not all(
                    {e['document'] for e in R.EX if e['activity_id'] == x} == {'publication-245'} for x in m11):
                p.append(f'REASON DOES NOT HOLD: {a} is not a partner on the list of moves 11 and 12')
        elif why == 'room_thirty_years':
            if not any(e['document'] == 'publication-003' and e['page'] == '17' and '30 years' in e['period_as_printed'] for e in ex):
                p.append(f"REASON DOES NOT HOLD: {a} is not the memo's line on thirty years (p. 17)")
        else:
            p.append(f'UNKNOWN REASON for {a}: {why}')
    for a in reasons:
        if a in drawn:
            p.append(f'A REASON FOR NOT DRAWING AN ACTIVITY THAT IS DRAWN: {a}')
    p = out.setdefault('the negatives the figure states hold on the pages', [])
    PAT = re.compile(MON + r'\s+\d{1,2},?\s+(?:19|20)\d\d|' + MON + r'\s+(?:19|20)\d\d|Date:|\d{1,2}/\d{1,2}/\d{2,4}')
    if not (PAT.search('Date: February 22, 2022') and PAT.search('Wednesday, July 27, 2022')):
        p.append('the date pattern of the negatives does not match its controls')
    P241 = R.pages('publication-241')
    own = [m.group(0) for t in P241[1].values() for m in PAT.finditer(t)] + \
          [m.group(0) for L in P241.values() for t in L.values() for m in re.finditer(r'Date:|Drafted|Cleared', t)]
    if own:
        p.append(f'u1.date says the talking points print no date of their own, but publication-241 prints {own[:3]}')
    memo = norm(' '.join(R.pages('publication-003')[24].values()))
    if 'in Ukraine and Moldova,' not in memo:
        p.append('the troll-hunting sentence is not on publication-003 p. 24')
    else:
        sent = memo.split('in Ukraine and Moldova,')[1].split('these accounts.')[0]
        if re.findall(r'\b[A-Z][a-z]+(?: [A-Z][a-z]+)+\b', sent) or re.search(r'\d+ (?:of them )?in Ukraine|in Ukraine,? \d+', sent) \
                or re.search(r'(19|20)\d\d', sent) or 'Facebook' not in sent:
            p.append('the memo\'s troll-hunting sentence (p. 24) names an organisation, splits the accounts by country or carries a year')
    b = norm(' '.join(R.pages('batch-2-066')[18].values()))
    dd = b.split('USAID helped the GOU launch')[1].split('reintegration process')[0] if 'USAID helped the GOU launch' in b else None
    if dd is None or re.search(r'(19|20)\d\d|' + MON, dd) or not re.search(MON, b.split('The campaign launched')[1][:40]):
        p.append('the briefer p. 18 sentences on DIM/DOM give a date (or the sentence or its control was not found)')
    return out


def stands_ok(R, date_stands):
    """Each item '<source> prints <words>' of a date_stands cell: the words stand in that source. Returns (problems, n checked)."""
    P, n = [], 0
    for st in [x for x in re.split(r'; (?=(?:doc|extract|catalogue|table):\S+ prints )', date_stands) if x]:
        m = re.match(r'(\S+) prints (.*)$', st)
        if not m:
            P.append(f'cannot read date_stands item {st[:60]!r}')
            continue
        texts, _, outside = R.source(m.group(1))
        if outside:
            continue
        n += 1
        if not found(m.group(2), texts):
            P.append(f'DATE WORDS NOT IN {m.group(1)}: {m.group(2)[:60]}')
    return P, n


def claim_problems(R, els, rec, claims):
    """Returns (problems, {line_kind: [lines, checked, outside]})."""
    P, kinds = [], {}
    by_el = {e['element']: e for e in els}
    by_rec = {r['id']: r for r in rec}
    EXA = {}
    for e in R.EX:
        EXA.setdefault(e['activity_id'], []).append(e)
    for i, c in enumerate(claims, 2):
        lk = c['line_kind']
        k = kinds.setdefault(lk, [0, 0, 0])
        k[0] += 1
        where = f'claims.tsv line {i} ({c["element"]})'
        e = by_el.get(c['element'])
        if e is None:
            P.append(f'{where}: names an element that is not in elements.tsv')
            continue
        bad = []
        if norm(c['claim']) != norm(e['text']):
            bad.append("CLAIM IS NOT THE ELEMENT'S TEXT")
        v = c['value_or_quotation']
        act = c['activity_id']
        ex = EXA.get(act, [])
        docs, pgs = c['document'].split(), c['page'].split()
        for d, f in zip(docs, c['document_file'].split()):
            if f != f'text/{d}.txt' or not (R.D / f).is_file():
                bad.append(f'DOCUMENT FILE {f} is not the data repository\'s text of {d}')
        if act and not ex:
            bad.append(f'activity {act} is not in the extract')
        if act and ex and c['test'] and f"{c['test']} {c['grade']} ({c['fit']})" not in ex[0]['tests_grade_fit']:
            bad.append(f"{act} is not '{c['test']} {c['grade']} ({c['fit']})' in the extract")
        if act and c['kept_apart_partner']:
            partners = set(ex[0]['kept_apart_from'].split()) if ex else set()
            partners |= {m['id_1'] if m['id_2'] == act else m['id_2'] for m in R.PAIRS if act in (m['id_1'], m['id_2'])}
            for x in c['kept_apart_partner'].split():
                if x not in partners:
                    bad.append(f'{x} is not kept apart from {act} in the extract or the pairs table')
        page_texts = [t for d, g in zip(docs, pgs) for t in R.page_texts(d, g)] if len(docs) == len(pgs) else []
        if len(docs) != len(pgs) and lk != 'move':                   # a move line lists its documents and, apart, all their pages
            bad.append('documents and pages do not pair')
        if lk == 'move':
            if not v.startswith(f'move {c["claim"]}: '):
                bad.append(f'MOVE LINE DOES NOT NAME MOVE {c["claim"]}')
            rows = {x['row']: x for x in ex}
            for rw in c['row'].split():
                if rw not in rows:
                    bad.append(f'row {rw} is not a row of {act}')
            for d in docs:
                if not any(x['document'] == d for x in ex):
                    bad.append(f'{d} is not a document of {act}')
            for g in pgs:
                if not any(R.pages(d).get(int(g)) for d in docs):
                    bad.append(f'no document of the line has a page {g}')
            if not {x['page'] for x in ex if x['row'] in c['row'].split()} <= set(pgs):
                bad.append('the pages of the rows named are not all listed')
            sp, _ = stands_ok(R, c['date_stands'])
            bad += sp
        elif lk.startswith('figure text'):
            if v != c['claim'] or norm(v) != norm(e['text']):
                bad.append('FIGURE TEXT LINE IS NOT THE ELEMENT\'S TEXT')
        elif lk.startswith("count from the owner's table"):
            nums = R.source(c['note'])[1] if c['note'] else {}
            if int(v) not in nums or nums[int(v)] != int(v) or not re.search(r'\b' + v + r'\b', e['text']):
                bad.append(f'COUNT {v} is not the count of {c["note"]} printed in the element ({nums})')
        elif lk.startswith('context quotation') or lk == 'catalogue row quotation':
            if not found(v, page_texts):
                bad.append(f'QUOTATION NOT ON {c["document"]} p. {c["page"]}: {v[:60]}')
            if not found(v, [norm(e['text'])]):
                bad.append('QUOTATION NOT IN THE ELEMENT')
            if lk == 'catalogue row quotation':
                rows = {x['row']: x for x in ex}
                if not c['row'].split() or any(rw not in rows for rw in c['row'].split()):
                    bad.append(f'ROW {c["row"]} is not a row of {act} in the extract')
                elif not any(found(v, [norm(rows[rw]['quotation'])]) for rw in c['row'].split()):
                    bad.append(f"QUOTATION not in the extract's quotation of row {c['row']}")
            elif lk.endswith("another page of this activity's document"):
                if not set(docs) <= {x['document'] for x in ex}:
                    bad.append(f'{c["document"]} is not a document of {act}')
            elif lk.endswith('on the page of a row of this activity'):
                if not any(x['document'] == docs[0] and x['page'] == pgs[0] for x in ex):
                    bad.append(f'{c["document"]} p. {c["page"]} is not the page of a row of {act}')
            if c['date_stands']:
                sp, _ = stands_ok(R, c['date_stands'])
                bad += sp
        elif lk.startswith('date as printed'):
            if not found(v, page_texts):
                bad.append(f'DATE "{v[:60]}" NOT ON {c["document"]} p. {c["page"]}')
            sp, n = stands_ok(R, c['date_stands'])
            bad += sp
            if not n:
                bad.append('date_stands names no source in the repositories')
            if 'context marker' in lk and (c['date_on_figure'] not in v or c['date_on_figure'] != e['text']):
                bad.append('THE MARKER DATE IS NOT THE DATE THE QUOTATION PRINTS')
        elif lk.startswith('organisation or program named'):
            r = by_rec.get(e['record_id'], {})
            mv = e['record_id'].split('.')[0]
            specs = [s for x in rec if x['id'].startswith(mv + '.') for s in x['sources'].split(';') if s]
            if act:
                specs.append('extract:' + act)
            texts = [t.lower() for s in specs for t in R.source(s)[0]] + [t.lower() for t in page_texts]
            if not found(v.lower(), texts) or v.lower() not in e['text'].lower():
                bad.append(f'ORGANISATION "{v}" not in the element or not in its sources')
        elif lk.startswith('grade word'):
            if not ex or f"{c['test']} {c['grade']} ({c['fit']})" not in ex[0]['tests_grade_fit'] or v != c['grade'].upper() \
                    or v != e['text']:
                bad.append(f"GRADE WORD {v} is not the extract's grade of {act} under {c['test']}")
        elif lk.startswith('amount as printed'):
            lines = [a for a in R.AMOUNTS if a['row'] == c['row']]
            if not lines:
                bad.append(f'row {c["row"]} has no line in amounts.tsv')
            else:
                a_ = lines[0]
                if norm(a_['amount_as_printed']) != norm(v) or a_['activity_id'] != act or a_['page'] != c['page'] \
                        or norm(a_['document_title']) != norm(c['document_title']):
                    bad.append(f'AMOUNT LINE DIFFERS FROM amounts.tsv ({a_["amount_as_printed"]}, {a_["activity_id"]}, p. {a_["page"]})')
                if not any(w in e['text'] for w in SCOPE_WORDS.get(a_['scope'], ('@@',))):
                    bad.append(f'AMOUNT SCOPE NOT SAID AS THE TABLE GIVES IT ({a_["scope"]})')
            if not found(v, page_texts) or not found(v, [norm(e['text'])]):
                bad.append(f'AMOUNT "{v}" not on {c["document"]} p. {c["page"]} or not in the element')
        elif lk.startswith('undated item'):
            if not found(v, [norm(e['text'])]):
                bad.append('the undated line is not the element')
            sp, n = stands_ok(R, c['date_stands'])
            bad += sp
            P241 = R.pages(docs[0])
            PAT = re.compile(MON + r'\s+\d{1,2},?\s+(?:19|20)\d\d|' + MON + r'\s+(?:19|20)\d\d|Date:|\d{1,2}/\d{1,2}/\d{2,4}')
            own = [m.group(0) for L in P241.values() for t in L.values() for m in re.finditer(r'Date:|Drafted|Cleared', t)] + \
                  [m.group(0) for t in P241.get(1, {}).values() for m in PAT.finditer(t)]
            if own:
                bad.append(f'{docs[0]} prints a date of its own: {own[:3]}')
        elif lk.startswith("the figure's own date wording"):
            if v not in REPORT_LEADS or f'"{v}"' not in e['text']:
                bad.append(f'"{v}" is not one of the figure\'s date wordings quoted in the foot')
            if not any(t.startswith(v) for t in R.self_dates):
                bad.append(f'no date line of the figure begins "{v}"')
        else:
            bad.append(f'unknown kind of claim line {lk!r}')
        P += [f'{where}: {b}' for b in bad]
        k[1] += not bad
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
    ap = argparse.ArgumentParser(description='Check every element of the Ukraine timeline against its source in the two repositories.')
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
        plants = [('h.sub1', '23 paid for', '24 paid for', r'^h\.sub1: (COUNT 23 not in the text|NUMBER 24 in the text has no table source)'),
                  ('m01.q1', 'broadcasters', 'journalists', r'^m01\.q1: QUOTATION NOT FOUND')]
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
          f'own wording (a ruling on wording); {out} resting on a source outside both repositories (not checked here)')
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
