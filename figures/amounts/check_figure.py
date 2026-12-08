#!/usr/bin/env python3
"""check_figure.py: re-reads the amounts figure's elements.tsv (both images) and claims.tsv and checks every element that carries
a source against the table cell, row quotation or page text it names, inside the two repositories only (this analysis repository
and the data repository, https://github.com/kevinnbass/usaid-files-data).

Run (from anywhere; the analysis repository is found from this file's place unless --analysis is given):
  python3 -I figures/amounts/check_figure.py --data <root of the data repository>
  python3 -I figures/amounts/check_figure.py --data <root of the data repository> --control
Prints one line per element kind, one per kind of claim line and one per figure-wide rule, then a last line `CHECK PASS <n> elements`
or the failures and `CHECK FAIL ...`. --control plants one changed number and one changed word (in memory, in both the element and
its record row, as a consistent but false figure would carry them) and must report each for its own reason; last line
`CONTROL PASS 2 of 2 planted changes reported` or `CONTROL FAIL ...`. Exit 0 only on PASS.

What an element's source is: elements.tsv names, for each element (A-E..., B-E...: text; A-M..., B-M...: a mark) its image, its row of
the figure's record (build/inputs/record.tsv) and that row's source. The truth the check holds them to is recomputed from the tables,
never from the record, by the drawing lane's own reading functions (build/lib.py, as the lane's check.py did): the table pins are
checked first, then every line is built from versions/2026-12-07c/cuts/amounts.v2.tsv (one distinct printed amount of one activity),
catalogue_activities.tsv and catalogue_rows.tsv of that version, the kept-apart pairs (activities/pairs_kept_apart_or_merged.tsv),
the page text (text/<doc>.txt of the data repository) and the lane's hand-written files in build/inputs/ (quotes.tsv: the reading of
each page; fold.tsv: the owner's rule 8; scope_reasons.tsv; left_out_lines.tsv). Record ids: A_<row> amount, Q_<row> quotation,
S_<row> source line, B_<row> badge, K_<row> scope mark, X_<row> also printed as, G_<row> grade note, Y_<row> not-ordered reason,
N_<row> line note, L_<activity> label, T_<activity> tests, P_<activity> pair number, TAG_<activity> program or part, W_* wording.
Rules (from the lane's verify.py and check.py, the checks of words and numbers against their sources): every amount is its table
cell byte for byte (or the string its page prints where rule 8 folds a joined cell) and stands on the page cited; every quotation is
a contiguous run of its cell, cut only at word boundaries with the cut marked, and stands on the page cited; every source line is
the document's title, the pages its words stand on, "a draft" where the catalogue's doc_status is draft and the number of documents
printing the same amount; every badge is the grade of the row drawn; every scope mark is the row's scope; every label is the
catalogue's and a plain fit; every test list is the tests it plainly fits; every count in the wording equals the tables; the lines on
each image are the lines the tables give for its grade group, in the order the owner's rule gives, set apart where the rule sets them
apart and with the reason said; parts sit under their programs; a kept-apart group carries one number; every dollar figure on the
images is printed in a table cell or on a page (no sum, no typed figure); every date on the images stands on a page. The claim
table: each line of the table of lines gives the line's row, rows, document, page, amount, grade, scope, order and quotation as the
tables give them; each sentence line is the sentence on the image; each line on an activity left out holds. Left out: the lane's
planted false sentences and controls, its editorial rules (required and forbidden wordings, persons, the side, quotation marks), its
checks of the texts beside the figure (not published) and of the layout and type sizes (build/build.py refuses a page whose text
overlaps).
Licence of this script: MIT (LICENSE.md of the repository).
"""
import argparse, collections, csv, importlib.util, re, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent          # figures/amounts
NAME = 'amounts'
VERSION = '2026-12-07c'
IMAGES = {'A': 'paid for', 'B': 'proposed'}
DATE = re.compile(r'\b(January|February|March|April|May|June|July|August|September|October|November|December) (\d{1,2}), (\d{4})\b')
MONTHS = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December']
DOLLAR = re.compile(r'\$\s?(?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d+)?(?:\s?(?:million|Million|billion|M|K|k)\b)?')
csv.field_size_limit(10 ** 9)


