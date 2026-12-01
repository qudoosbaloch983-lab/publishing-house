// Isometric sketch engine: scenes are built in world units (metres-ish), then fitted into a screen rect.
const NS = 'http://www.w3.org/2000/svg', C = Math.cos(Math.PI / 6), S = 0.5;
const STY = {
  solid: { t: '#FBF8F2', l: '#E6E0D5', r: '#D2CABD', s: '#2A2927', w: 1 },
  terra: { t: '#F2DFD3', l: '#DDB49F', r: '#C98A6E', s: '#2A2927', w: 1 },
  dark:  { t: '#D9D2C6', l: '#BDB5A8', r: '#A69E91', s: '#2A2927', w: 1 },
  dash:  { t: 'none', l: 'none', r: 'none', s: '#A9583A', w: 1, d: '3 2.4' },
  ghost: { t: 'none', l: 'none', r: 'none', s: '#B5AEA3', w: .7, d: '2 2.2' }
};
function el(tag, a) { const e = document.createElementNS(NS, tag); for (const k in a) e.setAttribute(k, a[k]); return e; }

function Scene() {
  const items = [], wp = []; let P;
  const reg = (...p) => p.forEach(q => wp.push([q[0], q[1], q[2] || 0]));
  const pts = a => a.map(q => P(q[0], q[1], q[2] || 0).map(v => v.toFixed(1)).join(',')).join(' ');
  const api = {
    box(x, y, z, w, d, h, st = 'solid', o = {}) {
      reg([x, y, z], [x + w, y + d, z + h], [x + w, y, z + h], [x, y + d, z]);
      items.push({ o: (o.order ?? (x + w / 2 + y + d / 2 + (z + h / 2) * 0.9)), f: () => {
        const s = STY[st], g = el('g', {}), a = { stroke: s.s, 'stroke-width': s.w, 'stroke-linejoin': 'round' };
        if (s.d) a['stroke-dasharray'] = s.d;
        g.append(el('polygon', { points: pts([[x + w, y, z], [x + w, y + d, z], [x + w, y + d, z + h], [x + w, y, z + h]]), fill: s.r, ...a }));
        g.append(el('polygon', { points: pts([[x, y + d, z], [x + w, y + d, z], [x + w, y + d, z + h], [x, y + d, z + h]]), fill: s.l, ...a }));
        g.append(el('polygon', { points: pts([[x, y, z + h], [x + w, y, z + h], [x + w, y + d, z + h], [x, y + d, z + h]]), fill: s.t, ...a }));
        if (o.shutter) for (let i = 1; i < o.shutter; i++) { const xx = x + w * i / o.shutter;
          g.append(el('polyline', { points: pts([[xx, y + d, z], [xx, y + d, z + h * .78]]), stroke: '#2A2927', 'stroke-width': .5 })); }
        if (o.shutter) g.append(el('polyline', { points: pts([[x, y + d, z + h * .78], [x + w, y + d, z + h * .78]]), stroke: '#2A2927', 'stroke-width': .7 }));
        if (o.win) g.append(el('polygon', { points: pts([[x + w * .3, y + d, z + h * .35], [x + w * .7, y + d, z + h * .35], [x + w * .7, y + d, z + h * .75], [x + w * .3, y + d, z + h * .75]]), fill: '#F3EFE7', stroke: '#2A2927', 'stroke-width': .6 }));
        if (o.side) g.append(el('polygon', { points: pts([[x + w, y + d * .3, z + h * .35], [x + w, y + d * .7, z + h * .35], [x + w, y + d * .7, z + h * .75], [x + w, y + d * .3, z + h * .75]]), fill: '#F3EFE7', stroke: '#2A2927', 'stroke-width': .6 }));
        if (o.jali) g.append(el('polygon', { points: pts([[x + w * .15, y + d, z + h * .2], [x + w * .85, y + d, z + h * .2], [x + w * .85, y + d, z + h * .85], [x + w * .15, y + d, z + h * .85]]), fill: 'url(#hk)', stroke: '#2A2927', 'stroke-width': .6 }));
        if (o.door) g.append(el('polygon', { points: pts([[x + w * .62, y + d, z], [x + w * .86, y + d, z], [x + w * .86, y + d, z + h * .7], [x + w * .62, y + d, z + h * .7]]), fill: '#5F5B55', stroke: '#2A2927', 'stroke-width': .6 }));
        return g; } });
    },
    ground(poly, fill = 'url(#hk)', stroke = '#8E887F', o = -1e4, dash) {
      reg(...poly);
      items.push({ o, f: () => el('polygon', { points: pts(poly), fill, stroke, 'stroke-width': .7, ...(dash ? { 'stroke-dasharray': dash } : {}) }) });
    },
    line(a, b, c = '#2A2927', w = 1, o = 1e5, dash, mk) {
      reg(a, b);
      items.push({ o, f: () => el('polyline', { points: pts([a, b]), fill: 'none', stroke: c, 'stroke-width': w, ...(dash ? { 'stroke-dasharray': dash } : {}), ...(mk ? { 'marker-end': 'url(#' + mk + ')' } : {}) }) });
    },
    tree(x, y, r = 1) {
      reg([x - r, y, 0], [x, y, r * 2.6]);
      items.push({ o: x + y + .5, f: () => { const g = el('g', {}), [a, b] = P(x, y, 0), [, t] = P(x, y, r * 1.6);
        g.append(el('line', { x1: a, y1: b, x2: a, y2: t, stroke: '#2A2927', 'stroke-width': .8 }));
        g.append(el('circle', { cx: a, cy: t - (b - t) * .35, r: (b - t) * .55, fill: 'rgba(243,239,231,.7)', stroke: '#2A2927', 'stroke-width': .8 })); return g; } });
    },
    person(x, y, c = '#2A2927') {
      items.push({ o: x + y + .6, f: () => { const g = el('g', {}), [a, b] = P(x, y, 0), [, t] = P(x, y, 1.7), h = b - t;
        g.append(el('circle', { cx: a, cy: t + h * .12, r: h * .12, fill: c }));
        g.append(el('rect', { x: a - h * .11, y: t + h * .27, width: h * .22, height: h * .73, rx: h * .08, fill: c })); return g; } });
    },
    label(pt, dx, dy, txt, col = '#2A2927') {
      items.push({ o: 1e6, f: () => { const g = el('g', {}), [a, b] = P(...pt), r = dx >= 0;
        g.append(el('circle', { cx: a, cy: b, r: 1.7, fill: col }));
        g.append(el('path', { d: `M${a} ${b} L${a + dx} ${b + dy} h${r ? 6 : -6}`, fill: 'none', stroke: col, 'stroke-width': .6 }));
        const t = el('text', { x: a + dx + (r ? 8 : -8), y: b + dy + 2.6, 'font-size': 7.6, 'font-weight': 500, fill: col, 'text-anchor': r ? 'start' : 'end', 'letter-spacing': '.04em' });
        t.textContent = txt; g.append(t); return g; } });
    },
    text(pt, dx, dy, txt, o = {}) {
      items.push({ o: 1e6, f: () => { const [a, b] = P(...pt);
        const t = el('text', { x: a + dx, y: b + dy, 'font-size': o.size || 8, 'font-weight': o.w || 500, fill: o.c || '#2A2927', 'text-anchor': o.a || 'middle', 'letter-spacing': '.06em' });
        t.textContent = txt; return t; } });
    },
    bounds() { const u = wp.map(q => [(q[0] - q[1]) * C, (q[0] + q[1]) * S - q[2]]);
      const xs = u.map(v => v[0]), ys = u.map(v => v[1]);
      return { x0: Math.min(...xs), x1: Math.max(...xs), y0: Math.min(...ys), y1: Math.max(...ys) }; },
    fitK(rect) { const b = api.bounds(); return Math.min(rect.w / (b.x1 - b.x0), rect.h / (b.y1 - b.y0)); },
    draw(svg, rect, k) {
      const b = api.bounds(); k = k || api.fitK(rect);
      const ox = rect.x + (rect.w - (b.x1 - b.x0) * k) / 2 - b.x0 * k;
      const oy = rect.y + rect.h - b.y1 * k; // sit scenes on a common baseline
      P = (x, y, z = 0) => [ox + (x - y) * C * k, oy + (x + y) * S * k - z * k];
      const g = el('g', {}); svg.append(g);
      items.sort((a, c) => a.o - c.o).forEach(i => g.append(i.f()));
      return api;
    },
    get P() { return P; }
  };
  return api;
}
function svgText(svg, x, y, txt, o = {}) { const t = el('text', { x, y, 'font-size': o.size || 8, 'font-weight': o.w || 500, fill: o.c || '#2A2927', 'text-anchor': o.a || 'middle', 'letter-spacing': '.06em' }); t.textContent = txt; svg.append(t); }
function svgArrow(svg, x1, y1, x2, y2, c = '#A9583A') { svg.append(el('path', { d: `M${x1} ${y1} L${x2} ${y2}`, stroke: c, 'stroke-width': 1.1, fill: 'none', 'marker-end': 'url(#a)' })); }

