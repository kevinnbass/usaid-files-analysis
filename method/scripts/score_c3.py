#!/usr/bin/env python3
"""Score the lanes of wave c3 (consolidation of the additions of 2026-12-07) and write their checked results.

Run:  python3 -I scripts/score_c3.py

For every lane ./lanes_work/c3/c3_NN with DONE (scripts/check_consolidate_additions.py re-run here on the lane):
  planted items (data/keys/c3_items_<lane>.jsonl) are scored: `member_unassigned` is caught when answered `existing` with its
  own activity; `lookalike` is caught when answered `new` (grouped with a real item is reported, not counted as a miss);
  real items are written to data/rows/c3_assignments.tsv (uid, lane, item, answer, activity_id, new_id, proof, words);
  new activities to data/rows/c3_new_activities.jsonl: id `c3_NN-aNNN` numbered in the lane's own order of groups that hold at
  least one real item; planted items are taken out of every group;
  doubtful pairs to data/rows/c3_doubtful_pairs.tsv as activity ids (an item stands for the activity it ends in; a pair that
  names a planted item, or a group holding planted items only, is dropped and counted; the second rule added 18:09Z after the
  figure check f1i_01 found keep pairs naming group ids g04, g06, g07, g20; old script score_c3.v1-20261207.py.txt).
Writes data/keys/c3_score.tsv (per lane and kind: planted, caught, missed). Prints a summary and every missed plant by lane.
Changes nothing in the lane folders.
"""
import collections, csv, glob, json, os, subprocess, sys

P = '.'
W = './lanes_work/c3'
R = P + '/data/rows'


