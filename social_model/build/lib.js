// Drawing library for the SOCIAL MODEL presentation board
// All geometry is in board units (board = 2400 x 1697, A1 landscape proportion).

const C = {
  paper: '#F6EFE9',
  paper2: '#EEE3DA',
  ink: '#3A2E2B',
  ink2: '#6E5D57',
  ink3: '#A3948E',
  grey: '#CDBFB7',
  lgrey: '#A68275',   // commercial  (palette: A68275)
  sand: '#E4B7A0',    // private     (palette: E4B7A0)
  sandL: '#F1D9CC',
  sandD: '#A68275',
  olive: '#CA7966',   // accent / women's skills (palette: CA7966)
  oliveM: '#9C9E93',
  oliveL: '#B2B4A9',  // shared / sehan (palette: B2B4A9)
  oliveXL: '#D8D9D1',
};

const S = { noText: false };
const f = (n) => +(+n).toFixed(2);
const pts = (a) => a.map((p) => `${f(p[0])},${f(p[1])}`).join(' ');

const FONT = {
  head: "Jost, 'Inter', sans-serif",
  sans: "Inter, sans-serif",
  mono: "'IBM Plex Mono', monospace",
};

function esc(s) {
  return String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
}

// ---------- text ----------
function T(x, y, str, o = {}) {
  const {
    size = 11, weight = 400, fill = C.ink, anchor = 'start', font = 'sans',
    ls = 0, style = 'normal', lh = 1.3, opacity = 1,
  } = o;
  if (S.noText && !o.force) return '';
  const lines = Array.isArray(str) ? str : [str];
  const tsp = lines
    .map((l, i) => `<tspan x="${f(x)}" dy="${i === 0 ? 0 : f(size * lh)}">${esc(l)}</tspan>`)
    .join('');
  return `<text x="${f(x)}" y="${f(y)}" font-family="${FONT[font]}" font-size="${size}" font-weight="${weight}" fill="${fill}" text-anchor="${anchor}" letter-spacing="${ls}" font-style="${style}"${opacity !== 1 ? ` opacity="${opacity}"` : ''}>${tsp}</text>`;
}
// Small technical label (lower-case annotation style)
const lab = (x, y, s, o = {}) => T(x, y, s, { size: 10.5, fill: C.ink2, ...o });
// Caption under a drawing
const cap = (x, y, s, o = {}) => T(x, y, s, { size: 11, fill: C.ink, anchor: 'middle', style: 'italic', ...o });
// Small caps tag
const tag = (x, y, s, o = {}) => T(x, y, s, { size: 9.5, weight: 600, ls: 1.4, fill: C.ink, ...o });
// Sub-heading inside a panel
function sub(x, y, s, o = {}) {
  if (S.noText) return '';
  return `<rect x="${f(x)}" y="${f(y - 8)}" width="8" height="8" fill="${o.col || C.olive}"/>` +
    T(x + 15, y, s, { size: 11, weight: 600, ls: 1.8, fill: C.ink, font: 'sans' });
}

// ---------- primitives ----------
const L = (x1, y1, x2, y2, o = {}) =>
  `<line x1="${f(x1)}" y1="${f(y1)}" x2="${f(x2)}" y2="${f(y2)}" stroke="${o.c || C.ink}" stroke-width="${o.w ?? 1}"${o.dash ? ` stroke-dasharray="${o.dash}"` : ''}${o.cap ? ` stroke-linecap="${o.cap}"` : ''}${o.m ? ` marker-end="url(#${o.m})"` : ''}${o.ms ? ` marker-start="url(#${o.ms})"` : ''}${o.op ? ` opacity="${o.op}"` : ''}/>`;
const R = (x, y, w, h, o = {}) =>
  `<rect x="${f(x)}" y="${f(y)}" width="${f(w)}" height="${f(h)}" fill="${o.fill || 'none'}" stroke="${o.c || (o.fill && !o.stroke ? 'none' : C.ink)}" stroke-width="${o.w ?? 1}"${o.dash ? ` stroke-dasharray="${o.dash}"` : ''}${o.rx ? ` rx="${o.rx}"` : ''}${o.op ? ` opacity="${o.op}"` : ''}/>`;
const P = (d, o = {}) =>
  `<path d="${d}" fill="${o.fill || 'none'}" stroke="${o.c || 'none'}" stroke-width="${o.w ?? 1}"${o.dash ? ` stroke-dasharray="${o.dash}"` : ''}${o.lj ? ` stroke-linejoin="${o.lj}"` : ''}${o.lc ? ` stroke-linecap="${o.lc}"` : ''}${o.m ? ` marker-end="url(#${o.m})"` : ''}${o.ms ? ` marker-start="url(#${o.ms})"` : ''}${o.op ? ` opacity="${o.op}"` : ''}/>`;
