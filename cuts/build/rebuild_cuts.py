#!/usr/bin/env python3
"""Rebuild every cut table of the analysis repository (cuts/ and versions/*/cuts/) from the two repositories' own tables.

Run (from anywhere):
  python3 -I cuts/build/rebuild_cuts.py --data <root of the data repository> --out <new folder>
Options: --analysis <root of the analysis repository> (default: found by walking up from this script to the folder that holds
`versions/` and `row_tests.tsv`); --data (default: a folder `usaid-files-data` beside the analysis root); --out <new folder>
(default ./rebuilt_cuts; refused if it exists or is a folder of the repository); --version 2026-12-07a|2026-12-07c|all (default all).

This is the compiler's scripts/build_cuts.py (with scripts/build_amounts_v2.py), repackaged: the counting code is the same; what
changed is where the rows come from (below) and that the output goes to a new folder. The route, step by step:
  1. rows      version 2026-12-07c: the data repository's rows.tsv (uid, doc_id, activity code, grade, in the compiler's order)
               joined by uid with the analysis repository's row_tests.tsv (tests, attribution; a row not listed there has no test);
               version 2026-12-07a: build/inputs/rows_2026-12-07a.tsv (the same fields of that version's 4,458 rows, extracted from
               the compiler's rows file whose sha256 the version's pins name; neither repository holds that version's rows)
  2. tests     the row's tests, as above
  3. activities versions/<V>/catalogue_activities.tsv and catalogue_rows.tsv (sha256 checked against build/inputs/pins_<V>.tsv)
  4. cuts      places.tsv (with method/checks/place_mapping.tsv), overlaps.tsv, platforms.tsv, kinds.tsv, CUTS.md; for version c
               also audience.tsv (with method/checks/fieldcheck_attribution.tsv) and amounts.tsv (method/checks/fieldcheck_amounts.tsv),
               then amounts.v2.tsv and ERRATA.md (method/checks/fieldcheck_amount_scope_reader_a.tsv, _reader_b.tsv,
               _supervisor.tsv, _note_corrections.tsv, activities/pairs_kept_apart_or_merged.tsv)
Which rule for which file (the compiler's script changed during 2026-12-07; old copies kept by the compiler as
build_cuts.v1..v3-20261207.py.txt):
  version a  places, overlaps, kinds, platforms.tsv, CUTS.md: company names matched as printed (capitalised), the script of
             11:31-11:37 AM CST (v1); platforms.v2.tsv: names matched whatever their case ("Meta", "FB", "Alphabet" only as
             capitalised), the script of 1:15 PM CST
  version c  every table: the script of 1:15 PM CST (names whatever their case; audience and amounts; the programs sentence)
Not rebuilt here (written by hand by the compiler, not by a script): versions/2026-12-07a/cuts/ERRATA.md, the section "## Check of
these tables" at the end of versions/2026-12-07a/cuts/CUTS.md, and versions/2026-12-07a/cuts/CUTS.v1.md (the first wording of CUTS.md,
from a script that is not kept). CUTS.md names the sha256 of the compiler's rows file (from the pins), which is in neither repository.
Writes <out>/<version>/<file> and prints the totals a checker should find again.
"""
import argparse, collections, csv, hashlib, io, itertools, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
T = ['T1', 'T2', 'T3', 'T4', 'T5', 'T6']
TN = {'T1': 'Asking platforms to remove, restrict or flag content', 'T2': 'Monitoring what people, pages and outlets say',
      'T3': 'Paid or unattributed messaging to shift what audiences believe', 'T4': 'Support to political actors abroad',
      'T5': "Promoting USAID's own image", 'T6': 'Reaching or concerning audiences in the United States'}
