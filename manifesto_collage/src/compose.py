"""Compose the A3 manifesto sheet (SVG inside HTML) and render PNG + PDF with Playwright."""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from sketch import *
from axon import main_axon
import diagrams as DG

OUT = sys.argv[1] if len(sys.argv) > 1 else "build"
W, H = 1485, 2100

DEFS = f"""
<filter id="rough" x="-3%" y="-3%" width="106%" height="106%">
  <feTurbulence type="fractalNoise" baseFrequency="0.028" numOctaves="2" seed="4" result="n"/>
  <feDisplacementMap in="SourceGraphic" in2="n" scale="2.4" xChannelSelector="R" yChannelSelector="G"/>
</filter>
<filter id="wash" x="-10%" y="-10%" width="120%" height="120%">
  <feTurbulence type="fractalNoise" baseFrequency="0.035" numOctaves="3" seed="9" result="t"/>
  <feDisplacementMap in="SourceGraphic" in2="t" scale="5" xChannelSelector="R" yChannelSelector="G" result="d"/>
  <feTurbulence type="fractalNoise" baseFrequency="0.06" numOctaves="3" seed="2" result="t2"/>
  <feColorMatrix in="t2" type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0.85 0 0 0 0.42" result="a"/>
  <feComposite in="d" in2="a" operator="in"/>
</filter>
<filter id="cutout" x="-25%" y="-15%" width="150%" height="130%">
  <feMorphology in="SourceAlpha" operator="dilate" radius="2.2" result="dil"/>
  <feGaussianBlur in="dil" stdDeviation="1.6" result="b"/>
  <feOffset in="b" dx="2" dy="2.5" result="bo"/>
  <feFlood flood-color="#000" flood-opacity=".3"/><feComposite in2="bo" operator="in" result="sh"/>
  <feFlood flood-color="#fbf9f3"/><feComposite in2="dil" operator="in" result="white"/>
  <feTurbulence type="fractalNoise" baseFrequency="1.3" numOctaves="1" seed="5" result="g"/>
  <feColorMatrix in="g" type="matrix" values="0 0 0 0 1  0 0 0 0 1  0 0 0 0 1  0.45 0 0 0 -0.2" result="g2"/>
  <feComposite in="g2" in2="SourceAlpha" operator="in" result="speck"/>
  <feMerge><feMergeNode in="sh"/><feMergeNode in="white"/><feMergeNode in="SourceGraphic"/><feMergeNode in="speck"/></feMerge>
</filter>
<filter id="cutpaper" x="-30%" y="-15%" width="160%" height="130%">
  <feMorphology in="SourceAlpha" operator="dilate" radius="3.6" result="d0"/>
  <feTurbulence type="fractalNoise" baseFrequency="0.045" numOctaves="2" seed="21" result="n"/>
  <feDisplacementMap in="d0" in2="n" scale="5" xChannelSelector="R" yChannelSelector="G" result="d"/>
  <feGaussianBlur in="d" stdDeviation="1.8" result="b"/><feOffset in="b" dx="2.4" dy="3" result="bo"/>
  <feFlood flood-color="#000" flood-opacity=".32"/><feComposite in2="bo" operator="in" result="sh"/>
  <feFlood flood-color="#faf8f2"/><feComposite in2="d" operator="in" result="white"/>
  <feMerge><feMergeNode in="sh"/><feMergeNode in="white"/></feMerge>
</filter>
<filter id="edge1" x="-20%" y="-10%" width="140%" height="120%">
  <feMorphology in="SourceAlpha" operator="dilate" radius="0.9" result="d"/>
  <feComposite in="d" in2="SourceAlpha" operator="out" result="ring"/>
  <feTurbulence type="fractalNoise" baseFrequency="0.05" numOctaves="2" seed="3" result="n"/>
  <feDisplacementMap in="ring" in2="n" scale="2.6" xChannelSelector="R" yChannelSelector="G" result="w"/>
  <feTurbulence type="fractalNoise" baseFrequency="0.9" seed="7" result="g"/>
  <feColorMatrix in="g" type="matrix" values="0 0 0 0 .15  0 0 0 0 .15  0 0 0 0 .15  0 0 0 2.4 -.35" result="gc"/>
  <feComposite in="gc" in2="w" operator="in"/>
</filter>
<filter id="edge2" x="-20%" y="-10%" width="140%" height="120%">
  <feMorphology in="SourceAlpha" operator="dilate" radius="0.7" result="d"/>
  <feComposite in="d" in2="SourceAlpha" operator="out" result="ring"/>
  <feTurbulence type="fractalNoise" baseFrequency="0.03" numOctaves="2" seed="13" result="n"/>
  <feDisplacementMap in="ring" in2="n" scale="4" xChannelSelector="R" yChannelSelector="G" result="w"/>
  <feFlood flood-color="#333"/><feComposite in2="w" operator="in"/>
</filter>
<filter id="grain" x="-5%" y="-5%" width="110%" height="110%">
  <feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves="1" seed="8" result="g"/>
  <feColorMatrix in="g" type="matrix" values="0 0 0 0 1  0 0 0 0 1  0 0 0 0 1  0.8 0 0 0 -0.35" result="g2"/>
  <feComposite in="g2" in2="SourceAlpha" operator="in" result="speck"/>
  <feMerge><feMergeNode in="SourceGraphic"/><feMergeNode in="speck"/></feMerge>
</filter>
<filter id="torn" x="-5%" y="-5%" width="110%" height="110%">
  <feTurbulence type="fractalNoise" baseFrequency="0.07" numOctaves="3" seed="12" result="n"/>
  <feDisplacementMap in="SourceGraphic" in2="n" scale="9" xChannelSelector="R" yChannelSelector="G" result="d"/>
  <feDropShadow dx="1.2" dy="1.8" stdDeviation="1.4" flood-opacity=".22"/>
</filter>
<filter id="tornflat" x="-5%" y="-5%" width="110%" height="110%">
  <feTurbulence type="fractalNoise" baseFrequency="0.06" numOctaves="3" seed="3" result="n"/>
  <feDisplacementMap in="SourceGraphic" in2="n" scale="10" xChannelSelector="R" yChannelSelector="G"/>
</filter>
<filter id="pencil" x="-2%" y="-2%" width="104%" height="104%">
  <feTurbulence type="fractalNoise" baseFrequency="0.05" numOctaves="2" seed="6" result="n"/>
  <feDisplacementMap in="SourceGraphic" in2="n" scale="1.8" xChannelSelector="R" yChannelSelector="G"/>
</filter>
<linearGradient id="figL" gradientUnits="userSpaceOnUse" x1="-25" y1="0" x2="25" y2="100"><stop offset="0" stop-color="#8d8a85"/><stop offset=".55" stop-color="#55524e"/><stop offset="1" stop-color="#3a3835"/></linearGradient>
<linearGradient id="figM" gradientUnits="userSpaceOnUse" x1="-25" y1="0" x2="25" y2="100"><stop offset="0" stop-color="#5c5955"/><stop offset=".6" stop-color="#34322f"/><stop offset="1" stop-color="#22201e"/></linearGradient>
<linearGradient id="figD" gradientUnits="userSpaceOnUse" x1="25" y1="0" x2="-25" y2="100"><stop offset="0" stop-color="#46433f"/><stop offset=".5" stop-color="#232120"/><stop offset="1" stop-color="#141312"/></linearGradient>
<pattern id="gph" patternUnits="userSpaceOnUse" width="300" height="300"><image href="graphite.png" width="300" height="300"/></pattern>
<pattern id="gphs" patternUnits="userSpaceOnUse" width="300" height="300"><image href="graphite_soft.png" width="300" height="300"/></pattern>
<pattern id="mk_terra" patternUnits="userSpaceOnUse" width="300" height="300"><image href="mk_terra.png" width="300" height="300"/></pattern>
<pattern id="mk_terra_d" patternUnits="userSpaceOnUse" width="300" height="300"><image href="mk_terra_d.png" width="300" height="300"/></pattern>
<pattern id="mk_olive" patternUnits="userSpaceOnUse" width="300" height="300"><image href="mk_olive.png" width="300" height="300"/></pattern>
<pattern id="mk_grey" patternUnits="userSpaceOnUse" width="300" height="300"><image href="mk_grey.png" width="300" height="300"/></pattern>
<pattern id="mk_grey2" patternUnits="userSpaceOnUse" width="300" height="300"><image href="mk_grey2.png" width="300" height="300"/></pattern>
<pattern id="mk_cream" patternUnits="userSpaceOnUse" width="300" height="300"><image href="mk_cream.png" width="300" height="300"/></pattern>
<pattern id="mk_dark" patternUnits="userSpaceOnUse" width="300" height="300"><image href="mk_dark.png" width="300" height="300"/></pattern>
<pattern id="paperPat" patternUnits="userSpaceOnUse" x="0" y="0" width="1485" height="2100"><image href="paper2.jpg" width="1485" height="2100" preserveAspectRatio="none"/></pattern>
<pattern id="jaaliDots" patternUnits="userSpaceOnUse" width="3" height="3">
  <rect x=".4" y=".4" width="1.4" height="1.4" fill="#d9cbb5" opacity=".75"/>
</pattern>
<pattern id="jaaliBig" patternUnits="userSpaceOnUse" width="9" height="6">
  <rect width="9" height="6" fill="#2a2522"/>
  <rect x=".6" y=".6" width="3.6" height="2.1" fill="{TERRA_L}"/><rect x="5" y="3.6" width="3.6" height="2.1" fill="{TERRA_L}"/>
  <rect x="5" y=".6" width="3.6" height="2.1" fill="{TERRA}"/><rect x=".6" y="3.6" width="3.6" height="2.1" fill="{TERRA}"/>
</pattern>
"""


