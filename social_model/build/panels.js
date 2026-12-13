const {
  C, f, T, lab, cap, tag, sub, L, R, P, PG, PL, CI, G, lead, ground, fig,
  isoP, isoBox, isoOpen, charpai, table, stool,
} = require('./lib');

const PW = 740;

// ---------- panel header ----------
function header(num, title, keys, statement, col) {
  let s = '';
  s += L(0, 0, PW, 0, { w: 2.4 });
  s += T(-3, 70, num, { font: 'head', size: 66, weight: 300, fill: C.olive, ls: -1 });
  s += T(98, 34, title, { font: 'head', size: 25, weight: 500, ls: 2.6 });
  s += T(99, 56, keys.toUpperCase(), { size: 10, weight: 600, ls: 2, fill: C.olive });
  s += T(99, 78, statement, { size: 12, style: 'italic', fill: C.ink2 });
  s += R(PW - 34, 14, 34, 12, { fill: col, c: C.ink, w: 0.8 });
  s += L(0, 98, PW, 98, { w: 0.6, c: C.grey });
  return s;
}

// =====================================================================
// 01 FAMILY & PRIVATE LIVING
// =====================================================================
function p1() {
  let s = header('01', 'FAMILY & PRIVATE LIVING', 'privacy · independence · family bonds',
    'One family, one independent house — its own entrance, its own roof.', C.sand);

  s += sub(0, 128, 'SECTION — ONE FAMILY, ONE HOUSE');
  const gy = 362, x0 = 50, x1 = 612, ceil = gy - 138, wt = 11;
  // interior tone
  s += R(x0 + wt, ceil, x1 - x0 - 2 * wt, gy - ceil, { fill: C.sandL });
  // back-wall windows (elevation beyond)
  const win = (x, y, w, h) => R(x, y, w, h, { fill: C.paper, c: C.ink2, w: 0.8 }) +
    L(x + w / 2, y, x + w / 2, y + h, { w: 0.6, c: C.ink2 }) + L(x - 3, y + h, x + w + 3, y + h, { w: 1.2, c: C.ink2 });
  s += win(118, ceil + 30, 54, 46) + win(420, ceil + 30, 66, 46);
  // partition with door
  s += R(334, ceil, 8, 40, { fill: C.ink });
  s += R(334, ceil + 40, 8, gy - ceil - 40 - 96, { fill: C.ink });
  s += L(334, gy - 96, 334, gy, { w: 0.6, c: C.ink3, dash: '2 2' }) + L(342, gy - 96, 342, gy, { w: 0.6, c: C.ink3, dash: '2 2' });
  // walls (cut)
  s += R(x0, ceil - 14, wt, gy - ceil + 14, { fill: C.ink });
  s += R(x1 - wt, ceil - 14, wt, gy - 98 - (ceil - 14), { fill: C.ink });
  // door leaf open inwards (elevation)
  s += R(x1 - wt - 30, gy - 96, 30, 96, { fill: C.paper2, c: C.ink2, w: 0.8 });
  // roof slab + parapet
  s += R(x0, ceil - 14, x1 - x0, 14, { fill: C.ink });
  s += R(x0, ceil - 28, 7, 14, { fill: C.ink }) + R(x1 - 7, ceil - 28, 7, 14, { fill: C.ink });
  s += L(x0, ceil - 21, x1, ceil - 21, { w: 0.5, c: C.ink3, dash: '3 3' });
  // ground
  s += ground(14, 726, gy, { depth: 12 });

  // kitchen: counter + stove + steam
  s += R(70, gy - 38, 80, 38, { fill: C.paper, c: C.ink, w: 1.1 });
  s += L(110, gy - 38, 110, gy, { w: 0.6, c: C.ink2 });
  s += R(80, gy - 45, 28, 7, { fill: C.ink });
  s += P(`M84,${gy - 45} L84,${gy - 58} Q94,${gy - 61} 104,${gy - 58} L104,${gy - 45} Z`, { fill: C.ink2 });
  [88, 95, 102].forEach((x) => { s += P(`M${x},${gy - 64} q-4,-6 0,-11 q4,-5 0,-11`, { c: C.ink3, w: 0.8 }); });
  s += R(124, gy - 44, 16, 6, { fill: C.sandD });
  s += fig(172, gy, 80, { g: 'w', dir: -1, arms: ['down', 'fwd'] });
  s += fig(212, gy, 50, { g: 'cg', dir: -1, arms: ['down', 'fwd'] });
  s += P(`M192,${gy - 33} a6,4 0 0 0 12,0 Z`, { fill: C.sandD, c: C.ink, w: 0.6 });
  // living: floor seat (low bench) with elder? — keep to original: kitchen / living
  s += R(240, gy - 16, 70, 6, { fill: C.sand, c: C.ink, w: 0.8 }) + L(244, gy - 10, 244, gy, { w: 1.5 }) + L(306, gy - 10, 306, gy, { w: 1.5 });

  // room: resting (charpai) + studying (desk)
  s += charpai(356, 450, gy, 24);
  s += fig(402, gy - 24, 70, { pose: 'lie', dir: 1 });
  s += table(472, 528, gy, 36);
  s += R(482, gy - 41, 22, 5, { fill: C.sandD }) + P(`M515,${gy - 36} l0,-20 l8,-6`, { c: C.ink, w: 1 }) + P(`M519,${gy - 62} l10,0 l-3,6 l-4,0 z`, { fill: C.ink });
  s += stool(552, gy, 24, 14);
  s += fig(550, gy, 58, { g: 'c', pose: 'sit', seat: 24, dir: -1, arms: ['fwd', 'fwd'] });

  // outside: own entrance
  s += fig(662, gy, 80, { g: 'm', pose: 'walk', dir: -1 });
  s += L(720, gy - 112, 628, gy - 112, { w: 1.3, m: 'ah' });
  s += lab(674, gy - 120, 'own entrance', { anchor: 'middle' });
  // own roof
  s += lead(x1 - 40, ceil - 7, 660, ceil - 26, 'own roof');
  // one family bracket
  s += L(x0, ceil - 46, x1, ceil - 46, { w: 0.7, c: C.ink2 }) + L(x0, ceil - 51, x0, ceil - 41, { w: 0.7, c: C.ink2 }) + L(x1, ceil - 51, x1, ceil - 41, { w: 0.7, c: C.ink2 });
  s += R((x0 + x1) / 2 - 86, ceil - 54, 172, 16, { fill: C.paper });
  s += tag((x0 + x1) / 2, ceil - 42, 'ONE FAMILY · ONE HOUSE', { anchor: 'middle', size: 9, fill: C.olive });
  // room labels
  s += T(190, ceil + 20, 'KITCHEN / LIVING', { size: 9.5, weight: 600, ls: 1.4, anchor: 'middle', fill: C.ink2 });
  s += T(477, ceil + 20, 'ROOM', { size: 9.5, weight: 600, ls: 1.4, anchor: 'middle', fill: C.ink2 });
  s += cap(165, gy + 30, 'cooking · helping out');
  s += cap(470, gy + 30, 'resting · studying');

  // ---- plan: independent households ----
  s += sub(0, 432, 'PLAN — INDEPENDENT HOUSEHOLDS');
  const py = 478, ph = 128, px = 32, pw = 316, mid = px + pw / 2;
  s += R(px, py, pw, ph, { fill: C.ink });
  const room = (x, y, w, h, fill = C.sand) => R(x, y, w, h, { fill });
  // family A rooms
  s += room(px + 6, py + 6, 82, ph - 12) + room(px + 94, py + 6, mid - 4.5 - px - 94, ph - 12, C.sandL);
  // family B rooms (mirrored)
  s += room(mid + 4.5, py + 6, (px + pw - 94) - (mid + 4.5), ph - 12, C.sandL) + room(px + pw - 88, py + 6, 82, ph - 12);
  // partition doors
  s += R(px + 88, py + 86, 6, 24, { fill: C.sand }) + R(px + pw - 94, py + 86, 6, 24, { fill: C.sand });
  // party wall hatch highlight
  s += R(mid - 4.5, py, 9, ph, { fill: 'url(#hatch)', c: C.ink, w: 1.2 });
  // entrance doors with swing
  const door = (hx, dir) => {
    const x2 = hx + dir * 24;
    return R(Math.min(hx, x2), py + ph - 6, 24, 6, { fill: C.sand }) +
      L(hx, py + ph - 3, hx, py + ph - 27, { w: 1.3 }) +
      P(`M${hx},${py + ph - 27} A24,24 0 0 ${dir > 0 ? 1 : 0} ${x2},${py + ph - 3}`, { c: C.ink2, w: 0.6, dash: '2 2' });
  };
  s += door(px + 40, 1) + door(px + pw - 40, -1);
  s += R(mid - 92, py + 52, 64, 18, { fill: C.paper, c: C.ink, w: 0.6 }) + tag(mid - 60, py + 65, 'FAMILY A', { anchor: 'middle', size: 9 });
  s += R(mid + 28, py + 52, 64, 18, { fill: C.paper, c: C.ink, w: 0.6 }) + tag(mid + 60, py + 65, 'FAMILY B', { anchor: 'middle', size: 9 });
  s += lead(mid, py + 14, mid + 40, py - 12, 'party wall');
  // separate entries
  s += L(px + 52, py + ph + 40, px + 52, py + ph + 6, { w: 1.3, m: 'ah' }) + L(px + pw - 52, py + ph + 40, px + pw - 52, py + ph + 6, { w: 1.3, m: 'ah' });
  s += L(px + 52, py + ph + 40, mid - 52, py + ph + 40, { w: 0.6, c: C.ink2 }) + L(mid + 52, py + ph + 40, px + pw - 52, py + ph + 40, { w: 0.6, c: C.ink2 });
  s += cap(mid, py + ph + 44, 'separate entries');

  // ---- family relationships ----
  s += sub(398, 432, 'FAMILY RELATIONSHIPS');
  const E = [566, 494], Pa = [458, 614], Ch = [672, 614], Hh = [565, 575], r = 28;
  const edge = (a, b) => {
    const dx = b[0] - a[0], dy = b[1] - a[1], d = Math.hypot(dx, dy);
    return L(a[0] + dx / d * (r + 3), a[1] + dy / d * (r + 3), b[0] - dx / d * (r + 3), b[1] - dy / d * (r + 3), { w: 1.2, m: 'ah', ms: 'ahs' });
  };
  s += edge(E, Pa) + edge(E, Ch) + edge(Pa, Ch);
  [E, Pa, Ch].forEach((n) => { s += L(n[0], n[1], Hh[0], Hh[1], { w: 0.7, c: C.olive, dash: '2 3' }); });
  [E, Pa, Ch].forEach((n) => { s += CI(n[0], n[1], r, { fill: C.sandL, c: C.ink, w: 1.2 }); });
  s += fig(E[0] - 8, E[1] + 16, 32, { g: 'e', arms: ['down', 'cane'] }) + fig(E[0] + 10, E[1] + 16, 30, { g: 'ew', dir: -1 });
  s += fig(Pa[0] - 8, Pa[1] + 16, 32, { g: 'm' }) + fig(Pa[0] + 9, Pa[1] + 16, 30, { g: 'w', dir: -1 });
  s += fig(Ch[0] - 8, Ch[1] + 14, 21, { g: 'c', arms: ['down', 'up'] }) + fig(Ch[0] + 8, Ch[1] + 14, 19, { g: 'cg', dir: -1 });
  s += PG([[Hh[0] - 34, Hh[1] - 4], [Hh[0], Hh[1] - 26], [Hh[0] + 34, Hh[1] - 4], [Hh[0] + 34, Hh[1] + 16], [Hh[0] - 34, Hh[1] + 16]], { fill: C.sand, c: C.ink, w: 1.2 });
  s += T(Hh[0], Hh[1] + 9, 'HOUSEHOLD', { size: 8.5, weight: 700, ls: 0.6, anchor: 'middle' });
  s += tag(E[0] + 36, E[1] + 4, 'ELDERS');
  s += tag(Pa[0], Pa[1] + 46, 'PARENTS', { anchor: 'middle' });
  s += tag(Ch[0], Ch[1] + 46, 'CHILDREN', { anchor: 'middle' });
  s += lab(500, 548, 'care', { anchor: 'end', style: 'italic' });
  s += lab(632, 548, 'respect', { style: 'italic' });
  s += lab(565, 632, 'upbringing', { anchor: 'middle', style: 'italic' });
  return s;
}

