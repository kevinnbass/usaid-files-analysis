import json, sys, collections
from pathlib import Path
from playwright.sync_api import sync_playwright
src = Path(sys.argv[1])
tot = collections.Counter()
with sync_playwright() as pw:
    b = pw.chromium.launch(channel='chrome', args=['--no-sandbox', '--disable-gpu', '--disable-dev-shm-usage'])
    print('browser', b.version)
    for i in range(1, 11):
        pg = b.new_page(viewport={'width': 430, 'height': 900}, device_scale_factor=3)
        pg.goto((src / f'card-{i}.html').resolve().as_uri(), wait_until='networkidle')
        pg.evaluate('document.fonts.ready')
        cdp = pg.context.new_cdp_session(pg)
        cdp.send('DOM.enable'); cdp.send('CSS.enable')
        root = cdp.send('DOM.getDocument', {'depth': -1, 'pierce': True})['root']
        ids = []
        def walk(n):
            if n.get('nodeType') == 1:
                ids.append(n['nodeId'])
            for c in n.get('children', []) or []:
                walk(c)
        walk(root)
        per = collections.Counter()
        for nid in ids:
            try:
                fs = cdp.send('CSS.getPlatformFontsForNode', {'nodeId': nid})['fonts']
            except Exception:
                continue
            for f in fs:
                per[(f['familyName'], f.get('postScriptName', ''), f['isCustomFont'])] += f['glyphCount']
        tot.update(per)
        print(f'card-{i}', sorted(per.items()))
        pg.close()
    b.close()
print('ALL', sorted(tot.items()))
