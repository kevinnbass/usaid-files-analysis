#!/usr/bin/env python3
"""Recompute, from this repository alone, which file each posted picture shows (`POSTED.md`, `posted/served/`, `posted/match.tsv`).

Run from the root of the analysis repository:
    python3 -I -B method/scripts/match_posted.py              the check; last line `MATCH PASS <n> pictures` or the failures
    python3 -I -B method/scripts/match_posted.py --control    the same on a copy of POSTED.md in memory with two changes (one post's
                                                              file swapped for another's, one time moved by a minute); both must be
                                                              reported: last line `CONTROL PASS 2 of 2 changes reported`
    (--root <folder> for a repository elsewhere)

What it does:
  1. Every picture in `posted/served/` (each picture as X served it for a post of the author's) has the sha256, bytes, width and
     height that `posted/served/SERVED.tsv` gives.
  2. Each served picture and every PNG of this repository outside `posted/served/` are reduced to 128 x 128 grey (Pillow:
     convert("L"), resize with the bicubic filter) and correlated (Pearson; 1.000 is the same picture). Every pair is compared with
     its line of `posted/match.tsv` (within 0.002: a picture library of another version may round otherwise).
  3. For every line of the table in `POSTED.md`: the served picture's best match is a file the line names (the line may name the
     same bytes at two paths), with the score and the next-best score (the best of any file with other bytes) the line prints
     (within 0.002); the sha256 the line prints is that file's; and the two times the line prints are those the post's id gives:
     X ids carry the time in their upper bits, milliseconds since 2010-11-04T01:42:54.657Z: (id >> 22) + 1288834974657; the line
     prints UTC to the second and US Central time (UTC - 6 h) to the minute.
  4. Every served picture has a line in `POSTED.md`, and every line a served picture.
Needs Python 3 with Pillow and numpy (tested: Python 3.14.4, Pillow 12.1.1, numpy 2.3.5). Writes nothing.
(Brief docs/waves/REPO_INTEGRATE_BRIEF.md, Amendment 2, B ruling 1, 2026-12-08.)
"""
import argparse, csv, datetime, hashlib, os, re, sys

EPOCH_MS = 1288834974657


def sha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


def tsv(p):
    with open(p, newline='', encoding='utf-8') as f:
        return list(csv.DictReader(f, delimiter='\t'))


def grey(path):
    """A picture as 128 x 128 grey values, centred and scaled (mean 0, standard deviation 1)."""
    from PIL import Image
    import numpy as np
    with Image.open(path) as im:
        a = np.asarray(im.convert('L').resize((128, 128), Image.Resampling.BICUBIC), dtype='float64').ravel()
    return (a - a.mean()) / (a.std() or 1.0)


def corr(a, b):
    import numpy as np
    return float(np.dot(a, b) / len(a))


def post_time(pid):
    """(UTC to the second, US Central time to the minute) of an X post id."""
    t = datetime.datetime.fromtimestamp(((int(pid) >> 22) + EPOCH_MS) / 1000, datetime.timezone.utc)
    c = t - datetime.timedelta(hours=6)
    return t.strftime('%Y-%m-%dT%H:%M:%SZ'), f'{c.strftime("%b")} {c.day}, {int(c.strftime("%I"))}:{c.strftime("%M %p")}'


def repository_pngs(root):
    out = {}
    for d, ds, fs in os.walk(root):
        ds[:] = sorted(x for x in ds if x != '.git')
        rel_d = os.path.relpath(d, root)
        if rel_d == 'posted/served' or rel_d.startswith('posted/served/'):
            continue
        for f in fs:
            if f.lower().endswith('.png'):
                out[os.path.normpath(os.path.join(rel_d, f))] = os.path.join(d, f)
    return out


def scores(root):
    """{served file: sorted [(score, repository file)]} and the SERVED.tsv lines, from the repository."""
    served = tsv(os.path.join(root, 'posted/served/SERVED.tsv'))
    cands = repository_pngs(root)
    vec = {k: grey(v) for k, v in sorted(cands.items())}
    out = {}
    for s in served:
        v = grey(os.path.join(root, 'posted/served', s['file']))
        out[s['file']] = sorted(((corr(v, w), k) for k, w in vec.items()), key=lambda x: (-x[0], x[1]))
    return out, served, cands


ROW = re.compile(r'^\| (?P<central>[^|]+) \| (?P<utc>[^|]+) \| https://x\.com/kevinnbass/status/(?P<post>\d+) \| (?P<n>\d+) \| '
                 r'(?P<files>[^|]+) \| `(?P<sha>[0-9a-f]{64})` \| (?P<score>[0-9.]+) \| (?P<next>[0-9.]+) \|$')


def posted_lines(text):
    out = []
    for l in text.split('\n'):
        m = ROW.match(l.strip())
        if m:
            d = m.groupdict()
            d['files'] = re.findall(r'`([^`]+)`', d['files'])
            out.append(d)
    return out


