#!/usr/bin/env python3
"""cut8_overlaps: how many activities meet two or more tests, and which pairs of tests.

REPACKAGED for the analysis repository (figures/overlaps/build/); the drawing code is the drawing house's own of 2026-12-07, unchanged.
Run (from anywhere; Python with matplotlib, numpy and Pillow, and the Inter font: REPRODUCE.md):
    python3 -I -B figures/overlaps/build/build_cut8_overlaps.py --final --out <new folder>
Options: --analysis <root of the analysis repository> (default: found from this script's place); a table path as the only positional
argument (default: versions/2026-12-07a/cuts/overlaps.tsv of the analysis repository); --out <new folder> (default
./rebuilt_cut8_overlaps; never the folder of the published picture; refused if it already holds a picture of this cut).
Reads ONE table, the owner's overlaps.tsv (columns: line, test_a, test_b, activities; lines "activities with at least one test",
"activities that meet exactly N test(s)", "activities that meet two or more tests", and "activities that meet both" with the two
tests' full names), CUTS.md beside it (the version and "This version holds N activities"), and for the programs sentence
versions/2026-12-07a/programs_and_parts.tsv. The table's sha256 must equal its pin in build/INPUTS.tsv. Every number drawn comes
from these files at run time. With --final the picture is saved as cut8_overlaps.png (the published figures/overlaps/overlaps.png).
Left out of the drawing house's script: the claim for a post (claim.txt, claim_sources.tsv; text not on the picture) and the check
that the claim template's two named pairs are the table's two largest.
"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import house as H  # noqa: E402

CUT = 'cut8_overlaps'
SHORT = {'T1': 'Platforms', 'T2': 'Monitoring', 'T3': 'Messaging', 'T4': 'Political actors', 'T5': "USAID's own image", 'T6': 'U.S. audiences'}
KEY = {'T1': 'asking platforms to remove, restrict or flag content', 'T2': 'monitoring what people, pages and outlets say',
       'T3': 'paid or unattributed messaging to shift what audiences believe', 'T4': 'support to them abroad',
       'T5': 'promoting it', 'T6': 'reaching or concerning audiences in the United States'}
BAR = '#1b64be'


def low(s):
    return s if s.startswith('USAID') or s.startswith('U.S.') else s[0].lower() + s[1:]


def main(argv=None):
    a = H.parse_args(sys.argv[1:] if argv is None else argv, CUT)
    H.pinned_check(a.table)
    V = H.version_info(a, a.table)
    cols, rows, _ = H.read_table(a.table, a.rename)
    H.need(cols, ['line', 'test_a', 'test_b', 'activities'], a.table)
    by_full = {v: k for k, v in H.TESTS.items()}
    L = lambda line: f'table|line={line}|activities'                 # noqa: E731
    P = lambda ta, tb: f'table|line=activities that meet both;test_a={ta};test_b={tb}|activities'   # noqa: E731
    single = {r['line']: H.to_int(r['activities']) for r in rows if r['line'] != 'activities that meet both'}
    need_lines = ['activities with at least one test', 'activities that meet two or more tests']
    for x in need_lines:
        if x not in single:
            sys.exit(f'{a.table}: no line {x!r}')
    n_all, n_two = single['activities with at least one test'], single['activities that meet two or more tests']
    exact = []
    for k in range(1, 7):
        for nm in (f'activities that meet exactly {k} test', f'activities that meet exactly {k} tests'):
            if nm in single:
                exact.append((k, single[nm], nm))
    pairs = []
    for r in rows:
        if r['line'] != 'activities that meet both':
            continue
        ta, tb = r['test_a'], r['test_b']
        if ta not in by_full or tb not in by_full:
            sys.exit(f'{a.table}: test name not known: {ta!r} / {tb!r}')
        pairs.append((by_full[ta], by_full[tb], H.to_int(r['activities']), P(ta, tb)))
    if len(pairs) != 15:
        sys.exit(f'{a.table}: expected 15 pairs of the six tests, found {len(pairs)}')
    nz = sorted([p for p in pairs if p[2] > 0], key=lambda p: -p[2])
    zero = [p for p in pairs if p[2] == 0]
    top = nz[0]

    W = 15.0
    Hh = a.height or 15.0
    pg = H.Page(W, Hh)
    pg.version = V['name']
    fig = pg.fig
    LEFT, RIGHT = 0.60, 14.40
    from matplotlib.patches import Rectangle

    pair_txt = lambda p: f'{SHORT[p[0]]} + {SHORT[p[1]]}'          # noqa: E731
    pair_run = lambda p: f'{low(SHORT[p[0]])} and {low(SHORT[p[1]])}'   # noqa: E731
    title = f'{n_two} of the {n_all} activities meet two or more tests, most often {pair_run(top)} ({top[2]})'
    sub = (f'The {n_all} activities {V["of"]} (those that meet at least one of six tests), by the tests each meets. "Both" '
           'means the same activity carries both tests, not necessarily in the same passage.')
    t = pg.header(LEFT, RIGHT, title, [L('activities that meet two or more tests'), L('activities with at least one test'), top[3]], sub,
                  [L('activities with at least one test')])

    # ---- the one big number
    bt = t + 0.24
    big = pg.text(LEFT, bt, f'{n_two}', 'big number', [L('activities that meet two or more tests')], fontsize=92, fontweight='semibold',
                  color='#0e3d7e', va='top')
    fig.canvas.draw()
    bw = pg.width(big)
    bwords = pg.text(LEFT + bw + 0.30, bt + 0.20, f'of the {n_all} activities meet two or more of the six tests', 'big number words',
                     [L('activities with at least one test')], fontsize=28, color=H.INK, va='top', linespacing=1.2)
    ex_txt = ' · '.join(f'{v} {"meets" if v == 1 else "meet"} exactly {"one two three four five six".split()[k - 1]}' for k, v, _ in exact)
    ex = pg.text(LEFT + bw + 0.30, bt + 0.20 + pg.height(bwords) + 0.16, ex_txt, 'exact counts', [L(nm) for _, _, nm in exact], fontsize=19, color=H.INK2, va='top')
    bar_t0 = max(bt + pg.height(big), bt + 0.20 + pg.height(bwords) + 0.16 + pg.height(ex)) + 0.32

    # ---- bars for the pairs with a count
    pg.text(LEFT, bar_t0, 'Activities that meet both tests of a pair', 'bars title', fontsize=21, fontweight='semibold', color=H.INK, va='top')
    LAB_R = LEFT + 5.70
    BAR_L, BAR_W = LAB_R + 0.25, RIGHT - LAB_R - 1.05
    pitch = 0.37
    vmax = top[2]
    r0 = bar_t0 + 0.60
    for i, p in enumerate(nz):
        tc = r0 + i * pitch
        pg.text(LAB_R, tc, pair_txt(p), f'bar label {p[0]}+{p[1]}', fontsize=20, color=H.INK, va='center', ha='right')
        w = BAR_W * p[2] / vmax
        fig.add_artist(Rectangle((pg.X(BAR_L), pg.Y(tc + 0.12)), pg.X(w), 0.24 / Hh, transform=fig.transFigure, facecolor=BAR, edgecolor='none'))
        pg.mark('pair bar', p[2], p[3])
        pg.text(BAR_L + w + 0.10, tc, f'{p[2]}', f'bar count {p[0]}+{p[1]}', [p[3]], fontsize=20, fontweight='semibold', color=H.INK, va='center')
    zt = r0 + (len(nz) - 1) * pitch + 0.33
    if zero:
        zs = 'No activity meets both: ' + '; '.join(pair_run(p) for p in zero) + '.'
        z = pg.text(LEFT, zt, zs, 'zero pairs', [f'zero|{p[3]}' for p in zero], width=RIGHT - LEFT, fontsize=17, color=H.INK, va='top',
                    linespacing=1.3)
        zt += pg.height(z)
    # ---- key of the six tests
    kt = zt + 0.16
    key = 'The six tests: ' + '; '.join(f'{SHORT[k]}: {KEY[k]}' for k in sorted(SHORT)) + '.'
    kk = pg.text(LEFT, kt, key, 'test key', width=RIGHT - LEFT, fontsize=16, color=H.INK2, va='top', linespacing=1.35)
    ft = kt + pg.height(kk) + 0.20
    foot = (f'What this does not show. {H.SEL} Counts are {H.OWNER_UNIVERSE}. An activity meets a test when the catalogue gives it a '
            'grade under that test; "both" means the same activity carries both tests, not necessarily in the same passage. The largest '
            "pair is partly by definition: a paid campaign about USAID's own reputation meets both the messaging test and the own-image "
            'test. These rest '
            'on the fields that were checked most (two final readers per activity and test). An activity that meets three tests is '
            'counted in each of its three pairs.')
    prog, prog_src = H.umbrella_sentence(V, H.cuts_md(a.table)[1])
    foot += ' ' + prog
    end = pg.foot(LEFT, RIGHT, ft, foot, prog_src, V['sources'], V['sources_src'], fsize=15, ssize=13.5)
    if a.plant_overlap:
        pg.text(LEFT + 0.5, 0.60, 'control: this line is put on top of the title', 'control', fontsize=24, color=H.INK, va='top')
    if end > Hh - 0.25:
        print(f'bottom of the sources line at {end:.2f} in: too low')

    # the canvas grows at the bottom when the foot needs room (owner ruling of 2026-12-07: shrink no type); nothing above moves
    if end + 0.30 > Hh + 1e-6 and not a.height:
        pg.plt.close(fig)
        return main(sys.argv[1:] + ['--height', f'{end + 0.30:.2f}'])
    pg.save(a.out, CUT, a.final, a.table, extra_inputs=[H.cuts_md(a.table)[0]], claim=None, faults_ok=False)
    print(f'{CUT}: pairs with a count {len(nz)}, without {len(zero)}; sources end at {end:.2f} of {Hh} in')


if __name__ == '__main__':
    main()
