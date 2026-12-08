"""lib.py: the amounts figure's reading functions (the drawing lane's lib.py, repackaged for the analysis repository; loaded by
build.py by path; runs under python -I).

Reads only: version 2026-12-07c of the catalogue and its cut tables (versions/2026-12-07c/ of the analysis repository), the
kept-apart pairs of that version (activities/pairs_kept_apart_or_merged.tsv, byte for byte the file the lane read), the documents'
page text (text/<doc_id>.txt of the data repository, byte for byte the page text the lane read) and the hand-written files of the
drawing lane (build/inputs/: quotes.tsv, left_out_lines.tsv, fold.tsv, scope_reasons.tsv). Writes nothing. set_paths() must be
called first. Changed from the lane's lib.py: only the paths (set by set_paths instead of fixed), and the pin of the lane's working
row file (rows_v2, not used by any function and not in the repositories) is dropped; every function below is the lane's, unchanged.

The owner's rulings bind every function here:
- a figure line is one DISTINCT printed amount (the table's amount_as_printed, exact characters) of one activity; rows that print the
  same amount for the same activity are one line ("in N documents"); an activity's lines stand together under its label;
- the badge is the grade of the ROW drawn for the line; the scope mark is that row's scope;
- ordered lines (--order size) are only a single dollar figure with the dollar sign printed and scope "this activity"; everything
  else is set apart and unordered; an activity sits at its largest ordered line;
- only activities that are a plain fit under at least one test are named; rows of scope "unclear" are never drawn.
Licence of this script: MIT (LICENSE.md of the repository).
"""
import collections
import csv
import hashlib
import json
import os
import re
import unicodedata

VERSION = '2026-12-07c'
VDIR = AMOUNTS_V1 = AMOUNTS = ERRATA = CUTSMD = ACTS = CROWS = CATMD = FIGTAB_PLAIN = FIGEL_PLAIN = MERGE = GIVEN = None
QUOTES = LEFT_OUT = FOLD = SCOPE_REASONS = None
PINS = {}


def set_paths(analysis, data, inputs):
    """The analysis repository's root, the data repository's root and the folder of the hand-written inputs."""
    global VDIR, AMOUNTS_V1, AMOUNTS, ERRATA, CUTSMD, ACTS, CROWS, CATMD, FIGTAB_PLAIN, FIGEL_PLAIN, MERGE, GIVEN, PINS
    global QUOTES, LEFT_OUT, FOLD, SCOPE_REASONS
    VDIR = os.path.join(analysis, 'versions', VERSION)
    AMOUNTS_V1 = VDIR + '/cuts/amounts.tsv'       # left as built by the owner; its `scope` column is NOT used anywhere (owner, v2 rules)
    AMOUNTS = VDIR + '/cuts/amounts.v2.tsv'       # the corrected table: build ONLY from it
    ERRATA = VDIR + '/cuts/ERRATA.md'
    CUTSMD = VDIR + '/cuts/CUTS.md'
    ACTS = VDIR + '/catalogue_activities.tsv'
    CROWS = VDIR + '/catalogue_rows.tsv'
    CATMD = VDIR + '/CATALOGUE.md'
    FIGTAB_PLAIN = VDIR + '/figure_table_plain_fit.tsv'
    FIGEL_PLAIN = VDIR + '/figure_elements_plain_fit.tsv'
    MERGE = os.path.join(analysis, 'activities', 'pairs_kept_apart_or_merged.tsv')   # the kept-apart pairs of version 2026-12-07c
    GIVEN = os.path.join(data, 'text')
    # the owner's pins: first 16 hex characters
    PINS = {AMOUNTS: '303fbfdd7f40b564', ERRATA: 'bd5be4ae3b984457', AMOUNTS_V1: 'b166402a794129f4', CUTSMD: '89c87b5386e39bd5',
            ACTS: 'e1d9857b677701cc', CROWS: 'e0c249ea1603527b', CATMD: '31579e6b97bcabba', FIGTAB_PLAIN: 'd42116e7d716a2e1'}
    QUOTES = os.path.join(inputs, 'quotes.tsv')            # hand-written after reading each page: the cut quotation, a flag, a reading
    LEFT_OUT = os.path.join(inputs, 'left_out_lines.tsv')  # hand-written: rows not drawn, with the reason read on the page (now none)
    FOLD = os.path.join(inputs, 'fold.tsv')                # the owner's rule 8: joined strings folded into the string their page prints
    SCOPE_REASONS = os.path.join(inputs, 'scope_reasons.tsv')  # rule 1: a few words from scope_note for "own, one of several figures"