// =====================================================================
// 02 SHARED SEHAN
// =====================================================================
function p2() {
  let s = header('02', 'SHARED SEHAN', 'neighbours · children play · women support each other',
    'Private houses open onto one common courtyard — the Sehan.', C.oliveL);

  // ---- plan ----
  s += sub(0, 128, 'PLAN — HOUSES AROUND A SHARED SEHAN');
  const px = 22, py = 152, S = 276, d = 80, wt = 5;
  s += R(px, py, S, S, { fill: C.ink });
  const rm = (x, y, w, h, fill = C.sand) => R(x, y, w, h, { fill });
  // N house (2 rooms)
  s += rm(px + wt, py + wt, 150, d - wt * 1.5) + rm(px + wt + 150 + wt, py + wt, S - 2 * wt - 155, d - wt * 1.5, C.sandL);
  // S house
  s += rm(px + wt, py + S - d + wt / 2, 120, d - wt * 1.5, C.sandL) + rm(px + wt + 125, py + S - d + wt / 2, S - 2 * wt - 125, d - wt * 1.5);
  // W house
  const ih = S - 2 * d - wt; // inner height
  s += rm(px + wt, py + d + wt / 2, d - wt * 1.5, 60) + rm(px + wt, py + d + wt / 2 + 65, d - wt * 1.5, ih - 65, C.sandL);
  // E house
  s += rm(px + S - d + wt / 2, py + d + wt / 2, d - wt * 1.5, ih - 65, C.sandL) + rm(px + S - d + wt / 2, py + d + wt / 2 + ih - 60, d - wt * 1.5, 60);
  // internal doors
  s += R(px + wt + 150, py + 30, wt, 20, { fill: C.sand }) + R(px + wt + 120, py + S - d + 20, wt, 20, { fill: C.sand });
  s += R(px + 25, py + d + wt / 2 + 60, 20, wt, { fill: C.sand }) + R(px + S - 45, py + d + wt / 2 + ih - 65, 20, wt, { fill: C.sand });
  // sehan
  const sx0 = px + d + wt / 2, sy0 = py + d + wt / 2, sw = S - 2 * d - wt;
  s += R(sx0, sy0, sw, sw, { fill: 'url(#pave)' });
  // doors to sehan + doorsteps
  const cx = px + S / 2, cy = py + S / 2;
  const dsteps = [
    [cx - 12, py + d - wt / 2, 24, wt, cx - 12, sy0, 24, 7],
    [cx - 2, py + S - d - wt / 2, 24, wt, cx - 2, sy0 + sw - 7, 24, 7],
    [px + d - wt / 2, cy - 22, wt, 24, sx0, cy - 22, 7, 24],
    [px + S - d - wt / 2, cy, wt, 24, sx0 + sw - 7, cy, 7, 24],
  ];
  dsteps.forEach((q) => {
    s += R(q[0], q[1], q[2], q[3], { fill: C.sand });
    s += R(q[4], q[5], q[6], q[7], { fill: 'url(#thresh)', c: C.ink2, w: 0.5 });
  });
  // outer doors (own entrance)
  s += R(px + 50, py, 20, wt, { fill: C.sand }) + R(px + S - 70, py + S - wt, 20, wt, { fill: C.sand });
  s += R(px, py + d + 22, wt, 20, { fill: C.sand }) + R(px + S - wt, py + S - d - 42, wt, 20, { fill: C.sand });
  s += L(px + 60, py - 18, px + 60, py - 2, { w: 1, m: 'ahG' }) + L(px + S - 60, py + S + 18, px + S - 60, py + S + 2, { w: 1, m: 'ahG' });
  s += L(px - 16, py + d + 32, px - 2, py + d + 32, { w: 1, m: 'ahG' }) + L(px + S + 16, py + S - d - 32, px + S + 2, py + S - d - 32, { w: 1, m: 'ahG' });
  // arrows house -> sehan
  s += L(cx, py + 34, cx, sy0 + 18, { w: 1.6, c: C.olive, m: 'ahO' });
  s += L(cx + 10, py + S - 34, cx + 10, sy0 + sw - 18, { w: 1.6, c: C.olive, m: 'ahO' });
  s += L(px + 34, cy - 10, sx0 + 18, cy - 10, { w: 1.6, c: C.olive, m: 'ahO' });
  s += L(px + S - 34, cy + 12, sx0 + sw - 18, cy + 12, { w: 1.6, c: C.olive, m: 'ahO' });
  // tree + charpai + people (plan)
  s += CI(sx0 + 24, sy0 + 26, 17, { fill: C.oliveM, c: C.olive, w: 0.8, op: 0.9 }) + CI(sx0 + 24, sy0 + 26, 2, { fill: C.olive });
  s += R(sx0 + sw - 40, sy0 + sw - 34, 24, 13, { fill: C.sand, c: C.ink, w: 0.7 });
  [[sx0 + sw - 46, sy0 + sw - 27], [sx0 + sw - 10, sy0 + sw - 27], [sx0 + sw - 28, sy0 + sw - 15]].forEach((p) => { s += CI(p[0], p[1], 3.2, { fill: C.ink }); });
  [[sx0 + 56, sy0 + 76], [sx0 + 66, sy0 + 84], [sx0 + 50, sy0 + 88]].forEach((p) => { s += CI(p[0], p[1], 2.4, { fill: C.ink }); });
  s += R(cx - 34, cy - 7, 68, 14, { fill: C.paper, op: 0.85 });
  s += tag(cx, cy + 3.5, 'SHARED SEHAN', { anchor: 'middle', size: 8.5 });
  [[px + 100, py + 46], [px + 100, py + S - 34], [px + 40, cy + 34], [px + S - 40, cy - 30]].forEach((p) => {
    s += lab(p[0], p[1], 'home', { anchor: 'middle', style: 'italic', size: 10 });
  });

  // ---- from private to shared ----
  const rx = 338;
  s += sub(rx, 128, 'FROM PRIVATE TO SHARED');
  const bw = 112, bg = 14;
  [['HOUSE', 'private', C.sand], ['DOORSTEP', 'threshold', 'url(#thresh)'], ['SEHAN', 'shared', C.oliveL]].forEach((b, i) => {
    const x = rx + i * (bw + bg);
    s += R(x, 146, bw, 40, { fill: b[2], c: C.ink, w: 1 });
    s += R(x + 18, 152, bw - 36, 14, { fill: C.paper, op: 0.85 });
    s += tag(x + bw / 2, 163, b[0], { anchor: 'middle', size: 9.5 });
    s += lab(x + bw / 2, 180, b[1], { anchor: 'middle', style: 'italic' });
    if (i < 2) s += L(x + bw + 1, 166, x + bw + bg - 1, 166, { w: 1.2, m: 'ah' });
  });
  // mini transition section
  const tg = 290;
  s += R(rx, 224, 118, tg - 224, { fill: C.sandL });
  s += R(rx, 214, 126, 10, { fill: C.ink });
  s += R(rx + 118, 224, 8, 18, { fill: C.ink });
  s += R(rx + 126, tg - 6, 40, 6, { fill: 'url(#thresh)', c: C.ink, w: 0.6 });
  s += L(rx + 166, tg, 716, tg, { w: 0.6, c: C.oliveM });
  s += fig(rx + 90, tg, 52, { g: 'w', pose: 'walk', dir: 1 });
  s += fig(rx + 146, tg - 6, 52, { g: 'w', dir: 1, arms: ['down', 'fwd'] });
  s += fig(rx + 228, tg, 52, { g: 'w', dir: -1, arms: ['down', 'fwd'] });
  s += fig(rx + 268, tg, 34, { g: 'c', pose: 'walk', dir: 1, arms: ['up', 'up'] });
  s += fig(rx + 306, tg, 32, { g: 'cg', pose: 'walk', dir: -1, arms: ['out', 'up'] });
  s += fig(rx + 352, tg, 52, { g: 'm', dir: -1, arms: ['down', 'fwd'] });
  s += ground(rx, 716, tg, { depth: 8, w: 1.5 });
  s += R(rx, tg + 12, 126, 6, { fill: C.sand }) + R(rx + 126, tg + 12, 40, 6, { fill: 'url(#thresh)' }) + R(rx + 166, tg + 12, 716 - rx - 166, 6, { fill: C.oliveL });
  s += lab(rx + 60, tg + 30, 'roofed · private', { anchor: 'middle', size: 9.5 });
  s += lab(rx + 146, tg + 30, 'step', { anchor: 'middle', size: 9.5 });
  s += lab(rx + 270, tg + 30, 'open to sky · shared', { anchor: 'middle', size: 9.5 });

  // balance
  const bx = 527, by = 380;
  s += PG([[bx, by], [bx - 16, by + 24], [bx + 16, by + 24]], { fill: C.ink });
  s += L(bx - 26, by + 24, bx + 26, by + 24, { w: 1.4 });
  s += L(bx - 140, by, bx + 140, by, { w: 2.4, cap: 'round' });
  // left pan: house
  s += L(bx - 120, by, bx - 120, by - 8, { w: 1 });
  s += PG([[bx - 140, by - 8], [bx - 140, by - 28], [bx - 120, by - 42], [bx - 100, by - 28], [bx - 100, by - 8]], { fill: C.sand, c: C.ink, w: 1 });
  // right pan: group
  s += R(bx + 96, by - 4, 50, 4, { fill: C.oliveL, c: C.ink, w: 0.6 });
  s += fig(bx + 106, by - 4, 34, { g: 'w' }) + fig(bx + 121, by - 4, 36, { g: 'm', dir: -1 }) + fig(bx + 136, by - 4, 22, { g: 'c', dir: -1 });
  s += lab(bx - 120, by + 18, 'family life', { anchor: 'middle', style: 'italic' });
  s += lab(bx + 121, by + 18, 'community life', { anchor: 'middle', style: 'italic' });
  s += tag(bx, by + 42, 'KEPT IN BALANCE', { anchor: 'middle', size: 9, fill: C.olive });

  // ---- sectional perspective ----
  s += sub(0, 458, 'SEHAN IN USE — EVERYDAY SOCIAL LIFE');
  const gy = 628, top = 492, VP = [370, 562], t = 0.42;
  const bp = (p) => [p[0] + (VP[0] - p[0]) * t, p[1] + (VP[1] - p[1]) * t];
  const lx = 156, rxx = 584;
  const blT = bp([lx, top]), blB = bp([lx, gy]), brT = bp([rxx, top]), brB = bp([rxx, gy]);
  // floor
  s += PG([[lx, gy], blB, brB, [rxx, gy]], { fill: C.oliveXL });
  for (let x = lx; x <= rxx + 0.1; x += 26.75) { const b = bp([x, gy]); s += L(x, gy, b[0], b[1], { w: 0.4, c: C.oliveM }); }
  [0.1, 0.2, 0.3].forEach((tt) => { const yy = gy + (VP[1] - gy) * tt; const xa = lx + (VP[0] - lx) * tt, xb = rxx + (VP[0] - rxx) * tt; s += L(xa, yy, xb, yy, { w: 0.4, c: C.oliveM }); });
  // receding facades
  s += PG([[lx, top], blT, blB, [lx, gy]], { fill: C.paper2, c: C.ink2, w: 0.7 });
  s += PG([[rxx, top], brT, brB, [rxx, gy]], { fill: C.paper2, c: C.ink2, w: 0.7 });
  const onL = (u, v) => { const yT = top + (blT[1] - top) * u, yB = gy + (blB[1] - gy) * u; return [lx + (blT[0] - lx) * u, yT + (yB - yT) * v]; };
  const onR = (u, v) => { const yT = top + (brT[1] - top) * u, yB = gy + (brB[1] - gy) * u; return [rxx + (brT[0] - rxx) * u, yT + (yB - yT) * v]; };
  s += PG([onL(0.45, 0.42), onL(0.75, 0.42), onL(0.75, 1), onL(0.45, 1)], { fill: C.sandD, c: C.ink2, w: 0.6 });
  s += PG([onR(0.4, 0.3), onR(0.7, 0.3), onR(0.7, 0.62), onR(0.4, 0.62)], { fill: C.paper, c: C.ink2, w: 0.6 });
  // back wall (far houses)
  s += R(blT[0], blT[1], brT[0] - blT[0], blB[1] - blT[1], { fill: '#E7E1D4', c: C.ink2, w: 0.8 });
  s += R(blT[0], blT[1] - 7, brT[0] - blT[0], 7, { fill: C.ink2 });
  const bwX = blT[0], bwW = brT[0] - blT[0], bwY = blT[1], bwH = blB[1] - blT[1];
  [[0.12, 'd'], [0.3, 'w'], [0.55, 'd'], [0.76, 'w']].forEach(([u, k]) => {
    if (k === 'd') s += R(bwX + bwW * u, bwY + bwH * 0.38, bwW * 0.08, bwH * 0.62, { fill: C.sandD, c: C.ink2, w: 0.6 });
    else s += R(bwX + bwW * u, bwY + bwH * 0.3, bwW * 0.1, bwH * 0.28, { fill: C.paper, c: C.ink2, w: 0.6 });
  });
  s += L(bwX + bwW * 0.5, bwY - 7, bwX + bwW * 0.5, bwY + bwH, { w: 0.9, c: C.ink2 });
  // sky hint
  s += L(blT[0], blT[1] - 7, lx, top - 12, { w: 0.5, c: C.ink3, dash: '2 3' });
  // left house (cut)
  s += R(0, top, lx - 10, gy - top, { fill: C.sandL });
  s += R(0, top - 12, lx, 12, { fill: C.ink });
  s += R(lx - 10, top, 10, 64, { fill: C.ink });
  s += R(rxx + 10, top, PW - rxx - 10, gy - top, { fill: C.sandL });
  s += R(rxx, top - 12, PW - rxx, 12, { fill: C.ink });
  s += R(rxx, top, 10, 64, { fill: C.ink });
  s += ground(0, PW, gy, { depth: 12 });
  // people
  s += fig(96, gy, 70, { g: 'w', pose: 'walk', dir: 1 });
  s += fig(652, gy, 72, { g: 'm', dir: -1, arms: ['down', 'down'] });
  s += charpai(186, 270, gy, 22);
  s += fig(203, gy, 70, { g: 'w', pose: 'sit', seat: 22, dir: 1, arms: ['fwd', 'low'] });
  s += fig(254, gy, 70, { g: 'w', pose: 'sit', seat: 22, dir: -1, arms: ['fwd', 'low'] });
  s += P(`M218,${gy - 26} q11,8 22,0 z`, { fill: C.sandD, c: C.ink, w: 0.7 });
  s += fig(296, gy, 70, { g: 'w', pose: 'floor', dir: -1, arms: ['down', 'low'] });
  s += P(`M268,${gy} l2,-10 l14,0 l2,10 z`, { fill: C.sandD, c: C.ink, w: 0.6 });
  s += fig(346, gy, 44, { g: 'c', pose: 'walk', dir: 1, arms: ['up', 'out'] });
  s += fig(392, gy, 42, { g: 'cg', pose: 'walk', dir: -1, arms: ['out', 'up'] });
  s += fig(424, gy, 38, { g: 'c', dir: -1, arms: ['up', 'up'] });
  s += CI(371, gy - 46, 5, { fill: C.olive });
  s += P(`M352,${gy - 40} q18,-22 15,-4`, { c: C.ink3, w: 0.6, dash: '2 2' });
  s += fig(476, gy, 74, { g: 'm', dir: 1, arms: ['down', 'fwd'] });
  s += fig(510, gy, 70, { g: 'w', dir: -1, arms: ['down', 'down'] });
  s += fig(546, gy, 74, { g: 'm', dir: -1, arms: ['hip', 'fwd'] });
  s += lead(lx - 5, gy - 40, 112, 534, 'door to sehan', { anchor: 'end' });
  s += cap(240, gy + 26, 'women share time & work', { size: 10.5 });
  s += cap(386, gy + 26, 'children play together', { size: 10.5 });
  s += cap(512, gy + 26, 'neighbours gather', { size: 10.5 });
  return s;
}

