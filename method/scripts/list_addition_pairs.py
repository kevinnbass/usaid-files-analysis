#!/usr/bin/env python3
"""List the doubtful pairs of activities raised by the additions of 2026-12-07, for the supervisor's decision.

Run:  python3 -I scripts/list_addition_pairs.py

Reads data/rows/merge_review.tsv (scripts/build_activities.py), data/rows/merge_decisions.tsv, activities.jsonl and rows_v2.jsonl.
Writes data/rows/addition_pairs_for_supervisor.tsv: one line per pair whose raised_by names the additions (waves c3, c4): both
ids and labels, who raised it and their words, the current decision (`keep` = kept apart until the supervisor decides), and for
each side the page references of its member rows (document p. page, at most six). Prints counts by who raised them. Reads only;
writes that one file.
"""
import collections, csv, json

P = '.'
R = P + '/data/rows'


def main():
    rows = {}
    for l in open(R + '/rows_v2.jsonl', encoding='utf-8'):
        r = json.loads(l); rows[r['uid']] = r
    acts = {}
    for l in open(R + '/activities.jsonl', encoding='utf-8'):
        x = json.loads(l); acts[x['id']] = x
    dec = {frozenset((r['id_1'], r['id_2'])): r for r in csv.DictReader(open(R + '/merge_decisions.tsv', newline='', encoding='utf-8'), delimiter='\t')}

    def side(i):
        x = acts.get(i)
        if not x:
            return '(not an activity now: merged into another or left without members)', ''
        refs = sorted({f'{rows[u]["doc_id"]} p. {rows[u]["page"]}' for u in x['members']})
        return x['label'], '; '.join(refs[:6]) + (f'; and {len(refs) - 6} more' if len(refs) > 6 else '')
    out = []
    for r in csv.DictReader(open(R + '/merge_review.tsv', newline='', encoding='utf-8'), delimiter='\t'):
        if 'of additions' not in r['raised_by']:
            continue
        l1, p1 = side(r['id_1'])
        l2, p2 = side(r['id_2'])
        d = dec.get(frozenset((r['id_1'], r['id_2'])))
        out.append(dict(id_1=r['id_1'], label_1=l1, pages_1=p1, id_2=r['id_2'], label_2=l2, pages_2=p2, raised_by=r['raised_by'],
                        words=' '.join(r['words'].split()), decision=d['decision'] if d else '', why=d['why'] if d else ''))
    with open(R + '/addition_pairs_for_supervisor.tsv', 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=['id_1', 'label_1', 'pages_1', 'id_2', 'label_2', 'pages_2', 'raised_by', 'words', 'decision', 'why'],
                           delimiter='\t', lineterminator='\n')
        w.writeheader(); w.writerows(out)
    print(f'pairs raised by the additions {len(out)}: ' + ' · '.join(f'{k} {v}' for k, v in collections.Counter(o['raised_by'] for o in out).most_common())
          + '; decisions: ' + ' · '.join(f'{k or "none"} {v}' for k, v in collections.Counter(o['decision'] for o in out).most_common()))


if __name__ == '__main__':
    main()
