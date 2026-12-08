#!/usr/bin/env python3
"""check_figure.py: check every element of a published cut picture (map, overlaps or platforms) against the two repositories.

Run (from anywhere):  python3 -I figures/<name>/check_figure.py [--data <data repository>] [--control] [--svg <a rebuilt .svg>]
Options: --analysis <root of the analysis repository> (default: found from this script's place); --data <root of the data repository>
(default: usaid-files-data beside the analysis root; read for the list of persons' names); --figure map|overlaps|platforms (default:
the name of the folder this script stands in).
Re-reads the picture's elements.tsv (and claims.tsv where the figure has one) beside this script and checks, with the rules of the
drawing house's own checker (its check.py of the cut figures, 2026-12-07; its planted faults are left out):
 1. the table the picture was drawn from has the sha256 pinned in build/INPUTS.tsv;
 2. every number in every text element equals its source: a table cell (table|key=value|column), a sentence of CUTS.md beside the
    table (cuts|...), a rule recomputed here from the table (rule|...), the programs and parts of the version (umbrella|...), a fixed
    date (fixed|...); a word that says a cell is 0 (zero|...) is checked as 0;
 3. every drawn mark (bar, shade, segment) equals its table cell, and no mark carries a dollar amount;
 4. the foot opens with the selection sentence ("What this does not show. The administration chose which files to post, ...") and
    carries the programs sentence;
 5. the wordings the owner required for this picture are present, and the forbidden ones absent; on a picture drawn from the
    corrected platforms table, no number that the correction replaced (23, 21) stands anywhere;
 6. no person's name (names taken from the e-mail lines of the documents' text in the data repository and from document titles);
 7. straight quotation marks only; a grade note defines each grade word for word as versions/2026-12-07a/CATALOGUE.md does;
 8. (platforms) every line of claims.tsv with a number names a source that gives that number now, and its text is the element's;
 9. with --svg: every text in a rebuilt SVG of the picture is listed in elements.tsv.
Prints one line per element kind and a last line "CHECK PASS n elements" or "CHECK FAIL" with every failure above it.
--control: checks a copy of the elements in which one number (the title's first) is raised by 1 and one required word is changed;
both must be reported; the last line is then "CONTROL PASS 2 of 2 changes reported" (or CONTROL FAIL).
"""
import argparse, collections, csv, glob, hashlib, json, os, re, sys
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, 'build'))
csv.field_size_limit(10 ** 9)
CUT_OF = {'map': 'cut1_map', 'overlaps': 'cut8_overlaps', 'platforms': 'cut3_platforms'}
TABLE_OF = {'cut1_map': 'versions/2026-12-07a/cuts/places.tsv', 'cut8_overlaps': 'versions/2026-12-07a/cuts/overlaps.tsv',
            'cut3_platforms': 'versions/2026-12-07a/cuts/platforms.v2.tsv'}
SEL = "The administration chose which files to post, so nothing here is a share of USAID's work or budget."
CURLY = '‘’“”'
STALE = {'platforms.v2.tsv': {'23', '21'}}
REQUIRED_BY_TABLE = {'platforms.v2.tsv': ['A company is counted when its name (or a product of it) stands in the quoted words (the row\'s main '
                                          'quotation, in upper or lower case; "Meta", "FB" and "Alphabet" only as capitalised) of one of the '
                                          'activity\'s rows that carry the platforms test.']}
FORBIDDEN_BY_TABLE = {'platforms.v2.tsv': [r'matched as printed']}
FIXED_OK = {'fixed|version date (day)': {'7'}, 'fixed|version date (year)': {'2026'}}
REQUIRED = {
    'cut1_map': ['countries named in the quoted passages', 'activities documented in the posted files',
                 "not USAID's presence, programs or spending in a country", 'An activity naming two countries counts under each',
                 'The 410 activities of the first figure (those that meet at least one of six tests)',
                 'it is not the same as the U.S.-audiences test',
                 "Paid for: how many of them the documents show USAID funding or present as USAID's own program",
                 'A country in the lightest shade is named by', 'because audiences in Russia are named, not because USAID worked there'],
    'cut8_overlaps': ['activities documented in the posted files', '(those that meet at least one of six tests)',
                      '"Both" means the same activity carries both tests, not necessarily in the same passage',
                      "The largest pair is partly by definition: a paid campaign about USAID's own reputation meets both the messaging "
                      'test and the own-image test.'],
    'cut3_platforms': ['activities documented in the posted files',
                       'This shows which company the quoted passage names, not what the company did.',
                       'An activity naming two companies counts under each', 'Meta or its products (Facebook, Instagram, WhatsApp)'],
}
FORBIDDEN = {
    'cut1_map': [r"A count of 1 or 2 is one or two documents' words", r"strongest grade, as in the first figure"],
    '*': [r'almost all about', r'\b(the public|Americans|most people|voters)\b[^.]{0,40}\b(think|thinks|believe|believes|know|knows)\b',
          r'\b1 meet exactly\b', r'\bpublished catalogue\b', r'github'],
}
FAMILIES = ['map marker', 'map note', 'list name', 'list count', 'list paid for', 'legend step', 'bar label', 'bar count', 'bar total',
            'cell', 'mark: bar segment']
