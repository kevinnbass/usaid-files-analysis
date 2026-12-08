#!/usr/bin/env python3
"""Write out/places/record.tsv: one row per fact that appears on the figure as a mark, label, number, name or quotation.

Every number is recomputed here from the owner's tables of version 2026-12-07c (read only) and compared with the cut table's cell;
every quotation is taken from out/places/quoted_lines.tsv (made by build_select.py by the rule in STORY.md) and checked to stand,
character for character after straightening curly marks, inside its row's quotation in catalogue_rows.tsv.
Columns: id, value, what, source, source_words.
Repackaged for the analysis repository from the drawing lane's build_record.py. Every check and every row is the lane's except
four rows the lane wrote for texts that are not published (its facts sheet and long post: R:readers, R:two_readers, C:Guatemala,
C:Guatemala:date), which are left out here, so the record equals build/inputs/record.tsv. Files are read from
versions/2026-12-07c/, method/checks/place_mapping.tsv and activities/pairs_kept_apart_or_merged.tsv of the analysis repository
(the same bytes as the lane's files) and text/ of the data repository; the quoted lines from --quoted-lines (default:
inputs/quoted_lines.tsv beside this file, the lane's choice; build_select.py makes the same file). Source strings inside the
record keep the lane's names (data/given_text/ is text/ of the data repository, data/cuts/place_mapping.tsv is
method/checks/place_mapping.tsv, merge_decisions.version-2026-12-07c.tsv is activities/pairs_kept_apart_or_merged.tsv).
Run:  python3 -I -B posted/places_68/build/build_record.py --data <data repository> [--analysis <analysis repository>]
          [--quoted-lines <quoted_lines.tsv>] [--out <folder>]      (stops on any difference; prints the totals)
--analysis defaults to the repository this file stands in; --out to a new folder ./places_68_record; nothing is overwritten.
"""
import argparse, collections, csv, hashlib, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from build_select import find_analysis, new_folder  # noqa: E402

_ap = argparse.ArgumentParser(description='rebuild record.tsv of the places figure from the two repositories')
_ap.add_argument('--analysis')
_ap.add_argument('--data', required=True)
_ap.add_argument('--quoted-lines', default=os.path.join(HERE, 'inputs', 'quoted_lines.tsv'))
_ap.add_argument('--out')
_args = _ap.parse_args()
A = _args.analysis or find_analysis(HERE)
if not A:
    sys.exit('STOP: the analysis repository was not found above this file; give --analysis')
DATA = _args.data
V = os.path.join(A, 'versions', '2026-12-07c')
OUT = os.path.abspath(_args.out) if _args.out else new_folder(os.path.abspath('places_68_record'))
PINS = {  # sha256 first 16, from the owner's message of 2026-12-07T19:20Z (version c) and CUTS.md
    V + '/CATALOGUE.md': '31579e6b97bcabba', V + '/catalogue_activities.tsv': 'e1d9857b677701cc',
    V + '/catalogue_rows.tsv': 'e0c249ea1603527b', V + '/figure_table.tsv': '0c29504dfe94ccdf',
    V + '/figure_table_plain_fit.tsv': 'd42116e7d716a2e1', V + '/cuts/CUTS.md': '89c87b5386e39bd5',
    V + '/cuts/places.tsv': 'faa9cd2bc8078d97',
}
GR = ['paid for', 'done', 'proposed', 'discussed']
GCOL = {g: 'strongest_grade_' + g.replace(' ', '_') for g in GR}


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


def tsv(p):
    return list(csv.DictReader(open(p, newline='', encoding='utf-8'), delimiter='\t'))


def straight(s):
    return s.replace('“', '"').replace('”', '"').replace('‘', "'").replace('’', "'")


