#!/usr/bin/env python3
"""Score the figure's final-check lanes (f1 = the real figure, f1ctl = the control with planted faults).

Run:  python3 -I scripts/score_figcheck.py

For each lane with DONE (its check re-run here): the control's planted elements (data/keys/figcheck_plants.jsonl) are scored
(caught = any verdict but `ok`); every verdict other than `ok` on an element that was not planted, and every other finding, is
written to data/rows/figcheck_findings.tsv for the supervisor's disposition; each lane's own recount is compared with the count
made here from data/rows/activities.jsonl. Prints a summary; writes data/keys/figcheck_score.tsv.
Since the additions of 2026-12-07 (old script score_figcheck.v1-20261207.py.txt): rounds i and j (f1i_01, f1ictl_01, f1ip_01,
f1j_01, f1jp_01) are scored as well; their recount is compared with the current tables, while the lanes of rounds b to h are
compared with the tables they checked (data/rows/activities.before-additions-20261207.jsonl and activity_fit.before-additions-
20261207.tsv). Their scores go to data/keys/figcheck_score_i.tsv; figcheck_score.tsv keeps the earlier rounds and is rewritten
only when its content changes. Round k (version 2026-12-07b; f1k_01, f1kp_01) is compared with the current tables and scored into
figcheck_score_k.tsv; round l (version 2026-12-07c; f1l_01, f1lp_01) into figcheck_score_l.tsv (old script score_figcheck.v3-20261207.py.txt); rounds i and j are no longer recounted against tables that changed after them (old script
score_figcheck.v2-20261207.py.txt).
"""
import collections, csv, json, os, subprocess, sys

P = '.'
LANES = [('f1_01', './lanes_work/f1/f1_01', P + '/out'), ('f1ctl_01', './lanes_work/f1ctl/f1ctl_01', P + '/data/keys/figctl_build'),
         ('f1b_01', './lanes_work/f1b/f1b_01', P + '/out'), ('f1bctl_01', './lanes_work/f1bctl/f1bctl_01', P + '/data/keys/figctl_build_b'),
         ('f1c_01', './lanes_work/f1c/f1c_01', P + '/out'),
         ('f1d_01', './lanes_work/f1d/f1d_01', P + '/out'), ('f1dctl_01', './lanes_work/f1dctl/f1dctl_01', P + '/data/keys/figctl_build_d'),
         ('f1dp_01', './lanes_work/f1dp/f1dp_01', P + '/out'),
         ('f1e_01', './lanes_work/f1e/f1e_01', P + '/out'), ('f1ectl_01', './lanes_work/f1ectl/f1ectl_01', P + '/data/keys/figctl_build_e'),
         ('f1ep_01', './lanes_work/f1ep/f1ep_01', P + '/out'), ('f1hp_01', './lanes_work/f1hp/f1hp_01', P + '/out'),
         ('f1i_01', './lanes_work/f1i/f1i_01', P + '/out'), ('f1ictl_01', './lanes_work/f1ictl/f1ictl_01', P + '/data/keys/figctl_build_i'),
         ('f1ip_01', './lanes_work/f1ip/f1ip_01', P + '/out'),
         ('f1j_01', './lanes_work/f1j/f1j_01', P + '/out'), ('f1jp_01', './lanes_work/f1jp/f1jp_01', P + '/out'),
         ('f1k_01', './lanes_work/f1k/f1k_01', P + '/out'), ('f1kp_01', './lanes_work/f1kp/f1kp_01', P + '/out'),
         ('f1l_01', './lanes_work/f1l/f1l_01', P + '/out'), ('f1lp_01', './lanes_work/f1lp/f1lp_01', P + '/out'),
         ('f1m_01', './lanes_work/f1m/f1m_01', P + '/out'), ('f1mp_01', './lanes_work/f1mp/f1mp_01', P + '/out')]