G = ['paid for', 'done', 'proposed', 'discussed']
GC = {'A_funded': 'paid for', 'B_done': 'done', 'C_proposed': 'proposed', 'D_discussed': 'discussed'}
# Until 2026-12-07 (1:15 PM CST) company names were matched as printed (capitalised): rule 'as_printed'. Then whatever their case;
# "Meta", "FB" and "Alphabet" only as capitalised (they are also ordinary words or letters): rule 'any_case'.
PLAT = {
    'as_printed': [('Facebook, Instagram, WhatsApp (Meta)', r'\b(Facebook|Meta|Instagram|WhatsApp|FB)\b'), ('Google, YouTube', r'\b(Google|YouTube|Alphabet)\b'),
                   ('Twitter', r'\bTwitter\b'), ('TikTok', r'\bTik ?Tok\b'), ('Telegram', r'\bTelegram\b'), ('Viber', r'\bViber\b'), ('Microsoft', r'\bMicrosoft\b')],
    'any_case': [('Facebook, Instagram, WhatsApp (Meta)', r'(?i:\b(facebook|instagram|whatsapp)\b)|\b(Meta|FB)\b'), ('Google, YouTube', r'(?i:\b(google|youtube)\b)|\bAlphabet\b'),
                 ('Twitter', r'(?i:\btwitter\b)'), ('TikTok', r'(?i:\btik ?tok\b)'), ('Telegram', r'(?i:\btelegram\b)'), ('Viber', r'(?i:\bviber\b)'), ('Microsoft', r'(?i:\bmicrosoft\b)')]}
PLAT_SENTENCE = {'as_printed': "(the row's main quotation, matched as printed)",
                 'any_case': "(the row's main quotation; names matched whatever their case, \"Meta\", \"FB\" and \"Alphabet\" only as capitalised)"}
KIND = {'internal_coordination': "USAID's own councils, guidance, staffing, budgets", 'other': 'Other', 'research_analysis': 'Research and analysis',
        'media_development': 'Support to outlets and journalists', 'platform_policy_engagement': 'Meetings and asks with platform companies about their rules and tools',
        'interagency_coordination': 'Work with other U.S. agencies', 'counter_messaging': 'Counter-messaging and strategic communications',
        'civil_society_support': 'Support to civil-society groups', 'usaid_image_campaign': "Communications about USAID's own reputation",
        'speech_monitoring': 'Monitoring of social media and speech', 'media_literacy': 'Media literacy', 'paid_promotion': 'Ads, boosted posts, influencers',
        'fact_checking': 'Support to fact-checkers', 'platform_request': 'Requests or reports to platforms about specific content',
        'election_support': 'Election support', 'law_or_regulation_support': 'Help to foreign governments on laws about online content or media',
        'congress_or_us_public': 'Congress, U.S. press, U.S. audiences', 'political_actor_support': 'Assistance to parties, candidates, movements'}
SCOPE = {'this_activity': 'this activity', 'part': 'part', 'larger': 'larger program or award', 'unclear': 'unclear'}
csv.field_size_limit(10 ** 9)


def tsv(p):
    with open(p, newline='', encoding='utf-8') as f:
        return list(csv.DictReader(f, delimiter='\t'))


def sha(p):
    with open(p, 'rb') as f:
        return hashlib.sha256(f.read()).hexdigest()


def find_analysis():
    d = HERE
    while True:
        if os.path.isdir(os.path.join(d, 'versions')) and os.path.exists(os.path.join(d, 'row_tests.tsv')):
            return d
        up = os.path.dirname(d)
        if up == d:
            return None
        d = up


def pins(version):
    """(version line, {file: sha256}) from build/inputs/pins_<version>.tsv."""
    line, h = None, {}
    with open(f'{HERE}/inputs/pins_{version}.tsv', encoding='utf-8') as f:
        for l in f:
            if l.startswith('# version:'):
                line = l.split(':', 1)[1].strip()
            elif l.strip() and not l.startswith('#'):
                v, name = l.rstrip('\n').split('\t')[:2]
                h[name] = v
    return line, h


def check_inputs(A):
    """Every file listed in build/INPUTS.tsv as of this pack must have its recorded sha256."""
    bad = []
    for r in tsv(HERE + '/INPUTS.tsv'):
        if r['path'].startswith('cuts/build/inputs/'):
            p = os.path.join(HERE, 'inputs', r['path'][len('cuts/build/inputs/'):])
            if sha(p) != r['sha256']:
                bad.append(r['path'])
    if bad:
        sys.exit('inputs changed since the pack was written: ' + ', '.join(bad))


