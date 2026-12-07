#!/usr/bin/env python3
"""Build the catalogue from checked tables only.

Run:  python3 -I scripts/build_catalogue.py [--draft] [--out DIR]

Reads data/rows/activities.jsonl (distinct activities that meet at least one of Kevin's six tests), data/rows/rows_v2.jsonl
(the adjudicated rows), data/record/official_listing.tsv and data/awards/awards_verified.tsv. Writes
  <out>/catalogue_activities.tsv  one line per activity: label, tests with the strongest grade for each, places, counterparts,
                                  documents, amounts and award numbers as printed, where its quotations stand
  <out>/catalogue_rows.tsv        one line per row behind those activities: document title and address on usaid.gov, page,
                                  exact quotation, grade, tests, how the row was settled
  <out>/CATALOGUE.md              the same for reading: by test, strongest evidence first, one quotation per activity
  <out>/catalogue_awards.tsv      the award numbers the files print, with the regulator's record (whole award, not the part
                                  the files discuss)
Refuses while `gap-matrix gate scripts/build_catalogue.py` fails or merge decisions are pending, unless --draft (stamped).
Changed for the additions of 2026-12-07 (old script build_catalogue.v1-20261207.py.txt): an activity-and-test pair whose fit comes
from the readers of added passages (data/rows/activity_fit.tsv, source `added rows:`) is described as such; catalogue_activities.tsv
has a last column `added_2026_12_07` (`new activity`, `gained rows` or empty).
Programs and their parts (supervisor, 2026-12-07; old script build_catalogue.v2-20261207.py.txt): an activity whose consolidator listed
other activities as its country instances or parts (`umbrella_of`; ids a merge folded into another activity are followed to it) is a
program described as a whole; its parts are activities of their own and are counted too. catalogue_activities.tsv gains the columns
`umbrella_of` (its parts' ids) and `part_of` (the programs it is a part of); CATALOGUE.md says so at each such program and, in its
introduction, how many there are.
"""
import argparse, collections, csv, json, os, subprocess, sys, urllib.parse

P = '.'
GRADES = ['A_funded', 'B_done', 'C_proposed', 'D_discussed']
GW = {'A_funded': 'paid for', 'B_done': 'done', 'C_proposed': 'proposed', 'D_discussed': 'discussed'}
TESTS = {'T1': 'Asking platforms to remove, restrict or flag content',
         'T2': 'Monitoring what people, pages and outlets say',
         'T3': 'Paid or unattributed messaging to shift what audiences believe',
         'T4': 'Support to political actors abroad',
         'T5': "Promoting USAID's own image",
         'T6': 'Reaching or concerning audiences in the United States'}


