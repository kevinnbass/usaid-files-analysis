#!/usr/bin/env python3
"""Score the lanes of wave c4 (audit of wave c3's placing of the added rows) and write their checked findings.

Run:  python3 -I scripts/score_c4.py

For every lane ./lanes_work/c4/c4_NN with DONE (scripts/check_mergeaudit_additions.py re-run here on the lane):
  the rows moved on purpose (data/keys/c4_plants.jsonl) are scored: caught when the lane lists the row among the wrong members
  of the activity it was put into;
  data/rows/c4_audited.tsv      every activity the lane was given and judged: aid, c4_lane, members, added (real added members),
                                verdict, label_ok (an activity given only as a filler for a moved row is marked filler)
  data/rows/c4_wrong_members.tsv real added members the lane says do not belong: aid, uid, c4_lane, why
  data/rows/c4_should_merge.tsv pairs the lane says were plainly missed: aid_1, aid_2, c4_lane, shared_words
Writes data/keys/c4_score.tsv (lane, planted, caught, missed). Prints a summary and every missed move by lane.
"""
import collections, csv, glob, json, os, subprocess, sys

P = '.'
W = './lanes_work/c4'
R = P + '/data/rows'


def main():
    plants = collections.defaultdict(dict)
    kp = P + '/data/keys/c4_plants.jsonl'
    if os.path.exists(kp):
        for l in open(kp, encoding='utf-8'):
            k = json.loads(l); plants[k['c4_lane']][k['uid']] = k
    audited, wrong, should, score, notdone, missed = [], [], [], [], [], []
    for F in sorted(glob.glob(W + '/c4_[0-9][0-9]')):
        lane = os.path.basename(F)
        if not os.path.exists(F + '/DONE'):
            notdone.append(lane); continue
        c = subprocess.run([sys.executable, '-I', P + '/scripts/check_mergeaudit_additions.py', F], capture_output=True, text=True)
        if c.returncode != 0:
            notdone.append(lane + '(check fails)'); continue
        acts = {}
        for l in open(F + '/given/activities_to_check.jsonl', encoding='utf-8'):
            if l.strip():
                a = json.loads(l); acts[a['aid']] = a
        fs = {}
        for l in open(F + '/findings.jsonl', encoding='utf-8'):
            if l.strip():
                f = json.loads(l); fs[f['aid']] = f
        s = collections.Counter()
        for uid, k in plants[lane].items():
            s['planted'] += 1
            f = fs.get(k['planted_aid'])
            if f and any(x['uid'] == uid for x in f['wrong_members']):
                s['caught'] += 1
            else:
                s['missed'] += 1
                missed.append(f'  MISSED {lane}: row {uid} (of {k["true_aid"]}) moved into {k["planted_aid"]} was passed')
        score.append(dict(lane=lane, planted=s['planted'], caught=s['caught'], missed=s['missed']))
        for aid, a in acts.items():
            real_added = [u for u in a['added_members'] if u not in plants[lane]]
            f = fs.get(aid)
            real_wrong = [x for x in (f['wrong_members'] if f else []) if x['uid'] not in plants[lane]]
            audited.append(dict(aid=aid, c4_lane=lane, members=' '.join(u for u in a['members'] if u not in plants[lane]), added=' '.join(real_added),
                                verdict=('filler' if not real_added else ('wrong_members' if real_wrong else 'ok') if f else 'single member: no finding asked'),
                                label_ok=f['label_ok'] if f else ''))
            for x in real_wrong:
                wrong.append(dict(aid=aid, uid=x['uid'], c4_lane=lane, why=' '.join(str(x['why']).split())))
        for r in csv.DictReader(open(F + '/should_merge.tsv', newline='', encoding='utf-8'), delimiter='\t'):
            should.append(dict(aid_1=r['aid_1'], aid_2=r['aid_2'], c4_lane=lane, shared_words=' '.join(r['shared_words'].split())))
    for name, cols, data in (('c4_audited.tsv', ['aid', 'c4_lane', 'members', 'added', 'verdict', 'label_ok'], audited),
                             ('c4_wrong_members.tsv', ['aid', 'uid', 'c4_lane', 'why'], wrong),
                             ('c4_should_merge.tsv', ['aid_1', 'aid_2', 'c4_lane', 'shared_words'], should)):
        with open(f'{R}/{name}', 'w', newline='', encoding='utf-8') as f:
            w = csv.DictWriter(f, fieldnames=cols, delimiter='\t', lineterminator='\n')
            w.writeheader(); w.writerows(data)
    with open(P + '/data/keys/c4_score.tsv', 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=['lane', 'planted', 'caught', 'missed'], delimiter='\t', lineterminator='\n')
        w.writeheader(); w.writerows(score)
    vc = collections.Counter(a['verdict'] for a in audited)
    print(f'c4 lanes scored {len(score)}; not done {notdone}')
    print(f'rows moved on purpose {sum(s["planted"] for s in score)}: caught {sum(s["caught"] for s in score)}; MISSED {sum(s["missed"] for s in score)}')
    print(f'activities judged {len(audited)}: ' + ' · '.join(f'{k} {v}' for k, v in vc.most_common())
          + f'; real added members said not to belong {len(wrong)}; pairs said plainly missed {len(should)}; labels said not to fit '
          f'{sum(1 for a in audited if a["label_ok"] == "no")}')
    for m in missed:
        print(m)


if __name__ == '__main__':
    main()
