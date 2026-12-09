#!/usr/bin/env python3
"""check_changes_entry.py: the templates of the CHANGES entries that the build makes, and the check that counts every figure of such an
entry again from this release's own tables (builder readmefix8, round 12, 2026-12-08; docs/waves/README_FIX8_BRIEF.md, Part 2, and the
design note docs/waves/readme_corrections_DESIGN.md, attack A4 i as extended by the supervisor).

An entry about a check of the texts, about a figure pack added by itself, or about a pack already in the repository that has since
been posted (template `posted`, builder postedmark), or about a further post of a pack already posted (template `further`, builder
postedadd: its post, its served pictures and the best match of each among all pictures, a picture of the pack's `corrected/` named so),
is not written by hand: the build fills fixed sentences (the
templates below) with fields, each counted by a rule from a table of the release, and writes every field to
`method/checks/changes_entry_fields.tsv` (version, field, value, table, rule). Words given to a template by hand (a pack's label, what it
is, its software stack) are fields too, with the rule `given by hand`: they are not counted, and the next reader's check of the texts
reads them. Items of an entry after its templated items are written by hand and go to that check as well.

Run, in the folder of the release (standard library only; Python 3.8 or later):
    python3 -I method/scripts/check_changes_entry.py [--previous <folder of the previous release>]
        counts every field of every templated entry again from the release's tables and compares it with the fields table, and the
        templated items of each entry with the entry in CHANGES.md; ends `ENTRY PASS: ...` (exit 0) or lists each difference and ends
        `ENTRY FAIL: <n> differences` (exit 1).
        The previous release (for the corrections of its entries and the files that changed against it) is read from this
        repository's history (the commit whose subject begins with its version), or from --previous.
    python3 -I method/scripts/check_changes_entry.py --control [--previous <folder>]
        the same on a copy of the few files it reads, with three changes made (a count in a table, a figure in the entry, a value in
        the fields table); ends `CONTROL PASS: 3 of 3 changes reported` when each change is reported.
"""
import collections, csv, hashlib, os, re, shutil, subprocess, sys, tempfile

csv.field_size_limit(2 ** 31 - 1)
FIELDS_TABLE = 'method/checks/changes_entry_fields.tsv'
# the files of the catalogue, its frozen versions and its pictures, which a release of the texts or of a pack must not change
PROTECTED = re.compile(r'\.png$|\.svg$|(^|/)(figure_)?elements[^/]*\.tsv$|(^|/)claims\.tsv$|(^|/)record\.tsv$|^cuts/.*\.tsv$|^versions/|'
                       r'^activities/|^figure/figure_|^row_tests\.tsv$|^CATALOGUE\.md$|^TESTS\.md$')
HAND = 'given by hand (not counted; the next reader\'s check of the texts reads it)'

TEXTS_CHECK = [
    '- **The {check} check of the texts** (wave {wave}): an independent reader read {statements} statements on a copy with {planted} planted '
    'figures and caught {caught} of them. Its verdicts: holds {holds}; does not hold {not_hold} (the planted figures among them); says more '
    'than the records {more}; cannot be checked from the records {cannot}; rests on the author\'s record (listed) {listed} (the {wave} line '
    'of `method/checks/readme_check_statements.tsv`).',
    '- Its {findings} findings, the planted figures left out, are in `{findings_table}` ({verdicts}), each with one disposition in '
    '`{dispositions_table}`: {dispositions}. Texts changed by a disposition: {changed_texts}.',
    '- `method/models.tsv` has a line for the wave {wave} (stage `lane wave {wave}`): {model}.',
    '- Not yet given to a reader\'s check: the {unchecked_n} statements of `{unchecked_table}` ({unchecked_outside} of them outside this '
    'file), those changed since the copy the {check} check read that no template of the build made.',
]
PACK = [
    '- **{label} (`posted/{name}/`).** {what}. {pics_word} ({pics}), with a table of every element drawn (`elements.tsv`, {n_el} elements) '
    'and of every claim (`claims.tsv`, {n_cl} lines); `check_figure.py`, which checks every element against the two repositories '
    '(`--control` plants changes that it must report); and the pack that rebuilds the pictures from the two repositories (`build/`, '
    '`REPRODUCE.md`; `RUN.txt`, the trial at this place, and `RUN.pack-trial.txt`, the trial its builder ran). {reads} {posted}',
    '- The pack was tried at its place, `posted/{name}/`, in {trial_copies}: {trial_result}.',
    '- `posted/match.tsv` holds {pairs} pairs of a served picture and a picture of this repository; the next best score of {raised} lines '
    'of the table of `POSTED.md` changed against release {previous}; `posted/served/` gains {served_new} pictures.',
    '- The texts that name the folders of `posted/` name `posted/{name}/`: the README\'s row of `posted/`, `POSTED.md`, `AGENTS.md` (the '
    'pack\'s commands, the lines they end with, and its software, stack {stack}), `FIELDS.md` (every column of the pack\'s tables) and '
    '`figures/README.md`; the texts of the pack ({pack_texts}) and these lines were not given to a reader\'s check before this release '
    'was built.',
]
POSTED = [      # postedmark (brief docs/waves/POSTED_MARK_BRIEF.md): a pack already in the repository, posted since
    '- **{label} (`posted/{name}/`) was posted** on X: {post}, {central} US Central time ({utc}; the time read from the post\'s id). X '
    'served {served_word} for it ({served_files}), matched to every picture of this repository by the measure of '
    '`method/scripts/match_posted.py` (both reduced to 128 x 128 grey and correlated; 1.000 is the same picture). Best match: {matches}. '
    '{on_post}',
    '- New against release {previous}, for this post: pictures in `posted/served/` (and lines of `posted/served/SERVED.tsv`) {served_new}; '
    'pairs in `posted/match.tsv` {pairs}; lines of the table of `POSTED.md` {rows_new}. The lines the build writes from its list of '
    'posted packs say that the pack was posted: its line in `POSTED.md`, its row in `AGENTS.md` and the README\'s row of `posted/`. Files '
    'of `posted/{name}/` changed against release {previous}: {pack_changed}.',
]
FURTHER = [      # postedadd (brief docs/waves/POSTED_ADD_POST_BRIEF.md): a further post of a pack already posted; its first post stays in the list
    '- **Posted again: {label} (`posted/{name}/`),** on X: {post}, {central} US Central time ({utc}; the time read from the post\'s id). '
    'X served {served_word} for it ({served_files}), matched to every picture of this repository by the measure of '
    '`method/scripts/match_posted.py` (both reduced to 128 x 128 grey and correlated; 1.000 is the same picture). Best match: {matches}. '
    '{on_post}',
    '- New against release {previous}, for this post: pictures in `posted/served/` (and lines of `posted/served/SERVED.tsv`) {served_new}; '
    'pairs in `posted/match.tsv` {pairs}; lines of the table of `POSTED.md` {rows_new}. Posts of the table that show pictures of the '
    'pack: {pack_posts}; the line of `posted/{name}/` in `POSTED.md` says so. Files of `posted/{name}/` changed against release '
    '{previous}: {pack_changed}.',
]
SCRIPTS = '- Scripts of `method/scripts/` changed or added against release {previous}: {scripts_changed}.'      # postedmark: once per entry with a `posted` template
COMMON = [
    '- Against release {previous}: of the files of the catalogue, its frozen versions and its pictures (pictures, element tables, claim '
    'tables, record and count tables), {protected_changed} changed or removed.',
    '- This entry is made by the build from its templates: every figure in its items above is a field, listed with the table and rule it '
    'is counted from in `method/checks/changes_entry_fields.tsv`, and `method/scripts/check_changes_entry.py` counts each again from this '
    'release\'s tables (`AGENTS.md` gives its command and the line it ends with). Items below this one written by hand, given to the next '
    'reader\'s check of the texts: {hand_n}.',
]
CORR_NONE = '- No statement of the entries below changed: each stands as release {previous} printed it.'
CORR_HEAD = ('- Statements of the entries below corrected through the build\'s list of corrections ({corrections_n}), each before and after '
             '(the reason of each is in the dispositions of the check that found it):')
