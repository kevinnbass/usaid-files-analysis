#!/usr/bin/env python3
"""Tables for big-picture cuts of one version of the catalogue: places, overlaps of tests, platforms named, kinds of activity.

Run:  python3 -I scripts/build_cuts.py --dir out/versions/2026-12-07a --rows data/rows/rows_v2.before-additions-20261207.jsonl --pinned data/cuts/pins_2026-12-07a.tsv
      python3 -I scripts/build_cuts.py --dir out --rows data/rows/rows_v2.jsonl          (the current version: needs the gate to pass)

Reads <dir>/catalogue_activities.tsv and catalogue_rows.tsv, the adjudicated rows of the same version, and data/cuts/place_mapping.tsv.
Writes <dir>/cuts/places.tsv, overlaps.tsv, platforms.tsv, kinds.tsv and CUTS.md (the counting rule of each table and its limits);
for a version that holds the field check (rows with `attribution` on every T3 row; data/rows/fieldcheck_amounts.tsv) also audience.tsv
and amounts.tsv (added 2026-12-07 for version 2026-12-07b, docs/waves/CLOSING_BRIEF.md step 7; old script build_cuts.v1-20261207.py.txt);
refuses if <dir>/cuts exists (a built set is never overwritten: move on to a new version or folder name with --out).
A current version is built only while `gap-matrix gate scripts/build_cuts.py` passes. A pinned earlier version (--pinned FILE: lines
`sha256<TAB>file`) is built only when its files still have the recorded sha256: it is a view of an output that passed the gate when
it was built, and CUTS.md says which version it is. Stops when a place string has no line in the mapping.
Every number is computed here; the script prints the totals a checker should find again.
"""
import argparse, collections, csv, hashlib, itertools, json, os, re, subprocess, sys

P = '.'
T = ['T1', 'T2', 'T3', 'T4', 'T5', 'T6']
TN = {'T1': 'Asking platforms to remove, restrict or flag content', 'T2': 'Monitoring what people, pages and outlets say',
      'T3': 'Paid or unattributed messaging to shift what audiences believe', 'T4': 'Support to political actors abroad',
      'T5': "Promoting USAID's own image", 'T6': 'Reaching or concerning audiences in the United States'}
G = ['paid for', 'done', 'proposed', 'discussed']
GC = {'A_funded': 'paid for', 'B_done': 'done', 'C_proposed': 'proposed', 'D_discussed': 'discussed'}
# Company and product names are matched whatever their case; "Meta", "FB" and "Alphabet" only as capitalised (they are also ordinary
# words or letters). Until 2026-12-07 all were matched as capitalised, which left an activity whose quotation prints "facebook" under
# "no company named" (c1_03-a047; found by the independent recount of the cuts of 2026-12-07c).
PLAT = [('Facebook, Instagram, WhatsApp (Meta)', r'(?i:\b(facebook|instagram|whatsapp)\b)|\b(Meta|FB)\b'), ('Google, YouTube', r'(?i:\b(google|youtube)\b)|\bAlphabet\b'),
        ('Twitter', r'(?i:\btwitter\b)'), ('TikTok', r'(?i:\btik ?tok\b)'), ('Telegram', r'(?i:\btelegram\b)'), ('Viber', r'(?i:\bviber\b)'), ('Microsoft', r'(?i:\bmicrosoft\b)')]
KIND = {'internal_coordination': "USAID's own councils, guidance, staffing, budgets", 'other': 'Other', 'research_analysis': 'Research and analysis',
        'media_development': 'Support to outlets and journalists', 'platform_policy_engagement': 'Meetings and asks with platform companies about their rules and tools',
        'interagency_coordination': 'Work with other U.S. agencies', 'counter_messaging': 'Counter-messaging and strategic communications',
        'civil_society_support': 'Support to civil-society groups', 'usaid_image_campaign': "Communications about USAID's own reputation",
        'speech_monitoring': 'Monitoring of social media and speech', 'media_literacy': 'Media literacy', 'paid_promotion': 'Ads, boosted posts, influencers',
        'fact_checking': 'Support to fact-checkers', 'platform_request': 'Requests or reports to platforms about specific content',
        'election_support': 'Election support', 'law_or_regulation_support': 'Help to foreign governments on laws about online content or media',
        'congress_or_us_public': 'Congress, U.S. press, U.S. audiences', 'political_actor_support': 'Assistance to parties, candidates, movements'}


