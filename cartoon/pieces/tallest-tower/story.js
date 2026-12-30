// "Build the tallest tower on Earth": problem, fix, next problem ... and the last fix is the Burj Khalifa.
// Facts checked: buttressed core with three wings, 27 setbacks in a spiral, ice in the concrete and night pours,
// pumped to 606 m, 828 m high, sways about 1.5 m at the top.
const { scenes, split, core } = TOON;
const { paint, flat, ellipse, circle, rrect, rect, poly, line, glow, vgrad, text, RNG, span, lerp, clamp, rgba, darken, lighten, mix, EASE } = core;

split('hook', 'falls', 1, 'fall');
split('fat', 'rooms', 1, 'rooms');
split('core', 'Push', 1, 'push');
split('wind', 'curls', 1, 'curl');
split('steps', 'cut', 1, 'cut');
split('steps', 'wind', 1, 'calm');
split('heat', 'concrete', 1, 'hard');
split('heat', 'mix', 1, 'ice');
split('name', 'Eight', 1, 'height');
split('end', 'top', 1, 'sway');

const YOU = { outfit: 'shirt', hair: 'short', hairColor: 'dark', skin: 'tan', eyes: 'brown', colors: { shirt: '#ff8a3c', pants: '#34466b' }, seed: 'builder' };
const FONT = 'Montserrat, Arial, sans-serif';

