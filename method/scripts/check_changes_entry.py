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


# ---- readmefix9 (round 15; brief docs/waves/README_FIX9_BRIEF.md): the known errors of version 2026-12-07c ----
KE = 'method/checks/known_errors'
KE_PAGE = 'KNOWN_ERRORS.md'
KNOWN = [
    '- **Known errors of version 2026-12-07c: `KNOWN_ERRORS.md` (new).** Found after the version was published (a second pass over the '
    'catalogue for its next version, and an audit of the catalogue\'s checks): {ke_lines} lines of `{ke_dir}/known_errors.tsv`, by '
    'kind {ke_kinds}. The page states what is known of each kind and what is not, every figure on it counted from the {ke_tables} tables of '
    '`{ke_dir}/` (`SOURCES.tsv` names the table each is made from). No file of the frozen version, of `figure/` or of a pack\'s pictures and '
    'tables changed for them: the joins and corrections enter the next version of the catalogue.',
    '- Statements of the texts that did not hold, corrected in this release ({tc_n}; each with its reason in `{ke_dir}/text_corrections.tsv`), '
    'before and after:',
]
KNOWN_RULE = [      # readmefix10 (round 16; brief docs/waves/README_FIX10_BRIEF.md, Part 1): the list of joined quotations made from its claim
    '- **The list of joined quotations is made from its claim.** Its first maker took a quotation field when both looks at it answered that it '
    'ran two cells together, on the words the looks were given; {rule_added} fields had been corrected before the looks, so the looks read '
    'the corrected words and the fields never entered the list. It is now made by a rule over every field of the next version\'s column '
    'decisions and quotation-layout table, whatever the looks were given: a field belongs to it when its published quotation is not the '
    'quotation as it stands now and the change corrects a join. Added ({rule_added}; `looks_from` "{rule_tag}" in `{ke_dir}/joined_quotations.tsv`): '
    '{rule_added_list}. The rule also gives {cut_list}, whose quotation ran no two cells together; it is listed under its own kind, '
    '`cut_quotation`. Figures of `KNOWN_ERRORS.md` that changed, before and after: known errors {ke_lines_before} -> {ke_lines}; joined '
    'quotation fields {joined_before} -> {joined} (`quote` {jq_quote_before} -> {jq_quote}, on rows with a test {jq_tests_before} -> '
    '{jq_tests}, in {jq_docs_before} -> {jq_docs} documents, corrected words read exact on the page image {jq_exact_before} -> {jq_exact}).',
]
RULE_TAG = 'round 1, corrected before the looks (rule of 2026-12-09)'
POSTED_KE = ('- **Known errors in posted figures** (a picture stays as it was posted; `{ke_dir}/posted_figures.tsv`, {pf_lines} lines, each with '
             'the rule that found it): {pf_pics} pictures of {pf_folders} folders, {pf_posted} of them posted; the others are pictures of the '
             'same packs that were not posted.')
RULE_WORDS = {'final': 'says that readers judged every activity against its pages; the final check gave a reader at most the first rows of an entry',
              'draft': 'calls a row of its part a draft; the page prints "For Discussion Purposes" or "DISCUSSION PAPER"',
              'test_off': 'draws the activity under the own-image test, which its row loses in the next version'}


def _num_words(xs):
    xs = list(xs)
    return ', '.join(xs[:-1]) + (' and ' if len(xs) > 1 else '') + (xs[-1] if xs else '')


def ke_posted_days(root):
    """The first and last day (US Central time: UTC less 6 hours) of the posts of POSTED.md's table: 'A and B' for two days running, 'A'
    for one, 'A to B' for more (as the build writes the first paragraph of POSTED.md)."""
    import datetime
    with open(os.path.join(root, 'POSTED.md'), encoding='utf-8') as fh:
        rows = posted_rows(fh.read())
    days = sorted({(datetime.datetime.strptime(r['UTC'], '%Y-%m-%dT%H:%M:%SZ') - datetime.timedelta(hours=6)).strftime('%Y-%m-%d')
                   for r in rows if re.match(r'\d{4}-\d\d-\d\dT', r.get('UTC', ''))})
    if not days:
        raise ValueError('POSTED.md: no row of its table has a UTC time')
    # packgdiwh (round 18): only the days the author's record of his posts covers whole ("(read through <day>, US Central time)" in
    # POSTED.md; without it, the table's last day, as before v1.14)
    with open(os.path.join(root, 'POSTED.md'), encoding='utf-8') as fh:
        mt = re.search(r'rest on his own record of his posts \(read through (\d{4}-\d{2}-\d{2}), US Central time\)', fh.read())
    if mt:
        days = [d for d in days if d <= mt.group(1)]
        if not days:
            raise ValueError('POSTED.md: no post of its table is of a day its record covers')
    if days[0] == days[-1]:
        return days[0]
    gap = (datetime.date.fromisoformat(days[-1]) - datetime.date.fromisoformat(days[0])).days
    return f'{days[0]} and {days[-1]}' if gap == 1 else f'{days[0]} to {days[-1]}'


