"""v3 — hand-drawn editorial manifesto (after the user's second reference).
Hero = the project's Scene 5 street (assets/hero_street.png, see make_hero.py),
top view = the project's cluster top view. Sketches are drawn here as SVG with a
pen-wobble filter. Everything is placed in mm; edit numbers below and rebuild."""

INK = '#2E2D2B'
GREY = '#8C8985'
WASH = '#BDBAB5'
SAL = '#E8877C'      # salmon figures / circle
PAPER = '#E9E8E6'

# ------------------------------------------------------------------ people
STAND = ('M3.3 6.4Q5 5.8 6.7 6.4L8.1 7.2 8.7 15.3 7.6 15.5 7.1 9.8 7 16.4 6.7 29.6H5.3L5.05 18.4H4.95L4.7 29.6H3.3L3 16.4 2.9 9.8 2.4 15.5 1.3 15.3 1.9 7.2Z', 2.35)
WALK = ('M3.4 6.4Q5 5.8 6.6 6.4L7.9 7.4 9.3 14.6 8.2 15 6.9 10 6.9 16.2 8.9 29.4 7.6 29.8 5.1 19.4 3.5 29.8H2.2L3.1 16.2 3.1 10 2.1 15 1 14.6 2.1 7.4Z', 2.35)
SIT = ('M3.2 6.4Q5 5.8 6.4 6.6L7.4 15.6 13 16 13.6 25.4H12.2L11.6 18.6 5.4 18.4Q3.4 18 3.2 15.4L2.8 9.6Z', 2.3)


def fig(kind, x, base, h, fill, op=1, flip=False):
    """Figure with feet at (x, base), height h (in the parent's units)."""
    d, hr = {'stand': STAND, 'walk': WALK, 'sit': SIT}[kind]
    k = h / 30
    sx = -k if flip else k
    return (f'<g transform="translate({x:.2f},{base - h:.2f}) scale({sx:.4f},{k:.4f}) translate(-5,0)" fill="{fill}" fill-opacity="{op}">'
            f'<circle cx="5" cy="3.1" r="{hr}"/><path d="{d[0] if isinstance(d, tuple) else d}"/></g>')


# ------------------------------------------------------------------ sketch defs
DEFS = f'''<defs>
 <filter id="rough" x="-5%" y="-5%" width="110%" height="110%">
  <feTurbulence type="fractalNoise" baseFrequency=".035" numOctaves="2" seed="4" result="n"/>
  <feDisplacementMap in="SourceGraphic" in2="n" scale="1.6"/></filter>
 <filter id="paint"><feTurbulence type="fractalNoise" baseFrequency=".9" numOctaves="2" seed="9" result="t"/>
  <feColorMatrix in="t" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 0 0 -1.1 1.25" result="m"/>
  <feComposite in="SourceGraphic" in2="m" operator="in"/></filter>
 <pattern id="hatch" width="2.2" height="2.2" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">
  <line x1="0" y1="0" x2="0" y2="2.2" stroke="{INK}" stroke-width=".35"/></pattern>
 <pattern id="jaali" width="3" height="3" patternUnits="userSpaceOnUse">
  <path d="M1.5 0 3 1.5 1.5 3 0 1.5Z" fill="none" stroke="{INK}" stroke-width=".3"/></pattern>
 <pattern id="awning" width="4" height="10" patternUnits="userSpaceOnUse" patternTransform="skewX(-25)">
  <rect width="2" height="10" fill="{GREY}"/></pattern>
</defs>'''

L = f'fill="none" stroke="{INK}" stroke-width="1" stroke-linecap="round" stroke-linejoin="round"'
T = f'fill="none" stroke="{INK}" stroke-width=".45" stroke-linecap="round"'


def tree_sk(x, base, h):
    # trunk + branching canopy lines, like the reference's line trees
    s = f'<path d="M{x} {base}L{x} {base - h * .55}" {L}/>'
    br = [(-.32, -.95), (-.2, -.8), (.0, -1.0), (.2, -.85), (.34, -.92), (-.42, -.7), (.42, -.72)]
    for dx, dy in br:
        s += f'<path d="M{x} {base - h * .5}Q{x + dx * h * .3} {base - h * .75} {x + dx * h} {base + dy * h}" {T}/>'
    s += f'<ellipse cx="{x}" cy="{base - h * .86}" rx="{h * .42}" ry="{h * .2}" fill="{WASH}" fill-opacity=".35" stroke="none"/>'
    return s