ORD = {2: 'second', 3: 'third', 4: 'fourth', 5: 'fifth', 6: 'sixth', 7: 'seventh', 8: 'eighth', 9: 'ninth', 10: 'tenth', 11: 'eleventh',
       12: 'twelfth'}


def tsv(path):
    with open(path, newline='', encoding='utf-8') as fh:
        return list(csv.DictReader(fh, delimiter='\t'))


def entries(text):
    """[(version, the entry's text from its `## v` line, trailing new lines removed)] in the order of CHANGES.md."""
    out, cur = [], None
    for line in text.split('\n'):
        m = re.match(r'^## (v\d+\.\d+(?:\.\d+)?) ', line)
        if m:
            out.append([m.group(1), []]); cur = out[-1]
        if cur:
            cur[1].append(line)
    return [(v, '\n'.join(ls).rstrip('\n')) for v, ls in out]


def by_count(c):
    return ', '.join(f'{k} {n}' for k, n in sorted(c.items(), key=lambda x: (-x[1], x[0])))


def quoted(c):
    return ', '.join(f'"{k}" {n}' for k, n in sorted(c.items(), key=lambda x: (-x[1], x[0])))


def ticks(xs):
    xs = list(xs)
    if not xs:
        return 'none'
    return ', '.join(f'`{x}`' for x in xs[:-1]) + (' and ' if len(xs) > 1 else '') + f'`{xs[-1]}`'


class Previous:
    """The previous release: its CHANGES.md and MANIFEST.sha256, from a folder or from this repository's history."""

    def __init__(self, root, below, folder=None):
        """below: the versions of the entries below the templated one, newest first; the previous release is the first of them that
        the history holds (or the release in `folder`, which must be one of them)."""
        self.version, self.folder, self.commit, self.why = None, folder, None, ''
        if folder:
            with open(os.path.join(folder, 'VERSION'), encoding='utf-8') as fh:
                v = re.sub(r'-draft$', '', fh.read().strip()).split('-', 1)[-1]
            if v in below:
                self.version = v
            else:
                self.folder, self.why = None, f'{folder} holds release {v}, not an entry below this one'
            return
        if not os.path.isdir(os.path.join(root, '.git')):
            self.why = 'no history in this folder (give --previous <folder of the previous release>)'
            return
        r = subprocess.run(['git', '--no-optional-locks', '-C', root, 'log', '--format=%H %s'], capture_output=True, text=True)
        subj = [l.split(' ', 1) for l in r.stdout.split('\n') if ' ' in l]
        for v in below:
            c = [h for h, t in subj if t.startswith(v + ':')]
            if c:
                self.root, self.commit, self.version = root, c[0], v
                return
        self.why = 'no commit of the releases below this entry in the history (give --previous <folder>)'


    def ok(self):
        return bool(self.folder or self.commit)

    def read(self, rel):
        if self.folder:
            with open(os.path.join(self.folder, rel), encoding='utf-8') as fh:
                return fh.read()
        r = subprocess.run(['git', '--no-optional-locks', '-C', self.root, 'show', f'{self.commit}:{rel}'], capture_output=True, text=True)
        if r.returncode:
            raise FileNotFoundError(rel)
        return r.stdout


