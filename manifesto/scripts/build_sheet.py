"""Builds manifesto.html: an A3 portrait concept-manifesto sheet composed only from
the project's own D5 views (assets/). Everything is absolutely positioned in mm so
the layout can be edited by changing numbers in this file or the HTML directly."""
import math

TC = '#B9573A'      # terracotta
TC2 = '#D98B6A'     # light terracotta
SAND = '#D8C6AC'
BROWN = '#6E5240'
CH = '#2A2826'      # charcoal
LINE = '#9C968E'
BG = '#F3EEE6'

# ---------------------------------------------------------------- axonometric helpers
C30, S30 = math.cos(math.radians(30)), 0.5


def P(x, y, z, k, ox, oy):
    return (ox + (x - y) * C30 * k, oy + (x + y) * S30 * k - z * k)


def poly(pts, fill, stroke=CH, sw=0.18, op=1, dash=None):
    d = ' '.join(f'{a:.2f},{b:.2f}' for a, b in pts)
    da = f' stroke-dasharray="{dash}"' if dash else ''
    return f'<polygon points="{d}" fill="{fill}" fill-opacity="{op}" stroke="{stroke}" stroke-width="{sw}"{da} stroke-linejoin="round"/>'


def box(x, y, w, d, h, k, ox, oy, mode='ghost'):
    pp = lambda a, b, c: P(a, b, c, k, ox, oy)
    top = [pp(x, y, h), pp(x + w, y, h), pp(x + w, y + d, h), pp(x, y + d, h)]
    left = [pp(x, y + d, 0), pp(x + w, y + d, 0), pp(x + w, y + d, h), pp(x, y + d, h)]
    right = [pp(x + w, y, 0), pp(x + w, y + d, 0), pp(x + w, y + d, h), pp(x + w, y, h)]
    if mode == 'solid':
        cols = ('#D07A58', TC, '#8F3F27')
        return poly(left, cols[1]) + poly(right, cols[2]) + poly(top, cols[0])
    if mode == 'sand':
        return poly(left, '#CDB89B') + poly(right, '#B9A283') + poly(top, '#E6D8C3')
    return poly(left, BG, LINE, .16) + poly(right, '#E7E0D5', LINE, .16) + poly(top, '#FBF8F3', LINE, .16)


def ground(x, y, w, d, k, ox, oy, fill, op=1, stroke=None, dash=None, z=0):
    pp = lambda a, b: P(a, b, z, k, ox, oy)
    return poly([pp(x, y), pp(x + w, y), pp(x + w, y + d), pp(x, y + d)], fill,
                stroke or 'none', .18, op, dash)


def tree(x, y, k, ox, oy, r=1.1, h=1.6):
    bx, by = P(x, y, 0, k, ox, oy)
    tx, ty = P(x, y, h, k, ox, oy)
    return (f'<line x1="{bx:.2f}" y1="{by:.2f}" x2="{tx:.2f}" y2="{ty:.2f}" stroke="{CH}" stroke-width=".25"/>'
            f'<circle cx="{tx:.2f}" cy="{ty:.2f}" r="{r * k:.2f}" fill="#8E9A78" fill-opacity=".55" stroke="{CH}" stroke-width=".18"/>')


def person(x, y, k, ox, oy, col=CH):
    bx, by = P(x, y, 0, k, ox, oy)
    h = 0.95 * k
    return (f'<line x1="{bx:.2f}" y1="{by:.2f}" x2="{bx:.2f}" y2="{by - h:.2f}" stroke="{col}" stroke-width=".35" stroke-linecap="round"/>'
            f'<circle cx="{bx:.2f}" cy="{by - h - .35:.2f}" r=".32" fill="{col}"/>')


BLOCKS = [(0, 0), (5, 0), (0, 5), (5, 5)]   # 2 x 2 houses around a courtyard (as in the cluster plan)
K, OX, OY = 2.55, 22, 6.5


