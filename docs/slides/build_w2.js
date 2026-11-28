const pptxgen = require('pptxgenjs');
const { applyTheme } = require(process.env.SK + '/scripts/apply_theme.js');
const THEME = { name: 'SiC Thermal', headFontFace: 'Cambria', bodyFontFace: 'Calibri',
  colors: { dk1:'1F2A36', lt1:'FFFFFF', dk2:'4A5866', lt2:'EEF1F4', accent1:'D9541E', accent2:'B87333',
    accent3:'2E6F95', accent4:'3C8D5A', accent5:'9AA5B1', accent6:'6B4E9B', hlink:'2E6F95', folHlink:'6B4E9B' } };
const H = { ink:'1F2A36', muted:'4A5866', tint:'EEF1F4', heat:'D9541E', cold:'2E6F95', done:'3C8D5A', line:'9AA5B1' };
const pres = new pptxgen(); pres.layout = 'LAYOUT_WIDE';
pres.theme = { headFontFace: 'Cambria', bodyFontFace: 'Calibri' };
pres.title = 'W2 pulsed Joule heating results';
pres.defineSlideMaster({ title: 'TITLE_ONLY', background: { color: 'FFFFFF' },
  objects: [{ placeholder: { options: { name: 'title', type: 'title', x: 0.5, y: 0.3, w: 12.33, h: 0.65,
    fontSize: 30, bold: true, color: H.ink, fontFace: 'Cambria', valign: 'middle', align: 'left', margin: 0 }, text: '' } }] });
pres.addSection({ title: 'W2 results' });
const s = pres.addSlide({ masterName: 'TITLE_ONLY', sectionTitle: 'W2 results' });
s.addText('W2: pulsed Joule heating works and gives a 40 K swing', { placeholder: 'title' });
const T = (txt, o) => s.addText(txt, Object.assign({ isTextBox: true, margin: 0, fontFace: 'Calibri', color: H.ink }, o));
const L = (x, y, w, h, o) => s.addShape(pres.shapes.LINE, Object.assign({ x, y, w, h }, o));
T('Transient thermal-electrical run in Abaqus: 5 current pulses of 100 A (2 s on / 4 s off) through the SiC die, 30 s in total', { x: 0.5, y: 0.98, w: 12.33, h: 0.5, fontSize: 15, italic: true, color: H.muted });

const card = (x, w, title) => {
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y: 1.7, w, h: 3.95, fill: { color: H.tint }, line: { color: H.tint }, rectRadius: 0.08 });
  T(title, { x: x + 0.2, y: 1.82, w: w - 0.4, h: 0.35, fontSize: 17, bold: true, fontFace: 'Cambria' });
};
card(0.5, 7.65, 'What the die sees each cycle');
card(8.5, 4.33, 'Checks passed');

// ---- schematic plot
const x0 = 1.35, sx = 0.19, tx = t => x0 + t * sx;           // 30 s -> 6.45 in
const yT = T_ => 4.95 - (T_ - 25) * 0.04;                      // 25 C -> 4.95, 65 C -> 3.35
const iHi = 2.35, iLo = 2.75;
T('Current', { x: 0.7, y: 2.45, w: 0.6, h: 0.2, fontSize: 11, bold: true, color: H.heat });
T('Tj', { x: 0.7, y: 4.05, w: 0.6, h: 0.2, fontSize: 11, bold: true, color: H.cold });
// current square wave
const ip = [];
for (let c = 0; c < 5; c++) { const t0 = c * 6; ip.push([t0, iLo], [t0, iHi], [t0 + 2, iHi], [t0 + 2, iLo], [t0 + 6, iLo]); }
const poly = (pts, col, wpt) => {
  const xs = pts.map(p => p[0]), ys = pts.map(p => p[1]);
  const X = Math.min(...xs), Y = Math.min(...ys), W = Math.max(...xs) - X, Hh = Math.max(...ys) - Y;
  s.addShape(pres.shapes.CUSTOM_GEOMETRY, { x: X, y: Y, w: W, h: Hh, line: { color: col, width: wpt }, fill: { type: 'none' },
    points: pts.map((p, i) => i ? { x: p[0] - X, y: p[1] - Y } : { x: p[0] - X, y: p[1] - Y, moveTo: true }) });
};
poly(ip.map(([t, y]) => [tx(t), y]), H.heat, 2);
T('100 A', { x: tx(2.2), y: iHi - 0.05, w: 0.6, h: 0.2, fontSize: 10, color: H.heat });
// Tj schematic: fast first-order rise and decay between the run's min and max
const tp = []; const tau = 0.45, Tmax = 65.05, Tmin = 25.0;
for (let c = 0; c < 5; c++) {
  for (let t = 0; t <= 2.0001; t += 0.1) tp.push([c * 6 + t, Tmin + (Tmax - Tmin) * (1 - Math.exp(-t / tau)) / (1 - Math.exp(-2 / tau))]);
  for (let t = 0.1; t <= 4.0001; t += 0.1) tp.push([c * 6 + 2 + t, Tmin + (Tmax - Tmin) * Math.exp(-t / tau)]);
}
poly(tp.map(([t, T_]) => [tx(t), yT(T_)]), H.cold, 2.25);
// reference lines + annotations
L(x0, yT(65.05), tx(30) + 0.15 - x0, 0, { line: { color: H.line, width: 0.75, dashType: 'dash' } });
T('65.05 °C', { x: 0.55, y: yT(65.05) - 0.1, w: 0.72, h: 0.2, fontSize: 10, bold: true, align: 'right' });
T('25.0 °C', { x: 0.55, y: yT(25) - 0.14, w: 0.72, h: 0.2, fontSize: 10, bold: true, align: 'right' });
L(tx(30) + 0.15, yT(65.05), 0, yT(25) - yT(65.05), { line: { color: H.heat, width: 1.5, beginArrowType: 'triangle', endArrowType: 'triangle' } });
T('ΔTj\n40.05 K', { x: tx(30) + 0.25, y: (yT(65.05) + yT(25)) / 2 - 0.27, w: 0.85, h: 0.55, fontSize: 14, bold: true, color: H.heat });
// time axis
L(x0, 5.0, tx(30) - x0, 0, { line: { color: H.muted, width: 1 } });
[0, 6, 12, 18, 24, 30].forEach(t => {
  L(tx(t), 5.0, 0, 0.06, { line: { color: H.muted, width: 1 } });
  T(t === 30 ? '30 s' : String(t), { x: tx(t) - 0.3, y: 5.08, w: 0.6, h: 0.2, fontSize: 10, color: H.muted, align: 'center' });
});
T('Schematic shape. Numbers are from cycle 5 of the Abaqus run: Tj = NT11 at the die-top node, min 25.0 °C, max 65.05 °C.', { x: 0.7, y: 5.33, w: 7.3, h: 0.25, fontSize: 10, italic: true, color: H.muted });