// =====================================================================
// 03 COMMERCIAL AREA
// =====================================================================
function cluster(cx, cy, n = 84) {
  const h = n / 2, d = n * 0.3;
  let s = R(cx - h, cy - h, n, n, { fill: C.ink });
  s += R(cx - h + 3, cy - h + 3, n - 6, d - 4, { fill: C.sand });
  s += R(cx - h + 3, cy + h - d + 1, n - 6, d - 4, { fill: C.sand });
  s += R(cx - h + 3, cy - h + d + 1, d - 4, n - 2 * d - 2, { fill: C.sandL });
  s += R(cx + h - d + 1, cy - h + d + 1, d - 4, n - 2 * d - 2, { fill: C.sandL });
  s += R(cx - h + d + 1, cy - h + d + 1, n - 2 * d - 2, n - 2 * d - 2, { fill: 'url(#paveS)' });
  return s;
}
function p3() {
  let s = header('03', 'COMMERCIAL AREA', 'daily needs · local trade · meeting point',
    'One centralised commercial area, shared by all residential clusters.', C.lgrey);

  s += sub(0, 128, 'ONE COMMERCIAL AREA, SHARED BY ALL');
  const cx = 190, cy = 290;
  // catchment rings
  s += CI(cx, cy, 128, { c: C.ink3, w: 0.6, dash: '3 4' });
  // streets
  s += R(4, cy - 14, 372, 28, { fill: '#E6E1D6', c: 'none' }) + R(cx - 14, 146, 28, 284, { fill: '#E6E1D6', c: 'none' });
  s += L(4, cy - 14, cx - 14, cy - 14, { w: 0.7, c: C.ink2 }) + L(cx + 14, cy - 14, 376, cy - 14, { w: 0.7, c: C.ink2 });
  s += L(4, cy + 14, cx - 14, cy + 14, { w: 0.7, c: C.ink2 }) + L(cx + 14, cy + 14, 376, cy + 14, { w: 0.7, c: C.ink2 });
  s += L(cx - 14, 146, cx - 14, cy - 14, { w: 0.7, c: C.ink2 }) + L(cx + 14, 146, cx + 14, cy - 14, { w: 0.7, c: C.ink2 });
  s += L(cx - 14, cy + 14, cx - 14, 430, { w: 0.7, c: C.ink2 }) + L(cx + 14, cy + 14, cx + 14, 430, { w: 0.7, c: C.ink2 });
  // clusters
  const cl = [[70, 200], [310, 200], [70, 380], [310, 380]];
  cl.forEach((p) => { s += cluster(p[0], p[1], 80); });
  // arrows to centre
  cl.forEach((p) => {
    const dx = Math.sign(cx - p[0]), dy = Math.sign(cy - p[1]);
    s += P(`M${p[0] + dx * 44},${p[1] + dy * 20} Q${p[0] + dx * 80},${p[1] + dy * 22} ${cx - dx * 58},${cy - dy * 40}`, { c: C.olive, w: 1.5, m: 'ahO' });
  });
  // commercial block
  s += R(cx - 62, cy - 42, 124, 84, { c: C.ink2, w: 0.7, dash: '3 2' });
  s += R(cx - 54, cy - 34, 108, 68, { fill: C.lgrey, c: C.ink, w: 2 });
  for (let i = 1; i < 6; i++) s += L(cx - 54 + i * 18, cy - 34, cx - 54 + i * 18, cy + 34, { w: 0.8, c: C.ink });
  s += L(cx - 54, cy, cx + 54, cy, { w: 0.6, c: C.ink2 });
  s += R(cx - 54, cy - 34, 108, 8, { fill: C.ink2 }) + R(cx - 54, cy + 26, 108, 8, { fill: C.ink2 });
  s += R(cx - 64, cy + 50, 128, 30, { fill: C.paper });
  s += tag(cx, cy + 62, 'COMMERCIAL AREA', { anchor: 'middle', size: 9.5 });
  s += lab(cx, cy + 76, 'all shops in one place', { anchor: 'middle', style: 'italic', size: 10 });
  cl.forEach((p, i) => {
    const y = i < 2 ? p[1] - 48 : p[1] + 56;
    s += lab(p[0], y, 'homes + sehan', { anchor: 'middle', style: 'italic', size: 10 });
  });

  // ---- local economy cycle ----
  s += sub(404, 128, 'LOCAL ECONOMY');
  const ex = 565, ey = 292, er = 84;
  const ang = [-90, 0, 90, 180];
  const nodeFill = [C.sand, C.lgrey, C.oliveL, C.olive];
  for (let i = 0; i < 4; i++) {
    const a1 = (ang[i] + 17) * Math.PI / 180, a2 = (ang[i] + 73) * Math.PI / 180;
    s += P(`M${f(ex + er * Math.cos(a1))},${f(ey + er * Math.sin(a1))} A${er},${er} 0 0 1 ${f(ex + er * Math.cos(a2))},${f(ey + er * Math.sin(a2))}`, { c: C.olive, w: 1.8, m: 'ahO' });
  }
  const np = ang.map((a) => [ex + er * Math.cos(a * Math.PI / 180), ey + er * Math.sin(a * Math.PI / 180)]);
  np.forEach((p, i) => { s += CI(p[0], p[1], 21, { fill: nodeFill[i], c: C.ink, w: 1.1 }); });
  // icons
  s += fig(np[0][0] - 3, np[0][1] + 14, 28, { g: 'w', arms: ['down', 'down'] }) + R(np[0][0] + 4, np[0][1] - 2, 8, 9, { fill: C.paper, c: C.ink, w: 0.8 });
  s += P(`M${np[1][0] - 12},${np[1][1] - 4} l24,0 l-3,-7 l-18,0 z`, { fill: C.ink }) + R(np[1][0] - 10, np[1][1] - 4, 20, 14, { c: C.ink, w: 1.1 }) + L(np[1][0], np[1][1] - 4, np[1][0], np[1][1] + 10, { w: 0.8 });
  [6, 1, -4].forEach((dy, k) => { s += `<ellipse cx="${f(np[2][0] + (k - 1) * 2)}" cy="${f(np[2][1] + dy)}" rx="9" ry="3.2" fill="${C.sandD}" stroke="${C.ink}" stroke-width="0.8"/>`; });
  s += R(np[3][0] - 10, np[3][1] + 2, 5, 8, { fill: C.paper }) + R(np[3][0] - 3, np[3][1] - 3, 5, 13, { fill: C.paper }) + R(np[3][0] + 4, np[3][1] - 9, 5, 19, { fill: C.paper });
  // labels
  s += tag(np[0][0], np[0][1] - 30, 'RESIDENTS BUY', { anchor: 'middle', size: 9 });
  s += tag(np[1][0] + 28, np[1][1] - 2, 'SHOPS', { size: 9 }) + tag(np[1][0] + 28, np[1][1] + 10, 'EARN', { size: 9 });
  s += tag(np[2][0], np[2][1] + 36, 'INCOME RE-SPENT LOCALLY', { anchor: 'middle', size: 9 });
  s += tag(np[3][0] - 28, np[3][1] - 2, 'ECONOMY', { anchor: 'end', size: 9 }) + tag(np[3][0] - 28, np[3][1] + 10, 'GROWS', { anchor: 'end', size: 9 });
  // centre
  s += CI(ex, ey - 14, 11, { fill: C.sandD, c: C.ink, w: 1 }) + CI(ex, ey - 14, 7, { c: C.ink, w: 0.6 });
  s += T(ex, ey + 10, ['money stays', 'in the neighbourhood'], { size: 10, style: 'italic', anchor: 'middle', fill: C.ink, lh: 1.25 });

  // ---- shops street elevation ----
  s += sub(0, 458, 'AT THE SHOPS — DAILY EXCHANGE');
  const gy = 628, ft = 480, ot = 528;
  s += R(0, ft, PW, ot - ft, { fill: C.paper2, c: 'none' });
  s += L(0, ft, PW, ft, { w: 1.6 });
  s += R(0, ft - 8, PW, 8, { fill: C.ink2 });
  const bays = [[8, 242], [252, 488], [498, 732]];
  const goods = [C.sandD, C.olive, C.oliveM, C.grey, C.sand, C.ink2];
  bays.forEach(([a, b], bi) => {
    s += R(a + 22, ft + 10, b - a - 44, 16, { fill: C.lgrey, c: C.ink2, w: 0.6 });
    s += R(a, ot, b - a, gy - ot, { fill: '#E9E3D6', c: C.ink, w: 1.2 });
    [552, 572, 592].forEach((yy, k) => {
      s += L(a + 10, yy, b - 10, yy, { w: 1, c: C.ink2 });
      for (let x = a + 14, j = 0; x < b - 20; x += 13 + ((j * 7 + bi * 3 + k * 5) % 9), j++) {
        const hgt = 7 + ((j * 5 + k * 3 + bi) % 7);
        s += R(x, yy - hgt, 8 + ((j + k) % 3) * 2, hgt, { fill: goods[(j + k + bi) % goods.length] });
      }
    });
    // awning
    let aw = `M${a - 4},${ot - 4} L${b + 4},${ot - 4} L${b + 4},${ot + 8}`;
    const nsc = Math.round((b - a + 8) / 20);
    const sw = (b - a + 8) / nsc;
    for (let i = nsc - 1; i >= 0; i--) aw += ` Q${f(a - 4 + sw * (i + 0.5))},${ot + 16} ${f(a - 4 + sw * i)},${ot + 8}`;
    aw += ' Z';
    s += P(aw, { fill: bi === 1 ? C.oliveL : C.sand, c: C.ink, w: 1 });
  });
  [0, 242, 488, 732].forEach((x) => { s += R(x, ft, 8, gy - ft, { fill: 'url(#hatch)', c: C.ink, w: 0.8 }); });
  // shop 1: buying daily needs
  s += fig(70, gy, 74, { g: 'm', dir: 1, arms: ['down', 'fwd'] });
  s += R(30, gy - 38, 96, 38, { fill: C.sandL, c: C.ink, w: 1.1 }) + L(30, gy - 32, 126, gy - 32, { w: 0.6, c: C.ink2 });
  s += fig(168, gy, 72, { g: 'w', dir: -1, arms: ['down', 'fwd'] });
  s += R(186, gy - 40, 10, 12, { fill: C.oliveM, c: C.ink, w: 0.6 });
  s += P('M100,548 Q120,540 140,548', { c: C.olive, w: 1.3, m: 'ahO' }) + R(102, 527, 36, 14, { fill: C.paper, c: C.olive, w: 0.6 }) + lab(120, 537.5, 'goods', { anchor: 'middle', size: 9.5, fill: C.olive });
  s += P('M140,574 Q120,582 100,574', { c: C.ink, w: 1.3, m: 'ah' }) + R(97, 582, 46, 14, { fill: C.paper, c: C.ink, w: 0.6 }) + lab(120, 592.5, 'payment', { anchor: 'middle', size: 9.5 });
  // shop 2: meeting & chatting
  s += fig(444, gy, 74, { g: 'm', dir: -1, arms: ['down', 'down'] });
  s += R(404, gy - 38, 76, 38, { fill: C.sandL, c: C.ink, w: 1.1 });
  s += fig(306, gy, 74, { g: 'm', dir: 1, arms: ['down', 'fwd'] });
  s += fig(340, gy, 70, { g: 'w', dir: -1, arms: ['down', 'down'] });
  s += fig(374, gy, 72, { g: 'm', dir: -1, arms: ['hip', 'fwd'] });
  // shop 3: familiar faces
  s += fig(566, gy, 74, { g: 'm', dir: 1, arms: ['down', 'fwd'] });
  s += R(520, gy - 38, 82, 38, { fill: C.sandL, c: C.ink, w: 1.1 });
  s += fig(630, gy, 74, { g: 'm', dir: -1, arms: ['down', 'fwd'] });
  s += fig(664, gy, 44, { g: 'c', dir: -1, arms: ['up', 'down'] });
  s += ground(0, PW, gy, { depth: 12 });
  s += cap(125, gy + 26, 'buying daily needs', { size: 10.5 });
  s += cap(370, gy + 26, 'meeting & chatting', { size: 10.5 });
  s += cap(615, gy + 26, 'familiar faces, trust', { size: 10.5 });
  return s;
}

