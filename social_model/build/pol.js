// POLITICAL MODEL — integrated governance diagram (A3 landscape)
const fs = require('fs');
const path = require('path');
const lib = require('./lib');
const { C, f, T, L, R, P, PG, CI, defs, fig, isoP, isoBox, isoOpen, ground, table } = lib;

const K = {
  rose: '#B57D77', grey: '#B0AFAB', terra: '#C47765', peach: '#E8B39B',
  roseL: '#D6B3AE', roseXL: '#EFE2DF', terraL: '#E0AC9E', terraD: '#A9604F',
  peachL: '#F4D9CC', greyL: '#D3D2CF', greyXL: '#E6E4E1',
  paper: '#F5F2EF', paper2: '#ECE7E3', ink: '#3A3230', ink2: '#6B605D', ink3: '#A0938F',
};
Object.assign(C, {
  paper: K.paper, paper2: K.paper2, ink: K.ink, ink2: K.ink2, ink3: K.ink3,
  grey: K.greyL, lgrey: K.terraL, sand: K.roseL, sandL: K.roseXL, sandD: K.rose,
  olive: K.terra, oliveM: '#D29A83', oliveL: K.peach, oliveXL: K.peachL,
});
const W = 1600, H = 1131;

const t = (x, y, s, o = {}) => T(x, y, s, { force: true, ...o });
const lbl = (x, y, s, o = {}) => t(x, y, s, { size: 8.5, fill: K.ink2, style: 'italic', ...o });
const caps = (x, y, s, o = {}) => t(x, y, s, { size: 8, weight: 600, ls: 1.2, fill: K.ink, ...o });

// line types ---------------------------------------------------------
const LT = {
  auth: { c: K.terraD, w: 2.4, m: 'pA' },
  mgmt: { c: K.rose, w: 1.8, m: 'pM', ms: 'pMs' },
  part: { c: K.terra, w: 1.5, dash: '6 4', m: 'pP' },
  feed: { c: K.ink3, w: 1.3, dash: '1.5 3', m: 'pF', lc: 'round' },
};
const curve = (d, type) => P(d, { ...LT[type] });
function mk(id, col, start) {
  const d = start ? 'M10,1 L0,5 L10,9 L7.4,5 Z' : 'M0,1 L10,5 L0,9 L2.6,5 Z';
  return `<marker id="${id}" viewBox="0 0 10 10" refX="${start ? 1.5 : 8.5}" refY="5" markerWidth="6.5" markerHeight="6.5" orient="auto"><path d="${d}" fill="${col}"/></marker>`;
}
const myDefs = `<defs>${mk('pA', K.terraD)}${mk('pM', K.rose)}${mk('pMs', K.rose, 1)}${mk('pP', K.terra)}${mk('pF', K.ink3)}${mk('pK', K.ink2)}</defs>`;

function head(x, y, num, title, o = {}) {
  return t(x - 2, y, num, { font: 'head', size: 34, weight: 300, fill: K.terra }) +
    t(x + 46, y - 11, title, { font: 'head', size: 14, weight: 500, ls: 2.2 }) +
    (o.sub ? t(x + 47, y + 3, o.sub, { size: 7.5, weight: 600, ls: 1.4, fill: K.terra }) : '');
}
function onLine(x, y, s, o = {}) {
  const w = s.length * 4.9 + 10;
  const a = o.anchor || 'middle';
  const bx = a === 'middle' ? x - w / 2 : a === 'start' ? x - 4 : x - w + 4;
  return R(bx, y - 8.5, w, 12.5, { fill: K.paper }) + lbl(x, y + 1.3, s, { anchor: a, fill: o.fill || K.terraD, size: 8.5 });
}
function verify(x, y, note) {
  return CI(x, y, 7.5, { fill: K.peach, c: K.ink, w: 0.9 }) + t(x, y + 3.3, '?', { size: 10, weight: 700, anchor: 'middle' }) +
    lbl(x + 12, y + 3, note, { size: 7.8, fill: K.ink2 });
}
function step(x, y, n) {
  return R(x, y - 8, 38, 12, { fill: K.paper, c: K.terra, w: 0.8, rx: 6 }) + caps(x + 19, y + 1.5, `STEP ${n}`, { size: 6.5, anchor: 'middle', fill: K.terraD });
}
const pad = (cx, cy, rx, ry = 7) => `<ellipse cx="${cx}" cy="${cy}" rx="${rx}" ry="${ry}" fill="${K.peachL}"/>`;

