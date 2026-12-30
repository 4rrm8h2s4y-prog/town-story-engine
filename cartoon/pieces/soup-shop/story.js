// "The best soup nobody wanted": a small cartoon with an aha moment (people follow people). Characters are invented.
const { scenes, split, core } = TOON;
const { paint, flat, ellipse, circle, rrect, rect, custom, line, glow, vgrad, text, RNG, noise1, lerp, span, mix, rgba, darken, lighten } = core;

split('hook', 'nobody', 1, 'nobody');
split('empty', 'night', 1, 'dinner');
split('rival', 'tastes', 1, 'sock');
split('rival', 'line', 1, 'queue');
split('try', 'Nothing', 1, 'nothing1');
split('try', 'paints', 1, 'paints');
split('bowl', 'sits', 1, 'sits');
split('two', 'see', 1, 'seehim');
split('two', 'come', 1, 'comein');
split('ten', 'come', 1, 'full');
split('why', 'check', 1, 'check');
split('sign', 'happy', 1, 'promise');
split('end', "That's", 1, 'reveal');

const ROSIE = { fem: true, outfit: 'apron', hair: 'bun', hairColor: 'gray', skin: 'fair', eyes: 'blue', nose: 'round', jaw: 'soft', body: 'heavy', height: 160, colors: { shirt: '#4f8f8b', apron: '#fff3dc' }, seed: 'rosie' };
const CRUMB = { outfit: 'merchant1840', hair: 'bald', beard: 'mustache', hairColor: 'black', skin: 'light', eyes: 'dark', nose: 'big', jaw: 'heavy', body: 'heavy', colors: { coat: '#8f2f3a', vest: '#e0b45a' }, seed: 'crumb' };
const BOY = { outfit: 'hoodie', hair: 'messy', hairColor: 'ginger', skin: 'pale', eyes: 'green', height: 138, headScale: 1.12, colors: { shirt: '#e9b23c' }, seed: 'boy' };
const FOLK = [
  { outfit: 'tee', hair: 'curly', hairColor: 'black', skin: 'brown', colors: { shirt: '#d9604c' }, seed: 'f1' },
  { fem: true, outfit: 'blouse', hair: 'long', hairColor: 'auburn', skin: 'light', colors: { shirt: '#f0d9a8', skirt: '#3f6f8f' }, seed: 'f2' },
  { outfit: 'hoodie', hair: 'short', hairColor: 'blond', skin: 'fair', colors: { shirt: '#4c7fb8' }, seed: 'f3' },
  { fem: true, outfit: 'dress', hair: 'bun', hairColor: 'dark', skin: 'tan', colors: { shirt: '#b8628f', skirt: '#b8628f' }, seed: 'f4' },
  { outfit: 'shirt', hair: 'sidepart', hairColor: 'brown', beard: 'full', skin: 'olive', colors: { shirt: '#6f9f5c' }, seed: 'f5' },
  { fem: true, outfit: 'hoodie', hair: 'curly', hairColor: 'black', skin: 'deep', colors: { shirt: '#f2c14e' }, seed: 'f6' },
  { outfit: 'tee', hair: 'buzz', hairColor: 'dark', skin: 'tan', colors: { shirt: '#8c6cc0' }, seed: 'f7' }];

