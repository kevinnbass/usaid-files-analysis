"""House style and bookkeeping shared by every cut's build script.

REPACKAGED for the analysis repository (figures/<name>/build/): the drawing code is the drawing house's own (the cut
figures of 2026-12-07), unchanged; what changed is where it reads: the table and the CUTS.md beside it from the analysis repository
(versions/2026-12-07a/cuts/), the pins from build/INPUTS.tsv (sha256 of every input), the programs sentence from
versions/2026-12-07a/programs_and_parts.tsv and catalogue_activities.tsv of the same version (the drawing read the same 45 program
and part pairs from the compiler's activities file of version 2026-12-07a), and the output folder is a new one given with --out
(default ./rebuilt_<cut>), never the published picture's folder. No path of the compiler's machine is left.

Style taken from the owner's posted figure (the compiler's scripts/build_figure.py): Inter, the ink colors, the four blues
for Paid for / Done / Proposed / Discussed, the "What this does not show." foot. Type is at least half again as large.

Bookkeeping: every piece of text drawn goes through Page.text(), which records (kind, text, sources) in elements.tsv; every number in
a piece of text must have one source in order: table|<key column>=<key>|<column>, cuts|<what> (a sentence of the owner's CUTS.md
beside the table), rule|<how it is computed from the table>, or fixed|<why the number is not data> (a date). Marks (bars, shaded
countries, segments) are recorded with Page.mark(). check_figure.py re-reads the table and compares.
"""
import csv
import datetime
import hashlib
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))          # <analysis>/figures/<name>/build
ROOT = HERE
ANALYSIS = {'root': None}                                   # set by parse_args: the root of the analysis repository
TABLE_OF = {'cut1_map': 'versions/2026-12-07a/cuts/places.tsv', 'cut8_overlaps': 'versions/2026-12-07a/cuts/overlaps.tsv',
            'cut3_platforms': 'versions/2026-12-07a/cuts/platforms.v2.tsv'}
PUBLISHED_DIR = {'cut1_map': 'figures/map', 'cut8_overlaps': 'figures/overlaps', 'cut3_platforms': 'figures/platforms'}

SOURCES_LINE = ("Sources: USAID Files, usaid.gov; author's table of quoted passages, version of Dec. 7, 2026, the one in the first figure "
                "(every count resolves to document, page and quotation).")
SOURCES_SRC = ['fixed|version date (day)', 'fixed|version date (year)']
SEL = "The administration chose which files to post, so nothing here is a share of USAID's work or budget."
UNIVERSE = 'activities documented in the files posted on usaid.gov as the USAID Files'
OWNER_UNIVERSE = 'activities documented in the posted files'
DRAFT_TEXT = 'DRAFT: numbers not final'

GRADES = ['paid_for', 'done', 'proposed', 'discussed']
GRADE_WORDS = {'paid_for': 'Paid for', 'done': 'Done', 'proposed': 'Proposed', 'discussed': 'Discussed'}
RAMP = {'paid_for': '#0e3d7e', 'done': '#1b64be', 'proposed': '#338ced', 'discussed': '#84b9f3'}
INK_ON = {'paid_for': '#ffffff', 'done': '#ffffff', 'proposed': '#ffffff', 'discussed': '#0b0b0b'}
INK, INK2, GRID, AXIS, CONTEXT = '#191919', '#666666', '#e7e7e7', '#c2c2c2', '#8a8a8a'
TESTS = {'T1': 'Asking platforms to remove, restrict or flag content',
         'T2': 'Monitoring what people, pages and outlets say',
         'T3': 'Paid or unattributed messaging to shift what audiences believe',
         'T4': 'Support to political actors abroad',
         'T5': "Promoting USAID's own image",
         'T6': 'Reaching or concerning audiences in the United States'}

NUM = re.compile(r'\d{1,3}(?:,\d{3})+|\d+(?:\.\d+)?')


def nums(s):
    return NUM.findall(s)


def to_int(s):
    return int(str(s).replace(',', ''))


