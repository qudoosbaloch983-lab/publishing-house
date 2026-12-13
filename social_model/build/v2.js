// SOCIAL MODEL — integrated single-diagram sheet (A3 landscape)
const fs = require('fs');
const path = require('path');
const lib = require('./lib');
const { S, C, f, T, L, R, P, PG, CI, defs, fig, isoP, isoBox, isoOpen } = lib;

// ---------------- palette (user reference) ----------------
const K = {
  rose: '#B57D77', grey: '#B0AFAB', terra: '#C47765', peach: '#E8B39B',
  // tints / shades of the same four hues
  roseL: '#D6B3AE', roseXL: '#EFE2DF', terraL: '#E0AC9E', terraD: '#A9604F',
  peachL: '#F4D9CC', greyL: '#D3D2CF', greyXL: '#E6E4E1',
  paper: '#F5F2EF', paper2: '#ECE7E3', ink: '#3A3230', ink2: '#6B605D', ink3: '#A0938F',
};
Object.assign(C, {
  paper: K.paper, paper2: K.paper2, ink: K.ink, ink2: K.ink2, ink3: K.ink3,
  grey: K.greyL, lgrey: K.terraL,
  sand: K.roseL, sandL: K.roseXL, sandD: K.rose,
  olive: K.terra, oliveM: '#D29A83', oliveL: K.peach, oliveXL: K.peachL,
});

const W = 1600, H = 1131;
const { p1, p2, p3, p4 } = require('./panels');

// ---------------- helpers ----------------
let clipN = 0;
function crop(content, rx, ry, rw, rh, X, Y, s) {
  const id = `cp${clipN++}`;
  return `<clipPath id="${id}"><rect x="${rx}" y="${ry}" width="${rw}" height="${rh}"/></clipPath>` +
    `<g transform="translate(${f(X)},${f(Y)}) scale(${s}) translate(${-rx},${-ry})"><g clip-path="url(#${id})">${content}</g></g>`;
}
const map = (X, Y, s, rx, ry) => (lx, ly) => [X + (lx - rx) * s, Y + (ly - ry) * s];
const t = (x, y, str, o = {}) => T(x, y, str, { force: true, ...o });
const lbl = (x, y, s, o = {}) => t(x, y, s, { size: 8.5, fill: K.ink2, style: 'italic', ...o });
const caps = (x, y, s, o = {}) => t(x, y, s, { size: 8, weight: 600, ls: 1.2, fill: K.ink, ...o });
function head(x, y, num, title, o = {}) {
  const a = o.anchor || 'start';
  if (a === 'middle') {
    return t(x - 6, y, num, { font: 'head', size: 40, weight: 300, fill: K.terra, anchor: 'end' }) +
      t(x + 2, y - 12, title, { font: 'head', size: 15, weight: 500, ls: 2.4 }) +
      (o.sub ? t(x + 3, y + 2, o.sub, { size: 8, weight: 600, ls: 1.6, fill: K.terra }) : '');
  }
  return t(x - 2, y, num, { font: 'head', size: 40, weight: 300, fill: K.terra }) +
    t(x + 52, y - 12, title, { font: 'head', size: 15, weight: 500, ls: 2.4 }) +
    (o.sub ? t(x + 53, y + 2, o.sub, { size: 8, weight: 600, ls: 1.6, fill: K.terra }) : '');
}
function pinLead(x1, y1, x2, y2, o = {}) {
  const mx = o.mx ?? (x1 + x2) / 2;
  return P(`M${f(x1)},${f(y1)} C${f(mx)},${f(y1)} ${f(mx)},${f(y2)} ${f(x2)},${f(y2)}`, { c: K.terra, w: 0.9, dash: '1.5 3', lc: 'round' }) +
    CI(x1, y1, 2.2, { fill: K.terra }) + CI(x2, y2, 2.2, { fill: K.terra });
}