// ---------- painted helpers ----------
const ROUND = 'Montserrat, Arial, sans-serif';
function steam(c, x, y, t, s = 1) {
  for (let i = 0; i < 3; i++) { const u = (t * 0.5 + i * 0.33) % 1; c.strokeStyle = rgba('#ffffff', 0.5 * Math.sin(u * Math.PI)); c.lineWidth = 1.6 * s; c.lineCap = 'round'; c.beginPath(); for (let k = 0; k <= 8; k++) { const yy = y - u * 20 * s - k * 2 * s, xx = x + (i - 1) * 6 * s + Math.sin(k * 0.8 + t * 3 + i) * 1.8 * s; k ? c.lineTo(xx, yy) : c.moveTo(xx, yy); } c.stroke(); }
}
function bowl(c, x, y, t = 0, o = {}) { // rim centre at (x, y), r = rim radius
  const r = o.r ?? 13;
  paint(c, custom((p) => { p.moveTo(x - r, y); p.quadraticCurveTo(x - r * 0.8, y + r * 0.85, x - r * 0.35, y + r * 0.85); p.lineTo(x + r * 0.35, y + r * 0.85); p.quadraticCurveTo(x + r * 0.8, y + r * 0.85, x + r, y); p.closePath(); }, [x - r, y, x + r, y + r]), { fill: o.fill || '#5aa7a7', ink: 0.7, gloss: 0.4 });
  paint(c, ellipse(x, y, r, r * 0.28), { fill: '#e8f3ee', ink: 0.6, shade: 0.1 });
  flat(c, ellipse(x, y + r * 0.03, r * 0.84, r * 0.2), o.soup || '#e98a3a');
  if (o.soup !== '#7d8a58') for (let i = 0; i < 5; i++) flat(c, ellipse(x + Math.cos(i * 1.3) * r * 0.5, y + Math.sin(i * 2.1) * r * 0.09, r * 0.09, r * 0.05), i % 2 ? '#5fae5a' : '#ffd27a');
  if (o.steam !== false) steam(c, x, y - 2, t, r / 13);
}
function pot(c, x, y, t) {
  paint(c, rrect(x - 24, y - 34, 48, 34, 5), { fill: '#c9553f', ink: 0.8, gloss: 0.5 });
  paint(c, ellipse(x, y - 34, 24, 6), { fill: '#e8e0d2', ink: 0.6 }); flat(c, ellipse(x, y - 33.4, 20.5, 4.4), '#e98a3a');
  for (const s of [-1, 1]) paint(c, rrect(x + s * 27 - 4, y - 27, 8, 5, 2), { fill: '#7d3226', ink: 0.5 });
  steam(c, x, y - 38, t, 1.5);
}
function board(c, x, y, w, h, str, o = {}) { paint(c, rrect(x - w / 2, y - h / 2, w, h, 4), { fill: o.fill || '#2f5d57', ink: 0.8, shade: 0.2 }); text(c, str, x, y, { size: o.size ?? h * 0.52, font: ROUND, weight: 800, color: o.color || '#fff3dc', maxW: w * 0.88 }); }

