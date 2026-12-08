#!/usr/bin/env python3
"""Recount, from the analysis repository alone, every count of planted faults and hidden passages that its texts and the data
repository's README state. `method/keys/README.md` lists each statement with the command here that recounts it.

Run from the root of the analysis repository (a release folder):
    python3 -I method/scripts/recount_keys.py x2          the first audit of the rows and its re-run (planted faults caught)
    python3 -I method/scripts/recount_keys.py x3          the referee (planted items caught)
    python3 -I method/scripts/recount_keys.py r1          the third reading (hidden passages found again)
    python3 -I method/scripts/recount_keys.py fieldcheck  the field check (known items of `attribution` by expected value)
    python3 -I method/scripts/recount_keys.py figures     the topic figures (false lines planted in the copies their readers checked)
    python3 -I method/scripts/recount_keys.py all
    (--root <folder> for a repository elsewhere)
Prints one line per check and exits 1 when the key and its score disagree. Reads method/keys/ and, for r1, also
method/checks/third_reading_proposed_all.jsonl and the matching rule of method/scripts/check_third.py; writes nothing.

What the scores rest on: the auditors' and the referee's lane folders (their findings and decisions), which are kept by the author
outside the repositories. `x2` and `x3` therefore recount the plants from the key and the catches from the score, and check that the
two agree on the plants of every lane; `r1` also re-applies the scoring rule of scripts/score_third.py to the proposed rows, which are
in this repository. (readmefix3, docs/waves/README_FIX3_BRIEF.md, ruling 3, 2026-12-08.)
"""
import argparse, collections, csv, importlib.util, json, os, sys


def tsv(path):
    with open(path, newline='', encoding='utf-8') as f:
        return list(csv.DictReader(f, delimiter='\t'))


def jsonl(path):
    with open(path, encoding='utf-8') as f:
        return [json.loads(l) for l in f if l.strip()]


def x2(K):
    key = jsonl(K + '/x2_plants.jsonl')
    score = tsv(K + '/x2_score.tsv')
    per = collections.Counter(k['x2_lane'] for k in key)
    agree = all(int(s['planted']) == per.get(s['lane'], 0) for s in score) and set(per) <= {s['lane'] for s in score}
    first = [s for s in score if not s['lane'].startswith('x2b_')]
    redo = [s for s in score if s['lane'].startswith('x2b_')]
    short = sorted(s['lane'] for s in first if int(s['caught']) < int(s['planted']))
    redo_of = sorted(s['lane'].replace('x2b_', 'x2_') for s in redo)
    line = (f'x2: first audit {len(first)} lanes, planted {sum(per[s["lane"]] for s in first)} (key lines), caught '
            f'{sum(int(s["caught"]) for s in first)} (score); lanes that did not catch every plant: {" ".join(short) or "none"}; '
            f're-run {len(redo)} lanes ({" ".join(s["lane"] for s in redo)}), planted {sum(per[s["lane"]] for s in redo)}, caught '
            f'{sum(int(s["caught"]) for s in redo)}; the re-run lanes are those lanes: {"yes" if short == redo_of else "no"}; '
            f'key and score agree on every lane\'s plants: {"yes" if agree else "NO"}')
    return line, agree


def x3(K):
    key = jsonl(K + '/x3_plants.jsonl')
    score = tsv(K + '/x3_score.tsv')
    per = collections.Counter(k['x3_lane'] for k in key)
    agree = all(int(s['planted']) == per.get(s['lane'], 0) for s in score) and set(per) <= {s['lane'] for s in score}
    kinds = collections.Counter(k['kind'] for k in key)
    line = (f'x3: referee {len(score)} lanes, planted {len(key)} (key lines: ' + ', '.join(f'{k} {n}' for k, n in sorted(kinds.items())) +
            f'), caught {sum(int(s["caught"]) for s in score)}, missed {sum(int(s["missed"]) for s in score)} (score); '
            f'key and score agree on every lane\'s plants: {"yes" if agree else "NO"}')
    return line, agree


