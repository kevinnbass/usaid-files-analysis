#!/usr/bin/env python3
"""Build the figure from checked tables only.

Run:  python3 -I scripts/build_figure.py [--draft] [--activities FILE] [--out DIR] [--plant-overlap | --plant FILE]

Changed for the additions of 2026-12-07 (old script build_figure.v2-20261207.py.txt): a third reader's row accepted by two auditors
counts as read twice; the subtitle of the plain variant and the footer say whose fit judgments they count (two final readers, or
the readers of a passage added after the first count, scripts/build_fit.py).
Closing steps of 2026-12-07 (old script build_figure.v3-20261207.py.txt): the plain variant's title reads "The USAID Files plainly
document N activities ..." ("at least" was not a floor: the footer's count if every doubtful pair is one is lower).

Left: for each of Kevin's six tests, the number of distinct activities the USAID Files show (data/rows/activities.jsonl), split by
how firmly the documents show them (the strongest grade among the activity's rows that carry the test). Right: what one national
poll asked Americans foreign aid should pay for (baseline rows cited by id from the baseline lane's polls.tsv; their quotations
are re-checked against the saved pages on every build). Every number drawn is computed here from those tables; the code holds no
count or amount. Examples under the bar labels are cited by activity id from data/figure/examples.tsv (test, activity id, words);
the build stops when an id names no activity or an activity does not carry the test.
Refuses to build while `gap-matrix gate scripts/build_figure.py` fails or a pair of activities awaits the supervisor's merge
decision, unless --draft, which stamps DRAFT on the image. Writes <out>/usaid_files_figure.png and .svg, figure_table.tsv (the
table view of every drawn number) and figure_rows.tsv (every drawn element with the activity and row ids behind it; no id is
visible in the image), and figure_elements.tsv (every piece of text in the image, in drawing order, for the element-by-element
audit).
Two controls, neither of which may write to out/: --plant-overlap draws one line on top of the title (the layout check must
stop the build); --plant FILE alters counts, poll values and words on purpose (JSON: counts [[test, grade, delta]], poll
{row id: value}, examples {test: words}, replace [[old, new]]) to make the faulty copy given to a control lane of the final check.
"""
import argparse, collections, csv, json, os, re, subprocess, sys, textwrap, unicodedata

P = '.'
BASE = './lanes_work/b1_baseline'
GRADES = ['A_funded', 'B_done', 'C_proposed', 'D_discussed']
GRADE_WORDS = {'A_funded': 'Paid for', 'B_done': 'Done', 'C_proposed': 'Proposed', 'D_discussed': 'Discussed'}
RAMP = {'A_funded': '#0e3d7e', 'B_done': '#1b64be', 'C_proposed': '#338ced', 'D_discussed': '#84b9f3'}   # one hue, validated --ordinal
INK_ON = {'A_funded': '#ffffff', 'B_done': '#ffffff', 'C_proposed': '#ffffff', 'D_discussed': '#0b0b0b'}
TESTS = {'T1': 'Asking platforms to remove, restrict or flag content',
         'T2': 'Monitoring what people, pages and outlets say',
         'T3': 'Paid or unattributed messaging to shift what audiences believe',
         'T4': 'Support to political actors abroad',
         'T5': "Promoting USAID's own image",
         'T6': 'Reaching or concerning audiences in the United States'}