// ---------- painted helpers ----------
const SKY = { day: ['#4fb3e0', '#ffe9c2'], hot: ['#ff9d4a', '#ffe6a8'], night: ['#0f1840', '#3f4f8c'], gold: ['#3d6fb5', '#ffc27a'], storm: ['#41556f', '#a9b9c2'] };
function world(S, sky, o = {}) { // sky, clouds or stars, a far skyline and sand, ground line at y = 0
  S.draw((c, t) => {
    const H = o.high ?? 1100; vgrad(c, -1500, -H, 3000, H, SKY[sky]);
    if (sky === 'night') { const R = RNG('st', 1); for (let i = 0; i < 150; i++) { c.fillStyle = rgba('#ffffff', 0.35 + 0.5 * Math.abs(Math.sin(t * 2 + i))); c.fillRect(R.r(-700, 700), -R.r(60, H), 2.2, 2.2); } }
    else { const R = RNG('cl', 2), n = Math.round(H / 90); for (let i = 0; i < n; i++) { const x = R.r(-420, 420) + t * R.r(6, 16) * (sky === 'storm' ? 5 : 1), y = -R.r(200, H), s = R.r(24, 54); for (const [dx, dy, r] of [[-1, 0.1, 0.7], [0, -0.15, 1], [1, 0.1, 0.75]]) flat(c, ellipse(x + dx * s, y + dy * s, s * r, s * r * 0.5), rgba('#ffffff', sky === 'storm' ? 0.35 : 0.75)); } }
  }, { depth: 0.6 });
  S.draw((c) => { const R = RNG('sl', 4), col = mix(SKY[sky][1], '#2a3a66', sky === 'night' ? 0.75 : 0.35); for (let x = -900; x < 900; x += 34) { const h = R.r(24, 95); c.fillStyle = col; c.fillRect(x, -h, 30, h + 10); if (sky === 'night') { c.fillStyle = '#ffd98a'; for (let k = 0; k < 4; k++) if (R.f() > 0.4) c.fillRect(x + 5 + (k % 2) * 13, -h + 8 + k * 11, 5, 5); } } }, { depth: 0.8 });
  S.draw((c) => { const a = sky === 'night' ? '#6d6480' : '#f0c98a', b = sky === 'night' ? '#3f3a56' : '#c98f52'; vgrad(c, -1500, -4, 3000, 700, [a, b]); const R = RNG('sd', 3); for (let i = 0; i < 40; i++) line(c, [[R.r(-500, 500), 20 + i * 9], [R.r(-500, 500), 22 + i * 9]], { width: 0.8, color: rgba(b, 0.35) }); }, { depth: 0.98 });
}
function floorBox(c, x, y, w, h, col, seed = 0) { // one storey, bottom centre at (x, y)
  paint(c, rrect(x - w / 2, y - h, w, h, 2), { fill: col, ink: 0.8, shade: 0.25 });
  const n = Math.max(1, Math.floor(w / 17)); for (let i = 0; i < n; i++) paint(c, rrect(x - w / 2 + (w / n) * (i + 0.5) - 5, y - h * 0.74, 10, h * 0.45, 1.2), { fill: (i + seed) % 3 ? '#cfeaf5' : '#ffd98a', ink: 0.4, shade: 0 });
}
const COLS = ['#e4574a', '#f0a63a', '#4fa39a', '#5a7fc4', '#b8628f'];
// the stepped tower seen from the front: tubes [x, width, height]; o.cut 0..1 = the steps appear, o.h = how much is built
const TUBES = [[0, 24, 600], [-13, 16, 540], [13, 16, 498], [-24, 16, 440], [24, 16, 392], [-36, 16, 330], [36, 16, 282], [-48, 16, 214], [48, 16, 164], [-60, 16, 104], [60, 16, 60], [-7, 15, 350], [8, 15, 250], [0, 17, 128]];
function tower(c, o = {}) {
  const cut = o.cut ?? 1, H = o.h ?? 1, bend = o.bend || 0, glass = o.glass ?? 1, night = o.night, top = 600;
  const bx = (y) => bend * Math.pow(clamp(-y / top, 0, 1.4), 2);
  if (o.spire) { const k = o.spire, y1 = -590 - 190 * k; paint(c, poly([[bx(-560) - 6, -560], [bx(y1) - 0.8, y1], [bx(y1) + 0.8, y1], [bx(-560) + 6, -560]]), { fill: '#dfe8ef', ink: 0.6, shade: 0.2 }); }
  TUBES.forEach(([x, w, h], n) => {
    const hh = Math.min(lerp(560, h, clamp(cut * 1.6 - (h / 600) * 0.6, 0, 1)), H * 620); if (hh < 3) return;
    const seg = 14, L = [], R = []; for (let i = 0; i <= seg; i++) { const y = -hh * (i / seg), b = bx(y); L.push([x - w / 2 + b, y]); R.unshift([x + w / 2 + b, y]); }
    const base = mix('#c9b79b', n % 2 ? '#7fb2d6' : '#94c3e0', glass);
    paint(c, poly([...L, ...R]), { fill: night ? darken(base, 0.45) : base, ink: 0.55, shade: 0.28 });
    c.strokeStyle = rgba(night ? '#ffe2a0' : '#ffffff', 0.45); c.lineWidth = 0.7; c.beginPath(); for (let y = -8; y > -hh + 4; y -= 9) { const b = bx(y); c.moveTo(x - w / 2 + 2 + b, y); c.lineTo(x + w / 2 - 2 + b, y); } c.stroke();
    if (o.terr) { const k = EASE.back(span(o.terr, n * 0.04, n * 0.04 + 0.3, 'linear')); if (k > 0.05) { const b = bx(-hh); paint(c, rrect(x + b - (w / 2 + 2) * k, -hh - 5, (w + 4) * k, 5, 1.5), { fill: '#fff3dc', ink: 0.5 }); for (const s of [-1, 0, 1]) flat(c, circle(x + b + s * w * 0.3, -hh - 7 * k, 2.6 * k), '#5fae5a'); } }
  });
}
function swirl(c, x, y, r, t, dir = 1, a = 0.85) { c.save(); c.translate(x, y); c.rotate(dir * t * 4); c.strokeStyle = rgba('#ffffff', a); c.lineCap = 'round'; c.lineWidth = Math.max(1, r * 0.13); c.beginPath(); for (let i = 0; i <= 34; i++) { const q = i / 34, an = q * 9 * dir, rr = r * q; i ? c.lineTo(Math.cos(an) * rr, Math.sin(an) * rr) : c.moveTo(0, 0); } c.stroke(); c.restore(); }
const gust = (c, t, y, len = 200, a = 0.7) => { const u = (t * 1.6 + y * 0.013) % 1; line(c, [[-300 + u * 500, y], [-300 + u * 500 + len * 0.5, y - 5], [-300 + u * 500 + len, y]], { width: 2.4, color: rgba('#ffffff', a * Math.sin(Math.PI * clamp(u, 0, 1))) }); };