function dot(svg, A, pt, n, dx = 0, dy = 0) { const [a, b] = A.P(...pt);
  if (dx || dy) svg.append(el('path', { d: `M${a} ${b} L${a + dx} ${b + dy}`, stroke: '#A9583A', 'stroke-width': .7 }));
  svg.append(el('circle', { cx: a, cy: b, r: 1.6, fill: '#A9583A' }));
  svg.append(el('circle', { cx: a + dx, cy: b + dy, r: 7, fill: '#A9583A', stroke: '#F3EFE7', 'stroke-width': 1.2 }));
  svgText(svg, a + dx, b + dy + 2.6, n, { size: 7.4, c: '#F3EFE7' }); }
const W = 4.5, D = 10, F = 3; // narrow row-house plot (approx. 2.5–4 marla), floor height
function lead(svg, A, pt, dx, dy, txt, c = '#2A2927') { const [a, b] = A.P(...pt), r = dx >= 0;
  svg.append(el('circle', { cx: a, cy: b, r: 1.8, fill: c }));
  svg.append(el('path', { d: `M${a} ${b} l${dx} ${dy} h${r ? 6 : -6}`, stroke: c, fill: 'none', 'stroke-width': .7 }));
  svgText(svg, a + dx + (r ? 9 : -9), b + dy + 3, txt, { size: 9, c, a: r ? 'start' : 'end' }); }

