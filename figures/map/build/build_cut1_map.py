#!/usr/bin/env python3
"""cut1_map: a world map of the countries named in the quoted passages, with the ranked list beside it.

REPACKAGED for the analysis repository (figures/map/build/); the drawing code is the drawing house's own of 2026-12-07, unchanged.
Run (from anywhere; Python with matplotlib, numpy, shapely and Pillow, and the Inter font: REPRODUCE.md):
    python3 -I -B figures/map/build/build_cut1_map.py --final --out <new folder>
Options: --analysis <root of the analysis repository> (default: found from this script's place); a table path as the only positional
argument (default: versions/2026-12-07a/cuts/places.tsv of the analysis repository); --out <new folder> (default ./rebuilt_cut1_map;
never the folder of the published picture; refused if it already holds a picture of this cut).
Reads ONE table, the owner's places.tsv (columns: place, kind, activities, strongest_grade_paid_for, strongest_grade_done,
strongest_grade_proposed, strongest_grade_discussed; kinds country, territory, region, group not named by country, global, none),
and the owner's CUTS.md beside it for the sentence "N of the M activities name at least one country or territory"; the programs
sentence from versions/2026-12-07a/programs_and_parts.tsv; the country shapes from build/inputs/naturalearth_lowres/ (Natural Earth,
public domain) and build/inputs/shape_names.tsv. The table's sha256 must equal its pin in build/INPUTS.tsv.
Without --final the picture carries the DRAFT mark and is saved as DRAFT_cut1_map.png; with --final as cut1_map.png (plus _1200 and
_560 copies, the .svg, elements.tsv and build.json). The published picture is figures/map/map.png (= cut1_map.png of the final build).
Left out of the drawing house's script: the claim for a post (claim.txt, claim_sources.tsv; text not on the picture).
"""
import csv
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import house as H  # noqa: E402
import ne_shapes  # noqa: E402

CUT = 'cut1_map'
COUNTRY_KINDS = ('country', 'territory')
ZERO = '#ececec'
STEP_COLORS = ['#b6d5f8', '#84b9f3', '#519ced', '#2370cd', '#1757ac', '#0e3d7e']   # one hue, light to dark (dataviz sequential blue)
BAR = '#1757ac'
BREAK_SETS = ([1, 3, 5, 10, 15, 20], [1, 3, 5, 10, 20, 30], [1, 3, 10, 20, 40, 60], [1, 5, 10, 25, 50, 100], [1, 2, 3, 5, 8, 12])


def breaks_for(maxv):
    """Six steps; the set whose top step starts at or below the largest count and above half of it."""
    for b in BREAK_SETS:
        if b[-1] <= maxv < 2 * b[-1]:
            return b
    return BREAK_SETS[-1] if maxv < 12 else BREAK_SETS[3]


def step_of(v, brks):
    k = -1
    for i, b in enumerate(brks):
        if v >= b:
            k = i
    return k


def step_label(brks, i):
    lo = brks[i]
    if i == len(brks) - 1:
        return f'{lo} or more'
    hi = brks[i + 1] - 1
    return f'{lo}' if hi == lo else (f'{lo} or {hi}' if hi == lo + 1 else f'{lo} to {hi}')