def load_rows(A, D, version):
    """Step 1 and 2: the adjudicated rows of the version with their tests (list) and attribution."""
    if version == '2026-12-07a':
        rows = tsv(HERE + '/inputs/rows_2026-12-07a.tsv')
        for r in rows:
            r['tests'] = r['tests'].split()
            r['attribution'] = ''
        return rows, HERE + '/inputs/rows_2026-12-07a.tsv'
    rt = {r['uid']: r for r in tsv(A + '/row_tests.tsv')}
    rows = []
    for r in tsv(D + '/rows.tsv'):
        t = rt.get(r['uid'])
        rows.append({'uid': r['uid'], 'doc_id': r['doc_id'], 'activity': r['activity'], 'grade': r['grade'],
                     'tests': t['tests'].split() if t else [], 'attribution': (t['attribution'] if t else '') or ''})
    missing = set(rt) - {r['uid'] for r in rows}
    if missing:
        sys.exit(f'row_tests.tsv names {len(missing)} rows that are not in the data repository\'s rows.tsv')
    return rows, D + '/rows.tsv'


def build_cuts(A, D, version, O, rule, only_platforms=False):
    """The compiler's build_cuts.main for one version, writing into O. With only_platforms, writes platforms.tsv alone (for
    version a's platforms.v2.tsv)."""
    line, pin = pins(version)
    Vd = f'{A}/versions/{version}'
    for f in ('catalogue_activities.tsv', 'catalogue_rows.tsv'):
        if sha(f'{Vd}/{f}') != pin[f]:
            sys.exit(f'{version}/{f}: sha256 differs from the pin; not built')
    acts = tsv(Vd + '/catalogue_activities.tsv'); crow = tsv(Vd + '/catalogue_rows.tsv')
    rows, rows_path = load_rows(A, D, version)
    mp = {r['string_as_recorded']: r for r in tsv(A + '/method/checks/place_mapping.tsv')}
    unmapped = sorted({s.strip() for x in acts for s in x['countries'].split(';') if s.strip() and s.strip() not in mp})
    if unmapped:
        sys.exit(f'{len(unmapped)} place strings have no line in method/checks/place_mapping.tsv: ' + ' | '.join(unmapped))
    os.makedirs(O, exist_ok=True)

    def write(name, header, lines):
        p = f'{O}/{name}'
        if os.path.exists(p):
            sys.exit(f'{p} exists: not overwritten')
        with open(p, 'w', newline='', encoding='utf-8') as f:
            w = csv.writer(f, delimiter='\t', lineterminator='\n'); w.writerow(header); w.writerows(lines)

    has = lambda x, t: bool(x[t + '_grade'])
    n = len(acts)
    # ---- platforms named in the quoted words of rows under T1
    t1 = [x for x in acts if has(x, 'T1')]
    q = collections.defaultdict(str)
    for r in crow:
        if 'T1' in r['tests'].split():
            q[r['activity_id']] += ' ' + r['quote']
    pl = collections.defaultdict(list)
    for x in t1:
        named = [name for name, rx in PLAT[rule] if re.search(rx, q[x['activity_id']])]
        for name in named or ['no company named in the quoted words']:
            pl[name].append(x)
    plines = [[name, len(xs)] + [sum(1 for x in xs if x['T1_grade'] == g) for g in G] for name, xs in sorted(pl.items(), key=lambda kv: (kv[0].startswith('no company'), -len(kv[1])))]
    if only_platforms:
        write('platforms.v2.tsv', ['platform_named', 'activities_under_the_platforms_test'] + [g.replace(' ', '_') for g in G], plines)
        print(f'{version} platforms.v2.tsv (names {rule}): ' + ' · '.join(f'{l[0]} {l[1]}' for l in plines))
        return
    # ---- places
    per = collections.defaultdict(list); kind = {}
    for x in acts:
        strings = {s.strip() for s in x['countries'].split(';') if s.strip()}
        places = set()
        for s in strings:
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
    write('platforms.tsv', ['platform_named', 'activities_under_the_platforms_test'] + [g.replace(' ', '_') for g in G], plines)
    # ---- kinds of activity over all rows
    kc = collections.Counter(r['activity'] for r in rows); kt = collections.Counter(r['activity'] for r in rows if r['tests'])
    klines = [[c, KIND.get(c, c), kc[c], kt[c]] + [sum(1 for r in rows if r['activity'] == c and t in r['tests']) for t in T] + [sum(1 for r in rows if r['activity'] == c and GC[r['grade']] == g) for g in G]
              for c, _ in kc.most_common()]
    klines.append(['ALL', 'All rows', len(rows), sum(1 for r in rows if r['tests'])] + [sum(1 for r in rows if t in r['tests']) for t in T] + [sum(1 for r in rows if GC[r['grade']] == g) for g in G])
    write('kinds.tsv', ['code', 'kind_of_activity', 'rows', 'rows_with_a_test'] + T + [g.replace(' ', '_') for g in G], klines)
    docs_all = len({r['doc_id'] for r in rows}); docs_test = len({r['doc_id'] for r in rows if r['tests']})
    with_additions = 'added_2026_12_07' in (acts[0] if acts else {})
    extra_md, extra_print = extra_tables(A, O, acts, crow, rows, write) if with_additions else ('', [])
    intro = ('Two further readings were under way when these tables were built; the next version will hold more activities, so every count here is\n'
             'a count of this version.') if not with_additions else (
             'This version takes in two further readings made after the first version (the tests a first reader had left undecided, judged\n'
             'by later readers; a third reading of every page) and the field check of `attribution` and printed amounts. Every count here is a\n'
             'count of this version; a third reader still missed about one known passage in five, so the files hold more than any version lists.')
    progs_sentence = ''
    if acts and 'umbrella_of' in acts[0]:     # programs described as a whole and their parts
        n_prog = sum(1 for x in acts if x['umbrella_of'].split())
        n_parts = len({p_ for x in acts for p_ in x['umbrella_of'].split()})
        progs_sentence = (f'\n**Programs and their parts.** {n_prog} of the {n} activities are programs described as a whole (for example a four-country campaign '
                          f'program); their {n_parts} named parts (for example each country\'s campaign) are separate activities and are also counted. Without '
                          f'the {n_prog} programs there would be {n - n_prog}.')
    md = f'''# Cuts of the catalogue: {line}

Built by scripts/build_cuts.py from catalogue_activities.tsv (sha256 {pin["catalogue_activities.tsv"][:16]}), catalogue_rows.tsv
({pin["catalogue_rows.tsv"][:16]}) and the adjudicated rows of the same version ({pin["ROWS"][:16]}).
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
quoted words {PLAT_SENTENCE[rule]} of one of the activity's rows that carry that test. An activity naming two companies is counted under each. This shows
which company the quoted passage names, not what the company did.

## kinds.tsv
Rule: every adjudicated row ({len(rows)} rows in {docs_all} documents; {docs_test} documents have a row with a test) by its activity code (the code
given by the reader who wrote the row: the first reader for most, the auditor for rows the audit added; each row was checked by a
second or third reader). `rows_with_a_test` and T1 to T6 count rows, not activities: the
same activity appears in many rows, so use these for what the files are about, and the catalogue's activity counts for how many
distinct things meet a test.
''' + extra_md
    with open(f'{O}/CUTS.md', 'w', encoding='utf-8') as f:
        f.write(md)
    print(f'{version}: cuts rebuilt in {O} (company names {rule}): activities {n}; place lines {len(lines)} ({n_country_lines} countries and territories; {n_with_country} activities name one; no place named {len(per.get("no place named", []))})')
    print('  top places: ' + ' · '.join(f'{l[0]} {l[2]}' for l in lines[:10]))
    print(f'  overlaps: two or more tests {sum(v for i, v in k.items() if i >= 2)}; by number of tests {dict(sorted(k.items()))}')
    print('  platforms: ' + ' · '.join(f'{l[0]} {l[1]}' for l in plines))
    print(f'  kinds: rows {len(rows)}, with a test {sum(1 for r in rows if r["tests"])}; top ' + ' · '.join(f'{l[0]} {l[2]}' for l in klines[:5]))
    for x in extra_print:
        print('  ' + x)