def manifest_text(text):
    return {l.split('  ', 1)[1]: l.split('  ', 1)[0] for l in text.split('\n') if '  ' in l}


def files_now(root):
    """{path: sha256} of this release: its MANIFEST.sha256, or, while the build is writing it, every file on disk (the sha256 only of
    those PROTECTED names, which is all the fields compare; the others by path)."""
    m = os.path.join(root, 'MANIFEST.sha256')
    if os.path.exists(m):
        with open(m, encoding='utf-8') as fh:
            return manifest_text(fh.read())
    out = {}
    for d, ds, fs in os.walk(root):
        ds[:] = [x for x in ds if x != '.git']
        for f in fs:
            rel = os.path.relpath(os.path.join(d, f), root).replace(os.sep, '/')
            if PROTECTED.search(rel):
                with open(os.path.join(d, f), 'rb') as fh:
                    out[rel] = hashlib.sha256(fh.read()).hexdigest()
            else:
                out[rel] = ''      # readmefix8: a file a field counts by path (posted/served/)
    return out


def posted_rows(text):
    """The rows of the table of POSTED.md: [{column: cell}]."""
    lines = [l for l in text.split('\n') if l.startswith('| ')]
    if not lines:
        return []
    head = [c.strip() for c in lines[0].strip('|').split('|')]
    return [dict(zip(head, [c.strip() for c in l.strip('|').split('|')])) for l in lines[1:] if not set(l) <= set('|-')]


# ---- the rules: each returns [(field, value, table, rule)] ----
def recount_texts_check(root, wave):
    out = []
    add = lambda f, v, t, r: out.append((f, str(v), t, r))
    st_t = 'method/checks/readme_check_statements.tsv'
    st = [r for r in tsv(os.path.join(root, st_t)) if r['lane_wave'] == wave]
    if len(st) != 1:
        raise ValueError(f'{st_t}: {len(st)} lines for the wave {wave}')
    s = st[0]
    for f, col in (('check', 'check'), ('statements', 'statements_read'), ('holds', 'holds'), ('not_hold', 'does_not_hold'),
                   ('more', 'says_more_than_the_records'), ('cannot', 'cannot_be_checked_from_the_records'),
                   ('listed', 'rests_on_the_authors_record_listed'), ('planted', 'planted_figures'), ('caught', 'planted_caught'),
                   ('findings_table', 'findings_table'), ('dispositions_table', 'dispositions_table')):
        add(f, s[col], st_t, f'the column `{col}` of its line for the wave {wave}')
    fi = tsv(os.path.join(root, s['findings_table']))
    di = tsv(os.path.join(root, s['dispositions_table']))
    if str(len(fi)) != s['findings']:
        raise ValueError(f'{st_t}: findings {s["findings"]}, but {s["findings_table"]} has {len(fi)} lines')
    if len(fi) != len(di) or any((a['file'], a['n']) != (b['file'], b['n']) for a, b in zip(fi, di)):
        raise ValueError(f'{s["findings_table"]} and {s["dispositions_table"]} do not pair line by line')
    add('findings', len(fi), s['findings_table'], 'its lines')
    add('verdicts', by_count(collections.Counter(r['verdict'] for r in fi)), s['findings_table'],
        'its lines by the column `verdict`, most first')
    add('dispositions', quoted(collections.Counter(r['disposition'] for r in di)), s['dispositions_table'],
        'its lines by the column `disposition`, most first')
    add('changed_texts', ticks(sorted({r['file'].split('/', 1)[1] for r in di if r['disposition'] in ('corrected', 'reworded')})),
        s['dispositions_table'], 'the texts (column `file`, without the repository) of its lines disposed `corrected` or `reworded`')
    mo = [r for r in tsv(os.path.join(root, 'method/models.tsv')) if r['stage'] == f'lane wave {wave}']
    if len(mo) != 1:
        raise ValueError(f'method/models.tsv: {len(mo)} lines for the stage lane wave {wave}')
    add('model', mo[0]['model'], 'method/models.tsv', f'the column `model` of its line `lane wave {wave}`')
    ut = f'method/checks/readme_changed_since_{wave}.tsv'
    u = tsv(os.path.join(root, ut))
    add('unchecked_table', ut, ut, f'the table of statements changed since the wave {wave}')
    add('unchecked_n', len(u), ut, 'its lines')
    add('unchecked_outside', sum(1 for r in u if r['file'] != 'analysis/CHANGES.md'), ut, 'its lines whose `file` is not analysis/CHANGES.md')
    return out


