#!/usr/bin/env python3
"""stage_known_errors.py: the tables behind KNOWN_ERRORS.md, staged for the analysis release as data/release/known_errors/ (builder
readmefix9, round 15, 2026-12-09; brief docs/waves/README_FIX9_BRIEF.md, Part 1).

The known errors of version 2026-12-07c were found after it was published (the second pass over the catalogue of the next version and
the kind audit, ./lanes_work_builders/kindaudit/REPORT.md). Their tables are the next version's (data/rows/nextver/, not this
builder's); while their builders work they change. So this script reads a SNAPSHOT of them (--snap: a folder holding copies, with
SHA256SUMS.snap), never the live files, and writes:
  known_errors.tsv            <- stage2/known_errors_c.tsv (kind, subject, detail, source), as it stands
  joined_quotations.tsv       <- stage2/known_errors_c_column_quotes.tsv, the columns the page reads
  table_row_quotes.tsv        <- stage2/table_row_quotes_c.tsv
  pairs_n1.tsv                <- RESULTS_pairs.tsv (the pair readers n1a and n1b)
  pairs_r6.tsv                <- stage2/RESULTS_pairs_r6.tsv (the pair readers n3a and n3b)
  twin_rows.tsv               <- stage2/twin_rows.tsv
  merge_audit_c7.tsv          <- stage2/c7_results.tsv
  joins_effect_on_c.tsv       <- stage2/joins_effect_on_c.tsv
  joins_effect_on_posted.tsv  <- stage2/joins_effect_on_posted.tsv, its `file` as a path of this repository
  text_layer_pages.tsv, text_layer_quotes.tsv, layer_corrections.tsv <- stage2/text_layer_screen_pages.tsv, text_layer_screen_quotes.tsv,
                                 layer_corrections_status.tsv
  final_check_fw2e.tsv        <- stage2/fw2_results.tsv, its items `fw2e-` (wave fw2e: every such entry of the next version, all its rows)
  status_rulings.tsv          <- stage2/status_rulings_r6.tsv
  ocr_reading_v4p.tsv, ocr_reading_v4p_dispositions.tsv, ocr_reading_v4p_key_score.tsv <- stage2/ocr_quote_checks_v4p.tsv,
                                 stage2/ocr_v4p_dispositions.tsv, data/keys/v4p_score.tsv (wave v4p, finished; added in the second start)
  status_draft_drawn.tsv      <- stage2/status_draft_drawn.tsv, its `file` as a path of a repository (`analysis:` or `data:`) where it
                                 names one, else the project's own path
  figcheck_dispositions_keyed.tsv <- data/rows/figcheck_dispositions_keyed.tsv (read live: not a table of the next version)
  posted_figures.tsv          made here, by the rules below, over the published release (--release) and the tables above
  text_corrections.tsv        <- data/release/text_corrections_v1_13.tsv (the statements of the texts this release corrects, before
                                 and after, written by hand; `after` may hold {fields} of the page, filled by the build)
  SOURCES.tsv                 each file: the project table it is made from, that table's sha256 in the snapshot, its lines
Every file is refused when it holds a string the release's scan refuses (scripts/build_release.py STRICT).

posted_figures.tsv: one line per element of a POSTED picture (POSTED.md's table of the published release names the file) that does not
hold, with the rule that found it:
  joins      a line of joins_effect_on_posted.tsv whose number changes (`changes`), on a posted picture: its element (claims.tsv `element`,
             else the element of the same file whose text holds the number) and the number as it would be;
  count      an element of a posted picture whose words print one of version 2026-12-07c's counts that a join changes (the activities
             610; the tests' 235, 214, 141, 90; joins_effect_on_c.tsv, `all joins`), next to the word "activities" or a test's name;
  amounts    the amounts images: an activity drawn on two lines that a join makes one, and the counts that hold it twice;
  plain      a printed 363 (the activities a plain fit under at least one test) on a posted picture: the groups of joined activities
             with two or more plain sides (activities/activity_fit.tsv of version 2026-12-07c);
  draft      a line of status_draft_drawn.tsv on a posted picture's elements.tsv or claims.tsv: a "draft" said of a row of a part whose page
             prints "DISCUSSION PAPER" or "For Discussion Purposes";
  final      an element of a posted picture whose words say that readers judged every activity (under every test) against its pages;
  test_off   an element of a posted picture that draws, under the own-image test (T5), an activity whose row loses the test in the next
             version by the disposition of round 6 on the Kenya campaigns' sentence pattern (corrections_stage2_r6disp.jsonl).
Run:  python3 -I scripts/stage_known_errors.py --snap <snapshot folder> --release release/analysis-v1.12 [--out data/release/known_errors]
      [--check]   (--check: write nothing; say what would be written and whether it equals what stands)
An existing --out is set aside by renaming (<out>.before-readmefix10-<UTC>; readmefix9 named it .before-readmefix9-), never overwritten. Part `none` (it names this machine's folders).
"""
import argparse, collections, csv, hashlib, importlib.util, json, os, re, sys, time