// inside of Rosie's shop: wall, big window at winX, shelf, floor. rain/night change the window.
function shop(S, o = {}) {
  const night = !!o.night, wall = o.wall || (night ? '#c98d5e' : '#f1c98f'), wx = o.winX ?? 95, bl = o.blur ?? 0;
  S.draw((c, t) => {
    vgrad(c, -700, -520, 1400, 420, [lighten(wall, 0.08), wall]); c.fillStyle = darken(wall, 0.28); c.fillRect(-700, -100, 1400, 104);
    c.strokeStyle = rgba('#3a2216', 0.35); c.lineWidth = 0.8; for (let x = -690; x < 700; x += 26) { c.beginPath(); c.moveTo(x, -98); c.lineTo(x, 2); c.stroke(); }
    c.fillStyle = darken(wall, 0.42); c.fillRect(-700, -104, 1400, 6);
    vgrad(c, -700, 0, 1400, 500, [night ? '#9a6540' : '#b57a4b', night ? '#6b432b' : '#7f5233']);
    c.strokeStyle = rgba('#2a1710', 0.3); for (let i = -14; i <= 14; i++) { c.beginPath(); c.moveTo(i * 34, 0); c.lineTo(i * 80, 300); c.stroke(); }
    if (o.window !== false) {
      paint(c, rrect(wx - 72, -232, 144, 128, 5), { fill: '#fff3dc', ink: 0.8 });
      c.save(); c.beginPath(); c.rect(wx - 64, -224, 128, 112); c.clip();
      vgrad(c, wx - 64, -224, 128, 112, night ? ['#1d2a52', '#3a4a7c'] : ['#a9dcee', '#e9f5e6']);
      c.fillStyle = night ? '#2a2547' : '#d98a78'; c.fillRect(wx - 60, -190, 56, 90); c.fillStyle = night ? '#ffcf70' : '#f7e4c0'; for (const dx of [-50, -28]) c.fillRect(wx + dx, -176, 12, 16);
      if (o.rain) { c.strokeStyle = rgba('#cfe2ff', 0.6); c.lineWidth = 0.9; const R = RNG('rn', 3); for (let i = 0; i < 46; i++) { const x = wx - 64 + R.f() * 140, y = -224 + ((R.f() + t * 1.8) % 1) * 125; c.beginPath(); c.moveTo(x, y); c.lineTo(x - 3, y + 10); c.stroke(); } }
      if (o.outside) o.outside(c, t, wx);
      c.restore(); line(c, [[wx, -224], [wx, -112]], { width: 3, color: '#fff3dc' });
    }
    if (o.shelf !== false) { const sx = o.shelfX ?? -110; paint(c, rect(sx - 80, -176, 160, 6), { fill: '#80523a', ink: 0.6 }); const R = RNG('jar', 5); for (let i = 0; i < 7; i++) { const h = R.r(16, 28), cc = R.pick(['#d9604c', '#5aa7a7', '#e9b23c', '#7fae62']); paint(c, rrect(sx - 74 + i * 22, -176 - h, 15, h, 3), { fill: cc, ink: 0.5, gloss: 0.5 }); } }
    glow(c, 0, -290, 220, '#ffcf80', night ? 0.5 : 0.18);
  }, { depth: 0.94, blur: bl });
}
function counter(S, x, y, w, onTop) { // the counter's top edge is y; draws in front of whoever stands behind it
  S.draw((c, t) => { paint(c, rect(x - w / 2, y + 6, w, 130), { fill: '#a8623c', ink: 0.8, shade: 0.3 }); for (let i = 0; i < w / 40; i++) paint(c, rrect(x - w / 2 + 6 + i * 40, y + 16, 28, 90, 3), { fill: '#bb7449', ink: 0.4 }); paint(c, rrect(x - w / 2 - 5, y - 2, w + 10, 9, 3), { fill: '#f3dcb0', ink: 0.7 }); if (onTop) onTop(c, t, y - 2); }, { depth: 1.002 });
}
// the street with both shops. lit = which shop glows
function front(c, x, w, col, name, lit, night) {
  paint(c, rect(x, -330, w, 330), { fill: night ? darken(col, 0.45) : col, ink: 0.8, shade: 0.2 });
  for (let i = 0; i < 2; i++) paint(c, rrect(x + 22 + i * (w - 78), -305, 34, 44, 3), { fill: night ? '#33406a' : '#cfe8ef', ink: 0.6 });
  paint(c, rrect(x + 14, -158, w * 0.56, 100, 4), { fill: '#fff3dc', ink: 0.6 }); flat(c, rect(x + 20, -152, w * 0.56 - 12, 88), lit ? '#ffd98a' : night ? '#3b3a55' : '#8fb0b5');
  paint(c, rrect(x + w * 0.7, -150, w * 0.23, 150, 3), { fill: darken(col, 0.45), ink: 0.7 }); flat(c, circle(x + w * 0.74, -72, 3), '#ffd27a');
  const n = 8, aw = w / n; for (let i = 0; i < n; i++) paint(c, custom((p) => { p.moveTo(x + i * aw, -200); p.lineTo(x + (i + 1) * aw, -200); p.lineTo(x + (i + 1) * aw, -170); p.quadraticCurveTo(x + (i + 0.5) * aw, -156, x + i * aw, -170); p.closePath(); }, [x + i * aw, -200, x + (i + 1) * aw, -156]), { fill: i % 2 ? '#fff3dc' : col, ink: 0.4, shade: 0.15 });
  board(c, x + w / 2, -224, w * 0.86, 36, name, { fill: darken(col, 0.5) });
}
function street(S, o = {}) {
  S.draw((c) => { vgrad(c, -900, -900, 1800, 900, o.night ? ['#141b3c', '#3a4a7c'] : ['#7cc6e6', '#f6eccb']); if (!o.night) for (const [x, y, r] of [[-120, -430, 40], [-80, -440, 30], [150, -470, 44], [195, -460, 30]]) flat(c, ellipse(x, y, r, r * 0.55), rgba('#ffffff', 0.85)); }, { depth: 0.6 });
  S.draw((c) => { front(c, -245, 230, '#4fa39a', "ROSIE'S SOUP", o.rosie, o.night); front(c, 15, 230, '#d2574a', "CRUMB'S SOUP", o.crumb, o.night); vgrad(c, -900, 0, 1800, 60, ['#cbbfae', '#b3a593']); vgrad(c, -900, 60, 1800, 600, ['#6d6a78', '#4e4c5c']); c.fillStyle = '#e8dcc6'; c.fillRect(-900, 58, 1800, 5); }, { depth: 0.96 });
}
const people = (S, list) => list.map(([i, x, y, o]) => S.char({ ...FOLK[i % FOLK.length], x, y, depth: 1 + y * 0.0001, turn: 0.4, ...o }));