def gradient_sketch(n):
    g = []
    G = 58   # ground line y
    g.append(f'<path d="M2 {G}H118" {L}/>')
    if n == 1:   # PRIVATE — the home: grilled window, room, roof terrace with jaali parapet
        g.append(f'<rect x="20" y="16" width="6" height="42" fill="url(#hatch)" stroke="{INK}" stroke-width=".75"/>')
        g.append(f'<rect x="94" y="16" width="6" height="42" fill="url(#hatch)" stroke="{INK}" stroke-width=".75"/>')
        g.append(f'<path d="M20 16H100" {L}/><rect x="26" y="9" width="68" height="7" fill="url(#jaali)" stroke="{INK}" stroke-width=".5"/>')
        g.append(f'<path d="M26 9H94" {L}/>')
        for xx in range(29, 39, 2):
            g.append(f'<path d="M{xx} 26V42" {T}/>')
        g.append(f'<rect x="28" y="26" width="12" height="16" {T}/>')
        g.append(f'<path d="M55 50H75M57 50V58M73 50V58" {L}/>')   # charpai / table
        g.append(fig('sit', 64, G, 22, GREY))
        g.append(fig('stand', 84, G, 30, GREY))
    elif n == 2:  # SEMI-PRIVATE — threshold / otla
        g.append(f'<rect x="14" y="10" width="8" height="48" fill="url(#hatch)" stroke="{INK}" stroke-width=".75"/>')
        g.append(f'<rect x="22" y="22" width="12" height="36" fill="{WASH}" fill-opacity=".55" stroke="{INK}" stroke-width=".6"/>')
        g.append(f'<path d="M14 10H44M22 18H40" {L}/>')
        g.append(f'<rect x="34" y="52" width="30" height="6" fill="{WASH}" fill-opacity=".8" stroke="{INK}" stroke-width=".7"/>')
        g.append(fig('sit', 41, 52, 21, GREY))
        g.append(fig('sit', 61, 52, 21, GREY, flip=True))
        g.append(tree_sk(84, G, 34))
        g.append(f'<rect x="102" y="22" width="8" height="36" fill="url(#jaali)" stroke="{INK}" stroke-width=".6"/>')
    elif n == 3:  # SEMI-PUBLIC — shared courtyard: tree, benches, swing
        g.append(f'<rect x="4" y="18" width="7" height="40" fill="url(#hatch)" stroke="{INK}" stroke-width=".75"/>')
        g.append(f'<rect x="109" y="18" width="7" height="40" fill="url(#hatch)" stroke="{INK}" stroke-width=".75"/>')
        g.append(tree_sk(58, G, 46))
        g.append(f'<path d="M24 51H44M27 51V58M41 51V58M72 51H92M75 51V58M89 51V58" {L}/>')
        g.append(fig('sit', 29, 51, 19, GREY)); g.append(fig('sit', 40, 51, 19, GREY))
        g.append(fig('sit', 87, 51, 19, GREY, flip=True))
        g.append(f'<path d="M95 58 100 34 105 58M100 34V48M97 48H103" {T}/>')
        g.append(fig('stand', 18, G, 26, GREY))
    else:         # PUBLIC — street / market: awning stall, lamp, walking people
        g.append(f'<rect x="56" y="22" width="56" height="10" fill="url(#awning)" stroke="{INK}" stroke-width=".7"/>')
        g.append(f'<path d="M56 32 58 58M110 32 108 58M62 44H104V58" {L}/>')
        g.append(f'<path d="M14 58V12M14 12Q14 8 18 8Q21 8 21 11M21 11V14M18.5 14H23.5" {L}/>')
        g.append(fig('walk', 30, G, 31, GREY)); g.append(fig('stand', 43, G, 30, GREY))
        g.append(fig('walk', 74, G, 30, GREY, flip=True)); g.append(fig('stand', 92, G, 29, GREY))
    return f'<svg viewBox="0 0 120 62" class="gsk">{DEFS}<g filter="url(#rough)">{"".join(g)}</g></svg>'


