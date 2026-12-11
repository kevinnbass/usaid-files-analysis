"""power_style.py: the fonts and CSS of posted/power_cards/build/build_person_cards.py, copied unchanged (lines of FONTS and CSS)."""
FONTS = ("@font-face{font-family:'Inter';font-weight:400;src:url('file:///usr/share/fonts/opentype/inter/Inter-Regular.otf');}"
         "@font-face{font-family:'Inter';font-weight:500;src:url('file:///usr/share/fonts/opentype/inter/Inter-Medium.otf');}"
         "@font-face{font-family:'Inter';font-weight:600;src:url('file:///usr/share/fonts/opentype/inter/Inter-SemiBold.otf');}"
         "@font-face{font-family:'Inter';font-weight:700;src:url('file:///usr/share/fonts/opentype/inter/Inter-Bold.otf');}"
         "@font-face{font-family:'Noto Serif';font-weight:400;src:url('file:///usr/share/fonts/truetype/noto/NotoSerif-Regular.ttf');}"
         "@font-face{font-family:'Noto Serif';font-weight:700;src:url('file:///usr/share/fonts/truetype/noto/NotoSerif-Bold.ttf');}")
CSS = FONTS + '''
*{box-sizing:border-box;margin:0;padding:0}
html,body{width:430px;background:#FAF9F5;color:#141413;font-family:'Inter',system-ui,sans-serif;font-variant-numeric:tabular-nums;-webkit-font-smoothing:antialiased;text-rendering:geometricPrecision}
body{padding:17px 20px 15px;display:flex;flex-direction:column}
body.card{min-height:538px}
body.lead{min-height:538px}
body.lead .foot{margin-top:auto}
svg{display:block}
b{font-weight:700}
.mast{display:flex;justify-content:space-between;align-items:baseline;font-size:8.8px;letter-spacing:1.5px;font-weight:700;color:#77736A;text-transform:uppercase;padding-bottom:9px;border-bottom:1px solid #E1DCD0}
.mast .pg{letter-spacing:0.6px;color:#4A4843;white-space:nowrap;margin-left:10px}
.mast.sample span:first-child{color:#B3261E}
.who{margin-top:15px}
.name{font-family:'Noto Serif',Georgia,serif;font-weight:700;font-size:28px;letter-spacing:-0.5px;line-height:1.1}
.role{font-size:11.5px;color:#4A4843;margin-top:6px;line-height:1.35;font-weight:500}
.hero{margin-top:22px;padding-left:13px;border-left:3px solid #C96442}
.hero .n{font-family:'Noto Serif',Georgia,serif;font-weight:700;font-size:66px;letter-spacing:-2px;line-height:0.98}
.hero .l{font-size:15.5px;font-weight:600;margin-top:8px;line-height:1.28}
.hero .s{font-size:11px;color:#4A4843;margin-top:6px;line-height:1.4}
.pts{list-style:none;margin-top:18px;border-top:1px solid #E1DCD0;padding-top:4px}
.pts li{position:relative;padding:9px 0 9px 15px;font-size:12.8px;line-height:1.42;color:#141413;border-bottom:1px solid #EEEBE2}
.pts li:last-child{border-bottom:0}
.pts li:before{content:"";position:absolute;left:0;top:15px;width:5.5px;height:5.5px;background:#C96442;border-radius:1px}
.foot{margin-top:12px;padding-top:9px;border-top:1px solid #E1DCD0;font-size:9.4px;line-height:1.45;color:#77736A}
.foot b{color:#4A4843;font-weight:600}
.foot .smp{color:#B3261E;font-weight:700}
.ph{margin-top:12px}
.ph .k{font-size:9.2px;letter-spacing:1.2px;text-transform:uppercase;font-weight:700;color:#9A3E20}
.ph h2{font-family:'Noto Serif',Georgia,serif;font-weight:700;font-size:20.5px;line-height:1.18;letter-spacing:-0.3px;margin-top:5px}
.box{background:#FFFFFF;border:1px solid #E1DCD0;border-radius:9px;padding:12px 13px 10px;margin-top:11px}
.box.chart{padding:9px 0 8px}
.sec{font-size:9.2px;letter-spacing:1.1px;text-transform:uppercase;font-weight:700;color:#77736A;margin-bottom:7px}
.note{font-size:10.4px;line-height:1.45;color:#4A4843;margin-top:8px}
.note.in{padding:0 13px}
.lim{font-size:10.8px;line-height:1.48;color:#4A4843}
.lim b{color:#141413}
.lgd{display:flex;flex-wrap:wrap;gap:4px 12px;padding:8px 13px 0;margin-top:6px;border-top:1px solid #EEEBE2;font-size:9.6px;color:#4A4843;line-height:1.3}
.lgd span.i{display:inline-flex;align-items:center;gap:4px;white-space:nowrap}
.lgd svg{display:inline-block}
.feed{list-style:none;position:relative;margin-left:2px}
.feed li{position:relative;padding:0 0 8px 0;display:grid;grid-template-columns:78px 1fr;gap:0 7px;align-items:baseline;border-bottom:1px solid #F1EEE6;margin-bottom:7px}
.feed li:last-child{border-bottom:0;margin-bottom:0;padding-bottom:0}
.feed .d{font-size:9.8px;font-weight:700;color:#4A4843;line-height:1.35}
.feed .x{font-size:11px;line-height:1.38}
.feed .src{display:block;font-size:9.3px;color:#77736A;line-height:1.3;margin-top:2px}
.yr{font-size:9px;letter-spacing:1.1px;font-weight:700;color:#9A3E20;margin:14px 0 6px;padding-top:8px;border-top:1.5px solid #E1DCD0}
.yr:first-child{margin-top:0;padding-top:0;border-top:0}
.tg{display:inline-block;font-size:7.2px;letter-spacing:0.6px;font-weight:700;padding:1.2px 4px;border-radius:3px;margin-right:5px;vertical-align:1.2px;text-transform:uppercase;background:#F8ECE6;color:#9A3E20;border:1px solid #F8ECE6}
.tg.hollow{background:#FFFFFF;color:#3B4A5E;border:1px dashed #3B4A5E}
.qblk{border-radius:8px;padding:10px 12px 10px;margin-top:10px}
.qblk.her{background:#FFFFFF;border:1px solid #E1DCD0;border-left:4px solid #C96442}
.qblk.of{background:#FFFFFF;border:1px solid #E1DCD0;border-left:4px solid #77736A}
.qblk.prep{border:1.5px dashed #3B4A5E;background:repeating-linear-gradient(135deg,#F3F1EC 0 5px,#FFFFFF 5px 10px)}
.qlab{display:inline-block;font-size:8px;letter-spacing:0.8px;font-weight:700;text-transform:uppercase;padding:2px 6px;border-radius:3px}
.qblk.her .qlab{background:#C96442;color:#FFFFFF}
.qblk.of .qlab{background:#EEEBE2;color:#4A4843}
.qblk.prep .qlab{background:#FFFFFF;color:#3B4A5E;border:1px solid #3B4A5E}
.qn{font-size:9.6px;color:#4A4843;margin-top:4px;line-height:1.35}
.qt{font-family:'Noto Serif',Georgia,serif;font-size:13.6px;line-height:1.45;margin-top:7px;color:#141413}
.qblk.prep .qt{color:#3B3A36}
.qs{font-size:9.8px;color:#4A4843;margin-top:6px;line-height:1.4}
.qs b{font-weight:600}
table{width:100%;border-collapse:collapse;table-layout:fixed}
th{font-size:8.4px;letter-spacing:0.8px;text-transform:uppercase;color:#77736A;font-weight:700;text-align:right;padding:0 0 5px 6px;vertical-align:bottom;line-height:1.25}
th:first-child{text-align:left;padding-left:0}
th.n{width:56px}
td{font-size:12px;padding:7px 0 7px 6px;border-top:1px solid #EEEBE2;vertical-align:top;text-align:right;font-weight:700}
td:first-child{text-align:left;padding-left:0;font-weight:600}
td .ln{display:block;color:#4A4843;font-size:10.2px;font-weight:400;margin-top:3px;line-height:1.35}
td .ln [data-el]{white-space:nowrap}
.tl{padding:7px 0 8px;border-top:1px solid #EEEBE2}
.tl:first-of-type{border-top:0;padding-top:0}
.tl .tn{display:flex;justify-content:space-between;gap:8px;font-size:11.8px;font-weight:600;line-height:1.3}
.tl .tn .v{font-weight:700;white-space:nowrap}
.tl .bar{display:flex;height:8px;border-radius:2px;overflow:hidden;background:#EEEBE2;margin:5px 0 4px}
.tl .bar i{display:block;height:100%}
.tl .bar i.done{background:#C96442}
.tl .bar i.hollow{background:repeating-linear-gradient(135deg,#3B4A5E 0 2px,#FFFFFF 2px 5px)}
.tl .br{font-size:10px;color:#4A4843}
.doc{font-size:9.6px;line-height:1.34;color:#141413;padding:3px 0;border-top:1px solid #F1EEE6}
.doc:first-of-type{border-top:0}
.sp{flex:1 1 auto}
'''