// ---------- scenes ----------
scenes.hook = (S) => { S.look('day'); shop(S, { winX: 110 });
  const r = S.char({ ...ROSIE, x: 0, y: 0, depth: 1, turn: 0.15, expr: 'smile', pose: 'hips' }); r.expr('grin', 'best', 0.3);
  counter(S, 0, -88, 300, (c, t, y) => { pot(c, -52, y, t); bowl(c, 46, y - 11, t); });
  S.callout('BEST SOUP', { at: 'best', y: 0.14 }); S.cam.frame(r, { shot: 'ms', move: 'in', amt: 0.12 }); S.captions({ y: 0.72 }); };
scenes.nobody = (S) => { S.look('day'); shop(S, { winX: 90, shelfX: -120 });
  for (const x of [-90, 0, 90]) { S.prop('table', { x, y: 30 + Math.abs(x) * 0.1, w: 62, scale: 0.8 }); }
  const r = S.char({ ...ROSIE, x: 0, y: -4, depth: 0.99, turn: -0.3, expr: 'worried', pose: 'down' }); r.look(-0.6, 0, 0).look(0.6, 0, 'ever', 0.3).expr('sad', 'comes', 0.3);
  S.callout('0 GUESTS', { at: 'nobody', y: 0.14 }); S.cam.frame([[-130, -200, 130, 40]], { shot: 'fs', fill: 0.42, move: 'out', amt: 0.08 }); S.captions({ y: 0.74 }); };
scenes.empty = (S) => { S.look('day'); S.draw((c) => { vgrad(c, -400, -400, 800, 400, ['#f1c98f', '#e2ac6c']); vgrad(c, -400, 0, 800, 400, ['#f3dcb0', '#d9b680']); }, { depth: 0.9 });
  S.draw((c, t) => { for (let row = 0; row < 8; row++) for (let i = 0; i < 5; i++) { const n = row * 5 + i, k = core.EASE.back(span(t, n * 0.028, n * 0.028 + 0.22, 'linear')); if (k > 0.01) bowl(c, -58 + i * 29, -72 + row * 21 - (1 - k) * 24, t + n, { r: 12 * Math.min(1.1, k), steam: row < 1 }); } });
  S.subject([-72, -90, 72, 84], { name: 'bowls' }); S.callout('40 BOWLS', { at: 'forty', y: 0.14 }); S.cam.frame([[-72, -90, 72, 84]], { shot: 'fs', fill: 0.44, move: 'in', amt: 0.08 }); S.captions({ y: 0.76 }); };
scenes.dinner = (S) => { S.look('dusk'); shop(S, { night: true, winX: 100 });
  S.prop('table', { x: 0, y: 24, w: 120, depth: 1.001 }); const r = S.char({ ...ROSIE, x: 0, y: 4, depth: 0.999, stance: 'sit', expr: 'tired', pose: 'table', poseOpts: { top: -66 }, armsDepth: 1.004 });
  S.draw((c, t) => bowl(c, 0, -74, t, { r: 15 }), { depth: 1.006 }); r.look(0, 0.7, 0).expr('disappointed', 'Again', 0.2).look(0, 0, 'Again', 0.2);
  S.cam.frame(r, { shot: 'ms', move: 'in', amt: 0.1 }); S.captions({ y: 0.72 }); };