NUM = re.compile(r'\d{1,3}(?:,\d{3})+|\d+(?:\.\d+)?')


def nums(s):
    return NUM.findall(s)


def iv(s):
    return int(str(s).replace(',', '').strip())


def flat(s):
    s = s.replace(' ', ' ').replace('’', "'").replace('‘', "'").replace('“', '"').replace('”', '"')
    return ' '.join(re.sub(r'-\s+\n', '', s).split())


def sha(p):
    with open(p, 'rb') as f:
        return hashlib.sha256(f.read()).hexdigest()


def tsv(p):
    with open(p, newline='', encoding='utf-8') as f:
        return list(csv.DictReader(f, delimiter='\t'))


def grade_note_problems(text, catalogue_md):
    """The grade note's definition of each grade, word for word, against CATALOGUE.md's line 'Grades say how firmly ...' (the
    catalogue's "or it presents" reads "or presents" on the figures). Returns a list of problems."""
    line = next((l for l in open(catalogue_md, encoding='utf-8') if l.startswith('Grades say how firmly')), '')
    words = lambda s: re.sub(r"[^a-z0-9' ]", ' ', s.lower().replace('\u2019', "'")).split()
    cat = {g: words(d.replace('or it presents', 'or presents')) for g, d in re.findall(r'\*\*([a-z ]+)\*\* \(([^)]*)\)', line)}
    parts = re.split(r'\b(Paid for|Done|Proposed|Discussed): ', text)
    note = {parts[i].lower(): words(parts[i + 1]) for i in range(1, len(parts) - 1, 2)}
    if sorted(note) != sorted(cat) or len(cat) != 4:
        return [f'grade note defines {sorted(note)} but CATALOGUE.md defines {sorted(cat)}']
    return [f'grade note: the definition of "{g}" differs from CATALOGUE.md' for g in cat if note[g] != cat[g]]


def find_analysis():
    d = HERE
    while True:
        if os.path.isdir(os.path.join(d, 'versions')) and os.path.exists(os.path.join(d, 'row_tests.tsv')):
            return d
        up = os.path.dirname(d)
        if up == d:
            return None
        d = up


def read_table(path):
    with open(path, newline='', encoding='utf-8') as f:
        body = [l for l in f if not l.startswith('#')]
    return list(csv.DictReader(body, delimiter='\t'))


def cuts_number(md, pattern, group=1):
    m = re.search(pattern, ' '.join(md.split()))
    return int(m.group(group).replace(',', '')) if m else None


CUTS_PATS = {'N of the M activities name at least one country or territory (N)': (r'(\d+) of the (\d+) activities name at least one country or territory', 1),
             'N of the M activities name at least one country or territory (M)': (r'(\d+) of the (\d+) activities name at least one country or territory', 2),
             'among the N activities under the platforms test': (r'among the (\d+) activities under the platforms test', 1),
             'This version holds N activities': (r'This version holds (\d+) activities', 1)}


class Ctx:
    def __init__(self, A, D, cut):
        self.A, self.D, self.cut = A, D, cut
        self.tpath = os.path.join(A, TABLE_OF[cut])
        self.trows = read_table(self.tpath)
        self.md = open(os.path.join(os.path.dirname(self.tpath), 'CUTS.md'), encoding='utf-8').read()
        pp = tsv(os.path.join(A, 'versions/2026-12-07a/programs_and_parts.tsv'))
        self.umb = {'activities with umbrella_of': len({r['program'] for r in pp}), 'distinct parts named in umbrella_of': len({r['part'] for r in pp})}


def table_cell(rows, spec, col):
    keys = dict(kv.split('=', 1) for kv in spec.split(';'))
    hit = [r for r in rows if all(r.get(k, '') == v for k, v in keys.items())]
    if len(hit) != 1:
        return None, f'{len(hit)} lines match {spec}'
    if col not in hit[0]:
        return None, f'no column {col}'
    return hit[0][col], None