P = '.'
csv.field_size_limit(10 ** 9)
STAMP = time.strftime('%Y%m%dT%H%M%SZ', time.gmtime())
NEXT = P + '/data/rows/nextver'
COPIES = [      # (out name, snapshot file, project table, columns kept or None for all, filter)
    ('known_errors.tsv', 'known_errors_c.tsv', 'data/rows/nextver/stage2/known_errors_c.tsv', None, None),
    ('joined_quotations.tsv', 'known_errors_c_column_quotes.tsv', 'data/rows/nextver/stage2/known_errors_c_column_quotes.tsv',
     ['uid', 'field', 'doc_id', 'page', 'quote_published', 'corrected_words', 'state', 'v4_exact', 'tests', 'grade', 'activity',
      'elements_drawing', 'release', 'looks_from'], None),      # readmefix10: looks_from (the lines the rule of 2026-12-09 added say so)
    ('table_row_quotes.tsv', 'table_row_quotes_c.tsv', 'data/rows/nextver/stage2/table_row_quotes_c.tsv', None, None),
    ('pairs_n1.tsv', 'RESULTS_pairs.tsv', 'data/rows/nextver/RESULTS_pairs.tsv', None, None),
    ('pairs_r6.tsv', 'RESULTS_pairs_r6.tsv', 'data/rows/nextver/stage2/RESULTS_pairs_r6.tsv', None, None),
    ('twin_rows.tsv', 'twin_rows.tsv', 'data/rows/nextver/stage2/twin_rows.tsv', None, None),
    ('merge_audit_c7.tsv', 'c7_results.tsv', 'data/rows/nextver/stage2/c7_results.tsv', None, None),
    ('joins_effect_on_c.tsv', 'joins_effect_on_c.tsv', 'data/rows/nextver/stage2/joins_effect_on_c.tsv', None, None),
    ('joins_effect_on_posted.tsv', 'joins_effect_on_posted.tsv', 'data/rows/nextver/stage2/joins_effect_on_posted.tsv', None, None),
    ('text_layer_pages.tsv', 'text_layer_screen_pages.tsv', 'data/rows/nextver/stage2/text_layer_screen_pages.tsv', None, None),
    ('text_layer_quotes.tsv', 'text_layer_screen_quotes.tsv', 'data/rows/nextver/stage2/text_layer_screen_quotes.tsv', None, None),
    ('layer_corrections.tsv', 'layer_corrections_status.tsv', 'data/rows/nextver/stage2/layer_corrections_status.tsv', None, None),
    ('final_check_fw2e.tsv', 'fw2_results.tsv', 'data/rows/nextver/stage2/fw2_results.tsv', None, lambda r: r['item'].startswith('fw2e-')),
    ('status_rulings.tsv', 'status_rulings_r6.tsv', 'data/rows/nextver/stage2/status_rulings_r6.tsv', None, None),
    ('status_draft_drawn.tsv', 'status_draft_drawn.tsv', 'data/rows/nextver/stage2/status_draft_drawn.tsv', None, None),
    # wave v4p (finished 2026-12-09T08:01Z): the page-image reading of the quotations that stand only in the OCR of a scanned page, of the
    # NEXT version's rows; its readings, the supervisor's dispositions, and the wave's key of items altered on purpose (finished: shipped
    # as method/keys/ ships the keys of finished waves)
    ('ocr_reading_v4p.tsv', 'ocr_quote_checks_v4p.tsv', 'data/rows/nextver/stage2/ocr_quote_checks_v4p.tsv', None, None),
    ('ocr_reading_v4p_dispositions.tsv', 'ocr_v4p_dispositions.tsv', 'data/rows/nextver/stage2/ocr_v4p_dispositions.tsv', None, None),
    ('ocr_reading_v4p_key_score.tsv', 'v4p_score.tsv', 'data/keys/v4p_score.tsv', None, None),
    ('ocr_still_unread.tsv', 'ocr_population.tsv', 'data/rows/nextver/stage2/ocr_population.tsv', None, None),
]
# the counts of version 2026-12-07c that a join changes, as a posted picture prints them (rule `count`), and the line of
# joins_effect_on_c.tsv (version 2026-12-07c, `all joins`) that gives each as it would be
COUNT_KINDS = [('activities', r'activit'), ('T2 activities', r'activit|UNDER THE TEST|Monitoring'), ('T3 activities', r'activit|messaging'),
               ('T5 activities', r'activit|own image'), ('T1 activities', r'activit|platforms')]      # the number of each: the table's `printed`
