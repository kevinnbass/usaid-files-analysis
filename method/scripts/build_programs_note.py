#!/usr/bin/env python3
"""Write the note on programs and their parts for the posted version 2026-12-07a: ERRATA.md and programs_and_parts.tsv, new files
beside that version's frozen outputs (no existing file there is changed; refuses when either exists).

Run:  python3 -I scripts/build_programs_note.py

Why (Kevin, 2026-12-07: "do it", to the supervisor's item that the posted figure of 410 has no note on programs and parts): the
figure of version 2026-12-07a counts programs described as a whole and also each of their named parts, and its footer does not
say so; later versions do. The marks (`umbrella_of`) are those of the activities that version was built from
(data/rows/activities.before-additions-20261207.jsonl); the version's own activity table has no such column.
Every number in the note is counted here; the script stops when the two files do not list the same activities, or when the
figure's elements do carry such a sentence after all.
"""
import csv, json, os, sys

P = '.'
V = P + '/out/versions/2026-12-07a'


def tsv(path):
    return list(csv.DictReader(open(path, newline='', encoding='utf-8'), delimiter='\t'))


def main():
    out_t, out_e = V + '/programs_and_parts.tsv', V + '/ERRATA.md'
    for o in (out_t, out_e):
        if os.path.exists(o):
            sys.exit(f'{o} exists: nothing is overwritten')
    acts = [json.loads(l) for l in open(P + '/data/rows/activities.before-additions-20261207.jsonl', encoding='utf-8')]
    cat = {r['activity_id']: r for r in tsv(V + '/catalogue_activities.tsv')}
    if {a['id'] for a in acts} != set(cat):
        sys.exit('the activities file and the catalogue of 2026-12-07a do not list the same activities')
    for name in ('figure_elements.tsv', 'figure_elements_plain_fit.tsv'):
        text = open(f'{V}/{name}', encoding='utf-8').read()
        if 'named parts' in text or 'programs described as a whole' in text:
            sys.exit(f'{name} of 2026-12-07a does carry a sentence on programs and parts: the note would be wrong')
    plain = {i for i, r in cat.items() if any(r[f'T{n}_fit'] == 'plain' for n in range(1, 7))}
    progs = [a for a in acts if a.get('umbrella_of')]
    parts = {p for a in progs for p in a['umbrella_of']}
    if not parts <= set(cat):
        sys.exit('a named part is not an activity of the catalogue')
    lines = [[a['id'], cat[a['id']]['label'], 'yes' if a['id'] in plain else 'no', p, cat[p]['label'], 'yes' if p in plain else 'no']
             for a in sorted(progs, key=lambda x: x['id']) for p in a['umbrella_of']]
    with open(out_t, 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f, delimiter='\t', lineterminator='\n')
        w.writerow(['program', 'program_label', 'program_is_a_plain_fit', 'part', 'part_label', 'part_is_a_plain_fit']); w.writerows(lines)
    pp = [a['id'] for a in progs if a['id'] in plain]
    pparts = {p for a in progs if a['id'] in plain for p in a['umbrella_of'] if p in plain}
    n, k, m = len(cat), len(progs), len(parts)
    note = f'''# Erratum to the figures of version 2026-12-07a (written 2026-12-07)

The figure of this version (`usaid_files_figure.png`, posted on the morning of December 7, 2026) counts {n} activities. {k} of the {n}
are programs described as a whole (for example a four-country campaign program) whose {m} named parts (for example each country's
campaign) are activities of their own and are counted too. The figure's footer does not say so. Without the {k} programs there would
be {n - k}.

The plain-fit figure of this version (`usaid_files_figure_plain_fit.png`) counts {len(plain)} activities; {len(pp)} of them are such programs,
and {len(pparts)} of their named parts are among the {len(plain)}.

No file of this version is changed. `programs_and_parts.tsv`, beside this note, lists every program with each of its parts
({len(lines)} lines). From version 2026-12-07c on, both figures say this in their footer and the activity table carries the columns
`umbrella_of` and `part_of`.
'''
    with open(out_e, 'w', encoding='utf-8', newline='') as f:
        f.write(note)
    print(f'2026-12-07a: activities {n}; programs {k}; distinct named parts {m}; lines {len(lines)}; without the programs {n - k}; '
          f'plain fits {len(plain)}, programs among them {len(pp)}, their parts among them {len(pparts)}')


if __name__ == '__main__':
    main()