// ======================================================================
// TIER A — AUTHORITY & DELIVERY
// ======================================================================
function govt() {
  const hd = head(92, 162, '01', 'GOVT / LDA', { sub: 'LAND & APPROVALS' });
  let s = '';
  const gy = 322;
  s += pad(250, gy, 170);
  // civic office (elevation)
  s += R(104, 262, 104, 6, { fill: K.ink });
  s += R(108, 268, 96, gy - 268, { fill: K.roseL, c: K.ink, w: 1 });
  [118, 140, 162, 184].forEach((x) => { s += R(x, 276, 7, gy - 282, { fill: K.paper, c: K.ink, w: 0.7 }); });
  s += R(100, gy - 6, 112, 6, { fill: K.rose, c: K.ink, w: 0.8 });
  s += fig(225, gy, 44, { g: 'm', dir: 1, arms: ['down', 'fwd'] });
  // land parcel (axonometric)
  const I = isoP(360, 250, 8.4);
  s += PG([I(0, 0, 0), I(10, 0, 0), I(10, 7, 0), I(0, 7, 0)], { fill: K.peachL, c: K.ink, w: 1 });
  for (let i = 1; i < 10; i++) s += L(...I(i, 0, 0), ...I(i, 7, 0), { w: 0.4, c: K.terraL });
  for (let j = 1; j < 7; j++) s += L(...I(0, j, 0), ...I(10, j, 0), { w: 0.4, c: K.terraL });
  [[0, 0], [10, 0], [10, 7], [0, 7]].forEach((p) => { const a = I(p[0], p[1], 0), b = I(p[0], p[1], 1.6); s += L(...a, ...b, { w: 1.6, c: K.terraD }) + CI(b[0], b[1], 1.8, { fill: K.terraD }); });
  s += PG([I(-0.6, -0.6, 0), I(10.6, -0.6, 0), I(10.6, 7.6, 0), I(-0.6, 7.6, 0)], { c: K.ink2, w: 0.8, dash: '4 3' });
  // approval stamp
  const st = I(8, 1.5, 0);
  s += CI(st[0], st[1] - 18, 11, { fill: K.paper, c: K.terraD, w: 1.4 }) + P(`M${st[0] - 5},${st[1] - 18} l3.5,4 l7,-8`, { c: K.terraD, w: 1.8, lc: 'round', lj: 'round' });
  s += curve(`M232,286 Q290,260 330,272`, 'auth');
  s += caps(370, 340, 'LAND', { anchor: 'middle', size: 7 });
  s += verify(110, 352, 'land owned by: govt / LDA / private — to verify');
  return hd + `<g transform="translate(0,-34)">${s}</g>`;
}
function panel() {
  const hd = head(552, 162, '02', 'ALLOCATION PANEL', { sub: 'OPEN PROCESS · PUBLIC DRAW' });
  let s = '';
  const gy = 322;
  s += pad(725, gy, 185);
  // criteria board
  s += R(552, 252, 34, 28, { fill: K.paper, c: K.ink, w: 1 });
  [258, 264, 270].forEach((y) => { s += L(557, y, 581, y, { w: 0.8, c: K.ink3 }); });
  s += L(569, 280, 569, gy, { w: 1.4 });
  // panel behind table
  [612, 640, 668].forEach((x, i) => { s += fig(x, gy, 48, { g: i === 1 ? 'w' : 'm', dir: 1, arms: ['down', 'down'] }); });
  s += table(596, 686, gy, 22, { fill: K.roseL });
  // draw drum
  s += L(738, gy, 746, gy - 22, { w: 1.4 }) + L(762, gy, 754, gy - 22, { w: 1.4 });
  s += CI(750, gy - 34, 14, { fill: K.peach, c: K.ink, w: 1.2 }) + L(736, gy - 34, 764, gy - 34, { w: 0.6 }) + L(750, gy - 48, 750, gy - 20, { w: 0.6 });
  s += L(764, gy - 34, 772, gy - 42, { w: 1.4 });
  // families
  s += fig(800, gy, 48, { g: 'm', dir: -1, arms: ['down', 'fwd'] }) + fig(826, gy, 46, { g: 'w', dir: -1 }) + fig(848, gy, 28, { g: 'c', dir: -1 }) +
    fig(876, gy, 48, { g: 'w', dir: -1 }) + fig(898, gy, 47, { g: 'm', dir: -1 });
  s += ground(540, 912, gy, { depth: 5, w: 1.2 });
  s += lbl(569, 340, 'open criteria', { anchor: 'middle' });
  s += lbl(641, 340, 'panel', { anchor: 'middle' });
  s += lbl(750, 340, 'public draw', { anchor: 'middle' });
  s += lbl(850, 340, 'families', { anchor: 'middle' });
  return hd + `<g transform="translate(0,-34)">${s}</g>`;
}
function developer() {
  const hd = head(1004, 162, '03', 'DEVELOPER', { sub: 'BUILDS & HANDS OVER' });
  let s = '';
  const gy = 322;
  s += pad(1180, gy, 178);
  // house under construction (axo)
  const I = isoP(1052, 262, 9.5);
  s += PG([I(0, 0, 0), I(6, 0, 0), I(6, 4, 0), I(0, 4, 0)], { fill: K.greyXL, c: K.ink3, w: 0.6 });
  s += isoBox(I, 0, 0, 0, 6, 4, 2.6, { top: K.roseXL, left: K.roseL, right: K.rose, c: K.ink, w: 1 });
  s += isoOpen(I, 'L', 4, 1.2, 0, 2.2, 1.9, { fill: K.ink2 }) + isoOpen(I, 'R', 6, 1.2, 0.8, 2.6, 1.9, { fill: K.paper });
  s += isoBox(I, 0, 0, 2.6, 6, 4, 2.4, { top: 'none', left: 'none', right: 'none', c: K.ink3, w: 0.8, dash: '3 2' });
  [[0, 4], [3, 4], [6, 4], [6, 2], [6, 0]].forEach((p) => { s += L(...I(p[0], p[1], 2.6), ...I(p[0], p[1], 5.3), { w: 1, c: K.ink2 }); });
  s += L(...I(0, 4, 4), ...I(6, 4, 4), { w: 0.8, c: K.ink2 }) + L(...I(6, 4, 4), ...I(6, 0, 4), { w: 0.8, c: K.ink2 });
  // arrow to handover
  s += P(`M1146,300 l28,0`, { c: K.ink2, w: 1.3, m: 'pK' });
  // finished house + handover
  s += R(1188, 268, 60, gy - 268, { fill: K.roseL, c: K.ink, w: 1 }) + R(1184, 262, 68, 7, { fill: K.ink });
  s += R(1210, 292, 14, gy - 292, { fill: K.ink2 });
  s += fig(1270, gy, 48, { g: 'm', dir: 1, arms: ['down', 'fwd'] });
  s += CI(1288, gy - 37, 3, { c: K.terraD, w: 1.4 }) + L(1291, gy - 37, 1298, gy - 37, { w: 1.4, c: K.terraD });
  s += fig(1316, gy, 48, { g: 'm', dir: -1, arms: ['down', 'fwd'] }) + fig(1340, gy, 46, { g: 'w', dir: -1 }) + fig(1360, gy, 28, { g: 'cg', dir: -1 });
  s += ground(1176, 1372, gy, { depth: 5, w: 1.2 });
  s += lbl(1090, 340, 'builds', { anchor: 'middle' });
  s += lbl(1300, 340, 'hands over', { anchor: 'middle' });
  s += verify(1004, 352, 'delivered by: developer / housing authority — to verify');
  return hd + `<g transform="translate(0,-34)">${s}</g>`;
}