POLL_ROWS = [f'P{n:03d}' for n in range(51, 64)]   # YouGov, Feb 4-6 2025, question 5: thirteen purposes
NOTE_ROWS = {'P032': r'a free press', 'P105': r'Voice of America', 'P062': r'Democracy promotion', 'P040': r'promoting democracy'}
INK, INK2, GRID, AXIS, CONTEXT = '#191919', '#666666', '#e7e7e7', '#c2c2c2', '#8a8a8a'


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--draft', action='store_true')
    ap.add_argument('--activities', default=P + '/data/rows/activities.jsonl')
    ap.add_argument('--out', default=P + '/out')
    ap.add_argument('--fit', default='all', choices=['all', 'plain'], help='plain: count an activity under a test only where the final check judged it a plain fit; files get the suffix _plain_fit')
    ap.add_argument('--plant-overlap', action='store_true', help='control for the layout check: draws one line on top of the title; the build must stop')
    ap.add_argument('--plant', help='control for the final check: a JSON of deliberate faults; never with the real out/')
    a = ap.parse_args()
    plant = json.load(open(a.plant, encoding='utf-8')) if a.plant else {}
    if (a.plant or a.plant_overlap) and os.path.realpath(a.out) == os.path.realpath(P + '/out'):
        sys.exit('a control build never writes to out/: give --out another folder')
    problems = []
    g = subprocess.run(['gap-matrix', 'gate', 'scripts/build_figure.py', '--project', P], capture_output=True, text=True)
    if g.returncode != 0:
        problems.append('gap-matrix gate refuses: ' + ' '.join(g.stdout.split())[-200:])
    rv = P + '/data/rows/merge_review.tsv'
    if os.path.exists(rv):
        undecided = sum(1 for r in csv.DictReader(open(rv, newline='', encoding='utf-8'), delimiter='\t') if not r['decision'])
        if undecided:
            problems.append(f'{undecided} pairs of activities await a merge decision')
    c = subprocess.run([sys.executable, '-I', P + '/scripts/check_quotes.py', BASE], capture_output=True, text=True)
    if c.returncode != 0:
        sys.exit('baseline quotations no longer stand in their saved pages: ' + c.stdout.strip().splitlines()[-1])
    if problems and not a.draft:
        sys.exit('figure not built: ' + '; '.join(problems))
    acts = [json.loads(l) for l in open(a.activities, encoding='utf-8')]
    # The final check's judgment of every activity under every test (data/rows/activity_fit.tsv, scripts/build_fit.py)
    fit = {}
    fp = P + '/data/rows/activity_fit.tsv'
    if os.path.exists(fp):
        fit = {(r['activity_id'], r['test']): r['fit'] for r in csv.DictReader(open(fp, newline='', encoding='utf-8'), delimiter='\t')}
    unsettled = [(x['id'], t) for x in acts for t in x['tests'] if fit.get((x['id'], t)) not in ('plain', 'strained', 'split')]
    if unsettled:
        if not a.draft:
            sys.exit(f'figure not built: {len(unsettled)} activity-and-test pairs have no settled final-check judgment (scripts/build_fit.py)')
        problems.append(f'{len(unsettled)} activity-and-test pairs have no final-check judgment')
    n_all = sum(1 for x in acts if x['tests'])
    n_plain = sum(1 for x in acts if any(fit.get((x['id'], t)) == 'plain' for t in x['tests']))
    n_both = sum(1 for x in acts if x['tests'] and all(fit.get((x['id'], t)) == 'strained' for t in x['tests']))   # strained by both readers under every test
    if a.fit == 'plain':
        for x in acts:
            x['tests'] = {t: v for t, v in x['tests'].items() if fit.get((x['id'], t)) == 'plain'}
    sfx = '_plain_fit' if a.fit == 'plain' else ''
    rows_v2 = {}
    for l in open(P + '/data/rows/rows_v2.jsonl', encoding='utf-8'):
        r = json.loads(l); rows_v2[r['uid']] = r
    by_id = {x['id']: x for x in acts}
    counts = {t: collections.Counter() for t in TESTS}
    behind = collections.defaultdict(list)
    for x in acts:
        for t, v in x['tests'].items():
            counts[t][v['grade']] += 1
            behind[(t, v['grade'])].append(x['id'])
    order = sorted(TESTS, key=lambda t: -sum(counts[t].values()))
    with_test = [x for x in acts if x['tests']]
    parent = {x['id']: x['id'] for x in with_test}

    def find(i):
        parent.setdefault(i, i)
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i
    md = P + '/data/rows/merge_decisions.tsv'
    if os.path.exists(md):
        # Joining the `merge` pairs as well makes an id that a merge folded into another activity stand for that activity, so a
        # doubtful pair that names it still counts (the final check found five such pairs dropped: 319 printed for 315).
        for r in csv.DictReader(open(md, newline='', encoding='utf-8'), delimiter='\t'):
            if r['decision'] in ('keep', 'merge'):
                parent[find(r['id_1'])] = find(r['id_2'])
    low = len({find(x['id']) for x in with_test})     # the count if every doubtful pair kept apart were one activity
    # programs described as a whole whose named parts are activities counted too (supervisor, 2026-12-07; build_catalogue.umbrella)
    import runpy
    parts_of, _ = runpy.run_path(P + '/scripts/build_catalogue.py', run_name='lib')['umbrella'](with_test)
    n_prog = sum(1 for ps in parts_of.values() if ps)
    n_parts = len({p_ for ps in parts_of.values() for p_ in ps})
    docs = sum(1 for _ in csv.DictReader(open(P + '/data/record/official_listing.tsv', newline=''), delimiter='\t'))
    n_amount = sum(1 for x in with_test if x['amounts'])     # activities for which a document prints an amount
    read_twice = {'confirmed by the second reader', 'corrected by the third reader', 'accepted by the third reader', 'upheld by the third reader',
                  'upheld by the supervisor', 'accepted by the supervisor', 'corrected at the final check',
                  'accepted at the third reading'}           # a third reader's row accepted by two auditors (additions of 2026-12-07)
    once = [u for x in with_test for u in x['members'] if rows_v2[u].get('status') not in read_twice]
    if once:
        sys.exit(f'{len(once)} passages behind the figure were not settled by a second or third reader, e.g. {once[:3]}')
    examples = {}
    ep = P + '/data/figure/examples.tsv'
    if os.path.exists(ep):
        for r in csv.DictReader(open(ep, newline='', encoding='utf-8'), delimiter='\t'):
            if r['activity_id'] not in by_id:
                sys.exit(f'examples.tsv names {r["activity_id"]}, which is not an activity')
            if r['test'] not in by_id[r['activity_id']]['tests']:
                sys.exit(f'examples.tsv: {r["activity_id"]} does not carry {r["test"]}')
            # every quoted fragment and every dollar amount in an example must stand in a row of that activity
            def flat(t):
                t = unicodedata.normalize('NFKC', t).replace('\u2019', "'").replace('\u2018', "'").replace('\u201c', '"').replace('\u201d', '"')
                return re.sub(r'\s+', ' ', re.sub(r'-\s+', '', t)).lower()
            body = flat(' '.join((rows_v2[u]['quote'] + ' ' + (rows_v2[u].get('quote2') or '') + ' ' + rows_v2[u]['amount_printed'])
                                 for u in by_id[r['activity_id']]['members']))
            for frag in re.findall(r'"([^"]+)"', flat(r['words'])) + re.findall(r'\$[\d,.]*\d(?: million)?', flat(r['words'])):
                if frag not in body:
                    sys.exit(f'examples.tsv: "{frag}" ({r["test"]}) is not in any row of {r["activity_id"]}')
            examples[r['test']] = r
    polls = {r['row_id']: r for r in csv.DictReader(open(BASE + '/polls.tsv', newline='', encoding='utf-8'), delimiter='\t')}
    poll = []
    for pid in POLL_ROWS:
        if pid not in polls:
            sys.exit(f'baseline row {pid} is missing')
        m = re.search(r'Should (\d+)%', polls[pid]['value'])
        if not m:
            sys.exit(f'baseline row {pid}: no "Should NN%" in its value')
        poll.append((polls[pid]['item'], int(m.group(1)), pid))
    poll.sort(key=lambda x: -x[1])
    named = [item for item, v, pid in poll if re.search(r'media|press|journalis|information|speech|censor', item, re.I)]
    if named:
        sys.exit(f'the poll note says no purpose names news media or disinformation, but the poll rows include {named}')
    for t, g_, d in plant.get('counts', []):
        counts[t][g_] += d
    poll = [(item, plant.get('poll', {}).get(pid, v), pid) for item, v, pid in poll]
    for t, words in plant.get('examples', {}).items():
        examples[t] = dict(examples[t], words=words)
    src = polls[POLL_ROWS[0]]
    for pid, must in NOTE_ROWS.items():          # the poll note's "nearest questions" rest on these baseline rows
        if pid not in polls or not re.search(must, polls[pid]['item'], re.I):
            sys.exit(f'baseline row {pid} no longer reads /{must}/: the poll note needs rewording')
    n_reports = len({r['page_file'] for r in polls.values() if r['ask'] in ('1', '3')})   # poll reports saved for the baseline

    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from matplotlib import font_manager
    from matplotlib.patches import Rectangle
    fam = 'Inter' if any(f.name == 'Inter' for f in font_manager.fontManager.ttflist) else 'DejaVu Sans'
    plt.rcParams.update({'font.family': fam, 'svg.fonttype': 'none'})
    # Layout is in inches: x from the left edge, t from the top edge. Text is wrapped by its measured width, and the build stops
    # when two pieces of text overlap or one leaves the page (the check before saving; --plant-overlap is its control).
    W, H, DPI = 14.0, 9.95, 200
    fig = plt.figure(figsize=(W, H), dpi=DPI, facecolor='white')
    rend = fig.canvas.get_renderer()
    X = lambda inch: inch / W
    Y = lambda t: 1 - t / H
    LEFT, RIGHT = 0.49, 13.60
    LAB_W = 3.45                                   # the column of bar labels and their examples
    AX_L, AX_W, AX_T, AX_H = 4.15, 3.30, 2.42, 5.50
    TX = [7.90, 8.54, 9.18, 9.82]                  # the table of drawn numbers, one column per grade
    POLL_LAB_R, POLL_L, POLL_W = 12.63, 12.73, 0.87

    elements = []                                  # (kind, text) of every piece of text drawn, in order

    def planted(s):
        for old, new in plant.get('replace', []):
            s = s.replace(old, new)
        return s

    def put(x, t, s, kind=None, **kw):
        s = planted(s)
        if kind:
            elements.append((kind, ' '.join(s.split())))
        return fig.text(X(x), Y(t), s, **kw)

    def tall(artist):
        return artist.get_window_extent(rend).height / DPI

    def wrap(s, width, **kw):
        probe, lines, cur = fig.text(0, 0, '', **kw), [], ''
        for word in planted(s).split():
            trial = f'{cur} {word}' if cur else word
            probe.set_text(trial)
            if cur and probe.get_window_extent(rend).width / DPI > width:
                lines.append(cur); cur = word
            else:
                cur = trial
        probe.remove()
        return '\n'.join(lines + [cur])

    faults = []
    kw = dict(fontsize=18, fontweight='semibold', color=INK, va='top')
    # "most": polls do name democracy promotion, the nearest purpose to support for political actors abroad (T4); the title's claim is
    # about the activities that carry another test, and the build stops if they are not a clear majority
    n_other = sum(1 for x in with_test if any(t != 'T4' for t in x['tests']))
    if n_other * 3 < len(with_test) * 2:
        sys.exit(f'the title says "most", but only {n_other} of {len(with_test)} activities carry a test other than T4')
    lead = 'The USAID Files document' if a.fit == 'all' else 'The USAID Files plainly document'   # the plain-fit count is a subset; not a floor (supervisor, 2026-12-07)
    put(LEFT, 0.36, wrap(f'{lead} {len(with_test)} activities, most of kinds that polls on foreign aid do not name', RIGHT - LEFT, **kw), kind='title', **kw)
    kw = dict(fontsize=10.5, color=INK2, va='top', linespacing=1.45)
    put(LEFT, 0.86, wrap(
        f'Distinct activities described in the {docs} files posted on usaid.gov as the "USAID Files" in late November and early December 2026, by the test each meets. '
        + (f'{len(with_test)} activities meet at least one test; one that meets two is counted under both. Shade shows how firmly the documents show the activity.'
           if a.fit == 'all' else
           f'Counted: the {len(with_test)} activities that every independent reader who judged the fit found a plain fit to a test (two final readers, or the readers of a passage added after the first count); one that meets two is counted under both. '
           'Shade shows how firmly the documents show the activity.'), 10.6, **kw), kind='subtitle', **kw)
    # ---- left panel: stacked bars
    ax = fig.add_axes([X(AX_L), Y(AX_T + AX_H), X(AX_W), AX_H / H])
    n = len(order)
    xmax = max(sum(counts[t].values()) for t in order) or 1
    xlim = xmax * 1.13
    ax.set_xlim(0, xlim); ax.set_ylim(n - 0.5, -0.5)
    for s in ('top', 'right', 'left'):
        ax.spines[s].set_visible(False)
    ax.spines['bottom'].set_color(AXIS); ax.spines['bottom'].set_linewidth(0.8)
    ax.tick_params(axis='x', colors=INK2, labelsize=9, length=0, pad=4); ax.tick_params(axis='y', length=0)
    ax.set_yticks([]); ax.xaxis.grid(True, color=GRID, linewidth=0.8); ax.set_axisbelow(True)
    ax.set_xlabel('distinct activities', fontsize=9, color=INK2, labelpad=6)
    bh = 0.36
    gap = (1.5 / 72) / (AX_W / xlim)               # a 1.5-point strip of the surface between two segments, in data units
    pitch = AX_H / n
    prev_bottom = None
    for i, t in enumerate(order):
        x0 = 0
        segs = [(gname, counts[t][gname]) for gname in GRADES if counts[t][gname]]
        for j, (gname, v) in enumerate(segs):
            wdt = v if j == len(segs) - 1 else max(v - gap, v * 0.5)
            ax.add_patch(Rectangle((x0, i - bh / 2), wdt, bh, facecolor=RAMP[gname], edgecolor='none', zorder=3))
            x0 += v
        ax.text(x0 + xmax * 0.012, i, f'{x0}', va='center', ha='left', fontsize=11, fontweight='semibold', color=INK, zorder=4)
        row_total = x0
        tc = AX_T + (i + 0.5) * pitch              # the row's centre line
        kw = dict(fontsize=11, color=INK, va='top', fontweight='medium', linespacing=1.3)
        lab = put(LEFT, 0, wrap(TESTS[t], LAB_W, **kw), kind=f'bar label {t}', **kw)
        elements.append((f'bar total {t}', f'{row_total}'))
        ex, exa = examples.get(t), None
        if ex:
            kw = dict(fontsize=8.4, color=INK2, va='top', linespacing=1.3)
            exa = put(LEFT, 0, wrap('e.g. ' + ex['words'], LAB_W, **kw), kind=f'example {t}', **kw)
        block = tall(lab) + ((0.07 + tall(exa)) if exa else 0)
        top_t = tc - block / 2
        lab.set_position((X(LEFT), Y(top_t)))
        if exa:
            exa.set_position((X(LEFT), Y(top_t + tall(lab) + 0.07)))
        if prev_bottom is not None and top_t < prev_bottom + 0.10:
            faults.append(f'the label block of {t} comes within {top_t - prev_bottom:.2f} in of the block above it')
        prev_bottom = top_t + block
    # ---- the table of every drawn number, which is also the legend
    for x, gname in zip(TX, GRADES):
        fig.add_artist(Rectangle((X(x - 0.17), Y(1.96)), X(0.34), 0.16 / H, transform=fig.transFigure, facecolor=RAMP[gname], edgecolor='none'))
        put(x, 2.14, GRADE_WORDS[gname], kind='legend', fontsize=8.6, color=INK, ha='center', va='center', fontweight='medium')
    put(TX[0] - 0.28, 1.62, 'How firmly the documents show it', kind='legend title', fontsize=9, color=INK2, ha='left', va='center')
    for i, t in enumerate(order):
        tc = AX_T + (i + 0.5) * pitch
        for x, gname in zip(TX, GRADES):
            v = counts[t][gname]
            put(x, tc, f'{v}', kind=f'cell {t} {GRADE_WORDS[gname]}', fontsize=10.5, color=INK if v else AXIS, ha='center', va='center')
    kw = dict(fontsize=7.8, color=INK2, va='top', linespacing=1.4)
    put(TX[0] - 0.28, AX_T + AX_H + 0.25, wrap(
        'Paid for: the document shows USAID funding (an award, an amount, a purchase, a named grantee) or presents the work as USAID\'s own program. '
        'Done: staff shown doing it, or reported as done or under way, no funding shown. Proposed: a plan, draft, recommendation or funding request. '
        'Discussed: raised or briefed, no USAID action shown.', 2.55, **kw), kind='grade note', **kw)
    # ---- right panel: what Americans are asked about
    bx = fig.add_axes([X(POLL_L), Y(AX_T + AX_H), X(POLL_W), AX_H / H])
    bx.set_xlim(0, 135); bx.set_ylim(len(poll) - 0.5, -0.5); bx.axis('off')
    for i, (item, v, pid) in enumerate(poll):
        bx.add_patch(Rectangle((0, i - 0.17), v, 0.34, facecolor=CONTEXT, edgecolor='none'))
        bx.text(v + 3, i, f'{v}%', va='center', ha='left', fontsize=8.6, color=INK)
        put(POLL_LAB_R, AX_T + (i + 0.5) * AX_H / len(poll), item, kind='poll purpose', fontsize=8.8, color=INK, ha='right', va='center')
        elements.append((f'poll value: {item}', f'{v}%'))
    put(RIGHT, 1.62, 'What Americans are asked about', kind='poll title', fontsize=11, color=INK, ha='right', va='center', fontweight='semibold')
    kw = dict(fontsize=8.2, color=INK2, va='top', linespacing=1.4)
    question = re.sub(r'^\d+\.\s*', '', src['question_exact'])
    put(RIGHT, 1.80, wrap(f'"{question}" Share saying it should. {src["source"]}, {src["field_dates"]}', 3.3, **kw),
        kind='poll question', ha='right', **kw)
    kw = dict(fontsize=7.8, color=INK2, va='top', linespacing=1.4)
    put(RIGHT, AX_T + AX_H + 0.25, wrap(
        f'None of these {len(poll)} purposes names news media abroad or countering disinformation, and no question in the {n_reports} poll reports saved for this figure '
        'asks about either. The nearest questions ask about promoting democracy (the nearest to support for political actors abroad), bundle "a free press" with democracy, human rights and the rule of law, '
        'or concern cuts to U.S. government broadcasters such as Voice of America.', 3.3, **kw),
        kind='poll note', ha='right', **kw)
    # ---- what the record does not show
    rows_n = sum(x['rows'] for x in with_test)
    kw = dict(fontsize=7.8, color=INK2, va='top', linespacing=1.45)
    put(LEFT, AX_T + AX_H + 0.66, wrap(
        f'What this does not show. The administration chose which files to post, so nothing here is a share of USAID\'s work or budget. '
        f'Counts are activities, not dollars: the documents print an amount for {n_amount} of the {len(with_test)}. The activities were grouped from {rows_n} quoted passages, each read against its document by at least two independent readers; '
        f'passages that may describe the same activity were merged only when the documents show they are one ({low} if every doubtful pair is one). '
        f'{n_prog} of the {len(with_test)} are programs described as a whole whose {n_parts} named parts are also counted. '
        + (f'Independent readers (two final readers; for passages added after the first count, their own readers) then judged how well each activity fits its test: '
           f'for {n_plain} of the {n_all} all found a plain fit under at least one test; '
           f'the other {n_all - n_plain} were called a strained fit (routine work, or within the wording only loosely) by at least one reader, {n_both} of them by all under every test they meet.'
           if a.fit == 'all' else
           f'{n_all - n_plain} further activities were called a strained fit to every test they meet (routine work, or within the wording only loosely) by at least one of their readers, {n_both} of them by all, and are left out.'), 6.9, **kw), kind='footer', **kw)
    elements.append(('footer number: programs described as a whole', f'{n_prog}'))
    elements.append(('footer number: their named parts, also counted', f'{n_parts}'))
    put(LEFT, H - 0.30, 'Sources: USAID Files, batches 1 and 2, usaid.gov; YouGov; author\'s table of quoted passages (every count resolves to document, page and quotation).', kind='sources', fontsize=7.4, color=INK2, va='top')
    if a.plant_overlap:
        put(LEFT + 0.5, 0.45, 'control: this line is put on top of the title', fontsize=12, color=INK, va='top')
    # ---- the layout check: no two pieces of text overlap, none leaves the page
    fig.canvas.draw()
    lo, hi = ax.get_xlim()
    items = list(fig.texts) + list(ax.texts) + list(bx.texts) + [ax.xaxis.label] + \
        [tk.label1 for tk in ax.xaxis.get_major_ticks() if lo <= tk.get_loc() <= hi]
    boxes = [(' '.join(t.get_text().split())[:38], t.get_window_extent(rend)) for t in items if t.get_text().strip()]
    for k, (name, b) in enumerate(boxes):
        if b.x0 < 0 or b.y0 < 0 or b.x1 > W * DPI or b.y1 > H * DPI:
            faults.append(f'"{name}" leaves the page')
        for name2, b2 in boxes[k + 1:]:
            if min(b.x1, b2.x1) - max(b.x0, b2.x0) > 1 and min(b.y1, b2.y1) - max(b.y0, b2.y0) > 1:
                faults.append(f'"{name}" overlaps "{name2}"')
    if faults:
        sys.exit(f'figure not saved: {len(faults)} layout faults: ' + '; '.join(faults[:12]))
    if problems:
        fig.text(0.5, 0.5, 'DRAFT: checks incomplete', fontsize=60, color='#dc3c3d', alpha=0.16, ha='center', va='center', rotation=18, fontweight='bold')
    os.makedirs(a.out, exist_ok=True)
    fig.savefig(a.out + f'/usaid_files_figure{sfx}.png', dpi=DPI, facecolor='white')
    fig.savefig(a.out + f'/usaid_files_figure{sfx}.svg', facecolor='white')
    with open(a.out + f'/figure_table{sfx}.tsv', 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f, delimiter='\t')
        w.writerow(['panel', 'item'] + [GRADE_WORDS[x] for x in GRADES] + ['total'])
        for t in order:
            w.writerow(['USAID Files', TESTS[t]] + [counts[t][x] for x in GRADES] + [sum(counts[t].values())])
        for item, v, pid in poll:
            w.writerow(['YouGov Feb 2025: should provide aid for', item, '', '', '', '', f'{v}%'])
    with open(a.out + f'/figure_elements{sfx}.tsv', 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f, delimiter='\t')
        w.writerow(['element', 'kind', 'text'])
        for k, (kind, text) in enumerate(elements, 1):
            w.writerow([f'E{k:03d}', kind, text])
    with open(a.out + f'/figure_rows{sfx}.tsv', 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f, delimiter='\t')
        w.writerow(['element', 'test', 'grade', 'count', 'activity_ids', 'row_uids'])
        for t in order:
            for gname in GRADES:
                ids = behind[(t, gname)]
                w.writerow(['bar segment', t, gname, len(ids), ' '.join(ids), ' '.join(u for i in ids for u in by_id[i]['tests'][t]['rows_at_grade'])])
        for t, ex in examples.items():
            w.writerow(['example', t, '', 1, ex['activity_id'], ' '.join(by_id[ex['activity_id']]['members'])])
        for item, v, pid in poll:
            w.writerow(['poll bar', '', '', v, pid, polls[pid]['page_file']])
        for pid in NOTE_ROWS:
            w.writerow(['poll note: nearest questions', '', '', '', pid, polls[pid]['page_file']])
    print(f'figure built ({"DRAFT: " + "; ".join(problems) if problems else "final"}{", plain fits only" if a.fit == "plain" else ""}); activities with a test {len(with_test)} ({n_other} with a test other than T4); '
          + ' · '.join(f'{t} {sum(counts[t].values())}' for t in order))


if __name__ == '__main__':
    main()
