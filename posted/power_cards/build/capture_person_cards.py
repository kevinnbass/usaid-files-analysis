"""capture_person_cards.py: the browser capture of the card set (the usaid project's scripts/capture_person_cards.py, sha256
b82b1edaebe7c7b81ee923f8f02a509904b937542a4c59674cccae00b7525ef5, repackaged for posted/power_cards/build/). build_person_cards.py
runs it with its own Python and --png:
  python3 -I -B capture_person_cards.py <jobs.json> [auto|chromium|chrome]
jobs.json: a list of {"html", "png", "width" (css px), "height" (css px or null = measure the page), "scale"}.
One browser for every page. auto (default, as in the project): Playwright's own Chromium is tried first; where it is absent, Google
Chrome is launched through Playwright (channel "chrome"). chromium: Playwright's own Chromium only. chrome: Google Chrome only. Chrome
gets the flags the project's fallback gave it: --no-sandbox --disable-gpu --disable-dev-shm-usage (TMPDIR must be writable and short;
build_person_cards.py sets it to a fresh temporary folder). A page wider than its width stops the run. Prints one JSON line: the PNGs
with their pixel sizes, the browser used and its version.
Changes from the project's script: the browser can be chosen; Google Chrome is found through Playwright's channel "chrome" instead of
a list of fixed program paths (/usr/bin/google-chrome, /usr/bin/chromium, /usr/bin/chromium-browser); the browser's version is
reported. The page loading, measuring and screenshot steps are the project's, unchanged. Reads and writes only the paths in jobs.json.
"""
import json
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

CHROME_ARGS = ['--no-sandbox', '--disable-gpu', '--disable-dev-shm-usage']


def launch(pw, mode):
    if mode in ('auto', 'chromium'):
        try:
            return pw.chromium.launch(), 'playwright-chromium'
        except Exception:
            if mode == 'chromium':
                raise
    return pw.chromium.launch(channel='chrome', args=CHROME_ARGS), 'google-chrome'


def main(argv):
    jobs = json.loads(Path(argv[0]).read_text(encoding='utf-8'))
    mode = argv[1] if len(argv) > 1 else 'auto'
    if mode not in ('auto', 'chromium', 'chrome'):
        raise SystemExit(f'browser {mode!r}: auto, chromium or chrome')
    out = []
    with sync_playwright() as pw:
        browser, name = launch(pw, mode)
        version = browser.version
        for job in jobs:
            width, height, scale = int(job['width']), job.get('height'), float(job.get('scale', 3))
            page = browser.new_page(viewport={'width': width, 'height': int(height or 900)}, device_scale_factor=scale)
            page.goto(Path(job['html']).resolve().as_uri(), wait_until='networkidle')
            page.evaluate('document.fonts.ready')
            m = page.evaluate('({w: document.documentElement.scrollWidth, h: document.documentElement.scrollHeight,'
                              ' bh: Math.ceil(document.body.getBoundingClientRect().height)})')
            if m['w'] > width:
                raise RuntimeError(f"{job['html']}: sideways overflow {m} width={width}")
            if height:
                if m['h'] > int(height):
                    raise RuntimeError(f"{job['html']}: content {m} taller than fixed height {height}")
                final_h = int(height)
            else:
                final_h = int(m['bh'])
            page.set_viewport_size({'width': width, 'height': final_h})
            page.screenshot(path=job['png'], clip={'x': 0, 'y': 0, 'width': width, 'height': final_h})
            page.close()
            out.append({'png': job['png'], 'css_w': width, 'css_h': final_h, 'px_w': round(width * scale), 'px_h': round(final_h * scale),
                        'browser': name, 'browser_version': version})
        browser.close()
    print(json.dumps(out))
    return 0


if __name__ == '__main__':
    raise SystemExit(main(sys.argv[1:]))