scenes.rival = (S) => { S.look('day'); street(S, { crumb: true });
  const m = S.char({ ...CRUMB, x: 120, y: 26, turn: -0.15, expr: 'smug', pose: 'hips' }); m.expr('grin', "Crumb's", 0.3);
  S.cam.frame([m, [30, -240, 230, 30]], { shot: 'fs', fill: 0.5, move: 'in', amt: 0.1 }); S.captions({ y: 0.74 }); };
scenes.sock = (S) => { S.look('day'); S.set('studio', { color: ['#d2574a', '#8f2f3a'], bokeh: true });
  S.draw((c, t) => { bowl(c, 0, 0, t, { r: 34, fill: '#8f8a7a', soup: '#7d8a58' }); const b = Math.sin(t * 4) * 1.5; // the sock hangs over the rim
    paint(c, custom((p) => { p.moveTo(6, -30 + b); p.lineTo(22, -30 + b); p.lineTo(22, -8 + b); p.quadraticCurveTo(22, 4 + b, 8, 4 + b); p.lineTo(-8, 4 + b); p.quadraticCurveTo(-16, 2 + b, -10, -6 + b); p.lineTo(6, -8 + b); p.closePath(); }, [-16, -30, 22, 6]), { fill: '#e9e2d0', ink: 0.8 }); for (const y of [-26, -21]) line(c, [[6, y + b], [22, y + b]], { width: 2, color: '#d2574a' });
    flat(c, ellipse(2, 5, 26, 5), rgba('#7d8a58', 0.95)); for (let i = 0; i < 3; i++) { const a = t * 2.4 + i * 2.1; flat(c, circle(Math.cos(a) * 40, -34 + Math.sin(a * 1.4) * 10, 1.8), '#2b2320'); } });
  S.subject([-34, -36, 34, 30], { name: 'sock soup' }); S.cam.frame([[-36, -38, 36, 30]], { shot: 'fs', fill: 0.34, move: 'in', amt: 0.14 }); S.captions({ y: 0.74 }); };
scenes.queue = (S) => { S.look('day'); street(S, { crumb: true });
  const q = people(S, [[0, 150, 24, { turn: 0.6, expr: 'smile' }], [1, 105, 26, { expr: 'smile' }], [2, 60, 24, { expr: 'neutral' }], [3, 15, 27, { expr: 'smile' }], [4, -30, 24, { expr: 'grin' }], [5, -75, 26, { expr: 'neutral' }], [6, -120, 24, { expr: 'smile' }]]);
  S.cam.move({ from: { x: 110, y: -110, h: 330 }, to: { x: -40, y: -110, h: 360 } }); S.captions({ y: 0.74 }); };
scenes.try = (S) => { S.look('day'); shop(S, { winX: 120 });
  const r = S.char({ ...ROSIE, x: 0, y: 0, turn: 0.2, expr: 'determined', pose: 'hold-one', poseOpts: { dx: 24, y: 16 } }); r.hold((c) => { paint(c, core.capsule(0, 14, 0, -20, 1.6), { fill: '#a8623c', ink: 0.5 }); paint(c, ellipse(0, -25, 6, 8), { fill: '#bb7449', ink: 0.6 }); }, { hand: 'R', grip: 'wrap', angle: -90, name: 'spoon' });
  counter(S, 0, -88, 300, (c, t, y) => { pot(c, -44, y, t); }); S.cam.frame(r, { shot: 'ms', move: 'in', amt: 0.1 }); S.captions({ y: 0.72 }); };