// ======================================================================
// TIER B — SEHAN CLUSTER (centre)
// ======================================================================
function cluster() {
  const k = 12, I = isoP(725, 476, k);
  let s = '';
  s += `<ellipse cx="725" cy="566" rx="215" ry="128" fill="${K.peachL}" opacity="0.5"/>`;
  s += PG([I(-1.5, -1.5, -1), I(15.5, -1.5, -1), I(15.5, 15.5, -1), I(-1.5, 15.5, -1)].map((p) => [p[0] + 8, p[1] + 10]), { fill: K.ink, op: 0.08 });
  s += isoBox(I, -1.5, -1.5, -1, 17, 17, 1, { top: '#EEEAE6', left: K.greyL, right: K.grey, c: K.ink, w: 1 });
  const q = (x0, y0, x1, y1, o) => PG([I(x0, y0, 0), I(x1, y0, 0), I(x1, y1, 0), I(x0, y1, 0)], o);
  s += q(4, 4, 10, 10, { fill: K.peach, c: K.ink2, w: 0.6 });
  for (let i = 1; i < 6; i++) s += L(...I(4 + i, 4, 0), ...I(4 + i, 10, 0), { w: 0.35, c: K.terraL }) + L(...I(4, 4 + i, 0), ...I(10, 4 + i, 0), { w: 0.35, c: K.terraL });
  const house = { top: K.roseXL, left: K.roseL, right: K.rose, c: K.ink, w: 1 };
  const centre = { top: K.peach, left: '#D58E7B', right: K.terraD, c: K.ink, w: 1.2 };
  const items = [];
  const box = (x, y, dx, dy, dz, st, extra = '') => items.push({ key: x + y + (dx + dy) / 2, draw: () => isoBox(I, x, y, 0, dx, dy, dz, st) + extra, sh: PG([I(x, y, 0), I(x + dx, y, 0), I(x + dx, y + dy + dz * 0.6, 0), I(x, y + dy + dz * 0.6, 0)], { fill: K.ink, op: 0.1 }) });
  const n = 14 / 3;
  const hs = [2.1, 1.25, 2.1, 1.25, 2.1, 1.25];
  for (let i = 0; i < 3; i++) box(i * n, 0, n, 4, hs[i], house, isoOpen(I, 'R', (i + 1) * n, 1.2, 0.6, 2.6, 1.3, { fill: K.paper, w: 0.4 }));
  box(0, 4, 4, 6, 1.25, house, isoOpen(I, 'R', 4, 6.4, 0, 7.6, 0.95, { fill: K.ink2, w: 0.4 }));
  box(10, 4, 4, 6, 1.8, centre, isoOpen(I, 'R', 14, 5, 0.4, 6.6, 1.3, { fill: K.paper, w: 0.4 }) + isoOpen(I, 'R', 14, 7.4, 0.4, 9, 1.3, { fill: K.paper, w: 0.4 }));
  for (let i = 0; i < 3; i++) box(i * n, 10, n, 4, hs[i + 3], house, isoOpen(I, 'L', 14, i * n + 1.4, 0, i * n + 2.3, 1.0, { fill: K.ink2, w: 0.4 }) + isoOpen(I, 'L', 14, i * n + 2.9, 0.4, i * n + 3.8, 1.0, { fill: K.paper, w: 0.4 }));
  // people: meeting in the sehan
  const ring = [];
  for (let a = 0; a < 7; a++) { const an = a / 7 * Math.PI * 2; ring.push([7 + 1.8 * Math.cos(an), 7 + 1.8 * Math.sin(an)]); }
  ring.forEach(([x, y], i) => items.push({ key: x + y + 0.01, draw: () => { const p = I(x, y, 0); return fig(p[0], p[1], 13, { g: i % 2 ? 'w' : 'm', dir: x < 7 ? 1 : -1 }); } }));
  items.forEach((it) => { s += it.sh; });
  items.sort((a, b) => a.key - b.key).forEach((it) => { s += it.draw(); });
  const anchors = {
    sehan: I(7, 7, 0), centre: I(12, 7, 1.8), top: I(1.4, 0, 2.1), right: I(14, 1.5, 2.1), left: I(-1.5, 5, 0), bottom: I(15.5, 15.5, -1),
    westHouse: I(2, 6.5, 1.5),
  };
  s += lead2(anchors.sehan[0] - 6, anchors.sehan[1] + 6, 612, 688, 'SEHAN', 'end');
  s += lead2(anchors.centre[0] + 18, anchors.centre[1] + 14, 862, 668, "WOMEN'S CENTRE", 'start');
  s += lead2(I(2.3, 0, 2.1)[0], I(2.3, 2, 2.1)[1], 612, 500, 'HOUSES', 'end');
  return { s, anchors };
}

