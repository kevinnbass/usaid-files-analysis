#!/usr/bin/env python3
"""recount_checks.py: recounts, from the files in this folder alone, what the three audits of the Samantha Power cards found
(power-v8, power-v9 and power-v10; only power-v10 is published as pictures). Changes nothing; needs only Python 3.

Run:  python3 -I -B posted/power_cards/checks/recount_checks.py

Each audit gave the card set to three lanes, AI models working apart: two clean lanes (pcN_01 and pcNb_01) and one control lane
(pcNctl_01) whose copy carried six planted faults; no lane saw the key. A lane judged every element (ok, wrong, unsupported,
overstates, cannot_check; act_reading yes when the element reads a request, plan or prepared text as an act) and recounted every
number. The scorer (the project's scripts/score_personcard.py) wrote:
  cardcheck_findings.<build>.tsv     every verdict other than ok, every act_reading yes, and every other finding, one line each;
  personcard_score_<build>.tsv       per lane: elements, planted, caught, missed, and recount_differs (its recount against the build);
  personcard_plants_<build>.jsonl    the planted faults (the key), one line each;
and the supervisor wrote one line per finding not on a planted element into cardcheck_dispositions.tsv.
cardcheck_findings.pack.tsv holds, in the same columns, a finding made after the audits (by the pack's builder); it is counted
apart from the audits, and its disposition line is matched like the others.
For each audit this prints, per lane: elements given; findings on elements by verdict; act_reading yes; other findings; planted
faults, how many a finding on the planted element shows (caught = a verdict other than ok, or act_reading yes), and whether that
agrees with the score file. Then: findings with and without a disposition line, and the dispositions by kind. recount_differs is
printed from the score file; it cannot be recounted here, since the lanes' recount.tsv files stay in their lane folders.
Last line: RECOUNT AGREES, or RECOUNT DIFFERS and where.
"""
import collections, csv, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
BUILDS = ['power-v8', 'power-v9', 'power-v10']
csv.field_size_limit(10 ** 9)


def tsv(name):
    return list(csv.DictReader(open(os.path.join(HERE, name), newline='', encoding='utf-8'), delimiter='\t'))


def main():
    bad = []
    disp = {d['finding_id']: d for d in tsv('cardcheck_dispositions.tsv')}
    used = set()
    for b in BUILDS:
        findings = tsv(f'cardcheck_findings.{b}.tsv')
        score = {s['lane']: s for s in tsv(f'personcard_score_{b}.tsv')}
        plants = collections.defaultdict(dict)
        for l in open(os.path.join(HERE, f'personcard_plants_{b}.jsonl'), encoding='utf-8'):
            if l.strip():
                k = json.loads(l)
                plants[k['lane']][k['element']] = k
        print(f'{b}: {len(findings)} findings from {len(score)} lanes')
        for lane, s in score.items():
            mine = [f for f in findings if f['lane'] == lane]
            on_el = [f for f in mine if f['kind'] != 'other']
            verdicts = collections.Counter(f['verdict'] for f in on_el if f['verdict'] != 'ok')
            ok = int(s['elements']) - sum(verdicts.values())
            act = sum(1 for f in on_el if f['act_reading'] == 'yes')
            other = len(mine) - len(on_el)
            pl = plants.get(lane, {})
            hit = {f['element'] for f in on_el if f['verdict'] != 'ok' or f['act_reading'] == 'yes'}
            caught = [e for e in pl if e in hit]
            marked = {f['element'] for f in on_el if f['planted'] == 'yes'}
            line = (f'  {lane}: {s["elements"]} elements; verdicts ok {ok}'
                    + ''.join(f', {k} {v}' for k, v in sorted(verdicts.items())) + f'; act_reading yes {act}; other findings {other}')
            if pl:
                line += f'; planted {len(pl)}: caught {len(caught)}, missed {len(pl) - len(caught)}'
            line += f'; recount_differs {s["recount_differs"]} (score file)'
            print(line)
            if (int(s['planted']), int(s['caught']), int(s['missed'])) != (len(pl), len(caught), len(pl) - len(caught)):
                bad.append(f'{b} {lane}: the score file says planted {s["planted"]} caught {s["caught"]} missed {s["missed"]}')
            if marked != set(pl):
                bad.append(f'{b} {lane}: findings marked planted {sorted(marked)} are not the key {sorted(pl)}')
            for e in pl:
                if e not in caught:
                    print(f'    MISSED {e} ({pl[e]["plant"]})')
        with_d = [f for f in findings if f['finding_id'] in disp]
        planted = [f for f in findings if f['planted'] == 'yes']
        open_ = [f for f in findings if f['finding_id'] not in disp and f['planted'] != 'yes']
        used |= {f['finding_id'] for f in with_d}
        kinds = collections.Counter(disp[f['finding_id']]['disposition'] for f in with_d)
        print(f'  findings {len(findings)}: on planted elements {len(planted)}; with a disposition line {len(with_d)} ('
              + ', '.join(f'{k} {v}' for k, v in sorted(kinds.items())) + f'); without one, planted ones excepted, {len(open_)}')
        if open_:
            bad.append(f'{b}: {len(open_)} findings lack a disposition line: ' + ' '.join(f['finding_id'] for f in open_[:8]))
    if os.path.exists(os.path.join(HERE, 'cardcheck_findings.pack.tsv')):      # a finding made after the audits (repofigs3)
        extra = tsv('cardcheck_findings.pack.tsv')
        with_d = [f for f in extra if f['finding_id'] in disp]
        used |= {f['finding_id'] for f in with_d}
        kinds = collections.Counter(disp[f['finding_id']]['disposition'] for f in with_d)
        print(f'found after the audits: {len(extra)} finding{"" if len(extra) == 1 else "s"} ({"; ".join(sorted({f["lane"] for f in extra}))}); '
              f'with a disposition line {len(with_d)} (' + ', '.join(f'{k} {v}' for k, v in sorted(kinds.items())) + ')')
        if len(with_d) != len(extra):
            bad.append(f'{len(extra) - len(with_d)} findings of cardcheck_findings.pack.tsv lack a disposition line')
    stray = sorted(set(disp) - used)
    print(f'disposition lines {len(disp)}; for no finding in these files: {len(stray)}')
    if stray:
        bad.append(f'disposition lines for no finding: {stray[:8]}')
    for x in bad:
        print('  DIFFERS', x)
    print('RECOUNT AGREES' if not bad else f'RECOUNT DIFFERS ({len(bad)})')
    return 0 if not bad else 1


if __name__ == '__main__':
    sys.exit(main())