TESTS = ['T1', 'T2', 'T3', 'T4', 'T5', 'T6']
# the owner's short test names (OWNER_MESSAGE_version_c_final.txt, "By test, all fits: monitoring ..., messaging ...")
TEST_SHORT = {'T1': 'platforms', 'T2': 'monitoring', 'T3': 'messaging', 'T4': 'political actors', 'T5': 'own image',
              'T6': 'U.S. audiences'}
GRADES = ['paid for', 'proposed']

NUM = re.compile(r'\d{1,3}(?:,\d{3})+(?:\.\d+)?|\d+(?:\.\d+)?')


def nums(s):
    return NUM.findall(s)


def sha256(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


def check_pins():
    """Every pinned input as read now; stops when a pin does not match."""
    out = {}
    for p, want in PINS.items():
        got = sha256(p)
        if not got.startswith(want):
            raise SystemExit(f'PIN MISMATCH: {p} sha256 {got}, the owner pinned {want}: stop')
        out[p] = got
    for p in (MERGE, FIGEL_PLAIN):
        out[p] = sha256(p)
    return out


# ------------------------------------------------------------------------------------------------ text matching
def straighten(s):
    return s.replace('’', "'").replace('‘', "'").replace('“', '"').replace('”', '"')


def norm(s):
    s = unicodedata.normalize('NFKC', s)
    s = straighten(s)
    for a, b in (('–', '-'), ('—', '-'), ('‑', '-'), ('‒', '-'), (' ', ' '), ('­', ''),
                 ('​', ''), ('•', ' '), ('', ' '), ('●', ' '), ('○', ' '), ('▪', ' ')):
        s = s.replace(a, b)
    return re.sub(r'\s+', ' ', s).strip()


def variants(s):
    """The text as read; with a word broken over a line end joined back ("ele- vate" -> "elevate", "hard- earned" -> "hard-earned")."""
    n = norm(s)
    return [n, re.sub(r'(\w)- (\w)', r'\1-\2', n), re.sub(r'(\w)- (\w)', r'\1\2', n)]


def found(needle, hay):
    nd = norm(needle)
    hv = variants(hay)
    return any(v in h for v in variants(nd) for h in hv)


def unquote_cut(q):
    """A drawn quotation without its outer quotation marks and its cut marks (an ellipsis at either end): the words that must stand
    contiguous on the page."""
    q = q.strip()
    if q.startswith('"') and q.endswith('"'):
        q = q[1:-1]
    q = q.strip()
    if q.startswith('...'):
        q = q[3:].lstrip()
    if q.endswith('...'):
        q = q[:-3].rstrip()
    return q


# ------------------------------------------------------------------------------------------------ the documents' page text
_PAGE = re.compile(r'^===== page (\d+) \[([^\]]*)\] =====\s*$', re.M)
_cache = {}


def doc_pages(doc):
    """{page number: (kind, text)} from the owner's given_text file (pages marked '===== page N [kind] =====')."""
    if doc in _cache:
        return _cache[doc]
    p = os.path.join(GIVEN, doc + '.txt')
    t = open(p, encoding='utf-8').read()
    ms = list(_PAGE.finditer(t))
    out = {}
    for i, m in enumerate(ms):
        end = ms[i + 1].start() if i + 1 < len(ms) else len(t)
        n = int(m.group(1))
        body = t[m.end():end].replace('\f', '\n')
        kind, prev = m.group(2), out.get(n)
        out[n] = (kind if not prev else prev[0] + '+' + kind, (prev[1] + '\n' if prev else '') + body)
    _cache[doc] = out
    return out


def on_page(doc, page, needle):
    pg = doc_pages(doc).get(int(page))
    return bool(pg) and found(needle, pg[1])


def pages_with(doc, needle):
    return [n for n, (_, t) in sorted(doc_pages(doc).items()) if found(needle, t)]


# ------------------------------------------------------------------------------------------------ the owner's tables
def read_tsv(path):
    with open(path, encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f, delimiter='\t'))