def recount_pack(root, name, prev, hand):
    out = [(k, hand[k], '-', HAND) for k in ('label', 'what', 'reads', 'stack')]
    add = lambda f, v, t, r: out.append((f, str(v), t, r))
    pd = os.path.join(root, 'posted', name)
    add('name', name, f'posted/{name}/', 'the folder of the pack')
    pics = sorted(f for f in os.listdir(pd) if f.endswith('.png'))
    add('pics', ticks(pics), f'posted/{name}/', 'the PNG files at the top of its folder, by name')
    add('pics_word', {1: 'One picture', 2: 'Two pictures', 3: 'Three pictures'}.get(len(pics), f'{len(pics)} pictures'), f'posted/{name}/',
        'how many PNG files stand at the top of its folder, in words up to three')
    add('n_el', len(tsv(os.path.join(pd, 'elements.tsv'))), f'posted/{name}/elements.tsv', 'its lines')
    add('n_cl', len(tsv(os.path.join(pd, 'claims.tsv'))), f'posted/{name}/claims.tsv', 'its lines')
    with open(os.path.join(pd, 'RUN.txt'), encoding='utf-8') as fh:
        res = [l for l in fh.read().split('\n') if l.startswith('Result: ')]
    m = re.match(r'Result: the trial at this place \((.*?)\): (.*?)\.?$', res[-1]) if res else None
    if not m:
        raise ValueError(f'posted/{name}/RUN.txt: no line "Result: the trial at this place (...): ..."')
    add('trial_copies', m.group(1), f'posted/{name}/RUN.txt', 'its last line beginning "Result:", the words in brackets')
    add('trial_result', m.group(2), f'posted/{name}/RUN.txt', 'its last line beginning "Result:", the words after the brackets')
    with open(os.path.join(root, 'POSTED.md'), encoding='utf-8') as fh:
        rows = posted_rows(fh.read())
    mine = [r for r in rows if r.get('file in this repository', '').strip('`').startswith(f'posted/{name}/')]
    add('posted', (f'The author posted it on X on {mine[0]["posted (US Central time)"]} (US Central time; {mine[0]["UTC"]}).' if mine
                   else 'It had not been posted when this release was built.'), 'POSTED.md',
        'the first row of its table whose file is in the pack\'s folder: its times; none: not posted')
    with open(os.path.join(root, 'posted/match.tsv'), encoding='utf-8') as fh:
        add('pairs', sum(1 for l in fh if l.strip()) - 1, 'posted/match.tsv', 'its lines')
    if not prev.ok():
        raise ValueError(prev.why)
    old = {(r['post'], r['image']): r['next best'] for r in posted_rows(prev.read('POSTED.md'))}
    add('raised', sum(1 for r in rows if (r['post'], r['image']) in old and old[(r['post'], r['image'])] != r['next best']), 'POSTED.md',
        f'the rows of its table (post and image) whose `next best` differs from release {prev.version}\'s')
    now, was = files_now(root), manifest_text(prev.read('MANIFEST.sha256'))
    add('served_new', sum(1 for f in now if f.startswith('posted/served/') and f not in was), 'MANIFEST.sha256',
        f'the files of posted/served/ that release {prev.version} does not list')
    add('pack_texts', ticks(sorted(f'posted/{name}/{f}' for f in os.listdir(pd) if f.endswith('.md'))), f'posted/{name}/',
        'the .md files at the top of its folder')
    return out


def recount_posted(root, name, prev, hand):
    """postedmark: the fields of the template `posted`: the rows of POSTED.md's table whose file is in the pack's folder, their served
    pictures (SERVED.tsv), the best match of each in posted/match.tsv, and what changed against the previous release."""
    out = [('label', hand['label'], '-', HAND)]
    add = lambda f, v, t, r: out.append((f, str(v), t, r))
    if not prev.ok():
        raise ValueError(prev.why)
    pd = os.path.join(root, 'posted', name)
    add('name', name, f'posted/{name}/', 'the folder of the pack')
    with open(os.path.join(root, 'POSTED.md'), encoding='utf-8') as fh:
        rows = posted_rows(fh.read())
    mine = [r for r in rows if any(x.startswith(f'posted/{name}/') for x in re.findall(r'`([^`]+)`', r.get('file in this repository', '')))]
    if not mine:
        raise ValueError(f'POSTED.md: no row of its table names a file of posted/{name}/')
    posts = list(dict.fromkeys(r['post'] for r in mine))
    add('post', ' and '.join(posts), 'POSTED.md', 'the column `post` of the rows of its table whose file is in the pack\'s folder')
    add('central', ' and '.join(dict.fromkeys(r['posted (US Central time)'] for r in mine)), 'POSTED.md',
        'the column `posted (US Central time)` of those rows')
    add('utc', ' and '.join(dict.fromkeys(r['UTC'] for r in mine)), 'POSTED.md', 'the column `UTC` of those rows')
    sv = {(r['post'], r['image']): r['file'] for r in tsv(os.path.join(root, 'posted/served/SERVED.tsv'))}
    files = []
    for r in mine:
        if (r['post'], r['image']) not in sv:
            raise ValueError(f'posted/served/SERVED.tsv: no line for {r["post"]} image {r["image"]}')
        files.append(sv[(r['post'], r['image'])])
    words = {1: 'one picture', 2: 'two pictures', 3: 'three pictures'}
    add('served_word', words.get(len(files), f'{len(files)} pictures'), 'posted/served/SERVED.tsv',
        'how many of its lines are those rows\' post and image, in words up to three')
    add('served_files', ticks(f'posted/served/{f}' for f in files), 'posted/served/SERVED.tsv', 'the column `file` of those lines')
    best = {}
    with open(os.path.join(root, 'posted/match.tsv'), newline='', encoding='utf-8') as fh:
        mt = [r for r in csv.DictReader(fh, delimiter='\t') if r['served_file'] in files]
    for r in mt:
        c = float(r['correlation'])
        if r['served_file'] not in best or (c, r['repository_file']) > best[r['served_file']]:
            best[r['served_file']] = (c, r['repository_file'])
    if set(best) != set(files):
        raise ValueError('posted/match.tsv: no pair for ' + ', '.join(sorted(set(files) - set(best))))
    add('matches', '; '.join(f'image {r["image"]}, `{best[f][1]}` at {best[f][0]:.3f}'
                             + (' (under 0.99: the nearest picture, not claimed to be the same)' if best[f][0] < 0.99 else '')
                             for r, f in zip(mine, files)), 'posted/match.tsv',
        'for each served picture, the repository file of its line with the highest `correlation`, and that correlation to three places')
    pics = sorted(f for f in os.listdir(pd) if f.endswith('.png'))
    shown = [p for p in pics if any(best[f][1] == f'posted/{name}/{p}' and best[f][0] >= 0.99 for f in files)]
    n_w = {1: 'one', 2: 'two', 3: 'three'}
    add('on_post', ('The post showed the pack\'s one picture.' if len(shown) == len(pics) == 1 else
                    f'The post showed {"both" if len(pics) == 2 else "all"} of the pack\'s {n_w.get(len(pics), len(pics))} pictures.'
                    if len(shown) == len(pics) else
                    f'The post showed {n_w.get(len(shown), len(shown))} of the pack\'s {n_w.get(len(pics), len(pics))} pictures, '
                    f'{ticks(shown)}; {ticks(p for p in pics if p not in shown)} {"was" if len(pics) - len(shown) == 1 else "were"} not posted.'),
        f'posted/{name}/', 'its PNG files at the top of its folder that are the best match of a served picture at 0.99 or more, against all')
    now, was = files_now(root), manifest_text(prev.read('MANIFEST.sha256'))
    add('served_new', sum(1 for f in files if f'posted/served/{f}' not in was), 'MANIFEST.sha256',
        f'the served pictures of those lines that release {prev.version} does not list')
    add('pairs', len(mt), 'posted/match.tsv', 'its lines whose `served_file` is one of those pictures')
    old_rows = {(r['post'], r['image']) for r in posted_rows(prev.read('POSTED.md'))}
    add('rows_new', sum(1 for r in mine if (r['post'], r['image']) not in old_rows), 'POSTED.md',
        f'those rows whose post and image release {prev.version}\'s table does not have')
    ch = []
    for rel in sorted(f for f in now if f.startswith(f'posted/{name}/')):      # from MANIFEST.sha256 (the files themselves while the build writes)
        h = now[rel]
        if not h:
            with open(os.path.join(root, rel), 'rb') as fh:
                h = hashlib.sha256(fh.read()).hexdigest()
        if h != was.get(rel):
            ch.append(rel)
    add('pack_changed', ticks(sorted(ch)), f'posted/{name}/', f'its files whose sha256 differs from release {prev.version}\'s MANIFEST.sha256 '
        'or that it does not list')
    return out