// ---------- 1 stack it up ----------
scenes.hook = (S) => { S.look('day'); world(S, 'day');
  S.draw((c, t) => { for (let i = 0; i < 12; i++) { const k = EASE.back(span(t, i * 0.2 - 0.5, i * 0.2 - 0.25, 'linear')); if (k <= 0) continue; floorBox(c, 30 + Math.sin(i * 2.1) * 4 + Math.sin(t * 5) * i * 0.5, -i * 40 - (1 - k) * 90, 76, 40, COLS[i % 5], i); } });
  const you = S.char({ ...YOU, x: -72, y: 12, turn: 0.5, expr: 'grin', pose: 'cheer', scale: 0.92 }); you.look(0.5, -0.8, 0);
  S.cam.move({ from: { x: 0, y: -150, h: 520 }, to: { x: 0, y: -215, h: 640 } }); S.captions({ y: 0.74 }); };
scenes.fall = (S) => { S.look('day'); world(S, 'day');
  S.draw((c, t) => { const k = Math.pow(span(t, 0, 0.75, 'linear'), 2.4); c.save(); c.translate(68, 0); c.rotate(k * 1.42); for (let i = 0; i < 12; i++) floorBox(c, -38 + Math.sin(i * 2.1) * 4 + k * i * 3, -i * 40 - k * i * 3, 76, 40, COLS[i % 5], i); c.restore();
    const d = span(t, 0.65, 1.5); if (d > 0) { const R = RNG('du', 5); for (let i = 0; i < 26; i++) flat(c, circle(R.r(40, 420) + (i % 2 ? 1 : -1) * d * 30, -R.r(0, 70) * d - 6, R.r(14, 34) * (0.4 + d)), rgba('#e8c694', 0.8 * (1 - d))); } });
  const you = S.char({ ...YOU, x: -72, y: 12, turn: 0.5, expr: 'shock', pose: 'hands-up', scale: 0.92 }); you.look(0.7, -0.4, 0);
  S.cam.move({ from: { x: 0, y: -190, h: 620 }, to: { x: 20, y: -150, h: 520 } }).shake(0.8); S.captions({ y: 0.74 }); };

// ---------- 2 fat tower, and the cave inside it ----------
scenes.fat = (S) => { S.look('day'); world(S, 'day');
  S.draw((c, t) => { const g = EASE.back(span(t, 0.15, 0.75, 'linear')); for (let i = 0; i < 11; i++) floorBox(c, 0, -i * 40, 60 + (10 - i) * 19 * g, 40, COLS[i % 5], i); });
  const you = S.char({ ...YOU, x: 0, y: 70, depth: 1.01, turn: 0.1, expr: 'smug', pose: 'hips', scale: 0.92 }); you.expr('grin', 'stands', 0.3);
  S.cam.move({ from: { x: 0, y: -170, h: 640 }, to: { x: 0, y: -165, h: 590 } }); S.captions({ y: 0.76 }); };
