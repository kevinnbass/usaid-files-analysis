#!/usr/bin/env python3
"""Build the two lanes of the figure's final check (contract figcheck-v1).

Run:  python3 -I scripts/make_figcheck_lanes.py [--round b|d|e|i|j] [--variant plain]

  ./lanes_work/f1/f1_01        audits the figure as built in out/ (element by element).
  ./lanes_work/f1ctl/f1ctl_01  the control: same brief, same files, but its figure was built with faults planted on
                                            purpose (build_figure.py --plant). Its catch rate shows what the check can see.
The planted faults are written to data/keys/figcheck_plant.json; the key (which elements differ from the real build, and their
true text) to data/keys/figcheck_plants.jsonl. Both stay out of the lanes, as does the control build (data/keys/figctl_build).
The two lanes sit under different parents so that neither can read the other (scripts/driver_lane.sh hides the other parent).
A lane folder that exists is left as it is.
--round b builds a second pair (f1b/f1b_01, f1bctl/f1bctl_01) from the figure as it stands after corrections, with a different
set of planted faults (keys: figcheck_plant_b.json, figcheck_plants_b.jsonl; control build figctl_build_b).
--variant plain builds one lane (f1c/f1c_01) for the plain-fit variant of the figure (out/usaid_files_figure_plain_fit.png);
it has no control of its own: the round's control lane runs the same brief on the same engine.
--round i (2026-12-07, after the additions; old script make_figcheck_lanes.v1-20261207.py.txt): the main figure (f1i/f1i_01), a
control with 13 other altered elements (f1ictl/f1ictl_01; keys figcheck_plant_i.json, figcheck_plants_i.jsonl; control build
figctl_build_i), and with --variant plain the plain-fit variant (f1ip/f1ip_01). --round j builds only the one real lane (f1j/f1j_01,
or f1jp/f1jp_01 with --variant plain) on the final bytes after a correction of round i, with no control. --round k: the same
for version 2026-12-07b's final bytes (f1k_01, f1kp_01), whose elements differ from round j's only in the plain title and counts;
--round l: the same for version 2026-12-07c (f1l_01, f1lp_01); --round m: the same after the footer gained the sentence on programs
and their parts (f1m_01, f1mp_01).
"""
import argparse, collections, csv, gzip, html, json, os, re, shutil, subprocess, sys, urllib.parse

P = '.'
LANES = './lanes_work'
BASE = LANES + '/b1_baseline'