def tsv(p):
    with open(p, encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f, delimiter='\t'))


def load_lib(pack):
    spec = importlib.util.spec_from_file_location('figure_lib', pack / 'build' / 'lib.py')
    L = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(L)
    return L


def pages_of_label(lab):
    m = re.search(r'\bpp?\. ([\d, -]+)', lab)
    if not m:
        return None
    t = m.group(1).strip().rstrip(',')
    if '-' in t:
        a, b = t.split('-')
        return list(range(int(a), int(b) + 1))
    return [int(x) for x in t.split(',')]


class Truth:
    """Every line, its order and every count, from the tables (the lane's lib.py functions)."""

    def __init__(self, L, root, data, pack):
        L.set_paths(str(root), str(data), str(pack / 'build' / 'inputs'))
        self.L = L
        self.pins = L.check_pins()
        bad = L.parser_selftest()
        if bad:
            sys.exit('check: the amount parser fails its tests: ' + '; '.join(bad))
        D = self.D = L.build_lines()
        self.out, self.parent, self.comps, self.comp_of, self.grp = L.layout(D, 'size')
        self.lines = {x['drawn']: x for v in D['lines'].values() for x in v}
        A = D['acts']
        plain = [a for a in A if L.plain_tests(A[a])]
        ps = set(plain)
        progs = [a for a in plain if A[a]['umbrella_of'].strip()]
        am_ids = {r['activity_id'] for r in D['am']}
        img = {g: ([e['act'] for e in self.out[g]], sum(len(D['lines'][e['act']]) for e in self.out[g])) for g in self.out}
        self.C = dict(n_A_acts=len(img['paid for'][0]), n_A_lines=img['paid for'][1], n_B_acts=len(img['proposed'][0]),
                      n_B_lines=img['proposed'][1], n363=len(plain), n45=len([a for a in plain if a in am_ids]), n_named=len(D['drawn']),
                      n_not_plain=len(D['left_not_plain']), n_unclear=len(D['left_unclear']), n_prog=len(progs),
                      n_parts=len({p for a in progs for p in A[a]['umbrella_of'].split() if p in ps}))
        self.counts = {'W_F_LEFT': [self.C['n_not_plain'], self.C['n_unclear']], 'W_F_PROGS': [self.C['n_prog'], self.C['n363'], self.C['n_parts']],
                       'W_SUB_A': [self.C['n45'], self.C['n363'], self.C['n_A_acts'], self.C['n_A_lines']],
                       'W_SUB_B': [self.C['n45'], self.C['n363'], self.C['n_B_acts'], self.C['n_B_lines']],
                       'W_TITLE_A': [1, 2], 'W_TITLE_B': [2, 2]}
        self.pages_text = {}
        for r in D['am']:
            d = D['crow'][r['row']]['document']
            if d not in self.pages_text:
                self.pages_text[d] = ' '.join(L.norm(t) for _, t in L.doc_pages(d).values())
        # the section split of each image: the first top block with no ordered line starts the lines set apart
        self.cut = {}
        for g, es in self.out.items():
            cut = len(es)
            for i, e in enumerate(es):
                if e['role'] == 'top' and L.block_size(D, self.out, i, g) is None:
                    cut = i
                    break
            self.cut[g] = cut


