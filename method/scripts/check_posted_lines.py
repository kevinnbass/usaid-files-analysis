#!/usr/bin/env python3
"""check_posted_lines.py: the lines that the release build writes for each posted pack from its list of posted packs, checked field by
field against the pack's own files (design note A4 i of the README rounds: such lines are checked by machine, not given to a reader).

Run from the root of this repository (Python 3, standard library only):
    python3 -I -B method/scripts/check_posted_lines.py              last line `POSTED LINES PASS <n> fields of <k> packs` (exit 0)
    python3 -I -B method/scripts/check_posted_lines.py --control    changes four fields in memory (an element count in POSTED.md, a
                                                                    command in AGENTS.md, a column in FIELDS.md, the count of the
                                                                    pictures in POSTED.md's first paragraph); each must be reported;
                                                                    last line `CONTROL PASS: 4 of 4 changes reported`
Which packs: those of `posted/` whose line in `POSTED.md` has the form the build writes for a listed pack ("- `posted/<name>/`: <what>.
<pictures>; <n> elements, <n> claim lines. It reads catalogue version ... Its folder holds the same tables ... `RUN.pack-trial.txt` ...",
then any further sentences); a line that holds "Its folder holds the same tables and the same kind of pack as the others" but does not
have that form is a fault (since v1.13: before it, a line ending with a further sentence that began with a backquote was not read).
What is checked, for each such pack:
  POSTED.md   the pictures (the PNG files at the top of the folder, in order), the counts of elements and claim lines (the lines of
              `elements.tsv` and `claims.tsv` without the header), the catalogue version (as the pack's `REPRODUCE.md` names it, "version
              **<v>**"), that every number of its description stands in the text of an element of `elements.tsv`, and whether it was posted
              (the lines of POSTED.md's table that name its pictures: none for "It had not been posted", the same times for "Posted: ...")
              and which pictures were posted (every picture of the folder named in the table, or, when the line says "<k> of its <n>
              pictures were posted, ...", exactly the pictures it names);
  AGENTS.md   its row of the pictures' table: the label, the catalogue version, the rebuild commands and the check commands (the `python3`
              lines of the pack's `REPRODUCE.md`, blocks "The command" and "How to check every element", in order), the "not posted" note,
              each "ends with" line of a check command standing in the pack's `REPRODUCE.md` or `RUN.txt`, and the stack whose row names the
              folder; the route's step 6 naming the folder;
  FIELDS.md   its section: for every table of the folder (`.tsv`, `.jsonl`), its line count and its columns in order, and no table left out;
  README.md   the row of `posted/` naming the folder.
Builder packmail (2026-12-09; brief docs/waves/REPO_PACKMAIL_BRIEF.md): the catalogue version of a listed pack's AGENTS.md row is `none`
where its line of POSTED.md says "It reads no catalogue version." (it was an empty cell, which the build never writes); and a count of
pictures over ten, which the build writes in digits ("four of its 11 pictures were posted"), is read as a number.
Builder postedadd (2026-12-09; brief docs/waves/POSTED_ADD_POST_BRIEF.md): also, in POSTED.md, (a) the first paragraph's figures and days:
"<n> pictures in <k> posts on X by the author" (the lines of the table and their posts) and "all of his posts of <first day> and <last
day> (US Central time)" (the first and last day of the table's posts, UTC - 6 hours); (b) for every folder of `posted/` whose pictures
(`corrected/` included) more than one post of the table shows, its line ends "<Word> posts show pictures of the pack: <times> (US Central
time; the table above)." with those posts' times in order, and no other line says so; (c) a line ending "A known error of `<file>` is
listed in `CHANGES.md` (<version>, ...)" names a picture of its folder, and the entry <version> of CHANGES.md names that picture under
"Known errors in posted figures". The control makes a fourth change (the count of the pictures in the first paragraph) and ends
`CONTROL PASS: 4 of 4 changes reported`.
"""
import csv, datetime, glob, json, os, re, sys