def check_rule(c, rule, token):
    t = iv(token)
    trows = c.trows
    if c.cut == 'cut1_map':
        from build_cut1_map import breaks_for
        places = [r for r in trows if r['kind'] in ('country', 'territory') and iv(r['activities']) > 0]
        if rule == 'count of lines of kind country or territory with activities > 0':
            return None if t == len(places) else f'{t} but {len(places)} country or territory lines'
        m = re.match(r'step (\d+) of breaks (\[[\d, ]+\]) from the largest count', rule)
        if m:
            brks = json.loads(m.group(2))
            want = breaks_for(max(iv(r['activities']) for r in places))
            if brks != want:
                return f'breaks {brks} but the rule gives {want}'
            i = int(m.group(1)) - 1
            ok = {brks[i]} | ({brks[i + 1] - 1} if i + 1 < len(brks) else set())
            return None if t in ok else f'legend step {i + 1}: {t} not in {ok}'
        for kind, word in (('region', 'region'), ('group not named by country', 'group')):
            ls = [iv(r['activities']) for r in trows if r['kind'] == kind and iv(r['activities']) > 0]
            if rule == f'count of {word} lines':
                return None if t == len(ls) else f'{t} but {len(ls)} {word} lines'
            if rule == f'smallest and largest {word} line':
                return None if t in (min(ls), max(ls)) else f'{t} not the smallest or largest {word} line {min(ls)}, {max(ls)}'
    return f'unknown rule {rule!r}'


def check_source(c, src, token):
    kind, _, rest = src.partition('|')
    if kind == 'table':
        spec, _, col = rest.rpartition('|')
        val, err = table_cell(c.trows, spec, col)
        if err:
            return f'{src}: {err}'
        return None if iv(val) == iv(token) else f'{token} but the table says {val} ({src})'
    if kind == 'cuts':
        if rest not in CUTS_PATS:
            return f'unknown CUTS.md source {rest}'
        v = cuts_number(c.md, *CUTS_PATS[rest])
        return None if v is not None and v == iv(token) else f'{token} but CUTS.md says {v} ({src})'
    if kind == 'rule':
        return check_rule(c, rest, token)
    if kind == 'fixed':
        return None if token in FIXED_OK.get(src, set()) else f'{token}: fixed number not allowed ({src})'
    if kind == 'umbrella':
        want = c.umb.get(rest)
        return None if want is not None and want == iv(token) else f'{token} but programs_and_parts.tsv gives {want} ({src})'
    return f'unknown source kind {src}'


def people_list(A, D):
    """Persons' names: from the e-mail lines of the documents' text (data repository text/) and from document titles."""
    pats = [re.compile(r"([A-Z][a-z]+(?: [A-Z]\.)? [A-Z][a-zA-Z'-]+) <[^>\s]*@"),
            re.compile(r"@[\w.-]+\.[a-z]{2,} ([A-Z][a-z]+ [A-Z][a-z]+)"),
            re.compile(r"([A-Z][a-z]+ [A-Z][a-z]+) \(EXT\)"),
            re.compile(r"\b(?:From|To|Cc|cc): ([A-Z][a-z]+ [A-Z][a-z]+)\b")]
    names = set()
    for f in sorted(glob.glob(os.path.join(D, 'text', '*.txt'))):
        t = open(f, encoding='utf-8', errors='replace').read()
        for p in pats:
            names.update(p.findall(t))
    for r in tsv(os.path.join(A, 'versions/2026-12-07a/catalogue_rows.tsv')):
        for m in re.finditer(r'(?:BCL: |Meeting with |meeting with |with Youtube |Administrator |Envoy )([A-Z][a-z]+ [A-Z][a-z]+)',
                             r['document_title']):
            names.add(m.group(1))
    return {n for n in names if not re.search(r'\b(USAID|Office|Bureau|Mission|Project|Program|Department|Team|Group|Meeting|Council|'
                                              r'Remarks|Senior|Special|The|Information|Agency|Administrator)\b', n)}


def family(kind):
    for f in FAMILIES:
        if kind == f or kind.startswith(f + ' '):
            return f
    return kind