def amounts():
    rows = read_tsv(AMOUNTS)
    for i, r in enumerate(rows, 1):
        r['_n'] = i            # the table's order (line 1 = first row under the head)
    return rows


def activities():
    return collections.OrderedDict((r['activity_id'], r) for r in read_tsv(ACTS))


def catalogue_rows():
    return {r['row']: r for r in read_tsv(CROWS)}


def plain_tests(a):
    return [t for t in TESTS if a[f'{t}_fit'] == 'plain']


def keep_pairs():
    return {tuple(sorted((r['id_1'], r['id_2']))) for r in read_tsv(MERGE) if r['decision'] == 'keep'}


def components(ids, edges):
    par = {i: i for i in ids}

    def find(i):
        while par[i] != i:
            par[i] = par[par[i]]
            i = par[i]
        return i
    for x, y in edges:
        if x in par and y in par:
            par[find(x)] = find(y)
    comp = collections.OrderedDict()
    for i in ids:
        comp.setdefault(find(i), []).append(i)
    return list(comp.values())


# ------------------------------------------------------------------------------------------------ parsing a printed amount
_DATES = re.compile(r'\b(?:January|February|March|April|May|June|July|August|September|October|November|December)\s+(?:\d{1,2},\s*)?'
                    r'(?:19|20)\d{2}\b|\bFY\s?\d{2,4}\b', re.I)
_RATE = re.compile(r'\b(?:a|per|each|every)\s+(?:year|month|country|week|day)\b|\bmonthly\b|\bannual(?:ly)?\b|\byearly\b|/\s*(?:year|yr|month)\b'
                   r'|\bfor each\b|\beach\b', re.I)
_BOUND = re.compile(r'\b(?:more than|up to|at least|over|under|less than|minimum of|maximum of|as much as)\b', re.I)
_APPROX = re.compile(r'\b(?:approx\.?|approximately|roughly|about|around|some)\b', re.I)
_FIG = re.compile(r'(?P<num>\d{1,3}(?:,\d{3})+(?:\.\d+)?|\d+(?:\.\d+)?)\s*(?P<unit>billion|million|thousand|bn|[MKB])?(?![A-Za-z0-9])',
                  re.I)
_MULT = {'billion': 1e9, 'bn': 1e9, 'b': 1e9, 'million': 1e6, 'm': 1e6, 'thousand': 1e3, 'k': 1e3}