csv.field_size_limit(1 << 30)
NUM = {'one': 1, 'two': 2, 'three': 3, 'four': 4, 'five': 5, 'six': 6, 'seven': 7, 'eight': 8, 'nine': 9, 'ten': 10}
LINE = re.compile(r"^- `posted/([a-z0-9_]+)/`: (.*?)\. ((?:`[^`]+\.png`(?:, )?)+); (\d+) elements, (\d+) claim lines\. "
                  r"(It reads catalogue version (\S+) \(`versions/\S+/`\)\. |It reads no catalogue version\. )"
                  r"Its folder holds the same tables and the same kind of pack as the others, with `RUN\.txt` \(its trial at this place\) and "
                  r"`RUN\.pack-trial\.txt` \(the trial its builder ran\)\. (Posted: (.*?) \(US Central time; the table above\)"
                  r"(?:; (\w+) of its (\w+) pictures (?:was|were) posted, ((?:`[^`]+\.png`(?:, )?)+))?\.|"
                  r"It had not been posted when this release was built\.)((?: \S[^\n]*)?)$")      # postedadd: the sentences of FURTHER and KNOWN;
# readmefix10 (round 16): any further sentence (it read only one beginning with a capital letter, so a line ending with the sentence on
# `corrected/`, which begins with a backquote, was not read as a listed pack and none of its fields was checked)
HELD = 'Its folder holds the same tables and the same kind of pack as the others'      # a sentence only the line of a listed pack has
FURTHER = re.compile(r' (\w+) posts show pictures of the pack: (.*?) \(US Central time; the table above\)\.')
KNOWN = re.compile(r' A known error of `([^`]+)` is listed in `CHANGES\.md` \((v\d+\.\d+), "Known errors in posted figures"\); the picture '
                   r'stays as it was posted\.')
ROW = re.compile(r'^\| ([^|]+) \| ([^|]+) \| https://x\.com/kevinnbass/status/(\d+) \| (\d+) \| ([^|]+) \|')


def rows(path):
    with open(path, newline='', encoding='utf-8') as fh:
        if path.endswith('.jsonl'):
            objs = [json.loads(l) for l in fh if l.strip()]
            return list(dict.fromkeys(k for o in objs for k in o)), len(objs)
        r = list(csv.reader(fh, delimiter='\t'))
        return r[0], len(r) - 1


def commands(md, head):
    if head not in md:
        return []
    m = re.compile(r'```(?:sh|bash)\n(.*?)```', re.S).search(md, md.index(head))
    return [l.strip() for l in m.group(1).split('\n') if l.strip().startswith('python3 ')] if m else []