// ---- checks
const check = (y, big, small, sub) => {
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 8.7, y, w: 3.93, h: 0.95, fill: { color: 'FFFFFF' }, line: { color: 'D5DBE1', width: 0.75 }, rectRadius: 0.06 });
  T([{ text: big, options: { fontSize: 24, bold: true, color: H.done, fontFace: 'Cambria' } }, { text: '  ' + small, options: { fontSize: 12, color: H.muted } }],
    { x: 8.85, y: y + 0.08, w: 3.7, h: 0.45, valign: 'middle' });
  T(sub, { x: 8.85, y: y + 0.53, w: 3.7, h: 0.35, fontSize: 12, color: H.ink });
};
check(2.3, '5.001 mΩ', 'vs 5 mΩ set', 'Resistance from V/I (EPOT at die top)');
check(3.35, '50.01 W', 'vs 50 W expected', 'Joule heat matches I²R energy balance');
T('Peak 65 °C sits just below the 68 °C spreading estimate, and the die cools back to 25 °C every off-time, so cycles repeat cleanly.',
  { x: 8.7, y: 4.45, w: 3.93, h: 1.0, fontSize: 12, italic: true, color: H.muted });

// ---- workflow strip
const wk = [['W1', 'Steady thermal', 'done'], ['W2', 'Pulsed Joule heating', 'done'], ['W3', 'Stress + plasticity', 'now'], ['W4', 'Cycling + fatigue life'], ['W5', 'Design sweep (Python)'], ['W6', 'GitHub repo + report']];
const cw = 2.1, gap = -0.054;
wk.forEach(([w, t, st], i) => {
  const x = 0.5 + i * (cw + gap);
  const fill = st === 'done' ? H.done : st === 'now' ? H.heat : H.tint;
  const fc = st ? 'FFFFFF' : H.ink;
  s.addShape(i === 0 ? pres.shapes.PENTAGON : pres.shapes.CHEVRON, { x, y: 5.98, w: cw, h: 0.62, fill: { color: fill }, line: { color: 'FFFFFF', width: 1.5 } });
  T([{ text: w + (st === 'done' ? ' ✓' : st === 'now' ? ' (next)' : ''), options: { bold: true, fontSize: 12, breakLine: true } }, { text: t, options: { fontSize: 11 } }],
    { x: x + (i ? 0.33 : 0.18), y: 5.98, w: cw - 0.6, h: 0.62, color: fc, valign: 'middle' });
});
T('Next: map this temperature history into the stress model, check warpage against the Timoshenko bimetal solution, then add plasticity', { x: 0.5, y: 6.75, w: 12.33, h: 0.3, fontSize: 12, color: H.muted, italic: true });
s.addNotes('W2 couples heat and current. 100 A through a 5 mOhm die gives 50 W of Joule heat. Two energy checks pass: resistance from V/I is 5.001 mOhm and power is 50.01 W. In cycle 5 the junction swings from 25.0 to 65.05 C, a 40 K swing. The peak is just below the 68 C 45-degree spreading hand estimate and well below the 82.6 C 1D value, as expected. This temperature history is the load for the W3 stress analysis.');
(async () => { await pres.writeFile({ fileName: 'w2_pulsed_joule_results.pptx' }); await applyTheme('w2_pulsed_joule_results.pptx', THEME); })();
