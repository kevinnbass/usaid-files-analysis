#!/usr/bin/env python3
"""Check, from the two repositories alone, the first steps of the route from the rows to the pictures (`AGENTS.md`).

Run from the root of the analysis repository, with the data repository beside it as ../usaid-files-data (or give --data):
    python3 -I -B method/scripts/check_route.py              the check; last line `ROUTE PASS 4 steps` or the failures
    python3 -I -B method/scripts/check_route.py --control    the same on copies in memory with three changes (one row's page in
                                                             row_tests.tsv, one test taken off the rows of an activity that has it,
                                                             one sha256 of a pinned file of version 2026-12-07c); all three must be
                                                             reported: last line `CONTROL PASS 3 of 3 changes reported`

The steps (each prints one line):
  1. rows: the data repository's rows.jsonl has one line per uid.
  2. tests: every line of row_tests.tsv names a row of the data repository with the same document (`doc_id`) and page.
  3. activities: every line of activities/activity_rows.tsv names a row of the data repository with the same document, page and
     quotation (byte for byte, as rows.jsonl gives it) and carries a test in row_tests.tsv; every activity of
     activities/activities.tsv has at least one row there, and every test it meets (a `T<n>_grade`) is a test of at least one of
     its rows in row_tests.tsv.
  4. versions: activities/activities.tsv and activity_rows.tsv are byte for byte versions/2026-12-07c/catalogue_activities.tsv and
     catalogue_rows.tsv, and every file of the two frozen versions pinned in cuts/build/inputs/pins_<version>.tsv has its pinned
     sha256 (the pin of the rows file itself, `ROWS`, names the compiler's working file and is not checked here).
The next steps are rebuilt and checked by their packs: the count tables by cuts/REPRODUCE.md, every picture by the REPRODUCE.md
and check_figure.py beside it. Needs Python 3 only. Writes nothing.
(Brief docs/waves/REPO_INTEGRATE_BRIEF.md, Part 2, 2026-12-08.)
"""
import argparse, collections, copy, csv, hashlib, json, os, sys

TESTS = ('T1', 'T2', 'T3', 'T4', 'T5', 'T6')
VERSION = '2026-12-07c'
csv.field_size_limit(1 << 30)


def tsv(p):
    with open(p, newline='', encoding='utf-8') as f:
        return list(csv.DictReader(f, delimiter='\t'))


def sha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


def load(root, data):
    rows = [json.loads(l) for l in open(os.path.join(data, 'rows.jsonl'), encoding='utf-8') if l.strip()]
    pins = {}
    for v in ('2026-12-07a', VERSION):
        for l in open(os.path.join(root, f'cuts/build/inputs/pins_{v}.tsv'), encoding='utf-8'):
            if l.strip() and not l.startswith('#'):
                h, f = l.rstrip('\n').split('\t')[:2]
                if f != 'ROWS':
                    pins[(v, f)] = h
    got = {(v, f): sha(os.path.join(root, 'versions', v, f)) if os.path.exists(os.path.join(root, 'versions', v, f)) else None for v, f in pins}
    same = {rel: open(os.path.join(root, rel), 'rb').read() == open(os.path.join(root, 'versions', VERSION, frozen), 'rb').read()
            for rel, frozen in (('activities/activities.tsv', 'catalogue_activities.tsv'), ('activities/activity_rows.tsv', 'catalogue_rows.tsv'))}
    return dict(rows=rows, row_tests=tsv(os.path.join(root, 'row_tests.tsv')), acts=tsv(os.path.join(root, 'activities/activities.tsv')),
                act_rows=tsv(os.path.join(root, 'activities/activity_rows.tsv')), pins=pins, got=got, same=same)