def extra_tables(A, O, acts, crow, rows, write):
    """audience.tsv and amounts.tsv (version 2026-12-07b on): returns the CUTS.md text and the lines to print."""
    by_uid = {r['uid']: r for r in rows}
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
    fa = {r['uid'] for r in tsv(A + '/method/checks/fieldcheck_attribution.tsv')}
    n_fc = sum(1 for u in t3_rows if u in fa)
    fc = {r['uid']: r for r in tsv(A + '/method/checks/fieldcheck_amounts.tsv')}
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


def amounts_v2(A, C, ver):
    """The compiler's build_amounts_v2.py: <C>/amounts.v2.tsv and <C>/ERRATA.md from <C>/amounts.tsv (here: the rebuilt one)."""
    out, err = C + '/amounts.v2.tsv', C + '/ERRATA.md'
    for p in (out, err):
        if os.path.exists(p):
            sys.exit(p + ' exists: not overwritten')
    M = A + '/method/checks'
    Tt = tsv(C + '/amounts.tsv'); key = lambda r: (r['activity_id'], r['row'], r['amount_as_printed'])
    Ar = {key(r): r for r in tsv(M + '/fieldcheck_amount_scope_reader_a.tsv')}
    Br = {key(r): r for r in tsv(M + '/fieldcheck_amount_scope_reader_b.tsv')}
    S = {key(r): r for r in tsv(M + '/fieldcheck_amount_scope_supervisor.tsv')}
    if len(Ar) != len(Tt) or len(Br) != len(Tt) or set(Ar) != {key(t) for t in Tt} or set(Br) != set(Ar):
        sys.exit('the readers\' tables do not cover exactly the rows of amounts.tsv')
    cols = list(Tt[0].keys())
    F = {r['uid']: r for r in tsv(M + '/fieldcheck_amounts.tsv')}
    new = ['page_of_the_for_words', 'scope_for_the_catalogue_activity', 'scope_decided_by', 'scope_evidence', 'scope_evidence_document', 'scope_evidence_page', 'scope_note']
    FIX = tsv(M + '/fieldcheck_amount_scope_note_corrections.tsv'); fixed = []
    # the compiler read data/rows/merge_decisions.version-<ver>.tsv; the repository holds the same file as activities/pairs_kept_apart_or_merged.tsv
    KEEP = {frozenset((m['id_1'], m['id_2'])) for m in tsv(A + '/activities/pairs_kept_apart_or_merged.tsv') if m['decision'] == 'keep'}

    def other(note, me):
        ids = [i for i in re.findall(r'c\d_\d\d-a\d{3}', note) if i != me]
        return ids[0] if ids else ''
    lines = []; how = collections.Counter(); cnt = collections.Counter(); moved = collections.Counter()
    for t in Tt:
        k = key(t); ra, rb = Ar[k], Br[k]
        if ra['scope_for_the_activity'] == rb['scope_for_the_activity']:
            dec, by, note = ra['scope_for_the_activity'], 'both readers', ra['reason']
        elif k in S:
            dec, by, note = S[k]['decided'], 'the supervisor (the readers differed)', S[k]['reason']
        else:
            sys.exit(f'readers differ and no decision: {k}')
        if dec not in ('own total', 'own, one of several figures', 'part', 'larger', 'rate', 'not a cost of USAID\'s', 'unclear'):
            sys.exit(f'unknown scope {dec!r}')
        src = ra if ra['scope_for_the_activity'] == dec else rb
        how[by] += 1; cnt[dec] += 1; moved[(t['scope'], dec)] += 1
        for fx in FIX:
            if fx['find'] in note and frozenset((t['activity_id'], other(note, t['activity_id']))) not in KEEP:
                note = note.replace(fx['find'], fx['replace']); fixed.append(t['row'])
        lines.append([t[c] for c in cols] + [F[t['row']]['for_page'] or t['page'], dec, by, ' '.join(src['evidence'].split()), src['evidence_document'], src['evidence_page'], ' '.join(note.split())])
    with open(out, 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f, delimiter='\t', lineterminator='\n'); w.writerow(cols + new); w.writerows(lines)
    order = ['own total', 'own, one of several figures', 'part', 'larger', 'rate', 'not a cost of USAID\'s', 'unclear']
    tab = ''.join(f'| {o} | {n} | {d} |\n' for (o, d), n in sorted(moved.items(), key=lambda x: (x[0][0], -x[1])))
    with open(err, 'w', encoding='utf-8') as f:
        f.write(ERRATA_C.format(ver=ver, n=len(Tt), both=how['both readers'], sup=how['the supervisor (the readers differed)'],
                                counts='; '.join(f'{o} {cnt[o]}' for o in order if cnt[o]), tab=tab,
                                other_page=sum(1 for t in Tt if (F[t['row']]['for_page'] or t['page']) != t['page'])))
    print(f'{ver}: amounts.v2.tsv {len(lines)} lines (decided by both readers {how["both readers"]}, by the supervisor {how["the supervisor (the readers differed)"]}); '
          f'notes corrected {len(fixed)}; scope for the catalogue activity: ' + ' · '.join(f'{o} {cnt[o]}' for o in order if cnt[o]))


