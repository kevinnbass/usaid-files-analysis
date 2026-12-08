"""List card for the USAID Files walk-through on platforms (2026-12-07), the form of the usaid owner's ruling 4a:
one activity per row: country and a short description faithful to the catalogue label, the grade word exactly as the
figure's legend (Paid for / Done / Proposed / Discussed), a short exact quotation with the document's title and page,
and in red one number with its noun (only if it stands inside that row's quotation) or one word of the quotation.

Adapted from drafts/20261207_cotton_card/cardlib.py (copy kept as tools/pattern_cardlib_cotton.py): the same paper,
ink and red, Inter, 1500 x 1500 CSS px rendered at scale 2 (3000 x 3000) by Playwright's headless Chromium, and the
same in-page overflow mark. Changes: the left block carries country, description and the grade word; the middle
carries the quotation and its citation; the headline is one paragraph (the claim), its closing parenthesis muted.
All checks live in the folder's check.py, which build.py runs before rendering.

Repackaged for the analysis repository from the drawing lane's tools/cardlib.py (the copy its supervisor used to draw the posted
card): the page (HTML and CSS) is the lane's, byte for byte; what changed: render() takes the browser (Playwright's own Chromium, as
the lane used, or the installed Google Chrome) and uses a fresh temporary folder as the browser's home; build_one() writes
quote_card_facebook.html and .png (the lane wrote card.html, card.png and 1200- and 560-wide copies, left out here) and never
overwrites. The checks of the lane's check.py are in ../check_figure.py.
"""
import hashlib
import html as H
import os
import re
import sys
import tempfile
from pathlib import Path
INK, MUTED, RULE, RED, TINT, PAPER = "#1b211e", "#5a625e", "#d8d2c4", "#c8321f", "#f8e1d8", "#f7f4ee"
GRADES = ("Paid for", "Done", "Proposed", "Discussed")


def esc(s):
    return H.escape(s, quote=False)


def nobreak(e):
    return re.sub(r"\b(\w+(?:-\w+)+)\b", r'<span class="nw">\1</span>', e)


def headline_html(text):
    t = re.sub(r"\s+", " ", text).strip()
    m = re.search(r"\s(\([^()]*\))$", t)
    if m:
        return f'<span class="h1a">{nobreak(esc(t[:m.start()]))}</span> <span class="h1t">{esc(m.group(1))}</span>'
    return f'<span class="h1a">{nobreak(esc(t))}</span>'


def page(spec):
    rows = []
    for r in spec["rows"]:
        assert r["grade"] in GRADES, r["grade"]
        rows.append(f"""<section class="row"><div class="move" data-copy><div class="lab">{esc(r['place'])}</div>
<div class="q">{esc(r['desc'])}</div><div class="gr"><span class="pill">{esc(r['grade'])}</span></div></div>
<svg class="arrow" viewBox="0 0 84 44"><path d="M3 22 H64" stroke="{INK}" stroke-width="8" stroke-linecap="round" fill="none"/><path d="M48 5 L74 22 L48 39" stroke="{INK}" stroke-width="8" stroke-linecap="round" stroke-linejoin="round" fill="none"/></svg>
<div class="bill" data-copy><div class="bq">"{nobreak(esc(r['words']))}"</div><div class="cite">{esc(r['cite'])}</div></div>
<div class="red" data-copy><div class="big" style="font-size:{r.get('bigpx', spec.get('bigpx', 80))}px">{r['big']}</div></div></section>""")
    c = spec["cols"]
    return f"""<!doctype html><html><head><meta charset="utf-8"><style>
*{{box-sizing:border-box;margin:0;padding:0}}
html,body{{width:1500px;height:1500px;background:{PAPER};color:{INK};font-family:Inter,sans-serif}}
.wrap{{width:1500px;height:1500px;padding:48px 56px 26px;display:flex;flex-direction:column}}
h1{{font-size:{spec.get('hsize', 52)}px;line-height:1.12;font-weight:800;letter-spacing:-1.2px}}
h1 .h1t{{color:{MUTED};font-weight:700;font-size:0.72em;letter-spacing:-0.4px}}
.head{{display:grid;grid-template-columns:{c};margin-top:26px;font-size:22px;font-weight:800;letter-spacing:2.2px;align-items:end}}
.head div{{padding-bottom:10px;border-bottom:5px solid {INK}}}
.head .r{{text-align:right;color:#fff;background:{RED};border-bottom-color:{RED};padding:10px 20px 10px 0}}
.rows{{flex:1;display:flex;flex-direction:column;position:relative}}
.rows::before{{content:"";position:absolute;right:0;top:0;bottom:0;width:{spec['redw']}px;background:{TINT}}}
.row{{display:grid;grid-template-columns:{c};align-items:center;border-bottom:2px solid {RULE};flex:1 1 0;position:relative;min-height:0}}
.move{{background:{INK};color:#fff;padding:14px 20px;margin:10px 0;border-radius:5px;align-self:{spec.get('movealign', 'stretch')};display:flex;flex-direction:column;justify-content:center;overflow:hidden}}
.lab{{font-size:{spec.get('labsize', 23)}px;font-weight:800;letter-spacing:1.8px;color:#f3b6a6}}
.q{{font-size:{spec.get('qsize', 28)}px;font-weight:700;line-height:1.16;margin-top:6px}}
.gr{{margin-top:10px}}
.pill{{display:inline-block;font-size:{spec.get('pillsize', 24)}px;font-weight:800;background:#fff;color:{INK};border-radius:4px;padding:3px 12px}}
.arrow{{width:56px;height:30px;margin-left:8px}}
.bill{{padding:8px 18px 8px 14px;overflow:hidden;align-self:center}}
.bq{{font-size:{spec.get('bsize', 30)}px;font-weight:700;line-height:1.2}}
.cite{{font-size:{spec.get('csize', 21)}px;font-weight:600;color:{MUTED};margin-top:8px;line-height:1.25}}
.nw{{white-space:nowrap}}
.red{{text-align:right;padding:8px 20px 8px 0;overflow:hidden}}
.big{{font-weight:800;letter-spacing:-2px;line-height:1.04;color:{RED}}}
footer{{padding-top:12px;font-size:22px;line-height:1.3;color:{MUTED}}}
</style></head><body><div class="wrap">
<h1 data-copy>{spec['headline_html']}</h1>
<div class="head"><div>{esc(spec['left_head'])}</div><div></div><div>{esc(spec['mid_head'])}</div><div class="r">{esc(spec['right_head'])}</div></div>
<div class="rows">{''.join(rows)}</div>
<footer data-copy><div>{esc(spec['foot'])}</div></footer>
</div></body></html>"""