def parse_amount(s):
    """One printed amount -> dict(value, dollar, approx, kind, why). value is a number only when the string holds exactly one figure
    that is not a rate, a range, a percentage, a bound or words; dollar is True only when the dollar sign itself is printed.
    kind: 'single' | 'rate' | 'range' | 'percentage' | 'bound' | 'two figures' | 'words'. Never guesses a size."""
    t = norm(s)
    out = dict(value=None, dollar='$' in t, approx=bool(_APPROX.search(t)), kind='single', why='')
    if re.search(r'%|\bpercent\b', t, re.I):
        out.update(kind='percentage', why='a percentage of a budget, not a dollar figure')
        return out
    if _BOUND.search(t):
        out.update(kind='bound', why='a bound ("more than", "up to"), not a figure')
        return out
    if _RATE.search(t):
        out.update(kind='rate', why='a rate (per year, per month, per country or each)')
        return out
    t2 = _DATES.sub(' ', t)
    if re.search(r'\d\s*(?:-|to)\s*\$?\d', t2):
        out.update(kind='range', why='a range of figures')
        return out
    figs = list(_FIG.finditer(t2))
    if not figs:
        out.update(kind='words', why='an amount in words, not a figure')
        return out
    if len(figs) > 1:
        out.update(kind='two figures', why='two or more figures in one string')
        return out
    m = figs[0]
    v = float(m.group('num').replace(',', ''))
    u = (m.group('unit') or '').lower()
    v *= _MULT.get(u, 1)
    out['value'] = int(round(v))
    return out


PARSER_TESTS = [   # (printed, value or None, dollar, kind): the brief's eight test strings first, then strings of the table
    ('$4.5M', 4500000, True, 'single'),
    ('$7,500,000', 7500000, True, 'single'),
    ('10,650,000', 10650000, False, 'single'),
    ('USD $ 2 million', 2000000, True, 'single'),
    ('$250k; $450k', None, True, 'two figures'),
    ('roughly $5.5K in digital ads monthly', None, True, 'rate'),
    ('1-3% of total budget', None, False, 'percentage'),
    ('a couple of hundred thousand dollars', None, False, 'words'),
    ('$0.450M', 450000, True, 'single'),
    ('$2,346,445.00', 2346445, True, 'single'),
    ('(SBU) Approximately $14M since February 2022', 14000000, True, 'single'),
    ('Approx. $631,350 for disinformation related activities', 631350, True, 'single'),
    ('$6 K a year', None, True, 'rate'),
    ('$6,000 per year', None, True, 'rate'),
    ('$1 million per year', None, True, 'rate'),
    ('$4 million per year for 5 years ($20 million total)', None, True, 'rate'),
    ('We\'d need a minimum of $4 million per year', None, True, 'bound'),
    ('up to $80,000 per country', None, True, 'bound'),
    ('$5-10 million', None, True, 'range'),
    ('more than one million dollars', None, False, 'bound'),
    ('Initially $35 million; extended by $40 million', None, True, 'two figures'),
    ('$19M ($2M focusing on Combatting Disinformation activities)', None, True, 'two figures'),
    ('$50K budget, with $20K for ad buys', None, True, 'two figures'),
    ('$83,000 from Washington and $124,000 from the Mission', None, True, 'two figures'),
    ('USD 25,400,000', 25400000, False, 'single'),
    ('$24.7 million', 24700000, True, 'single'),
    ('$20 Million', 20000000, True, 'single'),
    ('$4M', 4000000, True, 'single'),
    ('$30K', 30000, True, 'single'),
    ('a couple of hundred thousand dollars for each', None, False, 'rate'),
    ('1-3 percent of the OU’s total program budget', None, False, 'percentage'),
]


def parser_selftest():
    bad = []
    for s, v, d, k in PARSER_TESTS:
        p = parse_amount(s)
        if (p['value'], p['dollar'], p['kind']) != (v, d, k):
            bad.append(f'{s!r}: got {(p["value"], p["dollar"], p["kind"])}, want {(v, d, k)}')
    return bad


def ordered_line(parse, scope):
    """The owner's rule 2 (v2 table): a single dollar figure with the dollar sign printed AND scope `own total`."""
    return parse['value'] is not None and parse['dollar'] and scope == 'own total'


WHY_SHORT = {'rate': 'a rate', 'range': 'a range', 'percentage': 'a percentage of a budget', 'bound': 'a bound, not a figure',
             'words': 'words, not a figure', 'two figures': 'two figures in one'}