scenes.rooms = (S) => { S.look('day');
  S.draw((c) => { vgrad(c, -400, -400, 800, 400, ['#2a2440', '#4a3d5c']); vgrad(c, -400, 0, 800, 300, ['#3a2f48', '#221b30']); for (let y = -380; y < 0; y += 26) for (let x = -390 + ((y / 26) % 2) * 26; x < 390; x += 52) paint(c, rrect(x, y, 50, 24, 2), { fill: '#51456a', ink: 0.35, shade: 0.2 }); }, { depth: 0.94 });
  S.draw((c, t) => { paint(c, rrect(-46, -232, 92, 58, 3), { fill: '#fff3dc', ink: 0.8 }); text(c, 'WINDOW', 0, -210, { size: 14, font: FONT, weight: 800, color: '#8f2f3a' }); text(c, '(sorry)', 0, -190, { size: 10, font: FONT, weight: 700, color: '#6a5a60' }); }, { depth: 0.96 });
  S.draw((c, t) => { for (let i = 0; i < 3; i++) { const x = Math.sin(t * 1.7 + i * 2.2) * 70, y = -255 + Math.cos(t * 2.3 + i) * 18 - i * 12, w = 9 + Math.sin(t * 16 + i) * 4; paint(c, poly([[x - 16, y - w], [x - 5, y - 2], [x, y - 5], [x + 5, y - 2], [x + 16, y - w], [x + 8, y + 5], [x, y + 3], [x - 8, y + 5]]), { fill: '#1c1628', ink: 0.4 }); } }, { depth: 0.97 });
  const you = S.char({ ...YOU, x: 0, y: 0, turn: 0.15, expr: 'worried', pose: 'crossed' }); you.look(0, -0.7, 0).look(0, 0, 'Congratulations', 0.2).expr('disappointed', 'Congratulations', 0.3);
  S.cam.move({ from: { x: 0, y: -135, h: 330 }, to: { x: 0, y: -140, h: 400 } }); S.captions({ y: 0.74 }); };

// ---------- 3 core and wings, seen from above ----------
function plan(c, t, o = {}) {
  const wing = (a, k, col, off = 0) => { c.save(); c.rotate(a); c.translate((1 - k) * 130 + off, 0); paint(c, rrect(24, -17, 82, 34, 15), { fill: col, ink: 1, shade: 0.2 }); for (let i = 0; i < 4; i++) for (const s of [-1, 1]) flat(c, rrect(33 + i * 17, s * 12.5 - 2.5, 11, 5, 1.5), '#d8f0fa'); c.restore(); };
  [-90, 30, 150].forEach((d, i) => { const k = EASE.back(span(t, o.t0 + i * 0.28, o.t0 + i * 0.28 + 0.35, 'linear')); if (k > 0.01) wing((d * Math.PI) / 180, k, o.cols ? o.cols[i] : '#f0a63a', o.off && i === 0 ? o.off : 0); });
  const hex = []; for (let i = 0; i < 6; i++) hex.push([Math.cos((i * Math.PI) / 3 + 0.52) * 31, Math.sin((i * Math.PI) / 3 + 0.52) * 31]); paint(c, poly(hex), { fill: '#e4574a', ink: 1.1, shade: 0.2 }); text(c, 'CORE', 0, 0, { size: 13, font: FONT, weight: 800, color: '#ffffff' });
}
const blueprint = (S) => S.draw((c) => { vgrad(c, -400, -400, 800, 800, ['#245a86', '#173f63']); c.strokeStyle = rgba('#ffffff', 0.12); c.lineWidth = 0.8; for (let i = -400; i < 400; i += 20) { c.beginPath(); c.moveTo(i, -400); c.lineTo(i, 400); c.moveTo(-400, i); c.lineTo(400, i); c.stroke(); } }, { depth: 0.9 });
scenes.core = (S) => { S.look('day'); blueprint(S); const w = S.at('three'); S.draw((c, t) => plan(c, t, { t0: w })); S.subject([-95, -110, 95, 60], { name: 'floor plan' }); S.callout('3 WINGS', { at: 'three', y: 0.14 }); S.cam.move({ from: { x: 0, y: 0, h: 330, rot: -4 }, to: { x: 0, y: 0, h: 370, rot: 3 } }); S.captions({ y: 0.76 }); };
scenes.push = (S) => { S.look('day'); blueprint(S); const h = S.at('other');
  S.draw((c, t) => { const p = Math.abs(Math.sin(t * 7)) * 3, on = t > h; plan(c, 9 + t, { t0: 0, off: -p, cols: ['#f0a63a', on ? '#6fc46a' : '#f0a63a', on ? '#6fc46a' : '#f0a63a'] }); const y = -118 - Math.sin(t * 7) * 6; paint(c, poly([[-13, y - 46], [13, y - 46], [13, y - 20], [25, y - 20], [0, y + 3], [-25, y - 20], [-13, y - 20]]), { fill: '#ffffff', ink: 1 });
    if (on) for (const d of [30, 150]) { const a = (d * Math.PI) / 180; text(c, 'HOLD', Math.cos(a) * 65, Math.sin(a) * 65, { size: 13, font: FONT, weight: 800, color: '#174a2a' }); } });
  S.subject([-95, -160, 95, 60], { name: 'floor plan' }); S.cam.move({ from: { x: 0, y: -20, h: 380 }, to: { x: 0, y: -20, h: 350 } }); S.captions({ y: 0.76 }); };