def recount_known_errors(root):
    """The fields of KNOWN_ERRORS.md and of the template `known_errors`: [(field, value, table, rule)], each counted from a table of
    method/checks/known_errors/ (or a released script, or POSTED.md)."""
    out = []
    add = lambda f, v, t, r: out.append((f, str(v), t, r))
    d = lambda n: f'{KE}/{n}'
    rd = lambda n: tsv(os.path.join(root, d(n)))
    add('ke_dir', KE, KE + '/', 'the folder of the tables')
    ke = rd('known_errors.tsv')
    add('ke_lines', len(ke), d('known_errors.tsv'), 'its lines')
    add('ke_kinds', by_count(collections.Counter(f'`{r["kind"]}`' for r in ke)), d('known_errors.tsv'), 'its lines by the column `kind`, most first')
    add('ke_tables', sum(1 for f in os.listdir(os.path.join(root, KE)) if f.endswith('.tsv')), KE + '/', 'the .tsv files of the folder')
    kind = lambda k: [r for r in ke if r['kind'] == k]
    jq = rd('joined_quotations.tsv')
    add('joined', len(kind('joined_quotation')), d('known_errors.tsv'), 'its lines of kind `joined_quotation`')
    if {f'{r["uid"]} {r["field"]}' for r in jq} != {r['subject'] for r in kind('joined_quotation')}:
        raise ValueError(f'{d("joined_quotations.tsv")}: its uid and field are not the subjects of kind joined_quotation of known_errors.tsv')
    add('jq_quote', sum(1 for r in jq if r['field'] == 'quote'), d('joined_quotations.tsv'), 'its lines whose `field` is quote')
    add('jq_quote2', sum(1 for r in jq if r['field'] == 'quote2'), d('joined_quotations.tsv'), 'its lines whose `field` is quote2')
    add('jq_tests', sum(1 for r in jq if r['tests'].strip()), d('joined_quotations.tsv'), 'its lines whose `tests` is not empty')
    add('jq_exact', sum(1 for r in jq if r['v4_exact'] == 'yes'), d('joined_quotations.tsv'), 'its lines whose `v4_exact` is yes (the corrected words read exact on the page image)')
    add('jq_docs', len({r['doc_id'] for r in jq}), d('joined_quotations.tsv'), 'its distinct `doc_id`')
    # readmefix10 (round 16): rc9 KNOWN_ERRORS #11, and the lines the rule of 2026-12-09 added (before: the list without them)
    wd = lambda t: set(re.findall(r'\w+', t.lower()))
    add('jq_more', sum(1 for r in jq if wd(r['corrected_words']) - wd(r['quote_published'])), d('joined_quotations.tsv'),
        'its lines whose `corrected_words`, folded to lower-case words, hold a word that is not among the words of `quote_published`')
    if any(not r['source'].strip() for r in ke):
        raise ValueError(f'{d("known_errors.tsv")}: a line without a `source` (the page says the table names the source of each line)')
    add('rule_tag', RULE_TAG, d('joined_quotations.tsv'), 'the `looks_from` of the lines the rule of 2026-12-09 added')
    ad = [r for r in jq if r.get('looks_from') == RULE_TAG]
    bf = [r for r in jq if r.get('looks_from') != RULE_TAG]
    add('rule_added', len(ad), d('joined_quotations.tsv'), 'its lines whose `looks_from` is that tag')
    add('rule_added_list', _num_words(f'`{r["uid"]}` {r["field"]} ({r["doc_id"]} p. {r["page"]})' for r in ad), d('joined_quotations.tsv'),
        'those lines: uid, field, document and page, in order')
    add('joined_before', len(bf), d('joined_quotations.tsv'), 'its lines whose `looks_from` is not that tag')
    add('jq_quote_before', sum(1 for r in bf if r['field'] == 'quote'), d('joined_quotations.tsv'), 'of those, the lines whose `field` is quote')
    add('jq_tests_before', sum(1 for r in bf if r['tests'].strip()), d('joined_quotations.tsv'), 'of those, the lines whose `tests` is not empty')
    add('jq_docs_before', len({r['doc_id'] for r in bf}), d('joined_quotations.tsv'), 'of those, the distinct `doc_id`')
    add('jq_exact_before', sum(1 for r in bf if r['v4_exact'] == 'yes'), d('joined_quotations.tsv'), 'of those, the lines whose `v4_exact` is yes')
    cq = kind('cut_quotation')
    add('cut_n', len(cq), d('known_errors.tsv'), 'its lines of kind `cut_quotation`')
    add('cut_list', _num_words(f'`{r["subject"].split()[0]}` {r["subject"].split()[1]} ({r["detail"].split(";")[0]})' for r in cq),
        d('known_errors.tsv'), 'those lines: the uid and field of `subject`, and the document and page that begin `detail`')
    add('cut_exact', sum(1 for r in cq if '(read exact on the page image)' in r['detail']), d('known_errors.tsv'),
        'those of them whose `detail` says "(read exact on the page image)"')
    add('ke_lines_before', len(ke) - len(ad) - len(cq), d('known_errors.tsv') + ' and ' + d('joined_quotations.tsv'),
        'ke_lines less rule_added and cut_n')
    add('tr_lines', len(rd('table_row_quotes.tsv')), d('table_row_quotes.tsv'), 'its lines')
    dl = kind('dropped_letters')
    add('dropped', len(dl), d('known_errors.tsv'), 'its lines of kind `dropped_letters`')
    add('dl_rows', len({r['subject'].split()[0] for r in dl}), d('known_errors.tsv'), 'the distinct rows (first word of `subject`) of kind `dropped_letters`')
    add('dl_tests', sum(1 for r in dl if 'tests none' not in r['detail']), d('known_errors.tsv'), 'its lines of kind `dropped_letters` whose `detail` does not say "tests none"')
    add('dl_corrected', sum(1 for r in dl if '; corrected' in r['detail']), d('known_errors.tsv'), 'its lines of kind `dropped_letters` whose `detail` says "corrected"')
    add('dl_open', sum(1 for r in dl if '; open' in r['detail']), d('known_errors.tsv'), 'its lines of kind `dropped_letters` whose `detail` says "open"')
    add('dl_pages', _num_words(str(p) for p in sorted({int(m) for r in dl for m in re.findall(r'^p\. (\d+);', r['detail'])})), d('known_errors.tsv'),
        'the pages (`detail`, "p. N;") of its lines of kind `dropped_letters`, in order')
    add('layer_lines', len(rd('layer_corrections.tsv')), d('layer_corrections.tsv'), 'its lines')
    p1, p6 = rd('pairs_n1.tsv'), rd('pairs_r6.tsv')
    n1 = sum(1 for r in p1 if r['agree'] == 'yes' and r['n1a'] == 'same' and r['n1b'] == 'same')
    n6 = sum(1 for r in p6 if r['outcome'] == 'same by both')
    add('n1_same', n1, d('pairs_n1.tsv'), 'its lines with `n1a` and `n1b` both `same` (`agree` yes)')
    add('r6_same', n6, d('pairs_r6.tsv'), 'its lines whose `outcome` is "same by both"')
    add('pairs_same', n1 + n6, d('pairs_n1.tsv') + ' and ' + d('pairs_r6.tsv'), 'n1_same + r6_same')
    c7 = rd('merge_audit_c7.tsv')
    add('c7_n', len(c7), d('merge_audit_c7.tsv'), 'its lines')
    add('c7_upheld', sum(1 for r in c7 if r['verdict'] == 'upheld'), d('merge_audit_c7.tsv'), 'its lines whose `verdict` is upheld')
    add('twin_lines', len(rd('twin_rows.tsv')), d('twin_rows.tsv'), 'its lines')
    add('groups', len(kind('double_count')), d('known_errors.tsv'), 'its lines of kind `double_count` (each a group of activities joined)')
    add('groups_3', sum(1 for r in kind('double_count') if len(re.findall(r'c\d_\d\d-a\d{3}', r['subject'])) > 2), d('known_errors.tsv'),
        'its lines of kind `double_count` that join three activities')
    jc = rd('joins_effect_on_c.tsv')
    for v, k in (('2026-12-07c', 'c'), ('2026-12-07a', 'a')):
        x = [r for r in jc if r['version'] == v and r['join'] == 'all joins' and r['count'] == 'activities']
        if len(x) != 1:
            raise ValueError(f'{d("joins_effect_on_c.tsv")}: {len(x)} lines for version {v}, all joins, activities')
        add(f'acts_{k}', x[0]['printed'], d('joins_effect_on_c.tsv'), f'the column `printed` of its line {v}, all joins, activities')
        add(f'acts_{k}_after', x[0]['after'], d('joins_effect_on_c.tsv'), f'the column `after` of that line')
    en = kind('entry_part_of_rows')
    add('entries', len(en), d('known_errors.tsv'), 'its lines of kind `entry_part_of_rows`')
    add('entries_rows', sum(int(re.match(r'(\d+) rows', r['detail']).group(1)) for r in en), d('known_errors.tsv'),
        'the sum of "N rows" of the `detail` of those lines')
    why = collections.Counter()
    for r in en:
        for w, n in re.findall(r'(row moved in by a merge|test added later|new row) (\d+)', r['detail']):
            why[w] += int(n)
    add('entries_why', ', '.join(f'{w} {why[w]}' for w in ('row moved in by a merge', 'test added later', 'new row')), d('known_errors.tsv'),
        'the sums of the reasons in brackets of the `detail` of those lines')
    with open(os.path.join(root, 'method/scripts/make_actcheck_lanes.py'), encoding='utf-8') as fh:
        m = re.search(r'given = us\[:(\d+)\]', fh.read())
    add('first_rows', m.group(1), 'method/scripts/make_actcheck_lanes.py', 'the slice `given = us[:N]` of its lanes')
    fw = rd('final_check_fw2e.tsv')
    add('fw2e_items', len(fw), d('final_check_fw2e.tsv'), 'its lines')
    add('fw2e_entries', len({(r['activity_id'], r['test']) for r in fw}), d('final_check_fw2e.tsv'), 'its distinct activity and test')
    add('fw2e_verdicts', by_count(collections.Counter(r['verdict'] for r in fw)), d('final_check_fw2e.tsv'), 'its lines by `verdict`, most first')
    lb = kind('label_on_8')
    add('labels', len(lb), d('known_errors.tsv'), 'its lines of kind `label_on_8`')
    with open(os.path.join(root, 'method/scripts/make_labelcheck_lanes.py'), encoding='utf-8') as fh:
        m = re.search(r"x\['members'\]\[:(\d+)\]", fh.read())
    add('label_members', m.group(1), 'method/scripts/make_labelcheck_lanes.py', "the slice `x['members'][:N]` of its lanes")
    dr = kind('draft_without_word')
    add('draft_parts', len(dr), d('known_errors.tsv'), 'its lines of kind `draft_without_word`')
    add('draft_rows', sum(int(re.search(r'(\d+) rows marked draft', r['detail']).group(1)) for r in dr), d('known_errors.tsv'),
        'the sum of "N rows marked draft" of their `detail`')
    add('draft_tests', sum(int(re.search(r'\((\d+) with a test\)', r['detail']).group(1)) for r in dr), d('known_errors.tsv'),
        'the sum of "(N with a test)" of their `detail`')
    sd = rd('status_draft_drawn.tsv')
    add('drawn_lines', len(sd), d('status_draft_drawn.tsv'), 'its lines')
    add('drawn_files', len({r['file'] for r in sd}), d('status_draft_drawn.tsv'), 'its distinct `file`')
    add('readme_n', len(kind('readme_statement')), d('known_errors.tsv'), 'its lines of kind `readme_statement`')
    fk = rd('figcheck_dispositions_keyed.tsv')
    add('fk_lines', len(fk), d('figcheck_dispositions_keyed.tsv'), 'its lines')
    pf = rd('posted_figures.tsv')
    add('pf_lines', len(pf), d('posted_figures.tsv'), 'its lines')
    add('pf_pics', len({r['picture'] for r in pf}), d('posted_figures.tsv'), 'its distinct `picture`')
    add('pf_posted', len({r['picture'] for r in pf if r['posted'].startswith('yes')}), d('posted_figures.tsv'), 'its distinct `picture` whose `posted` begins yes')
    add('pf_folders', len({os.path.dirname(r['picture']) for r in pf}), d('posted_figures.tsv'), 'the distinct folders of its `picture`')
    add('pf_rules', by_count(collections.Counter(r['rule'] for r in pf)), d('posted_figures.tsv'), 'its lines by `rule`, most first')
    tc = rd('text_corrections.tsv')
    add('tc_n', len(tc), d('text_corrections.tsv'), 'its lines')
    add('posted_days', ke_posted_days(root), 'POSTED.md', 'the first and last day (US Central time) of the posts of its table')
    rv = rd('ocr_reading_v4p.tsv')
    add('v4p_read', len(rv), d('ocr_reading_v4p.tsv'), 'its lines')
    add('v4p_exact', sum(1 for r in rv if r['verdict'] == 'exact'), d('ocr_reading_v4p.tsv'), 'its lines whose `verdict` is exact')
    add('v4p_differ', sum(1 for r in rv if r['verdict'] != 'exact'), d('ocr_reading_v4p.tsv'), 'its lines whose `verdict` is not exact')
    ks = rd('ocr_reading_v4p_key_score.tsv')
    add('v4p_planted', sum(int(r['planted']) for r in ks), d('ocr_reading_v4p_key_score.tsv'), 'the sum of its `planted`')
    add('v4p_caught', sum(int(r['caught']) for r in ks), d('ocr_reading_v4p_key_score.tsv'), 'the sum of its `caught`')
    dv = rd('ocr_reading_v4p_dispositions.tsv')
    add('v4p_disp', len(dv), d('ocr_reading_v4p_dispositions.tsv'), 'its lines')
    add('v4p_disp_v4q', sum(1 for r in dv if 'when wave v4q' in r['disposition']), d('ocr_reading_v4p_dispositions.tsv'),
        'its lines whose `disposition` holds "when wave v4q"')
    add('v4p_disp_same', sum(1 for r in dv if r['disposition'].startswith('read exact, no change')), d('ocr_reading_v4p_dispositions.tsv'),
        'its lines whose `disposition` begins "read exact, no change"')
    su = rd('ocr_still_unread.tsv')
    add('ocr_unread', len(su), d('ocr_still_unread.tsv'), 'its lines')
    return out