const PG = (a, o = {}) =>
  `<polygon points="${pts(a)}" fill="${o.fill || 'none'}" stroke="${o.c || 'none'}" stroke-width="${o.w ?? 1}"${o.dash ? ` stroke-dasharray="${o.dash}"` : ''} stroke-linejoin="round"${o.op ? ` opacity="${o.op}"` : ''}/>`;
const PL = (a, o = {}) =>
  `<polyline points="${pts(a)}" fill="none" stroke="${o.c || C.ink}" stroke-width="${o.w ?? 1}"${o.dash ? ` stroke-dasharray="${o.dash}"` : ''} stroke-linejoin="round"${o.m ? ` marker-end="url(#${o.m})"` : ''}${o.ms ? ` marker-start="url(#${o.ms})"` : ''}/>`;
const CI = (x, y, r, o = {}) =>
  `<circle cx="${f(x)}" cy="${f(y)}" r="${f(r)}" fill="${o.fill || 'none'}" stroke="${o.c || (o.fill && !o.stroke ? 'none' : C.ink)}" stroke-width="${o.w ?? 1}"${o.dash ? ` stroke-dasharray="${o.dash}"` : ''}${o.op ? ` opacity="${o.op}"` : ''}/>`;
const G = (tx, ty, inner, extra = '') => `<g transform="translate(${f(tx)},${f(ty)})${extra}">${inner}</g>`;

// leader line with dot + label
function lead(x, y, tx, ty, s, o = {}) {
  if (S.noText && !o.force) return '';
  const anchor = o.anchor || (tx >= x ? 'start' : 'end');
  const dx = anchor === 'start' ? 4 : anchor === 'end' ? -4 : 0;
  return CI(x, y, 1.8, { fill: C.ink }) + L(x, y, tx, ty, { w: 0.6, c: C.ink2 }) +
    lab(tx + dx, ty + (o.dy ?? 3.5), s, { anchor, ...o.t });
}

// ---------- defs: patterns + markers ----------
function defs() {
  return `<defs>
  <pattern id="earth" width="7" height="7" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">
    <line x1="0" y1="0" x2="0" y2="7" stroke="${C.ink3}" stroke-width="0.7"/></pattern>
  <pattern id="hatch" width="4" height="4" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">
    <line x1="0" y1="0" x2="0" y2="4" stroke="${C.ink}" stroke-width="0.9"/></pattern>
  <pattern id="hatchO" width="5" height="5" patternUnits="userSpaceOnUse" patternTransform="rotate(-45)">
    <rect width="5" height="5" fill="${C.oliveXL}"/>
    <line x1="0" y1="0" x2="0" y2="5" stroke="${C.oliveM}" stroke-width="0.8"/></pattern>
  <pattern id="thresh" width="5" height="5" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">
    <rect width="5" height="5" fill="${C.sandL}"/>
    <line x1="0" y1="0" x2="0" y2="5" stroke="${C.oliveM}" stroke-width="1.2"/></pattern>
  <pattern id="pave" width="12" height="12" patternUnits="userSpaceOnUse">
    <rect width="12" height="12" fill="${C.oliveL}"/>
    <path d="M12 0 L0 0 0 12" fill="none" stroke="${C.oliveM}" stroke-width="0.45"/></pattern>
  <pattern id="paveS" width="8" height="8" patternUnits="userSpaceOnUse">
    <rect width="8" height="8" fill="${C.oliveL}"/>
    <path d="M8 0 L0 0 0 8" fill="none" stroke="${C.oliveM}" stroke-width="0.4"/></pattern>
  <pattern id="dots" width="6" height="6" patternUnits="userSpaceOnUse">
    <circle cx="3" cy="3" r="0.6" fill="${C.ink3}"/></pattern>
  ${marker('ah', C.ink)}${marker('ahO', C.olive)}${marker('ahG', C.ink2)}${marker('ahS', C.sandD)}
  ${markerS('ahs', C.ink)}${markerS('ahsO', C.olive)}${markerS('ahsG', C.ink2)}
</defs>`;
}
function marker(id, col) {
  return `<marker id="${id}" viewBox="0 0 10 10" refX="8.5" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0,1 L10,5 L0,9 L2.6,5 Z" fill="${col}"/></marker>`;
}
function markerS(id, col) {
  return `<marker id="${id}" viewBox="0 0 10 10" refX="1.5" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M10,1 L0,5 L10,9 L7.4,5 Z" fill="${col}"/></marker>`;
}