def run(c, els, claims, people, svg=None):
    """Return (problems, per-family counts)."""
    probs, fam = [], collections.OrderedDict()
    P = lambda s: probs.append(s)   # noqa: E731
    pins = [r['sha256'] for r in tsv(os.path.join(HERE, 'build', 'INPUTS.tsv')) if r['path'] == TABLE_OF[c.cut]]
    if sha(c.tpath) not in pins:
        P(f'table {TABLE_OF[c.cut]}: sha256 {sha(c.tpath)[:16]} is not its pin in build/INPUTS.tsv')
    texts = [e for e in els if not e['kind'].startswith('mark: ')]
    marks = [e for e in els if e['kind'].startswith('mark: ')]
    for e in els:
        f = fam.setdefault(family(e['kind']), {'n': 0, 'numbers': 0, 'problems': 0})
        f['n'] += 1
    def bump(e, k='numbers'):
        fam[family(e['kind'])][k] += 1
    for e in texts:
        srcs = [s.strip() for s in e['source'].split(' ; ') if s.strip()]
        zeros = [s for s in srcs if s.startswith('zero|')]
        srcs = [s for s in srcs if not s.startswith('zero|')]
        toks = nums(e['text'])
        if len(toks) != len(srcs):
            P(f'{e["element"]} {e["kind"]}: {len(toks)} numbers but {len(srcs)} sources'); bump(e, 'problems')
            continue
        for tok, s in zip(toks, srcs):
            bump(e)
            err = check_source(c, s, tok)
            if err:
                P(f'{e["element"]} {e["kind"]}: {err}'); bump(e, 'problems')
        for z in zeros:
            bump(e)
            err = check_source(c, z[5:], '0')
            if err:
                P(f'{e["element"]} {e["kind"]}: a word says 0: {err}'); bump(e, 'problems')
    for e in marks:
        if '$' in e['text'] or re.search(r'amount|award|budget|price', e['source'], re.I):
            P(f'{e["element"]}: a dollar amount drawn as a bar or a size ({e["text"]}, {e["source"]})'); bump(e, 'problems')
            continue
        if not e['text'].replace(',', '').isdigit():
            P(f'{e["element"]}: mark value {e["text"]!r} is not a number'); bump(e, 'problems')
            continue
        bump(e)
        err = check_source(c, e['source'], e['text'])
        if err:
            P(f'{e["element"]} {e["kind"]}: {err}'); bump(e, 'problems')
    allt = ' '.join(flat(e['text']) for e in texts)
    feet = [e for e in texts if e['kind'] == 'foot']
    if not feet or not all(flat(f['text']).startswith('What this does not show. ' + SEL) for f in feet):
        P('the foot does not open with the selection sentence')
    if not re.search(r"\b\d+ of the \d+ activities of (the first figure|the catalogue's version \S+) are programs described as a whole whose \d+ named "
                     r"parts are also counted\.", ' '.join(flat(f['text']) for f in feet)):
        P("the owner's programs sentence is missing from the foot")
    for e in texts:
        if e['kind'] == 'grade note':
            for b in grade_note_problems(e['text'], os.path.join(c.A, 'versions/2026-12-07a/CATALOGUE.md')):
                P(f'{e["element"]} {b}'); bump(e, 'problems')
    tname = os.path.basename(c.tpath)
    for w in REQUIRED.get(c.cut, []) + REQUIRED_BY_TABLE.get(tname, []):
        if flat(w) not in allt:
            P(f'required wording missing: {w[:70]}')
    for pat in FORBIDDEN.get(c.cut, []) + FORBIDDEN['*'] + FORBIDDEN_BY_TABLE.get(tname, []):
        for e in texts:
            if re.search(pat, flat(e['text']), re.I):
                P(f'{e["element"]}: forbidden wording /{pat}/')
    for e in texts:
        for n in people:
            if re.search(rf'\b{re.escape(n)}\b', e['text']):
                P(f'{e["element"]}: a person\'s name: {n}')
        if any(ch in e['text'] for ch in CURLY):
            P(f'{e["element"]}: curly quotation mark')
    for e in els:
        old = STALE.get(tname, set()) & set(nums(e['text']))
        if old:
            P(f'{e["element"]}: the number(s) {sorted(old)} that the corrected table replaced still stand')
    n_claims = 0
    if claims is not None:
        by_el = {e['element']: e for e in els}
        for r in claims:
            el = by_el.get(r['element'])
            if not el:
                P(f'claims.tsv: element {r["element"]} is not in elements.tsv'); continue
            if r['text'] not in ('', '(same element)') and r['text'] != el['text']:
                P(f'claims.tsv {r["element"]}: text differs from elements.tsv')
            if not r['number']:
                continue
            n_claims += 1
            src = r['table_cell_or_source']
            if src.split('|')[0] in ('table', 'cuts', 'umbrella', 'fixed', 'rule'):
                err = check_source(c, src, r['number'])
                if err:
                    P(f'claims.tsv {r["element"]}: {err}')
            if r['cell_value_now'] and src.split('|')[0] in ('table', 'cuts', 'umbrella') and iv(r['cell_value_now'].split(' ')[0]) != iv(r['number']):
                P(f'claims.tsv {r["element"]}: number {r["number"]} but cell_value_now {r["cell_value_now"]}')
    if svg:
        listed = [flat(e['text']) for e in texts]
        for el in ET.parse(svg).getroot().iter():
            if el.tag.endswith('text'):
                s = flat(''.join(el.itertext()))
                if s and not any(s in x for x in listed):
                    P(f'text in the SVG not in elements.tsv: {s[:60]!r}')
    return probs, fam, n_claims


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--analysis'); ap.add_argument('--data'); ap.add_argument('--figure', choices=sorted(CUT_OF))
    ap.add_argument('--svg', help='a rebuilt SVG of the picture: every text in it must be listed in elements.tsv')
    ap.add_argument('--control', action='store_true', help='one number and one word changed in a copy of the elements: both must be reported')
    a = ap.parse_args()
    A = os.path.abspath(a.analysis) if a.analysis else find_analysis()
    if not A:
        sys.exit('analysis repository not found: give --analysis')
    D = os.path.abspath(a.data) if a.data else os.path.join(os.path.dirname(A), 'usaid-files-data')
    if not os.path.isdir(os.path.join(D, 'text')):
        sys.exit(f'data repository not found at {D}: give --data')
    name = a.figure or os.path.basename(HERE)
    if name not in CUT_OF:
        sys.exit(f'figure {name!r} unknown: give --figure map|overlaps|platforms')
    cut = CUT_OF[name]
    c = Ctx(A, D, cut)
    els = tsv(os.path.join(HERE, 'elements.tsv'))
    claims = tsv(os.path.join(HERE, 'claims.tsv')) if os.path.exists(os.path.join(HERE, 'claims.tsv')) else None
    people = people_list(A, D)
    if a.control:
        import copy
        els2 = copy.deepcopy(els)
        title = next(e for e in els2 if e['kind'] == 'title')
        tok = nums(title['text'])[0]
        title['text'] = title['text'].replace(tok, str(iv(tok) + 1), 1)
        w = (REQUIRED.get(cut) or [''])[0]
        last = w.split()[-1]
        hit = next(e for e in els2 if w in e['text'])
        hit['text'] = hit['text'].replace(w, w[:len(w) - len(last)] + 'changedword', 1)
        probs, _, _ = run(c, els2, claims, people)
        got_num = any(p.startswith(f'{title["element"]} title: {iv(tok) + 1} but') for p in probs)
        got_word = any(p.startswith('required wording missing: ' + w[:70]) for p in probs)
        print(f'control: changed {title["element"]} title number {tok} -> {iv(tok) + 1}: ' + ('reported' if got_num else 'NOT reported'))
        print(f'control: changed the word "{last}" in {hit["element"]} {hit["kind"]} (required wording "{w}"): ' + ('reported' if got_word else 'NOT reported'))
        for p in probs:
            print('  reported: ' + p)
        print(f'CONTROL PASS 2 of 2 changes reported' if got_num and got_word else f'CONTROL FAIL {int(got_num) + int(got_word)} of 2 changes reported')
        sys.exit(0 if got_num and got_word else 1)
    probs, fam, n_claims = run(c, els, claims, people, a.svg)
    print(f'{name}: elements.tsv {len(els)} elements; table {TABLE_OF[cut]} sha256 {sha(c.tpath)[:16]}; persons\' names checked against {len(people)}')
    for f, v in fam.items():
        print(f'{f}: {v["n"]} elements, {v["numbers"]} numbers checked against their sources, {"ok" if not v["problems"] else str(v["problems"]) + " problems"}')
    if claims is not None:
        print(f'claims.tsv: {len(claims)} lines, {n_claims} numbers checked against their sources')
    if a.svg:
        print(f'svg: every text in {a.svg} checked against elements.tsv')
    for p in probs:
        print('FAIL ' + p)
    print(f'CHECK PASS {len(els)} elements' if not probs else f'CHECK FAIL {len(probs)} problems in {len(els)} elements')
    sys.exit(0 if not probs else 1)


if __name__ == '__main__':
    main()