def element_problems(T, els, rec):
    """Returns (problems, per-kind counts {kind: [elements, checked, own wording, outside only]})."""
    L, D = T.L, T.D
    A = D['acts']
    P, kinds = [], {}
    for e in els:
        k = kinds.setdefault(e['kind'], [0, 0, 0, 0])
        k[0] += 1
        eid, t, rid = e['element'], e['text'], e['record_id']
        r = rec.get(rid)
        if r is None:
            P.append(f'{eid}: NO RECORD ROW {rid}')
            continue
        if e['source'] != r['source']:
            P.append(f'{eid}: SOURCE DIFFERS FROM ITS RECORD ROW')
        bad, checked = [], True
        pre, _, key = rid.partition('_')
        if '-M' in eid:                                               # marks: the badge drawn
            want = {'W_PAID': 'paid for', 'W_PROP': 'proposed'}.get(rid) or (T.lines[key]['grade'] if pre == 'B' and key in T.lines else None)
            if t != want:
                bad.append(f'MARK drawn as {t!r}, the tables give {want!r}')
            P += [f'{eid}: {b}' for b in bad]
            k[1] += 1
            continue
        if ' '.join(r['text'].split()) != ' '.join(t.split()):
            P.append(f'{eid}: ELEMENT TEXT DIFFERS FROM ITS RECORD ROW {rid}')
        x = T.lines.get(key)
        pages = pages_of_label(rec.get('S_' + key, {}).get('text', '')) or []
        if pre == 'A' and x:
            if t != x['amount']:
                bad.append(f'AMOUNT {t!r} is not the cell {x["amount"]!r}')
            for part in L.amount_parts(t):
                if not any(L.on_page(x['doc'], p, part) for p in pages):
                    bad.append(f'AMOUNT {part!r} is not on {x["doc"]} pages {pages}')
        elif pre == 'Q' and x:
            inner = L.unquote_cut(t)
            qn = lambda s: re.sub('["\']', '"', L.norm(s))
            cell, q = qn(x['for_words']), qn(inner)
            i = cell.find(q)
            if not (t.startswith('"') and t.endswith('"')):
                bad.append('QUOTATION not set in quotation marks')
            if i < 0:
                bad.append(f'QUOTATION {inner[:50]!r} is not a contiguous run of the cell of {key}')
            else:
                before, after = cell[i - 1:i] if i else '', cell[i + len(q):i + len(q) + 1]
                if (before and before.isalnum()) or (after and after.isalnum() and q[-1:].isalnum()):
                    bad.append('QUOTATION cut inside a word')
                body = t[1:-1].strip()
                if i > 0 and not body.startswith('...'):
                    bad.append('QUOTATION starts after the cell begins but its cut is not marked')
                if i + len(q) < len(cell.rstrip()) and not body.endswith('...') and not body.endswith('.') \
                        and cell[i + len(q):].strip() not in ('', '.'):
                    bad.append('QUOTATION ends before the cell ends but its cut is not marked')
            if not any(L.on_page(x['doc'], p, inner) or L.on_page(x['doc'], p, inner.replace("'", '"')) for p in pages):
                bad.append(f'QUOTATION NOT ON {x["doc"]} pages {pages}: {inner[:60]!r}')
        elif pre == 'S' and x:
            want = f'{L.straighten(x["title"])}, {L.page_label(x["pages"])}'
            if x['doc_status'] == 'draft' and 'draft' not in x['title'].lower():
                want += ', a draft'
            if len(x['docs']) > 1:
                want += f'; the same amount in {len(x["docs"])} documents'
            if t != want or int(x['page']) not in x['pages']:
                bad.append(f'SOURCE LINE {t!r} is not {want!r}')
        elif pre == 'B' and x:
            if t != ('PAID FOR' if x['grade'] == 'paid for' else 'PROPOSED'):
                bad.append(f'BADGE {t!r}, the row drawn is graded {x["grade"]!r}')
        elif pre == 'K' and x:
            sc = x['scope']
            want = (f"{rec['W_SC_OWNPART']['text']}: {x['scope_reason']}" if sc == 'own, one of several figures' else
                    {'own total': rec['W_SC_OWN']['text'], 'part': rec['W_SC_PART']['text'], 'larger': rec['W_SC_LARGER']['text'],
                     'rate': rec['W_SC_RATE']['text']}[sc])
            if t != want or (sc == 'own, one of several figures' and x['scope_reason'].lower() not in x['scope_note'].lower()):
                bad.append(f'SCOPE MARK {t!r}, the row\'s scope is {sc!r}')
        elif pre == 'X' and x:
            if t not in [f'also printed as "{L.straighten(a)}"' for a in x['also']] or \
                    any(L.figure_values(a) != L.figure_values(x['amount']) for a in x['also']):
                bad.append(f'{t!r} is not another printing of the same figure')
        elif pre == 'G' and x:
            gc = x['grade_counts']
            if L.nums(t) != [str(gc.get('paid for', 0)), str(gc.get('proposed', 0))]:
                bad.append(f'GRADE NOTE {t!r} does not give the grades of the rows {gc}')
        elif pre == 'Y' and x:
            if not x['why'] or t != f'not ordered: {x["why"]}':
                bad.append(f'NOT-ORDERED REASON {t!r}, the rule gives {x["why"]!r}')
        elif pre == 'L':
            if key not in A or t != L.straighten(A[key]['label']):
                bad.append('LABEL is not the catalogue label')
            elif not L.plain_tests(A[key]):
                bad.append(f'{key} is no plain fit under any test')
        elif pre == 'T':
            want = rec['W_T_TESTS']['text'] + ' ' + ', '.join(L.TEST_SHORT[y] for y in L.plain_tests(A[key]))
            if t != want:
                bad.append(f'TESTS {t!r} is not {want!r}')
        elif pre == 'P':
            if key not in T.comp_of:
                bad.append(f'PAIR NUMBER on {key}, which has no kept-apart partner among the lines')
        elif pre == 'TAG':
            if t == 'a part of the program above':
                if T.parent.get(key) != A[key]['part_of'].strip():
                    bad.append(f'{key} is tagged a part, but is not set under its program {A[key]["part_of"]}')
            elif t.startswith('a program'):
                if not A[key]['umbrella_of'].strip() or key not in T.parent.values():
                    bad.append(f'{key} is tagged a program, but no drawn part of it is set under it')
            else:
                bad.append(f'unknown tag {t!r}')
        elif pre == 'W' and rid in T.counts:
            got = [int(y.replace(',', '')) for y in L.nums(t)]
            if got != T.counts[rid]:
                bad.append(f'NUMBERS {got}, the tables give {T.counts[rid]}')
        elif rid == 'W_F_SRC':
            if L.nums(t) != L.nums(L.VERSION):
                bad.append('the version is not the one read')
        elif rid == 'W_PAID_DEF':
            fe = ' '.join(z['text'] for z in tsv(L.FIGEL_PLAIN))
            if not L.found(t, fe):
                bad.append("the definition is not the owner's figure's (figure_elements_plain_fit.tsv)")
        elif pre in ('A', 'Q', 'S', 'B', 'K', 'X', 'G', 'Y', 'N') and not x:
            bad.append(f'{key} is not a line the tables give')
        else:
            checked = False                                          # the figure's own wording (W_*, N_*)
        P += [f'{eid}: {b}' for b in bad]
        if checked:
            k[1] += 1
        else:
            k[2] += 1
    return P, kinds