def recount_further(root, arg, prev, hand):
    """postedadd: the fields of the template `further` (arg `<pack>:<post id>`): the rows of POSTED.md's table of that post, whose files
    must all be in the pack's folder; their served pictures; the best match of each among ALL pictures of this repository (a file under
    the pack's `corrected/` among them, named so in plain words when it is the best); what changed against the previous release."""
    name, pid = arg.split(':', 1)
    out = [('label', hand['label'], '-', HAND)]
    add = lambda f, v, t, r: out.append((f, str(v), t, r))
    if not prev.ok():
        raise ValueError(prev.why)
    pd = os.path.join(root, 'posted', name)
    add('name', name, f'posted/{name}/', 'the folder of the pack')
    with open(os.path.join(root, 'POSTED.md'), encoding='utf-8') as fh:
        rows = posted_rows(fh.read())
    mine = [r for r in rows if r['post'].rstrip('/').endswith('/' + pid)]
    if not mine or any(not all(x.startswith(f'posted/{name}/') for x in re.findall(r'`([^`]+)`', r.get('file in this repository', ''))) for r in mine):
        raise ValueError(f'POSTED.md: no row of post {pid}, or a row of it names a file outside posted/{name}/')
    add('post', mine[0]['post'], 'POSTED.md', 'the column `post` of the rows of its table of this post')
    add('central', mine[0]['posted (US Central time)'], 'POSTED.md', 'the column `posted (US Central time)` of those rows')
    add('utc', mine[0]['UTC'], 'POSTED.md', 'the column `UTC` of those rows')
    sv = {(r['post'], r['image']): r['file'] for r in tsv(os.path.join(root, 'posted/served/SERVED.tsv'))}
    files = []
    for r in mine:
        if (r['post'], r['image']) not in sv:
            raise ValueError(f'posted/served/SERVED.tsv: no line for {r["post"]} image {r["image"]}')
        files.append(sv[(r['post'], r['image'])])
    words = {1: 'one picture', 2: 'two pictures', 3: 'three pictures', 4: 'four pictures', 5: 'five pictures'}
    add('served_word', words.get(len(files), f'{len(files)} pictures'), 'posted/served/SERVED.tsv',
        'how many of its lines are those rows\' post and image, in words up to five')
    add('served_files', ticks(f'posted/served/{f}' for f in files), 'posted/served/SERVED.tsv', 'the column `file` of those lines')
    best = {}
    with open(os.path.join(root, 'posted/match.tsv'), newline='', encoding='utf-8') as fh:
        mt = [r for r in csv.DictReader(fh, delimiter='\t') if r['served_file'] in files]
    for r in mt:
        c = float(r['correlation'])
        if r['served_file'] not in best or (c, r['repository_file']) > best[r['served_file']]:
            best[r['served_file']] = (c, r['repository_file'])
    if set(best) != set(files):
        raise ValueError('posted/match.tsv: no pair for ' + ', '.join(sorted(set(files) - set(best))))
    corr = f'posted/{name}/corrected/'
    add('matches', '; '.join(f'image {r["image"]}, `{best[f][1]}` at {best[f][0]:.3f}'
                             + (' (under 0.99: the nearest picture, not claimed to be the same)' if best[f][0] < 0.99 else '')
                             + (' (a corrected picture of `corrected/`, not the one first posted)' if best[f][1].startswith(corr) else '')
                             for r, f in zip(mine, files)), 'posted/match.tsv',
        'for each served picture, the repository file of its line with the highest `correlation`, and that correlation to three places')
    shown = sorted({best[f][1].split('/', 2)[2] for f in files if best[f][0] >= 0.99})
    now, was = files_now(root), manifest_text(prev.read('MANIFEST.sha256'))
    has_corr = any(f.startswith(corr) for f in now)      # by MANIFEST.sha256 (the control's copy leaves `corrected/` out)
    n_w = {1: 'one', 2: 'two', 3: 'three', 4: 'four', 5: 'five', 6: 'six', 7: 'seven', 8: 'eight', 9: 'nine', 10: 'ten', 11: 'eleven'}
    n_corr = sum(1 for p in shown if p.startswith('corrected/'))
    add('on_post', f'It showed {n_w.get(len(shown), len(shown))} of the pack\'s pictures: {ticks(shown)}' + (
        f'; {n_w.get(n_corr, n_corr)} of them from `corrected/`.' if n_corr else ('; none from `corrected/` (the files corrected after the '
                                                                                 'first post).' if has_corr else '.')),
        f'posted/{name}/', 'the files of the folder that are the best match of a served picture at 0.99 or more, against all pictures')
    add('served_new', sum(1 for f in files if f'posted/served/{f}' not in was), 'MANIFEST.sha256',
        f'the served pictures of those lines that release {prev.version} does not list')
    add('pairs', len(mt), 'posted/match.tsv', 'its lines whose `served_file` is one of those pictures')
    old_rows = {(r['post'], r['image']) for r in posted_rows(prev.read('POSTED.md'))}
    add('rows_new', sum(1 for r in mine if (r['post'], r['image']) not in old_rows), 'POSTED.md',
        f'those rows whose post and image release {prev.version}\'s table does not have')
    allp = [r['post'] for r in rows if any(x.startswith(f'posted/{name}/') for x in re.findall(r'`([^`]+)`', r.get('file in this repository', '')))]
    add('pack_posts', len(dict.fromkeys(allp)), 'POSTED.md', 'the posts of the rows of its table that name a file of the pack\'s folder')
    ch = []
    for rel in sorted(f for f in now if f.startswith(f'posted/{name}/')):
        h = now[rel]
        if not h:
            with open(os.path.join(root, rel), 'rb') as fh:
                h = hashlib.sha256(fh.read()).hexdigest()
        if h != was.get(rel):
            ch.append(rel)
    add('pack_changed', ticks(sorted(ch)), f'posted/{name}/', f'its files whose sha256 differs from release {prev.version}\'s MANIFEST.sha256 '
        'or that it does not list')
    return out


