#!/usr/bin/env python3
"""One disposition per row the third reading proposed, and the accepted rows in the form of adjudicated rows.

Run:  python3 -I scripts/third_reading_dispose.py

Reads data/rows/third_reading_rows.jsonl (45 proposed rows), third_reading_outcomes.tsv (the two audits' outcome per row),
third_reading_fit.tsv and the supervisor's rulings on the rows the auditors disagreed about (third_reading_supervisor.tsv).
Rule: accepted by both auditors -> accepted, with only the tests both found shown; repeat by both -> repeat of the recorded row;
rejected by both -> rejected; a disagreement -> the supervisor's ruling. An accepted row enters as a row of its own (its own
quotation and page); `joins_row` names the recorded row whose activity it belongs to, for the consolidation stage.
Writes data/rows/third_reading_dispositions.tsv (uid, disposition, why, by) and data/rows/third_reading_accepted.jsonl.
Changes nothing else.
"""
import collections, csv, json, re

R = './data/rows'


def tsv(p):
    return list(csv.DictReader(open(p, newline='', encoding='utf-8'), delimiter='\t'))


def main():
    rows = {json.loads(l)['uid']: json.loads(l) for l in open(R + '/third_reading_rows.jsonl', encoding='utf-8')}
    sup = {r['uid']: r for r in tsv(R + '/third_reading_supervisor.tsv')}
    fit = {(r['uid'], r['test']): r['fit'] for r in tsv(R + '/third_reading_fit.tsv')}
    disp, acc = [], []
    for o in tsv(R + '/third_reading_outcomes.tsv'):
        u, out, det = o['uid'], o['outcome'], o['detail']
        if u in sup:
            s = sup[u]
            d, why, by = s['ruling'], s['why'], 'supervisor, on the page, where the two auditors disagreed'
            tests, grade, joins = s['tests'].split(), s['grade'], s['joins_row']
        elif out == 'accepted by both':
            m = re.search(r'shown by both: ([T\d ,]+)', det)
            tests = re.findall(r'T\d', m.group(1)) if m else []
            j = re.search(r'adds_test_to (\S+?);', det + ';')
            joins = j.group(1) if j else ''
            d, why, by, grade = 'accepted', det, 'both auditors (waves r1a, r2)', rows[u]['grade']
        elif out == 'repeat by both':
            d, why, by, tests, grade, joins = 'repeat', det, 'both auditors (waves r1a, r2)', [], '', ''
        elif out == 'rejected by both':
            d, why, by, tests, grade, joins = 'rejected', det, 'both auditors (waves r1a, r2)', [], '', ''
        else:
            raise SystemExit(f'{u}: outcome {out!r} has no ruling')
        if d == 'accepted' and not tests:
            raise SystemExit(f'{u}: accepted with no test')
        disp.append(dict(uid=u, disposition=d, why=why, by=by))
        if d == 'accepted':
            r = dict(rows[u]); r['tests'] = tests; r['grade'] = grade
            r['tests_unclear'] = []; r['origin'] = 'third reader'; r['status'] = 'accepted at the third reading'; r['settled_by'] = 'r1a, r2' if u not in sup else 'supervisor'
            r['joins_row'] = joins
            r['fit'] = {t: fit.get((u, t), '') for t in tests}
            if 'T3' not in tests:
                r.pop('attribution', None)
            acc.append(r)
    assert len(disp) == len(rows) == len({d['uid'] for d in disp}), (len(disp), len(rows))
    with open(R + '/third_reading_dispositions.tsv', 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=['uid', 'disposition', 'why', 'by'], delimiter='\t'); w.writeheader(); w.writerows(disp)
    with open(R + '/third_reading_accepted.jsonl', 'w', encoding='utf-8') as f:
        for r in acc:
            f.write(json.dumps(r, ensure_ascii=False) + '\n')
    c = collections.Counter(d['disposition'] for d in disp)
    pairs = [(r['uid'], t, r['fit'][t]) for r in acc for t in r['tests']]
    print(f'proposed {len(rows)}: ' + ' · '.join(f'{k} {n}' for k, n in c.most_common()))
    print(f'accepted rows {len(acc)}: with a recorded row to join {sum(1 for r in acc if r["joins_row"])}; grades {dict(collections.Counter(r["grade"] for r in acc))}')
    print(f'row-and-test pairs {len(pairs)}: by test {dict(collections.Counter(p[1] for p in pairs))}; by fit {dict(collections.Counter(p[2] or "none recorded" for p in pairs))}')
    print('rows with a plain fit under at least one test:', sum(1 for r in acc if 'plain' in r['fit'].values()))


if __name__ == '__main__':
    main()