function lead2(x, y, tx, ty, s, a) {
  return CI(x, y, 2, { fill: K.ink }) + L(x, y, tx, ty, { w: 0.6, c: K.ink2 }) + caps(tx + (a === 'end' ? -4 : 4), ty + 3, s, { size: 7.5, anchor: a });
}
// elected sehan reps: one representative from each sehan
function reps() {
  let s = '';
  const xs = [262, 342, 422, 502];
  xs.forEach((x) => {
    const y = 852;
    s += R(x - 22, y - 22, 44, 44, { fill: K.roseL, c: K.ink, w: 0.9 }) + R(x - 9, y - 9, 18, 18, { fill: K.peach, c: K.ink2, w: 0.5 });
    s += L(x - 22, y - 8, x - 9, y - 8, { w: 0.6, c: K.ink2 }) + L(x + 9, y + 8, x + 22, y + 8, { w: 0.6, c: K.ink2 }) + L(x - 8, y - 22, x - 8, y - 9, { w: 0.6, c: K.ink2 }) + L(x + 8, y + 9, x + 8, y + 22, { w: 0.6, c: K.ink2 });
    s += fig(x, y - 24, 22, { g: x === 422 ? 'w' : 'm', fill: K.terraD });
    s += P(`M${x},${y - 48} Q${(x + 382) / 2},${y - 66} 382,806`, { c: K.terra, w: 0.9, dash: '3 3' });
  });
  s += CI(382, 806, 3, { fill: K.terraD });
  s += lbl(232, 856, 'elected sehan reps', { size: 8.5, anchor: 'end' });
  return s;
}

