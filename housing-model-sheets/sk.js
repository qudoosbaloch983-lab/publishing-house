// Hand-sketch drawing helpers — black linework on white only.
const NS = 'http://www.w3.org/2000/svg';
function el(tag, a = {}) { const e = document.createElementNS(NS, tag); for (const k in a) e.setAttribute(k, a[k]); return e; }

function K(parent, tx = 0, ty = 0, sc = 1) {
  const root = el('g', { transform: `translate(${tx} ${ty}) scale(${sc})` }); parent.append(root);
  const g = el('g', { filter: 'url(#pencil)', fill: 'none', stroke: '#000', 'stroke-linecap': 'round', 'stroke-linejoin': 'round' });
  const tg = el('g', { fill: '#000' }); root.append(g); root.append(tg);
  const add = (t, a) => { const e = el(t, a); g.append(e); return e; };
  const L = {
    sub: (x, y, sc = 1) => K(root, x, y, sc),
    line: (x1, y1, x2, y2, w = 1.2, dash) => add('line', { x1, y1, x2, y2, 'stroke-width': w, ...(dash ? { 'stroke-dasharray': dash } : {}) }),
    path: (d, w = 1.2, o = {}) => add('path', { d, 'stroke-width': w, ...o }),
    poly: (pts, w = 1.2, o = {}) => add('polygon', { points: pts.map(p => p.join(',')).join(' '), 'stroke-width': w, ...o }),
    rect: (x, y, w, h, sw = 1.2, o = {}) => add('rect', { x, y, width: w, height: h, 'stroke-width': sw, ...o }),
    circle: (cx, cy, r, sw = 1.1, o = {}) => add('circle', { cx, cy, r, 'stroke-width': sw, ...o }),
    hatch: (x, y, w, h, o = {}) => add('rect', { x, y, width: w, height: h, fill: `url(#${o.dense ? 'hd' : 'h'})`, stroke: o.stroke ? '#000' : 'none', 'stroke-width': o.sw || 1 }),
    dots: (x, y, w, h) => add('rect', { x, y, width: w, height: h, fill: 'url(#dt)', stroke: 'none' }),
    white: (x, y, w, h) => add('rect', { x, y, width: w, height: h, fill: '#fff', stroke: 'none' }),
    room: (x, y, w, h, sw = 2.4) => add('rect', { x, y, width: w, height: h, 'stroke-width': sw, fill: 'none' }),
    // door in a wall: horizontal wall ('h') at y between x..x+len, swing +1 down / -1 up; vertical wall ('v') at x between y..y+len, swing +1 right / -1 left
    door(x, y, len, dir = 'h', swing = 1) {
      if (dir === 'h') { L.white(x, y - 2.5, len, 5); L.line(x, y, x, y + swing * len, 1); L.path(`M${x} ${y + swing * len} A${len} ${len} 0 0 ${swing > 0 ? 0 : 1} ${x + len} ${y}`, .7); }
      else { L.white(x - 2.5, y, 5, len); L.line(x, y, x + swing * len, y, 1); L.path(`M${x + swing * len} ${y} A${len} ${len} 0 0 ${swing > 0 ? 1 : 0} ${x} ${y + len}`, .7); }
    },
    gap(x, y, len, dir = 'h') { if (dir === 'h') L.white(x, y - 2.5, len, 5); else L.white(x - 2.5, y, 5, len); },
    win(x, y, len, dir = 'h') { if (dir === 'h') { L.white(x, y - 2.5, len, 5); L.line(x, y - 2, x + len, y - 2, .8); L.line(x, y + 2, x + len, y + 2, .8); L.line(x, y - 2.5, x, y + 2.5, 1); L.line(x + len, y - 2.5, x + len, y + 2.5, 1); }
      else { L.white(x - 2.5, y, 5, len); L.line(x - 2, y, x - 2, y + len, .8); L.line(x + 2, y, x + 2, y + len, .8); L.line(x - 2.5, y, x + 2.5, y, 1); L.line(x - 2.5, y + len, x + 2.5, y + len, 1); } },
    text(x, y, s, o = {}) { const t = el('text', { x, y, 'font-size': o.size || 13, 'text-anchor': o.a || 'middle', 'font-family': o.f || 'Architects Daughter', ...(o.rot ? { transform: `rotate(${o.rot} ${x} ${y})` } : {}), ...(o.bold ? { 'font-weight': 700, stroke: '#000', 'stroke-width': .35 } : {}) });
      String(s).split('\n').forEach((ln, i) => { const sp = el('tspan', { x, dy: i ? (o.size || 13) * 1.2 : 0 }); sp.textContent = ln; t.append(sp); }); tg.append(t); return t; },
    label(px, py, tx, ty, s, o = {}) { L.circle(px, py, 1.6, 1, { fill: '#000' }); L.path(`M${px} ${py} L${tx} ${ty}`, .7); L.text(tx + (o.a === 'end' ? -4 : o.a === 'middle' ? 0 : 4), ty + (o.dy ?? 4), s, { size: o.size || 12, a: o.a || 'start' }); },
    arrow(x1, y1, x2, y2, w = 1.2, o = {}) { const d = o.c ? `M${x1} ${y1} Q${o.c[0]} ${o.c[1]} ${x2} ${y2}` : `M${x1} ${y1} L${x2} ${y2}`; return L.path(d, w, { 'marker-end': 'url(#ar)', ...(o.dash ? { 'stroke-dasharray': o.dash } : {}) }); },
    // furniture / symbols (plan)
    bed(x, y, w, h) { L.rect(x, y, w, h, 1); L.rect(x + 3, y + 3, w - 6, h * .18, .8); L.line(x, y + h * .3, x + w, y + h * .3, .7); },
    charpai(x, y, w, h) { L.rect(x, y, w, h, 1); for (let i = 1; i < 5; i++) { L.line(x + w * i / 5, y, x + w * i / 5, y + h, .4); } for (let i = 1; i < 3; i++) L.line(x, y + h * i / 3, x + w, y + h * i / 3, .4); },
    counter(x, y, w, h) { L.rect(x, y, w, h, 1); },
    stove(x, y) { L.circle(x, y, 3.4, .8); L.circle(x + 9, y, 3.4, .8); },
    wc(x, y) { L.rect(x - 5, y - 9, 10, 4, .8); L.path(`M${x - 5} ${y - 5} Q${x - 6} ${y + 7} ${x} ${y + 8} Q${x + 6} ${y + 7} ${x + 5} ${y - 5}`, .8); },
    stair(x, y, w, h, n = 7, vertical = true) { L.rect(x, y, w, h, 1); for (let i = 1; i < n; i++) vertical ? L.line(x, y + h * i / n, x + w, y + h * i / n, .6) : L.line(x + w * i / n, y, x + w * i / n, y + h, .6); vertical ? L.arrow(x + w / 2, y + h - 3, x + w / 2, y + 5, .8) : L.arrow(x + 3, y + h / 2, x + w - 5, y + h / 2, .8); },
    table(x, y, w, h) { L.rect(x, y, w, h, 1); },
    chair(x, y, s = 7) { L.rect(x - s / 2, y - s / 2, s, s, .8); },
    sew(x, y) { L.rect(x, y, 26, 14, 1); L.path(`M${x + 6} ${y + 11} V${y + 4} H${x + 18} V${y + 8}`, 1); L.chair(x + 13, y + 22, 8); },
    shelf(x, y, w, h, n = 4, vertical = false) { L.rect(x, y, w, h, 1); for (let i = 1; i < n; i++) vertical ? L.line(x + w * i / n, y, x + w * i / n, y + h, .6) : L.line(x, y + h * i / n, x + w, y + h * i / n, .6); },
    tree(x, y, r = 12) { let d = ''; for (let i = 0; i <= 14; i++) { const a = i / 14 * Math.PI * 2, rr = r * (i % 2 ? .82 : 1.05); d += (i ? 'L' : 'M') + (x + Math.cos(a) * rr).toFixed(1) + ' ' + (y + Math.sin(a) * rr).toFixed(1); } L.path(d + 'Z', .9); L.circle(x, y, 1.4, .8); },
    top(x, y, r = 5) { L.circle(x, y, r, 1); L.circle(x, y, r * .45, .8, { fill: '#000' }); }, // person in plan
    // standing figure in section/elevation (feet at y)
    fig(x, y, h = 34, o = {}) { const hr = h * .1; L.circle(x, y - h + hr, hr, 1);
      L.line(x, y - h + 2 * hr, x, y - h * .45, 1.1); L.line(x, y - h * .45, x - h * .12, y, 1.1); L.line(x, y - h * .45, x + h * .12, y, 1.1);
      if (o.arm === 'up') { L.line(x, y - h * .72, x - h * .2, y - h * .9, 1); L.line(x, y - h * .72, x + h * .2, y - h * .9, 1); }
      else { L.line(x, y - h * .72, x - h * .16, y - h * .48, 1); L.line(x, y - h * .72, x + h * .16, y - h * .48, 1); }
      if (o.dress) L.path(`M${x - h * .05} ${y - h * .72} L${x - h * .16} ${y - h * .2} H${x + h * .16} L${x + h * .05} ${y - h * .72}`, 1); },
    sit(x, y, h = 30) { const hr = h * .1; L.circle(x, y - h + hr, hr, 1); L.line(x, y - h + 2 * hr, x, y - h * .4, 1.1); L.line(x, y - h * .4, x + h * .3, y - h * .4, 1.1); L.line(x + h * .3, y - h * .4, x + h * .3, y, 1.1); L.line(x, y - h * .7, x + h * .22, y - h * .5, 1); },
    ground(x1, x2, y) { L.line(x1, y, x2, y, 1.6); for (let x = x1 + 4; x < x2; x += 9) L.line(x, y + 1, x - 5, y + 7, .6); },
    // simple iso box (line drawing): origin ox,oy; unit k
    iso(ox, oy, k, x, y, z, w, d, h, o = {}) { const P = (a, b, c) => [ox + (a - b) * .866 * k, oy + (a + b) * .5 * k - c * k];
      const at = { ...(o.dash ? { 'stroke-dasharray': '4 3' } : {}) }, sw = o.dash ? .9 : 1.3, fill = o.dash ? 'none' : '#fff';
      L.poly([P(x + w, y, z), P(x + w, y + d, z), P(x + w, y + d, z + h), P(x + w, y, z + h)], sw, { fill: o.dash ? 'none' : (o.shade ? 'url(#h)' : '#fff'), ...at });
      L.poly([P(x, y + d, z), P(x + w, y + d, z), P(x + w, y + d, z + h), P(x, y + d, z + h)], sw, { fill, ...at });
      L.poly([P(x, y, z + h), P(x + w, y, z + h), P(x + w, y + d, z + h), P(x, y + d, z + h)], sw, { fill, ...at });
      return P; },
    numc(x, y, n, r = 13) { L.circle(x, y, r, 1.4, { fill: '#fff' }); L.text(x, y + 5, n, { size: 14, bold: 1 }); },
    box(x, y, w, h, s, o = {}) { L.rect(x, y, w, h, o.sw || 1.3, { fill: '#fff', ...(o.dash ? { 'stroke-dasharray': '5 3' } : {}) }); if (s) L.text(x + w / 2, y + h / 2 + (o.size || 13) * .35 - (String(s).split('\n').length - 1) * (o.size || 13) * .6, s, { size: o.size || 13 }); },
    heading(x, y, n, s, w = 300) { L.numc(x + 13, y - 6, n); L.text(x + 34, y, s, { size: 19, a: 'start', bold: 1 }); L.line(x + 34, y + 7, x + w, y + 7, 1.4); L.line(x + 34, y + 10, x + w * .6, y + 10, .6); },
    root, g, tg
  };
  return L;
}

