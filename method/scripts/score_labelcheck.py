#!/usr/bin/env python3
"""Score the label-check lanes (waves l1 and l2) against their keys.

Run:  python3 -I scripts/score_labelcheck.py

For each lane under ./lanes_work/l1 and l2 with DONE (its check re-run here): altered labels are scored (caught =
any verdict but `faithful`); every verdict goes to data/rows/labelcheck_results.tsv with the activity behind it. Prints counts
and every real label that is not `faithful`. Writes data/keys/labelcheck_score.tsv (waves l1, l1b, l2; rewritten only when its content
changes) and data/keys/labelcheck_score_l3.tsv (wave l3, the labels of the activities made from the additions of 2026-12-07; old
script score_labelcheck.v1-20261207.py.txt), and data/keys/labelcheck_score_l4.tsv (wave l4, 2026-12-08: the labels the compiler
reworded after their check, shown as they stand now; old script score_labelcheck.v2-20261208.py.txt). The variables
USAID_LABEL_LANES, USAID_LABEL_KEYS and USAID_LABEL_OUT redirect the lanes, keys and results for a dry run.
"""
import collections, csv, glob, json, os, subprocess, sys

P = '.'
BASE = os.environ.get('USAID_LABEL_LANES', './lanes_work')
KD = os.environ.get('USAID_LABEL_KEYS', P + '/data/keys')
RD = os.environ.get('USAID_LABEL_OUT', P + '/data/rows')


def main():
    out, score, notdone = [], [], []
    for F in sorted(glob.glob(BASE + '/l1/l1_[0-9][0-9]')) + sorted(glob.glob(BASE + '/l1b/l1b_[0-9][0-9]')) + sorted(glob.glob(BASE + '/l2/l2_[0-9][0-9]')) + \
            sorted(glob.glob(BASE + '/l3/l3_[0-9][0-9]')) + sorted(glob.glob(BASE + '/l4/l4_[0-9][0-9]')):
        lane = os.path.basename(F)
        if not os.path.exists(F + '/DONE'):
            notdone.append(lane); continue
        c = subprocess.run([sys.executable, '-I', P + '/scripts/check_labelcheck.py', F], capture_output=True, text=True)
        if c.returncode != 0:
            notdone.append(lane + '(check fails)'); continue
        key = {json.loads(l)['item']: json.loads(l) for l in open(f'{KD}/labelcheck_items_{lane}.jsonl')}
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
    with open(RD + '/labelcheck_results.tsv', 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=['item', 'wave', 'lane', 'activity_id', 'planted', 'label_shown', 'verdict', 'why', 'better_label'], delimiter='\t')
        w.writeheader(); w.writerows(out)
    import io
    for kp, part in (('labelcheck_score.tsv', [x for x in score if not x['lane'].startswith(('l3_', 'l4_'))]),
                     ('labelcheck_score_l3.tsv', [x for x in score if x['lane'].startswith('l3_')]),
                     ('labelcheck_score_l4.tsv', [x for x in score if x['lane'].startswith('l4_')])):
        if kp.endswith(('_l3.tsv', '_l4.tsv')) and not part:
            continue
        buf = io.StringIO(newline='')
        w = csv.DictWriter(buf, fieldnames=['lane', 'items', 'planted', 'caught', 'missed'], delimiter='\t')
        w.writeheader(); w.writerows(part)
        old = open(KD + '/' + kp, newline='').read() if os.path.exists(KD + '/' + kp) else None
        if old != buf.getvalue():
            with open(KD + '/' + kp, 'w', newline='') as f:
                f.write(buf.getvalue())
    for wv in ('l3', 'l4'):
        lw = [x for x in score if x['lane'].startswith(wv + '_')]
        if lw:
            print(f'wave {wv}: lanes {len(lw)}; altered labels {sum(x["planted"] for x in lw)}: caught {sum(x["caught"] for x in lw)}, MISSED '
                  f'{sum(x["missed"] for x in lw)}' + ''.join(f' ({x["lane"]} missed {x["missed"]})' for x in lw if x['missed']))
    print(f'lanes scored {len(score)}; not done {notdone}; altered labels {sum(s["planted"] for s in score)}: caught {sum(s["caught"] for s in score)}, '
          f'MISSED {sum(s["missed"] for s in score)}')
    for wave in ('l1', 'l1b', 'l2', 'l3', 'l4'):
        real = [o for o in out if not o['planted'] and o['wave'] == wave]
        if real:
            print(f'{wave}: real labels judged {len(real)}: ' + ' · '.join(f'{k} {v}' for k, v in collections.Counter(o['verdict'] for o in real).most_common()))


if __name__ == '__main__':
    main()
