"""Builds manifesto.html: an A3 portrait concept-manifesto sheet composed only from
the project's own D5 views (assets/). Everything is absolutely positioned in mm so
the layout can be edited by changing numbers in this file or the HTML directly."""
import math

TC = '#CA7966'      # terracotta
TC2 = '#E4B7A0'     # light terracotta
SAND = '#E4B7A0'
BROWN = '#A27571'
CH = '#4E3631'      # charcoal
LINE = '#A3A59A'
BG = '#F7ECE2'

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
        cols = ('#E0A08E', TC, '#A55E4E')
        return poly(left, cols[1]) + poly(right, cols[2]) + poly(top, cols[0])
    if mode == 'sand':
        return poly(left, '#CDB89B') + poly(right, '#B9A283') + poly(top, '#E6D8C3')
    return poly(left, BG, LINE, .16) + poly(right, '#EFDFD2', LINE, .16) + poly(top, '#FDF5EE', LINE, .16)


def ground(x, y, w, d, k, ox, oy, fill, op=1, stroke=None, dash=None, z=0):
    pp = lambda a, b: P(a, b, z, k, ox, oy)
    return poly([pp(x, y), pp(x + w, y), pp(x + w, y + d), pp(x, y + d)], fill,
                stroke or 'none', .18, op, dash)


def tree(x, y, k, ox, oy, r=1.1, h=1.6):
    bx, by = P(x, y, 0, k, ox, oy)
    tx, ty = P(x, y, h, k, ox, oy)
    return (f'<line x1="{bx:.2f}" y1="{by:.2f}" x2="{tx:.2f}" y2="{ty:.2f}" stroke="{CH}" stroke-width=".25"/>'
            f'<circle cx="{tx:.2f}" cy="{ty:.2f}" r="{r * k:.2f}" fill="#B2B4A9" fill-opacity=".9" stroke="{CH}" stroke-width=".18"/>')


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
    cfill, cop = ('#EFDDD0', 1)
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


CX, CY, R_IMG, R_RING = 148.5, 176, 64, 82   # the shared courtyard circle (mm)