def not_ordered_why(parse, scope, flag=''):
    """Why an `own total` line is set apart (other scopes say it with their scope mark)."""
    if scope != 'own total':
        return ''
    if flag:
        return FLAG_WHY[flag]
    if parse['value'] is None:
        return WHY_SHORT[parse['kind']]
    if not parse['dollar']:
        return 'no dollar sign printed'
    return ''


_FIGV = re.compile(r'(\d{1,3}(?:,\d{3})+(?:\.\d+)?|\d+(?:\.\d+)?)\s*(billion|million|thousand|bn|[MKB])?(?![A-Za-z0-9])', re.I)


def figure_values(s):
    """The figures a string prints, as numbers (units applied, dates left out): "$7.5 million" and "$7,500,000" give the same."""
    t = _DATES.sub(' ', norm(s))
    return tuple(int(round(float(m.group(1).replace(',', '')) * _MULT.get((m.group(2) or '').lower(), 1))) for m in _FIGV.finditer(t))


# ------------------------------------------------------------------------------------------------ the lines of the figure
def place_of(a):
    """The first place the countries field names; '' when it names none or only 'global' (agency-wide)."""
    for c in [x.strip() for x in a['countries'].split(';')]:
        if c and c.lower() not in ('global', 'worldwide'):
            return c
    return ''


SUPERVISOR_PAIRS = [('c1_05-a009', 'c1_06-a003')]    # rule 7: drawn as a kept-apart pair; the supervisor's, not in merge_decisions
GRADE_RANK = {'paid for': 0, 'done': 1, 'proposed': 2, 'discussed': 3}


def hand_files():
    return ({r['row']: r for r in read_tsv(QUOTES)}, {r['row']: r['reason'] for r in read_tsv(LEFT_OUT)},
            {r['row']: r for r in read_tsv(FOLD)}, {r['activity_id']: r for r in read_tsv(SCOPE_REASONS)})


def amount_parts(amount):
    """The figures of a table cell that a reader joined with semicolons, each to be found on the page."""
    return [p.strip() for p in amount.split(';') if p.strip()]


def page_label(pages):
    if len(pages) == 1:
        return f'p. {pages[0]}'
    if len(pages) == 2 and pages[1] == pages[0] + 1:
        return f'pp. {pages[0]}-{pages[1]}'
    return 'pp. ' + ', '.join(str(p) for p in pages)


FLAG_WHY = {'ceiling': 'a ceiling, as the page prints it'}