scenes.nothing1 = (S) => { S.look('day'); shop(S, { winX: 0, shelf: false });
  S.draw((c, t) => { const k = t * 1.1; c.save(); c.translate(-100 + k * 150, -14 + Math.abs(Math.sin(t * 6)) * -6); c.rotate(k * 5); c.strokeStyle = '#a9824e'; c.lineWidth = 1.2; for (let i = 0; i < 16; i++) { c.beginPath(); c.ellipse(0, 0, 14 - (i % 4), 9 + (i % 5), i * 0.4, 0, 5); c.stroke(); } c.restore(); });
  S.subject([-40, -230, 40, 0], { name: 'empty shop' }); S.cam.move({ from: { x: 0, y: -90, h: 330 }, to: { x: 0, y: -90, h: 310 } }); S.captions({ y: 0.74 }); };
scenes.paints = (S) => { S.look('day'); street(S, {});
  S.draw((c, t) => { const k = core.EASE.back(span(t, 0.1, 0.6, 'linear')); c.save(); c.translate(-130, -262); c.scale(0.5 + k * 0.5, 0.5 + k * 0.5); board(c, 0, 0, 236, 92, 'BEST SOUP!!!', { fill: '#ffcf4a', color: '#8f2f3a', size: 34 }); c.restore(); }, { depth: 0.97 });
  const r = S.char({ ...ROSIE, x: -130, y: 26, turn: 0.2, expr: 'hope', pose: 'cheer' }); r.pose('down', 'Nothing', 0.3).expr('sad', 'Nothing', 0.25).look(0.5, 0, 'Nothing', 0.2);
  S.cam.frame([r, [-240, -315, -20, 30]], { shot: 'fs', fill: 0.52, move: 'in', amt: 0.05 }); S.captions({ y: 0.74 }); };
scenes.rain = (S) => { S.look('dusk'); shop(S, { night: true, rain: true, winX: 85, shelfX: -130 });
  const b = S.char({ ...BOY, x: -34, y: 14, turn: 0.6, expr: 'worried' }); b.move({ to: [0, 14], t0: 0.0, t1: 0.9, gait: 'run' }).pose('chest', 1.6, 0.3).expr('tired', 1.6, 0.3).turn(0.2, 1.7, 0.3);
  S.draw((c, t) => { const R = RNG('drip', 2), bx = lerp(-34, 0, span(t, 0, 0.9)); for (let i = 0; i < 14; i++) { const u = (R.f() + t * 1.3) % 1; flat(c, ellipse(bx + R.r(-24, 24), -120 + u * 130, 1.3, 2.4), rgba('#bfe0ff', 0.85 * (1 - u))); } flat(c, ellipse(0, 18, 34 * span(t, 1.2, 2.2), 5 * span(t, 1.2, 2.2)), rgba('#9cc4ea', 0.6)); }, { depth: 1.003 });
  S.cam.frame([[-50, -150, 50, 20]], { shot: 'fs', fill: 0.56, move: 'in', amt: 0.12 }); S.captions({ y: 0.74 }); };
scenes.bowl = (S) => { S.look('lamp'); shop(S, { night: true, rain: true, winX: 130, blur: 3 });
  const r = S.char({ ...ROSIE, x: -34, y: 0, turn: 0.45, expr: 'smile', pose: 'hold-both', poseOpts: { y: 30 } }); r.hold((c, t) => bowl(c, 0, 0, t, { r: 13 }), { hand: 'both', grip: 'pinch', anchors: [[-12, 2], [12, 2]], name: 'bowl' });
  const b = S.char({ ...BOY, x: 40, y: 4, turn: -0.45, expr: 'awe' }); b.look(-0.6, 0.1, 0).expr('grin', 'free', 0.3);
  S.callout('FREE', { at: 'free', y: 0.14 }); S.cam.frame([r, b], { shot: 'ms', move: 'in', amt: 0.06 }); S.captions({ y: 0.74 }); };
const atWindow = (S, who, o = {}) => { // someone eats at the table right in front of the big window
  shop(S, { night: o.night, winX: 0, shelf: false, rain: o.rain, outside: o.outside }); S.prop('table', { x: 0, y: 24, w: 110, depth: 1.001 });
  const p = S.char({ ...who, x: 0, y: 4, depth: 0.999, stance: 'sit', expr: 'smile', pose: 'table', poseOpts: { top: -66 }, armsDepth: 1.004, ...o.char }); S.draw((c, t) => bowl(c, o.bx ?? 0, o.by ?? -70, t, { r: o.br ?? 15 }), { depth: 1.006 }); return p; };