def sha256(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


def utc_now():
    return datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')


def read_table(path, rename=None):
    """A tab-separated table; lines starting with # are its head (the counting rule). Returns (columns, rows, head_lines)."""
    head, body = [], []
    with open(path, newline='', encoding='utf-8') as f:
        for line in f:
            (head if line.startswith('#') else body).append(line)
    rows = list(csv.DictReader(body, delimiter='\t'))
    cols = list(rows[0].keys()) if rows else next(csv.reader(body[:1], delimiter='\t'), [])
    if rename:
        for old, new in rename.items():
            for r in rows:
                if old in r:
                    r[new] = r.pop(old)
            cols = [new if c == old else c for c in cols]
    return cols, rows, head


def need(cols, wanted, path):
    missing = [c for c in wanted if c not in cols]
    if missing:
        sys.exit(f'{path}: missing column(s) {missing}; has {cols}. Rename with --rename old=new.')


def find_analysis():
    d = HERE
    while True:
        if os.path.isdir(os.path.join(d, 'versions')) and os.path.exists(os.path.join(d, 'row_tests.tsv')):
            return d
        up = os.path.dirname(d)
        if up == d:
            return None
        d = up


def parse_args(argv, cut):
    """The table path is an optional positional argument (default: the table the published picture was drawn from, in the analysis
    repository). Flags: --analysis ROOT, --final, --rename old=new (repeatable), --out DIR (a new folder; default ./rebuilt_<cut>)."""
    import argparse
    ap = argparse.ArgumentParser(prog=cut)
    ap.add_argument('table', nargs='?')
    ap.add_argument('--analysis', help="root of the analysis repository (default: found from this script's place)")
    ap.add_argument('--final', action='store_true')
    ap.add_argument('--rename', action='append', default=[])
    ap.add_argument('--out', default=os.path.join(os.getcwd(), f'rebuilt_{cut}'))
    ap.add_argument('--plant-overlap', action='store_true', help='control: put one line on the title; the layout check must refuse')
    ap.add_argument('--look', help='a scratch folder: save there even with layout faults, to look at them (never the published folder)')
    ap.add_argument('--height', type=float, help='canvas height in inches (set by the script itself when a longer foot needs room)')
    ap.add_argument('--version', help="the catalogue version the table belongs to, e.g. 2026-12-07b; needed for any version but 2026-12-07a")
    a = ap.parse_args(argv)
    A = os.path.abspath(a.analysis) if a.analysis else find_analysis()
    if not A or not os.path.isdir(os.path.join(A, 'versions')):
        sys.exit('analysis repository not found: give --analysis <root of the analysis repository>')
    ANALYSIS['root'] = A
    if not a.table:
        a.table = os.path.join(A, TABLE_OF[cut])
    if a.look:
        a.out = a.look
    a.rename = dict(x.split('=', 1) for x in a.rename)
    a.out = os.path.abspath(a.out)
    if os.path.realpath(a.out) == os.path.realpath(os.path.join(A, PUBLISHED_DIR[cut])) or \
            os.path.realpath(a.out).startswith(os.path.realpath(os.path.join(A, 'versions')) + os.sep):
        sys.exit(f'--out {a.out} is a folder of the published figures: give a new folder')
    if '--height' not in argv and os.path.exists(os.path.join(a.out, f'{cut}.png' if a.final else f'DRAFT_{cut}.png')):
        sys.exit(f'{a.out} already holds a picture of {cut}: nothing is overwritten (give a new folder)')
    return a


def pinned_check(table_path):
    """Refuse a table whose sha256 differs from its pin in build/INPUTS.tsv (by file name, analysis repository)."""
    name = os.path.basename(table_path)
    pins = [r['sha256'] for r in csv.DictReader(open(os.path.join(HERE, 'INPUTS.tsv'), encoding='utf-8'), delimiter='\t')
            if os.path.basename(r['path']) == name and r['repository'] == 'analysis']
    got = sha256(table_path)
    if not pins:
        sys.exit(f'{table_path}: no pin for {name} in build/INPUTS.tsv')
    if got not in pins:
        sys.exit(f'{table_path}: sha256 {got} is none of the pins for {name} in build/INPUTS.tsv: refused')
    print(f'table {table_path} sha256 {got} (matches its pin in build/INPUTS.tsv)')
    return got


FIRST_VERSION = '2026-12-07a'


def version_info(a, table_path):
    """Wording that names the catalogue version. Version 2026-12-07a is the one in the main figure as first posted ("the first figure"); any
    other version must be named with --version, and the build refuses when CUTS.md beside the table names a different one."""
    p = os.path.join(os.path.dirname(os.path.abspath(table_path)), 'CUTS.md')
    named = None
    if os.path.exists(p):
        m = re.search(r'version (\d{4}-\d{2}-\d{2}[a-z]?)', open(p, encoding='utf-8').readline())
        named = m.group(1) if m else None
    v = a.version or named or FIRST_VERSION
    if named and v != named:
        sys.exit(f'{table_path}: CUTS.md names version {named}, not {v}: pass --version {named}')
    if v != FIRST_VERSION and not a.version:
        sys.exit(f'{table_path}: version {v}: pass --version {v}')
    if v == FIRST_VERSION:
        return {'name': v, 'of': 'of the first figure', 'sources': SOURCES_LINE, 'sources_src': SOURCES_SRC,
                'counts': "the first figure's activity counts", 'line': "the first figure's line for this test",
                'sources_short': "version of Dec. 7, 2026, the one in the first figure", 'sources_short_src': SOURCES_SRC}
    vs = [f'version|{v}'] * len(nums(v))
    return {'name': v, 'of': f"of the catalogue's version {v}",
            'sources': f"Sources: USAID Files, usaid.gov; author's table of quoted passages, version {v} (every count resolves to document, page and quotation).",
            'sources_src': vs, 'counts': "the catalogue's activity counts", 'line': f"the line for this test in version {v}",
            'sources_short': f'version {v}', 'sources_short_src': vs}


# The owner's ruling of 2026-12-07 (via the supervisor): every picture that gives 410 as a count of activities carries one sentence
# saying how many of the 410 are programs described as a whole whose named parts are also counted. The drawing read the field
# `umbrella_of` of the compiler's activities file of version 2026-12-07a; the analysis repository holds the same 45 program and part
# pairs as versions/2026-12-07a/programs_and_parts.tsv, and the version's 410 records as versions/2026-12-07a/catalogue_activities.tsv.
UMBRELLA_FILE = 'versions/2026-12-07a/programs_and_parts.tsv'
UMBRELLA_RECORDS = 'versions/2026-12-07a/catalogue_activities.tsv'


def umbrella_counts():
    """(activities of the version, programs with named parts, distinct named parts)."""
    A = ANALYSIS['root']
    with open(os.path.join(A, UMBRELLA_RECORDS), newline='', encoding='utf-8') as f:
        n_acts = sum(1 for _ in csv.DictReader(f, delimiter='\t'))
    with open(os.path.join(A, UMBRELLA_FILE), newline='', encoding='utf-8') as f:
        pp = list(csv.DictReader(f, delimiter='\t'))
    return n_acts, len({r['program'] for r in pp}), len({r['part'] for r in pp})


def umbrella_sentence(V, md):
    """(text, sources) of the programs sentence; the record count of the file must equal the version's activity count in CUTS.md."""
    pinned_check(os.path.join(ANALYSIS['root'], UMBRELLA_FILE))
    pinned_check(os.path.join(ANALYSIS['root'], UMBRELLA_RECORDS))
    n_file, n_umb, n_parts = umbrella_counts()
    n_all = cuts_number(md, r'This version holds (\d+) activities')
    if n_all is None or n_all != n_file:
        sys.exit(f'programs sentence: CUTS.md gives {n_all} activities but {UMBRELLA_RECORDS} holds {n_file}: wrong file for this version')
    text = (f'{n_umb} of the {n_all} activities {V["of"]} are programs described as a whole whose {n_parts} named parts are also '
            'counted.')
    return text, ['umbrella|activities with umbrella_of', 'cuts|This version holds N activities', 'umbrella|distinct parts named in umbrella_of']


def cuts_md(table_path):
    p = os.path.join(os.path.dirname(os.path.abspath(table_path)), 'CUTS.md')
    return (p, open(p, encoding='utf-8').read()) if os.path.exists(p) else (None, '')


def cuts_number(md, pattern, group=1):
    """A number the owner states in CUTS.md beside the table, by a regex over its whitespace-flattened text."""
    m = re.search(pattern, ' '.join(md.split()))
    return int(m.group(group).replace(',', '')) if m else None


def fill_template(template, fields):
    """fields: name -> (value, source or None). Returns (text, [(number, source)] in order of appearance)."""
    out, srcs, pos = [], [], 0
    for m in re.finditer(r'\{(\w+)\}', template):
        lit = template[pos:m.start()]
        if nums(lit):
            sys.exit(f'claim template: a typed number in {lit!r}')
        out.append(lit)
        v, src = fields[m.group(1)]
        v = str(v)
        for n in nums(v):
            if not src:
                sys.exit(f'claim template field {m.group(1)}: number {n} without a source')
            srcs.append((n, src))
        out.append(v)
        pos = m.end()
    lit = template[pos:]
    if nums(lit):
        sys.exit(f'claim template: a typed number in {lit!r}')
    out.append(lit)
    return ''.join(out), srcs


def fmt(n):
    return f'{int(n):,}'


class Page:
    def __init__(self, W, H, dpi=200):
        import matplotlib
        matplotlib.use('Agg')
        import matplotlib.pyplot as plt
        from matplotlib import font_manager
        fam = 'Inter' if any(f.name == 'Inter' for f in font_manager.fontManager.ttflist) else 'DejaVu Sans'
        plt.rcParams.update({'font.family': fam, 'svg.fonttype': 'none', 'svg.hashsalt': 'cut'})
        self.plt = plt
        self.W, self.H, self.DPI = W, H, dpi
        self.fig = plt.figure(figsize=(W, H), dpi=dpi, facecolor='white')
        self.rend = self.fig.canvas.get_renderer()
        self.elements = []        # (kind, text, sources)
        self.marks = []           # (kind, value, source)
        self.axes = []
        self.no_overlap_check = set()
        self.version = FIRST_VERSION

    def X(self, inch):
        return inch / self.W

    def Y(self, t):
        return 1 - t / self.H

    def wrap(self, s, width, **kw):
        probe, lines, cur = self.fig.text(0, 0, '', **kw), [], ''
        for para in s.split('\n'):
            cur = ''
            for word in [w for w in para.split(' ') if w]:     # a no-break space (U+00A0) keeps a number with its noun
                trial = f'{cur} {word}' if cur else word
                probe.set_text(trial)
                if cur and probe.get_window_extent(self.rend).width / self.DPI > width:
                    lines.append(cur)
                    cur = word
                else:
                    cur = trial
            lines.append(cur)
        probe.remove()
        return '\n'.join(lines)

    def text(self, x, t, s, kind, sources=(), width=None, ax=None, **kw):
        """Draw text at x inches from the left, t inches from the top (or in data coordinates of ax). Records the element."""
        sources = list(sources)
        flat = ' '.join(s.split())
        counted = [x for x in sources if not x.startswith('zero|')]     # zero|<table source>: a word such as "none" that says a cell is 0
        if len(nums(flat)) != len(counted):
            sys.exit(f'element {kind!r}: {len(nums(flat))} numbers {nums(flat)} but {len(counted)} sources {counted}')
        if width:
            s = self.wrap(s, width, **kw)
        self.elements.append((kind, flat, ' ; '.join(sources)))
        if ax is not None:
            return ax.text(x, t, s, **kw)
        return self.fig.text(self.X(x), self.Y(t), s, **kw)

    def header(self, left, right, title, tsrc, sub, ssrc, t0=0.50, tsize=38, ssize=21):
        kw = dict(fontsize=tsize, fontweight='semibold', color=INK, va='top', linespacing=1.15)
        a = self.text(left, t0, title, 'title', tsrc, width=right - left, **kw)
        t = t0 + self.height(a) + 0.28
        kw = dict(fontsize=ssize, color=INK2, va='top', linespacing=1.35)
        b = self.text(left, t, sub, 'subtitle', ssrc, width=right - left, **kw)
        return t + self.height(b)

    def foot(self, left, right, t, text, srcs, sources_line, ssrcs, fsize=16, ssize=14):
        kw = dict(fontsize=fsize, color=INK2, va='top', linespacing=1.4)
        a = self.text(left, t, text, 'foot', srcs, width=right - left, **kw)
        st = t + self.height(a) + 0.22
        b = self.text(left, st, sources_line, 'sources', ssrcs, width=right - left, fontsize=ssize, color=INK2, va='top', linespacing=1.35)
        return st + self.height(b)

    def mark(self, kind, value, source):
        self.marks.append((kind, str(value), source))

    def height(self, artist):
        return artist.get_window_extent(self.rend).height / self.DPI

    def width(self, artist):
        return artist.get_window_extent(self.rend).width / self.DPI

    def layout_faults(self, extra_artists=()):
        self.fig.canvas.draw()
        items = list(self.fig.texts)
        for ax in self.fig.axes:
            items += list(ax.texts)
            lo, hi = ax.get_xlim()
            if ax.xaxis.get_visible() and ax.axison:
                items += [tk.label1 for tk in ax.xaxis.get_major_ticks() if lo <= tk.get_loc() <= hi and tk.label1.get_visible()]
                if ax.xaxis.label.get_text():
                    items.append(ax.xaxis.label)
        items += list(extra_artists)
        boxes = [(' '.join(t.get_text().split())[:40], t.get_window_extent(self.rend), t) for t in items
                 if t.get_text().strip() and t.get_visible() and t not in self.no_overlap_check]
        faults = []
        W, H = self.W * self.DPI, self.H * self.DPI
        for k, (name, b, _) in enumerate(boxes):
            if b.x0 < 0 or b.y0 < 0 or b.x1 > W or b.y1 > H:
                faults.append(f'"{name}" leaves the page')
            for name2, b2, _ in boxes[k + 1:]:
                if min(b.x1, b2.x1) - max(b.x0, b2.x0) > 1 and min(b.y1, b2.y1) - max(b.y0, b2.y0) > 1:
                    faults.append(f'"{name}" overlaps "{name2}"')
        return faults

    def draft_mark(self):
        t = self.fig.text(0.5, 0.5, DRAFT_TEXT, fontsize=96, color='#9a9a9a', alpha=0.30, ha='center', va='center',
                          rotation=22, fontweight='bold', zorder=50)
        self.no_overlap_check.add(t)
        self.elements.append(('draft mark', DRAFT_TEXT, ''))

    def save(self, out, cut, final, table_path, extra_inputs=(), claim=None, faults_ok=False, extra_artists=()):
        faults = self.layout_faults(extra_artists)
        if faults and '--look' in sys.argv:
            print('LOOK ONLY, layout faults: ' + '; '.join(faults))
            faults_ok = True
        if faults and not faults_ok:
            sys.exit(f'{cut}: picture not saved: {len(faults)} layout faults: ' + '; '.join(faults[:12]))
        if not final:
            self.draft_mark()
        os.makedirs(out, exist_ok=True)
        stem = cut if final else f'DRAFT_{cut}'
        png, svg = os.path.join(out, stem + '.png'), os.path.join(out, stem + '.svg')
        self.fig.savefig(png, dpi=self.DPI, facecolor='white')
        self.fig.savefig(svg, facecolor='white')
        from PIL import Image
        im = Image.open(png)
        copies = {}
        for wpx in (1200, 560):
            p = os.path.join(out, f'{stem}_{wpx}.png')
            im.resize((wpx, round(im.height * wpx / im.width)), Image.LANCZOS).save(p)
            copies[wpx] = p
        with open(os.path.join(out, 'elements.tsv'), 'w', newline='', encoding='utf-8') as f:
            w = csv.writer(f, delimiter='\t', lineterminator='\n')
            w.writerow(['element', 'kind', 'text', 'source'])
            for k, (kind, text, src) in enumerate(self.elements, 1):
                w.writerow([f'E{k:03d}', kind, text, src])
            for k, (kind, value, src) in enumerate(self.marks, 1):
                w.writerow([f'M{k:03d}', 'mark: ' + kind, value, src])
        if claim:
            text, srcs = claim
            with open(os.path.join(out, 'claim.txt'), 'w', encoding='utf-8') as f:
                f.write(text + '\n')
            with open(os.path.join(out, 'claim_sources.tsv'), 'w', newline='', encoding='utf-8') as f:
                w = csv.writer(f, delimiter='\t', lineterminator='\n')
                w.writerow(['number', 'source'])
                for n, s in srcs:
                    w.writerow([n, s])
        man = {'cut': cut, 'mode': 'final' if final else 'draft', 'built_utc': utc_now(),
               'table': os.path.abspath(table_path), 'table_sha256': sha256(table_path),
               'inputs': {os.path.abspath(p): sha256(p) for p in extra_inputs if p and os.path.exists(p)},
               'script': os.path.abspath(sys.argv[0]), 'script_sha256': sha256(sys.argv[0]),
               'picture_png': png, 'picture_svg': svg, 'png_sha256': sha256(png), 'svg_sha256': sha256(svg),
               'size_px': [round(self.W * self.DPI), round(self.H * self.DPI)], 'layout_faults': faults, 'version': self.version,
               'copies': {str(k): v for k, v in copies.items()}}
        with open(os.path.join(out, 'build.json'), 'w', encoding='utf-8') as f:
            json.dump(man, f, indent=1)
        print(f'{cut}: read table {table_path} sha256 {man["table_sha256"]}')
        print(f'{cut}: wrote {png} ({man["size_px"][0]} x {man["size_px"][1]}), {len(self.elements)} text elements, {len(self.marks)} marks'
              + (f'; claim {len(claim[0])} characters' if claim else ''))
        return man