TEST_WORDS = [('T1', 'Asking platforms'), ('T2', 'Monitoring what'), ('T3', 'Paid or unattributed'), ('T4', 'Funding political'),
              ('T5', "USAID's own image"), ('T6', 'United States')]
FINAL = re.compile(r'judged every activity')


def tsv(p):
    with open(p, newline='', encoding='utf-8') as fh:
        return list(csv.DictReader(fh, delimiter='\t'))


def sha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as fh:
        for b in iter(lambda: fh.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


def tsv_text(head, rows):
    import io
    b = io.StringIO()
    w = csv.writer(b, delimiter='\t', lineterminator='\n')
    w.writerow(head); w.writerows(rows)
    return b.getvalue()


def strict():
    spec = importlib.util.spec_from_file_location('build_release_k', P + '/scripts/build_release.py')
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    return m.STRICT


def posted_pictures(R):
    """{repository path of a picture shown by a post: (first post's US Central time, UTC)} from the published POSTED.md's table."""
    out = {}
    for l in open(R + '/POSTED.md', encoding='utf-8'):
        if not l.startswith('| ') or l.startswith('| posted') or set(l.strip()) <= set('|- '):
            continue
        c = [x.strip() for x in l.strip().strip('|').split('|')]
        if len(c) < 5 or not re.match(r'\d{4}-\d{2}-\d{2}T', c[1]):
            continue
        for f in re.findall(r'`([^`]+\.png)`', c[4]):
            out.setdefault(f, (c[0], c[1]))
    return out


FIGURE_ELEMENTS = {f'{d}/{p}': f'{d}/{t}' for d in ('figure', 'versions/2026-12-07a')      # the two main figures of a version: one table each
                   for p, t in (('usaid_files_figure.png', 'figure_elements.tsv'), ('usaid_files_figure_plain_fit.png', 'figure_elements_plain_fit.tsv'))}
SAME_BYTES = ('versions/2026-12-07c',)      # its two main figures are figure/'s, byte for byte: their lines stand under figure/
MAIN = ('figure', 'versions/2026-12-07a')


def elements_of(R, folder):
    """[(picture file name or '', element, text)] of the element table of a figure folder (the main figures: both tables, each element
    with its picture's name)."""
    if folder in MAIN:
        return [(os.path.basename(pic), r['element'], r.get('text', '')) for pic, t in FIGURE_ELEMENTS.items() if pic.startswith(folder + '/')
                for r in tsv(f'{R}/{t}')]
    if folder in SAME_BYTES:
        return []
    for name in ('elements.tsv', 'figure_elements.tsv'):
        p = f'{R}/{folder}/{name}'
        if os.path.exists(p):
            return [(r.get('image', ''), r['element'], r.get('text', '')) for r in tsv(p)]
    return []


def picture_of(R, folder, image, posted):
    """The repository path of the picture an element is drawn on (its `image`: a file name, a letter A/B of the amounts images,
    figure.png/figure_2.png of the platforms pack; none: the folder's only picture), when a post showed a picture of that folder (the
    picture itself may be one that was not posted: the column `posted` says so); else None."""
    if not any(p.startswith(folder + '/') and p.count('/') == folder.count('/') + 1 for p in posted) or folder in SAME_BYTES:
        return None
    if folder in MAIN:
        return f'{folder}/{image}' if f'{folder}/{image}' in FIGURE_ELEMENTS else None
    all_pics = sorted(f'{folder}/{f}' for f in os.listdir(f'{R}/{folder}') if f.endswith('.png'))
    if image and f'{folder}/{image}' in all_pics:
        return f'{folder}/{image}'
    if image in ('A', 'B'):      # the amounts images: A the first (paid for), B the second (proposed)
        k = {'A': 0, 'B': 1}[image]
        return all_pics[k] if k < len(all_pics) else None
    if image in ('figure.png', 'figure_2.png'):      # the platforms pack: its build names the two images so
        k = {'figure.png': 0, 'figure_2.png': 1}[image]
        return all_pics[k] if k < len(all_pics) else None
    return all_pics[0] if len(all_pics) == 1 else None


def version_of(R, folder):
    """'2026-12-07a' when the folder's figure is drawn on the first count (its elements name that version or its 410 activities), else
    '2026-12-07c'."""
    if folder.startswith('versions/2026-12-07a'):
        return '2026-12-07a'
    txt = ' '.join(t for _i, _e, t in elements_of(R, folder))
    src = ''
    for name in ('elements.tsv',):
        if os.path.exists(f'{R}/{folder}/{name}'):
            src = open(f'{R}/{folder}/{name}', encoding='utf-8').read()
    return '2026-12-07a' if ('2026-12-07a' in src or re.search(r'\b410 activities', txt)) and not re.search(r'\b610\b', txt) else '2026-12-07c'


def posted_lines(R, S, posted):
    """The lines of posted_figures.tsv: [picture, element, rule, drawn, number_now, as_it_would_be, what, source]."""
    out = []
    jc = [r for r in tsv(S + '/joins_effect_on_c.tsv') if r['version'] == '2026-12-07c' and r['join'] == 'all joins']
    after = {r['count']: (r['printed'], r['after']) for r in jc}
    groups = [r for r in tsv(S + '/known_errors_c.tsv') if r['kind'] == 'double_count']
    sides = [re.findall(r'c\d_\d\d-a\d{3}', g['subject']) for g in groups]
    covered = set()
    # rule `joins`
    for r in tsv(S + '/joins_effect_on_posted.tsv'):
        if r['state'] != 'changes':
            continue
        rel = re.sub(r'^release/analysis-v[\d.]+/', '', r['file'])
        folder = os.path.dirname(rel)
        if not folder.startswith(('posted/', 'figures/')) and folder not in MAIN:
            continue
        cl = tsv(f'{R}/{rel}')
        c = cl[int(r['line']) - 2]
        els = [e for e in re.split(r'[\s,]+', c.get('element', '') or c.get('element_ids', '')) if e]
        img_main = ''
        if folder in MAIN:      # the main figures' count tables: the bar total of the test the line names, in the table's picture
            tcode = next((k for k, w in TEST_WORDS if w in r['claim']), '')
            pic_ = f'{folder}/usaid_files_figure_plain_fit.png' if 'plain_fit' in rel else f'{folder}/usaid_files_figure.png'
            img_main = os.path.basename(pic_)
            els = [e for img, e, txt in elements_of(R, folder) if img == img_main and txt.strip() == r['number_now']
                   and any(x['element'] == e and x.get('kind', '') == f'bar total {tcode}' for x in tsv(f'{R}/{FIGURE_ELEMENTS[pic_]}'))]
        if not els:      # the element of the same file whose text holds the number (the claim names none)
            els = [e for img, e, txt in elements_of(R, folder) if re.search(rf'(?<![\d,.]){re.escape(r["number_now"])}(?![\d,.])', txt)
                   and (r['claim'].split(',')[0].split(':')[0].replace('activities recorded for ', '') in txt or txt.strip() == r['number_now'])][:1] or ['-']
        for e in els:
            img = img_main or next((i for i, x, _t in elements_of(R, folder) if x == e), '')
            pic = picture_of(R, folder, img, posted)
            if not pic:
                continue
            covered.add((pic, e))
            out.append([pic, e, 'joins', r['claim'][:300], r['number_now'], r['number_as_it_would_be'],
                        f'claims.tsv line {r["line"]}; join {r["join"]}', f'joins_effect_on_posted.tsv line {tsv(S + "/joins_effect_on_posted.tsv").index(r) + 2}'])
    # rule `count`
    ja = [r for r in tsv(S + '/joins_effect_on_c.tsv') if r['version'] == '2026-12-07a' and r['join'] == 'all joins']
    after_v = {'2026-12-07c': after, '2026-12-07a': {r['count']: (r['printed'], r['after']) for r in ja}}
    for folder in sorted({os.path.dirname(p) for p in posted}):
        vv = version_of(R, folder)
        av = after_v[vv]
        counts = [(av[k][0], k, ctx) for k, ctx in COUNT_KINDS if k in av]
        for img, e, txt in elements_of(R, folder):
            pic = picture_of(R, folder, img, posted)
            if not pic or (pic, e) in covered:
                continue
            hits = [(n, k) for n, k, ctx in counts if re.search(rf'(?<![\d,.$]){n}(?![\d,.%])', txt) and re.search(ctx, txt, re.I)]
            if hits and k_ok(txt):
                covered.add((pic, e))
                w9 = re.search(r'Without the \d+ programs there would be (\d+)', txt)      # a number the joins change that no table counts again
                out.append([pic, e, 'count', txt[:300], ' '.join(n for n, _k in hits), ' '.join(av[k][1] for _n, k in hits)
                            + (f'; the {w9.group(1)} without the programs is not counted again here' if w9 else ''),
                            f'a count of version {vv} that the joins change: ' + '; '.join(f'{k} {n} would be {av[k][1]}' for n, k in hits),
                            f'joins_effect_on_c.tsv (version {vv}, all joins)'])
    # rule `count`, the main figures' bars: the bar total of a test whose count the joins change (joins_effect_on_c.tsv of the folder's version;
    # the plain-fit picture: the test's plain fit)
    for folder in MAIN:
        vv = version_of(R, folder)
        rows_v = {r['count']: r for r in tsv(S + '/joins_effect_on_c.tsv') if r['version'] == vv and r['join'] == 'all joins'}
        for pic, tf in FIGURE_ELEMENTS.items():
            if not pic.startswith(folder + '/') or picture_of(R, folder, os.path.basename(pic), posted) != pic:
                continue
            for x in tsv(f'{R}/{tf}'):
                m = re.fullmatch(r'bar total (T\d)', x.get('kind', ''))
                key = m and (f'{m.group(1)} plain fit' if 'plain_fit' in pic else f'{m.group(1)} activities')
                if not m or key not in rows_v or (pic, x['element']) in covered or x['text'].strip() != rows_v[key]['printed']:
                    continue
                jr = rows_v[key]
                covered.add((pic, x['element']))
                out.append([pic, x['element'], 'count', x['text'], jr['printed'], jr['after'] or (jr['after_if_plain'] and
                            f'{jr["after_if_not_plain"]} to {jr["after_if_plain"]}') or (jr['after_if_not_plain'] and
                            f'{jr["after_if_not_plain"]} or more (the joined entries judged anew)') or jr['change'],
                            f'the bar of {key} of version {vv}: {jr["change"]}', f'joins_effect_on_c.tsv (version {vv}, all joins, {key})'])
    # rule `amounts`: two lines of the amounts images that draw sides of one join group
    am = tsv(f'{R}/figures/amounts/claims.tsv')
    lines_of = collections.defaultdict(list)
    for r in am:
        if r['activity_id'] and r['image'] in ('A', 'B'):
            lines_of[r['activity_id']].append(r)
    for s in sides:
        drawn = [a for a in s if a in lines_of]
        if len(drawn) < 2:
            continue
        for img in ('A', 'B'):
            pic = picture_of(R, 'figures/amounts', img, posted)
            on = [a for a in drawn if any(x['image'] == img for x in lines_of[a])]
            if not pic:
                continue
            ids = sorted({a for a in lines_of if any(x['image'] == img for x in lines_of[a])})
            all_ids = sorted({a for a in lines_of})
            sub = next((t_ for _i, e_, t_ in elements_of(R, 'figures/amounts') if e_ == f'{img}-E003'), '')
            m = re.search(r'amount for (\d+) of the (\d+) activities.*?(?:lists the|This image lists the) (\d+) of them', sub)
            if not m:
                continue
            both = len(on) >= 2
            out.append([pic, f'{img}-E003', 'amounts', sub[:300], f'{m.group(1)} {m.group(3)}' if both else m.group(1),
                        f'{int(m.group(1)) - (len(drawn) - 1)} {int(m.group(3)) - (len(on) - 1)}' if both else str(int(m.group(1)) - (len(drawn) - 1)),
                        f'the lines of {" and ".join(on)} draw one activity once joined (claims.tsv items '
                        + ', '.join(x['item'] for a in on for x in lines_of[a]) + f'); the image counts {len(ids)} activities, all images {len(all_ids)}',
                        'known_errors.tsv (double_count); figures/amounts/claims.tsv'])
    # rule `plain`: a printed 363
    fit = tsv(f'{R}/activities/activity_fit.tsv')
    plain = {r['activity_id'] for r in fit if r['fit'] == 'plain'}
    k2 = [s for s in sides if sum(1 for a in s if a in plain) >= 2]
    gone = sum(sum(1 for a in s if a in plain) - 1 for s in k2)
    for folder in sorted({os.path.dirname(p) for p in posted}):
        for img, e, txt in elements_of(R, folder):
            pic = picture_of(R, folder, img, posted)
            if not pic or (pic, e) in covered or version_of(R, folder) != '2026-12-07c':
                continue
            if re.search(r'(?<![\d,.])363(?![\d,.])', txt):
                covered.add((pic, e))
                out.append([pic, e, 'plain', txt[:300], '363', str(len(plain) - gone),
                            f'{len(k2)} groups of joined activities have two or more sides among the {len(plain)} a plain fit: {len(plain) - gone} if '
                            'each joined activity keeps a plain fit (the joined entries are judged anew)', 'known_errors.tsv (double_count); activities/activity_fit.tsv'])
    # rule `draft`
    for r in tsv(S + '/status_draft_drawn.tsv'):
        rel = re.sub(r'^release/analysis-v[\d.]+/', '', r['file'])
        folder = os.path.dirname(rel)
        if not folder.startswith(('posted/', 'figures/')) or os.path.basename(rel) not in ('elements.tsv', 'claims.tsv'):
            continue
        row = tsv(f'{R}/{rel}')[int(r['line_no']) - 2]
        els = [e for e in re.split(r'[\s,]+', row.get('element', '') or row.get('element_ids', '')) if e]
        if os.path.basename(rel) == 'claims.tsv' and not els:      # own_image's claims: the element whose text is the claim's words
            els = [e for _i, e, txt in elements_of(R, folder) if txt and (txt in ' '.join(row.values()) or ' '.join(row.values())[:60] in txt)][:1]
        for e in els:
            img = next((i for i, x, _t in elements_of(R, folder) if x == e), '')
            pic = picture_of(R, folder, img, posted)
            txt = next((t_ for _i, x, t_ in elements_of(R, folder) if x == e), '')
            if not pic or (pic, e, 'draft') in {(a[0], a[1], a[2]) for a in out} or 'draft' not in txt.lower():
                continue
            out.append([pic, e, 'draft', txt[:300], 'draft', 'not a draft by its page (for discussion)',
                        f'row {r["names"]} ({r["how"]}): its part prints "For Discussion Purposes" or "DISCUSSION PAPER", not draft',
                        f'status_draft_drawn.tsv ({rel} line {r["line_no"]}); status_rulings.tsv'])
    # rule `final`
    for folder in sorted({os.path.dirname(p) for p in posted}):
        for img, e, txt in elements_of(R, folder):
            pic = picture_of(R, folder, img, posted)
            if pic and FINAL.search(txt):
                out.append([pic, e, 'final', txt[:300], '-', '-', 'the final check gave a reader at most the first 6 rows of an entry '
                            '(56 entries held 220 rows carrying the test that no final reader was given)', 'known_errors.tsv (entry_part_of_rows)'])
    # rule `test_off`
    disp = [json.loads(l) for l in open(NEXT + '/stage2/corrections_stage2_r6disp.jsonl', encoding='utf-8')]
    off = {d['uid'] for d in disp if 'tests' in (d.get('set') or {}) and 'T5' not in d['set']['tests']
           and 'c1_01-a037 under T5' in d['reason']}
    rows_of = collections.defaultdict(set)
    for vf in ('versions/2026-12-07a/catalogue_rows.tsv', 'versions/2026-12-07c/catalogue_rows.tsv'):
        for r in tsv(f'{R}/{vf}'):
            rows_of[r['activity_id']].add(r['row'])
    for folder in sorted({os.path.dirname(p) for p in posted}):
        if not folder.startswith('figures/own_image'):
            continue
        for img, e, txt in elements_of(R, folder):
            pic = picture_of(R, folder, img, posted)
            m = re.search(r'c\d_\d\d-a\d{3}', next((r_['record_id'] for r_ in tsv(f'{R}/{folder}/elements.tsv') if r_['element'] == e), ''))
            if m and e.startswith('E') and rows_of.get(m.group(0), set()) & off:
                out.append([pic, e, 'test_off', txt[:300], 'T5', 'T5 removed in the next version',
                            f'activity {m.group(0)}: its row {" ".join(sorted(rows_of[m.group(0)] & off))} loses the own-image test by the disposition '
                            'of round 6 that removes it from the three Kenya campaigns of one sentence pattern (c1_01-a035, c1_01-a036, c1_01-a037)',
                            'corrections_stage2_r6disp.jsonl (the next version)'])
    return out


def k_ok(txt):
    return not re.search(r'^\d{4}-\d{2}-\d{2}', txt)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--snap', required=True)
    ap.add_argument('--release', required=True)
    ap.add_argument('--out', default=P + '/data/release/known_errors')
    ap.add_argument('--check', action='store_true')
    a = ap.parse_args()
    S, R = os.path.abspath(a.snap), os.path.abspath(a.release if a.release.startswith('/') else os.path.join(P, a.release))
    sums = {l.split('  ', 1)[1].strip(): l.split('  ', 1)[0] for l in open(S + '/SHA256SUMS.snap', encoding='utf-8') if '  ' in l}
    bad = [f for f, h in sums.items() if os.path.exists(f'{S}/{f}') and sha(f'{S}/{f}') != h]
    if bad:
        sys.exit(f'REFUSED: the snapshot changed since SHA256SUMS.snap: {bad}')
    files, src = {}, []
    for out, snapf, proj, cols, filt in COPIES:
        rows = tsv(f'{S}/{snapf}')
        if filt:
            rows = [r for r in rows if filt(r)]
        head = cols or list(rows[0].keys())
        vals = []
        for r in rows:
            v = [r.get(k, '') for k in head]
            if out == 'joins_effect_on_posted.tsv':
                v[head.index('file')] = re.sub(r'^release/analysis-v[\d.]+/', '', v[head.index('file')])
            if out == 'status_draft_drawn.tsv':
                f_ = v[head.index('file')]
                v[head.index('file')] = (re.sub(r'^release/analysis-v[\d.]+/', 'analysis:', f_) if f_.startswith('release/analysis')
                                         else re.sub(r'^release/data-v[\d.]+/', 'data:', f_) if f_.startswith('release/data') else f_)
            vals.append(v)
        files[out] = tsv_text(head, vals)
        src.append([out, proj, sums.get(snapf, ''), str(len(vals))])
    fk = P + '/data/rows/figcheck_dispositions_keyed.tsv'
    files['figcheck_dispositions_keyed.tsv'] = open(fk, encoding='utf-8').read()
    src.append(['figcheck_dispositions_keyed.tsv', 'data/rows/figcheck_dispositions_keyed.tsv', sha(fk), str(len(tsv(fk)))])
    posted = posted_pictures(R)
    pl = posted_lines(R, S, posted)
    first = {f: min(t for p, t in posted.items() if os.path.dirname(p) == os.path.dirname(f)) for f in {x[0] for x in pl}}
    pl = [[x[0], (f'yes, {posted[x[0]][0]} US Central time ({posted[x[0]][1]})' if x[0] in posted else
                  'no (a picture of a pack another of whose pictures was posted)')] + x[1:] for x in pl]
    pl.sort(key=lambda x: (first[x[0]][1], x[0], x[3], x[2]))
    files['posted_figures.tsv'] = tsv_text(['picture', 'posted', 'element', 'rule', 'drawn', 'number_now', 'as_it_would_be', 'what', 'source'], pl)
    src.append(['posted_figures.tsv', 'scripts/stage_known_errors.py (rules joins, count, amounts, plain, draft, final, test_off) over release '
                + os.path.basename(R) + ' and the tables above', '', str(len(pl))])
    tc = P + '/data/release/text_corrections_v1_13.tsv'
    files['text_corrections.tsv'] = open(tc, encoding='utf-8').read()
    src.append(['text_corrections.tsv', 'data/release/text_corrections_v1_13.tsv (written by hand)', sha(tc), str(len(tsv(tc)))])
    files['SOURCES.tsv'] = tsv_text(['file', 'made_from', 'sha256_of_the_table_read', 'lines'], src)
    ST = strict()
    hits = [(f, m.group(0)) for f, t in files.items() for m in [ST.search(t)] if m]
    if hits:
        sys.exit(f'REFUSED: strings the release\'s scan refuses: {hits[:5]}')
    if a.check:
        same = os.path.isdir(a.out) and all(os.path.exists(f'{a.out}/{f}') and open(f'{a.out}/{f}', encoding='utf-8').read() == t
                                            for f, t in files.items()) and sorted(os.listdir(a.out)) == sorted(files)
        print(f'--check: {len(files)} files; {"equal to" if same else "differ from"} {a.out}')
        for f, t in sorted(files.items()):
            print(f'  {f}: {t.count(chr(10)) - 1} lines')
        return 0 if same else 1
    if os.path.exists(a.out):
        os.rename(a.out, f'{a.out}.before-readmefix10-{STAMP}')
        print(f'set aside: {os.path.basename(a.out)}.before-readmefix10-{STAMP}')
    os.makedirs(a.out)
    for f, t in sorted(files.items()):
        with open(f'{a.out}/{f}', 'x', encoding='utf-8', newline='') as fh:
            fh.write(t)
    print(f'written: {a.out}: {len(files)} files; posted_figures.tsv {len(pl)} lines: '
          + ', '.join(f'{k} {n}' for k, n in collections.Counter(x[3] for x in pl).most_common()))
    return 0


if __name__ == '__main__':
    sys.exit(main())