// ======================================================================
// TIER B — COMMITTEE + WOMEN'S GROUP
// ======================================================================
function committee() {
  let s = head(92, 442, '04', 'COMMUNITY COMMITTEE', { sub: 'MANAGES SHARED SPACES' });
  const gy = 600;
  s += pad(240, gy, 160);
  // backdrop: house wall onto sehan
  s += R(96, 500, 70, gy - 500, { fill: K.roseXL, c: K.ink2, w: 0.8 }) + R(92, 494, 78, 6, { fill: K.ink2 }) + R(120, 548, 18, gy - 548, { fill: K.rose, c: K.ink2, w: 0.6 });
  [190, 218, 246, 274].forEach((x, i) => { s += fig(x, gy, 48, { g: i === 2 ? 'w' : 'm', arms: ['down', 'down'], dir: i < 2 ? 1 : -1 }); });
  s += table(176, 290, gy, 22, { fill: K.roseL });
  s += R(190, gy - 26, 14, 4, { fill: K.paper, c: K.ink, w: 0.5 });
  // notice board + member
  s += R(336, 526, 46, 32, { fill: K.paper, c: K.ink, w: 1 }) + L(359, 558, 359, gy, { w: 1.4 });
  [[342, 532, 14, 9, K.peach], [360, 532, 16, 9, K.roseL], [342, 545, 34, 7, K.greyL]].forEach((r) => { s += R(r[0], r[1], r[2], r[3], { fill: r[4] }); });
  s += fig(318, gy, 48, { g: 'm', dir: 1, arms: ['down', 'fwd'] });
  s += ground(86, 400, gy, { depth: 5, w: 1.2 });
  s += lbl(233, 620, 'decisions · meetings · disputes · maintenance', { anchor: 'middle' });
  s += lbl(233, 633, 'shared facilities run with user groups', { anchor: 'middle' });
  s += step(96, 660, 6);
  return s;
}
function women() {
  let s = head(1044, 442, '05', "WOMEN'S GROUP", { sub: 'RUNS THE CENTRE · REPRESENTS WOMEN' });
  const gy = 600, x0 = 1060, x1 = 1366;
  s += pad(1212, gy, 160);
  s += R(x0, 504, x1 - x0, gy - 504, { fill: K.peachL });
  s += R(x0 - 6, 494, x1 - x0 + 12, 10, { fill: K.ink });
  s += R(x0 - 6, 504, 8, gy - 504, { fill: K.ink }) + R(x1 - 2, 504, 8, gy - 504 - 50, { fill: K.ink });
  s += R(1110, 516, 40, 26, { fill: K.paper, c: K.ink2, w: 0.7 }) + R(1270, 516, 40, 26, { fill: K.paper, c: K.ink2, w: 0.7 });
  s += fig(1100, gy, 48, { g: 'w', dir: 1, arms: ['down', 'fwd'] });
  [[1146, 1], [1178, 1]].forEach(([x, d]) => { s += fig(x, gy, 46, { g: 'w', pose: 'sit', seat: 16, dir: d, arms: ['fwd', 'fwd'] }); });
  s += table(1186, 1250, gy, 20, { fill: K.roseL });
  [[1262, -1], [1294, -1]].forEach(([x, d]) => { s += fig(x, gy, 46, { g: 'w', pose: 'sit', seat: 16, dir: d, arms: ['fwd', 'fwd'] }); });
  s += fig(1330, gy, 46, { g: 'w', dir: -1, arms: ['down', 'down'] });
  s += ground(x0 - 10, x1 + 10, gy, { depth: 5, w: 1.2 });
  s += lbl(1212, 620, "women's centre · participation · representation", { anchor: 'middle' });
  return s;
}