// =====================================================================
// 04 WOMEN'S TAILORING CENTRE
// =====================================================================
function garment(x, y, w, h, fill) {
  // kameez on a hanger
  return P(`M${x},${y - 6} l0,4`, { c: C.ink, w: 0.8 }) +
    P(`M${x - w * 0.2},${y} L${x - w / 2},${y + h * 0.12} L${x - w / 2 + 2},${y + h * 0.3} L${x - w * 0.32},${y + h * 0.26} L${x - w * 0.36},${y + h} L${x + w * 0.36},${y + h} L${x + w * 0.32},${y + h * 0.26} L${x + w / 2 - 2},${y + h * 0.3} L${x + w / 2},${y + h * 0.12} L${x + w * 0.2},${y} Q${x},${y + h * 0.12} ${x - w * 0.2},${y} Z`, { fill, c: C.ink, w: 0.8 });
}
function machine(x, y) {
  // sewing machine silhouette sitting on y
  return P(`M${x},${y} l0,-6 l6,0 l0,-16 q0,-4 4,-4 l26,0 q4,0 4,4 l0,10 l-6,0 l0,-6 l-20,0 l0,12 l26,0 l0,6 z`, { fill: C.ink }) +
    L(x + 34, y - 10, x + 34, y - 2, { w: 1, c: C.ink });
}
function p4() {
  let s = header('04', "WOMEN'S TAILORING CENTRE", 'learn · work together · earn · confidence',
    'A shared workroom where skill becomes income and independence.', C.olive);

  s += sub(0, 128, 'INSIDE THE TAILORING CENTRE');
  const gy = 408, top = 168, VP = [370, 322], t = 0.38;
  const bp = (p) => [p[0] + (VP[0] - p[0]) * t, p[1] + (VP[1] - p[1]) * t];
  const xl = 12, xr = 728;
  const a = bp([xl, top]), b = bp([xr, top]), c2 = bp([xr, gy]), d2 = bp([xl, gy]);
  s += PG([[xl, top], [xr, top], b, a], { fill: C.paper2 });
  s += PG([[xl, gy], [xr, gy], c2, d2], { fill: C.sandL });
  for (let x = xl; x <= xr + 1; x += 44.75) { const q = bp([x, gy]); s += L(x, gy, q[0], q[1], { w: 0.4, c: C.sandD }); }
  [0.12, 0.24].forEach((tt) => { const yy = gy + (VP[1] - gy) * tt; s += L(xl + (VP[0] - xl) * tt, yy, xr + (VP[0] - xr) * tt, yy, { w: 0.4, c: C.sandD }); });
  s += PG([[xl, top], a, d2, [xl, gy]], { fill: '#E8E2D5', c: C.ink2, w: 0.6 });
  s += PG([[xr, top], b, c2, [xr, gy]], { fill: '#E8E2D5', c: C.ink2, w: 0.6 });
  s += R(a[0], a[1], b[0] - a[0], d2[1] - a[1], { fill: '#EDE7DB', c: C.ink2, w: 0.8 });
  // two high windows (as in original)
  const W = b[0] - a[0];
  [[0.14, 0.24], [0.62, 0.24]].forEach(([u, w]) => {
    const x = a[0] + W * u, ww = W * w;
    s += R(x, a[1] + 16, ww, 48, { fill: C.paper, c: C.ink, w: 1 }) + L(x + ww / 2, a[1] + 16, x + ww / 2, a[1] + 64, { w: 0.8 }) + L(x, a[1] + 40, x + ww, a[1] + 40, { w: 0.5, c: C.ink2 });
    // light falling
    s += PG([[x, a[1] + 64], [x + ww, a[1] + 64], [x + ww + 40, d2[1] + 20], [x + 20, d2[1] + 20]], { fill: C.paper, op: 0.35 });
  });
  // cut envelope
  s += R(0, top - 12, PW, 12, { fill: C.ink });
  s += R(0, top, xl, gy - top, { fill: C.ink }) + R(xr, top, PW - xr, gy - top, { fill: C.ink });
  s += ground(0, PW, gy, { depth: 12 });

  // learning from a trainer
  s += table(78, 172, gy, 34, { fill: C.paper });
  s += R(92, gy - 38, 58, 4, { fill: C.oliveM }) + P(`M100,${gy - 38} l14,-2 l12,2`, { c: C.ink, w: 0.6 });
  s += fig(58, gy, 82, { g: 'w', dir: 1, arms: ['down', 'fwd'] });
  s += stool(198, gy, 24, 14);
  s += fig(196, gy, 76, { g: 'w', pose: 'sit', seat: 24, dir: -1, arms: ['fwd', 'fwd'] });
  s += fig(236, gy, 78, { g: 'w', dir: -1, arms: ['down', 'hip'] });
  // cutting table
  s += fig(296, gy, 80, { g: 'w', dir: 1, arms: ['low', 'low'] });
  s += fig(392, gy, 80, { g: 'w', dir: -1, arms: ['low', 'low'] });
  s += table(278, 412, gy, 38, { fill: C.paper });
  s += R(288, gy - 42, 112, 4, { fill: C.olive }) + P(`M300,${gy - 42} l20,-3 l26,3 M352,${gy - 42} l18,-2 l18,2`, { c: C.paper, w: 0.6 });
  s += CI(342, gy - 46, 2.2, { c: C.ink, w: 0.8 }) + CI(348, gy - 46, 2.2, { c: C.ink, w: 0.8 }) + L(344, gy - 47, 356, gy - 52, { w: 0.9 }) + L(346, gy - 47, 358, gy - 49, { w: 0.9 });
  // stitching
  s += table(432, 516, gy, 32, { fill: C.paper });
  s += machine(450, gy - 32);
  s += stool(540, gy, 24, 14);
  s += fig(538, gy, 76, { g: 'w', pose: 'sit', seat: 24, dir: -1, arms: ['fwd', 'fwd'] });
  s += fig(580, gy, 78, { g: 'w', dir: -1, arms: ['hip', 'down'] });
  // rack of finished garments
  s += L(612, 258, 704, 258, { w: 2 }) + L(616, 258, 614, gy, { w: 1.6 }) + L(700, 258, 702, gy, { w: 1.6 });
  s += L(606, gy, 624, gy, { w: 1.6 }) + L(694, gy, 712, gy, { w: 1.6 });
  [[630, C.sand], [650, C.oliveM], [670, C.oliveL], [690, C.sandD]].forEach(([x, col]) => { s += garment(x, 264, 22, 58, col); });
  s += lead(658, 255, 690, 222, 'finished garments', { anchor: 'end', dy: -4 });
  s += lead(580, 340, 560, 290, 'watching', { anchor: 'end' });
  s += cap(150, gy + 28, 'learning from a trainer', { size: 10.5 });
  s += cap(420, gy + 28, 'cutting & stitching together', { size: 10.5 });
  s += cap(658, gy + 28, 'finished garments', { size: 10.5 });

  // ---- process ----
  s += sub(0, 470, 'FROM SKILL TO INDEPENDENCE');
  const cy = 522, rr = 30;
  const steps = [
    ['LEARN', 'new skills', C.sandL, C.ink],
    ['PRACTISE', 'side by side', C.sand, C.ink],
    ['PRODUCE', 'garments', C.oliveL, C.ink],
    ['EARN', 'own income', C.oliveM, C.ink],
    ['CONFIDENCE', 'independence', C.olive, C.paper],
  ];
  const xs = steps.map((_, i) => 72 + i * 149);
  steps.forEach((st, i) => {
    const x = xs[i];
    s += CI(x, cy, rr, { fill: st[2], c: C.ink, w: 1.3 });
    if (i < 4) s += L(x + rr + 6, cy, xs[i + 1] - rr - 6, cy, { w: 1.3, m: 'ah' });
    s += T(x, cy + rr + 22, st[0], { font: 'head', size: 14, weight: 500, ls: 2, anchor: 'middle' });
    s += lab(x, cy + rr + 37, st[1], { anchor: 'middle', style: 'italic' });
    s += T(x + rr - 2, cy - rr + 6, `0${i + 1}`, { font: 'mono', size: 8.5, fill: C.ink2 });
  });
  // icons
  const ic = st => st;
  s += R(xs[0] + 2, cy - 14, 16, 12, { fill: C.paper, c: C.ink, w: 0.9 }) + fig(xs[0] - 9, cy + 18, 30, { g: 'w', arms: ['down', 'fwd'] });
  s += fig(xs[1] - 8, cy + 18, 30, { g: 'w', arms: ['down', 'fwd'] }) + fig(xs[1] + 9, cy + 18, 30, { g: 'w', arms: ['down', 'fwd'] });
  s += garment(xs[2], cy - 16, 30, 32, C.paper);
  [8, 3, -2, -7].forEach((dy, k) => { s += `<ellipse cx="${xs[3]}" cy="${cy + dy}" rx="11" ry="3.6" fill="${C.sandL}" stroke="${C.ink}" stroke-width="0.9"/>`; });
  s += R(xs[4] - 14, cy + 10, 28, 6, { fill: C.paper }) + fig(xs[4] - 4, cy + 10, 28, { g: 'w', fill: C.paper, arms: ['down', 'up'] }) + L(xs[4] + 12, cy + 6, xs[4] + 12, cy - 14, { w: 1.4, c: C.paper, m: 'ahS' });
  // return loop
  s += P(`M${xs[4]},${cy + rr + 46} L${xs[4]},${cy + rr + 58} L${xs[0]},${cy + rr + 58} L${xs[0]},${cy + rr + 46}`, { c: C.olive, w: 1.4, dash: '5 3', m: 'ahO' });
  s += R(232, cy + rr + 50, 276, 16, { fill: C.paper });
  s += T(370, cy + rr + 62, 'skill exchange — trained women teach new learners', { size: 10.5, style: 'italic', anchor: 'middle', fill: C.olive });
  // widening circle
  const wy = cy + rr + 88;
  [5, 10, 15].forEach((r0, k) => { s += CI(196, wy - 3, r0, { c: C.olive, w: 0.8, op: 1 - k * 0.25 }); });
  [[196, wy - 3], [204, wy - 9], [186, wy + 4], [208, wy + 6], [183, wy - 11]].forEach((p) => { s += CI(p[0], p[1], 1.8, { fill: C.olive }); });
  s += T(222, wy + 1, 'a widening circle of skilled, earning women', { size: 11, style: 'italic', fill: C.ink });
  void ic;
  return s;
}

