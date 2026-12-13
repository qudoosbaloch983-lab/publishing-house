const fs = require('fs');
const path = require('path');
const { C, T, L, R, P, CI, G, defs, fig } = require('./lib');
const { p1, p2, p3, p4, p5, p6 } = require('./panels');

const W = 2400, H = 1697;
const M = 60, GUT = 30, PW = 740, PH = 690, TOPY = 236;

function legend(x, y) {
  let s = '';
  s += T(x, y, 'COLOUR CODE', { size: 9.5, weight: 700, ls: 2, fill: C.ink2 });
  const chips = [
    [C.sand, 'PRIVATE / FAMILY'],
    [C.oliveL, 'SHARED / SEHAN'],
    [C.lgrey, 'COMMERCIAL'],
    [C.olive, "WOMEN'S SKILLS"],
  ];
  chips.forEach(([c, t], i) => {
    const cx = x + i * 150;
    s += R(cx, y + 14, 26, 14, { fill: c, c: C.ink, w: 0.8 });
    s += T(cx + 34, y + 25, t, { size: 9.5, weight: 600, ls: 1, fill: C.ink });
  });
  const y2 = y + 58;
  s += T(x, y2, 'DRAWING CONVENTIONS', { size: 9.5, weight: 700, ls: 2, fill: C.ink2 });
  const cy = y2 + 21;
  s += R(x, cy - 7, 26, 14, { fill: C.ink }) + T(x + 34, cy + 4, 'CUT ELEMENT', { size: 9.5, weight: 600, ls: 1 });
  s += R(x + 150, cy - 7, 26, 14, { c: C.ink3, dash: '4 3', w: 1 }) + T(x + 184, cy + 4, 'FUTURE GROWTH', { size: 9.5, weight: 600, ls: 1 });
  s += L(x + 300, cy, x + 326, cy, { w: 1.6, c: C.olive, m: 'ahO' }) + T(x + 334, cy + 4, 'MOVEMENT / FLOW', { size: 9.5, weight: 600, ls: 1 });
  s += L(x + 450, cy, x + 476, cy, { w: 1.3, m: 'ah', ms: 'ahs' }) + T(x + 484, cy + 4, 'RELATIONSHIP', { size: 9.5, weight: 600, ls: 1 });
  return s;
}

function board() {
  let s = '';
  s += R(0, 0, W, H, { fill: C.paper });
  // title block
  s += T(M, 92, 'ONE SHEET  ·  SIX STRATEGIES  ·  ONE COMMUNITY', { font: 'mono', size: 13, fill: C.ink2, ls: 2 });
  s += T(M - 5, 186, 'SOCIAL MODEL', { font: 'head', size: 104, weight: 500, ls: 16, fill: C.ink });
  s += R(M + 975, 112, 6, 76, { fill: C.olive });
  s += T(M + 999, 138, ['Family, shared courtyard, local economy, women’s skills', 'and incremental growth woven into one neighbourhood.'],
    { size: 16, style: 'italic', fill: C.ink2, lh: 1.45 });
  s += legend(1690, 98);
  s += L(M, 212, W - M, 212, { w: 2.6 });

  const panels = [p1, p2, p3, p4, p5, p6];
  panels.forEach((fn, i) => {
    const col = i % 3, row = Math.floor(i / 3);
    const x = M + col * (PW + GUT), y = TOPY + row * (PH + 24);
    s += G(x, y, fn());
  });
  // vertical gutters hairlines
  [M + PW + GUT / 2, M + 2 * PW + GUT * 1.5].forEach((x) => {
    s += L(x, TOPY, x, TOPY + PH, { w: 0.5, c: C.grey }) + L(x, TOPY + PH + 24, x, TOPY + 2 * PH + 24, { w: 0.5, c: C.grey });
  });
  // footer
  const fy = H - 30;
  s += L(M, fy - 16, W - M, fy - 16, { w: 1 });
  s += T(M, fy, 'SOCIAL MODEL  —  01 FAMILY & PRIVATE LIVING  ·  02 SHARED SEHAN  ·  03 COMMERCIAL AREA  ·  04 WOMEN’S TAILORING CENTRE  ·  05 INCREMENTAL GROWTH  ·  06 COMMUNITY NETWORK',
    { font: 'mono', size: 10.5, fill: C.ink2, ls: 1 });
  s += T(W - M, fy, 'DIAGRAMMATIC · NOT TO SCALE', { font: 'mono', size: 10.5, fill: C.ink2, ls: 1, anchor: 'end' });
  return s;
}

function fontFace(fam, file, weight) {
  const b64 = fs.readFileSync(file).toString('base64');
  const fmt = file.endsWith('woff2') ? 'woff2' : 'opentype';
  return `@font-face{font-family:'${fam}';src:url(data:font/${fmt};base64,${b64}) format('${fmt}');font-weight:${weight};font-style:normal;}`;
}

const FD = process.env.FONTDIR;
const jost = (w) => path.join(FD, 'fontsource-jost-5.3.1/package/files', `jost-latin-${w}-normal.woff2`);
const plex = (w) => path.join(FD, 'fontsource-ibm-plex-mono-5.3.2/package/files', `ibm-plex-mono-latin-${w}-normal.woff2`);
const interDir = '/usr/share/fonts/opentype/inter';
const css = [
  fontFace('Jost', jost(300), 300), fontFace('Jost', jost(400), 400), fontFace('Jost', jost(500), 500), fontFace('Jost', jost(600), 600),
  fontFace('IBM Plex Mono', plex(400), 400), fontFace('IBM Plex Mono', plex(500), 500),
].join('\n') + `
@font-face{font-family:'Inter';src:url(data:font/otf;base64,${fs.readFileSync(path.join(interDir, 'Inter-Regular.otf')).toString('base64')}) format('opentype');font-weight:400;font-style:normal;}
@font-face{font-family:'Inter';src:url(data:font/otf;base64,${fs.readFileSync(path.join(interDir, 'Inter-Italic.otf')).toString('base64')}) format('opentype');font-weight:400;font-style:italic;}
@font-face{font-family:'Inter';src:url(data:font/otf;base64,${fs.readFileSync(path.join(interDir, 'Inter-SemiBold.otf')).toString('base64')}) format('opentype');font-weight:600;font-style:normal;}
@font-face{font-family:'Inter';src:url(data:font/otf;base64,${fs.readFileSync(path.join(interDir, 'Inter-Bold.otf')).toString('base64')}) format('opentype');font-weight:700;font-style:normal;}
@font-face{font-family:'Inter';src:url(data:font/otf;base64,${fs.readFileSync(path.join(interDir, 'Inter-MediumItalic.otf')).toString('base64')}) format('opentype');font-weight:500;font-style:italic;}
`;

const svg = `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${W} ${H}" width="${W}" height="${H}">
<style>${css}</style>
${defs()}
${board()}
</svg>`;

const out = process.argv[2] || '.';
fs.writeFileSync(path.join(out, 'board.svg'), svg);
fs.writeFileSync(path.join(out, 'board.html'),
  `<!DOCTYPE html><html><head><meta charset="utf-8"><title>Social Model</title><style>html,body{margin:0;padding:0;background:${C.paper}}svg{display:block;width:100%;height:auto}@page{size:841mm 594mm;margin:0}</style></head><body>${svg}</body></html>`);
console.log('ok');