def check(texts):
    faults, n = [], 0

    def need(ok, what):
        nonlocal n
        n += 1
        if not ok:
            faults.append(what)
    packs = []
    for line in texts['POSTED.md'].split('\n'):
        m = LINE.match(line)
        if m:
            packs.append(m)
        elif line.startswith('- `posted/') and HELD in line:      # readmefix10: a listed pack's line the pattern does not read is a fault
            need(False, f'POSTED.md: the line of {line.split("`")[1]} has the sentences of a listed pack but is not read as one')
    table = [l for l in texts['POSTED.md'].split('\n') if l.startswith('|') and 'posted/' in l]
    for m in packs:
        name = m.group(1)
        d = f'posted/{name}'
        md = open(f'{d}/REPRODUCE.md', encoding='utf-8').read()
        pics = sorted(os.path.basename(p) for p in glob.glob(f'{d}/*.png'))
        need(re.findall(r'`([^`]+\.png)`', m.group(3)) == pics, f'POSTED.md {name}: pictures {m.group(3)} against the folder {pics}')
        n_el, n_cl = rows(f'{d}/elements.tsv')[1], rows(f'{d}/claims.tsv')[1]
        need(int(m.group(4)) == n_el, f'POSTED.md {name}: {m.group(4)} elements; elements.tsv has {n_el} lines')
        need(int(m.group(5)) == n_cl, f'POSTED.md {name}: {m.group(5)} claim lines; claims.tsv has {n_cl} lines')
        cv = re.findall(r'version \*\*(\d{4}-\d{2}-\d{2}[a-z])\*\*', md)
        need((m.group(7) or '') == (cv[0] if cv else ''), f'POSTED.md {name}: catalogue version {m.group(7)}; REPRODUCE.md names {cv[:1]}')
        with open(f'{d}/elements.tsv', newline='', encoding='utf-8') as fh:
            el_text = ' '.join(r.get('text', '') for r in csv.DictReader(fh, delimiter='\t'))
        for num in re.findall(r'\b\d+\b', m.group(2)):
            if not re.fullmatch(r'[1-6]', num):      # the number of a test ("test 2") names the test, not a count
                need(re.search(r'\b' + num + r'\b', el_text) is not None, f'POSTED.md {name}: the number {num} of its description stands in no element')
        times = [l for l in table if f'`{d}/' in l]
        if m.group(9) is None:
            need(not times, f'POSTED.md {name}: "not posted", but {len(times)} lines of the table name its pictures')
        else:
            said = set(t.strip() for t in m.group(9).split(';'))
            got = {c.strip() for l in times for c in l.strip('|').split('|')[:1]}
            need(said <= got and bool(times), f'POSTED.md {name}: posted {sorted(said)}; the table gives {sorted(got)}')
            # postedmark: the pictures the posts showed (the table's file column, from the match): all of them, or those the line names
            shown = sorted({f for l in times for f in re.findall(r'`' + re.escape(d) + r'/([^`/]+\.png)`', l)})
            if m.group(10) is None:
                need(shown == pics, f'POSTED.md {name}: the line names no picture as posted; the table shows {shown} of {pics}')
            else:
                named = re.findall(r'`([^`]+\.png)`', m.group(12))
                # packmail: the build writes a count over ten in digits ("four of its 11 pictures"): read as a number
                num = lambda w_: NUM.get(w_) or (int(w_) if w_.isdigit() else None)
                need(named == shown and num(m.group(10)) == len(shown) and num(m.group(11)) == len(pics) and len(shown) < len(pics),
                     f'POSTED.md {name}: "{m.group(10)} of its {m.group(11)} pictures", {named}; the table shows {shown} of {pics}')
        # AGENTS.md: the row of the pictures' table
        ag = [l for l in texts['AGENTS.md'].split('\n') if l.startswith('| ') and f'(`{d}/`' in l.split('|')[1]]
        need(len(ag) == 1, f'AGENTS.md {name}: {len(ag)} rows of the pictures\' table')
        if len(ag) == 1:
            c = [x.strip() for x in ag[0].strip().strip('|').split(' | ')]
            label = c[0].split(' (`')[0]
            # packmail (round 17): a listed pack that reads no catalogue version has `none` in this cell, as the build writes it from the list
            need(c[1] == (m.group(7) or 'none'), f'AGENTS.md {name}: catalogue version {c[1]!r}')
            cell = lambda s: [x.strip('`') for x in s.split('<br>') if x.strip()]
            need(cell(c[2]) == commands(md, '## The command'), f'AGENTS.md {name}: the rebuild commands differ from REPRODUCE.md')
            need(cell(c[3]) == commands(md, '## How to check every element'), f'AGENTS.md {name}: the check commands differ from REPRODUCE.md')
            need(('not posted when this release was built' in c[0]) == (m.group(9) is None), f'AGENTS.md {name}: the "not posted" note')
            runs = md + ''.join(open(f, encoding='utf-8', errors='replace').read() for f in glob.glob(f'{d}/RUN*.txt'))
            ends = cell(c[4])[-len(cell(c[3])):] if cell(c[3]) else []
            for e in ends:
                need(e in runs, f'AGENTS.md {name}: the check\'s last line {e!r} stands neither in REPRODUCE.md nor in a RUN file')
            st = [l for l in texts['AGENTS.md'].split('\n') if re.match(r'^\| \d \| ', l) and f'`{d}/`' in l]
            need(len(st) == 1 and st[0].split('|')[1].strip() == c[5].strip(), f'AGENTS.md {name}: stack {c[5]!r}; the stacks naming the folder {[s.split("|")[1] for s in st]}')
            k = sum(1 for w in re.findall(r'\b(one|two|three|four|five|six|seven|eight|nine|ten) images?\b', label))
            if k:
                need(NUM[re.search(r'\b(one|two|three|four|five|six|seven|eight|nine|ten) images?\b', label).group(1)] == len(pics),
                     f'AGENTS.md {name}: the label counts {label!r}; the folder has {len(pics)} pictures')
        step6 = [l for l in texts['AGENTS.md'].split('\n') if l.startswith('| 6. ')]
        need(len(step6) == 1 and f'`{d}/`' in step6[0], f'AGENTS.md {name}: route step 6 does not name the folder')
        # FIELDS.md: its section
        sec = texts['FIELDS.md'].split(f'## `{d}/`\n', 1)
        need(len(sec) == 2, f'FIELDS.md {name}: no section')
        if len(sec) == 2:
            body = sec[1].split('\n## ', 1)[0]
            listed = dict(re.findall(r'^- `' + re.escape(d) + r'/([^`]+)` \((\d+) lines?', body, re.M))
            tables = sorted(os.path.relpath(p, d) for p in glob.glob(f'{d}/**/*', recursive=True) if p.endswith(('.tsv', '.jsonl')))
            need(sorted(listed) == tables, f'FIELDS.md {name}: tables {sorted(set(tables) ^ set(listed))} listed or not as they stand')
            for rel in tables:
                if rel not in listed:
                    continue
                head, cnt = rows(f'{d}/{rel}')
                need(int(listed[rel]) == cnt, f'FIELDS.md {name}/{rel}: {listed[rel]} lines; the table has {cnt}')
                ln = re.search(r'^- `' + re.escape(f'{d}/{rel}') + r'` .*$', body, re.M).group(0)
                cols = re.findall(r'(?:\): |; )`([^`]+)`: ', ln)
                need(cols == head, f'FIELDS.md {name}/{rel}: columns {cols[:6]}...; the table has {head[:6]}...')
        rd = [l for l in texts['README.md'].split('\n') if l.startswith('| `posted/`')]
        need(len(rd) == 1 and f'`{d}/`' in rd[0], f'README.md {name}: the row of `posted/` does not name the folder')
    # postedadd: (a) the first paragraph, (b) the posts of each folder, (c) the known errors
    pm = texts['POSTED.md']
    tab = [(m.group(1).strip(), m.group(2).strip(), m.group(3), re.findall(r'`([^`]+)`', m.group(5)))
           for m in (ROW.match(l.strip()) for l in pm.split('\n')) if m]
    if tab:
        days = sorted({(datetime.datetime.strptime(u, '%Y-%m-%dT%H:%M:%SZ') - datetime.timedelta(hours=6)).strftime('%Y-%m-%d') for _c, u, _p, _f in tab})
        m1 = re.search(r'^(\d+) pictures in (\d+) posts on X by the author', pm, re.M)
        need(bool(m1) and (int(m1.group(1)), int(m1.group(2))) == (len(tab), len({t[2] for t in tab})),
             f'POSTED.md first paragraph: {m1.groups() if m1 else None} pictures and posts; the table has {len(tab)} lines of {len({t[2] for t in tab})} posts')
        m2 = re.search(r'all of his posts of (\d{4}-\d{2}-\d{2})(?: (?:and|to) (\d{4}-\d{2}-\d{2}))? \(US Central time\)', pm)
        # packgdiwh (round 18): the days run to the last day the author's record of his posts covers whole, as the clause "(read through
        # <day>, US Central time)" names it; a post of a later day stays in the table, and the paragraph names that day and says the list
        # is not complete for it (without the clause, as before v1.14: the table's last day)
        mt = re.search(r'rest on his own record of his posts \(read through (\d{4}-\d{2}-\d{2}), US Central time\)', pm)
        through = mt.group(1) if mt else days[-1]
        later = [d_ for d_ in days if d_ > through]
        need(bool(m2) and (m2.group(1), m2.group(2) or m2.group(1)) == (days[0], min(days[-1], through)),
             f'POSTED.md first paragraph: the days {m2.groups() if m2 else None}; the table\'s posts run from {days[0]} to {days[-1]} (US Central '
             f'time), the record covers them through {through}')
        ml = re.search(r'The table also lists his posts? of ([0-9, and-]+) \(US Central time\) that his record held when this release was built; '
                       r'for (?:that day|those days) the list is not complete\.', pm)
        need((re.findall(r'\d{4}-\d{2}-\d{2}', ml.group(1)) if ml else []) == later,
             f'POSTED.md first paragraph: the days it says the list is not complete for: {ml.group(1) if ml else None}; the table\'s days after '
             f'{through}: {later}')
        for l in pm.split('\n'):
            mf = re.match(r'^- `posted/([a-z0-9_]+)/`: ', l)
            if not mf:
                continue
            d = f'posted/{mf.group(1)}/'
            mine = sorted((t for t in tab if any(f.startswith(d) for f in t[3])), key=lambda t: (t[1], t[2]))
            posts = list(dict.fromkeys(t[2] for t in mine))
            fu = FURTHER.findall(l)
            if len(posts) > 1:
                times = [next(t[0] for t in mine if t[2] == p_) for p_ in posts]
                need(len(fu) == 1 and NUM.get(fu[0][0].lower()) == len(posts) and fu[0][1].split('; ') == times,
                     f'POSTED.md {d}: {fu} on its posts; the table shows its pictures in {len(posts)} posts, {times}')
            else:
                need(not fu, f'POSTED.md {d}: says {fu[0][0] if fu else ""} posts show its pictures; the table shows them in {len(posts)}')
            for f_, v_ in KNOWN.findall(l):
                ent = re.search(r'(?ms)^## ' + re.escape(v_) + r' .*?(?=^## |\Z)', texts.get('CHANGES.md', ''))
                ke = ent.group(0).split('- Known errors in posted figures', 1)[1].split('\n- ', 1)[0] if ent and '- Known errors in posted figures' in ent.group(0) else ''
                need(os.path.isfile(d + f_) and f'`{d}{f_}`' in ke,
                     f'POSTED.md {d}: a known error of {f_} in CHANGES.md {v_}; the picture stands: {os.path.isfile(d + f_)}, the entry names it: {f"`{d}{f_}`" in ke}')
    return packs, n, faults