// ---------- ground line with earth hatch ----------
function ground(x1, x2, y, o = {}) {
  const d = o.depth ?? 12;
  return R(x1, y, x2 - x1, d, { fill: C.olive, c: 'none' }) +
    L(x1, y, x2, y, { w: o.w ?? 2, c: C.ink });
}

// ---------- scale figures (architectural silhouettes) ----------
// x = centre at feet, gy = ground y, H = standing height
// g: 'm' man, 'w' woman, 'c' boy, 'cg' girl, 'e' elder
// pose: 'stand' | 'walk' | 'sit' (seat height o.seat) | 'floor' | 'lie'
// arms: [back, front] each 'down' | 'fwd' | 'up' | 'out' | 'low' | 'hip' | 'cane'
function fig(x, gy, H, o = {}) {
  const { g = 'm', pose = 'stand', fill = C.ink, dir = 1, arms = ['down', 'down'], seat = 0.27 * H } = o;
  const child = g === 'c' || g === 'cg';
  const fem = g === 'w' || g === 'cg' || g === 'ew';
  const elder = g === 'e' || g === 'ew';
  const r = H * (child ? 0.085 : 0.066);
  const aw = H * (child ? 0.058 : 0.05); // arm thickness
  let s = '';
  const sx = (v) => x + dir * v; // facing transform

  if (pose === 'lie') {
    // lying on a bed: gy is mattress top
    const len = H;
    s += CI(sx(-len * 0.45), gy - r * 1.05, r * 1.05, { fill });
    s += `<path d="M${f(sx(-len * 0.36))},${f(gy - r * 1.7)} L${f(sx(len * 0.5))},${f(gy - r * 1.15)} L${f(sx(len * 0.5))},${f(gy)} L${f(sx(-len * 0.36))},${f(gy)} Z" fill="${fill}"/>`;
    return `<g>${s}</g>`;
  }

  if (pose === 'sit' || pose === 'floor') {
    const hipY = pose === 'floor' ? gy - H * 0.06 : gy - seat;
    const shY = hipY - H * (child ? 0.28 : 0.31);
    const headY = shY - H * 0.035 - r;
    const lean = elder ? 0.03 * H : 0;
    s += CI(sx(lean), headY, r, { fill });
    // torso
    if (fem) {
      s += `<path d="M${f(sx(-H * 0.075))},${f(shY)} Q${f(sx(0))},${f(shY - H * 0.03)} ${f(sx(H * 0.075))},${f(shY)} L${f(sx(H * 0.1))},${f(hipY + H * 0.02)} L${f(sx(-H * 0.09))},${f(hipY + H * 0.02)} Z" fill="${fill}"/>`;
    } else {
      s += `<path d="M${f(sx(-H * 0.075))},${f(shY)} Q${f(sx(0))},${f(shY - H * 0.03)} ${f(sx(H * 0.075))},${f(shY)} L${f(sx(H * 0.065))},${f(hipY)} L${f(sx(-H * 0.07))},${f(hipY)} Z" fill="${fill}"/>`;
    }
    if (pose === 'sit') {
      // thigh + shin
      const kx = sx(H * 0.25);
      s += `<path d="M${f(sx(-H * 0.07))},${f(hipY - H * 0.045)} L${f(kx)},${f(hipY - H * 0.045)} L${f(kx)},${f(gy)} L${f(kx - dir * H * 0.06)},${f(gy)} L${f(kx - dir * H * 0.06)},${f(hipY + H * 0.035)} L${f(sx(-H * 0.07))},${f(hipY + H * 0.035)} Z" fill="${fill}"/>`;
      s += L(kx - dir * H * 0.06, gy - 1, kx + dir * H * 0.04, gy - 1, { w: H * 0.035, c: fill, cap: 'round' });
    } else {
      // cross-legged on floor
      s += `<ellipse cx="${f(sx(H * 0.04))}" cy="${f(gy - H * 0.045)}" rx="${f(H * 0.19)}" ry="${f(H * 0.05)}" fill="${fill}"/>`;
    }
    s += armsFn(x, shY, hipY, H, aw, arms, dir, fill, true);
    return `<g>${s}</g>`;
  }

  // standing / walking
  const top = gy - H;
  const headY = top + r;
  const lean = elder ? H * 0.04 : 0;
  const shY = gy - H * (child ? 0.74 : 0.805);
  const hipY = gy - H * (child ? 0.44 : 0.47);
  const shw = H * (child ? 0.095 : 0.1);
  s += CI(sx(lean), headY, r, { fill });
  if (fem) {
    const hemY = gy - H * (child ? 0.24 : 0.2);
    const hem = H * (child ? 0.12 : 0.125);
    s += `<path d="M${f(sx(-shw * 0.85 + lean * 0.5))},${f(shY + H * 0.015)} Q${f(sx(lean * 0.5))},${f(shY - H * 0.035)} ${f(sx(shw * 0.85 + lean * 0.5))},${f(shY + H * 0.015)} L${f(sx(hem))},${f(hemY)} L${f(sx(-hem))},${f(hemY)} Z" fill="${fill}"/>`;
    // dupatta / scarf tail behind the head
    if (!child) s += `<path d="M${f(sx(-r * 0.2 + lean))},${f(headY - r * 1.05)} Q${f(sx(-r * 1.6 + lean))},${f(headY)} ${f(sx(-shw * 1.05))},${f(shY + H * 0.2)} L${f(sx(-shw * 0.7))},${f(shY + H * 0.2)} Q${f(sx(-r * 0.7 + lean))},${f(headY + r)} ${f(sx(-r * 0.2 + lean))},${f(headY - r * 1.05)} Z" fill="${fill}"/>`;
    s += legs(x, hemY - 2, gy, H, pose, dir, fill, H * 0.04);
  } else {
    s += `<path d="M${f(sx(-shw + lean))},${f(shY + H * 0.015)} Q${f(sx(lean))},${f(shY - H * 0.035)} ${f(sx(shw + lean))},${f(shY + H * 0.015)} L${f(sx(H * 0.08))},${f(hipY)} L${f(sx(-H * 0.08))},${f(hipY)} Z" fill="${fill}"/>`;
    s += legs(x, hipY - 1, gy, H, pose, dir, fill, H * (child ? 0.06 : 0.055));
  }
  s += armsFn(x + dir * lean * 0.6, shY + H * 0.02, hipY, H, aw, arms, dir, fill, false, shw);
  return `<g>${s}</g>`;
}