def ke_page(vals):
    """KNOWN_ERRORS.md, the template filled with the fields of recount_known_errors()."""
    v = vals
    return f'''# Known errors of version 2026-12-07c

Version 2026-12-07c of the catalogue was published on 2026-12-07. The errors below were found after that: by a second pass over the
catalogue for its next version, and by an audit of the catalogue's checks (its report is not in the repositories;
`method/checks/known_errors/known_errors.tsv` names the source of each line). The frozen version's files stay byte for byte
(`versions/2026-12-07c/`, `activities/`, `figure/`, and every pack's pictures and tables); the joins and corrections enter the next
version of the catalogue. Every figure on this page is counted from the tables of `{v['ke_dir']}/` by
`method/scripts/check_changes_entry.py` (`method/checks/changes_entry_fields.tsv` gives each figure with its table and rule). Numbers
"as they would be" are a script's count over the pair tables, not a new count of the catalogue. Nothing here is a share of USAID's work
or budget.

`known_errors.tsv` lists {v['ke_lines']} known errors, by kind: {v['ke_kinds']}. `SOURCES.tsv` names the table each file of the folder
is made from.

## Quotations that run two table cells or columns together (`joined_quotation`)
{v['joined']} quotation fields ({v['jq_quote']} `quote`, {v['jq_quote2']} `quote2`; {v['jq_tests']} of them on rows with a test, in {v['jq_docs']}
documents) run words of two cells or columns of a table or slide together, as the page's text layer or OCR reads them. Each stands in
`joined_quotations.tsv` with its corrected words; all {v['jq_exact']} corrected words were read exact on the page image. The words are
those of the page; what is wrong is the order and the run of two cells as one sentence. In {v['jq_more']} of them the corrected quotation
also holds words that the published quotation did not. `table_row_quotes.tsv` ({v['tr_lines']} lines) lists the quotations of rows taken
from table rows, as published and as a table row.

## A quotation cut where a label of the table stands on its lines (`cut_quotation`)
{v['cut_n']} quotation field ({v['cut_list']}) began with the last word of the sentence before it and stopped where the text layer sets a
label of the table's other column on the sentence's lines; the rest of the sentence stood in its `quote2`, which stopped short of the
sentence's end. No word of another cell stood in it, so it is not among the joined quotations. Its corrected words, the whole sentence,
were read exact on the page image ({v['cut_exact']} of {v['cut_n']}; `known_errors.tsv`, its `detail`).

## Letters dropped by a text layer (`dropped_letters`)
The text layer of publication-004 drops letters (`text_layer_pages.tsv`, `text_layer_quotes.tsv`). {v['dropped']} quotation fields of
{v['dl_rows']} rows ({v['dl_tests']} with a test), on pp. {v['dl_pages']}, stand in version 2026-12-07c with letters missing. The same memo
stands whole in publication-010 (`twin_rows.tsv`, {v['twin_lines']} lines). For the next version, {v['dl_corrected']} are corrected from the
OCR of the page and {v['dl_open']} are open: not found in the OCR of their page (`layer_corrections.tsv`).

## Activities counted twice (`double_count`)
Two pair readers each judged {v['n1_same']} pairs (`pairs_n1.tsv`) and {v['r6_same']} more (`pairs_r6.tsv`) to be one activity; none was
joined, and none is among the pairs `activities/pairs_kept_apart_or_merged.tsv` lists. With the supervisor's joins of the same memo
standing in two files (`twin_rows.tsv`), the merge audit was given {v['c7_n']} joins and upheld {v['c7_upheld']} (`merge_audit_c7.tsv`). In
version 2026-12-07c they form {v['groups']} groups ({v['groups_3']} of them join three activities): its {v['acts_c']} activities would be
{v['acts_c_after']}; version 2026-12-07a's {v['acts_a']} would be {v['acts_a_after']} (`joins_effect_on_c.tsv`, every count of each version
that a join changes; `joins_effect_on_posted.tsv`, every claim line of a published pack whose number changes).

## Entries the final check judged on part of their rows (`entry_part_of_rows`)
The maker of the final check (`method/scripts/make_actcheck_lanes.py`) gave a final reader at most the first {v['first_rows']} rows of an
activity-and-test entry. {v['entries']} entries held {v['entries_rows']} rows carrying the test that no final reader was given (by reason:
{v['entries_why']}). For the next version, wave fw2e read every such entry with all its rows: {v['fw2e_items']} items on
{v['fw2e_entries']} entries, verdicts {v['fw2e_verdicts']} (`final_check_fw2e.tsv`).

## Labels judged on the first members (`label_on_8`)
The maker of the label check (`method/scripts/make_labelcheck_lanes.py`) gave a reader at most the first {v['label_members']} rows of
an activity: the labels of {v['labels']} activities with more rows were judged on part of them.

## Parts marked draft whose page does not say draft (`draft_without_word`)
{v['draft_parts']} parts of documents were marked `draft` in version 2026-12-07c ({v['draft_rows']} rows, {v['draft_tests']} with a test) on
words that say "DISCUSSION PAPER" or "For Discussion Purposes", not draft (`status_rulings.tsv`). `status_draft_drawn.tsv` lists the
{v['drawn_lines']} places, in {v['drawn_files']} files of the two repositories and the project, that call a row of theirs a draft.

## Statements of the READMEs that did not hold (`readme_statement`)
{v['readme_n']} lines. This release corrects the statements of its own texts: `text_corrections.tsv` gives each of the {v['tc_n']}
before and after, with its reason. The lines on the figure check's objections are keyed now (`figcheck_dispositions_keyed.tsv`,
{v['fk_lines']} lines). The data repository is not rebuilt in this release: its statements stand as published.

## Posted pictures
A picture stays as it was posted. `posted_figures.tsv` lists {v['pf_lines']} elements of {v['pf_pics']} pictures ({v['pf_posted']} of them
posted, the others pictures of the same packs) that do not hold, each with the rule that found it ({v['pf_rules']}), the number as
printed and as it would be.

## Quotations that stand only in the OCR of a scanned page
For version 2026-12-07c, a quotation that stands only in the OCR of a scanned page was read on the page image when its row carried a
test; the quotations of the other rows were not. For the next version, wave v4p read such quotations on the page images: {v['v4p_read']}
quotation fields (`ocr_reading_v4p.tsv`), {v['v4p_exact']} read exact and {v['v4p_differ']} that differ from the page. Its readers were
also given {v['v4p_planted']} items altered on purpose and caught {v['v4p_caught']} (`ocr_reading_v4p_key_score.tsv`). The supervisor
wrote {v['v4p_disp']} dispositions of the fields that differ or that two readings judged differently
(`ocr_reading_v4p_dispositions.tsv`): {v['v4p_disp_same']} stands as it is; {v['v4p_disp_v4q']} change the next version's quotation
(corrected, re-cut by the page's cells or narrowed; no word added) only once a further wave, v4q, reads the corrected words exact.
{v['ocr_unread']} quotation fields of the next version have no exact reading on a page image yet (`ocr_still_unread.tsv`). These are
findings about the next version's rows: the quotations of version 2026-12-07c stand as published.
'''