def tsv(p):
    return list(csv.DictReader(open(p, newline='', encoding='utf-8'), delimiter='\t'))


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--dir', required=True); ap.add_argument('--rows', required=True); ap.add_argument('--pinned', default=''); ap.add_argument('--out', default='cuts')
    a = ap.parse_args()
    D = a.dir if a.dir.startswith('/') else f'{P}/{a.dir}'
    rows_path = a.rows if a.rows.startswith('/') else f'{P}/{a.rows}'
    if a.pinned:
        version = 'a pinned earlier version'
        for l in open(a.pinned if a.pinned.startswith('/') else f'{P}/{a.pinned}', encoding='utf-8'):
            if l.strip() and not l.startswith('#'):
                h, f = l.rstrip('\n').split('\t')[:2]
                path = rows_path if f == 'ROWS' else f'{D}/{f}'
                if sha(path) != h:
                    sys.exit(f'{f}: sha256 differs from the pin; not built')
            elif l.startswith('# version:'):
                version = l.split(':', 1)[1].strip()
    else:
        g = subprocess.run(['gap-matrix', 'gate', 'scripts/build_cuts.py', '--project', P], capture_output=True, text=True)
        if g.returncode != 0:
            sys.exit('gap-matrix gate refuses: ' + ' '.join(g.stdout.split())[-300:])
        version = 'the current version'
    O = f'{D}/{a.out}'
    if os.path.exists(O):
        sys.exit(O + ' exists: not overwritten')
    acts = tsv(D + '/catalogue_activities.tsv'); crow = tsv(D + '/catalogue_rows.tsv')
    rows = [json.loads(l) for l in open(rows_path, encoding='utf-8')]
    mp = {r['string_as_recorded']: r for r in tsv(P + '/data/cuts/place_mapping.tsv')}
    unmapped = sorted({s.strip() for x in acts for s in x['countries'].split(';') if s.strip() and s.strip() not in mp})
    if unmapped:              # checked before the folder is made, so a stopped build leaves nothing behind (2026-12-07b)
        sys.exit(f'{len(unmapped)} place strings have no line in data/cuts/place_mapping.tsv: ' + ' | '.join(unmapped))
    os.makedirs(O)

    def write(name, header, lines):
        with open(f'{O}/{name}', 'w', newline='', encoding='utf-8') as f:
            w = csv.writer(f, delimiter='\t', lineterminator='\n'); w.writerow(header); w.writerows(lines)

    has = lambda x, t: bool(x[t + '_grade'])
    n = len(acts)
    # ---- places
    per = collections.defaultdict(list); kind = {}
    for x in acts:
        strings = {s.strip() for s in x['countries'].split(';') if s.strip()}
        places = set()
        for s in strings:
            if s not in mp:
                sys.exit(f'place string {s!r} ({x["activity_id"]}) has no line in data/cuts/place_mapping.tsv')
            m = mp[s]; k = 'country' if m['kind'] == 'part of a country' else m['kind']
            places.add(m['place']); kind[m['place']] = k
        if not places:
            places = {'no place named'}; kind['no place named'] = 'none'
        for p in places:
            per[p].append(x)
    order = {'country': 0, 'territory': 0, 'region': 1, 'group not named by country': 2, 'global': 3, 'none': 4}
    lines = []
    for p in sorted(per, key=lambda p: (order[kind[p]], -len(per[p]), p)):
        xs = per[p]
        lines.append([p, kind[p], len(xs)] + [sum(1 for x in xs if has(x, t)) for t in T] + [sum(1 for x in xs if x['strongest_grade'] == g) for g in G])
    write('places.tsv', ['place', 'kind', 'activities'] + T + [f'strongest_grade_{g.replace(" ", "_")}' for g in G], lines)
    n_country_lines = sum(1 for l in lines if l[1] in ('country', 'territory'))
    n_with_country = sum(1 for x in acts if any(mp[s.strip()]['kind'] in ('country', 'territory', 'part of a country') for s in x['countries'].split(';') if s.strip()))
    # ---- overlaps
    k = collections.Counter(sum(has(x, t) for t in T) for x in acts)
    ol = [['activities with at least one test', '', '', n]] + [[f'activities that meet exactly {i} test' + ('s' if i > 1 else ''), '', '', k[i]] for i in sorted(k)]
    ol.append(['activities that meet two or more tests', '', '', sum(v for i, v in k.items() if i >= 2)])
    for x, y in itertools.combinations(T, 2):
        ol.append(['activities that meet both', TN[x], TN[y], sum(1 for z in acts if has(z, x) and has(z, y))])
    write('overlaps.tsv', ['line', 'test_a', 'test_b', 'activities'], ol)
    # ---- platforms named in the quoted words of rows under T1
    t1 = [x for x in acts if has(x, 'T1')]
    q = collections.defaultdict(str)
    for r in crow:
        if 'T1' in r['tests'].split():
            q[r['activity_id']] += ' ' + r['quote']
    pl = collections.defaultdict(list)
    for x in t1:
        named = [name for name, rx in PLAT if re.search(rx, q[x['activity_id']])]
        for name in named or ['no company named in the quoted words']:
            pl[name].append(x)
    plines = [[name, len(xs)] + [sum(1 for x in xs if x['T1_grade'] == g) for g in G] for name, xs in sorted(pl.items(), key=lambda kv: (kv[0].startswith('no company'), -len(kv[1])))]
    write('platforms.tsv', ['platform_named', 'activities_under_the_platforms_test'] + [g.replace(' ', '_') for g in G], plines)
    # ---- kinds of activity over all rows
    kc = collections.Counter(r['activity'] for r in rows); kt = collections.Counter(r['activity'] for r in rows if r['tests'])
    klines = [[c, KIND.get(c, c), kc[c], kt[c]] + [sum(1 for r in rows if r['activity'] == c and t in r['tests']) for t in T] + [sum(1 for r in rows if r['activity'] == c and GC[r['grade']] == g) for g in G]
              for c, _ in kc.most_common()]
    klines.append(['ALL', 'All rows', len(rows), sum(1 for r in rows if r['tests'])] + [sum(1 for r in rows if t in r['tests']) for t in T] + [sum(1 for r in rows if GC[r['grade']] == g) for g in G])
    write('kinds.tsv', ['code', 'kind_of_activity', 'rows', 'rows_with_a_test'] + T + [g.replace(' ', '_') for g in G], klines)
    docs_all = len({r['doc_id'] for r in rows}); docs_test = len({r['doc_id'] for r in rows if r['tests']})
    with_additions = 'added_2026_12_07' in (acts[0] if acts else {})
    extra_md, extra_print = extra_tables(O, acts, crow, rows, write) if with_additions else ('', [])
    intro = ('Two further readings were under way when these tables were built; the next version will hold more activities, so every count here is\n'
             'a count of this version.') if not with_additions else (
             'This version takes in two further readings made after the first version (the tests a first reader had left undecided, judged\n'
             'by later readers; a third reading of every page) and the field check of `attribution` and printed amounts. Every count here is a\n'
             'count of this version; a third reader still missed about one known passage in five, so the files hold more than any version lists.')
    progs_sentence = ''
    if acts and 'umbrella_of' in acts[0]:     # programs described as a whole and their parts (supervisor, 2026-12-07; old script build_cuts.v2-20261207.py.txt)
        n_prog = sum(1 for x in acts if x['umbrella_of'].split())
        n_parts = len({p_ for x in acts for p_ in x['umbrella_of'].split()})
        progs_sentence = (f'\n**Programs and their parts.** {n_prog} of the {n} activities are programs described as a whole (for example a four-country campaign '
                          f'program); their {n_parts} named parts (for example each country\'s campaign) are separate activities and are also counted. Without '
                          f'the {n_prog} programs there would be {n - n_prog}.')
    md = f'''# Cuts of the catalogue: {version}

Built by scripts/build_cuts.py from catalogue_activities.tsv (sha256 {sha(D + "/catalogue_activities.tsv")[:16]}), catalogue_rows.tsv
({sha(D + "/catalogue_rows.tsv")[:16]}) and the adjudicated rows of the same version ({sha(rows_path)[:16]}).
This version holds {n} activities that meet at least one of the six tests, from {len(rows)} rows ({sum(1 for r in rows if r["tests"])} with a test).
{intro} The administration chose which files to post: nothing here is a share of USAID's work or budget.{progs_sentence}

## places.tsv
Rule: each activity is counted once under every place its rows name (the row field `country`: countries or regions the document
prints as where the activity takes place or whom it concerns), after data/cuts/place_mapping.tsv joins spellings. An activity that
names two countries is counted under each, so the lines add up to more than {n}. Kinds: `country` and `territory` ({n_country_lines} lines;
parts of a country, such as Crimea and Donbas, are counted under the country); `region`; `group not named by country`; `global`;
`none` = no place named ({len(per.get("no place named", []))} activities). {n_with_country} of the {n} activities name at least one country or territory.
Columns T1 to T6: how many of the place's activities meet each test. `strongest_grade_*`: the activity's strongest grade.
Say: "countries named in the quoted passages", "activities documented in the posted files". Do not say: USAID's presence, programs or
spending in a country; regions, "global" and "no place named" are not countries. The United States line holds activities whose rows
say they concern the United States; it is not the same as the U.S.-audiences test.

## overlaps.tsv
Rule: an activity meets a test when the catalogue gives it a grade under that test. "Both": the same activity carries both tests
(not necessarily in the same passage). These rest on the fields that were checked most (two final readers per activity and test{
', or for a test that rests only on passages added after the first version, the two or three readers of each such passage' if with_additions else ''}).

## platforms.tsv
Rule: among the {len(t1)} activities under the platforms test, a company is counted when its name (or a product of it) stands in the
quoted words (the row's main quotation; names matched whatever their case, "Meta", "FB" and "Alphabet" only as capitalised) of one of the activity's rows that carry that test. An activity naming two companies is counted under each. This shows
which company the quoted passage names, not what the company did.

## kinds.tsv
Rule: every adjudicated row ({len(rows)} rows in {docs_all} documents; {docs_test} documents have a row with a test) by its activity code (the code
given by the reader who wrote the row: the first reader for most, the auditor for rows the audit added; each row was checked by a
second or third reader). `rows_with_a_test` and T1 to T6 count rows, not activities: the
same activity appears in many rows, so use these for what the files are about, and the catalogue's activity counts for how many
distinct things meet a test.
''' + extra_md
    open(f'{O}/CUTS.md', 'w', encoding='utf-8').write(md)
    print(f'cuts built in {O} for {version}: activities {n}; place lines {len(lines)} ({n_country_lines} countries and territories; {n_with_country} activities name one; no place named {len(per.get("no place named", []))})')
    print('top places: ' + ' · '.join(f'{l[0]} {l[2]}' for l in lines[:10]))
    print(f'overlaps: two or more tests {sum(v for i, v in k.items() if i >= 2)}; by number of tests {dict(sorted(k.items()))}')
    print('platforms: ' + ' · '.join(f'{l[0]} {l[1]}' for l in plines))
    print(f'kinds: rows {len(rows)}, with a test {sum(1 for r in rows if r["tests"])}; top ' + ' · '.join(f'{l[0]} {l[2]}' for l in klines[:5]))
    for line in extra_print:
        print(line)