PLAIN = {'f1c_01', 'f1dp_01', 'f1ep_01', 'f1hp_01', 'f1ip_01', 'f1jp_01', 'f1kp_01', 'f1lp_01', 'f1mp_01'}        # lanes that checked the plain-fit variant
NOW = {'f1m_01', 'f1mp_01'}      # the round on the current tables (version 2026-12-07c, footer with programs and parts)
OLDER_L = {'f1l_01', 'f1lp_01'}   # round l: bytes changed after it; its scores stay in figcheck_score_l.tsv
OLDER_K = {'f1k_01', 'f1kp_01'}   # round k (version 2026-12-07b): its scores stay in figcheck_score_k.tsv
OLDER_I = {'f1i_01', 'f1ictl_01', 'f1ip_01', 'f1j_01', 'f1jp_01'}   # rounds i and j: their scores stay in figcheck_score_i.tsv      # rounds after the additions of 2026-12-07: checked against the current tables
OLD = {'f1_01', 'f1ctl_01'}   # the first round checked the figure as it stood before the final check's corrections


def main():
    plants = collections.defaultdict(dict)
    for kp in ('figcheck_plants.jsonl', 'figcheck_plants_b.jsonl', 'figcheck_plants_d.jsonl', 'figcheck_plants_e.jsonl', 'figcheck_plants_i.jsonl'):
        if os.path.exists(P + '/data/keys/' + kp):
            for l in open(P + '/data/keys/' + kp, encoding='utf-8'):
                k = json.loads(l); plants[k['lane']][k['element']] = k
    fit = {(r['activity_id'], r['test']): r['fit'] for r in csv.DictReader(open(P + '/data/rows/activity_fit.tsv', newline='', encoding='utf-8'), delimiter='\t')} \
        if os.path.exists(P + '/data/rows/activity_fit.tsv') else {}
    truth_all, truth_plain, truth_old = collections.Counter(), collections.Counter(), collections.Counter()
    for l in open(P + '/data/rows/activities.jsonl', encoding='utf-8'):
        x = json.loads(l)
        for t, v in x['tests'].items():
            truth_all[(t, v['grade'])] += 1
            if fit.get((x['id'], t)) == 'plain':
                truth_plain[(t, v['grade'])] += 1
    def counts_of(acts_path, fit_path):
        f2 = {(r['activity_id'], r['test']): r['fit'] for r in csv.DictReader(open(fit_path, newline='', encoding='utf-8'), delimiter='\t')}
        a_, p_ = collections.Counter(), collections.Counter()
        for l in open(acts_path, encoding='utf-8'):
            x = json.loads(l)
            for t, v in x['tests'].items():
                a_[(t, v['grade'])] += 1
                if f2.get((x['id'], t)) == 'plain':
                    p_[(t, v['grade'])] += 1
        return a_, p_
    first_all, first_plain = collections.Counter(), collections.Counter()
    if os.path.exists(P + '/data/rows/activities.before-additions-20261207.jsonl'):
        first_all, first_plain = counts_of(P + '/data/rows/activities.before-additions-20261207.jsonl', P + '/data/rows/activity_fit.before-additions-20261207.tsv')
    old = P + '/data/rows/activities.before-final-check-20261207.jsonl'
    if os.path.exists(old):
        for l in open(old, encoding='utf-8'):
            x = json.loads(l)
            for t, v in x['tests'].items():
                truth_old[(t, v['grade'])] += 1
    findings, score = [], []
    for name, F, build in LANES:
        if not os.path.exists(F + '/DONE'):
            print(f'{name}: not done'); continue
        c = subprocess.run([sys.executable, '-I', P + '/scripts/check_figcheck.py', F], capture_output=True, text=True)
        if c.returncode != 0:
            print(f'{name}: check fails: {c.stdout.strip().splitlines()[-1]}'); continue
        els = {r['element']: r for r in csv.DictReader(open(F + '/given/figure_elements.tsv', newline='', encoding='utf-8'), delimiter='\t')}
        vc, caught, missed = collections.Counter(), [], []
        for l in open(F + '/verdicts.jsonl', encoding='utf-8'):
            if not l.strip():
                continue
            v = json.loads(l)
            vc[v['verdict']] += 1
            k = plants[name].get(v['element'])
            if k:
                (caught if v['verdict'] != 'ok' else missed).append(v['element'] + ' ' + k['kind'])
            if v['verdict'] != 'ok':
                findings.append(dict(lane=name, where=v['element'] + ' ' + els[v['element']]['kind'], planted='yes' if k else '', verdict=v['verdict'],
                                     text=els[v['element']]['text'][:300], why=v.get('why', ''), should_be=str(v.get('should_be', ''))))
        for l in open(F + '/other_findings.jsonl', encoding='utf-8'):
            if l.strip():
                o = json.loads(l)
                findings.append(dict(lane=name, where=o['where'], planted='', verdict='other: ' + o['severity'], text='', why=o['finding'], should_be=''))
        rec = {(r['test'], r['grade']): int(r['count']) for r in csv.DictReader(open(F + '/recount.tsv', newline='', encoding='utf-8'), delimiter='\t')}
        if name in NOW or name in OLDER_I or name in OLDER_K or name in OLDER_L or not first_all:
            truth = truth_plain if name in PLAIN else truth_old if name in OLD else truth_all
        else:
            truth = first_plain if name in PLAIN else truth_old if name in OLD else first_all
        diff = [f'{t} {g}: lane {rec.get((t, g), 0)}, here {n}' for (t, g), n in sorted(truth.items()) if rec.get((t, g), 0) != n]
        diff += [f'{t} {g}: lane {n}, here 0' for (t, g), n in sorted(rec.items()) if n and (t, g) not in truth]
        score.append(dict(lane=name, elements=len(els), planted=len(plants[name]), caught=len(caught), missed=len(missed)))
        print(f'{name}: elements {len(els)}; verdicts ' + ' · '.join(f'{k} {v}' for k, v in vc.most_common())
              + f'; planted {len(plants[name])}: caught {len(caught)}, MISSED {len(missed)} {missed}')
        print(f'   recount against the count made here: ' + ('not compared again: rounds i and j were compared with the tables of their time (equal at 18:12Z and 18:19Z); the closing steps changed them'
                                                            if name in OLDER_I else 'not compared again: round k was compared with version 2026-12-07b (equal at 18:33Z)'
                                                            if name in OLDER_K else 'equal' if not diff else 'DIFFERS: ' + '; '.join(diff)))
        if name in OLDER_L:
            print('   (round l checked bytes that the programs-and-parts sentence then changed; its counts are those of the tables it was given)')
    with open(P + '/data/rows/figcheck_findings.tsv', 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=['lane', 'where', 'planted', 'verdict', 'text', 'why', 'should_be'], delimiter='\t')
        w.writeheader(); w.writerows(findings)
    import io
    for kp, part in (('figcheck_score.tsv', [x for x in score if x['lane'] not in NOW | OLDER_I | OLDER_K | OLDER_L]),
                     ('figcheck_score_i.tsv', [x for x in score if x['lane'] in OLDER_I]), ('figcheck_score_k.tsv', [x for x in score if x['lane'] in OLDER_K]),
                     ('figcheck_score_l.tsv', [x for x in score if x['lane'] in OLDER_L]), ('figcheck_score_m.tsv', [x for x in score if x['lane'] in NOW])):
        if kp != 'figcheck_score.tsv' and not part:
            continue
        buf = io.StringIO(newline='')
        w = csv.DictWriter(buf, fieldnames=['lane', 'elements', 'planted', 'caught', 'missed'], delimiter='\t')
        w.writeheader(); w.writerows(part)
        if (open(P + '/data/keys/' + kp, newline='').read() if os.path.exists(P + '/data/keys/' + kp) else None) != buf.getvalue():
            with open(P + '/data/keys/' + kp, 'w', newline='') as f:
                f.write(buf.getvalue())
    for x in findings:
        if not x['planted']:
            print(f"  FINDING {x['lane']} {x['where']} [{x['verdict']}] {x['why'][:260]}" + (f" || should be: {x['should_be'][:160]}" if x['should_be'] else ''))


if __name__ == '__main__':
    main()