// ---------- 4 wind ----------
scenes.wind = (S) => { S.look('day'); world(S, 'day', { high: 1300 }); S.draw((c, t) => { tower(c, { cut: 0, glass: 0, bend: 0 }); for (let i = 0; i < 7; i++) gust(c, t, -560 + i * 80, 150, span(t, S.at('wind'), S.at('wind') + 0.3) * 0.9); });
  const you = S.char({ ...YOU, x: -118, y: 30, depth: 1.01, turn: 0.4, expr: 'grin', pose: 'hips', scale: 0.92 }); you.expr('worried', 'wind', 0.25).look(-0.7, -0.4, 'wind', 0.2); S.cam.move({ from: { x: -40, y: -170, h: 560 }, to: { x: -20, y: -260, h: 780 } }); S.captions({ y: 0.76 }); };
scenes.curl = (S) => { S.look('storm'); world(S, 'storm', { high: 1300 }); const L = S.at('left');
  S.draw((c, t) => { const g = span(t, L, S.dur, 'linear'); for (let i = 0; i < 6; i++) gust(c, t, -600 + i * 95, 170, 0.6); tower(c, { cut: 0, glass: 0, bend: Math.sin((t - L) * 7.5) * (6 + g * 80) }); for (let i = 0; i < 4; i++) { const s = Math.floor((t - L) * 2.4 + i) % 2 ? 1 : -1, u = ((t * 1.2 + i * 0.25) % 1); swirl(c, s * (95 + u * 60), -520 + i * 105 - u * 20, 38 + g * 18, t, s, 0.9 * Math.sin(Math.PI * u)); } });
  S.subject([-70, -600, 70, 0], { name: 'swinging tower' }); S.cam.move({ from: { x: 0, y: -290, h: 760 }, to: { x: 0, y: -300, h: 700 } }).shake(0.5); S.captions({ y: 0.76 }); };

// ---------- 5 the steps ----------
scenes.steps = (S) => { S.look('golden'); world(S, 'gold'); const you = S.char({ ...YOU, x: 0, y: 0, turn: 0.2, expr: 'determined', pose: 'chin' }); you.expr('grin', 'crazy', 0.25).pose('cheer', 'crazy', 0.3); S.cam.frame(you, { shot: 'ms', move: 'in', amt: 0.14 }); S.captions({ y: 0.74 }); };
scenes.cut = (S) => { S.look('day'); world(S, 'day', { high: 1300 });
  S.draw((c, t) => { const k = span(t, 0.25, S.dur * 0.72, 'linear'); tower(c, { cut: k, glass: 0 }); const a = t * 5, y = -40 - k * 540, w = lerp(80, 22, k); if (k < 0.99) { c.strokeStyle = '#ffcf4a'; c.lineWidth = 5; c.lineCap = 'round'; c.beginPath(); for (let i = 0; i < 26; i++) { const q = a - i * 0.13; i ? c.lineTo(Math.cos(q) * w, y + i * 2.4 + Math.sin(q) * 10) : c.moveTo(Math.cos(q) * w, y + Math.sin(q) * 10); } c.stroke(); glow(c, Math.cos(a) * w, y + Math.sin(a) * 10, 34, '#fff0a0', 0.9); } });
  S.subject([-70, -600, 70, 0], { name: 'stepped tower' }); S.callout('27 STEPS', { at: 'spiral', y: 0.13 }); S.cam.move({ from: { x: 0, y: -250, h: 700 }, to: { x: 0, y: -365, h: 960 } }); S.captions({ y: 0.76 }); };