def main():
    a = sys.argv[1:]
    if a not in ([], ['--control']):
        sys.exit(__doc__)
    texts = {f: open(f, encoding='utf-8').read() for f in ('POSTED.md', 'AGENTS.md', 'FIELDS.md', 'README.md', 'CHANGES.md')}
    packs, n, faults = check(texts)
    if not packs:
        print('POSTED LINES FAIL: no line of POSTED.md has the form of a listed pack'); sys.exit(1)
    if a == ['--control']:
        if faults:
            print(f'CONTROL FAIL: the unchanged files already give {len(faults)} faults'); sys.exit(1)
        name = packs[0].group(1)
        caught = 0
        for what, f, change in (
                ('an element count in POSTED.md', 'POSTED.md', lambda t: t.replace(packs[0].group(0), packs[0].group(0).replace(
                    f'; {packs[0].group(4)} elements,', f'; {int(packs[0].group(4)) + 1} elements,'), 1)),
                ('a command in AGENTS.md', 'AGENTS.md', lambda t: t.replace(f'posted/{name}/check_figure.py', f'posted/{name}/check_figures.py', 1)),
                ('a column in FIELDS.md', 'FIELDS.md', lambda t: re.sub(r'^(- `posted/' + name + r'/elements\.tsv` .*?)`text`: ', r'\1`words`: ',
                                                                         t, count=1, flags=re.M)),
                ('the count of the pictures in the first paragraph of POSTED.md', 'POSTED.md',      # postedadd
                 lambda t: re.sub(r'^(\d+) pictures in ', lambda m: f'{int(m.group(1)) + 1} pictures in ', t, count=1, flags=re.M))):
            t2 = dict(texts); t2[f] = change(texts[f])
            if t2[f] == texts[f]:
                print(f'control: {what}: the change could not be made'); continue
            _, _, fl = check(t2)
            caught += bool(fl)
            print(f'control: {what}: ' + (f'reported ({fl[0][:120]})' if fl else 'NOT reported'))
        print(f'CONTROL PASS: {caught} of 4 changes reported' if caught == 4 else f'CONTROL FAIL: {caught} of 4 changes reported')
        sys.exit(0 if caught == 4 else 1)
    for f in faults:
        print('FAULT', f)
    print(f'POSTED LINES FAIL {len(faults)} of {n} fields' if faults else f'POSTED LINES PASS {n} fields of {len(packs)} packs')
    sys.exit(1 if faults else 0)


if __name__ == '__main__':
    main()