def axo(level):
    s = []
    # street ring
    if level == 4:
        s.append(ground(-2.2, -2.2, 12.4, 12.4, K, OX, OY, TC, .85))
        s.append(ground(-0.6, -0.6, 9.2, 9.2, K, OX, OY, BG))
    else:
        s.append(ground(-2.2, -2.2, 12.4, 12.4, K, OX, OY, 'none', 1, LINE, '.6 .5'))
    # courtyard cross
    cfill, cop = ('#E9DFD1', 1)
    if level == 3:
        cfill, cop = TC, .9
    s.append(ground(3, -0.6, 2, 9.2, K, OX, OY, cfill, cop))
    s.append(ground(-0.6, 3, 9.2, 2, K, OX, OY, cfill, cop))
    # thresholds: entrance platform + door on each visible courtyard-facing wall
    THR = {(0, 0): [('x', 3, 1.0), ('y', 3, 1.0)], (5, 0): [('y', 3, 6.0)], (0, 5): [('x', 3, 6.0)]}
    pp = lambda a, b, c: P(a, b, c, K, OX, OY)
    for bx, by in sorted(BLOCKS, key=lambda b: b[0] + b[1]):
        mode = 'solid' if (level == 1 and (bx, by) == (5, 5)) else 'ghost'
        if level == 3 and (bx, by) == (5, 5):   # courtyard life sits behind the front house
            s.append(tree(4, 4, K, OX, OY, h=3.6))
            s.append(person(3.6, 2.2, K, OX, OY)); s.append(person(2.2, 3.6, K, OX, OY))
        s.append(box(bx, by, 3, 3, 2.6, K, OX, OY, mode))
        if level == 2:
            for ax, c, t in THR.get((bx, by), []):
                if ax == 'x':
                    s.append(box(c, t, .75, 1.0, .22, K, OX, OY, 'solid'))
                    s.append(poly([pp(c, t + .3, .22), pp(c, t + .7, .22), pp(c, t + .7, 1.45), pp(c, t + .3, 1.45)], CH, CH, .1))
                else:
                    s.append(box(t, c, 1.0, .75, .22, K, OX, OY, 'solid'))
                    s.append(poly([pp(t + .3, c, .22), pp(t + .7, c, .22), pp(t + .7, c, 1.45), pp(t + .3, c, 1.45)], CH, CH, .1))
    if level == 2:
        s.append(person(4.1, 1.6, K, OX, OY)); s.append(person(1.5, 4.2, K, OX, OY))
    if level == 4:
        s.append(person(9.3, 4.2, K, OX, OY)); s.append(person(4.2, 9.3, K, OX, OY)); s.append(person(9.3, 8.6, K, OX, OY))
    if level == 1:
        s.append(person(6.6, 6.4, K, OX, OY, BG))
    return f'<svg viewBox="0 0 44 31" class="axo">{"".join(s)}</svg>'


# ---------------------------------------------------------------- principle pictograms (24x24, white on terracotta)
ST = 'fill="none" stroke="#fff" stroke-width="1.3" stroke-linecap="round" stroke-linejoin="round"'
ICONS = {
    1: f'<g {ST}><circle cx="12" cy="12" r="2.2"/><circle cx="5" cy="6" r="1.6"/><circle cx="19" cy="6" r="1.6"/><circle cx="5" cy="18" r="1.6"/><circle cx="19" cy="18" r="1.6"/><path d="M6.3 7.2 10.3 10.6M17.7 7.2 13.7 10.6M6.3 16.8 10.3 13.4M17.7 16.8 13.7 13.4"/></g>',
    2: f'<g {ST}><rect x="4" y="4" width="16" height="16"/><path d="M4 12 12 4 20 12 12 20Z"/><path d="M8 8 16 16M16 8 8 16" stroke-width=".8"/></g>',
    3: f'<g {ST}><rect x="4" y="13" width="7" height="7"/><rect x="11" y="13" width="7" height="7"/><rect x="4" y="6" width="7" height="7"/><rect x="11" y="6" width="7" height="7" stroke-dasharray="1.6 1.3"/><path d="M20.5 3.5v5M18 6h5" stroke-width="1.1"/></g>',
    4: f'<g {ST}><path d="M3 20h18M5 20V9l7-5 7 5v11"/><path d="M9 20v-6h6v6"/><path d="M5 9h14" stroke-width=".9"/><path d="M8.5 12h7" stroke-width=".9"/></g>',
    5: f'<g {ST}><circle cx="12" cy="9" r="5"/><path d="M12 14v6"/><path d="M3 20h18"/><path d="M3.5 16h4M16.5 16h4" stroke-width="1.6"/></g>',
    6: f'<g {ST}><rect x="2.5" y="4" width="19" height="16"/><rect x="7" y="7.5" width="10" height="9"/><rect x="10" y="10" width="4" height="4"/><path d="M2.5 4 10 10M21.5 4 14 10M2.5 20 10 14M21.5 20 14 14" stroke-width=".7"/></g>',
}