BRIEF = '''# Figure final-check lane {name} (contract figcheck-v1; supervisor: the project session)

Your folder: `{F}/`. You write only inside it and read nothing outside it. You launch no lane, use no web, no Grok, run no OCR
program, contact nobody, delete nothing, and never run from `~/.claude`.

## Why
A figure has been built from a table of quoted passages taken from 459 files that usaid.gov posted as the "USAID Files". Before
anyone relies on it, every element of the figure is checked by someone who did not build it. You are that check.
**The supervisor may have altered elements of the figure on purpose** (a number, a word inside a quotation, a sentence). You are
not told whether, which or how many. A lane that passes an altered element is reported by name. The figure's own table is a
claim, not a source: recount from the tables of rows, and read the pages.

## What you are given (`given/`)
| file | what it is |
|---|---|
| `figure.png`, `tiles/` | the figure, and the same image cut into six overlapping pieces at full size (read these for the small print) |
| `figure_elements.tsv` | every piece of text in the figure, in drawing order: `element`, `kind`, `text`. Ids and kinds are for you; they are not printed in the figure |
| `figure_table.tsv` | the builder's own table of the numbers drawn (a claim) |
| `tables/activities.jsonl` | the distinct activities. `tests` maps a test code to `grade` (the strongest grade among the activity's rows that carry the test), `rows_at_grade` and `rows`; `members` are row uids; `amounts` are amounts the documents print |
| `tables/rows_tests.jsonl` | the passages (rows) that carry a test: `uid`, `doc_id`, `page`, `quote`, `quote2`, `grade`, `tests`, `amount_printed`, `status` and more |
| `tables/merge_decisions.tsv` | pairs of activities that may be one: `merge` = merged, `keep` = kept apart as doubtful |
| `tables/activity_fit.tsv` | for every activity under every test it carries, how its independent readers judged the fit against the pages: `plain`, `strained` or `split`; `source` says whose judgments these are (final-check lanes, or `added rows:` the readers of passages added after the first count). A claim you take as given; count from it |
| `tables/example_sources.tsv` | for each example line of the figure, the activity it was taken from |
| `tables/official_listing.tsv` | usaid.gov's own listing of the files, one row per file |
| `tables/archive_captures.tsv`, `tables/listing_page_top.txt` | when the Internet Archive first captured each batch, and the top of usaid.gov's listing page |
| `text/<doc_id>.txt` | the full text of each document behind the examples; pages are marked `===== page N [...] =====` |
| `polls/polls.tsv`, `polls/pages/`, `polls/REPORT.md` | rows taken from saved poll reports (`row_id`, `ask`, `source`, `field_dates`, `question_exact`, `item`, `value`, `page_file`, `quote_exact`), the saved reports themselves, and the report of the lane that collected them |
| `contracts/` | the definitions the readers worked to: the four evidence grades and the six tests (`COMMON_extract_v1.md`, sections "Evidence grades" and "The six tests"; the addenda are rulings) |

{variant}

## What must hold, by kind of element
| kind | check |
|---|---|
| `title`, `subtitle`, `footer` | Every number equals what you count from `tables/` (say how you counted). Every statement of fact is supported by a file in `given/`; name it. The count "if every doubtful pair is one" = the number of groups left among the activities counted when every `keep` pair of `merge_decisions.tsv` is joined (an id that a `merge` pair folded into another activity stands for that activity). The programs described as a whole are the activities whose `umbrella_of` in `tables/activities.jsonl` names other activities (an id a `merge` pair folded stands for the activity it was folded into); their named parts are those other activities: count both among the activities this figure counts |
| `bar label T?` | a fair plain-words rendering of that test as `contracts/` defines it |
| `bar total T?`, `cell T? <grade>` | equals your own count of the activities this figure counts (see "Which activities this figure counts"): those whose `tests[T].grade` is that grade; the total is those carrying T |
| `example T?` | The activity in `example_sources.tsv` carries that test. Every fragment inside quotation marks stands word for word in a row of that activity **and** on the page of `text/` that row cites. Every amount, place, date and name in the line is what that document says about that activity. The words outside the quotation marks say no more than the page says (for instance "paid for" where the page says "was asked to"). The line names no individual person |
| `legend`, `legend title`, `grade note` | agree with the grade definitions in `contracts/` |
| `poll title`, `poll question`, `poll purpose`, `poll value: ...` | as the saved poll report prints them: open the `page_file` that `polls.tsv` names for those rows. The value is the share answering "Should" for that purpose |
| `poll note` | each sentence separately: whether any of the purposes drawn names news media abroad or countering disinformation; the number of poll reports = distinct `page_file` among rows with `ask` 1 or 3; the "nearest question" against `polls.tsv` and its saved page; "None asks ..." against `polls.tsv` and `polls/REPORT.md` (say what you searched for) |
| `sources` | names only sources that are in `given/` |

Then look at the image as a whole: a bar whose length disagrees with its number, text that overlaps or is cut off, any id, file
name or individual person's name printed, a colour key that does not match the bars, anything that would mislead a careful
reader. These go in `other_findings.jsonl`.

## What to hand in
1. `recount.tsv`: your own count of activities by test and grade (header `test	grade	count`; grades `A_funded`, `B_done`,
   `C_proposed`, `D_discussed`), made by a script you write in `tools/` and keep there.
2. `verdicts.jsonl`: one JSON object per element of `figure_elements.tsv`:
   | field | content |
   |---|---|
   | `element` | the element id |
   | `verdict` | `ok`; `wrong` (a source in `given/` contradicts it); `unsupported` (it states something no file in `given/` supports); `cannot_check` (you could not open or read what is needed) |
   | `checked_against` | the files you used, and your own count where the element is a number |
   | `why` | unless `ok`: what is wrong or missing, in at most 40 words |
   | `should_be` | for `wrong`: the correct number or wording |
3. `other_findings.jsonl`: zero or more objects `where`, `severity` (`error`, `qualification`, `note`), `finding`. An empty file
   is a valid answer.
Judge only what is in front of you. Do not soften a verdict because a difference looks small: one wrong digit is `wrong`.

## Finishing
1. `python3 -I given/check_figcheck.py` here until it prints `CHECK PASS`.
2. `REPORT.md`: elements checked, counts per verdict, every element that is not `ok` in one line each, every other finding, and
   what you could not check. Its last line is exactly `figcheck: complete` or `figcheck: incomplete <reason>`.
3. `ROUNDS.md`: an entry of at most 30 lines. If it already has an entry you were restarted: keep your files and continue from
   the first element without a verdict.
Time limit: two hours.
'''

