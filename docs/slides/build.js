const pptxgen = require('pptxgenjs');
const { applyTheme } = require(process.env.SK + '/scripts/apply_theme.js');
const THEME = { name: 'SiC Thermal', headFontFace: 'Cambria', bodyFontFace: 'Calibri',
  colors: { dk1:'1F2A36', lt1:'FFFFFF', dk2:'4A5866', lt2:'EEF1F4', accent1:'D9541E', accent2:'B87333',
    accent3:'2E6F95', accent4:'3C8D5A', accent5:'9AA5B1', accent6:'6B4E9B', hlink:'2E6F95', folHlink:'6B4E9B' } };
const H = { ink:'1F2A36', muted:'4A5866', tint:'EEF1F4', heat:'D9541E', cu:'B87333', cold:'2E6F95', done:'3C8D5A', line:'9AA5B1' };
const pres = new pptxgen(); pres.layout = 'LAYOUT_WIDE';
pres.theme = { headFontFace: 'Cambria', bodyFontFace: 'Calibri' };
pres.title = 'SiC power module reliability study';
pres.defineSlideMaster({ title: 'TITLE_ONLY', background: { color: 'FFFFFF' },
  objects: [{ placeholder: { options: { name: 'title', type: 'title', x: 0.5, y: 0.3, w: 12.33, h: 0.65,
    fontSize: 30, bold: true, color: H.ink, fontFace: 'Cambria', valign: 'middle', align: 'left', margin: 0 }, text: '' } }] });
pres.addSection({ title: 'Overview' });
const s = pres.addSlide({ masterName: 'TITLE_ONLY', sectionTitle: 'Overview' });
s.addText('Will the die attach survive? SiC power module power cycling', { placeholder: 'title' });
const T = (txt, o) => s.addText(txt, Object.assign({ isTextBox: true, margin: 0, fontFace: 'Calibri', color: H.ink }, o));
T('A simplified Abaqus study: pulse current through one SiC die, track how hot it gets and how hard the solder joint below it is strained, then predict its fatigue life', { x: 0.5, y: 0.98, w: 12.33, h: 0.5, fontSize: 15, italic: true, color: H.muted });

// cards
const card = (x, w, title) => {
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y: 1.7, w, h: 3.95, fill: { color: H.tint }, line: { color: H.tint }, rectRadius: 0.08 });
  T(title, { x: x + 0.2, y: 1.82, w: w - 0.4, h: 0.35, fontSize: 17, bold: true, fontFace: 'Cambria' });
};
card(0.5, 4.6, 'What we model');
card(5.35, 4.1, 'How: sequentially coupled');
card(9.7, 3.13, 'Validated so far');

// ---- layer stack (widths to scale, thicknesses not)
const cx = 2.05, k = 0.09;
const layers = [ // name, widthmm, y, h, fill, label
  ['die', 5, 3.2, 0.3, H.heat, 'SiC die (heat source)'],
  ['att', 5, 3.5, 0.13, 'C9CED4', 'Die attach: SAC305'],
  ['cu1', 20, 3.63, 0.18, H.cu, null],
  ['cer', 20, 3.81, 0.2, 'F2F2F2', 'DBC: Cu / Al₂O₃ / Cu'],
  ['cu2', 20, 4.01, 0.18, H.cu, null],
  ['sol', 20, 4.19, 0.13, 'C9CED4', 'Solder: SAC305'],
  ['bp', 30, 4.32, 0.5, H.cu, 'Cu baseplate'],
];
const labY = { die: 3.25, att: 3.5, cer: 3.83, sol: 4.17, bp: 4.47 };
layers.forEach(([n, wm, y, h, fill, lab]) => {
  const w = wm * k;
  s.addShape(pres.shapes.RECTANGLE, { x: cx - w / 2, y, w, h, fill: { color: fill }, line: { color: '7A838C', width: 0.5 }, objectName: n });
  if (lab) {
    const ly = labY[n] + 0.1;
    s.addShape(pres.shapes.LINE, { x: cx + w / 2, y: y + h / 2, w: 3.45 - (cx + w / 2), h: ly - (y + h / 2), line: { color: H.line, width: 0.75 } });
    T(lab, { x: 3.5, y: labY[n], w: 1.55, h: 0.2, fontSize: 11 });
  }
});
s.addShape(pres.shapes.RECTANGLE, { x: cx - 1.45, y: 4.9, w: 2.9, h: 0.3, fill: { color: H.cold }, line: { color: H.cold } });
T('Cold plate, 25 °C', { x: cx - 1.45, y: 4.9, w: 2.9, h: 0.3, fontSize: 11, bold: true, color: 'FFFFFF', align: 'center', valign: 'middle' });
s.addShape(pres.shapes.LINE, { x: cx, y: 2.95, w: 0, h: 2.4, line: { color: H.muted, width: 1, dashType: 'dash' } });
s.addShape(pres.shapes.LINE, { x: cx - 0.12, y: 2.4, w: 0, h: 0.8, line: { color: H.heat, width: 2, endArrowType: 'triangle' } });
T('I = 100 A pulses\n2 s on / 4 s off', { x: 0.7, y: 2.45, w: 1.2, h: 0.45, fontSize: 11, color: H.heat, bold: true });
T('half-symmetry line', { x: cx + 0.08, y: 2.95, w: 1.4, h: 0.2, fontSize: 10, italic: true, color: H.muted });
T('2D plane strain, half model. Widths to scale, layer thicknesses exaggerated.', { x: 0.7, y: 5.27, w: 4.2, h: 0.3, fontSize: 10, italic: true, color: H.muted });