def recount_common(root, version, prev, all_entries, n_hand):
    out = []
    add = lambda f, v, t, r: out.append((f, str(v), t, r))
    if not prev.ok():
        raise ValueError(prev.why)
    add('previous', prev.version, 'CHANGES.md', 'the newest entry below this one whose release the history holds (or --previous)')
    now, was = files_now(root), manifest_text(prev.read('MANIFEST.sha256'))
    add('protected_changed', sum(1 for f, h in was.items() if PROTECTED.search(f) and now.get(f) != h), 'MANIFEST.sha256',
        f'the files PROTECTED names in release {prev.version}\'s MANIFEST.sha256 whose sha256 differs here or that are missing')
    add('hand_n', n_hand, 'CHANGES.md', 'the items of the entry after its templated items')
    return out


def corrections_items(prev_text, this_entries, new_version):
    """The corrections of the published entries: [(version, before, after)] that turn release `prev`'s entries into this release's. Found
    sentence by sentence: an entry of the previous release whose text differs here is compared statement by statement (lines, and
    sentences within a line)."""
    old = dict(entries(prev_text))
    new = dict(this_entries)
    items = []
    for v, o in entries(prev_text):
        n = new.get(v)
        if n is None or n == o:
            continue
        ol, nl = o.split('\n'), n.split('\n')
        if len(ol) != len(nl):
            raise ValueError(f'entry {v}: lines added or removed against the previous release')
        for a, b in zip(ol, nl):
            if a == b:
                continue
            # the shortest span from a sentence start to a sentence end (": ", ". ", "; " or the line's ends) that covers the change
            i = next(k for k in range(min(len(a), len(b))) if a[k] != b[k]) if a[:min(len(a), len(b))] != b[:min(len(a), len(b))] else min(len(a), len(b))
            j = 0
            while j < min(len(a), len(b)) - i and a[len(a) - 1 - j] == b[len(b) - 1 - j]:
                j += 1
            starts = [0] + [m.end() for m in re.finditer(r'(?<=[.;:]) |\*\* |- ', a[:i])]
            s0 = max(x for x in starts if x <= i)
            ends_a = [m.start() + 1 for m in re.finditer(r'[.;:](?= |$)', a) if m.start() + 1 >= len(a) - j] + [len(a)]
            e_a = min(ends_a)
            e_b = e_a + (len(b) - len(a))
            items.append((v, a[s0:e_a], b[s0:e_b]))
    return items


def render(lines, vals):
    return [l.format(**vals) for l in lines]