def check(d):
    """[(step, PASS/FAIL, detail, [failures])]"""
    out = []
    uids = collections.Counter(r['uid'] for r in d['rows'])
    dup = [u for u, n in uids.items() if n > 1]
    out.append(('1 rows', not dup, f'rows.jsonl of the data repository: {len(d["rows"])} lines, {len(uids)} uids', [f'uid {u} stands {uids[u]} times' for u in dup]))
    by = {r['uid']: r for r in d['rows']}
    f2 = []
    for r in d['row_tests']:
        x = by.get(r['uid'])
        if x is None or str(x.get('doc_id')) != r['doc_id'] or str(x.get('page')) != r['page']:
            f2.append(f'row_tests.tsv: {r["uid"]} (document {r["doc_id"]}, page {r["page"]}) is not so in the data repository')
    n_t = sum(1 for r in d['row_tests'] if r['tests'].split())
    out.append(('2 tests', not f2, f'row_tests.tsv: {len(d["row_tests"])} lines ({n_t} with a test), each a row of the data repository with its document and page', f2))
    tests_of = {r['uid']: set(r['tests'].split()) for r in d['row_tests']}
    f3, rows_of = [], collections.defaultdict(set)
    for r in d['act_rows']:
        rows_of[r['activity_id']].add(r['row'])
        x = by.get(r['row'])
        if x is None or str(x.get('doc_id')) != r['document'] or str(x.get('page')) != r['page'] or x.get('quote') != r['quote']:
            f3.append(f'activity_rows.tsv: {r["activity_id"]} {r["row"]}: document, page or quotation not as in the data repository')
        if not tests_of.get(r['row']):
            f3.append(f'activity_rows.tsv: {r["activity_id"]} {r["row"]}: the row carries no test in row_tests.tsv')
    for a in d['acts']:
        rs = rows_of.get(a['activity_id'], set())
        if not rs:
            f3.append(f'activities.tsv: {a["activity_id"]} has no row in activity_rows.tsv'); continue
        has = set().union(*(tests_of.get(u, set()) for u in rs))
        for t in TESTS:
            if a.get(f'{t}_grade') and t not in has:
                f3.append(f'activities.tsv: {a["activity_id"]} meets {t}, which none of its {len(rs)} rows carries in row_tests.tsv')
    out.append(('3 activities', not f3, f'activities.tsv: {len(d["acts"])} activities; activity_rows.tsv: {len(d["act_rows"])} lines, each with the '
                f'document, page and quotation of its row; every test of an activity carried by one of its rows', f3))
    f4 = [f'{rel} is not byte for byte its frozen file in versions/{VERSION}/' for rel, s in d['same'].items() if not s]
    f4 += [f'versions/{v}/{f}: sha256 {d["got"].get((v, f))} where the pin gives {h}' for (v, f), h in sorted(d['pins'].items()) if d['got'].get((v, f)) != h]
    out.append(('4 versions', not f4, f'activities/ equals versions/{VERSION}/ (2 files); {len(d["pins"])} pinned files of versions 2026-12-07a and {VERSION} '
                'have their pinned sha256', f4))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--root', default='.')
    ap.add_argument('--data', default='')
    ap.add_argument('--control', action='store_true')
    a = ap.parse_args()
    root = a.root
    data = a.data or os.path.join(os.path.dirname(os.path.abspath(root)), 'usaid-files-data')
    if not os.path.exists(os.path.join(root, 'row_tests.tsv')) or not os.path.exists(os.path.join(data, 'rows.jsonl')):
        sys.exit(f'run from the root of the analysis repository with the data repository at {data} (or give --root and --data)')
    d = load(root, data)
    if not a.control:
        res = check(d)
        for step, ok, detail, fails in res:
            print(f'step {step}: {"PASS" if ok else "FAIL"}: {detail}' + (f'; {len(fails)} failures' if fails else ''))
            for f in fails[:10]:
                print('   ', f)
        bad = sum(1 for _, ok, _, _ in res if not ok)
        print(f'ROUTE PASS {len(res)} steps' if not bad else f'ROUTE FAIL {bad} of {len(res)} steps')
        sys.exit(0 if not bad else 1)
    c = copy.deepcopy(d)
    r0 = c['row_tests'][0]
    r0['page'] = str(int(r0['page']) + 1) if r0['page'].isdigit() else r0['page'] + '1'
    a0 = next(x for x in c['acts'] if x.get('T1_grade'))
    rs = {r['row'] for r in c['act_rows'] if r['activity_id'] == a0['activity_id']}
    for r in c['row_tests']:
        if r['uid'] in rs:
            r['tests'] = ' '.join(t for t in r['tests'].split() if t != 'T1') or 'T6'
    k0 = sorted(k for k in c['pins'] if k[0] == VERSION)[0]
    c['got'][k0] = '0' * 64
    res = {step: fails for step, _ok, _d, fails in check(c)}
    c1 = any(r0['uid'] in f for f in res['2 tests'])
    c2 = any(a0['activity_id'] in f and 'meets T1' in f for f in res['3 activities'])
    c3 = any(k0[1] in f for f in res['4 versions'])
    print(f'control: row {r0["uid"]} given another page in row_tests.tsv: ' + ('REPORTED' if c1 else 'NOT reported'))
    print(f'control: T1 taken off the rows of {a0["activity_id"]}: ' + ('REPORTED' if c2 else 'NOT reported'))
    print(f'control: the sha256 of versions/{k0[0]}/{k0[1]} changed: ' + ('REPORTED' if c3 else 'NOT reported'))
    n = c1 + c2 + c3
    print(f'CONTROL PASS {n} of 3 changes reported' if n == 3 else f'CONTROL FAIL {n} of 3 changes reported')
    sys.exit(0 if n == 3 else 1)


if __name__ == '__main__':
    main()