def concept_sketch(n):
    g = []
    if n == 1:   # social connection — benches facing, people meeting
        g.append(f'<rect x="10" y="38" width="70" height="5" fill="{WASH}" stroke="{INK}" stroke-width=".7"/>')
        g.append(fig('sit', 20, 38, 22, GREY)); g.append(fig('stand', 45, 38, 30, GREY)); g.append(fig('sit', 70, 38, 22, GREY, flip=True))
        g.append(f'<path d="M30 14Q45 4 60 14" {T} stroke-dasharray="1.6 1.4"/>')
    elif n == 2:  # privacy & individuality — jaali square in a dashed boundary
        g.append(f'<rect x="22" y="6" width="46" height="38" {T} stroke-dasharray="2 1.6"/>')
        g.append(f'<rect x="32" y="14" width="26" height="22" fill="url(#jaali)" stroke="{INK}" stroke-width=".8"/>')
    elif n == 3:  # incremental growth — small unit, bigger unit, arrow
        g.append(f'<rect x="14" y="26" width="16" height="18" fill="url(#hatch)" stroke="{INK}" stroke-width=".7"/>')
        g.append(f'<rect x="36" y="12" width="30" height="32" fill="{GREY}" fill-opacity=".8" stroke="{INK}" stroke-width=".7"/>')
        g.append(f'<rect x="36" y="2" width="30" height="10" {T} stroke-dasharray="1.6 1.4"/>')
        g.append(f'<path d="M12 20 72 2M68 1.5 72 2 70 5.5" {T}/>')
    elif n == 4:  # productive living — house with shop front and roof charpai
        g.append(f'<rect x="18" y="12" width="52" height="32" fill="{WASH}" fill-opacity=".5" stroke="{INK}" stroke-width=".7"/>')
        g.append(f'<rect x="22" y="30" width="20" height="14" fill="{GREY}" stroke="{INK}" stroke-width=".6"/>')
        g.append(f'<rect x="20" y="26" width="24" height="4" fill="url(#awning)" stroke="{INK}" stroke-width=".5"/>')
        g.append(f'<rect x="52" y="18" width="12" height="12" fill="url(#jaali)" stroke="{INK}" stroke-width=".5"/>')
        g.append(f'<path d="M40 8H58M42 8V12M56 8V12" {L}/>')
        g.append(f'<rect x="51" y="34" width="7" height="10" {T}/>')
    elif n == 5:  # community & nature — tree, bench, person
        g.append(f'<rect x="10" y="42" width="70" height="3" fill="{WASH}" stroke="none"/>')
        g.append(tree_sk(36, 42, 40))
        g.append(f'<path d="M50 36H66M52 36V42M64 36V42" {L}/>')
        g.append(fig('sit', 57, 36, 19, GREY))
    else:         # spatial continuity — street > courtyard > threshold > home steps
        g.append(f'<path d="M10 44H26V36H42V28H58V20H74" {L}/>')
        g.append(f'<path d="M12 32 24 26M21 25 24 26 22 29M44 16 70 4M66 3.6 70 4 68 7.5" {T}/>')
        g.append(fig('walk', 18, 44, 15, GREY))
    return f'<svg viewBox="0 0 90 48" class="csk">{DEFS}<g filter="url(#rough)">{"".join(g)}</g></svg>'


GRAD = [(1, 'PRIVATE', 'Home · rooms &amp; roof terrace'),
        (2, 'SEMI-PRIVATE', 'Threshold · door &amp; otla'),
        (3, 'SEMI-PUBLIC', 'Shared courtyard'),
        (4, 'PUBLIC', 'Street · market')]
CONCEPTS = ['SOCIAL<br>CONNECTION', 'PRIVACY &amp;<br>INDIVIDUALITY', 'INCREMENTAL<br>GROWTH',
            'PRODUCTIVE<br>LIVING', 'COMMUNITY<br>&amp; NATURE', 'SPATIAL<br>CONTINUITY']

# ------------------------------------------------------------------ hero geometry
HX, HY, HW, HH = -6, 116, 222, 208           # hero box (mm)
SC = max(HW / 2880, HH / 2040)               # mm per hero pixel (object-fit: cover)
OFFX = -(2880 * SC - HW) * .55               # object-position 55%


def hp(px, py):
    return HX + OFFX + px * SC, HY + py * SC


# figures on the street, scaled to the render's perspective (eye-level ~ horizon at y 1110 px)
HUMANS = [('walk', 1500, 1850, False), ('stand', 1250, 1660, True), ('stand', 1700, 1500, False),
          ('stand', 1790, 1492, True), ('walk', 1850, 1262, False), ('stand', 2380, 1540, True)]


def people():
    out = []
    for kind, px, py, flip in HUMANS:
        x, y = hp(px, py)
        h = .87 * (py - 1110) * SC
        out.append(fig(kind, x, y, h, SAL, 1, flip))
    return ''.join(out)