def main():
    for p, h in PINS.items():
        if sha(p)[:16] != h:
            sys.exit(f'STOP: {p} differs from its pin {h}')
    acts = tsv(V + '/catalogue_activities.tsv')
    rows = tsv(V + '/catalogue_rows.tsv')
    places = tsv(V + '/cuts/places.tsv')
    mp = {r['string_as_recorded']: r for r in tsv(os.path.join(A, 'method', 'checks', 'place_mapping.tsv'))}
    cuts_md = open(V + '/cuts/CUTS.md', encoding='utf-8').read()
    fig_el = {r['element']: r['text'] for r in tsv(V + '/figure_elements.tsv')}
    fig_el_plain = {r['element']: r['text'] for r in tsv(V + '/figure_elements_plain_fit.tsv')}
    rec = []

    def add(i, value, what, source, words):
        rec.append([i, str(value), what, source, words])

    # ---- recount every place line from the activities (the rule of scripts/build_cuts.py) and compare with the table cell
    def kind_of(s):
        k = mp[s]['kind']
        return 'country' if k == 'part of a country' else k
    per = collections.defaultdict(list)
    for a in acts:
        ps = {mp[s.strip()]['place'] for s in a['countries'].split(';') if s.strip()}
        for p in (ps or {'no place named'}):
            per[p].append(a)
    for n, l in enumerate(places, start=2):
        xs = per[l['place']]
        got = [len(xs)] + [sum(1 for x in xs if x['strongest_grade'] == g) for g in GR]
        want = [int(l['activities'])] + [int(l[GCOL[g]]) for g in GR]
        if got != want:
            sys.exit(f"STOP: {l['place']}: recount {got} differs from places.tsv {want}")
        line = '\t'.join(l[c] for c in ['place', 'kind', 'activities'] + [GCOL[g] for g in GR])
        pid = 'P:' + l['place']
        add(pid + ':total', l['activities'], f"activities recorded for {l['place']} ({l['kind']}), every fit",
            f'cuts/places.tsv line {n}, column activities; recounted from catalogue_activities.tsv', line)
        for g in GR:
            add(pid + ':' + g, l[GCOL[g]], f"of them, strongest grade {g}", f'cuts/places.tsv line {n}, column {GCOL[g]}; recounted', line)
        add(pid + ':kind', l['kind'], 'kind of line', f'cuts/places.tsv line {n}, column kind', line)
    # ---- headline and foot counts
    n_act = len(acts)
    def kinds(a):
        return {kind_of(s.strip()) for s in a['countries'].split(';') if s.strip()}
    withc = [a for a in acts if kinds(a) & {'country', 'territory'}]
    none = [a for a in acts if not kinds(a)]
    only = collections.Counter()
    for a in acts:
        k = kinds(a)
        if k and not (k & {'country', 'territory'}):
            only[tuple(sorted(k))] += 1
    clines = [l for l in places if l['kind'] in ('country', 'territory')]
    s327 = '327 of the 610 activities name at least one country or territory.'
    assert s327 in cuts_md and len(withc) == 327 and n_act == 610
    add('N:610', n_act, 'activities in the published version, every fit', 'catalogue_activities.tsv, lines counted; cuts/CUTS.md', 'This version holds 610 activities that meet at least one of the six tests')
    add('N:327', len(withc), 'activities that name at least one country or territory', 'recounted; cuts/CUTS.md places.tsv rule', s327)
    add('N:68', len(clines), 'country and territory lines of places.tsv', 'cuts/places.tsv, kind country or territory; cuts/CUTS.md', 'Kinds: `country` and `territory` (68 lines;')
    add('N:67', sum(1 for l in clines if l['kind'] == 'country'), 'country lines', 'cuts/places.tsv kind country', 'country')
    add('N:1territory', sum(1 for l in clines if l['kind'] == 'territory'), 'territory lines (West Bank and Gaza)', 'cuts/places.tsv kind territory', 'West Bank and Gaza\tterritory')
    add('N:418', sum(int(l['activities']) for l in clines), 'sum of the 68 country and territory lines', 'cuts/places.tsv, column activities summed over the 68 lines', 'An activity that names two countries is counted under each')
    add('N:283', n_act - len(withc), 'activities that name no country or territory', '610 minus 327, recounted', '')
    add('N:47only', n_act - len(withc) - len(none), 'activities that name only a region, a group not named by country or "global"', 'recounted: 610 - 327 - 236', '')
    add('N:236', len(none), 'activities that name no place at all', 'cuts/places.tsv line "no place named"; cuts/CUTS.md', '`none` = no place named (236 activities)')
    add('N:only_region', only[('region',)], 'activities whose only places are regions', 'recounted from catalogue_activities.tsv countries field', '')
    add('N:only_group', only[('group not named by country',)], 'activities whose only places are groups not named by country', 'recounted', '')
    add('N:only_global', only[('global',)], 'activities whose only place is "global"', 'recounted', '')
    if sum(only.values()) != n_act - len(withc) - len(none):
        sys.exit('STOP: the activities without a country do not add up')
    for k in only:
        if k not in [('region',), ('group not named by country',), ('global',)]:
            sys.exit(f'STOP: an unexpected mix of kinds {k}')
    add('N:12lead', sum(1 for l in clines if int(l['activities']) >= 10), 'places named by 10 or more activities', 'cuts/places.tsv', '')
    add('N:27mid', sum(1 for l in clines if 3 <= int(l['activities']) <= 9), 'places named by 3 to 9 activities', 'cuts/places.tsv', '')
    add('N:12two', sum(1 for l in clines if int(l['activities']) == 2), 'places named by 2 activities', 'cuts/places.tsv', '')
    add('N:17one', sum(1 for l in clines if int(l['activities']) == 1), 'places named by 1 activity', 'cuts/places.tsv', '')
    add('N:29small', sum(1 for l in clines if int(l['activities']) <= 2), 'places named by 1 or 2 activities', 'cuts/places.tsv', '')
    add('N:13regions', sum(1 for l in places if l['kind'] == 'region'), 'region lines', 'cuts/places.tsv kind region', '')
    add('N:6groups', sum(1 for l in places if l['kind'] == 'group not named by country'), 'group lines', 'cuts/places.tsv kind group not named by country', '')
    # 391: every kept-apart pair joined, ids of merged activities resolved to the activity they were merged into
    S = {a['activity_id'] for a in acts}
    md = tsv(os.path.join(A, 'activities', 'pairs_kept_apart_or_merged.tsv'))
    alias = {}
    for r in md:
        if r['decision'] != 'keep':
            x, y = r['id_1'], r['id_2']
            if x in S and y not in S:
                alias[y] = x
            elif y in S and x not in S:
                alias[x] = y
    par = {a: a for a in S}
    def f(x):
        while par[x] != x:
            par[x] = par[par[x]]; x = par[x]
        return x
    def res(x):
        for _ in range(10):
            if x in S or x not in alias:
                break
            x = alias[x]
        return x
    for r in md:
        if r['decision'] == 'keep':
            x, y = res(r['id_1']), res(r['id_2'])
            if x in S and y in S:
                par[f(x)] = f(y)
    n391 = len({f(a) for a in S})
    if n391 != 391 or '(391 if every doubtful pair is one)' not in fig_el['E080']:
        sys.exit(f'STOP: doubtful pairs joined give {n391}')
    add('N:391', n391, 'activities if every pair the documents leave in doubt were one', 'recounted from merge_decisions.version-2026-12-07c.tsv (keep pairs joined, merged ids resolved); figure_elements.tsv E080', '(391 if every doubtful pair is one)')
    n_prog = sum(1 for a in acts if a['umbrella_of']); n_parts = sum(1 for a in acts if a['part_of'])
    if (n_prog, n_parts) != (11, 45):
        sys.exit('STOP: programs and parts')
    add('N:11programs', n_prog, 'programs described as a whole', 'catalogue_activities.tsv column umbrella_of non-empty', '11 of the 610 activities are programs described as a whole')
    add('N:45parts', n_parts, 'their named parts, also counted', 'catalogue_activities.tsv column part_of non-empty', 'their 45 named parts')
    add('N:459', 459, 'files posted on usaid.gov as the USAID Files', 'figure_elements_plain_fit.tsv E002', fig_el_plain['E002'])
    # ---- required and owner sentences (their source words)
    sel = "The administration chose which files to post, so nothing here is a share of USAID's work or budget."
    assert sel in fig_el['E080']
    add('S:selection', sel, 'selection sentence (exactly once)', 'figure_elements.tsv E080; owner rule', sel)
    prog = '11 of the 610 activities are programs described as a whole whose 45 named parts are also counted.'
    add('S:programs', prog, 'programs sentence for the 610 (exactly once)', 'owner message owner-message-20261208T0040Z-capstone-check.txt, point 1; CUTS.md', '11 of the 610 activities are programs described as a whole (for example a four-country campaign program); their 45 named parts')
    add('S:rows', 'These are countries named in the quoted passages; an activity that names two counts under each, so the 68 rows add up to 418, not 327.',
        'foot sentence on how the rows add up', 'cuts/CUTS.md (Say: "countries named in the quoted passages"; "An activity that names two countries is counted under each"); N:68, N:418, N:327',
        'Say: "countries named in the quoted passages"')
    add('S:us', 'The United States line holds activities whose rows say they concern the United States; it is not the same as the U.S.-audiences test.',
        'owner wording for the United States line', 'cuts/CUTS.md places.tsv', 'The United States line holds activities whose rows')
    add('S:parts', 'Parts of a country, such as Crimea and Donbas, are counted under the country.', 'owner rule', 'cuts/CUTS.md places.tsv',
        'parts of a country, such as Crimea and Donbas, are counted under the country')
    add('S:gloss', fig_el_plain['E050'], 'grade gloss, as the lead figure prints it', 'figure_elements_plain_fit.tsv E050', fig_el_plain['E050'])
    add('S:legend', fig_el_plain['E025'], 'legend title, as the lead figure prints it', 'figure_elements_plain_fit.tsv E025', fig_el_plain['E025'])
    # ---- quoted lines (fourth amendment: line-end breaks joined by dehyph.py; the United States line is the owner's exception F1)
    from dehyph import clean_quote, clean_page
    import re as _re
    PAGE_RX = _re.compile(r'^===== page (\d+) \[([^\]]*)\] =====$', _re.M)
    def raw_page(doc, page):
        t = open(os.path.join(DATA, 'text', f'{doc}.txt'), encoding='utf-8').read()
        ms = list(PAGE_RX.finditer(t))
        pg = {int(m.group(1)): t[m.end(): ms[i + 1].start() if i + 1 < len(ms) else len(t)] for i, m in enumerate(ms)}
        return straight(pg.get(int(page), ''))
    e20 = [e for e in tsv(V + '/figure_elements_plain_fit.tsv') if e['element'] == 'E020'][0]['text']
    R = {r['row']: r for r in rows}
    for q in tsv(_args.quoted_lines):
        r = R[q['row']]
        full = straight(r['quote'])
        rp = raw_page(r['document'], r['page'])
        if r['activity_id'] != q['activity_id'] or r['page'] != q['page'] or r['document'] != q['document']:
            sys.exit(f"STOP: row fields differ for {q['place']}")
        src = f"catalogue_rows.tsv row {q['row']} (activity {q['activity_id']}), document {q['document']} \"{straight(r['document_title'])}\", page {r['page']}, doc_status {r['doc_status']}, grade {r['grade']}; {r['address']}"
        if q['form'] == 'spans':
            spans = q['spans'].split(' || ')
            for k, sp in enumerate(spans, start=1):
                if sp not in e20 or ' '.join(sp.split()) not in ' '.join(clean_page(rp).split()):
                    sys.exit(f'STOP: span {k} of the United States line is not in E020 or not on its page')
                add(f"Q:{q['place']}:span{k}", sp, f'quoted span {k} of the United States line, copied from the lead figure element E020 and re-found on the page',
                    src + '; figure_elements_plain_fit.tsv E020', e20)
            add('Q:' + q['place'], q['quoted_line'], "the United States line: two quoted spans of p. 18 with our words between them (owner F1; the lead figure's E020 without its \"e.g. \")",
                src + '; figure_elements_plain_fit.tsv E020', e20)
        else:
            if q['quoted_line'] not in clean_quote(full, rp):
                sys.exit(f"STOP: quoted line of {q['place']} is not inside row {q['row']} (line-end breaks joined)")
            add('Q:' + q['place'], q['quoted_line'], "quoted line (the row's quotation or one sentence of it; words broken at a line end joined)", src,
                full)
        add('Q:' + q['place'] + ':form', q['form'], 'form of the line: sentence(s) of the page, or spans with our words between', src, q['form'])
        add('Q:' + q['place'] + ':cite', straight(r['document_title']), 'document title of the quoted line', src, straight(r['document_title']))
        add('Q:' + q['place'] + ':page', r['page'], 'page of the quoted line', src, r['page'])
        add('Q:' + q['place'] + ':grade', r['grade'], "the passage's own grade (equals the activity's strongest grade)", src + f"; activity strongest_grade {[a for a in acts if a['activity_id'] == q['activity_id']][0]['strongest_grade']}", r['grade'])
        add('Q:' + q['place'] + ':status', r['doc_status'], 'doc_status of the document', src, r['doc_status'])
    # ---- the basis of every "(draft)" (owner F3): a basis is printed only where it is found by script
    BASES = {'publication-022': [('4', r'Cell: \w+\s+Comment:'), ('37', r'Cell: \w+\s+Comment:'), 'reviewers\' comment cells shown in the file, pp. 4 and 37'],
             'batch-2-177': [('1', r'PRE-DECISIONAL DRAFT'), '"PRE-DECISIONAL DRAFT", p. 1'],
             'batch-2-095': ['TITLE', 'the posted title: "(Draft)"']}
    titles = {r['document']: straight(r['document_title']) for r in rows}
    for doc, spec in BASES.items():
        ok = True
        for item in spec[:-1]:
            if item == 'TITLE':
                ok = ok and 'draft' in titles[doc].lower()
            else:
                ok = ok and bool(_re.search(item[1], raw_page(doc, item[0])))
        if not ok:
            sys.exit(f'STOP: the draft basis of {doc} is not found by script')
        add('D:' + doc, spec[-1], 'basis for calling the document a draft (owner F3), found by script', f'data/given_text/{doc}.txt or its posted title', spec[-1])
    # (the lane's rows for its facts sheet and long post, R:readers, R:two_readers, C:Guatemala, C:Guatemala:date, are left out)
    os.makedirs(OUT, exist_ok=True)
    if os.path.exists(OUT + '/record.tsv'):
        sys.exit(f'STOP: {OUT}/record.tsv exists; nothing is overwritten')
    with open(OUT + '/record.tsv', 'w', newline='', encoding='utf-8') as fh:
        w = csv.writer(fh, delimiter='\t', lineterminator='\n', quoting=csv.QUOTE_MINIMAL)
        w.writerow(['id', 'value', 'what', 'source', 'source_words'])
        w.writerows(rec)
    print(f'record rows {len(rec)}; places {len(places)} lines recounted equal; 327={len(withc)} 283={n_act - len(withc)} 236={len(none)} '
          f'only region {only[("region",)]} only group {only[("group not named by country",)]} only global {only[("global",)]}; 418={sum(int(l["activities"]) for l in clines)}; 391={n391}; written to {OUT}/record.tsv')


if __name__ == '__main__':
    main()
