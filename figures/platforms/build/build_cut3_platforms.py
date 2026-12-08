#!/usr/bin/env python3
"""cut3_platforms: among the activities under the platforms test, which company's name stands in the quoted words.

REPACKAGED for the analysis repository (figures/platforms/build/); the drawing code is the drawing house's own of 2026-12-07 (its
third round, the build of out/cut3_platforms_v2 with the owner's foot sentence), unchanged.
Run (from anywhere; Python with matplotlib, numpy and Pillow, and the Inter font: REPRODUCE.md):
    python3 -I -B figures/platforms/build/build_cut3_platforms.py --final --out <new folder>
Options: --analysis <root of the analysis repository> (default: found from this script's place); a table path as the only positional
argument (default: versions/2026-12-07a/cuts/platforms.v2.tsv, the corrected table; see ERRATA.md beside it); --out <new folder>
(default ./rebuilt_cut3_platforms; never the folder of the published picture; refused if it already holds a picture of this cut).
Reads ONE table, the owner's platforms table (columns: platform_named, activities_under_the_platforms_test, paid_for, done, proposed,
discussed; one line per company group and one line "no company named in the quoted words"), and CUTS.md beside it for the number of
activities under the platforms test ("among the N activities under the platforms test"), and for the programs sentence
versions/2026-12-07a/programs_and_parts.tsv. The table's sha256 must equal its pin in build/INPUTS.tsv. Every number drawn comes
from these files at run time. With --final the picture is saved as cut3_platforms.png (the published figures/platforms/platforms.png).
Left out of the drawing house's script: the claim for a post (claim.txt, claim_sources.tsv; text not on the picture).
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import house as H  # noqa: E402

CUT = 'cut3_platforms'
NONE_LINE = 'no company named in the quoted words'
RUN = {'Facebook, Instagram, WhatsApp (Meta)': 'Meta or its products (Facebook, Instagram, WhatsApp)', 'Google, YouTube': 'Google or YouTube'}
GRADE_NOTE = ("Paid for: the document shows USAID funding (an award, an amount, a purchase, a named grantee) or presents the work as "
              "USAID's own program. Done: staff shown doing it, or reported as done or under way, no funding shown. Proposed: a plan, "
              "draft, recommendation or funding request. Discussed: raised or briefed, no USAID action shown.")


def main(argv=None):
    a = H.parse_args(sys.argv[1:] if argv is None else argv, CUT)
    H.pinned_check(a.table)
    V = H.version_info(a, a.table)
    cols, rows, _ = H.read_table(a.table, a.rename)
    NCOL = 'activities_under_the_platforms_test'
    H.need(cols, ['platform_named', NCOL] + H.GRADES, a.table)
    md_path, md = H.cuts_md(a.table)
    n_t1 = H.cuts_number(md, r'among the (\d+) activities under the platforms test')
    if n_t1 is None:
        sys.exit('CUTS.md beside the table does not hold "among the N activities under the platforms test"')
    T = lambda line, col: f'table|platform_named={line}|{col}'     # noqa: E731
    for r in rows:
        r['n'] = H.to_int(r[NCOL])
        r['g'] = {g: H.to_int(r[g]) for g in H.GRADES}
        if sum(r['g'].values()) != r['n']:
            sys.exit(f'{a.table}: the grade columns of {r["platform_named"]!r} do not add up to its count')
    none = [r for r in rows if r['platform_named'] == NONE_LINE]
    named = sorted([r for r in rows if r['platform_named'] != NONE_LINE], key=lambda r: -r['n'])
    if len(none) != 1 or len(named) < 3:
        sys.exit(f'{a.table}: expected company lines and one line {NONE_LINE!r}')
    none = none[0]
    order = named + [none]

    W = 15.0
    Hh = a.height or 15.0
    pg = H.Page(W, Hh)
    pg.version = V['name']
    fig = pg.fig
    LEFT, RIGHT = 0.60, 14.40
    from matplotlib.patches import Rectangle
    run = lambda r: RUN.get(r['platform_named'], r['platform_named'])    # noqa: E731
    c1, c2, c3 = named[:3]
    title = (f'Of the {n_t1} activities under the platforms test, {c1["n"]} name {run(c1)}, {c2["n"]}\u00a0{run(c2)}, '
             f'{c3["n"]}\u00a0{run(c3)}')
    sub = (f'The {n_t1} activities {V["of"]} under the test "asking platforms to remove, restrict or flag content", by the '
           'company whose name (or a product of it) stands in their quoted words. An activity naming two companies counts under each.')
    t = pg.header(LEFT, RIGHT, title, ['cuts|among the N activities under the platforms test', T(c1['platform_named'], NCOL),
                                       T(c2['platform_named'], NCOL), T(c3['platform_named'], NCOL)],
                  sub, ['cuts|among the N activities under the platforms test'], tsize=36)

    # ---- the grade table, which is also the legend
    TX = [9.50, 10.90, 12.35, 13.82]
    lt = t + 0.75
    for x, g in zip(TX, H.GRADES):
        fig.add_artist(Rectangle((pg.X(x - 0.32), pg.Y(lt + 0.26)), pg.X(0.64), 0.26 / Hh, transform=fig.transFigure, facecolor=H.RAMP[g],
                                 edgecolor='none'))
        pg.text(x, lt + 0.46, H.GRADE_WORDS[g], 'legend', fontsize=17, color=H.INK, ha='center', va='top', fontweight='medium')
    pg.text(TX[0] - 0.55, lt - 0.12, 'How firmly the documents show it', 'legend title', fontsize=18, color=H.INK2, va='bottom')
    # ---- bars
    AX_L, AX_R = 4.75, 8.70
    r0 = lt + 1.45
    pitch = 1.16
    vmax = max(r['n'] for r in order)
    scale = (AX_R - AX_L - 0.55) / vmax
    gap = 0.025
    for i, r in enumerate(order):
        tc = r0 + i * pitch
        lab = 'No company named' if r is none else r['platform_named']
        pg.text(LEFT, tc, lab, f'bar label {r["platform_named"]}', width=AX_L - LEFT - 0.25, fontsize=23, color=H.INK, va='center',
                fontweight='medium', linespacing=1.2)
        x = AX_L
        segs = [(g, r['g'][g]) for g in H.GRADES if r['g'][g]]
        for j, (g, v) in enumerate(segs):
            w = v * scale - (gap if j < len(segs) - 1 else 0)
            fig.add_artist(Rectangle((pg.X(x), pg.Y(tc + 0.24)), pg.X(w), 0.48 / Hh, transform=fig.transFigure, facecolor=H.RAMP[g],
                                     edgecolor='none'))
            pg.mark(f'bar segment {H.GRADE_WORDS[g]}', v, T(r['platform_named'], g))
            x += v * scale
        pg.text(x + 0.10, tc, f'{r["n"]}', f'bar total {r["platform_named"]}', [T(r['platform_named'], NCOL)], fontsize=27,
                fontweight='semibold', color=H.INK, va='center')
        for xx, g in zip(TX, H.GRADES):
            v = r['g'][g]
            pg.text(xx, tc, f'{v}', f'cell {r["platform_named"]} {H.GRADE_WORDS[g]}', [T(r['platform_named'], g)], fontsize=22,
                    color=H.INK if v else H.AXIS, ha='center', va='center')
        if i == len(named) - 1:
            fig.add_artist(Rectangle((pg.X(LEFT), pg.Y(tc + pitch / 2 + 0.006)), pg.X(RIGHT - LEFT), 0.012 / Hh, transform=fig.transFigure,
                                     facecolor=H.GRID, edgecolor='none'))
    bottom = r0 + (len(order) - 1) * pitch + 0.75
    gn = pg.text(LEFT, bottom, GRADE_NOTE, 'grade note', width=RIGHT - LEFT, fontsize=16, color=H.INK2, va='top', linespacing=1.35)
    ft = bottom + pg.height(gn) + 0.35
    # the matching rule as the owner worded it for the corrected table platforms.v2.tsv (ERRATA.md; owner's check of
    # out/cut3_platforms_v2, 2026-12-07); builds from the old platforms.tsv are no longer made
    foot = (f'What this does not show. {H.SEL} Counts are {H.OWNER_UNIVERSE}. This shows which company the quoted passage names, '
            'not what the company did. A company is counted when its name (or a product of it) stands in the quoted words (the row\'s '
            'main quotation, in upper or lower case; "Meta", "FB" and "Alphabet" only as capitalised) of one of the activity\'s rows '
            'that carry the platforms test.')
    prog, prog_src = H.umbrella_sentence(V, md)
    foot += ' ' + prog.replace(' ', '\u00a0', 1)     # a no-break space keeps the sentence's first number with its words
    end = pg.foot(LEFT, RIGHT, ft, foot, prog_src, V['sources'], V['sources_src'])
    if end > Hh - 0.2:
        print(f'sources end at {end:.2f} in: too low')
    if a.plant_overlap:
        pg.text(LEFT + 0.5, 0.60, 'control: this line is put on top of the title', 'control', fontsize=24, color=H.INK, va='top')

    # the canvas grows at the bottom when the foot needs room (owner ruling of 2026-12-07: shrink no type); nothing above moves
    if end + 0.30 > Hh + 1e-6 and not a.height:
        pg.plt.close(fig)
        return main(sys.argv[1:] + ['--height', f'{end + 0.30:.2f}'])
    pg.save(a.out, CUT, a.final, a.table, extra_inputs=[md_path], claim=None)
    print(f'{CUT}: lines {len(order)}; sources end at {end:.2f} of {Hh} in')


if __name__ == '__main__':
    main()