def fonts_css():
    ff = [("Kalam", 300, "normal", "kalam-latin-300-normal"), ("Kalam", 400, "normal", "kalam-latin-400-normal"),
          ("Caveat", 500, "normal", "caveat-latin-500-normal"), ("Reenie", 400, "normal", "reenie-beanie-latin-400-normal"),
          ("Cormorant", 400, "italic", "cormorant-garamond-latin-400-italic"),
          ("Cormorant", 500, "normal", "cormorant-garamond-latin-500-normal"),
          ("Cormorant", 500, "italic", "cormorant-garamond-latin-500-italic"),
          ("Archivo", 500, "normal", "archivo-narrow-latin-500-normal"), ("Archivo", 700, "normal", "archivo-narrow-latin-700-normal"),
          ("Oswald", 300, "normal", "oswald-latin-300-normal"), ("Oswald", 500, "normal", "oswald-latin-500-normal"),
          ("Typewriter", 400, "normal", "special-elite-latin-400-normal"),
          ("Architect", 400, "normal", "architects-daughter-latin-400-normal"), ("Nanum", 400, "normal", "nanum-pen-script-latin-400-normal"),
          ("Gochi", 400, "normal", "gochi-hand-latin-400-normal"), ("Shadows", 400, "normal", "shadows-into-light-two-latin-400-normal"),
          ("Courier", 400, "normal", "courier-prime-latin-400-normal"), ("Courier", 700, "normal", "courier-prime-latin-700-normal")]
    return "".join(f"@font-face{{font-family:'{n}';font-weight:{w};font-style:{s};src:url(fonts/{fn}.woff2) format('woff2');}}"
                   for n, w, s, fn in ff)


def build():
    body = []
    add = body.append
    add(f'<image href="paper2.jpg" x="0" y="0" width="{W}" height="{H}" preserveAspectRatio="none"/>')
    add(DG.sheet(W, H, main_axon))
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">'
           f'<defs>{DEFS}{DG.defs()}</defs>{"".join(body)}</svg>')
    html = (f'<!DOCTYPE html><html><head><meta charset="utf-8"><title>Interconnected yet Private — Manifesto</title>'
            f'<style>{fonts_css()} html,body{{margin:0;padding:0;background:#efebe1}} svg{{display:block}}'
            f'@page{{size:297mm 420mm;margin:0}}</style></head><body>{svg}</body></html>')
    with open(f"{OUT}/sheet.html", "w") as fh:
        fh.write(html)
    print("html written", len(html) // 1024, "KB")


if __name__ == "__main__":
    build()