def check(root, text, sc, served, cands):
    fails = []
    hashes = {k: sha(v) for k, v in cands.items()}
    for s in served:
        p = os.path.join(root, 'posted/served', s['file'])
        if not os.path.exists(p):
            fails.append(f'{s["file"]}: not in posted/served/'); continue
        from PIL import Image
        with Image.open(p) as im:
            w, h = im.size
        got = (sha(p), str(os.path.getsize(p)), str(w), str(h))
        if got != (s['sha256'], s['bytes'], s['width'], s['height']):
            fails.append(f'{s["file"]}: sha256, bytes, width or height differ from SERVED.tsv')
    m = {(r['served_file'], r['repository_file']): float(r['correlation']) for r in tsv(os.path.join(root, 'posted/match.tsv'))}
    n_pairs = sum(len(v) for v in sc.values())
    if len(m) != n_pairs:
        fails.append(f'posted/match.tsv has {len(m)} pairs; the repository gives {n_pairs}')
    for f, lst in sc.items():
        for s_, k in lst:
            if (f, k) not in m or abs(m[(f, k)] - s_) > 0.002:
                fails.append(f'posted/match.tsv: {f} against {k}: {m.get((f, k))} in the table, {s_:.4f} recomputed')
    lines = posted_lines(text)
    by_file = {s['file']: s for s in served}
    seen = set()
    for d in lines:
        f = next((s['file'] for s in served if s['post'] == f'https://x.com/kevinnbass/status/{d["post"]}' and s['image'] == d['n']), None)
        if f is None:
            fails.append(f'POSTED.md: post {d["post"]} image {d["n"]} has no served picture in SERVED.tsv'); continue
        seen.add(f)
        lst = sc[f]
        best_s, best_k = lst[0]
        nxt = max(s_ for s_, k in lst if hashes[k] != hashes[best_k])
        if best_k not in d['files']:
            fails.append(f'POSTED.md: post {d["post"]} image {d["n"]} names {d["files"]}; its best match is {best_k} ({best_s:.3f})')
        for k in d['files']:
            if k not in hashes or hashes[k] != d['sha']:
                fails.append(f'POSTED.md: post {d["post"]} image {d["n"]}: {k} is not in the repository with the sha256 printed')
        if abs(float(d['score']) - best_s) > 0.002 or abs(float(d['next']) - nxt) > 0.002:
            fails.append(f'POSTED.md: post {d["post"]} image {d["n"]}: scores {d["score"]} / {d["next"]} printed, {best_s:.3f} / {nxt:.3f} recomputed')
        utc, central = post_time(d['post'])
        if d['utc'].strip() != utc or d['central'].strip() != central:
            fails.append(f'POSTED.md: post {d["post"]}: times printed {d["central"].strip()} / {d["utc"].strip()}; the id gives {central} / {utc}')
    for f in by_file:
        if f not in seen:
            fails.append(f'posted/served/{f}: no line of POSTED.md names its post and image')
    return fails, len(lines)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--root', default='.')
    ap.add_argument('--control', action='store_true')
    a = ap.parse_args()
    root = a.root
    if not os.path.exists(os.path.join(root, 'POSTED.md')) or not os.path.exists(os.path.join(root, 'posted/served/SERVED.tsv')):
        sys.exit(f'{root}: no POSTED.md or posted/served/SERVED.tsv (run from the root of the analysis repository, or give --root)')
    text = open(os.path.join(root, 'POSTED.md'), encoding='utf-8').read()
    sc, served, cands = scores(root)
    print(f'served pictures {len(served)}; PNG files of the repository outside posted/served/ {len(cands)}; pairs {len(served) * len(cands)}')
    if not a.control:
        fails, n = check(root, text, sc, served, cands)
        for f in fails:
            print('FAIL', f)
        print(f'MATCH PASS {n} pictures' if not fails else f'MATCH FAIL {len(fails)} failures')
        sys.exit(0 if not fails else 1)
    lines = posted_lines(text)
    a_, b_ = next(d for d in lines), next(d for d in lines if d['sha'] != lines[0]['sha'])
    raw = text.split('\n')
    i = next(k for k, l in enumerate(raw) if f'/status/{a_["post"]} | {a_["n"]} |' in l)
    j = next(k for k, l in enumerate(raw) if f'/status/{b_["post"]} | {b_["n"]} |' in l)
    swap = raw[i].split(' | '), raw[j].split(' | ')
    swap[0][4], swap[0][5] = b_['files'] and '`' + b_['files'][0] + '`', '`' + b_['sha'] + '`'
    raw[i] = ' | '.join(swap[0])
    k = next(k for k, l in enumerate(raw) if ROW.match(l.strip()) and k not in (i,))
    t = raw[k].split(' | ')
    mm = re.search(r':(\d\d) ', t[0])
    t[0] = t[0][:mm.start(1)] + f'{(int(mm.group(1)) + 1) % 60:02d}' + t[0][mm.end(1):]
    raw[k] = ' | '.join(t)
    fails, _ = check(root, '\n'.join(raw), sc, served, cands)
    c1 = any(f'post {a_["post"]} image {a_["n"]} names' in f for f in fails)
    c2 = any('times printed' in f for f in fails)
    print(f'control: post {a_["post"]} image {a_["n"]} made to name {b_["files"][0]}: ' + ('REPORTED' if c1 else 'NOT reported'))
    moved = ROW.match(raw[k].strip()).group('post')
    print(f'control: the Central time printed for post {moved} moved by one minute: ' + ('REPORTED' if c2 else 'NOT reported'))
    print(f'CONTROL PASS {c1 + c2} of 2 changes reported' if c1 and c2 else f'CONTROL FAIL {c1 + c2} of 2 changes reported')
    sys.exit(0 if c1 and c2 else 1)


if __name__ == '__main__':
    main()