scenes.calm = (S) => { S.look('storm'); world(S, 'storm', { high: 1300 });
  S.draw((c, t) => { for (let i = 0; i < 6; i++) gust(c, t, -600 + i * 95, 130, 0.5); tower(c, { cut: 1, glass: 0, bend: Math.sin(t * 5) * 2 }); const R = RNG('cw', 8); for (let i = 0; i < 15; i++) { const u = (R.f() + t * R.r(0.5, 1.3)) % 1, s = R.f() > 0.5 ? 1 : -1; swirl(c, s * (R.r(50, 120) + u * 50), -R.r(60, 580), R.r(8, 17), t * R.r(0.6, 1.8), s, 0.85 * Math.sin(Math.PI * u)); } });
  S.subject([-70, -600, 70, 0], { name: 'calm tower' }); S.cam.move({ from: { x: 0, y: -320, h: 820 }, to: { x: 0, y: -320, h: 760 } }); S.captions({ y: 0.76 }); };

// ---------- 6 heat, ice, night ----------
function bucket(c, x, y, wet) { paint(c, poly([[x - 40, y - 62], [x + 40, y - 62], [x + 31, y], [x - 31, y]]), { fill: '#ffcf4a', ink: 1, shade: 0.25 }); paint(c, ellipse(x, y - 62, 40, 10), { fill: wet ? '#9aa3ab' : '#b9b3a8', ink: 0.8 }); }
function sun(c, t, x, y, r) { glow(c, x, y, r * 3, '#fff0a0', 0.9); for (let i = 0; i < 12; i++) { const a = i * 0.524 + t * 0.5, q = r * (1.45 + Math.sin(t * 6 + i) * 0.12); line(c, [[x + Math.cos(a) * r * 1.15, y + Math.sin(a) * r * 1.15], [x + Math.cos(a) * q, y + Math.sin(a) * q]], { width: 5, color: '#ffb52e' }); } paint(c, circle(x, y, r), { fill: '#ffd23f', ink: 0.9, shade: 0.1 }); }
scenes.heat = (S) => { S.look('golden'); world(S, 'hot'); S.draw((c, t) => sun(c, t, 52, -262, 34), { depth: 0.7 }); const you = S.char({ ...YOU, x: 0, y: 6, turn: 0.2, expr: 'exhausted', pose: 'down' });
  S.draw((c, t) => { for (let i = 0; i < 5; i++) { const u = (t * 1.1 + i * 0.2) % 1; flat(c, ellipse(-24 + i * 12, -150 + u * 70, 2, 3.6), rgba('#8fd3ff', 1 - u)); } }, { depth: 1.01 }); S.callout('45°C', { at: 'desert', y: 0.16, x: 0.32 }); S.cam.move({ from: { x: 0, y: -130, h: 370 }, to: { x: 0, y: -130, h: 330 } }); S.captions({ y: 0.76 }); };
scenes.hard = (S) => { S.look('golden'); world(S, 'hot'); const you = S.char({ ...YOU, x: -48, y: 0, turn: 0.5, expr: 'angry', pose: 'hips' }); you.expr('shock', 'fast', 0.25).look(0.6, 0.6, 0);
  S.draw((c, t) => { bucket(c, 46, 8, false); const k = span(t, 0.3, 0.9); line(c, [[46, -62], [46, -138]], { width: 7, color: '#a8623c' }); paint(c, rrect(32, -146, 28, 10, 4), { fill: '#a8623c', ink: 0.7 }); c.strokeStyle = '#4a443c'; c.lineWidth = 1.7; c.beginPath(); for (const [a, b, d, e] of [[46, -54, 20, -58], [46, -54, 70, -50], [46, -54, 60, -61], [46, -54, 34, -48]]) { c.moveTo(a, b); c.lineTo(lerp(a, d, k), lerp(b, e, k)); } c.stroke(); }, { depth: 1.01 });
  S.cam.move({ from: { x: 0, y: -90, h: 350 }, to: { x: 8, y: -84, h: 310 } }); S.captions({ y: 0.76 }); };