def build_lines():
    """Every figure line from amounts.v2.tsv, grouped by activity (rules 1-4, 8, 11 of the owner's v2 check).
    A line: the rows of one activity that print the same figure with the same `scope_for_the_catalogue_activity`. Rows printing the
    same string with different grades are one line with the firmest grade (rule 4); the same figure printed two ways is one line when
    the grade is the same too, drawn in the form of the row drawn, "also printed as" the others (rule 3); rows of scope `unclear` are
    never drawn (rule 1); the joined Nepal strings are folded into the string their page prints (rule 8). The row drawn: among the
    rows of the line's grade, one from a document the catalogue marks final, then the earliest in the table. The page cited is the
    row's `page_of_the_for_words` (rule 11)."""
    A, C, am = activities(), catalogue_rows(), amounts()
    Q, OUT, FO, SR = hand_files()
    ids = list(dict.fromkeys(r['activity_id'] for r in am))
    not_plain = [a for a in ids if not plain_tests(A[a])]
    lines, unclear_only, unclear_rows, left_rows = collections.OrderedDict(), [], [], []
    for a in ids:
        if a in not_plain:
            continue
        rs = [dict(r) for r in am if r['activity_id'] == a]
        unclear_rows += [r['row'] for r in rs if r['scope_for_the_catalogue_activity'] == 'unclear']
        left_rows += [r['row'] for r in rs if r['row'] in OUT]
        rs = [r for r in rs if r['scope_for_the_catalogue_activity'] != 'unclear' and r['row'] not in OUT]
        if not rs:
            unclear_only.append(a)
            continue
        for r in rs:
            r['printed'] = FO[r['row']]['printed_string'] if r['row'] in FO else r['amount_as_printed']
            r['sc'] = r['scope_for_the_catalogue_activity']
        # rule 4: same string and scope -> one group, grade = the firmest
        by = collections.OrderedDict()
        for r in rs:
            by.setdefault((r['printed'], r['sc']), []).append(r)
        groups = []
        for (printed, sc), g in by.items():
            grade = min((r['grade'] for r in g), key=GRADE_RANK.get)
            groups.append(dict(printed=printed, sc=sc, rows=g, grade=grade, fig=figure_values(printed)))
        # rule 3: the same figure printed two ways, same scope and grade -> one line
        merged = []
        for g in groups:
            hit = next((m for m in merged if m['fig'] == g['fig'] and m['sc'] == g['sc'] and m['grade'] == g['grade'] and m['fig']), None)
            if hit:
                hit['parts'].append(g)
            else:
                merged.append(dict(fig=g['fig'], sc=g['sc'], grade=g['grade'], parts=[g]))
        out = []
        for m in merged:
            allrows = [r for g in m['parts'] for r in g['rows']]
            cand = [r for r in allrows if r['grade'] == m['grade']]
            finals = [r for r in cand if C[r['row']]['doc_status'] == 'final']
            drawn = (finals or cand)[0]
            printed = next(g['printed'] for g in m['parts'] if drawn in g['rows'])
            also = [g['printed'] for g in m['parts'] if g['printed'] != printed]
            p = parse_amount(printed)
            flag = Q.get(drawn['row'], {}).get('flag', '')
            ordered = ordered_line(p, m['sc']) and not flag
            docs = list(dict.fromkeys(C[r['row']]['document'] for r in allrows))
            grades = collections.Counter(r['grade'] for r in allrows)
            doc = C[drawn['row']]['document']
            pages = {int(drawn['page_of_the_for_words'])}
            if not all(on_page(doc, int(drawn['page_of_the_for_words']), x) for x in amount_parts(printed)) and \
                    all(on_page(doc, int(drawn['page']), x) for x in amount_parts(printed)):
                pages.add(int(drawn['page']))      # the amount stands on the row's page, its words on page_of_the_for_words
            out.append(dict(act=a, amount=printed, also=also, rows=[r['row'] for r in allrows], docs=docs, drawn=drawn['row'],
                            n=drawn['_n'], grade=m['grade'], scope=m['sc'], parse=p, ordered=ordered,
                            why=not_ordered_why(p, m['sc'], flag), flag=flag, doc=doc, pages=sorted(pages),
                            page=drawn['page_of_the_for_words'], table_page=drawn['page'], title=drawn['document_title'],
                            doc_status=C[drawn['row']]['doc_status'], grades=sorted(grades), grade_counts=dict(grades),
                            scopes=sorted({r['sc'] for r in allrows}), old_scopes=sorted({r['scope'] for r in allrows}),
                            scope_note=' | '.join(dict.fromkeys(r['scope_note'] for r in allrows)), scope_reason=SR.get(a, {}).get('reason', '') if m['sc'] == 'own, one of several figures' else '',
                            folded=[r['row'] for r in allrows if r['row'] in FO],
                            for_words=drawn['what_the_document_says_it_is_for'], quote=Q.get(drawn['row'], {}).get('quote', '')))
        out.sort(key=lambda L: (0, -L['parse']['value'], L['n']) if L['ordered'] else (1, 0, L['n']))
        lines[a] = out
    return dict(ids=ids, drawn=list(lines), lines=lines, left_unclear=unclear_only, left_not_plain=not_plain,
                unclear_rows=unclear_rows, left_rows=left_rows, acts=A, crow=C, am=am, Q=Q, OUT=OUT, FO=FO, SR=SR)