scenes.sits = (S) => { S.look('lamp'); const b = atWindow(S, BOY, { night: true, rain: true, bx: 36, by: -66, br: 13, char: { y: -22 } }); b.expr('grin', 'window', 0.3).look(0, 0.5, 0).look(0, 0, 'window', 0.2); S.cam.frame(b, { shot: 'ms', move: 'out', amt: 0.1 }); S.captions({ y: 0.74 }); };
scenes.two = (S) => { S.look('dusk'); street(S, { rosie: true, night: true }); const a = people(S, [[1, -40, 26, { turn: -0.6 }], [2, 4, 28, { turn: -0.6 }]]);
  a[0].move({ to: [-125, 26], t0: 0, t1: S.dur + 0.2, gait: 'walk' }); a[1].move({ to: [-78, 28], t0: 0, t1: S.dur + 0.2, gait: 'walk' }); S.cam.frame([[-190, -240, 0, 30]], { shot: 'fs', fill: 0.5, move: 'left', amt: 0.04 }); S.captions({ y: 0.74 }); };
scenes.seehim = (S) => { S.look('lamp'); const b = atWindow(S, BOY, { night: true, bx: 36, by: -66, br: 13, char: { y: -22 } }); b.expr('laugh', 0).head({ tilt: 5 }, 0.1, 0.4); S.cam.frame(b, { shot: 'cu', move: 'in', amt: 0.12 }); S.captions({ y: 0.74 }); };
scenes.comein = (S) => { S.look('lamp'); shop(S, { night: true, winX: 110 }); const a = people(S, [[1, -36, 8, { turn: 0.25, expr: 'grin', pose: 'point' }], [2, 34, 10, { turn: -0.2, expr: 'hope' }]]); a[1].look(-0.5, 0, 0.2, 0.2); S.cam.frame(a, { shot: 'ms', move: 'in', amt: 0.08 }); S.captions({ y: 0.74 }); };
scenes.ten = (S) => { S.look('day'); street(S, { rosie: true }); people(S, [...[3, 5, 1, 0, 6].map((f, i) => [f, -168 + i * 34, 14, { turn: 0.3 - i * 0.2 }]), ...[0, 4, 2, 5, 1].map((f, i) => [f, -186 + i * 36, 40, { turn: 0.3 - i * 0.2, scale: 0.9 }])]).forEach((p, i) => p.expr('surprised', 0.1 + i * 0.08, 0.2).look(0, -0.3, 0.1));
  S.cam.move({ from: { x: -110, y: -110, h: 420 }, to: { x: -110, y: -110, h: 395 } }); S.captions({ y: 0.76 }); };
const crowdIn = (S, o = {}) => { shop(S, { winX: 0, shelf: false }); people(S, [[0, -66, 0, { expr: 'laugh' }], [3, -34, -4, { expr: 'grin' }], [4, 36, -4, { expr: 'smile', turn: -0.3 }], [5, 68, 0, { expr: 'laugh', turn: -0.3 }]]);
  const r = S.char({ ...ROSIE, x: 0, y: 34, depth: 1.004, turn: 0.1, expr: 'shock', pose: 'hands-up', ...o }); return r; };
scenes.full = (S) => { S.look('day'); const r = crowdIn(S); r.expr('grin', 'too', 0.3).pose('cheer', 'too', 0.3); S.cam.frame(r, { shot: 'fs', fill: 0.52, move: 'out', amt: 0.1 }); S.captions({ y: 0.76 }); };
scenes.why = (S) => { S.look('day'); S.set('studio', { color: ['#2f5d57', '#4fa39a'], bokeh: true }); S.draw((c, t) => { bowl(c, 0, 0, t, { r: 32 }); const k = span(t, 0.7, 1.1); c.save(); c.globalAlpha = k; c.strokeStyle = '#d2574a'; c.lineCap = 'round'; c.lineWidth = 7; for (const s of [-1, 1]) { c.beginPath(); c.moveTo(-30 * s, -28); c.lineTo(lerp(-30 * s, 30 * s, k), lerp(-28, 34, k)); c.stroke(); } c.restore(); });
  S.subject([-33, -30, 33, 36], { name: 'soup' }); S.cam.frame([[-36, -36, 36, 36]], { shot: 'fs', fill: 0.36, move: 'in', amt: 0.1 }); S.captions({ y: 0.74 }); };