// ---- method steps
const step = (y, num, head, body, col) => {
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 5.55, y, w: 3.7, h: 0.82, fill: { color: 'FFFFFF' }, line: { color: 'D5DBE1', width: 0.75 }, rectRadius: 0.06 });
  s.addShape(pres.shapes.OVAL, { x: 5.68, y: y + 0.19, w: 0.42, h: 0.42, fill: { color: col }, line: { color: col } });
  T(String(num), { x: 5.68, y: y + 0.19, w: 0.42, h: 0.42, fontSize: 15, bold: true, color: 'FFFFFF', align: 'center', valign: 'middle' });
  T([{ text: head, options: { bold: true, fontSize: 14, breakLine: true } }, { text: body, options: { fontSize: 12, color: H.muted } }],
    { x: 6.25, y: y + 0.08, w: 2.92, h: 0.68, valign: 'middle' });
};
step(2.3, 1, 'Transient thermal-electrical', 'Joule heating in the die gives T(x, t)', H.heat);
s.addShape(pres.shapes.LINE, { x: 7.4, y: 3.14, w: 0, h: 0.24, line: { color: H.muted, width: 1.5, endArrowType: 'triangle' } });
T('temperature field passed on', { x: 7.5, y: 3.14, w: 1.8, h: 0.22, fontSize: 10, italic: true, color: H.muted });
step(3.4, 2, 'Thermal stress + plasticity', 'T-dependent solder, my own true stress vs plastic strain curves', H.cold);
T('Outputs', { x: 5.55, y: 4.32, w: 3.7, h: 0.25, fontSize: 13, bold: true });
const outs = [['ΔTj', 'junction temp swing'], ['Warpage', 'stack bending'], ['ΔPEEQ', 'strain per cycle'], ['Nf', 'Coffin–Manson life']];
outs.forEach(([a, b], i) => {
  const x = 5.55 + (i % 2) * 1.9, y = 4.62 + Math.floor(i / 2) * 0.5;
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w: 1.8, h: 0.42, fill: { color: 'FFFFFF' }, line: { color: 'D5DBE1', width: 0.75 }, rectRadius: 0.05 });
  T([{ text: a + '  ', options: { bold: true, fontSize: 13, color: H.heat } }, { text: b, options: { fontSize: 10, color: H.muted } }], { x: x + 0.1, y, w: 1.65, h: 0.42, valign: 'middle' });
});

// ---- validation + sweep
T('82.57 °C', { x: 9.9, y: 2.25, w: 2.8, h: 0.6, fontSize: 36, bold: true, color: H.done, fontFace: 'Cambria' });
T('W1 peak Tj at 50 W: Abaqus matches the 1D hand calc exactly (R_th\u00A0=\u00A01.151\u00A0K/W)', { x: 9.9, y: 2.85, w: 2.75, h: 0.62, fontSize: 12, color: H.muted });
T('Next: design sweep (W5)', { x: 9.9, y: 3.6, w: 2.8, h: 0.3, fontSize: 14, bold: true });
T([['Die-attach thickness'], ['SAC305 vs Ag sinter'], ['Cu vs AlSiC baseplate']].map(([t], i, a) => ({ text: t, options: { bullet: true, breakLine: i < a.length - 1 } })),
  { x: 9.9, y: 3.92, w: 2.8, h: 0.85, fontSize: 13, paraSpaceAfter: 3 });
T('Goal: one design rule that extends die-attach life', { x: 9.9, y: 4.88, w: 2.75, h: 0.55, fontSize: 12, italic: true, bold: true, color: H.heat });

// ---- workflow strip
const wk = [['W1', 'Steady thermal', 'done'], ['W2', 'Pulsed Joule heating', 'now'], ['W3', 'Stress + plasticity'], ['W4', 'Cycling + fatigue life'], ['W5', 'Design sweep (Python)'], ['W6', 'GitHub repo + report']];
const cw = 2.1, gap = -0.054;
wk.forEach(([w, t, st], i) => {
  const x = 0.5 + i * (cw + gap);
  const fill = st === 'done' ? H.done : st === 'now' ? H.heat : H.tint;
  const fc = st ? 'FFFFFF' : H.ink;
  s.addShape(i === 0 ? pres.shapes.PENTAGON : pres.shapes.CHEVRON, { x, y: 5.98, w: cw, h: 0.62, fill: { color: fill }, line: { color: 'FFFFFF', width: 1.5 } });
  T([{ text: w + (st === 'done' ? ' ✓' : st === 'now' ? ' (next)' : ''), options: { bold: true, fontSize: 12, breakLine: true } }, { text: t, options: { fontSize: 11 } }],
    { x: x + (i ? 0.33 : 0.18), y: 5.98, w: cw - 0.6, h: 0.62, color: fc, valign: 'middle' });
});
T('Each step has a check: 1D hand calc · I²R energy balance · Timoshenko bimetal warpage · mesh convergence of ΔPEEQ', { x: 0.5, y: 6.75, w: 12.33, h: 0.3, fontSize: 12, color: H.muted, italic: true });

s.addNotes('Single SiC die on a DBC substrate, soldered to a Cu baseplate on a cold plate. Pulsed current heats the die; the CTE mismatch between layers strains the die attach every cycle. Step 1 computes temperature from Joule heating, step 2 maps it into a stress analysis with temperature-dependent plasticity. Accumulated plastic strain per cycle feeds Coffin-Manson to estimate cycles to failure. W1 thermal model already matches the hand calculation.');
(async () => { await pres.writeFile({ fileName: 'sic_project_overview.pptx' }); await applyTheme('sic_project_overview.pptx', THEME); })();