def figure_problems(T, els, rec):
    """The figure-wide rules; returns {rule: [problems]}."""
    L, D = T.L, T.D
    out = {}
    p1 = out.setdefault("each image draws the lines the tables give for its grade group, and no other", [])
    p2 = out.setdefault("the activities stand in the owner's order (largest ordered line first, then the blocks set apart), parts "
                        "under their programs, each activity's lines in the rule's order", [])
    p3 = out.setdefault('every line set apart carries its reason', [])
    for v, g in IMAGES.items():
        E = [e for e in els if e['image'] == v and '-E' in e['element']]
        acts = [e['record_id'][2:] for e in E if e['record_id'].startswith('L_')]
        want_acts = [x['act'] for x in T.out[g]]
        if acts != want_acts:
            i = next((j for j in range(min(len(acts), len(want_acts))) if acts[j] != want_acts[j]), min(len(acts), len(want_acts)))
            p2.append(f'image {v}: the drawn order differs from the rule at position {i + 1}')
        rows = [e['record_id'][2:] for e in E if e['record_id'].startswith('A_')]
        want_rows = [x['drawn'] for a in want_acts for x in D['lines'][a]]
        if set(rows) != set(want_rows):
            p1.append(f'image {v}: lines drawn differ from the tables: missing {sorted(set(want_rows) - set(rows))[:4]}, '
                      f'extra {sorted(set(rows) - set(want_rows))[:4]}')
        elif rows != want_rows:
            p2.append(f'image {v}: the lines of an activity are not in the rule\'s order')
        ids = [e['record_id'] for e in E]
        if 'W_S_APART' in ids:
            first_apart = [e['record_id'][2:] for e in E[ids.index('W_S_APART'):] if e['record_id'].startswith('L_')][:1]
            if first_apart != [T.out[g][T.cut[g]]['act']] if T.cut[g] < len(T.out[g]) else first_apart != []:
                p2.append(f'image {v}: the lines set apart do not begin where the rule sets them apart')
        elif T.cut[g] < len(T.out[g]):
            p2.append(f'image {v}: no lines are set apart, but the rule sets some apart')
        for a, par in T.parent.items():
            if a in acts and (par not in acts or acts.index(par) > acts.index(a)):
                p2.append(f'{a} is not set under its program {par}')
        for r in rows:
            x = T.lines[r]
            if x['why'] and f'Y_{r}' not in ids:
                p3.append(f'{r}: set apart ({x["why"]}) without its reason')
    p = out.setdefault('the members of a kept-apart group carry one number, on either image; different groups, different numbers', [])
    pn = {e['record_id'][2:]: e['text'] for e in els if e['record_id'].startswith('P_')}
    used = {}
    for c in T.comps:
        got = {pn.get(a) for a in c}
        if len(got) != 1 or None in got:
            p.append(f'kept-apart group {c} does not carry one number: {got}')
        used.setdefault(next(iter(got)), []).append(c)
    for n, cs in used.items():
        if len(cs) > 1:
            p.append(f'number {n} is used by {len(cs)} groups')
    p = out.setdefault('every dollar figure on the images is printed in a table cell or on a page (no sum, no typed figure)', [])
    printed = set()
    for r in D['am']:
        printed |= {re.sub(r'\s', '', y) for y in DOLLAR.findall(L.straighten(r['amount_as_printed'] + ' ' + r['what_the_document_says_it_is_for']))}
    for t in T.pages_text.values():
        printed |= {re.sub(r'\s', '', y) for y in DOLLAR.findall(t)}
    for e in els:
        for tok in DOLLAR.findall(e['text']):
            if re.sub(r'\s', '', tok) not in printed:
                p.append(f'{e["element"]}: {tok!r} is printed in no table cell or page')
    p = out.setdefault('every date on the images stands on a page of the documents', [])
    for e in els:
        for m in DATE.finditer(e['text']):
            mo, dd, yy = MONTHS.index(m.group(1)) + 1, int(m.group(2)), m.group(3)
            forms = [m.group(0), f'{mo:02d}/{dd}/{yy}', f'{mo}/{dd}/{yy}', f'{mo:02d}/{dd:02d}/{yy}', f'{mo}/{dd:02d}/{yy}']
            if not any(fm in pt for fm in forms for pt in T.pages_text.values()):
                p.append(f'{e["element"]}: {m.group(0)!r} is on no page of the documents')
    return out