// 01 INCREMENTAL — one plot, three stages
(function () {
  const svg = document.getElementById('s1');
  const stage = n => { const A = Scene();
    A.ground([[0, 0], [W, 0], [W, D], [0, D]]);
    for (let f = 0; f < 3; f++) { A.box(0, 0, f * F, W, 3.2, F, 'ghost', { order: -100 }); A.box(0, 6.4, f * F, W, 3.6, F, 'ghost', { order: -99 }); }
    A.box(0, 0, 0, W, 3.2, F, 'terra');
    if (n >= 2) A.box(0, 6.4, 0, W, 3.6, F, 'solid', { win: 1, door: 1 });
    if (n >= 3) { A.box(0, 0, F, W, 3.2, F, 'solid', { side: 1 }); A.box(0, 6.4, F, W, 3.6, F, 'solid', { win: 1 }); }
    return A; };
  const sc = [stage(1), stage(2), stage(3)], rects = [0, 1, 2].map(i => ({ x: i * 148, y: 10, w: 136, h: 236 }));
  const k = Math.min(...sc.map((s, i) => s.fitK(rects[i]))); sc.forEach((s, i) => s.draw(svg, rects[i], k));
  ['CORE', '+ ROOM', '+ FLOOR'].forEach((t, i) => svgText(svg, i * 148 + 68, 274, `${i + 1} · ${t}`, { size: 10, c: i ? '#A9583A' : '#2A2927' }));
  svgArrow(svg, 112, 270, 168, 270); svgArrow(svg, 260, 270, 316, 270);
})();

// 02 LIVE-WORK — cutaway of one house: the work room is a room of the home, off the sehan
(function () {
  const svg = document.getElementById('s2'), A = Scene(), X = 6, Y = 10, H = 2.6, h = .8, t = .22;
  const fl = (x0, y0, x1, y1, fill, stroke = '#8E887F') => A.ground([[x0, y0], [x1, y0], [x1, y1], [x0, y1]], fill, stroke, -5e3);
  fl(0, 0, X, Y, '#FBF8F2', '#2A2927');
  fl(0, 7, 3.4, Y, '#E7C2AE', '#A9583A');          // work room
  fl(0, 4, X, 7, 'url(#ht)', '#C98A6E');           // sehan
  const wx = (x0, x1, y, ht) => A.box(x0, y - t / 2, 0, x1 - x0, t, ht, 'solid');
  const wy = (y0, y1, x, ht) => A.box(x - t / 2, y0, 0, t, y1 - y0, ht, 'solid');
  wx(0, X, 0, H); wy(0, Y, 0, H);                  // back + left walls (full height)
  wx(0, 1.2, 4, H); wx(2.2, 3.4, 4, H); wx(3.4, 4.4, 4, H); wx(5.3, X, 4, H); wy(0, 4, 3.4, H);   // rear rooms
  wx(0, .9, 7, h); wx(2.1, 3.4, 7, h); wx(3.4, 4.2, 7, h); wx(5.2, X, 7, h); wy(7, Y, 3.4, h);     // front rooms (cut low)
  wy(0, Y, X, h); wx(0, 3.4, Y, h); wx(3.4, 4.2, Y, h); wx(5.2, X, Y, h);                          // right + front (cut low)
  A.box(.5, 8.6, 0, 1.2, .6, .75, 'terra'); A.person(1.1, 8.1, '#A9583A');                          // sewing table + worker
  A.box(.3, .3, 0, 1.6, 2.2, .45, 'solid'); A.box(4.4, .25, 0, 1.4, .6, .9, 'solid');              // bed, kitchen counter
  A.person(3.2, 5.6); A.tree(4.9, 5.4, .55);
  A.draw(svg, { x: 40, y: 18, w: 360, h: 246 });
  lead(svg, A, [2.4, 9.4, 0], -40, 34, 'WORK ROOM · off the sehan', '#A9583A');
  lead(svg, A, [5.2, 5.6, 0], 30, 10, 'SEHAN');
  lead(svg, A, [1.6, 1.6, .45], -26, -30, 'BEDROOM');
  lead(svg, A, [5, .6, .9], 18, -30, 'KITCHEN');
  lead(svg, A, [4.7, 8.6, 0], 34, 34, 'LIVING + ENTRY');
  svgText(svg, 220, 286, 'tailoring · repair · small business — inside the house', { size: 8.4, c: '#5F5B55', w: 400 });
})();