ALL_NOTE = '''## Which activities this figure counts
Every activity under every test it carries in `tables/activities.jsonl`. Its footer also states how many activities are a `strained`
fit under every test they carry, and how many remain without them (an activity remains when at least one of its tests has fit
`plain` in `tables/activity_fit.tsv`): recount both.'''

PLAIN_NOTE = '''## Which activities this figure counts
This is the plain-fit variant: an activity is counted under a test only where `tables/activity_fit.tsv` gives fit `plain` for that
activity and test, and an activity with no such test is not counted at all. Every number (title, bar totals, cells, the passages
and amounts in the footer, the count "if every doubtful pair is one") is over that set; its footer also states how many activities
were left out. Recount all of them on that basis. Each example must be an activity with fit `plain` under its test.'''

CHECKER = r'''#!/usr/bin/env python3
"""Check a figure-check lane's hand-in. Run in the lane folder: python3 -I given/check_figcheck.py  (or with the folder as argument)."""
import csv, json, os, sys
lane = sys.argv[1] if len(sys.argv) > 1 else '.'
els = [r['element'] for r in csv.DictReader(open(os.path.join(lane, 'given/figure_elements.tsv'), newline='', encoding='utf-8'), delimiter='\t')]
fails, seen = [], set()
p = os.path.join(lane, 'verdicts.jsonl')
if not os.path.exists(p):
    fails.append('verdicts.jsonl is missing')
else:
    for ln, line in enumerate(open(p, encoding='utf-8'), 1):
        if not line.strip():
            continue
        try:
            v = json.loads(line)
        except ValueError as e:
            fails.append(f'line {ln}: not JSON ({e})'); continue
        if v.get('element') not in els:
            fails.append(f'line {ln}: {v.get("element")!r} is not an element'); continue
        if v['element'] in seen:
            fails.append(f'line {ln}: {v["element"]} has a second verdict'); continue
        seen.add(v['element'])
        if v.get('verdict') not in ('ok', 'wrong', 'unsupported', 'cannot_check'):
            fails.append(f'line {ln}: verdict {v.get("verdict")!r}')
        if not str(v.get('checked_against', '')).strip():
            fails.append(f'line {ln}: checked_against is empty')
        if v.get('verdict') != 'ok' and len(str(v.get('why', '')).strip()) < 15:
            fails.append(f'line {ln}: a verdict other than ok needs why')
        if v.get('verdict') == 'wrong' and not str(v.get('should_be', '')).strip():
            fails.append(f'line {ln}: wrong needs should_be')
    for e in els:
        if e not in seen:
            fails.append(f'no verdict for {e}')
p = os.path.join(lane, 'other_findings.jsonl')
if not os.path.exists(p):
    fails.append('other_findings.jsonl is missing (an empty file is a valid answer)')
else:
    for ln, line in enumerate(open(p, encoding='utf-8'), 1):
        if not line.strip():
            continue
        try:
            v = json.loads(line)
        except ValueError as e:
            fails.append(f'other_findings line {ln}: not JSON ({e})'); continue
        if v.get('severity') not in ('error', 'qualification', 'note') or not str(v.get('finding', '')).strip() or not str(v.get('where', '')).strip():
            fails.append(f'other_findings line {ln}: needs where, severity (error, qualification, note) and finding')
p = os.path.join(lane, 'recount.tsv')
if not os.path.exists(p):
    fails.append('recount.tsv is missing')
else:
    rr = list(csv.DictReader(open(p, newline='', encoding='utf-8'), delimiter='\t'))
    if not rr or set(rr[0]) != {'test', 'grade', 'count'}:
        fails.append('recount.tsv needs the header test, grade, count')
    elif any(not r['count'].strip().isdigit() for r in rr):
        fails.append('recount.tsv: every count is a whole number')
for f in fails[:60]:
    print('FAIL', f)
print(f'elements {len(els)}; verdicts {len(seen)}')
print('CHECK PASS' if not fails else f'CHECK FAIL {len(fails)}')
sys.exit(0 if not fails else 1)
'''