// ======================================================================
// 06 — CENTRAL NEIGHBOURHOOD AXONOMETRIC + COMMUNITY RING
// ======================================================================
function centre() {
  const k = 7.5, cx = 800, cy = 440;
  const I = isoP(cx, cy - 20 * k, k);
  let s = '';
  // soft backdrop
  s += `<ellipse cx="${cx}" cy="${cy + 8}" rx="318" ry="236" fill="${K.peachL}" opacity="0.45"/>`;
  // shadow under slab
  s += PG([I(-1, -1, -1.4), I(41, -1, -1.4), I(41, 41, -1.4), I(-1, 41, -1.4)].map((p) => [p[0] + 10, p[1] + 12]), { fill: K.ink, op: 0.08 });
  // slab
  s += isoBox(I, -1, -1, -1.4, 42, 42, 1.4, { top: '#EEEAE6', left: K.greyL, right: K.grey, c: K.ink, w: 1 });
  // streets + plaza
  const quad = (x0, y0, x1, y1, o) => PG([I(x0, y0, 0), I(x1, y0, 0), I(x1, y1, 0), I(x0, y1, 0)], o);
  s += quad(-1, 18.2, 41, 21.8, { fill: K.greyL }) + quad(18.2, -1, 21.8, 41, { fill: K.greyL });
  s += quad(14, 14, 26, 26, { fill: K.peachL, c: K.ink2, w: 0.5 });
  // street centre lines
  s += L(...I(-1, 20, 0), ...I(13.6, 20, 0), { w: 0.5, c: K.paper, dash: '3 3' }) + L(...I(26.4, 20, 0), ...I(41, 20, 0), { w: 0.5, c: K.paper, dash: '3 3' });
  s += L(...I(20, -1, 0), ...I(20, 13.6, 0), { w: 0.5, c: K.paper, dash: '3 3' }) + L(...I(20, 26.4, 0), ...I(20, 41, 0), { w: 0.5, c: K.paper, dash: '3 3' });

  const items = []; // {key, draw, shadow}
  const house = { top: K.roseXL, left: K.roseL, right: K.rose, c: K.ink, w: 0.8 };
  const shop = { top: '#F2D6CC', left: K.terraL, right: K.terra, c: K.ink, w: 0.8 };
  const tail = { top: K.peach, left: '#D58E7B', right: K.terraD, c: K.ink, w: 1 };
  const fut = { top: 'none', left: 'none', right: 'none', c: K.ink2, w: 0.6, dash: '2.5 2' };
  const box = (x, y, z, dx, dy, dz, st, extra = '') => items.push({
    key: x + y + (dx + dy) * 0.5, z,
    shadow: z === 0 ? PG([I(x, y, 0), I(x + dx, y, 0), I(x + dx, y + dy + dz * 0.55, 0), I(x, y + dy + dz * 0.55, 0)], { fill: K.ink, op: 0.1 }) : '',
    draw: () => isoBox(I, x, y, z, dx, dy, dz, st) + extra,
  });
  const person = (x, y, g, o = {}) => items.push({
    key: x + y + 0.01, z: 0,
    draw: () => { const p = I(x, y, 0); return fig(p[0], p[1], o.h || 8, { g, dir: o.dir || 1, arms: o.arms || ['down', 'down'], fill: K.ink }); },
  });
  const futures = [];
  // residential cluster: 8 houses around a sehan
  function cluster(a, b, hs, grow) {
    const n = 4.27, d = 3.6, ss = 5.6;
    const H1 = 1.3, H2 = 2.5;
    const hh = (i) => (hs[i] ? H2 : H1);
    const rows = [];
    for (let i = 0; i < 3; i++) rows.push([a + i * n, b, n, d]);
    rows.push([a, b + d, d, ss]); rows.push([a + d + ss, b + d, d, ss]);
    for (let i = 0; i < 3; i++) rows.push([a + i * n, b + d + ss, n, d]);
    // sehan floor
    s += quad(a + d, b + d, a + d + ss, b + d + ss, { fill: K.peach, c: K.ink2, w: 0.5 });
    rows.forEach((r, i) => {
      const z = hh(i);
      const op = isoOpen(I, 'L', r[1] + r[3], r[0] + r[2] * 0.35, 0.25, r[0] + r[2] * 0.55, 1.15, { fill: K.ink2, w: 0.3 }) +
        (r[0] + r[2] > a + 12 ? isoOpen(I, 'R', r[0] + r[2], r[1] + r[3] * 0.35, 0.5, r[1] + r[3] * 0.6, 1.1, { fill: K.paper, w: 0.3 }) : '');
      box(r[0], r[1], 0, r[2], r[3], z, house, op);
      if (grow[i]) futures.push([r[0], r[1], z, r[2], r[3], 1.4]);
    });
    // people in sehan
    person(a + d + 1.2, b + d + 1.4, 'w', { dir: 1, arms: ['down', 'fwd'] });
    person(a + d + 2.0, b + d + 1.6, 'w', { dir: -1, arms: ['down', 'fwd'] });
    person(a + d + 3.3, b + d + 3.0, 'c', { h: 5.5, arms: ['up', 'up'] });
    person(a + d + 2.4, b + d + 3.6, 'cg', { h: 5.2, dir: -1, arms: ['out', 'up'] });
    person(a + d + 3.6, b + d + 1.4, 'm', { dir: -1 });
  }
  const Q = 0.9, Q2 = 26.6;
  cluster(Q, Q, [1, 0, 1, 0, 1, 0, 1, 0], [0, 1, 0, 0, 0, 0, 0, 1]);
  cluster(Q2, Q, [0, 1, 0, 1, 0, 1, 0, 1], [1, 0, 0, 0, 1, 0, 0, 0]);
  cluster(Q, Q2, [1, 0, 0, 1, 0, 1, 0, 0], [0, 1, 0, 0, 0, 0, 1, 0]);
  cluster(Q2, Q2, [0, 1, 1, 0, 0, 0, 1, 1], [1, 0, 0, 1, 0, 0, 0, 0]);
  // market: shops around plaza (openings at the streets)
  const sh = 1.7;
  [[14.4, 14.4, 3.8, 2], [21.8, 14.4, 3.8, 2], [14.4, 23.6, 3.8, 2], [21.8, 23.6, 3.8, 2],
    [14.4, 16.4, 2, 1.8], [23.6, 16.4, 2, 1.8], [23.6, 21.8, 2, 1.8]].forEach((b) => {
    const op = isoOpen(I, 'L', b[1] + b[3], b[0] + 0.3, 0, b[0] + b[2] - 0.3, 1.0, { fill: K.terraD, w: 0.3 }) +
      isoOpen(I, 'R', b[0] + b[2], b[1] + 0.3, 0, b[1] + b[3] - 0.3, 1.0, { fill: K.terraD, w: 0.3 });
    box(b[0], b[1], 0, b[2], b[3], sh, shop, op);
  });
  // tailoring centre (beside the market)
  box(14.4, 21.4, 0, 3.8, 4.2, 2.7, tail,
    isoOpen(I, 'L', 25.6, 14.9, 0.4, 15.9, 1.6, { fill: K.paper, w: 0.4 }) + isoOpen(I, 'L', 25.6, 16.5, 0.4, 17.5, 1.6, { fill: K.paper, w: 0.4 }) +
    isoOpen(I, 'R', 18.2, 22.0, 0, 23.0, 1.6, { fill: K.ink2, w: 0.4 }) + isoOpen(I, 'R', 18.2, 23.6, 0.6, 25.0, 1.6, { fill: K.paper, w: 0.4 }));
  // people: market + streets (neighbourhood interaction)
  [[17.8, 18.0, 'w', 1], [18.6, 17.8, 'm', -1], [21.2, 18.4, 'm', 1], [22.0, 21.6, 'w', -1], [19.4, 22.6, 'c', 1],
    [22.6, 22.4, 'm', -1], [17.4, 20.8, 'w', 1], [16.6, 21.0, 'w', -1]].forEach((p) => person(p[0], p[1], p[2], { dir: p[3], arms: ['down', 'fwd'], h: p[2] === 'c' ? 5.5 : 8 }));
  [[8, 19.6, 'm', 1], [8.8, 20.6, 'w', -1], [31, 19.4, 'w', 1], [31.8, 20.3, 'm', -1], [32.6, 19.8, 'c', -1],
    [20.4, 8, 'w', 1], [19.6, 32, 'm', -1], [20.6, 33, 'w', 1], [36.5, 20.5, 'm', -1]].forEach((p) => person(p[0], p[1], p[2], { dir: p[3], arms: ['down', 'fwd'], h: p[2] === 'c' ? 5.5 : 8 }));

  items.forEach((it) => { if (it.shadow) s += it.shadow; });
  items.sort((a, b) => a.key - b.key || a.z - b.z).forEach((it) => { s += it.draw(); });
  futures.forEach((v) => { s += isoBox(I, ...v, fut); });

  // ---------- community ring (06) ----------
  const rx = 302, ry = 226, ecx = cx, ecy = cy + 4;
  const ang = [-120, -60, 0, 60, 120, 180];
  const nodes = [
    { n: '01', a: ['PRIVATE', 'FAMILY LIFE'], col: K.rose, anc: I(Q + 2.1, Q + 1.8, 2.5), lp: 'top' },
    { n: '02', a: ['SHARED', 'SEHAN'], col: K.peach, anc: I(Q2 + 6.4, Q + 6.4, 0), lp: 'top', tc: K.ink },
    { n: '', a: ['NEIGHBOURHOOD', 'INTERACTION'], col: K.grey, anc: I(31.6, 20, 0), lp: 'bottom', tc: K.ink },
    { n: '03', a: ['COMMERCIAL &', 'ECONOMIC LIFE'], col: K.terra, anc: I(23.7, 25.6, 1.7), lp: 'bottom' },
    { n: '04', a: ["WOMEN'S SKILLS &", 'EMPOWERMENT'], col: K.terraD, anc: I(16.3, 23.5, 2.7), lp: 'bottom' },
    { n: '05', a: ['LONG-TERM', 'COMMUNITY'], col: K.roseL, anc: I(Q + 1.8, Q2 + 6.4, 2.5), lp: 'top', tc: K.ink },
  ];
  const pos = ang.map((a) => [ecx + rx * Math.cos(a * Math.PI / 180), ecy + ry * Math.sin(a * Math.PI / 180)]);
  const links = ['step out', 'meet daily', 'shop & chat', 'local income', 'confidence', 'grow in place'];
  // pins to anchors
  nodes.forEach((nd, i) => {
    s += L(pos[i][0], pos[i][1], nd.anc[0], nd.anc[1], { w: 0.8, c: K.ink2 }) + CI(nd.anc[0], nd.anc[1], 2.6, { fill: K.ink, c: K.paper, w: 0.8 });
  });
  // ring arcs
  const dlt = 8.5;
  for (let i = 0; i < 6; i++) {
    const a1 = (ang[i] + dlt) * Math.PI / 180, a2 = (ang[(i + 1) % 6] + (i === 5 ? 360 : 0) - dlt) * Math.PI / 180;
    const p1 = [ecx + rx * Math.cos(a1), ecy + ry * Math.sin(a1)], p2 = [ecx + rx * Math.cos(a2), ecy + ry * Math.sin(a2)];
    s += P(`M${f(p1[0])},${f(p1[1])} A${rx},${ry} 0 0 1 ${f(p2[0])},${f(p2[1])}`, { c: K.terra, w: 1.6, m: 'ahO', ms: 'ahsO' });
    const am = ((ang[i] + ang[(i + 1) % 6] + (i === 5 ? 360 : 0)) / 2) * Math.PI / 180;
    const lx = ecx + (rx + 16) * Math.cos(am), ly = ecy + (ry + 14) * Math.sin(am);
    const anc = Math.abs(Math.cos(am)) < 0.3 ? 'middle' : Math.cos(am) > 0 ? 'start' : 'end';
    const w = links[i].length * 5 + 8;
    const bx = anc === 'middle' ? lx - w / 2 : anc === 'start' ? lx - 4 : lx - w + 4;
    s += R(bx, ly - 8, w, 12, { fill: K.paper, op: 0.9 });
    s += t(lx, ly + 1.5, links[i], { size: 9, style: 'italic', anchor: anc, fill: K.terraD });
  }
  // markers
  nodes.forEach((nd, i) => {
    const [x, y] = pos[i];
    s += CI(x, y, 15, { fill: nd.col, c: K.ink, w: 1.1 });
    if (nd.n) s += t(x, y + 4, nd.n, { font: 'head', size: 12, weight: 500, anchor: 'middle', fill: nd.tc || K.paper });
    else s += fig(x - 4, y + 8, 14, { g: 'm', fill: K.ink }) + fig(x + 4, y + 8, 13, { g: 'w', fill: K.ink, dir: -1 });
    const ly = nd.lp === 'top' ? y - 30 : y + 26;
    s += caps(x, ly, nd.a[0], { anchor: 'middle', size: 7.5 }) + caps(x, ly + 9.5, nd.a[1], { anchor: 'middle', size: 7.5 });
  });
  return { s, pos };
}