def claim_problems(T, els, rec, claims):
    """Returns (problems, {item: [lines, checked, not checkable]})."""
    L, D = T.L, T.D
    A = D['acts']
    P, kinds = [], {}
    by_el = {e['element']: e for e in els}
    am = {r['row']: r for r in D['am']}
    for i, c in enumerate(claims, 2):
        lk = c['item']
        k = kinds.setdefault(lk, [0, 0, 0])
        k[0] += 1
        bad = []
        ids = c['element_ids'].split()
        if any(x not in by_el or by_el[x]['image'] not in c['image'].split() for x in ids):
            bad.append('names an element that is not on its image')
        if lk == 'line':
            x = T.lines.get(c['row_drawn'])
            if not x:
                bad.append(f'row {c["row_drawn"]} is not the row drawn of a line the tables give')
            else:
                want = dict(activity_id=x['act'], label=L.straighten(A[x['act']]['label']), group=T.grp[x['act']],
                            rows_of_this_line=' '.join(x['rows']), document=x['doc'], page_cited=L.page_label(x['pages']),
                            page_in_table=x['page'], doc_status=x['doc_status'], amount_as_printed=x['amount'],
                            ordered='yes' if x['ordered'] else 'no', parsed_number=str(x['parse']['value']) if x['ordered'] else '',
                            not_ordered_because=x['why'], scope=x['scope'], scopes_of_rows_of_this_line=' '.join(x['scopes']),
                            badge_grade=x['grade'], tests_printed_plain=' '.join(L.plain_tests(A[x['act']])))
                for col, w in want.items():
                    if c[col] != w and not (col == 'rows_of_this_line' and set(c[col].split()) == set(x['rows'])) \
                            and not (col == 'scopes_of_rows_of_this_line' and set(c[col].split('; ')) == set(x['scopes'])):
                        bad.append(f'{col} {c[col][:40]!r}, the tables give {w[:40]!r}')
                q = [by_el[y]['text'] for y in ids if by_el.get(y, {}).get('record_id') == f'Q_{x["drawn"]}']
                if q != [c['quotation']]:
                    bad.append('the quotation is not the one on the image')
                partners = {y for cc in T.comps if x['act'] in cc for y in cc if y != x['act']}
                if set(c['kept_apart_with'].split()) != partners:
                    bad.append(f'kept_apart_with {c["kept_apart_with"]!r}, the pairs give {sorted(partners)}')
        elif lk == 'sentence on the images':
            if not ids:                                              # a wording drawn only inside other elements, if at all
                if not any(c['quotation'] in e['text'] for e in els) and c['quotation'] not in [r['text'] for r in rec.values()]:
                    bad.append('the sentence is neither on the images nor a row of the record')
            elif any(by_el[y]['text'] != c['quotation'] for y in ids if y in by_el):
                bad.append('the sentence is not the one on the image')
        elif lk.startswith('not named: strained or split'):
            a = c['activity_id']
            if a not in D['left_not_plain'] or L.plain_tests(A[a]) or set(c['rows_of_activity_not_drawn'].split()) != \
                    {r['row'] for r in D['am'] if r['activity_id'] == a}:
                bad.append(f'{a} is not an activity with amounts that is a plain fit under no test, with these rows')
        elif lk.startswith('not named: plain fit whose only rows are scope unclear'):
            a = c['activity_id']
            if a not in D['left_unclear'] or any(r['scope_for_the_catalogue_activity'] != 'unclear' for r in D['am'] if r['activity_id'] == a):
                bad.append(f'{a} is not a plain fit whose only rows are of scope unclear')
        elif lk == 'row grade differs from strongest grade':
            r = am.get(c['row_drawn'])
            if not r or r['grade'] != c['badge_grade'] or A[c['activity_id']]['strongest_grade'] != c['activity_strongest_grade'] \
                    or r['grade'] == c['activity_strongest_grade'] or r['amount_as_printed'] != c['amount_as_printed']:
                bad.append('the row\'s grade, amount or the activity\'s strongest grade is not as the tables give it')
        elif lk == 'rule':
            k[2] += 1
            continue
        else:
            bad.append(f'unknown kind of line {lk!r}')
        P += [f'claims.tsv line {i}: {b}' for b in bad]
        k[1] += not bad
    return P, kinds