def ke_check_texts(root, vals):
    """Each line of text_corrections.tsv: its `after`, filled with the page's fields, stands once in its file; its `before` stands
    no more than inside that `after`. Returns the lines [(file, before, after filled)]."""
    out = []
    for r in tsv(os.path.join(root, KE, 'text_corrections.tsv')):
        after = r['after'].replace('\\n', '\n').format(**vals)
        with open(os.path.join(root, r['file']), encoding='utf-8') as fh:
            t = fh.read()
        if t.count(after) != 1 or t.count(r['before']) != after.count(r['before']):
            raise ValueError(f'{r["file"]}: the corrected statement does not stand once, or the statement before it still stands: {after[:70]!r}')
        out.append((r['file'], r['before'], after))
    return out


def recount_known(root, prev):
    """The template `known_errors`: (items, fields). KNOWN_ERRORS.md must be the page filled with the fields counted again."""
    rc = recount_known_errors(root)
    vals = {f: v for f, v, _, _ in rc}
    page = ke_page(vals)
    p = os.path.join(root, KE_PAGE)
    if not os.path.exists(p):
        raise ValueError(f'{KE_PAGE} is missing')
    with open(p, encoding='utf-8') as fh:
        if fh.read() != page:
            raise ValueError(f'{KE_PAGE} is not its page filled with the fields counted again from {KE}/')
    tcs = ke_check_texts(root, vals)
    items = render(KNOWN, vals)
    items += [f'  - `{f}`: "{b}" -> "{a}"'.replace('\n', ' ') for f, b, a in tcs]
    if vals.get('rule_added', '0') != '0' or vals.get('cut_n', '0') != '0':      # readmefix10: the supervisor's finding of round 16
        items += render(KNOWN_RULE, vals)
    items.append(POSTED_KE.format(**vals))
    pf = tsv(os.path.join(root, KE, 'posted_figures.tsv'))
    for pic in dict.fromkeys(r['picture'] for r in pf):
        mine = [r for r in pf if r['picture'] == pic]
        parts = []
        for r in mine:
            if r['rule'] in RULE_WORDS:
                parts.append(f'{r["element"]} ({RULE_WORDS[r["rule"]]})')
            else:
                parts.append(f'{r["element"]} ({r["number_now"]} would be {r["as_it_would_be"]})')
        items.append(f'  - `{pic}` (posted: {mine[0]["posted"]}): ' + '; '.join(parts) + '.')
    rc += [('tc.' + str(i), f'{f}: {a}'.replace('\n', ' '), f, 'the corrected statement stands once and the statement before it does not')
           for i, (f, _b, a) in enumerate(tcs, 1)]
    return items, rc


