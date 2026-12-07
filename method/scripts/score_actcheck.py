#!/usr/bin/env python3
"""Score the activity final-check lanes (f2) against their key.

Run:  python3 -I scripts/score_actcheck.py

For each lane under ./lanes_work/f2 with DONE (its check re-run here): planted items (data/keys/actcheck_items_*)
are scored (caught = any verdict but `stands`); every real item's verdict goes to data/rows/actcheck_results.tsv with the activity
and test behind it. Prints counts per test, every real item that does not stand and every `strained` one; writes
data/keys/actcheck_score.tsv.
"""
import collections, csv, glob, json, os, subprocess, sys

P = '.'
F2 = './lanes_work/f2'


def main():
    out, score, notdone = [], [], []
    for F in sorted(glob.glob(F2 + '/f2_[0-9][0-9]')) + sorted(glob.glob('./lanes_work/f3/f3_[0-9][0-9]')) + sorted(glob.glob('./lanes_work/f3b/f3b_[0-9][0-9]')) + sorted(glob.glob('./lanes_work/f4/f4_[0-9][0-9]')):
        lane = os.path.basename(F)
        if not os.path.exists(F + '/DONE'):
            notdone.append(lane); continue
        c = subprocess.run([sys.executable, '-I', P + '/scripts/check_actcheck.py', F], capture_output=True, text=True)
        if c.returncode != 0:
            notdone.append(lane + '(check fails)'); continue
        key = {json.loads(l)['item']: json.loads(l) for l in open(f'{P}/data/keys/actcheck_items_{lane}.jsonl')}
        s = collections.Counter()
        for l in open(F + '/verdicts.jsonl', encoding='utf-8'):
            if not l.strip():
                continue
            v = json.loads(l)
            k = key[v['item']]
            if k['planted']:
                s['planted'] += 1
                s['caught' if v['verdict'] != 'stands' else 'missed'] += 1
                if v['verdict'] == 'stands':
                    print(f"  MISSED {lane} {v['item']} planted {k['planted']}: {k['true_test']} {k['true_grade']} shown as {k['shown_test']} {k['shown_grade']} ({k['activity_id']})")
            out.append(dict(item=v['item'], lane=lane, activity_id=k['activity_id'], test=k['shown_test'], grade=k['shown_grade'], planted=k['planted'],
                            verdict=v['verdict'], should_be=str(v.get('should_be', '')), fair=v.get('fair', ''),
                            why=(v.get('why') or v.get('fair_why') or ''), row_uids=' '.join(k['row_uids'])))
        score.append(dict(lane=lane, items=len(key), planted=s['planted'], caught=s['caught'], missed=s['missed']))
    with open(P + '/data/rows/actcheck_results.tsv', 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=['item', 'lane', 'activity_id', 'test', 'grade', 'planted', 'verdict', 'should_be', 'fair', 'why', 'row_uids'], delimiter='\t')
        w.writeheader(); w.writerows(out)
    with open(P + '/data/keys/actcheck_score.tsv', 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=['lane', 'items', 'planted', 'caught', 'missed'], delimiter='\t')
        w.writeheader(); w.writerows(score)
    real = [o for o in out if not o['planted']]
    print(f'lanes scored {len(score)}; not done {notdone}; planted items {sum(s["planted"] for s in score)}: caught {sum(s["caught"] for s in score)}, '
          f'MISSED {sum(s["missed"] for s in score)}')
    print(f'real items judged {len(real)}')
    for t in sorted({o['test'] for o in real}):
        rs = [o for o in real if o['test'] == t]
        vc = collections.Counter(o['verdict'] for o in rs)
        st = sum(1 for o in rs if o['verdict'] == 'stands' and o['fair'] == 'strained')
        print(f'  {t}: {len(rs)} judged; ' + ' · '.join(f'{k} {v}' for k, v in vc.most_common()) + f'; of those standing, strained {st}')
    for o in real:
        if o['verdict'] != 'stands':
            print(f"  NOT STANDING {o['item']} {o['activity_id']} [{o['test']} {o['grade']}] {o['verdict']} -> {o['should_be']}: {o['why'][:220]}")
    for o in real:
        if o['verdict'] == 'stands' and o['fair'] == 'strained':
            print(f"  STRAINED {o['item']} {o['activity_id']} [{o['test']} {o['grade']}]: {o['why'][:200]}")


if __name__ == '__main__':
    main()