// =====================================================================
// 05 INCREMENTAL GROWTH
// =====================================================================
function p5() {
  let s = header('05', 'INCREMENTAL GROWTH', 'family grows · house grows · stays in place',
    'The house grows with time, family size and savings — without relocation.', C.sandL);

  const k = 15.5;
  const built = { top: '#FBF8F1', left: C.sandL, right: C.sand, w: 1.1 };
  const added = { top: C.oliveXL, left: C.oliveL, right: C.oliveM, w: 1.4 };
  const fut = { top: 'none', left: 'none', right: 'none', c: C.ink3, w: 0.9, dash: '4 3', hidden: true };
  const stages = [
    ['STAGE 1', 'initial settlement', ['b', 'f', 'f', 'f'], 'room to grow'],
    ['STAGE 2', 'family grows', ['b', 'a', 'f', 'f'], '+ room'],
    ['STAGE 3', 'rooms added', ['b', 'b', 'a', 'f'], '+ upper floor'],
    ['STAGE 4', 'stable household', ['b', 'b', 'b', 'a'], 'new generation'],
  ];
  const fam = [
    [['m'], ['w']],
    [['m'], ['w'], ['c'], ['cg']],
    [['m'], ['w'], ['c'], ['cg'], ['c']],
    [['e'], ['ew'], ['m'], ['w'], ['c'], ['cg']],
  ];
  const vols = [[0, 0, 0, 4, 4, 3], [4, 0, 0, 2.4, 4, 3], [0, 0, 3, 4, 4, 2.8], [4, 0, 3, 2.4, 4, 2.8]];
  const gyF = 452;
  stages.forEach((st, i) => {
    const cx = 92.5 + 185 * i;
    s += T(cx, 136, st[0], { font: 'head', size: 15, weight: 500, ls: 2.4, anchor: 'middle' });
    s += lab(cx, 152, st[1], { anchor: 'middle', style: 'italic', size: 10.5 });
    const ox = cx - 15, oy = 292;
    const I = isoP(ox, oy, k);
    // plot
    s += PG([I(-0.7, -0.7, 0), I(7.1, -0.7, 0), I(7.1, 4.7, 0), I(-0.7, 4.7, 0)], { fill: C.paper2, c: C.ink3, w: 0.6, dash: '1 2' });
    // shadow
    s += PG([I(0, 4, 0), I(6.4, 4, 0), I(6.4 + 1.4, 4 + 1.4 * 0.0, 0), I(6.4, 4.0, 0)], { fill: 'none' });
    const order = [0, 1, 2, 3];
    // solid first, future after
    const style = (code) => (code === 'b' ? built : code === 'a' ? added : fut);
    order.filter((j) => st[2][j] !== 'f').forEach((j) => {
      const v = vols[j];
      s += isoBox(I, ...v, style(st[2][j]));
      // openings on built/added volumes
      if (j === 0) { s += isoOpen(I, 'L', 4, 1.0, 0, 1.9, 2.1, { fill: C.ink2 }) + isoOpen(I, 'L', 4, 2.6, 1.0, 3.5, 2.1, { fill: C.paper }) + isoOpen(I, 'R', 4, 1.2, 1.0, 2.6, 2.1, { fill: C.paper }); }
      if (j === 1) { s += isoOpen(I, 'L', 4, 4.7, 1.0, 5.7, 2.1, { fill: C.paper }) + isoOpen(I, 'R', 6.4, 1.3, 1.0, 2.7, 2.1, { fill: C.paper }); }
      if (j === 2) { s += isoOpen(I, 'L', 4, 0.8, 3.9, 1.8, 5.0, { fill: C.paper }) + isoOpen(I, 'L', 4, 2.5, 3.9, 3.5, 5.0, { fill: C.paper }) + isoOpen(I, 'R', 4, 1.2, 3.9, 2.6, 5.0, { fill: C.paper }); }
      if (j === 3) { s += isoOpen(I, 'L', 4, 4.7, 3.9, 5.7, 5.0, { fill: C.paper }) + isoOpen(I, 'R', 6.4, 1.3, 3.9, 2.7, 5.0, { fill: C.paper }); }
    });
    order.filter((j) => st[2][j] === 'f').forEach((j) => { s += isoBox(I, ...vols[j], fut); });
    // stage annotation
    const isFuture = i === 0;
    const ty = 404;
    if (isFuture) s += R(cx - 46, ty - 11, 92, 16, { c: C.ink3, w: 0.8, dash: '3 2', fill: C.paper });
    else s += R(cx - 48, ty - 11, 96, 16, { fill: C.olive });
    s += T(cx, ty + 1, st[3], { size: 10, weight: 600, anchor: 'middle', fill: isFuture ? C.ink2 : C.paper, ls: 0.4 });
    // family figures
    const fm = fam[i], n = fm.length, sp = 17;
    fm.forEach((g, j) => {
      const x = cx - ((n - 1) * sp) / 2 + j * sp;
      const isC = g[0] === 'c' || g[0] === 'cg';
      const small = i === 3 && isC;
      const H = isC ? (small ? 20 : (i === 2 ? 28 : 24)) : 36;
      s += fig(x, gyF, H, { g: g[0], dir: j % 2 ? -1 : 1, arms: g[0] === 'e' ? ['down', 'cane'] : ['down', 'down'], fill: (i > 0 && j >= stages[i - 1] && false) ? C.olive : C.ink });
    });
    s += L(cx - 70, gyF, cx + 70, gyF, { w: 0.8, c: C.ink2 });
  });
  // timeline
  const ty = 472;
  s += L(6, ty, 730, ty, { w: 1.3, m: 'ah' });
  [92.5, 277.5, 462.5, 647.5].forEach((x) => { s += L(x, ty - 5, x, ty + 5, { w: 1.2 }); });
  [185, 370, 555].forEach((x) => { s += L(x, 130, x, 452, { w: 0.5, c: C.grey, dash: '2 4' }); });
  s += R(268, ty - 9, 204, 18, { fill: C.paper });
  s += T(370, ty + 4, 'TIME · FAMILY SIZE · SAVINGS', { size: 9.5, weight: 600, ls: 2, anchor: 'middle', fill: C.olive });

  // ---- rooms follow the family ----
  s += sub(0, 512, 'ROOMS FOLLOW THE FAMILY');
  const ox = 34, oy = 664, gw = 300, gh = 120;
  s += L(ox, oy, ox + gw, oy, { w: 1.1, m: 'ah' }) + L(ox, oy, ox, oy - gh, { w: 1.1, m: 'ah' });
  s += P(`M${ox},${oy - 22} C${ox + 70},${oy - 30} ${ox + 150},${oy - 62} ${ox + gw - 12},${oy - 104}`, { c: C.ink, w: 2 });
  const sx = [0, 70, 140, 210, gw - 12];
  const sy = [oy - 16, oy - 36, oy - 66, oy - 92];
  let d = `M${ox},${sy[0]}`;
  for (let i = 0; i < 4; i++) { d += ` L${ox + sx[i + 1]},${sy[i]}`; if (i < 3) d += ` L${ox + sx[i + 1]},${sy[i + 1]}`; }
  s += P(d, { c: C.olive, w: 2, dash: '6 4' });
  ['S1', 'S2', 'S3', 'S4'].forEach((t, i) => { const x = ox + 35 + i * 70; s += L(x, oy, x, oy + 4, { w: 0.8 }) + T(x, oy + 15, t, { font: 'mono', size: 8.5, anchor: 'middle', fill: C.ink2 }); });
  s += L(ox + 14, oy - 112, ox + 38, oy - 112, { w: 2 }) + lab(ox + 44, oy - 108.5, 'family size');
  s += L(ox + 14, oy - 96, ox + 38, oy - 96, { w: 2, c: C.olive, dash: '6 4' }) + lab(ox + 44, oy - 92.5, 'rooms added');
  s += lab(ox + gw, oy + 15, 'time', { anchor: 'end', style: 'italic' });

  // ---- staying, not moving ----
  s += sub(392, 512, 'STAYING, NOT MOVING');
  const hx = 520, hy = 600;
  s += CI(hx, hy, 64, { fill: C.oliveXL, c: C.olive, w: 1, dash: '4 3' });
  s += CI(hx, hy, 34, { fill: C.sandL, c: C.ink, w: 1 });
  for (let i = 0; i < 8; i++) {
    const a = (i * 45 + 22.5) * Math.PI / 180, x = hx + 64 * Math.cos(a), y = hy + 64 * Math.sin(a);
    s += PG([[x - 6, y + 5], [x - 6, y - 2], [x, y - 7], [x + 6, y - 2], [x + 6, y + 5]], { fill: C.paper, c: C.ink, w: 0.8 });
  }
  s += PG([[hx - 14, hy + 12], [hx - 14, hy - 3], [hx, hy - 15], [hx + 14, hy - 3], [hx + 14, hy + 12]], { fill: C.sand, c: C.ink, w: 1.2 });
  s += PG([[hx - 20, hy + 16], [hx - 20, hy - 7], [hx, hy - 23], [hx + 20, hy - 7], [hx + 20, hy + 16]], { c: C.olive, w: 0.9, dash: '3 2' });
  s += lead(hx + 30, hy + 16, 640, hy + 30, 'family');
  s += lead(hx + 58, hy - 28, 640, hy - 46, 'neighbours');
  s += lead(hx + 20, hy - 10, 640, hy - 8, 'home grows in place');
  s += cap(hx + 30, 690, 'home grows in place — neighbours stay neighbours', { size: 10.5 });
  return s;
}