def main(argv=None):
    a = H.parse_args(sys.argv[1:] if argv is None else argv, CUT)
    H.pinned_check(a.table)
    V = H.version_info(a, a.table)
    cols, rows, _ = H.read_table(a.table, a.rename)
    H.need(cols, ['place', 'kind', 'activities', 'strongest_grade_paid_for', 'strongest_grade_done', 'strongest_grade_proposed',
                  'strongest_grade_discussed'], a.table)
    md_path, md = H.cuts_md(a.table)
    PAT = r'(\d+) of the (\d+) activities name at least one country or territory'
    n_named, n_all = H.cuts_number(md, PAT, 1), H.cuts_number(md, PAT, 2)
    if n_named is None:
        sys.exit('CUTS.md beside the table does not hold "N of the M activities name at least one country or territory"')
    T = lambda place, col: f'table|place={place}|{col}'     # noqa: E731
    for r in rows:
        r['n'] = H.to_int(r['activities'])
    places = [r for r in rows if r['kind'] in COUNTRY_KINDS and r['n'] > 0]
    other_kinds = {r['kind'] for r in rows} - set(COUNTRY_KINDS) - {'region', 'group not named by country', 'global', 'none'}
    if other_kinds:
        sys.exit(f'places table has kinds this picture does not know: {sorted(other_kinds)}')
    ranked = sorted(places, key=lambda r: -r['n'])          # stable: the owner's order breaks ties
    K = 12
    while K > 10 and K < len(ranked) and ranked[K - 1]['n'] == ranked[K]['n']:
        K -= 1
    top = ranked[:K]
    maxv = ranked[0]['n']
    brks = breaks_for(maxv)

    # ---- shapes
    shp_names = {r['place']: r['natural_earth_name'] for r in csv.DictReader(open(os.path.join(H.HERE, 'inputs', 'shape_names.tsv'),
                                                                                    encoding='utf-8'), delimiter='\t')}
    world = ne_shapes.countries()
    by_name = {c['name']: c for c in world}
    missing = [r['place'] for r in places if shp_names.get(r['place'], r['place']) not in by_name]
    if missing:
        sys.exit(f'no shape for {missing}: add them to data/shape_names.tsv')
    count_of = {shp_names.get(r['place'], r['place']): r for r in places}
    # Crimea: the shapes file draws it inside Russia; the owner's mapping counts it under Ukraine, so it is drawn with Ukraine.
    from shapely.geometry import Point, Polygon
    crimea = Point(34.1, 45.0)
    ru = by_name['Russia']
    keep, moved = [], []
    for ring in ru['rings']:
        (moved if len(ring) > 3 and Polygon(ring).contains(crimea) and ring[:, 0].max() < 37 else keep).append(ring)
    if len(moved) != 1:
        sys.exit('could not find the Crimea ring in the shapes file')
    ru['rings'] = keep
    by_name['Ukraine']['rings'] = by_name['Ukraine']['rings'] + moved

    W = 15.0
    Hh = a.height or 15.0
    pg = H.Page(W, Hh)
    pg.version = V['name']
    fig = pg.fig
    LEFT, RIGHT = 0.60, 14.40
    from matplotlib.patches import Polygon as MPoly, Circle, Rectangle

    # ---- title and subtitle
    lead = [r for r in ranked if r['n'] == maxv]
    if len(lead) == 1:
        lead_txt, lead_src = f"{lead[0]['place']} leads, with {maxv}", [T(lead[0]['place'], 'activities')]
    else:
        names = [r['place'] for r in lead]
        lead_txt = (', '.join(names[:-1]) + ' and ' + names[-1]) + f' lead, with {maxv} each'
        lead_src = [T(names[0], 'activities')]
    kw = dict(fontsize=38, fontweight='semibold', color=H.INK, va='top', linespacing=1.15)
    title = pg.text(LEFT, 0.50, f"The USAID Files' activities name {len(places)} countries and territories; {lead_txt}",
                    'title', ['rule|count of lines of kind country or territory with activities > 0'] + lead_src,
                    width=RIGHT - LEFT, **kw)
    t = 0.50 + pg.height(title) + 0.28
    kw = dict(fontsize=21, color=H.INK2, va='top', linespacing=1.35)
    sub = pg.text(LEFT, t, f'The {n_all} activities {V["of"]} (those that meet at least one of six tests), by the countries '
                  f'named in their quoted passages. {n_named} name at least one country or territory; an activity naming two countries '
                  'counts under each.', 'subtitle',
                  ['cuts|N of the M activities name at least one country or territory (M)',
                   'cuts|N of the M activities name at least one country or territory (N)'], width=RIGHT - LEFT, **kw)
    top_t = t + pg.height(sub) + 0.15

    # ---- the map
    xs, ys = [], []
    proj = {}
    for c in world:
        if c['name'] in ('Antarctica', 'Fr. S. Antarctic Lands'):
            continue
        rings = []
        for ring in c['rings']:
            x, y = ne_shapes.equal_earth(ring[:, 0], ring[:, 1])
            rings.append(np.column_stack([x, y]))
            xs.append(x)
            ys.append(y)
        proj[c['name']] = rings
    allx, ally = np.concatenate(xs), np.concatenate(ys)
    x0, x1, y0, y1 = allx.min(), allx.max(), ally.min(), ally.max()
    MAP_L, MAP_W = 0.35, 9.55
    MAP_H = MAP_W * (y1 - y0) / (x1 - x0)
    MAP_T = top_t + 0.40
    ax = fig.add_axes([pg.X(MAP_L), pg.Y(MAP_T + MAP_H), pg.X(MAP_W), MAP_H / Hh])
    ax.set_xlim(x0, x1)
    ax.set_ylim(y0, y1)
    ax.set_aspect('equal')
    ax.axis('off')
    for name, rings in proj.items():
        r = count_of.get(name)
        if r:
            col = STEP_COLORS[step_of(r['n'], brks)]
            pg.mark('country shade', r['n'], T(r['place'], 'activities'))
        else:
            col = ZERO
        for ring in rings:
            ax.add_patch(MPoly(ring, closed=True, facecolor=col, edgecolor='white', linewidth=0.5, zorder=2))
    for r in places:                                   # a place too small to see gets a dot in its step color
        rings = proj[shp_names.get(r['place'], r['place'])]
        area = sum(abs(Polygon(q).area) for q in rings if len(q) > 3)
        if area < 0.0006:
            c = Polygon(max(rings, key=lambda q: abs(Polygon(q).area) if len(q) > 3 else 0)).representative_point()
            ax.add_patch(Circle((c.x, c.y), 0.013, facecolor=STEP_COLORS[step_of(r['n'], brks)], edgecolor='white', linewidth=0.6, zorder=3))
    # markers holding the count, for the ranked places; pushed apart where crowded, with a leader line
    sx = MAP_W / (x1 - x0)                              # inches per map unit

    def anchor(r):
        rings = proj[shp_names.get(r['place'], r['place'])]
        big = max(rings, key=lambda q: abs(Polygon(q).area) if len(q) > 3 else 0)
        p = Polygon(big).representative_point()
        return np.array([p.x, p.y])
    anc = np.array([anchor(r) for r in top]) * sx
    pos = anc.copy()
    R = 0.20                                            # marker radius, inches
    sep = 2 * R + 0.06
    # crowded places (markers that would touch) go on a ring around their group, each in its own direction, so the shading of the
    # countries under them stays visible; a leader line joins each marker to its country
    n_t = len(anc)
    grp = list(range(n_t))

    def g_of(i):
        while grp[i] != i:
            grp[i] = grp[grp[i]]
            i = grp[i]
        return i
    for i in range(n_t):
        for j in range(i + 1, n_t):
            if np.hypot(*(anc[i] - anc[j])) < sep + 0.10:
                grp[g_of(i)] = g_of(j)
    groups = {}
    for i in range(n_t):
        groups.setdefault(g_of(i), []).append(i)
    for members in groups.values():
        if len(members) < 2:
            continue
        cen = anc[members].mean(axis=0)
        rr = max(np.hypot(*(anc[i] - cen)) for i in members) + R + 0.22
        want = {i: np.arctan2(*(anc[i] - cen)[::-1]) for i in members}
        order = sorted(members, key=lambda i: want[i])
        ang = np.array([want[i] for i in order])
        gap = 2 * np.arcsin(min(1.0, (R + 0.05) / rr))
        for _ in range(500):
            ok = True
            for k in range(len(ang)):
                nxt = (k + 1) % len(ang)
                d = (ang[nxt] - ang[k]) % (2 * np.pi)
                if len(ang) > 1 and d < gap:
                    ang[k] -= (gap - d) / 2
                    ang[nxt] += (gap - d) / 2
                    ok = False
            if ok:
                break
        for i, th in zip(order, ang):
            pos[i] = cen + rr * np.array([np.cos(th), np.sin(th)])
    for _ in range(800):
        moved_any = False
        for i in range(len(pos)):
            for j in range(i + 1, len(pos)):
                d = pos[j] - pos[i]
                dist = np.hypot(*d)
                if dist < sep:
                    if dist < 1e-6:
                        d, dist = np.array([0.0, 1.0]), 1.0
                    push = (sep - dist) / 2 * d / dist
                    pos[i] -= push
                    pos[j] += push
                    moved_any = True
        if not moved_any:
            break
    pos /= sx
    anc /= sx
    marker_artists = []
    for r, p, q in zip(top, pos, anc):
        if np.hypot(*(p - q)) * sx > R * 0.9:
            ax.plot([q[0], p[0]], [q[1], p[1]], color=H.INK, linewidth=1.2, zorder=5, solid_capstyle='round', clip_on=False)
            ax.add_patch(Circle(q, 0.011, facecolor=H.INK, edgecolor='none', zorder=5, clip_on=False))
        ax.add_patch(Circle(p, R / sx, facecolor='white', edgecolor=H.INK, linewidth=1.6, zorder=6, clip_on=False))
        marker_artists.append(pg.text(p[0], p[1], f"{r['n']}", f"map marker {r['place']}", [T(r['place'], 'activities')], ax=ax,
                                      fontsize=16, fontweight='semibold', color=H.INK, ha='center', va='center', zorder=7, clip_on=False))
    # the United States note, from its own grade columns
    us = next((r for r in places if r['place'] == 'United States'), None)
    if us:
        pf = H.to_int(us['strongest_grade_paid_for'])
        pf_txt = 'none paid for' if pf == 0 else f'{pf} paid for'
        pf_src = [f"zero|{T('United States', 'strongest_grade_paid_for')}"] if pf == 0 else [T('United States', 'strongest_grade_paid_for')]
        _, uy = ne_shapes.equal_earth(np.array([-142.0]), np.array([10.0]))
        ux = [x0 + 0.06 / sx]
        pg.text(ux[0], uy[0], f"United States: {us['n']},\n{pf_txt}\n({H.to_int(us['strongest_grade_done'])} done, "
                f"{H.to_int(us['strongest_grade_proposed'])} proposed,\n{H.to_int(us['strongest_grade_discussed'])} discussed)",
                'map note United States',
                [T('United States', 'activities')] + pf_src + [T('United States', 'strongest_grade_done'),
                                                               T('United States', 'strongest_grade_proposed'),
                                                               T('United States', 'strongest_grade_discussed')], ax=ax, fontsize=16, fontweight='semibold', color=H.INK, ha='left',
                va='top', linespacing=1.2, zorder=7)
    # ---- legend under the map
    lt = MAP_T + MAP_H + 0.30
    pg.text(MAP_L + 0.25, lt, 'Activities naming the country', 'legend title', fontsize=19, color=H.INK2, va='top')
    sw_t = lt + 0.50
    SW, GAP = 1.22, 0.08
    sx0 = MAP_L + 0.25
    fig.add_artist(Rectangle((pg.X(sx0), pg.Y(sw_t + 0.26)), pg.X(SW), 0.26 / Hh, transform=fig.transFigure, facecolor=ZERO, edgecolor='none'))
    pg.text(sx0 + SW / 2, sw_t + 0.38, 'none', 'legend step', [], fontsize=18, color=H.INK, ha='center', va='top')
    for i, colr in enumerate(STEP_COLORS):
        x = sx0 + (i + 1) * (SW + GAP)
        fig.add_artist(Rectangle((pg.X(x), pg.Y(sw_t + 0.26)), pg.X(SW), 0.26 / Hh, transform=fig.transFigure, facecolor=colr, edgecolor='none'))
        lab = step_label(brks, i)
        pg.text(x + SW / 2, sw_t + 0.38, lab, 'legend step', [f'rule|step {i + 1} of breaks {brks} from the largest count'] * len(H.nums(lab)),
                fontsize=18, color=H.INK, ha='center', va='top')
    legend_bottom = sw_t + 0.38 + 0.36

    # ---- ranked list beside the map
    CX = 10.20
    BAR_L, BAR_W = CX + 2.40, 0.90
    PX = RIGHT - 0.02
    pg.text(CX, MAP_T - 0.10, 'Named most', 'list title', fontsize=22, fontweight='semibold', color=H.INK, va='top')
    pg.text(PX, MAP_T - 0.06, 'paid for', 'list paid-for head', fontsize=16, color=H.INK2, va='top', ha='right')
    row_t = MAP_T + 0.58
    pitch = 0.425
    for i, r in enumerate(top):
        tc = row_t + i * pitch
        pg.text(CX, tc, r['place'], f"list name {r['place']}", fontsize=20, color=H.INK, va='center')
        w = BAR_W * r['n'] / maxv
        fig.add_artist(Rectangle((pg.X(BAR_L), pg.Y(tc + 0.09)), pg.X(w), 0.18 / Hh, transform=fig.transFigure, facecolor=BAR, edgecolor='none'))
        pg.mark('list bar', r['n'], T(r['place'], 'activities'))
        pg.text(BAR_L + w + 0.07, tc, f"{r['n']}", f"list count {r['place']}", [T(r['place'], 'activities')],
                fontsize=20, fontweight='semibold', color=H.INK, va='center')
        pf = H.to_int(r['strongest_grade_paid_for'])
        s, src = ('none', [f"zero|{T(r['place'], 'strongest_grade_paid_for')}"]) if pf == 0 else (f'{pf}', [T(r['place'], 'strongest_grade_paid_for')])
        pg.text(PX, tc, s, f"list paid for {r['place']}", src, fontsize=18, color=H.INK2, va='center', ha='right')
    list_bottom = row_t + (len(top) - 1) * pitch + 0.30

    # ---- the lines that are not countries, across the page under map and list
    ot = max(legend_bottom, list_bottom) + 0.30
    fig.add_artist(Rectangle((pg.X(LEFT), pg.Y(ot - 0.12)), pg.X(RIGHT - LEFT), 0.012 / Hh, transform=fig.transFigure, facecolor=H.GRID, edgecolor='none'))
    pg.text(LEFT, ot + 0.08, 'Not countries, counted apart:', 'not-countries title', fontsize=19, fontweight='semibold', color=H.INK, va='top')
    glob = next((r for r in rows if r['kind'] == 'global'), None)
    none = next((r for r in rows if r['kind'] == 'none'), None)
    regs = [r for r in rows if r['kind'] == 'region' and r['n'] > 0]
    grps = [r for r in rows if r['kind'] == 'group not named by country' and r['n'] > 0]
    lines = []
    if none:
        lines.append((f"no place named {none['n']}", [T(none['place'], 'activities')]))
    if glob:
        lines.append((f"global {glob['n']}", [T(glob['place'], 'activities')]))
    if regs:
        lo, hi = min(r['n'] for r in regs), max(r['n'] for r in regs)
        rng = f'{lo} each' if lo == hi else f'{lo} to {hi} each'
        lines.append((f'{len(regs)} regions, {rng}', ['rule|count of region lines'] + ['rule|smallest and largest region line'] * len(H.nums(rng))))
    if grps:
        lo, hi = min(r['n'] for r in grps), max(r['n'] for r in grps)
        rng = f'{lo} each' if lo == hi else f'{lo} to {hi} each'
        lines.append((f'{len(grps)} groups not named by country, {rng}',
                      ['rule|count of group lines'] + ['rule|smallest and largest group line'] * len(H.nums(rng))))
    s = ' · '.join(x for x, _ in lines)
    nc = pg.text(LEFT, ot + 0.52, s, 'not-countries lines', [y for _, src in lines for y in src],
                 width=RIGHT - LEFT, fontsize=19, color=H.INK, va='top', linespacing=1.35)
    nc_bottom = ot + 0.52 + pg.height(nc)

    # ---- foot
    ft = nc_bottom + 0.30
    ru_row = next((r for r in places if r['place'] == 'Russia'), None)
    ru_txt = (f"Russia ({ru_row['n']}) is there because audiences in Russia are named, not because USAID worked there. " if ru_row else '')
    ru_src = [T('Russia', 'activities')] if ru_row else []
    lo1, hi1 = brks[0], brks[1] - 1
    words = {(1, 1): 'one', (1, 2): 'one or two', (1, 3): 'one to three'}
    if (lo1, hi1) not in words:
        sys.exit(f'the foot names the lightest shade, but its step is {lo1} to {hi1}: add the words for it')
    foot = (f'What this does not show. {H.SEL} Counts are {H.OWNER_UNIVERSE}, by the countries named in the quoted passages: '
            "not USAID's presence, programs or spending in a country. An activity naming two countries counts under each; parts of a "
            f"country, such as Crimea and Donbas, count under the country. {ru_txt}The United States line holds activities whose rows "
            "say they concern the United States; it is not the same as the U.S.-audiences test. Paid for: how many of them the "
            "documents show USAID funding or present as USAID's own program. A country in the lightest shade is named by "
            f"{words[(lo1, hi1)]} activities.")
    prog, prog_src = H.umbrella_sentence(V, md)
    foot += ' ' + prog
    kw = dict(fontsize=16, color=H.INK2, va='top', linespacing=1.4)
    f_art = pg.text(LEFT, ft, foot, 'foot', ru_src + prog_src, width=RIGHT - LEFT, **kw)
    st = ft + pg.height(f_art) + 0.16
    src_art = pg.text(LEFT, st, f"Sources: USAID Files, usaid.gov; author's table of quoted passages, {V['sources_short']} (every count "
            'resolves to document, page and quotation). Map: Natural Earth; Crimea drawn with Ukraine, where the table counts it.',
            'sources', V['sources_short_src'], width=RIGHT - LEFT,
            fontsize=14, color=H.INK2, va='top', linespacing=1.35)
    if a.plant_overlap:
        pg.text(LEFT + 0.5, 0.60, 'control: this line is put on top of the title', 'control', fontsize=24, color=H.INK, va='top')

    end = st + pg.height(src_art)
    # the canvas grows at the bottom when the foot needs room (owner ruling of 2026-12-07: shrink no type); nothing above moves
    if end + 0.30 > Hh + 1e-6 and not a.height:
        pg.plt.close(fig)
        return main(sys.argv[1:] + ['--height', f'{end + 0.30:.2f}'])
    man = pg.save(a.out, CUT, a.final, a.table, extra_inputs=[md_path, os.path.join(H.HERE, 'inputs', 'shape_names.tsv')], claim=None)
    print(f'{CUT}: steps {brks}; ranked {len(top)}; places {len(places)}; layout: map {MAP_T:.2f}-{MAP_T + MAP_H:.2f} in, '
          f'list to {list_bottom:.2f}, foot {ft:.2f}, sources end about {st + 0.7:.2f} of {Hh} in')
    return man


if __name__ == '__main__':
    main()