// ======================================================================
// TIER C — RESIDENTS & REPRESENTATIVES (participation strip)
// ======================================================================
function residents() {
  let s = '';
  const gy = 1010, Hh = 50;
  const cx = [190, 405, 620, 835, 1050, 1265];
  cx.forEach((x) => { s += pad(x, gy, 96, 8); });
  // a) general meeting
  let x = cx[0];
  s += fig(x - 78, gy, Hh, { g: 'm', dir: 1, arms: ['down', 'fwd'] });
  s += L(x - 50, gy - 14, x + 86, gy - 14, { w: 2, c: K.ink2 });
  [x - 40, x - 12, x + 16, x + 44, x + 72].forEach((xx, i) => { s += fig(xx, gy, Hh, { g: i % 2 ? 'w' : 'm', pose: 'sit', seat: 14, dir: -1, arms: ['down', 'down'] }); });
  // b) vote & elect reps
  x = cx[1];
  s += fig(x - 76, gy, Hh, { g: 'w', dir: 1 }) + fig(x - 52, gy, Hh, { g: 'm', dir: 1 });
  s += fig(x - 22, gy, Hh, { g: 'm', dir: 1, arms: ['down', 'fwd'] });
  s += L(x + 6, gy, x + 6, gy - 24, { w: 1.4 }) + R(x - 8, gy - 44, 28, 20, { fill: K.peach, c: K.ink, w: 1.1 }) + L(x - 1, gy - 44, x + 13, gy - 44, { w: 2.2, c: K.ink });
  s += R(x - 3, gy - 54, 10, 8, { fill: K.paper, c: K.ink, w: 0.6 });
  s += fig(x + 58, gy, Hh + 2, { g: 'm', dir: -1, arms: ['up', 'down'], fill: K.terraD });
  s += P(`M${x + 50},${gy - 38} l16,0`, { c: K.paper, w: 2 });
  // c) report problems
  x = cx[2];
  s += R(x - 92, gy - 70, 54, 70, { fill: K.roseXL, c: K.ink2, w: 0.8 }) + R(x - 96, gy - 74, 62, 5, { fill: K.ink2 });
  s += P(`M${x - 70},${gy - 66} l5,10 l-6,8 l6,10 l-4,9`, { c: K.terraD, w: 1.2 });
  s += P(`M${x - 46},${gy - 30} l8,0 l0,6`, { c: K.ink, w: 1.6 }) + CI(x - 38, gy - 18, 1.6, { fill: K.terra }) + CI(x - 38, gy - 10, 1.4, { fill: K.terra });
  s += fig(x - 6, gy, Hh, { g: 'w', dir: -1, arms: ['down', 'fwd'] });
  s += fig(x + 42, gy, Hh, { g: 'm', dir: -1, arms: ['down', 'fwd'], fill: K.terraD });
  s += R(x + 26, gy - 32, 7, 9, { fill: K.paper, c: K.ink, w: 0.6 });
  // d) step-by-step mediation
  x = cx[3];
  s += fig(x - 52, gy, Hh, { g: 'm', dir: 1, arms: ['down', 'fwd'] });
  s += fig(x, gy, Hh, { g: 'w', dir: 1, arms: ['out', 'out'], fill: K.terraD });
  s += fig(x + 52, gy, Hh, { g: 'm', dir: -1, arms: ['down', 'fwd'] });
  s += P(`M${x - 30},${gy - 60} l10,0 l0,-7 l10,0 l0,-7 l10,0 l0,-7 l10,0`, { c: K.terra, w: 1.4, lj: 'round' });
  // e) repairs & upkeep fund
  x = cx[4];
  s += R(x - 92, gy - 76, 70, 76, { fill: K.roseXL, c: K.ink2, w: 0.8 }) + R(x - 96, gy - 80, 78, 5, { fill: K.ink2 });
  s += L(x - 22, gy, x - 40, gy - 72, { w: 1.4 }) + L(x - 12, gy, x - 30, gy - 72, { w: 1.4 });
  for (let i = 1; i < 6; i++) { const yy = gy - i * 12; s += L(x - 22 - (i * 12) / 4, yy, x - 12 - (i * 12) / 4, yy, { w: 1 }); }
  s += fig(x - 22, gy - 36, 44, { g: 'm', dir: -1, arms: ['up', 'fwd'] });
  s += fig(x + 34, gy, Hh, { g: 'w', dir: 1, arms: ['low', 'low'] }) + L(x + 48, gy - 16, x + 60, gy, { w: 1.6, c: K.ink2 }) + L(x + 56, gy, x + 66, gy, { w: 2.4, c: K.ink2 });
  s += R(x + 70, gy - 22, 22, 22, { fill: K.peach, c: K.ink, w: 1 }) + L(x + 76, gy - 22, x + 86, gy - 22, { w: 2, c: K.ink }) + CI(x + 81, gy - 30, 4, { fill: K.terra, c: K.ink, w: 0.6 });
  // f) women vote & hold seats
  x = cx[5];
  s += fig(x - 76, gy, Hh, { g: 'w', dir: 1, arms: ['down', 'fwd'] });
  s += L(x - 50, gy, x - 50, gy - 24, { w: 1.4 }) + R(x - 64, gy - 44, 28, 20, { fill: K.peach, c: K.ink, w: 1.1 }) + L(x - 57, gy - 44, x - 43, gy - 44, { w: 2.2 });
  s += table(x - 8, x + 66, gy, 20, { fill: K.roseL });
  [x + 6, x + 30, x + 54].forEach((xx, i) => { s += fig(xx, gy, Hh, { g: 'w', dir: -1, arms: ['down', 'down'], fill: i === 1 ? K.ink : K.terraD }); });
  s += table(x - 8, x + 66, gy, 20, { fill: K.roseL });
  s += ground(80, 1372, gy, { depth: 6, w: 1.4 });
  // dividers + captions
  [297, 512, 727, 942, 1157].forEach((xx) => { s += L(xx, 930, xx, 1000, { w: 0.6, c: K.ink3, dash: '1.5 3' }); });
  const capt = [['general meetings', 'residents decide together'], ['vote', 'elect sehan reps'], ['report', 'problems & issues'], ['disputes', 'step-by-step mediation'], ['repairs', 'upkeep fund'], ['women', 'vote & hold seats']];
  cx.forEach((xx, i) => { s += caps(xx, gy + 26, capt[i][0].toUpperCase(), { anchor: 'middle', size: 7.5 }) + lbl(xx, gy + 38, capt[i][1], { anchor: 'middle' }); });
  return s;
}