def activity_group(lines_of_act):
    """PAID FOR when any line's badge is paid for, else PROPOSED (each line keeps its own badge)."""
    return 'paid for' if any(L['grade'] == 'paid for' for L in lines_of_act) else 'proposed'


def key_size(lines_of_act):
    vals = [L['parse']['value'] for L in lines_of_act if L['ordered']]
    return max(vals) if vals else None


def all_pairs():
    """The catalogue's kept-apart pairs plus the supervisor's (rule 7)."""
    return keep_pairs() | {tuple(sorted(p)) for p in SUPERVISOR_PAIRS}


def layout(D, order='size'):
    """The figure's order: {group: [entry...]}, entry = dict(act, depth, role). Groups: PAID FOR then PROPOSED (activity_group).
    Inside a group, blocks: a program with its drawn parts under it (a part goes under its program; role 'part', depth 1); the
    members of a kept-apart group that share the grade group set next to each other (role 'mate'), largest first. A mate of a part
    is NOT taken into the program's block (rule 6). Blocks by --order:
    size: blocks with an ordered line first, by the largest ordered line of the block (a program's block: of the program and its
          parts; ties by place), then the blocks with no ordered line (set apart), by place;
    place: alphabetical by place (the first place the countries field names), agency-wide last. Inside a program, parts follow the
          same key."""
    A, lines = D['acts'], D['lines']
    drawn = D['drawn']
    grp = {a: activity_group(lines[a]) for a in drawn}
    dset = set(drawn)
    parent = {}
    for a in drawn:
        p = A[a]['part_of'].strip()
        if p and p in dset and grp[p] == grp[a]:
            parent[a] = p
    edges = [e for e in all_pairs() if e[0] in dset and e[1] in dset]
    comps = [c for c in components(drawn, edges) if len(c) > 1]
    comp_of = {i: k for k, c in enumerate(comps) for i in c}

    def place_key(a):
        pl = place_of(A[a])
        return (1, '', A[a]['label'].lower()) if not pl else (0, pl.lower(), A[a]['label'].lower())

    def size_of(a):
        vals = [key_size(lines[x]) for x in [a] + [k for k in drawn if parent.get(k) == a]]
        vals = [v for v in vals if v is not None]
        return max(vals) if vals else None

    def own_key(a):
        if order == 'size':
            v = size_of(a)
            return (0, -v, place_key(a)) if v is not None else (1, 0, place_key(a))
        return (0, 0, place_key(a))

    def mates(a, pool):
        return [m for m in sorted(pool, key=own_key) if m != a and a in comp_of and comp_of.get(m) == comp_of[a]]

    out = collections.OrderedDict((g, []) for g in GRADES)
    for g in GRADES:
        members = [a for a in drawn if grp[a] == g]
        placed = set()
        tops = [a for a in members if a not in parent]
        for a in sorted(tops, key=own_key):
            if a in placed:
                continue
            blk = [(a, 'top')] + [(m, 'mate') for m in mates(a, tops) if m not in placed]
            for b, role in blk:
                placed.add(b)
                out[g].append(dict(act=b, depth=0, role=role))
                for k in sorted([k for k in members if parent.get(k) == b], key=own_key):
                    if k in placed:
                        continue
                    placed.add(k)
                    out[g].append(dict(act=k, depth=1, role='part'))
        missing = [a for a in members if a not in placed]
        if missing:
            raise SystemExit(f'layout: activities not placed: {missing}')
    return out, parent, comps, comp_of, grp


def block_size(D, out, e_index, g):
    """The size key of the block an entry leads (for the section split): the largest ordered line of the entry, its mates and parts."""
    es = out[g]
    i = e_index
    acts = [es[i]['act']]
    j = i + 1
    while j < len(es) and es[j]['role'] in ('mate', 'part'):
        acts.append(es[j]['act'])
        j += 1
    vals = [key_size(D['lines'][a]) for a in acts]
    vals = [v for v in vals if v is not None]
    return max(vals) if vals else None