scenes.check = (S) => { S.look('day'); S.set('studio', { color: ['#d98a4a', '#f1c98f'], bokeh: true }); const a = people(S, [[0, -58, 0, { turn: 0.5 }], [1, 0, 6, { turn: 0 }], [6, 58, 0, { turn: -0.5 }]]); a[0].look(0.9, 0, 0.2, 0.2); a[2].look(-0.9, 0, 0.2, 0.2); a[1].look(-0.9, 0, 0.1, 0.1).look(0.9, 0, 0.7, 0.2).expr('worried', 0.3, 0.2); S.cam.frame(a, { shot: 'ms', move: 'in', amt: 0.07 }); S.captions({ y: 0.74 }); };
scenes.sign = (S) => { S.look('dusk'); street(S, { night: true }); S.fx('fog', { amt: 0.4 }); S.draw((c, t) => { c.save(); c.translate(-180, -108); c.rotate(Math.sin(t * 2) * 0.08); board(c, 0, 0, 74, 30, 'EMPTY', { fill: '#8f2f3a', size: 15 }); c.restore(); }, { depth: 0.98 }); S.subject([-230, -240, -40, 0], { name: 'dark shop' }); S.cam.frame([[-240, -245, -20, 10]], { shot: 'fs', fill: 0.46, move: 'in', amt: 0.08 }); S.captions({ y: 0.74 }); };
scenes.promise = (S) => { S.look('golden'); const b = atWindow(S, BOY, { bx: 36, by: -66, br: 13, char: { y: -22 } }); b.expr('grin', 0).expr('laugh', 'promise', 0.3); S.cam.frame(b, { shot: 'cu', move: 'in', amt: 0.1 }); S.captions({ y: 0.74 }); };
scenes.after = (S) => { S.look('golden'); street(S, { rosie: true }); people(S, [[2, -88, 26, { turn: -0.6, expr: 'grin' }], [0, -44, 28, { turn: -0.5, expr: 'smile' }], [5, 0, 25, { turn: -0.5, expr: 'laugh' }], [3, 44, 28, { turn: -0.5, expr: 'smile' }], [4, 88, 26, { turn: -0.5, expr: 'smile' }], [1, 132, 28, { turn: -0.5, expr: 'grin' }], [6, 176, 26, { turn: -0.5, expr: 'smile' }]]); S.cam.move({ from: { x: -110, y: -110, h: 340 }, to: { x: 70, y: -110, h: 360 } }); S.captions({ y: 0.76 }); };
scenes.end = (S) => { S.look('golden'); shop(S, { winX: 0, shelf: false }); S.prop('table', { x: 0, y: 30, w: 120, depth: 1.001 }); S.draw((c, t) => { for (let i = 0; i < 2; i++) bowl(c, -30, -64 - i * 9, t, { r: 14, steam: false, soup: '#e8f3ee' }); bowl(c, 22, -66, t, { r: 15 }); }, { depth: 1.006 });
  S.callout('3RD BOWL', { at: 'third', y: 0.14 }); S.subject([-50, -100, 50, -40], { name: 'bowls' }); S.cam.frame([[-52, -104, 52, -36]], { shot: 'fs', fill: 0.3, move: 'in', amt: 0.12 }); S.captions({ y: 0.74 }); };
scenes.reveal = (S) => { S.look('golden'); const m = atWindow(S, CRUMB, { char: { expr: 'shock' } }); m.expr('smirk', 'Crumb', 0.35).look(0.4, 0, 'Crumb', 0.2); S.cam.frame(m, { shot: 'mcu', move: 'in', amt: 0.14 }); S.captions({ y: 0.74 }); };