def icon(n):
    return f'<svg viewBox="0 0 24 24" class="ico">{ICONS[n]}</svg>'


# ---------------------------------------------------------------- content
LEVELS = [
    (1, 'PRIVATE', 'Individual homes, family life and personal privacy.'),
    (2, 'SEMI-PRIVATE', 'House entrances, thresholds and controlled neighbour interaction.'),
    (3, 'SEMI-PUBLIC', 'Shared courtyards, seating, gathering and community activities.'),
    (4, 'PUBLIC', 'Pedestrian streets, market and wider neighbourhood interaction.'),
]

PRINCIPLES = [
    (1, 'SOCIAL CONNECTION', 'Benches face each other; the plaza invites neighbours to stay.', 'p1', '50% 50%'),
    (2, 'PRIVACY &amp; INDIVIDUALITY', 'Jaali screens and recessed openings filter every gaze.', 'p2', '50% 50%'),
    (3, 'INCREMENTAL GROWTH', 'Open roofs and stair cores leave room for the next storey.', 'p3', '50% 50%'),
    (4, 'PRODUCTIVE LIVING', 'The roof terrace hosts work, drying, rest and sleep.', 'p4', '50% 50%'),
    (5, 'COMMUNITY &amp; NATURE', 'Trees, lawns and play spaces at the heart of the cluster.', 'p5', '50% 50%'),
    (6, 'SPATIAL CONTINUITY', 'Street, courtyard, threshold, home: one unbroken sequence.', 'p6', '50% 50%'),
]

# zone markers on the site plan (percent of the cropped top view)
SITE_MARKS = [(1, 16, 24), (2, 54, 37.5), (3, 41, 41), (4, 93, 56)]