def build():
    grad = ''
    for i, (n, name, sub) in enumerate(GRAD):
        y = 108 + i * 55
        grad += f'''
<div class="gr" style="top:{y}mm">{gradient_sketch(n)}
  <div class="gname">{name}</div><div class="gsub">({sub})</div></div>'''
    con = ''
    for i, name in enumerate(CONCEPTS):
        x = 14 + i * 44.8
        sep = f'<div class="ln v" style="left:{x + 44.8}mm;top:354mm;height:44mm"></div>' if i < 5 else ''
        con += f'<div class="cc" style="left:{x}mm">{concept_sketch(i + 1)}<div class="cname">{name}</div></div>{sep}'

    html = f'''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<title>Concept Manifesto — Connection Without Losing Privacy</title>
<style>
@font-face {{ font-family:'Arch'; src:url('fonts/ArchitectsDaughter.woff2') format('woff2') }}
@page {{ size:297mm 420mm; margin:0 }}
* {{ box-sizing:border-box; margin:0; padding:0 }}
html, body {{ width:297mm; height:420mm }}
body {{ position:relative; overflow:hidden; background:{PAPER} url('assets/paper.jpg') center/cover; color:{INK};
       font-family:'Arch', 'Comic Neue', cursive; -webkit-print-color-adjust:exact; print-color-adjust:exact }}
.abs {{ position:absolute }}
.ln {{ position:absolute; background:{INK} }}
.h {{ height:.25mm }} .v {{ width:.2mm; opacity:.55 }}
.kick {{ font-size:17pt; letter-spacing:.04em }}
.t1 {{ font-size:60pt; line-height:1; letter-spacing:.01em }}
.t2 {{ font-size:36pt; line-height:1; letter-spacing:.01em }}
.stmt {{ font-size:13.5pt; line-height:1.45 }}
.cap {{ font-size:9pt; color:#55524e }}
.sec {{ font-size:15pt; letter-spacing:.03em }}
.gr {{ position:absolute; left:224mm; width:60mm; text-align:center }}
.gsk {{ width:60mm; height:31mm; display:block }}
.gname {{ font-size:10.5pt; margin-top:.6mm; letter-spacing:.04em }}
.gsub {{ font-size:8.4pt; color:#55524e }}
.cc {{ position:absolute; top:356mm; width:44.8mm; text-align:center }}
.csk {{ width:44mm; height:23.5mm; display:block; margin:0 auto }}
.cname {{ font-size:9.6pt; line-height:1.25; margin-top:2mm; letter-spacing:.03em }}
.hero {{ position:absolute; overflow:hidden }}
.hero img {{ width:100%; height:100%; object-fit:cover; object-position:55% 50%; display:block }}
</style></head>
<body>

<!-- ============ HEADER ============ -->
<div class="abs kick" style="left:16mm;top:13mm">CONCEPT MANIFESTO</div>
<div class="ln h" style="left:14mm;top:22.5mm;width:84mm"></div>
<div class="abs t1" style="left:14mm;top:28mm">CONNECTION</div>
<img class="abs" src="assets/wash.png" style="left:12mm;top:51.5mm;width:176mm;height:28mm">
<div class="abs t2" style="left:18mm;top:57mm">WITHOUT LOSING PRIVACY</div>
<div class="ln" style="left:22mm;top:87mm;width:.3mm;height:34mm"></div>
<div class="abs stmt" style="left:27mm;top:85mm;width:86mm">Creating an interconnected living environment where homes,
people and shared spaces come together, while preserving the privacy and individuality of every household.</div>

<!-- top view -->
<img class="abs" src="assets/site_top.jpg" style="left:196mm;top:12mm;width:87mm;height:65.7mm;object-fit:cover;filter:saturate(.75) contrast(1.05)">
<div class="abs cap" style="left:196mm;top:79mm">cluster – top view</div>

<!-- ============ HERO ============ -->
<div class="hero" style="left:{HX}mm;top:{HY}mm;width:{HW}mm;height:{HH}mm"><img src="assets/hero_street.png"></div>
<img class="abs" src="assets/wc_circle.png" style="left:108mm;top:86mm;width:82mm;height:82mm;mix-blend-mode:multiply;opacity:.95">
<svg class="abs" style="left:0;top:0;width:297mm;height:420mm" viewBox="0 0 297 420">
  <path d="M104 92Q118 80 128 98" fill="none" stroke="{INK}" stroke-width=".3" stroke-dasharray="1.2 1"/>
  <g style="mix-blend-mode:multiply" filter="url(#paintf)">{people()}</g>
  <filter id="paintf"><feTurbulence type="fractalNoise" baseFrequency="1.4" numOctaves="2" seed="2" result="t"/>
   <feColorMatrix in="t" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 0 0 -.55 1.18" result="m"/>
   <feComposite in="SourceGraphic" in2="m" operator="in"/></filter>
</svg>

<!-- ============ SPATIAL GRADIENT ============ -->
<div class="abs sec" style="left:226mm;top:90mm">SPATIAL<br>GRADIENT</div>
<div class="ln h" style="left:226mm;top:103mm;width:26mm"></div>
<div class="ln v" style="left:221mm;top:92mm;height:232mm"></div>
{grad}

<!-- ============ KEY CONCEPTS ============ -->
<div class="abs sec" style="left:16mm;top:336mm">KEY CONCEPTS</div>
<div class="ln h" style="left:14mm;top:345mm;width:269mm;opacity:.7"></div>
{con}
<div class="abs cap" style="left:14mm;top:409mm">Hero: project D5 render, Scene 5 street · Top view: project cluster model · Figures for scale</div>
</body></html>'''
    open('manifesto.html', 'w').write(html)


if __name__ == '__main__':
    build()