function sheetDefs() {
  const s = el('svg', { width: 0, height: 0, style: 'position:absolute' });
  s.innerHTML = `<defs>
   <filter id="pencil" filterUnits="userSpaceOnUse" x="-50" y="-50" width="3000" height="3000">
    <feTurbulence type="fractalNoise" baseFrequency="0.035" numOctaves="2" seed="4" result="n"/>
    <feDisplacementMap in="SourceGraphic" in2="n" scale="2.2" xChannelSelector="R" yChannelSelector="G"/>
   </filter>
   <marker id="ar" viewBox="0 0 10 10" refX="8.5" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 1.5 L9 5 L0 8.5" fill="none" stroke="#000" stroke-width="1.4" stroke-linecap="round" stroke-linejoin="round"/></marker>
   <pattern id="h" width="6" height="6" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><line x1="0" y1="0" x2="0" y2="6" stroke="#000" stroke-width=".45"/></pattern>
   <pattern id="hd" width="3.5" height="3.5" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><line x1="0" y1="0" x2="0" y2="3.5" stroke="#000" stroke-width=".5"/></pattern>
   <pattern id="dt" width="7" height="7" patternUnits="userSpaceOnUse"><circle cx="2" cy="2" r=".6" fill="#000"/><circle cx="5.5" cy="5.5" r=".6" fill="#000"/></pattern>
  </defs>`;
  document.body.prepend(s);
}

// Sheet frame: title, sheet number, footer
function frame(svg, title, sub, num) {
  const L = K(svg);
  L.rect(20, 20, 1547, 1083, 1.4);
  L.text(48, 72, title, { size: 36, a: 'start', bold: 1 });
  L.line(48, 84, 48 + title.length * 17.5, 84, 1.6); L.line(48, 88, 48 + title.length * 10, 88, .7);
  L.text(48, 112, sub, { size: 14, a: 'start' });
  L.text(1539, 64, `SHEET ${num} / 03`, { size: 15, a: 'end', bold: 1 });
  L.text(1539, 86, 'Low-income housing society · Khokhar Town, Lahore', { size: 13, a: 'end' });
  L.text(1539, 104, 'based on household user studies + proposed masterplan', { size: 13, a: 'end' });
  L.line(20, 1066, 1567, 1066, 1);
  L.text(48, 1090, 'HOUSING MODEL  ·  analytical sketches  ·  not to scale', { size: 12, a: 'start' });
  L.text(1539, 1090, 'Proposed design concept', { size: 12, a: 'end' });
  return L;
}