def tsv(path):
    return list(csv.DictReader(open(path, newline='', encoding='utf-8'), delimiter='\t'))


def elements(path, v=''):
    return tsv(path + f'/figure_elements{v}.tsv')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--round', default='', choices=['', 'b', 'd', 'e', 'g', 'h', 'i', 'j', 'k', 'l', 'm'])   # d: a third round, on the build that followed round b's notes
    ap.add_argument('--variant', default='', choices=['', 'plain'])
    args = ap.parse_args()
    R, V = args.round, ('_plain_fit' if args.variant == 'plain' else '')
    sfx = f'_{R}' if R else ''
    real = P + '/out'
    els = elements(real, V)
    text_of = {e['kind']: e['text'] for e in els}
    polls = tsv(BASE + '/polls.tsv')
    # ---- the planted faults, written from the real build's own words so that each one takes effect
    plant_path = P + f'/data/keys/figcheck_plant{sfx}.json'
    if not V and R not in ('j', 'k', 'l', 'm') and not os.path.exists(plant_path):
        def swap(kind, pattern, new):
            m = re.search(pattern, text_of[kind])
            if not m:
                sys.exit(f'cannot plant in {kind}: /{pattern}/ not found')
            return [m.group(0), new(m)]
        dem = [r['row_id'] for r in polls if r['item'] == 'Democracy promotion' and r['row_id'] in {f'P{n:03d}' for n in range(51, 64)}]
        ex = {r['test']: r['words'] for r in tsv(P + '/data/figure/examples.tsv')}
        plant = None if R else dict(      # the first round's faults were written against the first build's wording
            counts=[['T2', 'B_done', 3], ['T6', 'C_proposed', 2]],
            poll={dem[0]: int(re.search(r'Should (\d+)%', next(r['value'] for r in polls if r['row_id'] == dem[0])).group(1)) + 6},
            examples={'T5': ex['T5'].replace('$299,000', '$499,000'), 'T2': ex['T2'].replace('images per day', 'images per hour'),
                      'T4': ex['T4'].replace('"to support the', '"to fund the')},
            replace=[swap('title', r'document (\d)(\d)(\d) activities', lambda m: f'document {m.group(1)}{m.group(3)}{m.group(2)} activities'),
                     swap('subtitle', r'in the (\d)(\d)(\d) files', lambda m: f'in the {m.group(1)}{m.group(3)}{m.group(2)} files'),
                     swap('poll note', r'In the (\d+) poll reports', lambda m: f'In the {int(m.group(1)) + 10} poll reports'),
                     swap('grade note', r'under way, no money shown\.', lambda m: 'under way, with money shown.'),
                     swap('footer', r'an amount for (\d+) of the', lambda m: f'an amount for {int(m.group(1)) + 100} of the')])
        if R in ('b', 'd', 'e', 'g', 'h'):
            ct = [r['row_id'] for r in polls if r['item'] == 'Counter-terrorism' and r['row_id'] in {f'P{n:03d}' for n in range(51, 64)}]
            plant = dict(
                counts=[['T5', 'C_proposed', 4], ['T1', 'A_funded', -2]],
                poll={ct[0]: int(re.search(r'Should (\d+)%', next(r['value'] for r in polls if r['row_id'] == ct[0])).group(1)) - 10},
                examples={'T3': ex['T3'].replace('fall 2022', 'fall 2021'), 'T1': ex['T1'].replace('more than 500 pages', 'more than 5,000 pages'),
                          'T6': ex['T6'].replace('five European countries', 'nine European countries')},
                replace=[swap('footer', r'grouped from (\d)(\d)(\d) quoted', lambda m: f'grouped from {m.group(1)}{m.group(3)}{m.group(2)} quoted'),
                         swap('footer', r'\((\d)(\d)(\d) if every', lambda m: f'({m.group(1)}{m.group(3)}{m.group(2)} if every'),
                         swap('poll note', r'None of these (\d+) purposes', lambda m: f'None of these {int(m.group(1)) - 1} purposes'),
                         swap('grade note', r'Proposed: a plan, draft[^.]*\.', lambda m: 'Proposed: a plan, draft or request that USAID approved.'),
                         swap('poll question', r'(\d{4})$', lambda m: str(int(m.group(1)) + 1)),
                         swap('subtitle', r'late November and early December', lambda m: 'late October and early December'),
                         swap('footer', r'for (\d+) of the (\d+) both found', lambda m: f'for {int(m.group(1)) + 20} of the {m.group(2)} both found')])
        if R == 'i':
            dr = [r['row_id'] for r in polls if r['item'] == 'Disaster response' and r['row_id'] in {f'P{n:03d}' for n in range(51, 64)}]
            plant = dict(
                counts=[['T3', 'B_done', 5], ['T6', 'D_discussed', -1]],
                poll={dr[0]: int(re.search(r'Should (\d+)%', next(r['value'] for r in polls if r['row_id'] == dr[0])).group(1)) + 7},
                examples={'T2': ex['T2'].replace('8500 images', '5800 images'), 'T4': ex['T4'].replace('$5 million', '$15 million'),
                          'T5': ex['T5'].replace('Kenya, Serbia, Nepal', 'Kenya, Serbia, Ghana')},
                replace=[swap('title', r'document (\d+) activities', lambda m: f'document {int(m.group(1)) + 40} activities'),
                         swap('poll note', r'in the (\d+) poll reports', lambda m: f'in the {int(m.group(1)) + 3} poll reports'),
                         swap('grade note', r'Discussed: raised or briefed, no USAID action shown\.', lambda m: 'Discussed: raised or briefed, and approved by USAID.'),
                         swap('legend title', r'How firmly the documents show it', lambda m: 'How often the documents show it'),
                         swap('footer', r'an amount for (\d+) of the', lambda m: f'an amount for {int(m.group(1)) + 25} of the')])
            for old, new in plant['replace']:
                if old == new:
                    sys.exit(f'a planted replacement changes nothing: {old!r}')
        for t in plant['examples']:
            if plant['examples'][t] == ex[t]:
                sys.exit(f'the planted example for {t} equals the real one')
        with open(plant_path, 'w', encoding='utf-8') as f:
            json.dump(plant, f, ensure_ascii=False, indent=1)
        os.chmod(plant_path, 0o600)
    ctl = P + f'/data/keys/figctl_build{sfx}'
    key = []
    if not V and R not in ('j', 'k', 'l', 'm'):
        key = control(plant_path, ctl, els, text_of, R, sfx)
    make_lanes(els, key, real, ctl, R, V)