def build():
    lv = ''
    for i, (n, name, txt) in enumerate(LEVELS):
        x = 80 + i * 51
        lv += f'''
  <div class="lvl" style="left:{x}mm">
    {axo(n)}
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

    def home(x, y, w, h, img, pos='50% 50%'):
        return f'<div class="ph home" style="left:{x}mm;top:{y}mm;width:{w}mm;height:{h}mm"><img src="assets/{img}.jpg" style="object-position:{pos}"></div>'

    def tag(n, x, y, title, txt, align='left', light=False):
        col = 'color:#fff;' if light else ''
        return (f'<div class="tag" style="left:{x}mm;top:{y}mm;text-align:{align};{col}">'
                f'<b><span class="num">{n}</span>{title}</b><i>{txt}</i></div>')

    def leader(pts, dot=True):
        d = ' '.join(f'{a},{b}' for a, b in pts)
        end = pts[-1]
        c = f'<circle cx="{end[0]}" cy="{end[1]}" r=".9" fill="{CH}"/>' if dot else ''
        return f'<polyline points="{d}" fill="none" stroke="{CH}" stroke-width=".18"/>{c}'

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
.kicker {{ font-weight:700; font-size:8.5pt; letter-spacing:.32em }}
.meta {{ font-size:6.5pt; letter-spacing:.22em; color:#8A716A; text-transform:uppercase }}
.t1, .t3 {{ font-family:'Inter Display','Inter',sans-serif; font-weight:800; letter-spacing:-.03em; line-height:.86 }}
.t1 {{ font-size:78pt }}
.t3 {{ font-size:78pt; color:{TC} }}
.t2 {{ font-family:'Inter Display','Inter',sans-serif; font-weight:300; font-size:22pt; letter-spacing:.06em; line-height:1.02; color:{BROWN} }}
.stmt {{ font-size:10pt; line-height:1.5; color:{CH} }}
.stmt b {{ font-weight:600 }}
/* collage */
.ph {{ position:absolute; overflow:hidden }}
.ph img {{ width:100%; height:100%; object-fit:cover; display:block }}
.home {{ outline:.6mm solid {BG}; box-shadow: 0 .6mm 2mm rgba(40,30,20,.16) }}
.home img {{ filter: url(#duoRose) contrast(1.05) }}
.bw img {{ filter: url(#duoSage) contrast(1.04) }}
.disk {{ position:absolute; border-radius:50%; overflow:hidden; box-shadow: 0 1mm 4mm rgba(40,30,20,.22) }}
.disk img {{ width:100%; height:100%; object-fit:cover; filter: saturate(.62) sepia(.22) hue-rotate(-8deg) contrast(1.04) }}
.tcb {{ position:absolute; background:{TC} }}
.sk {{ position:absolute; pointer-events:none }}
.sk img {{ width:100%; height:100%; object-fit:cover; display:block }}
.tag {{ position:absolute; width:58mm }}
.tag b {{ display:flex; align-items:center; gap:1.8mm; font-size:8pt; font-weight:700; letter-spacing:.16em }}
.tag[style*='#fff'] i {{ color:#f7e9df }}
.tag[style*='#fff'] .num {{ background:#fff; color:{TC} }}
.tag i {{ display:block; font-style:normal; font-size:7pt; line-height:1.4; color:#6B524C; margin-top:1.2mm; padding-left:6mm }}
.num {{ display:inline-flex; flex:none; width:4.2mm; height:4.2mm; border-radius:50%; background:{CH}; color:#fff; font-size:6.5pt;
        align-items:center; justify-content:center; letter-spacing:0; font-weight:700 }}
.sh {{ position:absolute; display:flex; align-items:baseline; gap:3mm }}
.sh .n {{ font-size:7pt; font-weight:700; color:{TC}; letter-spacing:.1em }}
.sh .t {{ font-size:9pt; font-weight:700; letter-spacing:.3em }}
.sh .s {{ font-size:6.6pt; color:#8A716A; letter-spacing:.06em }}
/* hierarchy row */
.site {{ position:absolute; overflow:hidden }}
.site img {{ width:100%; height:100%; display:block; filter: saturate(.45) sepia(.25) hue-rotate(-10deg) contrast(1.04) }}
.mk {{ position:absolute; width:4.2mm; height:4.2mm; margin:-2.1mm 0 0 -2.1mm; border-radius:50%; background:{CH}; color:#fff;
       font-size:6.5pt; font-weight:700; display:flex; align-items:center; justify-content:center; border:.3mm solid #fff }}
.lvl {{ position:absolute; top:302mm; width:47mm }}
.axo {{ width:44mm; height:31mm; display:block }}
.lvl-name {{ font-size:8pt; font-weight:700; letter-spacing:.16em; display:flex; align-items:center; gap:2mm; margin-top:1mm }}
.lvl-txt {{ font-size:6.9pt; line-height:1.42; color:#6B524C; margin-top:1.2mm; padding-left:6.2mm }}
/* principles */
.pr {{ position:absolute; top:360mm; width:41.6mm }}
.pr-img {{ width:41.6mm; height:21mm; overflow:hidden }}
.pr-img img {{ width:100%; height:100%; object-fit:cover; filter: url(#duoRose) }}
.pr-ico {{ position:absolute; left:0; top:14.5mm; width:9.5mm; height:9.5mm; background:{TC}; padding:1.5mm }}
.ico {{ width:100%; height:100%; display:block }}
.pr-name {{ margin-top:4.6mm; font-size:7.2pt; font-weight:700; letter-spacing:.11em; line-height:1.25 }}
.pr-name span {{ color:{TC}; margin-right:1.6mm }}
.pr-cap {{ font-size:6.8pt; line-height:1.4; color:#6B524C; margin-top:1.1mm }}
.foot {{ position:absolute; top:411mm; left:14mm; right:14mm; display:flex; justify-content:space-between; font-size:6.2pt;
         letter-spacing:.2em; color:#8A716A; text-transform:uppercase }}
</style></head>
<body>
<svg class="grain" width="100%" height="100%"><filter id="g"><feTurbulence type="fractalNoise" baseFrequency=".9" numOctaves="2" seed="3"/>
<feColorMatrix values="0 0 0 0 .55  0 0 0 0 .48  0 0 0 0 .40  0 0 0 .16 0"/></filter><rect width="100%" height="100%" filter="url(#g)"/></svg>
<svg width="0" height="0" style="position:absolute"><defs>
 <filter id="duoRose" color-interpolation-filters="sRGB"><feColorMatrix type="saturate" values="0"/>
  <feComponentTransfer><feFuncR type="table" tableValues=".306 .714 .992"/><feFuncG type="table" tableValues=".212 .510 .906"/><feFuncB type="table" tableValues=".192 .459 .827"/></feComponentTransfer></filter>
 <filter id="duoSage" color-interpolation-filters="sRGB"><feColorMatrix type="saturate" values="0"/>
  <feComponentTransfer><feFuncR type="table" tableValues=".306 .698 .992"/><feFuncG type="table" tableValues=".212 .706 .906"/><feFuncB type="table" tableValues=".192 .663 .827"/></feComponentTransfer></filter>
 <filter id="duoCream" color-interpolation-filters="sRGB"><feColorMatrix type="saturate" values="0"/>
  <feComponentTransfer><feFuncR type="table" tableValues=".635 .894 .992"/><feFuncG type="table" tableValues=".459 .718 .906"/><feFuncB type="table" tableValues=".443 .627 .827"/></feComponentTransfer></filter>
</defs></svg>

<!-- ================= HEADER ================= -->
<div class="abs kicker" style="left:14mm;top:12mm">CONCEPT MANIFESTO</div>
<div class="abs meta" style="right:14mm;top:12.6mm">Housing Cluster &nbsp;·&nbsp; Sheet 01</div>
<div class="ln h" style="left:14mm;right:14mm;top:18mm"></div>
<div class="abs t1" style="left:12.6mm;top:23mm">CONNECTION</div>
<div class="abs t2" style="left:14.4mm;top:52.5mm">WITHOUT<br>LOSING</div>
<div class="abs t3" style="left:65mm;top:50.5mm">PRIVACY</div>
<div class="tcb" style="left:205mm;top:24mm;width:3.2mm;height:21mm"></div>
<div class="abs stmt" style="left:212mm;top:23mm;width:71mm">
  Creating an <b>interconnected living environment</b> where homes, people and shared spaces come together,
  while preserving the <b>privacy and individuality</b> of every household.</div>
<div class="abs meta" style="left:212mm;top:61mm;width:71mm;line-height:1.6;letter-spacing:.14em">
  Read from the centre out: <b style="color:{TC}">courtyard</b> · threshold · home · street</div>

<!-- ================= COLLAGE: the courtyard circle and the homes around it ================= -->
<div class="ln h" style="left:14mm;right:14mm;top:74mm"></div>
<!-- the actual cluster plan, traced, sits behind everything -->
<div class="sk" style="left:{CX-96}mm;top:{CY-75}mm;width:192mm;height:145mm;opacity:.28"><img src="assets/site_top_sketch.png"></div>
<div class="ln v" style="left:{CX}mm;top:76mm;height:214mm;opacity:.55"></div>
<div class="ln h" style="left:14mm;right:14mm;top:{CY}mm;opacity:.45"></div>

<!-- public ground: the park and the street, one continuous band -->
<div class="ph bw" style="left:14mm;top:244mm;width:112mm;height:44mm"><img src="assets/plaza_canopy.jpg" style="object-position:50% 62%"></div>
<div class="ph bw" style="left:126mm;top:244mm;width:157mm;height:44mm"><img src="assets/street.jpg" style="object-position:50% 58%"></div>
<div class="tcb" style="left:14mm;top:288mm;width:269mm;height:1.6mm"></div>

<svg class="abs" style="left:0;top:0;width:297mm;height:420mm;pointer-events:none" viewBox="0 0 297 420">
  <circle cx="{CX}" cy="{CY}" r="{R_RING}" fill="{BG}" fill-opacity=".72" stroke="{TC}" stroke-width=".3" stroke-dasharray="1.2 1.1"/>
  <circle cx="{CX}" cy="{CY}" r="{R_RING+11}" fill="none" stroke="{LINE}" stroke-width=".14"/>
</svg>

<!-- semi-public: the shared courtyard (Scene 2) as the heart -->
<div class="disk" style="left:{CX-R_IMG}mm;top:{CY-R_IMG}mm;width:{2*R_IMG}mm;height:{2*R_IMG}mm"><img src="assets/courtyard_overhead.jpg" style="object-position:48% 50%"><img src="assets/courtyard_overhead.jpg" style="position:absolute;inset:0;object-position:48% 50%;filter:url(#duoRose);opacity:.5"></div>

<!-- semi-private: terracotta thresholds where each home meets the courtyard -->
<div class="tcb" style="left:96mm;top:118mm;width:16mm;height:16mm"></div>
<div class="tcb" style="left:187mm;top:120mm;width:13mm;height:13mm"></div>
<div class="tcb" style="left:79mm;top:196mm;width:12mm;height:16mm"></div>
<div class="tcb" style="left:206mm;top:203mm;width:12mm;height:16mm"></div>

<!-- private: the homes, each a distinct frame -->
{home(24, 82, 80, 46, 'roof_terrace', '30% 55%')}
{home(196, 84, 78, 44, 'p3', '50% 40%')}
{home(18, 154, 64, 50, 'jaali_parapet', '40% 50%')}
{home(214, 150, 56, 66, 'threshold', '50% 40%')}

<!-- the courtyard's own fountain, cut from the render, on the public ground -->
<img class="abs" src="assets/cut/fountain.png" style="left:{CX-11}mm;top:226mm;height:52mm;filter:url(#duoCream) drop-shadow(0 .8mm 1mm rgba(0,0,0,.25))">

<!-- leaders + tags -->
<svg class="abs" style="left:0;top:0;width:297mm;height:420mm;pointer-events:none" viewBox="0 0 297 420">
  {leader([(24, 134), (70, 134), (78, 120)])}
  {leader([(270, 222), (230, 222), (212, 213)])}
  {leader([(30, 226), (80, 226), (100, 214)])}
</svg>
{tag(1, 24, 135.5, 'PRIVATE &nbsp;·&nbsp; THE HOME', 'Roof terraces, jaali parapets and recessed windows keep family life private.')}
{tag(2, 222, 223.5, 'SEMI-PRIVATE', 'Thresholds: doors, steps and otla where neighbours meet on the family’s terms.')}
{tag(3, 18, 227.5, 'SEMI-PUBLIC', 'The shared courtyard: benches, tree, swings.')}
<div class="tcb" style="left:226mm;top:248mm;width:53mm;height:15mm"></div>
{tag(4, 228.5, 250.3, 'PUBLIC', 'Pedestrian street and plaza.', light=True)}

<!-- ================= SPATIAL HIERARCHY ================= -->
<div class="sh" style="left:14mm;top:294mm"><span class="n">02</span><span class="t">SPATIAL HIERARCHY</span>
  <span class="s">The same four layers, on the actual cluster plan and in axonometric.</span></div>
<div class="site" style="left:14mm;top:302mm;width:60mm;height:45.3mm"><img src="assets/site_top.jpg">{marks}</div>
{lv}

<!-- ================= PRINCIPLES ================= -->
<div class="ln h" style="left:14mm;right:14mm;top:351mm"></div>
<div class="sh" style="left:14mm;top:354mm"><span class="n">03</span><span class="t">KEY ARCHITECTURAL PRINCIPLES</span></div>
{pr}

<div class="ln h" style="left:14mm;right:14mm;top:407.5mm"></div>
<div class="foot"><span>Connection without losing privacy</span><span>Images: project D5 renders &nbsp;·&nbsp; plan sketch traced from the model</span><span>A3 &nbsp;·&nbsp; 01</span></div>
</body></html>'''
    open('manifesto_palette.html', 'w').write(html)


if __name__ == '__main__':
    build()