def umbrella(acts):
    """{program id: set of its parts' ids}, {part id: set of program ids}: the parts an activity's `umbrella_of` names, an id that a
    merge (data/rows/merge_decisions.tsv) folded into another activity followed to that activity, kept when it is an activity listed."""
    ids = {x['id'] for x in acts}
    fold = {}
    mp = P + '/data/rows/merge_decisions.tsv'
    if os.path.exists(mp):
        for r in csv.DictReader(open(mp, newline='', encoding='utf-8'), delimiter='\t'):
            if r['decision'] == 'merge':
                fold[r['id_2']] = r['id_1']
    parts_of, part_of = {}, collections.defaultdict(set)
    for x in acts:
        ps = set()
        for u in x.get('umbrella_of') or []:
            seen = set()
            while u not in ids and u in fold and u not in seen:
                seen.add(u); u = fold[u]
            if u in ids and u != x['id']:
                ps.add(u)
        if ps:
            parts_of[x['id']] = ps
            for p_ in ps:
                part_of[p_].add(x['id'])
    return parts_of, part_of


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--draft', action='store_true')
    ap.add_argument('--out', default=P + '/out')
    a = ap.parse_args()
    problems = []
    g = subprocess.run(['gap-matrix', 'gate', 'scripts/build_catalogue.py', '--project', P], capture_output=True, text=True)
    if g.returncode != 0:
        problems.append('gap-matrix gate refuses')
    rv = P + '/data/rows/merge_review.tsv'
    if os.path.exists(rv):
        und = sum(1 for r in csv.DictReader(open(rv, newline='', encoding='utf-8'), delimiter='\t') if not r['decision'])
        if und:
            problems.append(f'{und} pairs of activities await a merge decision')
    if problems and not a.draft:
        sys.exit('catalogue not built: ' + '; '.join(problems))
    stamp = ('DRAFT (' + '; '.join(problems) + ')') if problems else 'final'
    listing = {r['id']: r for r in csv.DictReader(open(P + '/data/record/official_listing.tsv', newline=''), delimiter='\t')}
    rows = {}
    for l in open(P + '/data/rows/rows_v2.jsonl', encoding='utf-8'):
        r = json.loads(l); rows[r['uid']] = r
    acts = [json.loads(l) for l in open(P + '/data/rows/activities.jsonl', encoding='utf-8')]
    acts = [x for x in acts if x['tests']]
    # the final check's judgment of every activity under every test (scripts/build_fit.py)
    fit = {}
    fp = P + '/data/rows/activity_fit.tsv'
    if os.path.exists(fp):
        fit = {(r['activity_id'], r['test']): r for r in csv.DictReader(open(fp, newline='', encoding='utf-8'), delimiter='\t')}
    unsettled = [(x['id'], t) for x in acts for t in x['tests'] if (fit.get((x['id'], t)) or {}).get('fit') not in ('plain', 'strained', 'split')]
    if unsettled and not a.draft:
        sys.exit(f'catalogue not built: {len(unsettled)} activity-and-test pairs have no settled final-check judgment (scripts/build_fit.py)')
    if unsettled:
        stamp = 'DRAFT (' + f'{len(unsettled)} activity-and-test pairs have no final-check judgment' + ')'
    fit_of = lambda x, t: (fit.get((x['id'], t)) or {}).get('fit', '')
    added_fit = lambda x, t: (fit.get((x['id'], t)) or {}).get('source', '').startswith('added rows:')
    added_col = lambda x: 'new activity' if x.get('added_in') else 'gained rows' if x.get('members_added') else ''
    n_added_pairs = sum(1 for x in acts for t in x['tests'] if added_fit(x, t))
    n_pairs = sum(len(x['tests']) for x in acts)
    n_strained = sum(1 for x in acts for t in x['tests'] if fit_of(x, t) == 'strained')
    n_split = sum(1 for x in acts for t in x['tests'] if fit_of(x, t) == 'split')
    n_plain_acts = sum(1 for x in acts if any(fit_of(x, t) == 'plain' for t in x['tests']))
    rank = lambda x: (GRADES.index(x['grade']), -len(x['documents']), -x['rows'])
    acts.sort(key=rank)
    parts_of, part_of = umbrella(acts)
    n_prog, n_parts = len([i for i in parts_of if parts_of[i]]), len({p for ps in parts_of.values() for p in ps})
    os.makedirs(a.out, exist_ok=True)

    def address(doc):
        return 'https://www.usaid.gov/files/' + urllib.parse.quote(listing[doc]['filename'])
    with open(a.out + '/catalogue_activities.tsv', 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f, delimiter='\t')
        w.writerow(['activity_id', 'label', 'strongest_grade'] + [f'{t}_grade' for t in TESTS] + [f'{t}_fit' for t in TESTS] + ['countries', 'counterparts', 'usaid_units', 'documents',
                    'rows', 'amounts_printed', 'awards_printed', 'attribution_of_messaging', 'quotations_stand_in', 'merge_status', 'build', 'added_2026_12_07', 'umbrella_of', 'part_of'])
        for x in acts:
            w.writerow([x['id'], x['label'], GW[x['grade']]] + [GW[x['tests'][t]['grade']] if t in x['tests'] else '' for t in TESTS]
                       + [fit_of(x, t) if t in x['tests'] else '' for t in TESTS]
                       + ['; '.join(x['countries']), '; '.join(x['counterparts']), '; '.join(x['units']), len(x['documents']), x['rows'],
                          '; '.join(sorted({am for am, _ in x['amounts']})), '; '.join(x['awards']),
                          '; '.join(f'{k} {v}' for k, v in x['attribution'].items() if k), '; '.join(f'{k} {v}' for k, v in x['sources'].items()),
                          x['merge_status'], stamp, added_col(x), ' '.join(sorted(parts_of.get(x['id'], []))), ' '.join(sorted(part_of.get(x['id'], [])))])
    with open(a.out + '/catalogue_rows.tsv', 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f, delimiter='\t')
        w.writerow(['activity_id', 'row', 'document', 'document_title', 'type_on_usaid_gov', 'address', 'page', 'quote', 'what', 'grade', 'tests',
                    'country', 'counterpart', 'amount_printed', 'award_printed', 'doc_status', 'settled'])
        for x in acts:
            for u in x['members']:
                r = rows[u]
                L = listing[r['doc_id']]
                w.writerow([x['id'], u, r['doc_id'], L['title'], L['type_on_page'], address(r['doc_id']), r['page'], r['quote'], r['what'], GW[r['grade']],
                            ' '.join(r['tests']), r['country'], r['counterpart'], r['amount_printed'], r['award_printed'], r['doc_status'], r['status']])
    av = P + '/data/awards/awards_verified.tsv'
    if os.path.exists(av):
        cited = collections.Counter()
        for r in rows.values():
            for part in (r.get('award_printed') or '').replace('/', ' ').replace(',', ' ').split():
                cited[part.replace('-', '').upper()] += 1
        with open(a.out + '/catalogue_awards.tsv', 'w', newline='', encoding='utf-8') as f:
            w = csv.writer(f, delimiter='\t')
            w.writerow(['award_id', 'rows_citing_it', 'recipient', 'type', 'start', 'end', 'total_obligation_whole_award', 'description', 'regulator_record_saved'])
            for r in csv.DictReader(open(av, newline='', encoding='utf-8'), delimiter='\t'):
                if r['status'] == 'saved':
                    w.writerow([r['award_id'], cited.get(r['award_id'].replace('-', '').upper(), ''), r['recipient'], r['type'], r['start'], r['end'],
                                r['total_obligation'], r['description'], r['saved']])
    md = [f'# USAID Files: catalogue of activities that meet at least one of six tests ({stamp})', '',
          f'{len(acts)} distinct activities, grouped from {sum(x["rows"] for x in acts)} quoted passages in {len({d for x in acts for d in x["documents"]})} of the '
          f'{len(listing)} files posted on usaid.gov as the "USAID Files" in late November and early December 2026. An activity that meets two tests appears under both.',
          'Grades say how firmly the documents show the activity: **paid for** (the document shows USAID funding: an award, an amount, a purchase, a named grantee, '
          'or it presents the work as USAID\'s own program), **done** (staff shown doing it, or reported as done or under way, no funding shown), '
          '**proposed** (a plan, draft, recommendation or funding request), **discussed** (raised or briefed, no USAID action shown).',
          'The administration chose which files to post: nothing here is a share of USAID\'s work or budget.',
          f'Fit: after the tables were built, two independent readers each checked every activity under every test against the pages. Passages added after that first count '
          f'(tests a first reader had left undecided that two or three later readers found on the page, and passages a third reader found that two auditors accepted) '
          f'bring their own readers\' judgments: an entry that rests only on them ({n_added_pairs} of the {n_pairs}) is a plain fit when every reader of at least one of its '
          f'passages found it plain, strained when every reader of every one of them found it strained, and split otherwise. '
          f'Of the {n_pairs} entries, all readers judged {n_strained} a *strained fit* (the test is met only on a stretched reading, or the activity is routine) and some of them judged {n_split} more so; '
          f'these are marked below with the reason given. For {n_plain_acts} of the {len(acts)} activities the readers found a plain fit to at least one test.',
          f'Programs and their parts: {n_prog} of the {len(acts)} activities are programs described as a whole whose {n_parts} named parts (for example each '
          f'country\'s campaign) are activities of their own and are counted too; without the {n_prog} programs there would be {len(acts) - n_prog}.', '']
    for t, name in TESTS.items():
        mine = [x for x in acts if t in x['tests']]
        mine.sort(key=lambda x: (GRADES.index(x['tests'][t]['grade']), -len(x['documents']), -x['rows']))
        c = collections.Counter(x['tests'][t]['grade'] for x in mine)
        ns = sum(1 for x in mine if fit_of(x, t) == 'strained')
        n1 = sum(1 for x in mine if fit_of(x, t) == 'split')
        md += [f'## {name}', '', f'{len(mine)} activities: ' + ', '.join(f'{c[gr]} {GW[gr]}' for gr in GRADES if c[gr])
               + f'. Called a strained fit by all their readers: {ns}; by some of them: {n1}.', '']
        for x in mine:
            r = rows[x['tests'][t]['rows_at_grade'][0]]
            L = listing[r['doc_id']]
            place = '; '.join(x['countries'][:4]) or 'no place named'
            amt = ('; amounts printed: ' + ', '.join(sorted({am for am, _ in x['amounts']})[:3])) if x['amounts'] else ''
            md.append(f'- **{x["label"]}** ({GW[x["tests"][t]["grade"]]}; {place}; {len(x["documents"])} document{"s" if len(x["documents"]) != 1 else ""}{amt})  ')
            md.append(f'  "{" ".join(r["quote"].split())}" ({L["title"]}, p. {r["page"]}, [{L["type_on_page"]}]({address(r["doc_id"])}))'
                      + ((f'  \n  *Strained fit (all readers of the added passages): {fit[(x["id"], t)]["why"].rstrip(".")}.*' if added_fit(x, t) else
                          f'  \n  *Strained fit (both final readers): {fit[(x["id"], t)]["why"].rstrip(".")}.*') if fit_of(x, t) == 'strained' else
                         (f'  \n  *Strained fit for some readers of the added passages: {fit[(x["id"], t)]["why"].rstrip(".")}.*' if added_fit(x, t) else
                          f'  \n  *Strained fit in one of two final readings: {fit[(x["id"], t)]["why"].rstrip(".")}.*') if fit_of(x, t) == 'split' else '')
                      + (f'  \n  A program described as a whole; its parts are listed separately: {", ".join(sorted(parts_of[x["id"]]))}' if parts_of.get(x['id']) else ''))
        md.append('')
    open(a.out + '/CATALOGUE.md', 'w', encoding='utf-8').write('\n'.join(md) + '\n')
    print(f'catalogue built ({stamp}): activities {len(acts)}; rows {sum(x["rows"] for x in acts)}')


if __name__ == '__main__':
    main()