function legs(x, y0, gy, H, pose, dir, fill, w) {
  const sx = (v) => x + dir * v;
  if (pose === 'walk') {
    return `<path d="M${f(sx(-w))},${f(y0)} L${f(sx(w * 0.9))},${f(y0)} L${f(sx(H * 0.15))},${f(gy)} L${f(sx(H * 0.15 - w * 1.3))},${f(gy)} L${f(sx(0))},${f(y0 + (gy - y0) * 0.35)} L${f(sx(-H * 0.11 + w * 1.2))},${f(gy)} L${f(sx(-H * 0.11))},${f(gy)} Z" fill="${fill}"/>`;
  }
  return `<path d="M${f(sx(-w * 1.45))},${f(y0)} L${f(sx(w * 1.45))},${f(y0)} L${f(sx(w * 1.2))},${f(gy)} L${f(sx(w * 0.15))},${f(gy)} L${f(sx(0))},${f(y0 + (gy - y0) * 0.25)} L${f(sx(-w * 0.15))},${f(gy)} L${f(sx(-w * 1.2))},${f(gy)} Z" fill="${fill}"/>`;
}

function armsFn(x, shY, hipY, H, aw, arms, dir, fill, seated, shw = H * 0.09) {
  const sx = (v) => x + dir * v;
  let s = '';
  arms.forEach((a, i) => {
    const side = i === 0 ? -1 : 1; // back / front
    const ax = sx(side * shw * 0.8);
    let pts2;
    switch (a) {
      case 'fwd': pts2 = [[ax, shY], [sx(H * 0.13 + side * 0.01 * H), shY + H * 0.14], [sx(H * 0.27), shY + H * 0.11]]; break;
      case 'low': pts2 = [[ax, shY], [sx(H * 0.12), shY + H * 0.2], [sx(H * 0.24), shY + H * 0.24]]; break;
      case 'up': pts2 = [[ax, shY], [sx(side * H * 0.14), shY - H * 0.12], [sx(side * H * 0.17), shY - H * 0.25]]; break;
      case 'out': pts2 = [[ax, shY], [sx(side * H * 0.17), shY + H * 0.08], [sx(side * H * 0.27), shY + H * 0.02]]; break;
      case 'hip': pts2 = [[ax, shY], [sx(side * H * 0.17), shY + H * 0.13], [sx(side * H * 0.09), hipY - H * 0.03]]; break;
      case 'cane': pts2 = [[ax, shY], [sx(H * 0.12), shY + H * 0.2], [sx(H * 0.2), shY + H * 0.26]]; break;
      case 'none': return;
      default: pts2 = [[ax, shY], [sx(side * shw * 1.05), shY + H * 0.17], [sx(side * shw * 0.95), hipY + (seated ? -H * 0.02 : H * 0.03)]];
    }
    s += `<polyline points="${pts(pts2)}" fill="none" stroke="${fill}" stroke-width="${f(aw)}" stroke-linecap="round" stroke-linejoin="round"/>`;
    if (a === 'cane') {
      const h = pts2[2];
      const gy2 = hipY + H * 0.47;
      s += L(h[0], h[1], h[0] + dir * H * 0.05, gy2, { w: H * 0.02, c: fill, cap: 'round' });
    }
  });
  return s;
}