// =====================================================================
// 06 COMMUNITY NETWORK
// =====================================================================
function icon(kind, x, y, col = C.ink) {
  switch (kind) {
    case 'house': return PG([[x - 11, y + 9], [x - 11, y - 3], [x, y - 12], [x + 11, y - 3], [x + 11, y + 9]], { fill: C.paper, c: col, w: 1.2 }) + R(x - 3, y + 1, 6, 8, { fill: col });
    case 'sehan': return R(x - 12, y - 12, 24, 24, { fill: col }) + R(x - 7, y - 7, 14, 14, { fill: 'url(#paveS)' });
    case 'people': return fig(x - 8, y + 12, 22, { g: 'm', fill: col }) + fig(x + 1, y + 12, 21, { g: 'w', fill: col, dir: -1 }) + fig(x + 10, y + 12, 14, { g: 'c', fill: col, dir: -1 });
    case 'shop': return P(`M${x - 13},${y - 4} l26,0 l-3,-8 l-20,0 z`, { fill: col }) + R(x - 11, y - 4, 22, 14, { c: col, w: 1.2, fill: C.paper }) + L(x, y - 4, x, y + 10, { w: 1, c: col });
    case 'needle': return CI(x - 6, y + 6, 4, { c: col, w: 1.3 }) + CI(x + 6, y + 6, 4, { c: col, w: 1.3 }) + L(x - 3, y + 3, x + 7, y - 12, { w: 1.4, c: col }) + L(x + 3, y + 3, x - 7, y - 12, { w: 1.4, c: col });
    case 'grow': return R(x - 12, y + 2, 10, 9, { fill: C.paper, c: col, w: 1.1 }) + R(x - 2, y - 6, 10, 17, { fill: C.paper, c: col, w: 1.1 }) + R(x - 2, y - 14, 10, 8, { c: col, w: 1, dash: '2 1.5' }) + L(x + 12, y + 10, x + 12, y - 12, { w: 1.2, c: col, m: col === C.ink ? 'ah' : 'ahS' });
    default: return '';
  }
}
function p6() {
  let s = header('06', 'COMMUNITY NETWORK', 'one community at the centre',
    'Six social layers held together as one community.', C.oliveM);
  const cx = 370, cy = 400, R0 = 218;
  // rings
  [118, 160].forEach((r) => { s += CI(cx, cy, r, { c: C.grey, w: 0.7, dash: '2 4' }); });
  const nodes = [
    ['PRIVATE', 'FAMILY LIFE', '01', C.sand, C.ink, 'house'],
    ['SHARED', 'SEHAN', '02', C.oliveL, C.ink, 'sehan'],
    ['NEIGHBOURHOOD', 'INTERACTION', '02 · 03', 'url(#hatchO)', C.ink, 'people'],
    ['COMMERCIAL &', 'ECONOMIC LIFE', '03', C.lgrey, C.ink, 'shop'],
    ["WOMEN'S SKILLS &", 'EMPOWERMENT', '04', C.olive, C.paper, 'needle'],
    ['LONG-TERM', 'COMMUNITY', '05', C.paper, C.ink, 'grow'],
  ];
  const NW = 184, NH = 58;
  const pos = nodes.map((_, i) => { const a = (-90 + i * 60) * Math.PI / 180; return [cx + R0 * Math.cos(a), cy + R0 * Math.sin(a)]; });
  // rectangle boundary point from centre toward direction
  const edgePt = (p, q, pad = 0) => {
    const dx = q[0] - p[0], dy = q[1] - p[1];
    const tx = (NW / 2 + pad) / Math.abs(dx || 1e-6), ty = (NH / 2 + pad) / Math.abs(dy || 1e-6);
    const tt = Math.min(tx, ty);
    return [p[0] + dx * tt, p[1] + dy * tt];
  };
  // spokes
  pos.forEach((p) => {
    const dx = p[0] - cx, dy = p[1] - cy, d = Math.hypot(dx, dy);
    const a = [cx + dx / d * 76, cy + dy / d * 76];
    const b = edgePt(p, [cx, cy], 4);
    s += L(a[0], a[1], b[0], b[1], { w: 0.9, c: C.olive, dash: '3 3' });
  });
  // ring links
  const links = ['step out', 'meet daily', 'shop & chat', 'local income', 'confidence', 'grow in place'];
  pos.forEach((p, i) => {
    const q = pos[(i + 1) % 6];
    const a = edgePt(p, q, 6), b = edgePt(q, p, 6);
    s += L(a[0], a[1], b[0], b[1], { w: 1.5, m: 'ah', ms: 'ahs' });
    const mx = (p[0] + q[0]) / 2, my = (p[1] + q[1]) / 2;
    const dx = mx - cx, dy = my - cy, dd = Math.hypot(dx, dy);
    const lx = mx + dx / dd * 22, ly = my + dy / dd * 22;
    const anchor = Math.abs(dx) < 20 ? 'middle' : dx > 0 ? 'start' : 'end';
    const w = links[i].length * 6.2 + 10;
    const rx = anchor === 'middle' ? lx - w / 2 : anchor === 'start' ? lx - 5 : lx - w + 5;
    s += R(rx, ly - 10, w, 15, { fill: C.paper });
    s += T(lx, ly + 1.5, links[i], { size: 11, style: 'italic', anchor, fill: C.olive });
  });
  // centre
  s += CI(cx, cy, 74, { fill: C.olive, c: C.ink, w: 1.4 });
  s += CI(cx, cy, 66, { c: C.paper, w: 0.6, op: 0.6 });
  // mini community icon
  s += G(cx, cy - 22, R(-16, -16, 32, 32, { fill: C.paper }) + R(-12, -12, 24, 7, { fill: C.sand }) + R(-12, 5, 24, 7, { fill: C.sand }) + R(-12, -5, 6, 10, { fill: C.sandL }) + R(6, -5, 6, 10, { fill: C.sandL }) + R(-6, -5, 12, 10, { fill: C.oliveL }));
  s += T(cx, cy + 18, 'ONE', { font: 'head', size: 15, weight: 500, ls: 3, anchor: 'middle', fill: C.paper });
  s += T(cx, cy + 36, 'COMMUNITY', { font: 'head', size: 15, weight: 500, ls: 3, anchor: 'middle', fill: C.paper });
  // nodes
  nodes.forEach((n, i) => {
    const [x, y] = pos[i];
    s += R(x - NW / 2, y - NH / 2, NW, NH, { fill: n[3], c: C.ink, w: 1.3 });
    if (i === 5) s += R(x - NW / 2 + 3, y - NH / 2 + 3, NW - 6, NH - 6, { c: C.olive, w: 0.8 });
    const iconBg = i === 4 ? C.olive : C.paper;
    s += R(x - NW / 2 + 8, y - 20, 40, 40, { fill: iconBg, c: n[4], w: 0.8 });
    s += icon(n[5], x - NW / 2 + 28, y, n[4]);
    s += T(x - NW / 2 + 58, y - 3, n[0], { size: 10, weight: 700, ls: 1, fill: n[4] });
    s += T(x - NW / 2 + 58, y + 11, n[1], { size: 10, weight: 700, ls: 1, fill: n[4] });
    s += T(x + NW / 2 - 6, y - NH / 2 + 12, n[2], { font: 'mono', size: 8, anchor: 'end', fill: n[4] });
  });
  s += T(cx, 682, '— everything supports everything —', { font: 'head', size: 15, weight: 400, ls: 1.5, anchor: 'middle', style: 'italic', fill: C.ink });
  return s;
}

module.exports = { p1, p2, p3, p4, p5, p6 };