OVERFLOW_JS = """() => {const bad=[];document.querySelectorAll('.move,.bill,.red,.wrap,.rows,footer').forEach(e=>{
 if(e.scrollHeight>e.clientHeight+2||e.scrollWidth>e.clientWidth+2)bad.push((e.className||e.tagName)+':'+e.textContent.trim().slice(0,25))});
document.querySelectorAll('h1,.big,.q,.bq,.lab,.cite').forEach(e=>{if(e.scrollWidth>e.clientWidth+2)bad.push((e.className||e.tagName)+':w')});
const rb=document.querySelector('.rows').getBoundingClientRect();document.querySelectorAll('.row').forEach(e=>{const b=e.getBoundingClientRect();if(b.bottom>rb.bottom+2)bad.push('row below area')});
const fb=document.querySelector('footer').getBoundingClientRect();if(fb.bottom>1500-8)bad.push('footer below card');
document.body.setAttribute('data-overflow',bad.join('|')||'none');
document.body.setAttribute('data-font',document.fonts.check('800 40px Inter')?'inter':'nofont');}"""


def render(url, out_png, browser="chromium"):
    PW_HOME = tempfile.mkdtemp(prefix="pw-home-")
    from playwright.sync_api import sync_playwright
    with sync_playwright() as pw:
        br = pw.chromium.launch(env=dict(os.environ, HOME=str(PW_HOME), TMPDIR=str(PW_HOME)),
                                **({"channel": "chrome"} if browser == "chrome" else {}))
        global BROWSER_VERSION
        BROWSER_VERSION = br.version
        pg = br.new_page(viewport={"width": 1500, "height": 1500}, device_scale_factor=2)
        pg.goto(url)
        pg.evaluate("document.fonts.ready")
        pg.wait_for_timeout(300)
        pg.evaluate(OVERFLOW_JS)
        ov = pg.get_attribute("body", "data-overflow")
        ft = pg.get_attribute("body", "data-font")
        pg.screenshot(path=str(out_png), clip={"x": 0, "y": 0, "width": 1500, "height": 1500})
        br.close()
    return ov, ft


BROWSER_VERSION = ""
NAME = "quote_card_facebook"


def build_one(outdir, spec, browser="chromium"):
    outdir = Path(os.path.abspath(outdir))
    outdir.mkdir(parents=True, exist_ok=True)
    for f in (NAME + ".html", NAME + ".png"):
        if (outdir / f).exists():
            sys.exit(f"STOP: {outdir / f} exists; nothing is overwritten (give a new --out)")
    doc = page(spec)
    (outdir / (NAME + ".html")).write_text(doc, encoding="utf-8")
    out = outdir / (NAME + ".png")
    ov, ft = render((outdir / (NAME + ".html")).as_uri(), out, browser)
    if ov != "none":
        raise SystemExit(f"{outdir.name}: layout FAILED: overflowing boxes: {ov}")
    if ft != "inter":
        raise SystemExit(f"{outdir.name}: font FAILED: Inter not available")
    from PIL import Image
    with Image.open(out) as im:
        if im.size != (3000, 3000):
            raise SystemExit(f"{outdir.name}: unexpected size {im.size}")
    print(f"render ok: {NAME}.png 3000 x 3000; no overflow; Inter; browser {BROWSER_VERSION}; "
          f"sha256 {hashlib.sha256(out.read_bytes()).hexdigest()}; written to {outdir}")