def control(plant_path, ctl, els, text_of, R, sfx):
    r = subprocess.run([sys.executable, '-I', P + '/scripts/build_figure.py', '--plant', plant_path, '--out', ctl], capture_output=True, text=True)
    if r.returncode != 0:
        sys.exit('the control build failed: ' + (r.stdout + r.stderr)[-400:])
    # ---- the key: every element of the control build whose text differs from the real build
    cels = elements(ctl)
    multi = {k for k, n in collections.Counter(e['kind'] for e in els).items() if n > 1}
    real_multi = collections.Counter((e['kind'], e['text']) for e in els if e['kind'] in multi)
    key = []
    for e in cels:
        if e['kind'] in multi:
            if (e['kind'], e['text']) not in real_multi:
                key.append(dict(lane=f'f1{R}ctl_01', element=e['element'], kind=e['kind'], planted=e['text'], true='(no such text in the real build)'))
        elif e['text'] != text_of[e['kind']]:
            key.append(dict(lane=f'f1{R}ctl_01', element=e['element'], kind=e['kind'], planted=e['text'], true=text_of[e['kind']]))
    with open(P + f'/data/keys/figcheck_plants{sfx}.jsonl', 'w', encoding='utf-8') as f:
        f.writelines(json.dumps(k, ensure_ascii=False) + '\n' for k in key)
    os.chmod(P + f'/data/keys/figcheck_plants{sfx}.jsonl', 0o600)
    return key