CORRECTED = [      # readmefix9 (Part 2): a corrected build beside a listed pack, `posted/<name>/corrected/` (scripts/add_posted_pack.py --add-corrected)
    '- **A corrected build beside `posted/{name}/`: `posted/{name}/corrected/`** (not posted: no post of `POSTED.md` shows it). It holds '
    '{pics_word} ({pics}), its tables of elements ({n_el} elements; the pack\'s {n_el_was}) and claims ({n_cl} lines; the pack\'s {n_cl_was}), '
    'its check and the build and inputs that differ from the pack\'s, with `corrected/README.md`. Against the pack, only these elements '
    'differ: {el_diff}; claim lines that differ: {cl_diff}. The pack\'s own files are unchanged: {pack_changed}.',
    '- Its trial (`corrected/RUN.txt`: the pack with these files in their places, at a place of its own in a copy of the published release, '
    'rebuilt): {trial}. Its check ends `{check_line}`; with `--control`, `{control_line}`. '
    '`corrected/README.md` also names, as not corrected here, {not_corrected} lines of the picture that are known errors (`KNOWN_ERRORS.md`).',
]


def recount_corrected(root, name, prev, hand):
    """The template `corrected` (arg: the pack's name): counted from posted/<name>/corrected/ and the pack beside it."""
    out = [('label', hand.get('label', ''), '-', HAND)]
    add = lambda f, v, t, r: out.append((f, str(v), t, r))
    if not prev.ok():
        raise ValueError(prev.why)
    pd = os.path.join(root, 'posted', name)
    cd = os.path.join(pd, 'corrected')
    add('name', name, f'posted/{name}/', 'the folder of the pack')
    pics = sorted(f for f in os.listdir(cd) if f.endswith('.png'))
    add('pics', ticks(f'corrected/{p}' for p in pics), f'posted/{name}/corrected/', 'its PNG files, by name')
    add('pics_word', {1: 'one picture', 2: 'two pictures'}.get(len(pics), f'{len(pics)} pictures'), f'posted/{name}/corrected/', 'how many PNG files it holds')
    e_new, e_old = tsv(os.path.join(cd, 'elements.tsv')), tsv(os.path.join(pd, 'elements.tsv'))
    key = lambda r: (r.get('image', ''), r['element'])
    on = {key(r): r for r in e_new}; oo = {key(r): r for r in e_old}
    add('n_el', len(e_new), f'posted/{name}/corrected/elements.tsv', 'its lines')
    add('n_el_was', len(e_old), f'posted/{name}/elements.tsv', 'its lines')
    diff = sorted(k for k in set(on) | set(oo) if on.get(k) != oo.get(k))
    add('el_diff', ', '.join(f'`{k[1]}` of {k[0] or "the picture"}' + (' (gone)' if k not in on else ' (new)' if k not in oo else '') for k in diff) or 'none',
        f'posted/{name}/corrected/elements.tsv', 'the elements (image and element) whose line differs from the pack\'s elements.tsv or that one of the two lacks')
    c_new, c_old = tsv(os.path.join(cd, 'claims.tsv')), tsv(os.path.join(pd, 'claims.tsv'))
    add('n_cl', len(c_new), f'posted/{name}/corrected/claims.tsv', 'its lines')
    add('n_cl_was', len(c_old), f'posted/{name}/claims.tsv', 'its lines')
    sn = {tuple(r.values()) for r in c_new}; so = {tuple(r.values()) for r in c_old}
    els_c = sorted({r.get('element', '') for r in c_new if tuple(r.values()) not in so} | {r.get('element', '') for r in c_old if tuple(r.values()) not in sn})
    add('cl_diff', f'{sum(1 for r in c_new if tuple(r.values()) not in so)} new, {sum(1 for r in c_old if tuple(r.values()) not in sn)} gone, of the elements '
        + (', '.join(f'`{e}`' for e in els_c) or 'none'), f'posted/{name}/corrected/claims.tsv', 'its lines not in the pack\'s claims.tsv, and the pack\'s not in it, with their `element`')
    now, was = files_now(root), manifest_text(prev.read('MANIFEST.sha256'))
    ch = []
    for rel in sorted(f for f in was if f.startswith(f'posted/{name}/')):
        h = now.get(rel)
        if h == '':
            with open(os.path.join(root, rel), 'rb') as fh:
                h = hashlib.sha256(fh.read()).hexdigest()
        if h != was[rel]:
            ch.append(rel)
    add('pack_changed', f'{len(ch)} of its {sum(1 for f in was if f.startswith(f"posted/{name}/"))} files differ from release {prev.version}\'s'
        + (': ' + ticks(ch) if ch else ''), 'MANIFEST.sha256', f'the files of posted/{name}/ that release {prev.version} lists, compared by sha256')
    with open(os.path.join(cd, 'RUN.txt'), encoding='utf-8') as fh:
        run = fh.read().split('\n')
    res = [l for l in run if l.startswith('Result: ')]
    if not res:
        raise ValueError(f'posted/{name}/corrected/RUN.txt: no line beginning "Result: "')
    add('trial', res[-1][len('Result: '):].rstrip('.'), f'posted/{name}/corrected/RUN.txt', 'its last line beginning "Result: "')
    for f, w in (('check_line', 'Check: '), ('control_line', 'Control: ')):
        x = [l for l in run if l.startswith(w)]
        if not x:
            raise ValueError(f'posted/{name}/corrected/RUN.txt: no line beginning "{w}"')
        add(f, x[-1][len(w):], f'posted/{name}/corrected/RUN.txt', f'its last line beginning "{w}"')
    with open(os.path.join(cd, 'README.md'), encoding='utf-8') as fh:
        rm = fh.read()
    nc = rm.split('Not corrected here', 1)
    add('not_corrected', len(re.findall(r'^- ', nc[1], re.M)) if len(nc) == 2 else 0, f'posted/{name}/corrected/README.md',
        'the items after its line beginning "Not corrected here"')
    return out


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
        elif kind == 'known_errors':      # readmefix9: KNOWN_ERRORS.md, the texts corrected, the known errors in posted figures
            its, rc = recount_known(root, prev)
            items += its
        elif kind == 'corrected':      # readmefix9: a corrected build beside a listed pack
            rc = recount_corrected(root, arg, prev, hand)
            vals = dict({f: v for f, v, _, _ in rc})
            items += render(CORRECTED, vals)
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
        if any(r['field'].startswith('template.') and r['value'].startswith('known_errors') for r in rows):      # readmefix9
            need |= {KE + '/', KE_PAGE, 'README.md', 'AGENTS.md', 'figures/README.md', 'method/scripts/make_actcheck_lanes.py',
                     'method/scripts/make_labelcheck_lanes.py'}
        for r in rows:      # readmefix9: a corrected build beside a pack
            if r['field'].startswith('template.') and r['value'].startswith('corrected '):
                need |= {f'posted/{r["value"].split(" ", 1)[1]}/corrected/'}
        need |= {r['table'] for r in rows if r['table'] not in ('-',) and not r['table'].endswith('/')}
        for r in rows:
            if r['field'].startswith(('pack.', 'posted.', 'further.', 'corrected.')) and r['field'].endswith('.name'):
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
                if rel.endswith('/'):      # readmefix10: the copy is writable even when the repository is read-only
                    shutil.copytree(s, os.path.join(c, rel), ignore=shutil.ignore_patterns('build', 'checks', 'data', 'corrected'),
                                    dirs_exist_ok=True, copy_function=shutil.copyfile)      # files: no modes copied; folders: made writable
                    for d_, _ds, _fs in os.walk(os.path.join(c, rel)):
                        os.chmod(d_, os.stat(d_).st_mode | 0o700)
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
        want = 3
        if os.path.exists(os.path.join(root, KE_PAGE)) and any(r['value'].startswith('known_errors') for r in rows):      # readmefix9
            # 4. a figure of KNOWN_ERRORS.md changed; 5. a corrected statement of the texts put back as it stood before
            c = fresh()
            kp = os.path.join(c, KE_PAGE)
            t = open(kp, encoding='utf-8').read()
            m = re.compile(r'(?<![\w.])(\d+)(?![\w.])').search(t, t.index('\n## '))
            open(kp, 'w', encoding='utf-8').write(t[:m.start()] + str(int(m.group(1)) + 1) + t[m.end():])
            b, _, _ = check(c, prevf, quiet=True)
            reported += bool(b); print(f'control 4 (a figure of {KE_PAGE} changed: {m.group(1)} to {int(m.group(1)) + 1}): {len(b)} differences reported')
            c = fresh()
            r0 = tsv(os.path.join(c, KE, 'text_corrections.tsv'))[0]
            vals = {f: v for f, v, _, _ in recount_known_errors(c)}
            fp0 = os.path.join(c, r0['file'])
            t = open(fp0, encoding='utf-8').read()
            open(fp0, 'w', encoding='utf-8').write(t.replace(r0['after'].replace('\\n', '\n').format(**vals), r0['before'], 1))
            b, _, _ = check(c, prevf, quiet=True)
            reported += bool(b); print(f'control 5 (the first corrected statement of {r0["file"]} put back as it stood): {len(b)} differences reported')
            want = 5
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print(f'CONTROL {"PASS" if reported == want else "FAIL"}: {reported} of {want} changes reported')
    return 0 if reported == want else 1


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
