// cel-story music bed: a soft, original score synthesized in an OfflineAudioContext (deterministic, no samples).
// moods: 'story' (warm minor, piano-like plucks), 'tense' (low pulse + drone), 'hopeful' (major lift), 'none'.
import { RNG, clamp } from './core.js';

const MIDI = (m) => 440 * 2 ** ((m - 69) / 12);
const MOODS = {
  story: { bpm: 84, root: 50, prog: [[0, 3, 7], [-4, 0, 3], [-9, -5, 0], [-2, 2, 5]], arp: [0, 7, 12, 15, 12, 7], pulse: 0.0, bright: 1800 },
  tense: { bpm: 96, root: 45, prog: [[0, 3, 7], [1, 5, 8], [0, 3, 7], [-2, 2, 5]], arp: [0, 12, 7, 12], pulse: 0.5, bright: 1200 },
  hopeful: { bpm: 88, root: 48, prog: [[0, 4, 7], [-5, -1, 2], [-3, 0, 4], [-7, -3, 0]], arp: [0, 7, 12, 16, 12, 7], pulse: 0.15, bright: 2400 },
  hero: { bpm: 142, root: 50, prog: [[0, 3, 7], [-4, 0, 3], [-2, 2, 5], [0, 3, 7], [-4, 0, 3], [3, 7, 10], [-2, 2, 5], [-5, -1, 2]], arp: [0, 7, 12, 7, 15, 12, 7, 12], pulse: 0.8, bright: 3000, drums: true, tune: [[12, 0, 1.5], [15, 1.5, 0.5], [14, 2, 1], [10, 3, 1], [12, 4, 2.5], [7, 6.5, 0.5], [10, 7, 1], [14, 8, 1.5], [17, 9.5, 0.5], [15, 10, 1], [14, 11, 1], [12, 12, 3]] },
};