SCOPE = {'this_activity': 'this activity', 'part': 'part', 'larger': 'larger program or award', 'unclear': 'unclear'}


def extra_tables(O, acts, crow, rows, write):
    """audience.tsv and amounts.tsv (version 2026-12-07b on): returns the CUTS.md text and the lines to print."""
    by_uid = {r['uid']: r for r in rows}
    # ---- audience: activities under the messaging test by what their T3 rows' attribution says
    t3 = [x for x in acts if x['T3_grade']]
    att = collections.defaultdict(set)
    for r in crow:
        if 'T3' in r['tests'].split():
            att[r['activity_id']].add(by_uid[r['row']].get('attribution') or '')
    line_of = lambda i: 'told' if 'shown' in att[i] else 'said to be hidden' if 'not_shown' in att[i] else 'not stated'
    alines = []
    for ln in ('told', 'said to be hidden', 'not stated'):
        xs = [x for x in t3 if line_of(x['activity_id']) == ln]
        alines.append([ln, len(xs)] + [sum(1 for x in xs if x['T3_grade'] == g) for g in G])
    alines.append(['all activities under the messaging test', len(t3)] + [sum(1 for x in t3 if x['T3_grade'] == g) for g in G])
    write('audience.tsv', ['line', 'activities'] + [g.replace(' ', '_') for g in G], alines)
    t3_rows = [r['row'] for r in crow if 'T3' in r['tests'].split()]
    n_rows_t3 = len(t3_rows)
    fa = {r['uid'] for r in tsv(P + '/data/rows/fieldcheck_attribution.tsv')} if os.path.exists(P + '/data/rows/fieldcheck_attribution.tsv') else set()
    n_fc = sum(1 for u in t3_rows if u in fa)
    # ---- amounts: rows with a test and a printed amount that the field check judged
    fc = {r['uid']: r for r in tsv(P + '/data/rows/fieldcheck_amounts.tsv')}
    label = {x['activity_id']: x['label'] for x in acts}
    mlines, left_out = [], []
    for r in crow:
        f = fc.get(r['row'])
        if not f:
            continue
        if f['stands'] != 'yes':
            left_out.append(r['row']); continue
        mlines.append([r['activity_id'], label[r['activity_id']], r['row'], r['document_title'], r['page'], r['amount_printed'], ' '.join(f['for_words'].split()),
                       SCOPE.get(f['scope'], f['scope']), r['grade'], r['tests']])
    write('amounts.tsv', ['activity_id', 'label', 'row', 'document_title', 'page', 'amount_as_printed', 'what_the_document_says_it_is_for', 'scope', 'grade', 'tests'], mlines)
    sc = collections.Counter(l[7] for l in mlines)
    md = f'''
## audience.tsv
Rule: the {len(t3)} activities under the messaging test (T3), by what the `attribution` field of their rows that carry T3 says
({n_rows_t3} such rows; {n_fc} of them were read for it by two readers of the field check, waves fw1 and fw1b, a third where they
differed; for the other {n_rows_t3 - n_fc}, rows that gained T3 at the doubt check, it is what that check's readers gave): `told` when
any of those rows is `shown` (the audience is told USAID or the U.S. government is behind the messaging); `said to be hidden` when any
is `not_shown` (the document says or plans that the audience is not told) and none is `shown`; else `not stated`. Columns: the
activity's strongest grade under T3. The line between `told` and `not stated` is a reader's judgment of what the page says; `not
stated` means the page does not say, not that the audience was kept from knowing.

## amounts.tsv
Rule: one line per row with a test whose printed amount the field check judged to stand on its page ({len(mlines)} rows; {len(left_out)} more,
whose amount the readers did not find as printed, are left out: {", ".join(left_out) or "none"}): the activity, the row, the document and
page, the amount as printed, the document's own words for what it is for, and the readers' scope: `this activity` ({sc["this activity"]}),
`part` of it ({sc["part"]}), the budget of a `larger program or award` the activity sits in ({sc["larger program or award"]}), `unclear`
({sc["unclear"]}). A list, not a total: amounts are of different kinds and years; lines marked larger are the budget of a program or award
the activity sits in. No sum and no ranking is given.
'''
    out = ['audience (T3 activities): ' + ' · '.join(f'{l[0]} {l[1]}' for l in alines),
           f'amounts: rows {len(mlines)} (left out, not standing as printed: {len(left_out)}); scope ' + ' · '.join(f'{k} {v}' for k, v in sc.most_common())]
    return md, out


if __name__ == '__main__':
    main()