scenes.ice = (S) => { S.look('night'); world(S, 'night'); S.draw((c) => { glow(c, -52, -240, 90, '#fff4cf', 0.5); paint(c, circle(-52, -240, 22), { fill: '#fff4cf', ink: 0.4, shade: 0.15 }); }, { depth: 0.65 });
  const you = S.char({ ...YOU, x: -48, y: 0, turn: 0.5, expr: 'grin', pose: 'point' }); S.draw((c, t) => { bucket(c, 46, 8, true); for (let i = 0; i < 9; i++) { const u = (t * 1.25 + i / 9) % 1, x = 46 + Math.sin(i * 2.4) * 22, y = -220 + u * 160; c.save(); c.translate(x, y); c.rotate(t * 3 + i); c.globalAlpha = u > 0.93 ? 0 : 1; paint(c, rrect(-8, -8, 16, 16, 3), { fill: '#c9f0ff', ink: 0.7, gloss: 0.7 }); c.restore(); } }, { depth: 1.01 });
  S.cam.move({ from: { x: 0, y: -110, h: 340 }, to: { x: 0, y: -125, h: 380 } }); S.captions({ y: 0.76 }); };

// ---------- 7 pump ----------
scenes.pump = (S) => { S.look('night'); world(S, 'night', { high: 1500 });
  S.draw((c, t) => { const k = span(t, 0.35, S.dur * 0.68, 'inOut'); tower(c, { glass: 0.2, night: true, h: 1 }); line(c, [[86, 0], [86, -606]], { width: 12, color: '#2b2f45' }); line(c, [[86, 0], [86, -606]], { width: 8, color: '#ffcf4a' }); line(c, [[86, 0], [86, -606 * k]], { width: 5, color: '#8f979f' }); glow(c, 86, -606 * k, 30, '#ffffff', 0.8); paint(c, rrect(62, -30, 74, 34, 5), { fill: '#e4574a', ink: 0.9 }); text(c, 'PUMP', 99, -13, { size: 15, font: FONT, weight: 800, color: '#ffffff' });
    const d = span(t, S.dur * 0.68, S.dur * 0.68 + 0.4); if (d > 0) for (let i = 0; i < 10; i++) flat(c, circle(86 - i * 6 * d, -606 - Math.sin((i / 9) * Math.PI) * 18 * d, 5), '#8f979f'); text(c, Math.round(606 * k) + ' m', 142, -606 * k - 6, { size: 25, font: FONT, weight: 800, color: '#ffffff' }); });
  S.subject([-70, -606, 140, 0], { name: 'pump pipe' }); S.cam.keys([[0, { x: 72, y: -110, h: 440 }], [0.35, { x: 72, y: -110, h: 440 }], [S.dur * 0.7, { x: 72, y: -560, h: 440 }], [S.dur, { x: 66, y: -545, h: 480 }]]); S.captions({ y: 0.76 }); };

// ---------- 8 glass, terraces, needle ----------
scenes.add = (S) => { S.look('day'); world(S, 'day', { high: 1500 }); const g = S.at('glass'), b = S.at('terraces'), n = S.at('needle');
  S.draw((c, t) => { const gk = span(t, g, g + 0.45), sk = EASE.back(span(t, n - 0.15, n + 0.4, 'linear')); tower(c, { glass: gk, terr: t > b ? t - b + 0.01 : 0, spire: sk > 0 ? sk : 0 }); if (gk > 0 && gk < 1) glow(c, 0, -600 * gk, 120, '#ffffff', 0.8); });
  S.subject([-70, -780, 70, 0], { name: 'finished tower' }); S.cam.keys([[0, { x: 0, y: -260, h: 620 }], [b, { x: 0, y: -300, h: 480 }], [n - 0.2, { x: 0, y: -420, h: 480 }], [S.dur, { x: 0, y: -520, h: 700 }]]); S.captions({ y: 0.76 }); };