export async function renderScore(duration, opts = {}) {
  const mood = MOODS[opts.mood || 'story'] || MOODS.story, sr = 48000, len = Math.ceil((duration + 0.5) * sr);
  const ac = new OfflineAudioContext(2, len, sr), R = RNG('score', opts.seed ?? 'cel');
  const master = ac.createGain(); master.gain.value = 0.7;
  const comp = ac.createDynamicsCompressor(); comp.threshold.value = -18; comp.ratio.value = 3; master.connect(comp); comp.connect(ac.destination);
  // reverb from a seeded noise impulse
  const irLen = Math.floor(sr * 2.6), ir = ac.createBuffer(2, irLen, sr);
  for (let c = 0; c < 2; c++) { const d = ir.getChannelData(c), RR = RNG('ir', c); for (let i = 0; i < irLen; i++) d[i] = (RR.f() * 2 - 1) * Math.pow(1 - i / irLen, 3.2); }
  const verb = ac.createConvolver(); verb.buffer = ir; const wet = ac.createGain(); wet.gain.value = 0.35; verb.connect(wet); wet.connect(master);
  const bus = ac.createGain(); bus.connect(master); bus.connect(verb);
  const beat = 60 / mood.bpm, bar = beat * 4, nBars = Math.ceil(duration / bar) + 1;
  const fadeIn = opts.fadeIn ?? 1.2, fadeOut = opts.fadeOut ?? 2.0;
  const env = (g, t0, a, peak, hold, rel) => { g.gain.setValueAtTime(0, t0); g.gain.linearRampToValueAtTime(peak, t0 + a); g.gain.setValueAtTime(peak, t0 + a + hold); g.gain.exponentialRampToValueAtTime(0.0001, t0 + a + hold + rel); };
  const fadeK = (t) => clamp(t / fadeIn) * clamp((duration - t) / fadeOut);
  for (let b = 0; b < nBars; b++) {
    const t0 = b * bar, chord = mood.prog[b % mood.prog.length];
    if (t0 > duration) break;
    const fk = Math.max(0.05, fadeK(t0 + bar / 2));
    // pad: two detuned triangles per chord tone through a lowpass
    const lp = ac.createBiquadFilter(); lp.type = 'lowpass'; lp.frequency.value = mood.bright * 0.6; lp.connect(bus);
    for (const n of chord) for (const det of [-6, 6]) {
      const o = ac.createOscillator(); o.type = 'triangle'; o.frequency.value = MIDI(mood.root + 12 + n); o.detune.value = det;
      const g = ac.createGain(); env(g, t0, bar * 0.35, 0.028 * fk, bar * 0.45, bar * 0.6); o.connect(g); g.connect(lp); o.start(t0); o.stop(t0 + bar * 1.5);
    }
    // bass: root note, soft sine
    { const o = ac.createOscillator(); o.type = 'sine'; o.frequency.value = MIDI(mood.root - 12 + chord[0]); const g = ac.createGain(); env(g, t0, 0.05, 0.12 * fk, bar * 0.6, bar * 0.35); o.connect(g); g.connect(bus); o.start(t0); o.stop(t0 + bar * 1.1); }
    // plucks: arpeggio on eighths, piano-ish (triangle + quick decay)
    const steps = 8;
    for (let s = 0; s < steps; s++) {
      if (R.f() < 0.18) continue;
      const tt = t0 + s * (bar / steps), iv = mood.arp[s % mood.arp.length], n = mood.root + 12 + chord[0] + iv;
      const o = ac.createOscillator(); o.type = 'triangle'; o.frequency.value = MIDI(n);
      const o2 = ac.createOscillator(); o2.type = 'sine'; o2.frequency.value = MIDI(n + 12);
      const g = ac.createGain(); env(g, tt, 0.004, 0.05 * fk, 0.02, 0.9); const lp2 = ac.createBiquadFilter(); lp2.type = 'lowpass'; lp2.frequency.value = mood.bright;
      o.connect(g); o2.connect(g); g.connect(lp2); lp2.connect(bus); o.start(tt); o2.start(tt); o.stop(tt + 1.2); o2.stop(tt + 1.2);
    }
    // optional soft pulse (kick-like thump on beats)
    if (mood.pulse > 0) for (let q = 0; q < 4; q++) { const tt = t0 + q * beat, o = ac.createOscillator(); o.type = 'sine'; o.frequency.setValueAtTime(110, tt); o.frequency.exponentialRampToValueAtTime(42, tt + 0.18); const g = ac.createGain(); env(g, tt, 0.003, 0.25 * mood.pulse * fk, 0.02, 0.22); o.connect(g); g.connect(master); o.start(tt); o.stop(tt + 0.35); }
  }
  if (mood.drums) { // our own fast hero groove: snare, hats, toms and a string tune (written for this channel)
    const nz = ac.createBuffer(1, sr, sr), nd = nz.getChannelData(0), NR = RNG('nz', 1); for (let i = 0; i < sr; i++) nd[i] = NR.f() * 2 - 1;
    const hit = (tt, type, f, peak, rel) => { const n = ac.createBufferSource(); n.buffer = nz; const q = ac.createBiquadFilter(); q.type = type; q.frequency.value = f; const g = ac.createGain(); env(g, tt, 0.002, peak * Math.max(0.05, fadeK(tt)), 0.01, rel); n.connect(q); q.connect(g); g.connect(master); n.start(tt); n.stop(tt + rel + 0.05); };
    const tom = (tt, f, peak) => { const o = ac.createOscillator(); o.frequency.setValueAtTime(f, tt); o.frequency.exponentialRampToValueAtTime(f * 0.5, tt + 0.25); const g = ac.createGain(); env(g, tt, 0.003, peak * Math.max(0.05, fadeK(tt)), 0.03, 0.3); o.connect(g); g.connect(bus); o.start(tt); o.stop(tt + 0.5); };
    for (let b = 1; b < nBars; b++) { const t0 = b * bar; if (t0 > duration) break; for (const q of [1, 3]) hit(t0 + q * beat, 'bandpass', 1900, 0.16, 0.16); for (let e = 0; e < 8; e++) hit(t0 + e * beat / 2, 'highpass', 8000, e % 2 ? 0.035 : 0.02, 0.05); if (b % 4 === 3) [190, 165, 140, 115].forEach((f, i) => tom(t0 + (3 + i / 4) * beat, f, 0.24)); }
    for (let b = 2; b < nBars; b += 4) for (const [n, at, len] of mood.tune) { const tt = b * bar + at * beat; if (tt > duration - 0.3) break; const lp = ac.createBiquadFilter(); lp.type = 'lowpass'; lp.frequency.value = 2100; const g = ac.createGain(); env(g, tt, 0.05, 0.026 * Math.max(0.05, fadeK(tt)), len * beat * 0.7, 0.25); for (const det of [-8, 7]) { const o = ac.createOscillator(); o.type = 'sawtooth'; o.frequency.value = MIDI(mood.root + 12 + n); o.detune.value = det; o.connect(g); o.start(tt); o.stop(tt + len * beat + 0.4); } g.connect(lp); lp.connect(bus); }
  }
  const buf = await ac.startRendering();
  return encodeWav(buf.getChannelData(0), buf.getChannelData(1), sr, Math.ceil(duration * sr));
}

function encodeWav(L, Rr, sr, n) {
  n = Math.min(n, L.length);
  const buf = new ArrayBuffer(44 + n * 4), v = new DataView(buf);
  const ws = (o, s) => { for (let i = 0; i < s.length; i++) v.setUint8(o + i, s.charCodeAt(i)); };
  ws(0, 'RIFF'); v.setUint32(4, 36 + n * 4, true); ws(8, 'WAVE'); ws(12, 'fmt '); v.setUint32(16, 16, true); v.setUint16(20, 1, true); v.setUint16(22, 2, true);
  v.setUint32(24, sr, true); v.setUint32(28, sr * 4, true); v.setUint16(32, 4, true); v.setUint16(34, 16, true); ws(36, 'data'); v.setUint32(40, n * 4, true);
  let o = 44; for (let i = 0; i < n; i++) { v.setInt16(o, Math.round(clamp(L[i], -1, 1) * 32767), true); v.setInt16(o + 2, Math.round(clamp(Rr[i], -1, 1) * 32767), true); o += 4; }
  // base64
  const bytes = new Uint8Array(buf); let s = ''; const CH = 0x8000;
  for (let i = 0; i < bytes.length; i += CH) s += String.fromCharCode.apply(null, bytes.subarray(i, i + CH));
  return btoa(s);
}