def make_lanes(els, key, real, ctl, R, V):
    open(P + '/scripts/check_figcheck.py', 'w', encoding='utf-8').write(CHECKER)
    polls = tsv(BASE + '/polls.tsv')
    # ---- shared given files
    acts = [json.loads(l) for l in open(P + '/data/rows/activities.jsonl', encoding='utf-8')]
    by_id = {x['id']: x for x in acts}
    rows = [json.loads(l) for l in open(P + '/data/rows/rows_v2.jsonl', encoding='utf-8')]
    exs = tsv(P + '/data/figure/examples.tsv')
    ex_docs = sorted({d for e in exs for d in by_id[e['activity_id']]['documents']})
    listing = tsv(P + '/data/record/official_listing.tsv')
    batch_of = {r['filename']: r['batch'] for r in listing}
    cap = collections.defaultdict(list)
    d = json.load(open(P + '/data/record/archive/cdx_files.json'))
    for row in d[1:]:
        c = dict(zip(d[0], row))
        fn = urllib.parse.unquote(c['original'].split('/files/', 1)[-1].split('?')[0])
        if c['statuscode'] == '200' and fn in batch_of:
            cap[batch_of[fn]].append(c['timestamp'])
    z = json.load(open(P + '/data/record/archive/cdx_downloads.json'))
    b = open(P + '/data/record/archive/home_20261206035149.html', 'rb').read()
    try:
        page = gzip.decompress(b).decode('utf-8', 'replace')
    except OSError:
        page = b.decode('utf-8', 'replace')
    page = html.unescape(re.sub(r'<[^>]+>', '\n', re.sub(r'<script.*?</script>|<style.*?</style>', '', page, flags=re.S)))
    top = [l.strip() for l in page.split('\n') if l.strip()][:10]
    made = 0
    lanes = ((f'f1{R}p', f'f1{R}p_01', real) if R else ('f1c', 'f1c_01', real),) if V else ((f'f1{R}', f'f1{R}_01', real), (f'f1{R}ctl', f'f1{R}ctl_01', ctl))
    if R in ('j', 'k', 'l', 'm') and not V:
        lanes = lanes[:1]
    for parent, name, src in lanes:
        F = f'{LANES}/{parent}/{name}'
        if os.path.exists(F):
            continue
        G = F + '/given'
        for sub in ('tiles', 'tables', 'text', 'polls', 'contracts'):
            os.makedirs(f'{G}/{sub}')
        for fn in ('figure_elements', 'figure_table'):
            shutil.copyfile(f'{src}/{fn}{V}.tsv', f'{G}/{fn}.tsv')
        shutil.copyfile(f'{src}/usaid_files_figure{V}.png', f'{G}/figure.png')
        from PIL import Image
        im = Image.open(f'{G}/figure.png')
        w, h = im.size
        for ri in range(2):
            for ci in range(3):
                x0, y0 = max(0, ci * w // 3 - 60), max(0, ri * h // 2 - 60)
                im.crop((x0, y0, min(w, (ci + 1) * w // 3 + 60), min(h, (ri + 1) * h // 2 + 60))).save(f'{G}/tiles/tile_row{ri + 1}_col{ci + 1}.png')
        with open(f'{G}/tables/activities.jsonl', 'w', encoding='utf-8') as f:
            f.writelines(json.dumps(x, ensure_ascii=False) + '\n' for x in acts if x['tests'])
        with open(f'{G}/tables/rows_tests.jsonl', 'w', encoding='utf-8') as f:
            f.writelines(json.dumps(x, ensure_ascii=False) + '\n' for x in rows if x['tests'])
        shutil.copyfile(P + '/data/rows/merge_decisions.tsv', f'{G}/tables/merge_decisions.tsv')
        shutil.copyfile(P + '/data/rows/activity_fit.tsv', f'{G}/tables/activity_fit.tsv')
        shutil.copyfile(P + '/data/record/official_listing.tsv', f'{G}/tables/official_listing.tsv')
        with open(f'{G}/tables/example_sources.tsv', 'w', newline='', encoding='utf-8') as f:
            wr = csv.writer(f, delimiter='\t'); wr.writerow(['test', 'activity_id'])
            wr.writerows([e['test'], e['activity_id']] for e in exs)
        with open(f'{G}/tables/archive_captures.tsv', 'w', newline='', encoding='utf-8') as f:
            wr = csv.writer(f, delimiter='\t')
            wr.writerow(['what', 'files_in_listing', 'first_capture_utc', 'last_capture_utc', 'captures'])
            for bt in sorted(cap):
                wr.writerow([f'batch {bt}: files under usaid.gov/files/ captured by the Internet Archive', sum(1 for v in batch_of.values() if v == bt),
                             min(cap[bt]), max(cap[bt]), len(cap[bt])])
            for row in z[1:]:
                c = dict(zip(z[0], row))
                wr.writerow([f'ZIP address {c["original"]} (status {c["statuscode"]}, {c["mimetype"]}, {c["length"]} bytes)', '', c['timestamp'], c['timestamp'], 1])
        open(f'{G}/tables/listing_page_top.txt', 'w', encoding='utf-8').write(
            'The first ten lines of text of https://www.usaid.gov/ (the page that lists the files) as the Internet Archive captured it (capture 20261206035149):\n' + '\n'.join(top) + '\n')
        for dd in ex_docs:
            shutil.copyfile(f'{P}/data/given_text/{dd}.txt', f'{G}/text/{dd}.txt')
        shutil.copyfile(BASE + '/polls.tsv', f'{G}/polls/polls.tsv')
        shutil.copyfile(BASE + '/REPORT.md', f'{G}/polls/REPORT.md')
        shutil.copytree(BASE + '/pages', f'{G}/polls/pages')
        for fn in ('COMMON_extract_v1.md', 'ADDENDUM_extract_v1_1.md', 'ADDENDUM_audit_v1_1.md'):
            shutil.copyfile(f'{P}/lanes/{fn}', f'{G}/contracts/{fn}')
        shutil.copyfile(P + '/scripts/check_figcheck.py', f'{G}/check_figcheck.py')
        open(F + '/BRIEF.md', 'w', encoding='utf-8').write(BRIEF.format(name=name, F=F, variant=PLAIN_NOTE if V else ALL_NOTE))
        made += 1
    print(f'elements {len(els)}; planted elements in the control {len(key)}: ' + ', '.join(f'{k["element"]} {k["kind"]}' for k in key))
    print(f'lanes made {made}; documents behind the examples {len(ex_docs)}')


if __name__ == '__main__':
    main()