def templated_items(root, version, specs, prev, changes_text, n_hand, corrections=None):
    """(the templated items of the entry `version`, [(field, value, table, rule)] with a prefix per template). specs: [(kind, arg, hand)]
    with kind `texts_check` (arg: the wave), `pack` (arg: the pack's name; hand: its label, what, reads, stack) or `posted` (arg: the
    name of a pack posted since an earlier release; hand: its label). corrections:
    [(version, before, after)] given by the build; when None they are found against the previous release (the check)."""
    all_e = entries(changes_text)
    common = recount_common(root, version, prev, all_e, n_hand)
    cv = {f: v for f, v, _, _ in common}
    items, fields = [], []
    for k, (kind, arg, hand) in enumerate(specs, 1):
        if kind == 'texts_check':
            rc = recount_texts_check(root, arg)
            vals = dict({f: v for f, v, _, _ in rc}, wave=arg)
            items += render(TEXTS_CHECK, vals)
        elif kind == 'pack':
            rc = recount_pack(root, arg, prev, hand)
            vals = dict({f: v for f, v, _, _ in rc}, previous=cv['previous'])
            items += render(PACK, vals)
        elif kind == 'posted':      # postedmark
            rc = recount_posted(root, arg, prev, hand)
            vals = dict({f: v for f, v, _, _ in rc}, previous=cv['previous'])
            items += render(POSTED, vals)
        elif kind == 'further':      # postedadd
            rc = recount_further(root, arg, prev, hand)
            vals = dict({f: v for f, v, _, _ in rc}, previous=cv['previous'])
            items += render(FURTHER, vals)
        else:
            raise ValueError(f'unknown template {kind}')
        fields += [(f'template.{k}', f'{kind} {arg}', '-', 'the template and what it is about')] + [(f'{kind}.{arg}.{f}', v, t, r) for f, v, t, r in rc]
    if any(kind in ('posted', 'further') for kind, _a, _h in specs):      # postedmark: which released scripts changed, once for the entry
        now, was = files_now(root), manifest_text(prev.read('MANIFEST.sha256'))
        sc = []
        for f in sorted(now):
            if f.startswith('method/scripts/') and f.endswith('.py'):
                h = now[f]
                if not h:      # while the build writes (no MANIFEST.sha256 yet): the file itself
                    with open(os.path.join(root, f), 'rb') as fh:
                        h = hashlib.sha256(fh.read()).hexdigest()
                if h != was.get(f):
                    sc.append(f)
        items.append(SCRIPTS.format(previous=cv['previous'], scripts_changed=ticks(sc)))
        fields.append(('scripts_changed', ticks(sc), 'MANIFEST.sha256', f'the files of method/scripts/ whose sha256 differs from release '
                       f'{prev.version}\'s MANIFEST.sha256 or that it does not list'))
    if corrections is None:
        if not prev.ok():
            raise ValueError(prev.why)
        corrections = corrections_items(prev.read('CHANGES.md'), all_e, version)
    if corrections:
        items.append(CORR_HEAD.format(corrections_n=len(corrections)))
        items += [f'  - {v}: "{b}" -> "{a}"' for v, b, a in corrections]
    else:
        items.append(CORR_NONE.format(**cv))
    fields += [('corrections_n', str(len(corrections)), 'CHANGES.md', f'the statements of the entries that differ from release {prev.version}\'s, '
                'found statement by statement')]
    fields += [(f'correction.{i}', f'{v}: "{b}" -> "{a}"', 'CHANGES.md', f'a statement of entry {v} as release {prev.version} printed it and as '
                'this release prints it') for i, (v, b, a) in enumerate(corrections, 1)]
    items += render(COMMON, cv)
    fields += common
    return items, fields


def check(root, previous_folder=None, quiet=False):
    """[differences] for every templated entry of the fields table."""
    bad = []
    say = (lambda *_: None) if quiet else print
    ft = os.path.join(root, FIELDS_TABLE)
    if not os.path.exists(ft):
        return [f'{FIELDS_TABLE} is missing']
    rows = tsv(ft)
    with open(os.path.join(root, 'CHANGES.md'), encoding='utf-8') as fh:
        ctext = fh.read()
    ent = dict(entries(ctext))
    order = [v for v, _ in entries(ctext)]
    n_fields = 0
    for version in dict.fromkeys(r['version'] for r in rows):
        mine = [r for r in rows if r['version'] == version]
        if version not in ent:
            bad.append(f'{version}: no entry in CHANGES.md'); continue
        specs = []
        for r in mine:
            if re.fullmatch(r'template\.\d+', r['field']):
                kind, arg = r['value'].split(' ', 1)
                hand = {x['field'].rsplit('.', 1)[1]: x['value'] for x in mine
                        if x['field'].startswith(f'{kind}.{arg}.') and x['rule'] == HAND}
                specs.append((kind, arg, hand))
        prev = Previous(root, order[order.index(version) + 1:], previous_folder)
        body = ent[version].split('\n')[1:]
        n_items = sum(1 for l in body if l.startswith('- '))
        try:      # the top-level items of the templates, then the items by hand: those after them
            items, _ = templated_items(root, version, specs, prev, ctext, 0)
            n_hand = n_items - sum(1 for l in items if l.startswith('- '))
            items, fields = templated_items(root, version, specs, prev, ctext, n_hand)
        except (ValueError, FileNotFoundError, KeyError) as e:
            bad.append(f'{version}: not counted: {e}'); continue
        k = len(items)
        given = {r['field']: r['value'] for r in mine}
        got = {f: v for f, v, _, _ in fields}
        for f in sorted(set(given) | set(got)):
            n_fields += 1
            if given.get(f) != got.get(f):
                bad.append(f'{version} field {f}: the table gives {given.get(f)!r}, counted {got.get(f)!r}')
        if body[:k] != items:
            j = next((x for x in range(min(k, len(body))) if body[x] != items[x]), min(k, len(body)))
            a, b = (body[j] if j < len(body) else ''), (items[j] if j < len(items) else '')
            c = next((x for x in range(min(len(a), len(b))) if a[x] != b[x]), min(len(a), len(b)))
            bad.append(f'{version}: templated item {j + 1} differs from its template filled with the counted fields near character {c}: '
                       f'entry {a[max(0, c - 40):c + 40]!r}; counted {b[max(0, c - 40):c + 40]!r}')
        say(f'{version}: {len(specs)} templates, {len(fields)} fields counted, {k} templated lines, {n_hand} items by hand')
    if not bad:
        return [], n_fields, len(set(r['version'] for r in rows))
    return bad, n_fields, len(set(r['version'] for r in rows))