// ======================================================================
// PROCESS COLUMN
// ======================================================================
function processCol() {
  let s = '';
  const x = 1420;
  s += L(1386, 130, 1386, 1080, { w: 0.6, c: K.ink3 });
  s += caps(1400, 146, 'DECISION PROCESS', { size: 8.5, ls: 1.8, fill: K.terraD });
  const steps = [['LAND &', 'APPROVALS'], ['HOUSING', 'ALLOCATION'], ['CONSTRUCTION', '& HANDOVER'], ['RESIDENT', 'OCCUPATION'], ['COMMUNITY', 'REPRESENTATION'], ['SHARED MGMT.', '& MAINTENANCE']];
  const fills = [K.roseXL, K.roseL, K.rose, K.peach, K.terra, K.terraD];
  const ys = steps.map((_, i) => 196 + i * 152);
  steps.forEach((st, i) => {
    const y = ys[i];
    s += CI(x, y, 25, { fill: fills[i], c: K.ink, w: 1.1 });
    s += t(x + 34, y - 12, `0${i + 1}`, { font: 'mono', size: 8, fill: K.terraD });
    s += caps(x + 34, y + 1, st[0], { size: 7.5 }) + caps(x + 34, y + 11, st[1], { size: 7.5 });
    if (i < 5) s += L(x, y + 29, x, ys[i + 1] - 29, { w: 1.2, c: K.ink2, m: 'pK' });
    const light = i >= 4;
    const col = light ? K.paper : K.ink;
    // pictograms
    if (i === 0) { const I = isoP(x, y - 4, 3.2); s += PG([I(-3, -3, 0), I(3, -3, 0), I(3, 3, 0), I(-3, 3, 0)], { c: col, w: 1, dash: '2 1.5' }); [[-3, -3], [3, -3], [3, 3], [-3, 3]].forEach((p) => { const a = I(p[0], p[1], 0); s += L(a[0], a[1], a[0], a[1] - 5, { w: 1.2, c: col }); }); }
    if (i === 1) { s += CI(x - 4, y - 2, 8, { c: col, w: 1.1 }) + L(x - 12, y - 2, x + 4, y - 2, { w: 0.6, c: col }) + fig(x + 11, y + 13, 22, { g: 'm', dir: -1, arms: ['down', 'fwd'], fill: col }); }
    if (i === 2) { s += PG([[x - 13, y + 11], [x - 13, y - 2], [x - 3, y - 11], [x + 7, y - 2], [x + 7, y + 11]], { c: col, w: 1.2 }) + CI(x + 11, y + 6, 3, { c: col, w: 1.2 }) + L(x + 14, y + 6, x + 19, y + 6, { w: 1.2, c: col }); }
    if (i === 3) { s += PG([[x - 15, y + 12], [x - 15, y - 1], [x - 6, y - 9], [x + 3, y - 1], [x + 3, y + 12]], { fill: K.roseXL, c: col, w: 1.1 }) + fig(x + 9, y + 12, 18, { g: 'm', fill: col }) + fig(x + 16, y + 12, 17, { g: 'w', fill: col, dir: -1 }); }
    if (i === 4) { s += R(x - 9, y - 3, 18, 14, { c: col, w: 1.3 }) + L(x - 4, y - 3, x + 4, y - 3, { w: 2, c: col }) + R(x - 3, y - 12, 6, 7, { c: col, w: 1 }); }
    if (i === 5) { s += PG([[x - 13, y + 11], [x - 13, y - 1], [x - 4, y - 9], [x + 5, y - 1], [x + 5, y + 11]], { c: col, w: 1.2 }) + L(x + 9, y - 10, x + 15, y + 8, { w: 1.4, c: col }) + L(x + 12, y + 9, x + 19, y + 7, { w: 2.4, c: col }); }
  });
  return { s, ys };
}

