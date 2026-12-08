#!/usr/bin/env python3
"""check_figure.py: check every element of the two main figures (all activities; plain fits only) of each frozen version
against the two repositories.

Run (from anywhere):  python3 -I figure/check_figure.py [--version all|2026-12-07a|2026-12-07c] [--data <data repository>] [--control]
Options: --analysis <root of the analysis repository> (default: found from this script's place); --data <root of the data
repository> (default: usaid-files-data beside the analysis root).
The published figures: version 2026-12-07c in figure/ (the same bytes as versions/2026-12-07c/), version 2026-12-07a in
versions/2026-12-07a/. For each picture this re-reads figure_elements[_plain_fit].tsv, figure_table[_plain_fit].tsv and
figure_rows[_plain_fit].tsv and checks, inside the two repositories only (the rules are the build's own guards and the questions the
final check's figure readers were given: every number recounted from the tables, every quoted word found again):
  title, subtitle, bar totals, cells  recounted from versions/<V>/catalogue_activities.tsv (grade and fit under each test; the
                                      plain variant counts a test only where the fit is plain); the number of files from the data
                                      repository's documents.tsv
  bar labels                          the test's name as TESTS.md gives it
  examples                            every quoted fragment and dollar amount stands in a row of the activity that figure_rows.tsv
                                      names (data repository rows.tsv: quote, quote2, amount) and on that row's page in the data
                                      repository's text/<document>.txt; the activity carries the test (and, plain variant, a plain fit)
  legend, poll title, sources         fixed wording (no number); the legend's four grade words are checked; sources: the batches
                                      of documents.tsv
  grade note                          each grade's definition, word for word, as versions/<V>/CATALOGUE.md gives it
  poll purposes and values            baseline/polls.tsv rows P051-P063 (item; "Should NN%" in value)
  poll question                       question_exact, source and field_dates of P051
  poll note                           13 = the poll rows drawn; 19 = poll reports saved for the figure (rows of ask 1 or 3, by
                                      page_file: figure/build/inputs/polls_page_file.tsv); its four nearest questions (P032, P105,
                                      P062, P040) read as the note says
  footer                              every number recounted: activities with a printed amount, quoted passages (the column rows),
                                      the count if every doubtful pair is one (merge decisions: activities/pairs_kept_apart_or_merged.tsv
                                      for c, figure/build/inputs/merge_decisions_2026-12-07a.tsv for a), programs and parts (c), the
                                      fit counts
  figure_table, figure_rows           every line recounted; every activity id of a bar segment carries that test at that grade (and
                                      fit), every row uid is a row of those activities with that test at that grade
Prints one line per element kind for each picture and a last line "CHECK PASS n elements" or "CHECK FAIL" with the failures.
--control: a copy of version c's all-activities elements with one number (the first cell) raised by 1 and one word of an example's
quotation changed: both must be reported; last line "CONTROL PASS 2 of 2 changes reported" (or CONTROL FAIL).
"""
import argparse, collections, copy, csv, os, re, sys, unicodedata

HERE = os.path.dirname(os.path.abspath(__file__))
csv.field_size_limit(10 ** 9)
GRADES = ['A_funded', 'B_done', 'C_proposed', 'D_discussed']
GRADE_WORDS = {'A_funded': 'Paid for', 'B_done': 'Done', 'C_proposed': 'Proposed', 'D_discussed': 'Discussed'}
CODE = {'paid for': 'A_funded', 'done': 'B_done', 'proposed': 'C_proposed', 'discussed': 'D_discussed'}
TESTS = ['T1', 'T2', 'T3', 'T4', 'T5', 'T6']
POLL_ROWS = [f'P{n:03d}' for n in range(51, 64)]
NOTE_ROWS = {'P032': r'a free press', 'P105': r'Voice of America', 'P062': r'Democracy promotion', 'P040': r'promoting democracy'}
NUM = re.compile(r'\d{1,3}(?:,\d{3})+|\d+')
WHERE = {'2026-12-07a': 'versions/2026-12-07a', '2026-12-07c': 'figure'}


def tsv(p):
    with open(p, newline='', encoding='utf-8') as f:
        return list(csv.DictReader(f, delimiter='\t'))