// ======================================================================
// 05 — INCREMENTAL GROWTH (four axonometric stages)
// ======================================================================
function growth(X0, Y0, Wd) {
  let s = '';
  const k = 12.2;
  const built = { top: K.roseXL, left: K.roseL, right: K.rose, c: K.ink, w: 1 };
  const added = { top: K.peachL, left: K.peach, right: K.terra, c: K.ink, w: 1.3 };
  const fut = { top: 'none', left: 'none', right: 'none', c: K.ink3, w: 0.8, dash: '3 2.5', hidden: true };
  const vols = [[0, 0, 0, 4, 4, 2.8], [4, 0, 0, 2.4, 2, 2.8], [4, 2, 0, 2.4, 2, 2.8], [0, 0, 2.8, 4, 4, 2.6], [4, 0, 2.8, 2.4, 4, 2.6]];
  const st = [
    ['b', 'f', 'f', 'f', 'f'], ['b', 'a', 'f', 'f', 'f'], ['b', 'b', 'a', 'f', 'f'], ['b', 'b', 'b', 'a', 'a'],
  ];
  const names = [['STAGE 1', 'initial settlement'], ['STAGE 2', 'family grows'], ['STAGE 3', 'rooms added'], ['STAGE 4', 'upper floor · stable household']];
  const fam = [['m', 'w'], ['m', 'w', 'c', 'cg'], ['m', 'w', 'c', 'cg', 'c'], ['e', 'ew', 'm', 'w', 'c', 'cg']];
  const colW = Wd / 4;
  for (let i = 0; i < 4; i++) {
    const cx = X0 + colW * (i + 0.5);
    const I = isoP(cx - 12, Y0 + 72, k);
    s += PG([I(-0.8, -0.8, 0), I(7.2, -0.8, 0), I(7.2, 4.8, 0), I(-0.8, 4.8, 0)], { fill: K.greyXL, c: K.ink3, w: 0.6, dash: '1 2' });
    const sty = (c) => (c === 'b' ? built : c === 'a' ? added : fut);
    // shadows
    vols.forEach((v, j) => {
      if (st[i][j] !== 'f' && v[2] === 0) s += PG([I(v[0], v[1], 0), I(v[0] + v[3], v[1], 0), I(v[0] + v[3], v[1] + v[4] + 2.2, 0), I(v[0], v[1] + v[4] + 2.2, 0)], { fill: K.ink, op: 0.1 });
    });
    vols.forEach((v, j) => {
      if (st[i][j] === 'f') return;
      s += isoBox(I, ...v, sty(st[i][j]));
      if (j === 0) s += isoOpen(I, 'L', 4, 0.9, 0, 1.8, 2.0, { fill: K.ink2 }) + isoOpen(I, 'L', 4, 2.5, 0.9, 3.4, 1.9, { fill: K.paper }) + (st[i][1] === 'f' ? isoOpen(I, 'R', 4, 1.3, 0.9, 2.7, 1.9, { fill: K.paper }) : '');
      if (j === 1) s += isoOpen(I, 'R', 6.4, 0.5, 0.9, 1.5, 1.9, { fill: K.paper });
      if (j === 2) s += isoOpen(I, 'L', 4, 4.7, 0.9, 5.7, 1.9, { fill: K.paper }) + isoOpen(I, 'R', 6.4, 2.5, 0.9, 3.5, 1.9, { fill: K.paper });
      if (j === 3) s += isoOpen(I, 'L', 4, 0.9, 3.6, 1.8, 4.7, { fill: K.paper }) + isoOpen(I, 'L', 4, 2.5, 3.6, 3.4, 4.7, { fill: K.paper });
      if (j === 4) s += isoOpen(I, 'L', 4, 4.7, 3.6, 5.7, 4.7, { fill: K.paper }) + isoOpen(I, 'R', 6.4, 1.4, 3.6, 2.8, 4.7, { fill: K.paper });
    });
    vols.forEach((v, j) => { if (st[i][j] === 'f') s += isoBox(I, ...v, fut); });
    // family
    const gy = Y0 + 150, n = fam[i].length, sp = 12;
    fam[i].forEach((g, j) => {
      const isC = g === 'c' || g === 'cg';
      s += fig(cx - ((n - 1) * sp) / 2 + j * sp, gy, isC ? (i === 3 ? 13 : 17) : 24, { g, dir: j % 2 ? -1 : 1, arms: g === 'e' ? ['down', 'cane'] : ['down', 'down'] });
    });
    s += L(cx - 48, gy, cx + 48, gy, { w: 0.7, c: K.ink3 });
    s += t(cx, gy + 17, names[i][0], { font: 'head', size: 11, weight: 500, ls: 2, anchor: 'middle' });
    s += lbl(cx, gy + 29, names[i][1], { anchor: 'middle' });
    if (i < 3) s += P(`M${f(cx + colW / 2 - 7)},${Y0 + 66} l7,6 l-7,6`, { c: K.terra, w: 1.8, lj: 'round', lc: 'round' });
  }
  // timeline
  const ty = Y0 + 200;
  s += L(X0 + 6, ty, X0 + Wd - 4, ty, { w: 1, m: 'ah' });
  s += R(X0 + Wd / 2 - 78, ty - 7, 156, 14, { fill: K.paper });
  s += caps(X0 + Wd / 2, ty + 3, 'TIME · FAMILY SIZE · SAVINGS', { anchor: 'middle', fill: K.terra });
  // key
  s += R(X0 + Wd - 182, Y0 - 3, 12, 8, { fill: K.peach, c: K.ink, w: 0.6 }) + lbl(X0 + Wd - 166, Y0 + 4, 'added');
  s += R(X0 + Wd - 128, Y0 - 3, 12, 8, { c: K.ink3, dash: '2 1.5', w: 0.7 }) + lbl(X0 + Wd - 112, Y0 + 4, 'room to grow');
  return s;
}