def r1(K, root):
    key = tsv(K + '/r1_key.tsv')
    score = tsv(K + '/r1_score.tsv')
    weak = {(w['lane'], w['uid']) for w in tsv(K + '/r1_key_weak.tsv')}
    per = collections.Counter(k['uid'] for k in key)
    hidden, found = sum(int(s['hidden'] or 0) for s in score), sum(int(s['found'] or 0) for s in score)
    spec = importlib.util.spec_from_file_location('check_third', os.path.join(root, 'method/scripts/check_third.py'))
    ct = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(ct)
    prop = collections.defaultdict(list)
    for r in jsonl(os.path.join(root, 'method/checks/third_reading_proposed_all.jsonl')):
        prop[r['lane']].append(r)
    refound = []
    for k in key:      # the rule of scripts/score_third.py: same lane and document, the same page or a neighbour, at least half
        hit = [r for r in prop[k['lane']] if r['doc_id'] == k['doc_id'] and abs(int(r['page']) - int(k['page'])) <= 1   # of the
               and ct.overlap(r['quote'], k['quote']) >= 0.5 and set(r.get('tests') or []) & set(k['tests'].split())]  # shorter
        if hit:                                                                                                      # quotation's words,
            refound.append(k)                                                                                        # a shared test
    agree = hidden == len(key) and found == len(refound) and {s['lane'] for s in score} >= {k['lane'] for k in key}
    line = (f'r1: hidden {len(key)} times (key lines; score {hidden}), {len(per)} distinct passages, {sum(1 for n in per.values() if n == 2)} '
            f'hidden from two lanes, {sum(1 for n in per.values() if n > 2)} from more; found again {found} (score), {len(refound)} by the '
            f'scoring rule re-applied to method/checks/third_reading_proposed_all.jsonl; missed {len(key) - len(refound)}, a share of '
            f'{(len(key) - len(refound)) / len(key):.2f}; {len(weak)} weak controls among the hidden (r1_key_weak.tsv), '
            f'{sum(1 for k in refound if (k["lane"], k["uid"]) in weak)} of them found; key, score and rule agree: {"yes" if agree else "NO"}')
    return line, agree


def fieldcheck(K, root):
    keys = {w: tsv(f'{K}/{w}_key.tsv') for w in ('fw1', 'fw1b', 'a1b')}
    known = {w: [r for r in v if r['planted']] for w, v in keys.items()}
    att = [r for v in known.values() for r in v if r['kind'] == 'attribution']
    exp = collections.Counter(r['expected'] for r in att)
    kinds = collections.Counter(r['kind'] for v in known.values() for r in v)
    res = os.path.join(root, 'method/checks/fieldcheck_results.tsv')
    marked = sum(1 for r in tsv(res) if r['planted']) if os.path.exists(res) else None
    n = sum(len(v) for v in known.values())
    agree = marked is None or marked == n
    line = (f'fieldcheck: known items {n} (' + ', '.join(f'{w} {len(v)}' for w, v in known.items()) + '; ' +
            ', '.join(f'{k} {c}' for k, c in sorted(kinds.items())) + f'); known items of `attribution` by expected value: ' +
            ', '.join(f'{k} {c}' for k, c in sorted(exp.items())) + ('' if 'not_shown' in exp else ', not_shown 0') + '; '
            + f'marked `planted` in method/checks/fieldcheck_results.tsv: {marked}; agree: {"yes" if agree else "NO"}')
    return line, agree


FIGURE_OF = {'georgia_timeline': 'Georgia', 'own_image': 'own image', 'ukraine_timeline': 'Ukraine', 'price_list': 'amounts'}


def figures(K):
    out = []
    for f in sorted(os.listdir(K)):
        if f.startswith('storycheck_') and f.endswith('.tsv'):
            k = tsv(f'{K}/{f}')
            name = f[len('storycheck_'):-4].split('_story_', 1)[-1]
            out.append(f'{FIGURE_OF.get(name, name)} {len({r["n"] for r in k})} lines planted ({len(k)} cells)')
    return 'figures: ' + '; '.join(out), bool(out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('check', choices=['x2', 'x3', 'r1', 'fieldcheck', 'figures', 'all'])
    ap.add_argument('--root', default='.', help='the root of the analysis repository (default: the current folder)')
    a = ap.parse_args()
    K = os.path.join(a.root, 'method/keys')
    if not os.path.isdir(K):
        sys.exit(f'{K}: no such folder (run from the root of the analysis repository, or give --root)')
    ok = True
    for c in (['x2', 'x3', 'r1', 'fieldcheck', 'figures'] if a.check == 'all' else [a.check]):
        line, good = {'x2': lambda: x2(K), 'x3': lambda: x3(K), 'r1': lambda: r1(K, a.root), 'fieldcheck': lambda: fieldcheck(K, a.root),
                      'figures': lambda: figures(K)}[c]()
        print(line)
        ok = ok and good
    sys.exit(0 if ok else 1)


if __name__ == '__main__':
    main()