def run(T, els, rec, claims, quiet=False):
    probs, kinds = element_problems(T, els, rec)
    fig = figure_problems(T, els, rec)
    cprobs, ckinds = claim_problems(T, els, rec, claims)
    if not quiet:
        for k, (n, chk, own, out) in kinds.items():
            ids = {e['element'] for e in els if e['kind'] == k}
            bad = sum(1 for p in probs if p.split(':')[0] in ids)
            print(f'element kind {k}: {n} elements; {chk} checked against a source in the two repositories; {own} the figure\'s own '
                  f'wording (no source to check); {out} resting on a source outside both repositories; {bad} failures')
        for lk, (n, chk, rule) in ckinds.items():
            print(f'claim lines "{lk}": {n}; {chk} checked' + (f'; {rule} rules in words (nothing to check)' if rule else ''))
        for rule, ps in fig.items():
            print(f'rule: {rule}: {"holds" if not ps else f"{len(ps)} failures"}')
    allp = probs + cprobs + [x for ps in fig.values() for x in ps]
    return allp, kinds, ckinds


def main():
    ap = argparse.ArgumentParser(description='Check every element of the two amounts images against its source in the two repositories.')
    ap.add_argument('--analysis', default=str(HERE.parent.parent), help='root of the analysis repository (default: found from this file)')
    ap.add_argument('--data', default=None, help='root of the data repository (default: usaid-files-data beside the analysis repository)')
    ap.add_argument('--control', action='store_true', help='plant one changed number and one changed word; each must be reported')
    a = ap.parse_args()
    root = Path(a.analysis).resolve()
    data = Path(a.data).resolve() if a.data else root.parent / 'usaid-files-data'
    if not (data / 'text').is_dir():
        sys.exit(f'check: no text/ folder in {data}: give --data <root of the data repository>')
    pack = root / 'figures' / NAME
    els = tsv(pack / 'elements.tsv')
    claims = tsv(pack / 'claims.tsv')
    rec = collections.OrderedDict((r['id'], r) for r in tsv(pack / 'build' / 'inputs' / 'record.tsv'))
    T = Truth(load_lib(pack), root, data, pack)
    if a.control:
        plants = [('A_x1_33-059', '$24.7 million', '$27.4 million', r'^A-E\d+: AMOUNT .\$27\.4 million. is not the cell'),
                  ('Q_x1_33-059', 'resilience', 'strength', r'^A-E\d+: QUOTATION .* is not a contiguous run of the cell')]
        hit = 0
        for rid, old, new, rx in plants:
            els2 = [dict(e, text=e['text'].replace(old, new)) if e['record_id'] == rid and '-E' in e['element'] else e for e in els]
            rec2 = collections.OrderedDict((k, dict(r, text=r['text'].replace(old, new)) if k == rid else r) for k, r in rec.items())
            if els2 == els:
                sys.exit(f'control: {old!r} not found in the element of {rid}')
            probs, _, _ = run(T, els2, rec2, claims, quiet=True)
            m = [p for p in probs if re.search(rx, p)]
            hit += bool(m)
            print(f'control: the element of {rid} changed from {old!r} to {new!r} in the element and its record row: '
                  + (f'REPORTED: {m[0]}' if m else f'NOT REPORTED for its own reason (found: {probs[:2]})'))
        print(f'CONTROL PASS {hit} of {len(plants)} planted changes reported' if hit == len(plants)
              else f'CONTROL FAIL {hit} of {len(plants)} planted changes reported')
        sys.exit(0 if hit == len(plants) else 1)
    probs, kinds, ckinds = run(T, els, rec, claims)
    n = len(els)
    print(f'elements: {n} (image A {sum(1 for e in els if e["image"] == "A")}, image B {sum(1 for e in els if e["image"] == "B")}); '
          f'{sum(v[1] for v in kinds.values())} checked against a table cell, row quotation or page text in the two repositories; '
          f'{sum(v[2] for v in kinds.values())} the figure\'s own wording; {sum(v[3] for v in kinds.values())} resting on a source '
          'outside both repositories')
    print(f'claim lines: {sum(v[0] for v in ckinds.values())}; {sum(v[1] for v in ckinds.values())} checked')
    print(f'tables read (pins checked): {len(T.pins)}; documents read: {len(T.pages_text)} (text/ of the data repository)')
    if probs:
        for p in probs:
            print('FAIL', p)
        print(f'CHECK FAIL {len(probs)} failures in {n} elements')
        sys.exit(1)
    print(f'CHECK PASS {n} elements')


if __name__ == '__main__':
    main()