// 03 FLEXIBLE — one frame, three family types
(function () {
  const svg = document.getElementById('s3');
  const cfg = [[['solid', 'solid'], ['solid', null]], [['solid', 'solid'], ['terra', 'terra']], [['solid', 'solid'], ['terra', 'terra'], ['dark', 'dark']]];
  const sc = cfg.map((c, ci) => { const A = Scene();
    A.ground([[0, 0], [W, 0], [W, D], [0, D]]);
    for (let f = 0; f < 3; f++) { A.box(0, 0, f * F, W, 3.4, F, 'ghost', { order: -100 }); A.box(0, 6.4, f * F, W, 3.6, F, 'ghost', { order: -99 }); }
    c.forEach((p, lv) => { if (p[0]) A.box(0, 0, lv * F, W, 3.4, F, p[0], { side: 1 }); if (p[1]) A.box(0, 6.4, lv * F, W, 3.6, F, p[1], lv ? { win: 1 } : { win: 1, door: 1 }); });
    return A; });
  const rects = [0, 1, 2].map(i => ({ x: i * 148, y: 10, w: 136, h: 236 }));
  const k = Math.min(...sc.map((s, i) => s.fitK(rects[i]))); sc.forEach((s, i) => s.draw(svg, rects[i], k));
  ['NUCLEAR', 'JOINT', 'MULTI-GENERATION'].forEach((t, i) => svgText(svg, i * 148 + 68, 274, t, { size: 10, c: i ? '#A9583A' : '#2A2927' }));
})();

// 04 COMMUNITY — houses around a shared chowk
(function () {
  const svg = document.getElementById('s4'), A = Scene(), w = 3.6, d = 7, f = 2.6, fr = 2.6, R = d - fr, c0 = d + .6, c1 = d + 9;
  A.ground([[-1, c0], [5 * w + 1, c0], [5 * w + 1, c1], [-1, c1]], '#F2DFD3', '#C98A6E', -9e3);
  const h = [2, 3, 2, 2, 3];
  for (let i = 0; i < 5; i++) { const x = i * w;
    A.box(x, 0, 0, w, R, f, 'solid'); A.box(x, R, 0, w, fr, f, 'solid', { win: 1, door: 1 });
    for (let k = 1; k < h[i]; k++) { A.box(x, 0, k * f, w, R, f, 'solid', { side: i === 4 }); A.box(x, R, k * f, w, fr, f, 'solid', { win: 1, side: i === 4 }); } }
  for (let j = 0; j < 2; j++) { A.box(-7, c0 + j * w * 1.1, 0, 6, w * 1.1, f, 'solid', { side: 1 }); A.box(-7, c0 + j * w * 1.1, f, 6, w * 1.1, f, 'solid', { side: 1 }); }
  A.box(-7, c0 + 2.2 * w, 0, 6, 2.6, f, 'terra', { side: 1 });
  A.tree(5.4, c0 + 4.6, 1.2); A.tree(11.8, c0 + 6, 1);
  A.person(7.4, c0 + 2.4); A.person(8.2, c0 + 2.9, '#A9583A'); A.person(8.9, c0 + 2.1); A.person(3.4, c0 + 6.4);
  A.draw(svg, { x: 10, y: 20, w: 420, h: 236 });
  lead(svg, A, [12, c0 + 5, 0], 30, 30, 'SHARED CHOWK', '#A9583A');
  lead(svg, A, [-4, c0 + 2.2 * w + 2.6, f * .5], 14, 52, 'COMMUNITY ROOM', '#A9583A');
})();