def grade_note_problems(text, catalogue_md):
    """The grade note's definition of each grade, word for word, against CATALOGUE.md's line 'Grades say how firmly ...' (the
    catalogue's "or it presents" reads "or presents" on the figures). Returns a list of problems."""
    line = next((l for l in open(catalogue_md, encoding='utf-8') if l.startswith('Grades say how firmly')), '')
    words = lambda s: re.sub(r"[^a-z0-9' ]", ' ', s.lower().replace('\u2019', "'")).split()
    cat = {g: words(d.replace('or it presents', 'or presents')) for g, d in re.findall(r'\*\*([a-z ]+)\*\* \(([^)]*)\)', line)}
    parts = re.split(r'\b(Paid for|Done|Proposed|Discussed): ', text)
    note = {parts[i].lower(): words(parts[i + 1]) for i in range(1, len(parts) - 1, 2)}
    if sorted(note) != sorted(cat) or len(cat) != 4:
        return [f'grade note defines {sorted(note)} but CATALOGUE.md defines {sorted(cat)}']
    return [f'grade note: the definition of "{g}" differs from CATALOGUE.md' for g in cat if note[g] != cat[g]]


def find_analysis():
    d = HERE
    while True:
        if os.path.isdir(os.path.join(d, 'versions')) and os.path.exists(os.path.join(d, 'row_tests.tsv')):
            return d
        up = os.path.dirname(d)
        if up == d:
            return None
        d = up


def flat(t):
    t = unicodedata.normalize('NFKC', t).replace('’', "'").replace('‘', "'").replace('“', '"').replace('”', '"')
    return re.sub(r'\s+', ' ', re.sub(r'-\s+', '', t)).lower()


def page_text(D, doc, page):
    t = open(os.path.join(D, 'text', doc + '.txt'), encoding='utf-8', errors='replace').read()
    parts = re.split(r'^===== page (\d+)[^\n]*=====\s*$', t, flags=re.M)
    return '\n'.join(parts[i + 1] for i in range(1, len(parts) - 1, 2) if int(parts[i]) == int(page))


class Facts:
    """Everything a picture's numbers should be, recounted from the repositories' tables."""
    def __init__(self, A, D, version, plain):
        V = f'{A}/versions/{version}'
        self.cat = {x['activity_id']: x for x in tsv(V + '/catalogue_activities.tsv')}
        self.crow = tsv(V + '/catalogue_rows.tsv')
        self.tests_md = open(A + '/TESTS.md', encoding='utf-8').read()
        names = dict(re.findall(r'^- `(T\d)` (.+)$', self.tests_md, flags=re.M))
        self.test_name = names
        fit = lambda i, t: self.cat[i][t + '_fit']   # noqa: E731
        has = {i: {t for t in TESTS if x[t + '_grade']} for i, x in self.cat.items()}
        self.n_all = sum(1 for i in has if has[i])
        self.n_plain = sum(1 for i in has if any(fit(i, t) == 'plain' for t in has[i]))
        self.n_both = sum(1 for i in has if has[i] and all(fit(i, t) == 'strained' for t in has[i]))
        self.tests = {i: {t for t in has[i] if not plain or fit(i, t) == 'plain'} for i in has}
        self.with_test = [i for i in self.tests if self.tests[i]]
        self.counts = {t: collections.Counter(CODE[self.cat[i][t + '_grade']] for i in self.with_test if t in self.tests[i]) for t in TESTS}
        docs = tsv(D + '/documents.tsv')
        self.docs = len(docs)
        self.batches = sorted({int(r['batch']) for r in docs})
        readme = open(D + '/README.md', encoding='utf-8').read()
        m1 = re.search(r'batch 1 \(\d+ files; first captured by the Internet\s+Archive on (\d{4})-(\d\d)-(\d\d)\)', readme)
        m2 = re.search(r'batch 2 \(\d+ files; first captured on (\d{4})-(\d\d)-(\d\d)\)', readme)
        self.batch_dates = (tuple(int(x) for x in m1.groups()), tuple(int(x) for x in m2.groups())) if m1 and m2 else None
        self.n_amount = sum(1 for i in self.with_test if self.cat[i]['amounts_printed'])
        self.rows_n = sum(int(self.cat[i]['rows']) for i in self.with_test)
        pairs = tsv(A + '/activities/pairs_kept_apart_or_merged.tsv') if version == '2026-12-07c' else tsv(HERE + '/build/inputs/merge_decisions_2026-12-07a.tsv')
        parent = {i: i for i in self.with_test}

        def find(i):
            parent.setdefault(i, i)
            while parent[i] != i:
                parent[i] = parent[parent[i]]
                i = parent[i]
            return i
        for r in pairs:
            if r['decision'] in ('keep', 'merge'):
                parent[find(r['id_1'])] = find(r['id_2'])
        self.low = len({find(i) for i in self.with_test})
        ws = set(self.with_test)
        progs = {i: {p for p in (self.cat[i].get('umbrella_of') or '').split() if p in ws and p != i} for i in self.with_test}
        self.n_prog = sum(1 for i, ps in progs.items() if ps)
        self.n_parts = len({p for ps in progs.values() for p in ps})
        self.rows_of = collections.defaultdict(list)
        for r in self.crow:
            self.rows_of[r['activity_id']].append(r)
        polls = {r['row_id']: r for r in tsv(A + '/baseline/polls.tsv')}
        pf = {r['row_id']: r['page_file'] for r in tsv(HERE + '/build/inputs/polls_page_file.tsv')}
        self.polls = polls
        self.poll = {polls[p]['item']: int(re.search(r'Should (\d+)%', polls[p]['value']).group(1)) for p in POLL_ROWS}
        self.n_reports = len({pf[k] for k, r in polls.items() if r['ask'] in ('1', '3')})
        self.drows = None
        self.D = D