// ---------- 9 the name ----------
scenes.name = (S) => { S.look('golden'); world(S, 'gold', { high: 1700 }); S.draw((c, t) => tower(c, { terr: 9, spire: 1 })); S.subject([-70, -780, 70, 0], { name: 'Burj Khalifa' }); S.callout('BURJ KHALIFA', { at: 'Burj', y: 0.13, size: 0.095 }); S.fx('glints', { area: [-60, -600, 60, -40], count: 14 }); S.cam.move({ from: { x: 0, y: -160, h: 460 }, to: { x: 0, y: -430, h: 1250 } }); S.captions({ y: 0.76 }); };
scenes.height = (S) => { S.look('golden'); world(S, 'gold', { high: 1700 }); S.draw((c, t) => { tower(c, { terr: 9, spire: 1 }); const k = span(t, 0, 0.9); line(c, [[98, 0], [98, -780 * k]], { width: 5, color: '#ffffff' }); for (const y of [0, -780 * k]) line(c, [[84, y], [112, y]], { width: 5, color: '#ffffff' }); });
  S.subject([-70, -780, 110, 0], { name: 'Burj Khalifa' }); S.callout('828 M', { at: 'Eight', y: 0.135 }); S.cam.move({ from: { x: 10, y: -430, h: 1250 }, to: { x: 10, y: -432, h: 1190 } }); S.captions({ y: 0.76 }); };

// ---------- 10 it still moves ----------
scenes.end = (S) => { S.look('golden'); world(S, 'gold'); const you = S.char({ ...YOU, x: 0, y: 0, turn: 0.1, expr: 'smug', pose: 'think' }); S.cam.frame(you, { shot: 'mcu', move: 'in', amt: 0.1 }); S.captions({ y: 0.74 }); };
scenes.sway = (S) => { S.look('golden'); S.draw((c, t) => { vgrad(c, -900, -900, 1800, 1800, SKY.gold); for (let i = 0; i < 9; i++) { const y = 40 + i * 30, x = ((i * 137 + t * 30) % 700) - 350; for (const d of [-40, 0, 40]) flat(c, ellipse(x + d, y, 52, 20), rgba('#fff3e0', 0.85)); } }, { depth: 0.7 });
  const X = (t) => Math.sin(t * 2.6) * 26; S.draw((c, t) => { const x = X(t); paint(c, poly([[x - 58, 0], [x + 58, 0], [40, 420], [-40, 420]]), { fill: '#7fb2d6', ink: 1, shade: 0.25 }); for (let i = 1; i < 14; i++) line(c, [[x * (1 - i / 14) - 54 + i, i * 28], [x * (1 - i / 14) + 54 - i, i * 28]], { width: 1.6, color: rgba('#ffffff', 0.55) }); paint(c, rrect(x - 66, -8, 132, 12, 4), { fill: '#fff3dc', ink: 0.8 }); });
  const a = 2.6, T = S.dur, ks = []; for (let i = 0; i <= 60; i++) ks.push([(i / 60) * T, X((i / 60) * T)]);
  const you = S.char({ ...YOU, x: 0, y: -8, depth: 1.001, turn: 0.1, expr: 'shock', pose: 'hands-up', scale: 0.9 }); you.expr('laugh', 'purpose', 0.25);
  let prev = 0; const N = Math.ceil((T * a) / Math.PI); for (let i = 0; i <= N; i++) { const t1 = (Math.PI * (i + 0.5)) / a; you.move({ to: [i % 2 ? -26 : 26, -8], t0: prev, t1, gait: 'slide' }); prev = t1; }
  S.callout('1.5 METRES', { at: 'one', y: 0.13, size: 0.1 }); S.cam.move({ from: { x: 0, y: -40, h: 430 }, to: { x: 0, y: -50, h: 390 } }); S.captions({ y: 0.76 }); };