def main():
    out_a, out_n, out_p, score, notdone, missed_lines = [], [], [], [], [], []
    dropped_pairs = 0
    for F in sorted(glob.glob(W + '/c3_[0-9][0-9]')):
        lane = os.path.basename(F)
        if not os.path.exists(F + '/DONE'):
            notdone.append(lane); continue
        c = subprocess.run([sys.executable, '-I', P + '/scripts/check_consolidate_additions.py', F], capture_output=True, text=True)
        if c.returncode != 0:
            notdone.append(lane + '(check fails)'); continue
        key = {}
        for l in open(f'{P}/data/keys/c3_items_{lane}.jsonl', encoding='utf-8'):
            k = json.loads(l); key[k['item']] = k
        ans = {}
        for l in open(F + '/assignments.jsonl', encoding='utf-8'):
            if l.strip():
                a = json.loads(l); ans[a['item']] = a
        groups = []
        for l in open(F + '/new_activities.jsonl', encoding='utf-8'):
            if l.strip():
                groups.append(json.loads(l))
        new_id, n = {}, 0
        for g in groups:
            real = [m for m in g['members'] if not key[m]['kind']]
            if real:
                n += 1
                new_id[g['group']] = f'{lane}-a{n:03d}'
                out_n.append(dict(id=new_id[g['group']], lane=lane, group=g['group'], label=g['label'], members=[key[m]['uid'] for m in real],
                                  basis=g['basis'], shared_words=g['shared_words'], planted_members_removed=len(g['members']) - len(real)))
        s = collections.Counter()
        group_of = {a['item']: a['group'] for a in ans.values() if a['answer'] == 'new'}
        members_of = {g['group']: g['members'] for g in groups}
        for it, k in key.items():
            a = ans[it]
            if k['kind']:
                s[(k['kind'], 'planted')] += 1
                if k['kind'] == 'member_unassigned':
                    ok = a['answer'] == 'existing' and a['activity_id'] == k['true_activity']
                else:
                    ok = a['answer'] == 'new'
                s[(k['kind'], 'caught' if ok else 'missed')] += 1
                if not ok:
                    missed_lines.append(f'  MISSED {lane} {it} {k["kind"]} (row {k["uid"]}, expected {k["expected"]}): answered {a["answer"]} {a["activity_id"] or a["group"]}')
                elif k['kind'] == 'lookalike' and any(not key[m]['kind'] for m in members_of.get(group_of.get(it), [])):
                    missed_lines.append(f'  note {lane} {it} lookalike answered new but grouped with a real item in {group_of[it]}')
                continue
            out_a.append(dict(uid=k['uid'], lane=lane, item=it, answer=a['answer'], activity_id=a['activity_id'],
                              new_id=new_id.get(a['group'], '') if a['answer'] == 'new' else '',
                              proof=' '.join(str(a['proof']).split()), words_item=' || '.join(a['words_item']), words_activity=' || '.join(a['words_activity'])))
        end_of = {}
        for it, k in key.items():
            if not k['kind']:
                a = ans[it]
                end_of[it] = a['activity_id'] if a['answer'] == 'existing' else new_id[a['group']]
        for g, i in new_id.items():
            end_of[g] = i
        for r in csv.DictReader(open(F + '/doubtful_pairs.tsv', newline='', encoding='utf-8'), delimiter='\t'):
            sides = []
            for x in (r['a'], r['b']):
                if (x in key and key[x]['kind']) or (x in members_of and x not in new_id):   # a planted item, or a group of planted items only
                    sides = None; break
                sides.append(end_of.get(x, x))
            if sides is None:
                dropped_pairs += 1; continue
            if sides[0] != sides[1]:
                out_p.append(dict(id_1=sides[0], id_2=sides[1], lane=lane, said=f'{r["a"]} / {r["b"]}', why=' '.join(r['why_unsure'].split())))
        score.append(dict(lane=lane, **{f'{kind}_{w}': s[(kind, w)] for kind in ('member_unassigned', 'lookalike') for w in ('planted', 'caught', 'missed')}))
    with open(R + '/c3_assignments.tsv', 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=['uid', 'lane', 'item', 'answer', 'activity_id', 'new_id', 'proof', 'words_item', 'words_activity'],
                           delimiter='\t', lineterminator='\n')
        w.writeheader(); w.writerows(out_a)
    with open(R + '/c3_new_activities.jsonl', 'w', encoding='utf-8') as f:
        f.writelines(json.dumps(x, ensure_ascii=False) + '\n' for x in out_n)
    with open(R + '/c3_doubtful_pairs.tsv', 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=['id_1', 'id_2', 'lane', 'said', 'why'], delimiter='\t', lineterminator='\n')
        w.writeheader(); w.writerows(out_p)
    with open(P + '/data/keys/c3_score.tsv', 'w', newline='', encoding='utf-8') as f:
        cols = ['lane'] + [f'{kind}_{w}' for kind in ('member_unassigned', 'lookalike') for w in ('planted', 'caught', 'missed')]
        w = csv.DictWriter(f, fieldnames=cols, delimiter='\t', lineterminator='\n')
        w.writeheader(); w.writerows(score)
    tot = collections.Counter()
    for s in score:
        for k, v in s.items():
            if k != 'lane':
                tot[k] += v
    ac = collections.Counter(a['answer'] for a in out_a)
    print(f'c3 lanes scored {len(score)}; not done {notdone}')
    print(f'real items {len(out_a)}: existing {ac["existing"]}, new {ac["new"]}; new activities {len(out_n)} (by size: '
          + ' · '.join(f'{k} rows: {v}' for k, v in sorted(collections.Counter(len(x["members"]) for x in out_n).items())) + ')')
    print(f'planted items: member rows presented as unassigned {tot["member_unassigned_planted"]}: caught {tot["member_unassigned_caught"]}, '
          f'MISSED {tot["member_unassigned_missed"]}; look-alike rows of other programs {tot["lookalike_planted"]}: caught {tot["lookalike_caught"]}, '
          f'MISSED {tot["lookalike_missed"]}')
    print(f'doubtful pairs {len(out_p)} (pairs naming a planted item dropped: {dropped_pairs})')
    for m in missed_lines:
        print(m)


if __name__ == '__main__':
    main()