ERRATA_C = None   # filled below from the compiler's build_amounts_v2.py text


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--analysis', help="root of the analysis repository (default: found from this script's place)")
    ap.add_argument('--data', help='root of the data repository (default: usaid-files-data beside the analysis root)')
    ap.add_argument('--out', default=os.path.join(os.getcwd(), 'rebuilt_cuts'))
    ap.add_argument('--version', default='all', choices=['all', '2026-12-07a', '2026-12-07c'])
    a = ap.parse_args()
    A = os.path.abspath(a.analysis) if a.analysis else find_analysis()
    if not A or not os.path.isdir(A + '/versions'):
        sys.exit('analysis repository not found: give --analysis')
    D = os.path.abspath(a.data) if a.data else os.path.join(os.path.dirname(A), 'usaid-files-data')
    if not os.path.exists(D + '/rows.tsv'):
        sys.exit(f'data repository not found at {D}: give --data')
    O = os.path.abspath(a.out)
    if os.path.exists(O):
        sys.exit(f'{O} exists: give a new folder (nothing is overwritten)')
    if os.path.realpath(O).startswith(os.path.realpath(A) + os.sep):
        sys.exit(f'{O} is inside the analysis repository: give a folder outside it')
    check_inputs(A)
    vs = ['2026-12-07a', '2026-12-07c'] if a.version == 'all' else [a.version]
    for v in vs:
        if v == '2026-12-07a':
            build_cuts(A, D, v, f'{O}/{v}', 'as_printed')
            build_cuts(A, D, v, f'{O}/{v}', 'any_case', only_platforms=True)
        else:
            build_cuts(A, D, v, f'{O}/{v}', 'any_case')
            amounts_v2(A, f'{O}/{v}', v)
    print(f'rebuilt: ' + ', '.join(f'{v}: ' + ' '.join(sorted(os.listdir(f"{O}/{v}"))) for v in vs))