def control(root, previous_folder):
    """Three changes on a copy of what the check reads; each must be reported."""
    rows = tsv(os.path.join(root, FIELDS_TABLE))
    reported = 0
    tmp = tempfile.mkdtemp(prefix='check_changes_entry_')
    try:
        need = {'CHANGES.md', 'POSTED.md', 'MANIFEST.sha256', FIELDS_TABLE, 'method/models.tsv', 'method/checks/readme_check_statements.tsv',
                'posted/match.tsv', 'posted/served/SERVED.tsv'}
        need |= {r['table'] for r in rows if r['table'] not in ('-',) and not r['table'].endswith('/')}
        for r in rows:
            if r['field'].startswith(('pack.', 'posted.', 'further.')) and r['field'].endswith('.name'):
                need.add(f'posted/{r["value"]}/')
        prevf = previous_folder
        if not prevf:      # the previous release from the history, copied so the copy has no history
            vs = [v for v, _ in entries(open(os.path.join(root, 'CHANGES.md'), encoding='utf-8').read())]
            pr = Previous(root, vs[vs.index(rows[0]['version']) + 1:])
            if not pr.ok():
                print('CONTROL FAIL: ' + pr.why); return 1
            prevf = os.path.join(tmp, 'previous')
            os.makedirs(prevf)
            with open(os.path.join(prevf, 'VERSION'), 'w', encoding='utf-8') as fh:
                fh.write(f'analysis-{pr.version}\n')
            for f in ('CHANGES.md', 'POSTED.md', 'MANIFEST.sha256'):
                with open(os.path.join(prevf, f), 'w', encoding='utf-8') as fh:
                    fh.write(pr.read(f))

        def fresh():
            c = os.path.join(tmp, 'copy')
            if os.path.exists(c):
                shutil.rmtree(c)
            for rel in sorted(need, key=lambda x: (not x.endswith('/'), x)):      # folders first, then the files (some inside them)
                s = os.path.join(root, rel)
                if rel.endswith('/'):
                    shutil.copytree(s, os.path.join(c, rel), ignore=shutil.ignore_patterns('build', 'checks', 'data', 'corrected'),
                                    dirs_exist_ok=True)
                elif os.path.exists(s):
                    os.makedirs(os.path.dirname(os.path.join(c, rel)) or c, exist_ok=True)
                    shutil.copyfile(s, os.path.join(c, rel))
            return c
        c = fresh()
        b0, _, _ = check(c, prevf, quiet=True)
        if b0:
            print('CONTROL FAIL: the unchanged copy does not pass: ' + '; '.join(b0[:3])); return 1
        # 1. a line added to a table a field counts the lines of (its last line repeated)
        tr = next(r for r in rows if r['rule'].startswith('its lines') and r['table'] not in ('CHANGES.md', 'MANIFEST.sha256'))      # postedmark: or 'its lines whose ...'
        tp = os.path.join(c, tr['table'])
        t = open(tp, encoding='utf-8').read().rstrip('\n').split('\n')
        open(tp, 'w', encoding='utf-8').write('\n'.join(t + [t[-1]]) + '\n')
        b, _, _ = check(c, prevf, quiet=True)
        reported += bool(b); print(f'control 1 (a line added to {tr["table"]}): {len(b)} differences reported')
        # 2. a figure in the first item of the newest templated entry
        c = fresh()
        cp = os.path.join(c, 'CHANGES.md')
        t = open(cp, encoding='utf-8').read()
        v0 = rows[0]['version']
        e0 = t.index(f'## {v0} ')
        i0 = t.index('\n- ', e0)
        m = re.compile(r'(?<![\w.])(\d+)(?![\w.])').search(t, i0)
        t = t[:m.start()] + str(int(m.group(1)) + 1) + t[m.end():]
        open(cp, 'w', encoding='utf-8').write(t)
        b, _, _ = check(c, prevf, quiet=True)
        reported += bool(b); print(f'control 2 (a figure of the entry {v0} changed: {m.group(1)} to {int(m.group(1)) + 1}): {len(b)} differences reported')
        # 3. a value of the fields table
        c = fresh()
        fp = os.path.join(c, FIELDS_TABLE)
        rs = tsv(fp)
        k = next(i for i, r in enumerate(rs) if r['rule'] != HAND and r['value'].isdigit())
        rs[k]['value'] = str(int(rs[k]['value']) + 1)
        with open(fp, 'w', newline='', encoding='utf-8') as fh:
            w = csv.writer(fh, delimiter='\t', lineterminator='\n'); w.writerow(list(rs[0].keys())); w.writerows([list(r.values()) for r in rs])
        b, _, _ = check(c, prevf, quiet=True)
        reported += bool(b); print(f'control 3 (the value of field {rs[k]["field"]} in the fields table raised by one): {len(b)} differences reported')
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print(f'CONTROL {"PASS" if reported == 3 else "FAIL"}: {reported} of 3 changes reported')
    return 0 if reported == 3 else 1


def main(argv):
    prevf = argv[argv.index('--previous') + 1] if '--previous' in argv else None
    if [a for a in argv if a not in ('--control', '--previous', prevf)]:
        sys.exit(__doc__)
    root = os.getcwd()
    if '--control' in argv:
        return control(root, prevf)
    bad, n, nv = check(root, prevf)
    for b in bad:
        print('FAIL ' + b)
    print(f'{n} fields of {nv} templated entries counted again from this release\'s tables')
    print('ENTRY PASS: every field counted again equals the fields table, and every templated item its template filled with them' if not bad
          else f'ENTRY FAIL: {len(bad)} differences')      # a last line that does not move with the counts (AGENTS.md prints it)
    return 0 if not bad else 1


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