// ---------- isometric engine ----------
const COS = Math.cos(Math.PI / 6), SIN = 0.5;
function isoP(ox, oy, k) {
  return (x, y, z) => [ox + (x - y) * COS * k, oy + (x + y) * SIN * k - z * k];
}
// draw box; visible faces: top (+z), right (+x), left (+y)
function isoBox(I, x, y, z, dx, dy, dz, o = {}) {
  const { top = '#fff', right = C.lgrey, left = C.grey, c = C.ink, w = 1.1, dash, hidden = false } = o;
  const A = (a, b, cc) => I(a, b, cc);
  const T_ = [A(x, y, z + dz), A(x + dx, y, z + dz), A(x + dx, y + dy, z + dz), A(x, y + dy, z + dz)];
  const Rf = [A(x + dx, y, z), A(x + dx, y + dy, z), A(x + dx, y + dy, z + dz), A(x + dx, y, z + dz)];
  const Lf = [A(x, y + dy, z), A(x + dx, y + dy, z), A(x + dx, y + dy, z + dz), A(x, y + dy, z + dz)];
  let s = '';
  if (hidden) {
    // back edges dotted for wireframe volumes
    const b0 = A(x, y, z);
    s += L(...b0, ...A(x + dx, y, z), { w: 0.7, c, dash: '2 3' });
    s += L(...b0, ...A(x, y + dy, z), { w: 0.7, c, dash: '2 3' });
    s += L(...b0, ...A(x, y, z + dz), { w: 0.7, c, dash: '2 3' });
  }
  const fo = (fill) => (fill === 'none' ? 'none' : fill);
  s += PG(Rf, { fill: fo(right), c, w, dash });
  s += PG(Lf, { fill: fo(left), c, w, dash });
  s += PG(T_, { fill: fo(top), c, w, dash });
  return s;
}
// rectangle drawn on a face. face 'L' (y = y0 plane, u along x, v along z) or 'R' (x = x0, u along y, v along z)
function isoOpen(I, face, p0, u0, v0, u1, v1, o = {}) {
  let q;
  if (face === 'L') q = [I(u0, p0, v0), I(u1, p0, v0), I(u1, p0, v1), I(u0, p0, v1)];
  else q = [I(p0, u0, v0), I(p0, u1, v0), I(p0, u1, v1), I(p0, u0, v1)];
  return PG(q, { fill: o.fill || C.ink2, c: o.c || C.ink, w: o.w ?? 0.6 });
}

// ---------- small furniture / objects ----------
function charpai(x1, x2, gy, h, o = {}) {
  // woven cot in elevation
  const c = o.c || C.ink;
  return R(x1, gy - h, x2 - x1, 4, { fill: C.sand, c, w: 1 }) +
    L(x1 + 3, gy - h + 4, x1 + 3, gy, { w: 2.2, c }) + L(x2 - 3, gy - h + 4, x2 - 3, gy, { w: 2.2, c });
}
function table(x1, x2, gy, h, o = {}) {
  const c = o.c || C.ink;
  return R(x1, gy - h, x2 - x1, 3.5, { fill: o.fill || C.paper, c, w: 1.1 }) +
    L(x1 + 4, gy - h + 3.5, x1 + 4, gy, { w: 1.6, c }) + L(x2 - 4, gy - h + 3.5, x2 - 4, gy, { w: 1.6, c });
}
function stool(x, gy, h, w = 16) {
  return R(x - w / 2, gy - h, w, 3, { fill: C.ink, c: 'none' }) +
    L(x - w / 2 + 2, gy - h, x - w / 2 + 1, gy, { w: 1.4 }) + L(x + w / 2 - 2, gy - h, x + w / 2 - 1, gy, { w: 1.4 });
}

const BG = (...a) => (S.noText ? '' : R(...a));
module.exports = {
  S, BG, C, f, pts, FONT, T, lab, cap, tag, sub, L, R, P, PG, PL, CI, G, lead, defs, ground, fig,
  isoP, isoBox, isoOpen, charpai, table, stool, esc,
};