def check_picture(A, D, version, plain, els=None):
    """Return (problems, per-kind counts, number of elements)."""
    sfx = '_plain_fit' if plain else ''
    W = f'{A}/{WHERE[version]}'
    F = Facts(A, D, version, plain)
    if els is None:
        els = tsv(f'{W}/figure_elements{sfx}.tsv')
    probs, fam = [], collections.OrderedDict()

    def kindf(k):
        for p in ('bar label', 'bar total', 'example', 'cell', 'poll value', 'footer number'):
            if k.startswith(p):
                return p
        return k

    def note(e, n_checked=0, bad=None):
        f = fam.setdefault(kindf(e['kind']), {'n': 0, 'numbers': 0, 'problems': 0})
        f['n'] += 1
        f['numbers'] += n_checked
        if bad:
            f['problems'] += len(bad)
            probs.extend(f'{version}{sfx} {e["element"]} {e["kind"]}: {b}' for b in bad)

    def want_nums(e, want):
        got = [int(x.replace(',', '')) for x in NUM.findall(e['text'])]
        bad = [] if got == want else [f'numbers {got} but the tables give {want}']
        note(e, len(want), bad)

    if F.drows is None:
        F.drows = {r['uid']: r for r in tsv(D + '/rows.tsv')}
    frows = tsv(f'{W}/figure_rows{sfx}.tsv')
    ex_act = {r['test']: r['activity_ids'] for r in frows if r['element'] == 'example'}
    tot = {t: sum(F.counts[t].values()) for t in TESTS}
    for e in els:
        k, txt = e['kind'], e['text']
        if k == 'title':
            lead = 'The USAID Files document' if not plain else ('The USAID Files document at least' if version == '2026-12-07a' else 'The USAID Files plainly document')
            bad = [] if txt.startswith(lead + ' ') else [f'does not open with "{lead}"']
            got = [int(x) for x in NUM.findall(txt)]
            if got != [len(F.with_test)]:
                bad.append(f'numbers {got} but the tables give [{len(F.with_test)}]')
            note(e, 1, bad)
        elif k == 'subtitle':
            # "in late November and early December 2026": the dates the two batches were first captured (data repository README)
            bad = []
            if F.batch_dates is None or not (F.batch_dates[0][:2] == (2026, 11) and F.batch_dates[0][2] >= 20 and F.batch_dates[1][:2] == (2026, 12)
                                             and F.batch_dates[1][2] <= 10) or 'late November and early December 2026' not in txt:
                bad.append(f'"late November and early December 2026" does not agree with the first captures in the data README {F.batch_dates}')
            got = [int(x) for x in NUM.findall(txt)]
            if got != [F.docs, 2026, len(F.with_test)]:
                bad.append(f'numbers {got} but the tables give {[F.docs, 2026, len(F.with_test)]}')
            note(e, 3, bad)
        elif k.startswith('bar label '):
            t = k.split()[-1]
            note(e, 0, [] if txt == F.test_name.get(t) else [f'"{txt}" is not the name of {t} in TESTS.md'])
        elif k.startswith('bar total '):
            want_nums(e, [tot[k.split()[-1]]])
        elif k.startswith('example '):
            t = k.split()[-1]
            aid = ex_act.get(t)
            bad = []
            if not aid or aid not in F.cat:
                bad.append(f'figure_rows names no activity for this example ({aid})')
            else:
                if t not in F.tests[aid]:
                    bad.append(f'{aid} does not carry {t}' + (' as a plain fit' if plain else ''))
                members = [r['row'] for r in F.rows_of[aid]]
                frags = re.findall(r'"([^"]+)"', flat(txt)) + re.findall(r'\$[\d,.]*\d(?: million)?', flat(txt))
                for fr in frags:
                    hits = [u for u in members if fr in flat(F.drows[u]['quote'] + ' ' + (F.drows[u].get('quote2') or '') + ' ' + F.drows[u]['amount_printed'])]
                    if not hits:
                        bad.append(f'"{fr}" stands in no row of {aid}')
                        continue
                    on_page = any(fr in flat(page_text(D, F.drows[u]['doc_id'], F.drows[u]['page']) + ' ' +
                                             (page_text(D, F.drows[u]['doc_id'], F.drows[u]['quote2_page']) if F.drows[u].get('quote2_page') else ''))
                                  for u in hits)
                    if not on_page and not fr.startswith('$'):
                        bad.append(f'"{fr}" stands in a row of {aid} but not on its page in text/')
                note(e, len(frags), bad)
                continue
            note(e, 0, bad)
        elif k == 'legend':
            note(e, 0, [] if txt in GRADE_WORDS.values() else [f'"{txt}" is not a grade word'])
        elif k.startswith('cell '):
            parts = k.split(' ', 2)
            t, gw = parts[1], parts[2]
            g = {v: c for c, v in GRADE_WORDS.items()}[gw]
            want_nums(e, [F.counts[t][g]])
        elif k == 'poll purpose':
            note(e, 0, [] if txt in F.poll else [f'"{txt}" is not the item of a poll row P051-P063'])
        elif k.startswith('poll value: '):
            item = k[len('poll value: '):]
            want = F.poll.get(item)
            note(e, 1, [] if want is not None and txt == f'{want}%' else [f'{txt} but baseline/polls.tsv gives {want}%'])
        elif k == 'poll question':
            src = F.polls['P051']
            q = re.sub(r'^\d+\.\s*', '', src['question_exact'])
            bad = [] if (f'"{q}"' in txt and src['source'] in txt and src['field_dates'] in txt) else ['question, source or dates differ from baseline row P051']
            note(e, len(NUM.findall(src['field_dates'])), bad)
        elif k == 'poll note':
            bad = []
            for pid, must in NOTE_ROWS.items():
                if not re.search(must, F.polls[pid]['item'], re.I):
                    bad.append(f'baseline row {pid} does not read /{must}/')
            got = [int(x) for x in NUM.findall(txt)]
            if got != [len(POLL_ROWS), F.n_reports]:
                bad.append(f'numbers {got} but the tables give {[len(POLL_ROWS), F.n_reports]}')
            note(e, 2, bad)
        elif k == 'footer':
            n = len(F.with_test)
            want = [F.n_amount, n, F.rows_n, F.low]
            if version == '2026-12-07c':
                want += [F.n_prog, n, F.n_parts]
            want += ([F.n_plain, F.n_all, F.n_all - F.n_plain, F.n_both] if not plain else [F.n_all - F.n_plain, F.n_both])
            want_nums(e, want)
        elif k == 'footer number: programs described as a whole':
            want_nums(e, [F.n_prog])
        elif k == 'footer number: their named parts, also counted':
            want_nums(e, [F.n_parts])
        elif k == 'sources':
            got = [int(x) for x in NUM.findall(txt)]
            note(e, 2, [] if 'batches 1 and 2' in txt and got == F.batches else [f'batch numbers {got} but documents.tsv has batches {F.batches}'])
        elif k == 'grade note':
            note(e, 0, grade_note_problems(txt, f'{A}/versions/{version}/CATALOGUE.md'))
        elif k in ('legend title', 'poll title'):
            note(e, 0, [] if not NUM.findall(txt) else [f'a number in a fixed wording: {NUM.findall(txt)}'])
        else:
            note(e, 0, [f'element kind not known to this check'])
    # the tables beside the picture
    ft = tsv(f'{W}/figure_table{sfx}.tsv')
    bad = []
    name_of = {F.test_name[t]: t for t in TESTS}
    for r in ft:
        if r['panel'] == 'USAID Files':
            t = name_of.get(r['item'])
            if not t:
                bad.append(f'figure_table: item {r["item"]!r} is not a test name'); continue
            got = [int(r[GRADE_WORDS[g]]) for g in GRADES] + [int(r['total'])]
            want = [F.counts[t][g] for g in GRADES] + [tot[t]]
            if got != want:
                bad.append(f'figure_table {t}: {got} but the tables give {want}')
        else:
            if r['item'] not in F.poll or r['total'] != f'{F.poll[r["item"]]}%':
                bad.append(f'figure_table poll line {r["item"]!r}: {r["total"]}')
    fam['figure_table'] = {'n': len(ft), 'numbers': 0, 'problems': len(bad)}
    probs.extend(f'{version}{sfx} {b}' for b in bad)
    bad = []
    for r in frows:
        if r['element'] != 'bar segment':
            continue
        t, g = r['test'], r['grade']
        ids = r['activity_ids'].split()
        want = sorted(i for i in F.with_test if t in F.tests[i] and CODE[F.cat[i][t + '_grade']] == g)
        if sorted(ids) != want or int(r['count']) != len(want):
            bad.append(f'figure_rows {t} {g}: {len(ids)} ids (count {r["count"]}) but the tables give {len(want)}')
        wu = sorted(x['row'] for i in want for x in F.rows_of[i] if t in x['tests'].split() and CODE[x['grade']] == g)
        if sorted(r['row_uids'].split()) != wu:
            bad.append(f'figure_rows {t} {g}: the row uids differ from the rows of those activities at that test and grade')
    fam['figure_rows'] = {'n': len(frows), 'numbers': 0, 'problems': len(bad)}
    probs.extend(f'{version}{sfx} {b}' for b in bad)
    return probs, fam, len(els)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--analysis'); ap.add_argument('--data')
    ap.add_argument('--version', default='all', choices=['all', '2026-12-07a', '2026-12-07c'])
    ap.add_argument('--control', action='store_true')
    a = ap.parse_args()
    A = os.path.abspath(a.analysis) if a.analysis else find_analysis()
    if not A:
        sys.exit('analysis repository not found: give --analysis')
    D = os.path.abspath(a.data) if a.data else os.path.join(os.path.dirname(A), 'usaid-files-data')
    if not os.path.exists(os.path.join(D, 'rows.tsv')):
        sys.exit(f'data repository not found at {D}: give --data')
    if a.control:
        els = tsv(f'{A}/figure/figure_elements.tsv')
        e2 = copy.deepcopy(els)
        cell = next(e for e in e2 if e['kind'].startswith('cell '))
        cell['text'] = str(int(cell['text']) + 1)
        ex = next(e for e in e2 if e['kind'] == 'example T2')
        ex['text'] = ex['text'].replace('images', 'videos', 1)
        probs, _, _ = check_picture(A, D, '2026-12-07c', False, e2)
        g1 = any(f' {cell["element"]} ' in p for p in probs)
        g2 = any(f' {ex["element"]} ' in p for p in probs)
        print(f'control: {cell["element"]} {cell["kind"]} raised by 1 to {cell["text"]}: ' + ('reported' if g1 else 'NOT reported'))
        print(f'control: in {ex["element"]} {ex["kind"]} "images" changed to "videos": ' + ('reported' if g2 else 'NOT reported'))
        for p in probs:
            print('  reported: ' + p)
        print('CONTROL PASS 2 of 2 changes reported' if g1 and g2 else f'CONTROL FAIL {int(g1) + int(g2)} of 2 changes reported')
        sys.exit(0 if g1 and g2 else 1)
    vs = ['2026-12-07a', '2026-12-07c'] if a.version == 'all' else [a.version]
    allp, total = [], 0
    for v in vs:
        for plain in (False, True):
            probs, fam, n = check_picture(A, D, v, plain)
            total += n
            allp += probs
            print(f'== {WHERE[v]}/usaid_files_figure{"_plain_fit" if plain else ""}.png (version {v}): {n} elements')
            for f, x in fam.items():
                print((f'{f}: {x["n"]} lines, each recounted, ' if f.startswith('figure_') else f'{f}: {x["n"]} elements, {x["numbers"]} numbers checked, ')
                      + ('ok' if not x['problems'] else f'{x["problems"]} problems'))
    for p in allp:
        print('FAIL ' + p)
    print(f'CHECK PASS {total} elements' if not allp else f'CHECK FAIL {len(allp)} problems in {total} elements')
    sys.exit(0 if not allp else 1)


if __name__ == '__main__':
    main()