// ======================================================================
// BOARD
// ======================================================================
function board() {
  let s = R(0, 0, W, H, { fill: K.paper });
  s += t(38, 74, 'POLITICAL MODEL', { font: 'head', size: 46, weight: 500, ls: 9 });
  s += t(42, 96, 'WHO HAS AUTHORITY  ·  WHO DECIDES  ·  WHO MANAGES  ·  HOW RESIDENTS PARTICIPATE', { font: 'mono', size: 9.5, ls: 1.4, fill: K.ink2 });
  // legend (line types)
  const lg = [['auth', 'AUTHORITY'], ['mgmt', 'MANAGEMENT'], ['part', 'PARTICIPATION'], ['feed', 'FEEDBACK / REPORTING']];
  let lx = 926;
  lg.forEach(([k2, name]) => {
    s += P(`M${lx},74 l30,0`, LT[k2]);
    s += caps(lx + 38, 77, name, { size: 7.5 });
    lx += 38 + name.length * 6 + 26;
  });
  s += CI(lx + 6, 74, 7, { fill: K.peach, c: K.ink, w: 0.9 }) + t(lx + 6, 77.5, '?', { size: 9.5, weight: 700, anchor: 'middle' }) + caps(lx + 18, 77, 'TO VERIFY', { size: 7.5 });
  s += L(38, 112, 1562, 112, { w: 1.4 });

  // tier labels
  const tiers = [[130, 386, 'AUTHORITY & DELIVERY'], [400, 680, 'MANAGEMENT'], [720, 1062, 'PARTICIPATION']];
  tiers.forEach(([a, b, name]) => {
    s += L(62, a, 62, b, { w: 0.8, c: K.terra });
    s += `<text transform="translate(52,${(a + b) / 2}) rotate(-90)" font-family="Inter, sans-serif" font-size="8" font-weight="600" letter-spacing="2.2" fill="${K.terraD}" text-anchor="middle">${name}</text>`;
  });
  s += L(74, 392, 1374, 392, { w: 0.5, c: K.ink3, dash: '2 5' });
  s += L(74, 712, 1374, 712, { w: 0.5, c: K.ink3, dash: '2 5' });

  // centre cluster
  const { s: cs, anchors: A } = cluster();
  s += cs;

  // tier A
  s += govt() + panel() + developer();
  // authority arrows
  s += curve(`M290,334 C350,420 520,440 ${f(A.left[0] + 6)},${f(A.left[1] - 2)}`, 'auth') + onLine(430, 420, 'land & approvals');
  s += step(300, 400, 1);
  s += curve(`M725,322 L${f(A.top[0])},${f(A.top[1] - 8)}`, 'auth') + onLine(762, 402, 'allocates', { anchor: 'start' });
  s += step(648, 392, 2);
  s += curve(`M1150,326 C1080,370 960,396 ${f(A.right[0] + 6)},${f(A.right[1] - 4)}`, 'auth') + onLine(1010, 382, 'builds & hands over');
  s += step(1112, 362, 3);

  // tier B
  s += committee() + women();
  s += curve(`M404,560 C500,560 600,600 ${f(A.sehan[0] - 14)},${f(A.sehan[1] - 4)}`, 'mgmt') + onLine(500, 568, 'manages');
  s += curve(`M1044,560 C960,560 880,600 ${f(A.centre[0] + 12)},${f(A.centre[1] - 2)}`, 'mgmt') + onLine(950, 568, 'runs centre');
  s += step(800, 700, 4) + lbl(844, 709, 'residents move in', { size: 7.8 });

  // tier C
  s += head(770, 760, '06', 'RESIDENTS & REPRESENTATIVES', { sub: 'LIVE · VOTE · MAINTAIN' });
  s += residents();
  s += curve(`M725,920 L725,${f(A.bottom[1] + 6)}`, 'mgmt') + onLine(725, 800, 'live · vote · maintain');
  // elect (participation) + report (feedback) to committee
  s += reps();
  s += curve('M405,935 L405,884', 'part');
  s += curve('M382,804 C370,750 310,720 300,672', 'part') + onLine(350, 742, 'elect');
  s += curve('M600,930 C590,800 420,760 352,672', 'feed') + onLine(520, 800, 'report');
  s += step(430, 920, 5);
  // women vote & hold seats -> women's group
  s += curve('M1250,935 C1250,820 1210,760 1210,676', 'part') + onLine(1240, 838, 'women vote & hold seats');

  // process column
  s += processCol().s;

  // footer
  s += L(38, H - 24, 1562, H - 24, { w: 0.8, c: K.ink3 });
  s += t(38, H - 11, 'FINAL POLITICAL MODEL', { font: 'mono', size: 8, fill: K.ink2, ls: 1 });
  s += t(1562, H - 11, 'A3 · DIAGRAMMATIC · NOT TO SCALE', { font: 'mono', size: 8, fill: K.ink2, anchor: 'end', ls: 1 });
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
  fontFace('Jost', jost(300), 300), fontFace('Jost', jost(500), 500), fontFace('IBM Plex Mono', plex(400), 400),
  fontFace('Inter', path.join(ID, 'Inter-Regular.otf'), 400), fontFace('Inter', path.join(ID, 'Inter-Italic.otf'), 400, 'italic'),
  fontFace('Inter', path.join(ID, 'Inter-SemiBold.otf'), 600), fontFace('Inter', path.join(ID, 'Inter-Bold.otf'), 700),
].join('\n');
const body = board();
const svg = `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${W} ${H}" width="${W}" height="${H}"><style>${css}</style>${defs()}${myDefs}${body}</svg>`;
const out = process.argv[2] || '.';
fs.writeFileSync(path.join(out, 'pol.svg'), svg);
fs.writeFileSync(path.join(out, 'pol.html'),
  `<!DOCTYPE html><html><head><meta charset="utf-8"><title>Political Model</title><style>html,body{margin:0;padding:0;background:${K.paper}}svg{display:block;width:100%;height:auto}@page{size:420mm 297mm;margin:0}</style></head><body>${svg}</body></html>`);
console.log('ok');
