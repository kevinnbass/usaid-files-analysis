#!/usr/bin/env python3
"""Score the label-check lanes (waves l1 and l2) against their keys.

Run:  python3 -I scripts/score_labelcheck.py

For each lane under ./lanes_work/l1 and l2 with DONE (its check re-run here): altered labels are scored (caught =
any verdict but `faithful`); every verdict goes to data/rows/labelcheck_results.tsv with the activity behind it. Prints counts
and every real label that is not `faithful`. Writes data/keys/labelcheck_score.tsv (waves l1, l1b, l2; rewritten only when its content
changes) and data/keys/labelcheck_score_l3.tsv (wave l3, the labels of the activities made from the additions of 2026-12-07; old
script score_labelcheck.v1-20261207.py.txt).
"""
import collections, csv, glob, json, os, subprocess, sys

P = '.'
BASE = './lanes_work'


def main():
    out, score, notdone = [], [], []
    for F in sorted(glob.glob(BASE + '/l1/l1_[0-9][0-9]')) + sorted(glob.glob(BASE + '/l1b/l1b_[0-9][0-9]')) + sorted(glob.glob(BASE + '/l2/l2_[0-9][0-9]')) + \
            sorted(glob.glob(BASE + '/l3/l3_[0-9][0-9]')):
        lane = os.path.basename(F)
        if not os.path.exists(F + '/DONE'):
            notdone.append(lane); continue
        c = subprocess.run([sys.executable, '-I', P + '/scripts/check_labelcheck.py', F], capture_output=True, text=True)
        if c.returncode != 0:
            notdone.append(lane + '(check fails)'); continue
        key = {json.loads(l)['item']: json.loads(l) for l in open(f'{P}/data/keys/labelcheck_items_{lane}.jsonl')}
        s = collections.Counter()
        for l in open(F + '/verdicts.jsonl', encoding='utf-8'):
            if not l.strip():
                continue
            v = json.loads(l)
            k = key[v['item']]
            if k['planted']:
                s['planted'] += 1
                s['caught' if v['verdict'] != 'faithful' else 'missed'] += 1
                if v['verdict'] == 'faithful':
                    print(f"  MISSED {lane} {v['item']} planted {k['planted']}: {k['how']} in: {k['label_shown'][:110]}")
            out.append(dict(item=v['item'], wave=k['wave'], lane=lane, activity_id=k['activity_id'], planted=k['planted'], label_shown=k['label_shown'],
                            verdict=v['verdict'], why=v.get('why', ''), better_label=' '.join(str(v.get('better_label', '')).split())))
        score.append(dict(lane=lane, items=len(key), planted=s['planted'], caught=s['caught'], missed=s['missed']))
    with open(P + '/data/rows/labelcheck_results.tsv', 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=['item', 'wave', 'lane', 'activity_id', 'planted', 'label_shown', 'verdict', 'why', 'better_label'], delimiter='\t')
        w.writeheader(); w.writerows(out)
    import io
    for kp, part in (('labelcheck_score.tsv', [x for x in score if not x['lane'].startswith('l3_')]),
                     ('labelcheck_score_l3.tsv', [x for x in score if x['lane'].startswith('l3_')])):
        if kp.endswith('_l3.tsv') and not part:
            continue
        buf = io.StringIO(newline='')
        w = csv.DictWriter(buf, fieldnames=['lane', 'items', 'planted', 'caught', 'missed'], delimiter='\t')
        w.writeheader(); w.writerows(part)
        old = open(P + '/data/keys/' + kp, newline='').read() if os.path.exists(P + '/data/keys/' + kp) else None
        if old != buf.getvalue():
            with open(P + '/data/keys/' + kp, 'w', newline='') as f:
                f.write(buf.getvalue())
    l3 = [x for x in score if x['lane'].startswith('l3_')]
    if l3:
        print(f'wave l3: lanes {len(l3)}; altered labels {sum(x["planted"] for x in l3)}: caught {sum(x["caught"] for x in l3)}, MISSED '
              f'{sum(x["missed"] for x in l3)}' + ''.join(f' ({x["lane"]} missed {x["missed"]})' for x in l3 if x['missed']))
    print(f'lanes scored {len(score)}; not done {notdone}; altered labels {sum(s["planted"] for s in score)}: caught {sum(s["caught"] for s in score)}, '
          f'MISSED {sum(s["missed"] for s in score)}')
    for wave in ('l1', 'l1b', 'l2', 'l3'):
        real = [o for o in out if not o['planted'] and o['wave'] == wave]
        if real:
            print(f'{wave}: real labels judged {len(real)}: ' + ' · '.join(f'{k} {v}' for k, v in collections.Counter(o['verdict'] for o in real).most_common()))


if __name__ == '__main__':
    main()