// ======================================================================
// BOARD
// ======================================================================
function board() {
  let s = R(0, 0, W, H, { fill: K.paper });
  // title
  s += t(38, 74, 'SOCIAL MODEL', { font: 'head', size: 46, weight: 500, ls: 9 });
  s += t(42, 96, 'ONE NEIGHBOURHOOD  ·  SIX STRATEGIES  ·  ONE COMMUNITY', { font: 'mono', size: 9.5, ls: 1.6, fill: K.ink2 });
  // legend
  const lg = [[K.rose, 'HOUSES · PRIVATE'], [K.peach, 'SEHAN · SHARED ACTIVITY'], [K.terra, 'MARKET'], [K.terraD, 'TAILORING CENTRE'], [K.grey, 'STREETS · SECONDARY']];
  let lx = 1562;
  for (let i = lg.length - 1; i >= 0; i--) {
    const w = lg[i][1].length * 5.3 + 22;
    lx -= w;
    s += R(lx, 70, 14, 9, { fill: lg[i][0], c: K.ink, w: 0.6 }) + caps(lx + 19, 78, lg[i][1], { size: 7.5 });
    lx -= 14;
  }
  s += L(38, 112, 1562, 112, { w: 1.4 });

  // ---------- centre 06 ----------
  const { s: cs, pos } = centre();
  s += cs;
  s += head(800, 730, '06', 'COMMUNITY NETWORK', { anchor: 'middle', sub: 'EVERYTHING SUPPORTS EVERYTHING' });

  const s1 = 0.58;
  // ---------- 01 (top-left) ----------
  {
    const X = 38, Y = 128;
    s += head(X, Y + 30, '01', 'FAMILY & PRIVATE LIVING', { sub: 'PRIVACY · INDEPENDENCE · FAMILY BONDS' });
    S.noText = true; const body = p1(); S.noText = false;
    const s1b = 0.6, sy = Y + 50, m = map(X, sy, s1b, 10, 150);
    s += crop(body, 10, 150, 722, 228, X, sy, s1b);
    let q = m(640, 210); s += lbl(q[0] + 4, q[1] - 6, 'own roof');
    q = m(674, 248); s += lbl(q[0], q[1] - 2, 'own entrance', { anchor: 'middle' });
    q = m(165, 392); s += lbl(q[0], q[1] - 2, 'cooking · helping out', { anchor: 'middle' });
    q = m(470, 392); s += lbl(q[0], q[1] - 2, 'resting · studying', { anchor: 'middle' });
    // plan
    const py = Y + 228, mp = map(X + 4, py, 0.62, 20, 465);
    s += crop(body, 20, 465, 345, 215, X + 4, py, 0.62);
    q = mp(79, 552); s += caps(q[0], q[1], 'A', { size: 11, anchor: 'middle' });
    q = mp(301, 552); s += caps(q[0], q[1], 'B', { size: 11, anchor: 'middle' });
    q = mp(190, 640); s += lbl(q[0], q[1] - 3, 'separate entries', { anchor: 'middle' });
    q = mp(190, 470); s += lbl(q[0] + 8, q[1] - 4, 'party wall');
    // relationships
    const ry = Y + 222, mr = map(X + 240, ry, 0.64, 425, 460);
    s += crop(body, 425, 460, 300, 190, X + 240, ry, 0.64);
    q = mr(566, 494); s += caps(q[0] + 22, q[1] + 3, 'ELDERS', { size: 7.5 });
    q = mr(458, 614); s += caps(q[0], q[1] + 28, 'PARENTS', { size: 7.5, anchor: 'middle' });
    q = mr(672, 614); s += caps(q[0], q[1] + 28, 'CHILDREN', { size: 7.5, anchor: 'middle' });
    q = mr(565, 575); s += lbl(q[0], q[1] + 22, 'household', { anchor: 'middle', size: 7.5 });
    q = mr(500, 548); s += lbl(q[0] + 2, q[1], 'care', { anchor: 'end', size: 7.5 });
    q = mr(632, 548); s += lbl(q[0] - 2, q[1], 'respect', { size: 7.5 });
    q = mr(565, 632); s += lbl(q[0], q[1], 'upbringing', { anchor: 'middle', size: 7.5 });
    s += pinLead(X + 440, Y + 92, pos[0][0] - 17, pos[0][1]);
  }
  // ---------- 02 (top-right) ----------
  {
    const X = 1142, Y = 128;
    s += head(X, Y + 30, '02', 'SHARED SEHAN', { sub: 'NEIGHBOURS · CHILDREN PLAY · WOMEN SUPPORT EACH OTHER' });
    S.noText = true; const body = p2(); S.noText = false;
    const py = Y + 50;
    s += crop(body, 15, 138, 292, 296, X, py, 0.55);
    let q;
    const mp = map(X, py, 0.55, 15, 138);
    q = mp(160, 290); s += caps(q[0], q[1] + 3, 'SEHAN', { anchor: 'middle', size: 7.5 });
    // private -> shared strip + balance
    const mt = map(X + 182, py + 6, 0.62, 332, 140);
    s += crop(body, 332, 140, 388, 290, X + 182, py + 6, 0.62);
    [['private', 394], ['threshold', 520], ['shared', 646]].forEach(([w, lx2]) => { q = mt(lx2, 166); s += caps(q[0], q[1] + 3, w.toUpperCase(), { anchor: 'middle', size: 7 }); });
    q = mt(407, 400); s += lbl(q[0], q[1], 'family life', { anchor: 'middle', size: 7.5 });
    q = mt(648, 400); s += lbl(q[0], q[1], 'community life', { anchor: 'middle', size: 7.5 });
    q = mt(527, 424); s += caps(q[0], q[1], 'KEPT IN BALANCE', { anchor: 'middle', size: 7, fill: K.terra });
    // courtyard sectional perspective
    const sy = Y + 238, ms = map(X, sy, 0.6, 0, 474);
    s += crop(body, 0, 474, 700, 168, X, sy, 0.6);
    q = ms(232, 652); s += lbl(q[0], q[1], 'women share time & work', { anchor: 'middle' });
    q = ms(386, 652); s += lbl(q[0] + 4, q[1], 'children play', { anchor: 'middle' });
    q = ms(512, 652); s += lbl(q[0] + 8, q[1], 'neighbours gather', { anchor: 'middle' });
    q = ms(100, 534); s += lbl(q[0], q[1], 'door to sehan', { anchor: 'middle', size: 7.5 });
    s += pinLead(X - 8, Y + 92, pos[1][0] + 17, pos[1][1]);
  }
  // ---------- 03 (bottom-right) ----------
  {
    const X = 1142, Y = 632;
    s += head(X, Y + 30, '03', 'COMMERCIAL AREA', { sub: 'DAILY NEEDS · LOCAL TRADE · MEETING POINT' });
    S.noText = true; const body = p3(); S.noText = false;
    const py = Y + 50;
    s += crop(body, 0, 144, 382, 292, X, py, 0.57);
    const mp = map(X, py, 0.57, 0, 144);
    let q = mp(190, 436); s += caps(q[0], q[1] + 10, 'ALL SHOPS IN ONE PLACE', { anchor: 'middle', size: 7 });
    // economy loop
    const ml = map(X + 270, py + 8, 0.66, 455, 180);
    s += crop(body, 455, 180, 225, 225, X + 270, py + 8, 0.66);
    q = ml(565, 208); s += caps(q[0], q[1] - 18, 'RESIDENTS BUY', { anchor: 'middle', size: 7 });
    q = ml(649, 292); s += caps(q[0] + 16, q[1] - 2, 'SHOPS', { size: 7 }) + caps(q[0] + 16, q[1] + 7, 'EARN', { size: 7 });
    q = ml(565, 376); s += caps(q[0], q[1] + 22, 'INCOME RE-SPENT LOCALLY', { anchor: 'middle', size: 7 });
    q = ml(481, 292); s += caps(q[0] - 16, q[1] - 2, 'ECONOMY', { size: 7, anchor: 'end' }) + caps(q[0] - 16, q[1] + 7, 'GROWS', { size: 7, anchor: 'end' });
    q = ml(565, 300); s += lbl(q[0], q[1] - 2, 'money stays', { anchor: 'middle', size: 7.5 }) + lbl(q[0], q[1] + 8, 'local', { anchor: 'middle', size: 7.5 });
    // street elevation
    const sy = Y + 254, ms = map(X, sy, 0.565, 0, 474);
    s += crop(body, 0, 474, 740, 168, X, sy, 0.565);
    q = ms(125, 652); s += lbl(q[0], q[1], 'buying daily needs', { anchor: 'middle' });
    q = ms(370, 652); s += lbl(q[0], q[1], 'meeting & chatting', { anchor: 'middle' });
    q = ms(615, 652); s += lbl(q[0], q[1], 'familiar faces, trust', { anchor: 'middle' });
    s += pinLead(X - 8, Y + 22, pos[3][0] + 17, pos[3][1]);
  }
  // ---------- 04 (bottom-left) ----------
  {
    const X = 38, Y = 632;
    s += head(X, Y + 30, '04', "WOMEN'S TAILORING CENTRE", { sub: 'LEARN · WORK TOGETHER · EARN · CONFIDENCE' });
    S.noText = true; const body = p4(); S.noText = false;
    const sy = Y + 50, mi = map(X, sy, 0.6, 0, 150);
    s += crop(body, 0, 150, 740, 270, X, sy, 0.6);
    let q = mi(150, 430); s += lbl(q[0], q[1], 'learning from a trainer', { anchor: 'middle' });
    q = mi(420, 430); s += lbl(q[0], q[1], 'cutting & stitching together', { anchor: 'middle' });
    q = mi(658, 430); s += lbl(q[0], q[1], 'finished garments', { anchor: 'middle' });
    // learn -> earn
    const ps = 0.62, py = Y + 246, mp = map(X + 6, py, ps, 30, 484);
    s += crop(body, 30, 484, 690, 135, X + 6, py, ps);
    ['LEARN', 'PRACTISE', 'PRODUCE', 'EARN', 'CONFIDENCE'].forEach((w, i) => {
      q = mp(72 + i * 149, 522); s += t(q[0], q[1] + 31, w, { font: 'head', size: 10.5, weight: 500, ls: 1.6, anchor: 'middle' });
    });
    q = mp(370, 610); s += R(q[0] - 72, q[1] - 7, 144, 12, { fill: K.paper }) + lbl(q[0], q[1] + 2.5, 'skill exchange — teach new learners', { anchor: 'middle', size: 7.5, fill: K.terraD });
    const wy = Y + 352;
    [4, 8, 12].forEach((r0, k2) => { s += CI(X + 120, wy - 3, r0, { c: K.terra, w: 0.8, op: 1 - k2 * 0.25 }); });
    [[0, 0], [6, -5], [-7, 3], [7, 6], [-4, -8]].forEach((d) => { s += CI(X + 120 + d[0], wy - 3 + d[1], 1.4, { fill: K.terra }); });
    s += lbl(X + 140, wy + 0.5, 'a widening circle of skilled, earning women', { size: 8.5, fill: K.ink });
    s += pinLead(X + 440, Y + 22, pos[4][0] - 17, pos[4][1]);
  }
  // ---------- 05 (bottom-centre) ----------
  {
    const X = 498, Y = 796, Wd = 604;
    s += head(X, Y + 30, '05', 'INCREMENTAL GROWTH', { sub: 'FAMILY GROWS · HOUSE GROWS · STAYS IN PLACE' });
    s += growth(X, Y + 40, Wd);
    s += pinLead(pos[5][0] - 17, pos[5][1], X - 8, Y + 16, { mx: 489 });
  }
  // footer
  s += L(38, H - 24, 1562, H - 24, { w: 0.8, c: K.ink3 });
  s += t(1562, H - 11, 'A3 · DIAGRAMMATIC · NOT TO SCALE', { font: 'mono', size: 8, fill: K.ink2, anchor: 'end', ls: 1 });
  s += t(38, H - 11, 'SOCIAL MODEL', { font: 'mono', size: 8, fill: K.ink2, ls: 1 });
  return s;
}

