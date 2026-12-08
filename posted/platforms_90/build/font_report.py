# scratch: which fonts Chrome used for every text node of each built page (DevTools CSS.getPlatformFontsForNode)
import sys, os, json, tempfile, collections
from playwright.sync_api import sync_playwright
pages = {'platforms_90_1': ('p90_draw2/platforms_90_1.html', 1300, 2), 'platforms_90_2': ('p90_draw2/platforms_90_2.html', 1300, 2),
         'places_68': ('pl_draw2/places_68.html', 2600, 1), 'quote_card_facebook': ('qc_draw/quote_card_facebook.html', 1500, 2)}
home = tempfile.mkdtemp()
out = {}
with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome', env=dict(os.environ, HOME=home, TMPDIR=home))
    print('browser', b.version)
    for name, (f, w, s) in pages.items():
        pg = b.new_page(viewport={'width': w, 'height': 1000}, device_scale_factor=s)
        pg.goto('file://' + os.path.abspath(f)); pg.wait_for_timeout(500)
        cdp = pg.context.new_cdp_session(pg)
        cdp.send('DOM.enable'); cdp.send('CSS.enable')
        root = cdp.send('DOM.getDocument', {'depth': -1, 'pierce': True})['root']
        used = collections.Counter()
        def walk(n):
            if n.get('nodeType') == 1:
                try:
                    r = cdp.send('CSS.getPlatformFontsForNode', {'nodeId': n['nodeId']})
                    for x in r['fonts']:
                        used[(x['familyName'], x.get('postScriptName', ''), x['isCustomFont'])] += x['glyphCount']
                except Exception as e:
                    pass
            for c in n.get('children', []) or []:
                walk(c)
        walk(root)
        out[name] = [[k[0], k[1], k[2], v] for k, v in sorted(used.items())]
        print(name, out[name])
        pg.close()
    b.close()
json.dump(out, open('fonts/used_fonts.json', 'w'), indent=1)