ERRATA_C = '''# Erratum to amounts.tsv of version {ver} (written 2026-12-07)

The column `scope` of `amounts.tsv` says whether a printed amount is the cost of "this activity", of a "part" of it, or the budget of a
"larger program or award". It was judged by two readers who saw one passage at a time, so it is relative to what that PASSAGE records.
The table prints it beside a catalogue activity, which is often the whole program: there a program's own budget can carry "larger
program or award" (for example the Media Program in Ukraine's $75 million) and a sub-budget can carry "this activity". Found when a
figure was being drawn from the table.

`amounts.tsv` is left as built. `amounts.v2.tsv` has the same {n} lines and columns, plus `scope_for_the_catalogue_activity`: the scope
relative to the catalogue activity named on the line, judged again for every line by two more independent readers from all rows of the
activity and the pages ({both} lines the same from both; {sup} decided by the supervisor), with the words of the page that decide it
(`scope_evidence`, its document and page) and a note. Values: `own total` (the budget, award or cost of the activity as a whole),
`own, one of several figures` (of the whole activity but not its total: one funding source, one year's allocation, a figure to date),
`part`, `larger` (the budget of something the activity sits in), `rate` (a recurring cost: per year, per month, per country), `unclear`.

Counts in `amounts.v2.tsv`: {counts}.

| `scope` in amounts.tsv (relative to the passage) | lines | `scope_for_the_catalogue_activity` |
|---|---|---|
{tab}
`amounts.v2.tsv` also has `page_of_the_for_words`: `page` is the page of the row's main quotation, and on {other_page} lines the amount and
the words saying what it is for stand on another page of the same document (the row's second quotation); the new column gives that page.

Still a list, not a total: the same money can stand under two activities (a program and its part; a pair kept apart), and some activities
print two different totals; the notes say where. No sum and no ranking is given.
'''

if __name__ == '__main__':
    main()