// ---------------- output ----------------
function fontFace(fam, file, weight, style = 'normal') {
  const b64 = fs.readFileSync(file).toString('base64');
  const fmt = file.endsWith('woff2') ? 'woff2' : 'opentype';
  return `@font-face{font-family:'${fam}';src:url(data:font/${fmt};base64,${b64}) format('${fmt}');font-weight:${weight};font-style:${style};}`;
}
const FD = process.env.FONTDIR;
const jost = (w) => path.join(FD, 'fontsource-jost-5.3.1/package/files', `jost-latin-${w}-normal.woff2`);
const plex = (w) => path.join(FD, 'fontsource-ibm-plex-mono-5.3.2/package/files', `ibm-plex-mono-latin-${w}-normal.woff2`);
const ID = '/usr/share/fonts/opentype/inter';
const css = [
  fontFace('Jost', jost(300), 300), fontFace('Jost', jost(400), 400), fontFace('Jost', jost(500), 500),
  fontFace('IBM Plex Mono', plex(400), 400),
  fontFace('Inter', path.join(ID, 'Inter-Regular.otf'), 400), fontFace('Inter', path.join(ID, 'Inter-Italic.otf'), 400, 'italic'),
  fontFace('Inter', path.join(ID, 'Inter-SemiBold.otf'), 600), fontFace('Inter', path.join(ID, 'Inter-Bold.otf'), 700),
].join('\n');

const body = board();
const svg = `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${W} ${H}" width="${W}" height="${H}"><style>${css}</style>${defs()}${body}</svg>`;
const out = process.argv[2] || '.';
fs.writeFileSync(path.join(out, 'board2.svg'), svg);
fs.writeFileSync(path.join(out, 'board2.html'),
  `<!DOCTYPE html><html><head><meta charset="utf-8"><title>Social Model</title><style>html,body{margin:0;padding:0;background:${K.paper}}svg{display:block;width:100%;height:auto}@page{size:420mm 297mm;margin:0}</style></head><body>${svg}</body></html>`);
console.log('ok');