def build():
    lv = ''
    for i, (n, name, txt) in enumerate(LEVELS):
        x = 100 + i * 46.4
        lv += f'''
  <div class="lvl" style="left:{x}mm">
    {axo(n)}
    <div class="lvl-bar l{n}"></div>
    <div class="lvl-name"><span class="num">{n}</span>{name}</div>
    <div class="lvl-txt">{txt}</div>
  </div>'''
    pr = ''
    for i, (n, name, cap, img, pos) in enumerate(PRINCIPLES):
        x = 14 + i * 45.4
        pr += f'''
  <div class="pr" style="left:{x}mm">
    <div class="pr-img"><img src="assets/{img}.jpg" style="object-position:{pos}"></div>
    <div class="pr-ico">{icon(n)}</div>
    <div class="pr-name"><span>0{n}</span>{name}</div>
    <div class="pr-cap">{cap}</div>
  </div>'''
    marks = ''.join(f'<div class="mk" style="left:{x}%;top:{y}%">{n}</div>' for n, x, y in SITE_MARKS)

    html = f'''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<title>Concept Manifesto — Connection Without Losing Privacy</title>
<style>
@page {{ size: 297mm 420mm; margin: 0 }}
* {{ box-sizing: border-box; margin: 0; padding: 0 }}
html, body {{ width: 297mm; height: 420mm; background: {BG} }}
body {{ font-family: 'Inter', 'Helvetica Neue', Arial, sans-serif; color: {CH}; position: relative; overflow: hidden;
        -webkit-print-color-adjust: exact; print-color-adjust: exact }}
.abs {{ position: absolute }}
.grain {{ position:absolute; inset:0; opacity:.33; mix-blend-mode:multiply; pointer-events:none }}
.ln {{ position:absolute; background:{LINE} }}
.h {{ height:.12mm }} .v {{ width:.12mm }}
/* header */
.kicker {{ font-weight:700; font-size:8.5pt; letter-spacing:.32em }}
.meta {{ font-size:6.5pt; letter-spacing:.22em; color:#6d6862; text-transform:uppercase }}
.t1, .t3 {{ font-family:'Inter Display','Inter',sans-serif; font-weight:800; letter-spacing:-.025em; line-height:.86 }}
.t1 {{ font-size:84pt }}
.t3 {{ font-size:84pt; color:{TC} }}
.t2 {{ font-family:'Inter Display','Inter',sans-serif; font-weight:300; font-size:25pt; letter-spacing:.06em; line-height:1.02; color:{BROWN} }}
.stmt {{ font-size:10.5pt; line-height:1.5; font-weight:400; color:{CH} }}
.stmt b {{ font-weight:600 }}
/* collage */
.ph {{ position:absolute; overflow:hidden; background:#ddd }}
.ph img {{ width:100%; height:100%; object-fit:cover; display:block }}
.bw img {{ filter: grayscale(1) sepia(.16) contrast(1.1) brightness(1.04) }}
.warm img {{ filter: saturate(.72) sepia(.12) contrast(1.05) }}
.tcb {{ position:absolute; background:{TC} }}
.tcb.mul {{ mix-blend-mode:multiply; opacity:.92 }}
.sk {{ position:absolute; pointer-events:none }}
.sk img {{ width:100%; height:100%; object-fit:cover; display:block }}
.lab {{ position:absolute; font-size:6pt; letter-spacing:.16em; font-weight:600; text-transform:uppercase; white-space:nowrap }}
.lab i {{ font-style:normal; font-weight:400; color:#6d6862; letter-spacing:.08em; text-transform:none; font-size:6.3pt; display:block; margin-top:.6mm }}
.dot {{ position:absolute; width:1.6mm; height:1.6mm; border-radius:50%; background:{TC}; transform:translate(-50%,-50%) }}
/* section heads */
.sh {{ position:absolute; display:flex; align-items:baseline; gap:3mm }}
.sh .n {{ font-size:7pt; font-weight:700; color:{TC}; letter-spacing:.1em }}
.sh .t {{ font-size:9pt; font-weight:700; letter-spacing:.3em }}
.sh .s {{ font-size:6.6pt; color:#6d6862; letter-spacing:.06em }}
/* hierarchy */
.site {{ position:absolute; overflow:hidden }}
.site img {{ width:100%; height:100%; display:block; filter: saturate(.55) sepia(.12) contrast(1.05) }}
.mk {{ position:absolute; width:4.6mm; height:4.6mm; margin:-2.3mm 0 0 -2.3mm; border-radius:50%; background:{CH}; color:#fff;
       font-size:7pt; font-weight:700; display:flex; align-items:center; justify-content:center; border:.35mm solid #fff }}
.lvl {{ position:absolute; top:281mm; width:43mm }}
.axo {{ width:43mm; height:30.3mm; display:block }}
.lvl-bar {{ height:1.5mm; margin:1.6mm 0 2.2mm; border:.2mm solid {TC} }}
.l1 {{ background:{TC} }} .l2 {{ background:{TC}; opacity:.7 }} .l3 {{ background:{TC}; opacity:.4 }} .l4 {{ background:transparent }}
.lvl-name {{ font-size:8.3pt; font-weight:700; letter-spacing:.16em; display:flex; align-items:center; gap:2mm }}
.num {{ display:inline-flex; width:4.2mm; height:4.2mm; border-radius:50%; background:{CH}; color:#fff; font-size:6.5pt;
        align-items:center; justify-content:center; letter-spacing:0 }}
.lvl-txt {{ font-size:7pt; line-height:1.42; color:#4a4642; margin-top:1.4mm }}
.arrow {{ position:absolute; font-size:6.2pt; letter-spacing:.24em; color:#6d6862 }}
/* principles */
.pr {{ position:absolute; top:356mm; width:41.6mm }}
.pr-img {{ width:41.6mm; height:24mm; overflow:hidden }}
.pr-img img {{ width:100%; height:100%; object-fit:cover; filter: saturate(.55) sepia(.14) contrast(1.06) }}
.pr-ico {{ position:absolute; left:0; top:17mm; width:10mm; height:10mm; background:{TC}; padding:1.6mm }}
.ico {{ width:100%; height:100%; display:block }}
.pr-name {{ margin-top:5mm; font-size:7.2pt; font-weight:700; letter-spacing:.11em; line-height:1.25 }}
.pr-name span {{ color:{TC}; margin-right:1.6mm }}
.pr-cap {{ font-size:6.8pt; line-height:1.4; color:#4a4642; margin-top:1.2mm }}
.foot {{ position:absolute; top:410mm; left:14mm; right:14mm; display:flex; justify-content:space-between; font-size:6.2pt;
         letter-spacing:.2em; color:#6d6862; text-transform:uppercase }}
</style></head>
<body>
<svg class="grain" width="100%" height="100%"><filter id="g"><feTurbulence type="fractalNoise" baseFrequency=".9" numOctaves="2" seed="3"/>
<feColorMatrix values="0 0 0 0 .55  0 0 0 0 .48  0 0 0 0 .40  0 0 0 .16 0"/></filter><rect width="100%" height="100%" filter="url(#g)"/></svg>

<!-- ============ HEADER ============ -->
<div class="abs kicker" style="left:14mm;top:12mm">CONCEPT MANIFESTO</div>
<div class="abs meta" style="right:14mm;top:12.6mm">Housing Cluster &nbsp;·&nbsp; Sheet 01</div>
<div class="ln h" style="left:14mm;right:14mm;top:18mm"></div>

<div class="abs t1" style="left:12.4mm;top:23mm">CONNECTION</div>
<div class="abs t2" style="left:14.4mm;top:55.5mm">WITHOUT<br>LOSING</div>
<div class="abs t3" style="left:68mm;top:53mm">PRIVACY</div>
<div class="tcb" style="left:197mm;top:56mm;width:4.5mm;height:22mm"></div>
<svg class="abs" style="left:228mm;top:21mm;width:55mm;height:31mm" viewBox="0 0 55 31">
  <circle cx="40" cy="15.5" r="14.5" fill="none" stroke="{TC}" stroke-width=".25" stroke-dasharray=".9 .9"/>
  <circle cx="40" cy="15.5" r="10.5" fill="{TC}" fill-opacity=".18"/>
  <circle cx="40" cy="15.5" r="6.5" fill="{TC}" fill-opacity=".5"/>
  <circle cx="40" cy="15.5" r="2.8" fill="{TC}"/>
  <g font-family="Inter" font-size="1.9" letter-spacing=".25" fill="#5d5853" text-anchor="end">
    <text x="22" y="7.2">PUBLIC</text><text x="22" y="12.4">SEMI-PUBLIC</text><text x="22" y="17.6">SEMI-PRIVATE</text><text x="22" y="22.8" fill="{TC}" font-weight="700">PRIVATE</text></g>
  <g stroke="#9C968E" stroke-width=".12"><line x1="23" y1="6.6" x2="28.2" y2="6.6"/><line x1="23" y1="11.8" x2="30.4" y2="11.8"/><line x1="23" y1="17" x2="33.6" y2="17"/><line x1="23" y1="22.2" x2="37.6" y2="16.6"/></g>
</svg>
<div class="abs stmt" style="left:205mm;top:55.5mm;width:78mm">
  Creating an <b>interconnected living environment</b> where homes, people and shared spaces come together,
  while preserving the <b>privacy and individuality</b> of every household.
</div>

<!-- ============ COLLAGE ============ -->
<div class="ln h" style="left:14mm;right:14mm;top:89mm"></div>
<!-- fine technical grid -->
<div class="ln v" style="left:70mm;top:89mm;height:178mm;opacity:.7"></div>
<div class="ln v" style="left:148.5mm;top:89mm;height:178mm;opacity:.5"></div>
<div class="ln v" style="left:228mm;top:89mm;height:166mm;opacity:.7"></div>
<div class="ln h" style="left:14mm;right:14mm;top:150mm;opacity:.6"></div>
<div class="ln h" style="left:14mm;right:14mm;top:236mm;opacity:.6"></div>

<!-- line sketches traced from the model views -->
<div class="sk" style="left:150mm;top:92mm;width:125mm;height:94mm;opacity:.45"><img src="assets/street_sketch.png"></div>
<div class="sk" style="left:14mm;top:188mm;width:92mm;height:73mm;opacity:.5"><img src="assets/park_fountain_sketch.png"></div>

<!-- circle geometry -->
<svg class="abs" style="left:0;top:0;width:297mm;height:420mm;pointer-events:none" viewBox="0 0 297 420">
  <circle cx="148.5" cy="176" r="84" fill="none" stroke="{TC}" stroke-width=".28" stroke-dasharray="1.1 1.1"/>
  <circle cx="148.5" cy="176" r="62" fill="none" stroke="{LINE}" stroke-width=".14"/>
  <circle cx="148.5" cy="176" r="1.2" fill="{TC}"/>
  <line x1="148.5" y1="92" x2="148.5" y2="98" stroke="{TC}" stroke-width=".3"/>
</svg>

<!-- private: roof terrace with jaali -->
<div class="tcb" style="left:176mm;top:140mm;width:36mm;height:20mm"></div>
<div class="ph bw" style="left:186mm;top:96mm;width:90mm;height:56mm"><img src="assets/roof_terrace.jpg" style="object-position:30% 45%"></div>
<!-- semi-public: courtyard seating & tree -->
<div class="tcb" style="left:20mm;top:146mm;width:44mm;height:38mm"></div>
<div class="ph bw" style="left:24mm;top:104mm;width:84mm;height:56mm"><img src="assets/courtyard_benches.jpg" style="object-position:50% 70%"></div>
<!-- hero: shared courtyard between jaali terraces (Scene 2) -->
<div class="ph warm" style="left:78mm;top:142mm;width:132mm;height:92mm;box-shadow:0 .8mm 2.4mm rgba(40,30,20,.18)"><img src="assets/courtyard_overhead.jpg" style="object-position:50% 50%"></div>
<div class="tcb mul" style="left:78mm;top:220mm;width:46mm;height:14mm"></div>
<!-- public: pedestrian street (Scene 5) -->
<div class="ph bw" style="left:218mm;top:166mm;width:58mm;height:92mm"><img src="assets/street.jpg" style="object-position:47% 50%"></div>
<div class="tcb" style="left:194mm;top:236mm;width:21mm;height:24mm"></div>
<!-- neighbourhood park / fountain -->
<div class="ph bw" style="left:24mm;top:198mm;width:60mm;height:46mm"><img src="assets/park_fountain.jpg" style="object-position:45% 60%"></div>

<!-- annotations -->
<div class="lab" style="left:214mm;top:154mm">Private &nbsp;—&nbsp; roof terrace<i>Jaali screens: see without being seen</i></div>
<div class="lab" style="left:24mm;top:161.5mm;color:#fff">Semi-public<i style="color:#f6e8de">Seating under the courtyard tree</i></div>
<div class="lab" style="left:218mm;top:261mm">Public &nbsp;—&nbsp; pedestrian street<i>Continuous, shaded, lit for walking</i></div>
<div class="lab" style="left:24mm;top:246mm">Neighbourhood park<i>Fountain, swings and benches</i></div>
<div class="lab" style="left:127mm;top:237.5mm">Semi-private &nbsp;—&nbsp; threshold<i>Doors, steps and jaali parapets</i></div>
<div class="lab" style="left:81mm;top:223.5mm;color:#fff">The shared courtyard</div>
<div class="arrow" style="left:14mm;top:92mm;writing-mode:vertical-rl;transform:rotate(180deg)">PRIVATE ⟶ PUBLIC</div>

<!-- ============ SPATIAL HIERARCHY ============ -->
<div class="ln h" style="left:14mm;right:14mm;top:269mm"></div>
<div class="sh" style="left:14mm;top:272.5mm"><span class="n">02</span><span class="t">SPATIAL HIERARCHY</span>
  <span class="s">Four graded layers between the family and the city, read on the actual cluster plan.</span></div>
<div class="site" style="left:14mm;top:281mm;width:80mm;height:60.4mm"><img src="assets/site_top.jpg">{marks}</div>
<div class="abs meta" style="left:14mm;top:342.6mm;font-size:5.8pt">Cluster top view &nbsp;·&nbsp; 1–4 hierarchy zones</div>
{lv}

<!-- ============ PRINCIPLES ============ -->
<div class="ln h" style="left:14mm;right:14mm;top:347mm"></div>
<div class="sh" style="left:14mm;top:350.2mm"><span class="n">03</span><span class="t">KEY ARCHITECTURAL PRINCIPLES</span></div>
{pr}

<div class="ln h" style="left:14mm;right:14mm;top:407mm"></div>
<div class="foot"><span>Connection without losing privacy</span><span>Images: project D5 renders &nbsp;·&nbsp; Sketches traced from the model</span><span>A3 &nbsp;·&nbsp; 01</span></div>
</body></html>'''
    open('manifesto.html', 'w').write(html)


if __name__ == '__main__':
    build()
