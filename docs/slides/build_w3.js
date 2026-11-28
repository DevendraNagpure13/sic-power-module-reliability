const pptxgen = require('pptxgenjs');
const { applyTheme } = require(process.env.SK + '/scripts/apply_theme.js');
const THEME = { name: 'SiC Thermal', headFontFace: 'Cambria', bodyFontFace: 'Calibri',
  colors: { dk1:'1F2A36', lt1:'FFFFFF', dk2:'4A5866', lt2:'EEF1F4', accent1:'D9541E', accent2:'B87333',
    accent3:'2E6F95', accent4:'3C8D5A', accent5:'9AA5B1', accent6:'6B4E9B', hlink:'2E6F95', folHlink:'6B4E9B' } };
const H = { ink:'1F2A36', muted:'4A5866', tint:'EEF1F4', heat:'D9541E', cold:'2E6F95', done:'3C8D5A', line:'9AA5B1' };
const pres = new pptxgen(); pres.layout = 'LAYOUT_WIDE';
pres.theme = { headFontFace: 'Cambria', bodyFontFace: 'Calibri' };
pres.title = 'W3 thermal stress results';
pres.defineSlideMaster({ title: 'TITLE_ONLY', background: { color: 'FFFFFF' },
  objects: [{ placeholder: { options: { name: 'title', type: 'title', x: 0.5, y: 0.3, w: 12.33, h: 0.65,
    fontSize: 30, bold: true, color: H.ink, fontFace: 'Cambria', valign: 'middle', align: 'left', margin: 0 }, text: '' } }] });
pres.addSection({ title: 'W3 results' });
const s = pres.addSlide({ masterName: 'TITLE_ONLY', sectionTitle: 'W3 results' });
s.addText('W3: creep strain in the die attach settles to a steady cycle', { placeholder: 'title' });
const T = (txt, o) => s.addText(txt, Object.assign({ isTextBox: true, margin: 0, fontFace: 'Calibri', color: H.ink }, o));
T('Driven by W2 temperatures: stress free at 217 °C reflow, cool to 25 °C, 10 min dwell, then 5 power cycles', { x: 0.5, y: 0.98, w: 12.33, h: 0.5, fontSize: 15, italic: true, color: H.muted });
const card = (x, w, title) => {
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y: 1.7, w, h: 3.95, fill: { color: H.tint }, line: { color: H.tint }, rectRadius: 0.08 });
  T(title, { x: x + 0.2, y: 1.82, w: w - 0.4, h: 0.35, fontSize: 17, bold: true, fontFace: 'Cambria' });
};
card(0.5, 6.95, 'Die-attach inelastic strain per cycle (µε)');
card(7.75, 5.08, 'Checks and results');

const cyc = ['Cycle 1', 'Cycle 2', 'Cycle 3', 'Cycle 4', 'Cycle 5'];
const pe = [65.7, 0, 0, 0, 0], cr = [156.3, 82.7, 68.5, 63.0, 60.3];
s.addChart(pres.charts.BAR, [{ name: 'Plastic (PEEQ)', labels: cyc, values: pe }, { name: 'Creep (CEEQ)', labels: cyc, values: cr }], {
  x: 0.65, y: 2.2, w: 6.65, h: 2.75, barDir: 'col', barGrouping: 'stacked', barGapWidthPct: 60,
  chartColors: ['9AA5B1', 'D9541E'], showValue: true, dataLabelPosition: 'ctr', dataLabelFormatCode: '0;;', dataLabelColor: 'FFFFFF', dataLabelFontSize: 11, dataLabelFontBold: true, dataLabelFontFace: '+mn-lt',
  showLegend: true, legendPos: 't', legendFontSize: 11, legendFontFace: '+mn-lt', legendColor: '4A5866',
  catAxisLabelColor: '4A5866', valAxisLabelColor: '4A5866', catAxisLabelFontSize: 11, valAxisLabelFontSize: 10, catAxisLabelFontFace: '+mn-lt', valAxisLabelFontFace: '+mn-lt',
  valGridLine: { color: 'D5DBE1', size: 0.5 }, catGridLine: { style: 'none' }, valAxisMaxVal: 250, valAxisMajorUnit: 50, objectName: 'strain chart' });
T('Plasticity alone shook down after cycle 1 (infinite life), so Garofalo creep was added. Creep energy ΔW per cycle: 6.18, 2.04, 1.66, 1.53, 1.46 kJ/m³. Averaged over the 0.5 mm band at the die edge.',
  { x: 0.7, y: 5.0, w: 6.55, h: 0.55, fontSize: 11, italic: true, color: H.muted });

const stat = (y, big, col, head, sub) => {
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 7.95, y, w: 4.68, h: 0.86, fill: { color: 'FFFFFF' }, line: { color: 'D5DBE1', width: 0.75 }, rectRadius: 0.06 });
  T(big, { x: 8.08, y, w: 1.45, h: 0.86, fontSize: 24, bold: true, color: col, fontFace: 'Cambria', valign: 'middle' });
  T([{ text: head, options: { bold: true, fontSize: 13, breakLine: true } }, { text: sub, options: { fontSize: 11, color: H.muted } }],
    { x: 9.6, y: y + 0.06, w: 2.95, h: 0.74, valign: 'middle' });
};
stat(2.28, '<0.1%', H.done, 'Beam-theory check passed', 'Curvature −0.38425 1/m, FE vs bimetal theory (ΔT = 100 K strip)');
stat(3.24, '−93 µm', H.cold, 'Residual warpage after reflow', 'Hot: −97 µm. Hand scaling gives about −83 µm');
stat(4.2, '15 MPa', H.heat, 'Die-attach residual stress', 'von Mises, relaxed by creep (elastic: 158 MPa)');
T('Ceramic (624 MPa) and die (345 MPa) peaks are mesh-dependent corner singularities. Cu/SAC305 plastic curves are placeholders.',
  { x: 7.95, y: 5.1, w: 4.68, h: 0.5, fontSize: 10, italic: true, color: H.muted });

// ---- workflow strip
const wk = [['W1', 'Steady thermal', 'done'], ['W2', 'Pulsed Joule heating', 'done'], ['W3', 'Stress + creep', 'done'], ['W4', 'Fatigue life + mesh', 'now'], ['W5', 'Design sweep (Python)'], ['W6', 'GitHub repo + report']];
const cw = 2.1, gap = -0.054;
wk.forEach(([w, t, st], i) => {
  const x = 0.5 + i * (cw + gap);
  const fill = st === 'done' ? H.done : st === 'now' ? H.heat : H.tint;
  const fc = st ? 'FFFFFF' : H.ink;
  s.addShape(i === 0 ? pres.shapes.PENTAGON : pres.shapes.CHEVRON, { x, y: 5.98, w: cw, h: 0.62, fill: { color: fill }, line: { color: 'FFFFFF', width: 1.5 } });
  T([{ text: w + (st === 'done' ? ' ✓' : st === 'now' ? ' (next)' : ''), options: { bold: true, fontSize: 12, breakLine: true } }, { text: t, options: { fontSize: 11 } }],
    { x: x + (i ? 0.33 : 0.18), y: 5.98, w: cw - 0.6, h: 0.62, color: fc, valign: 'middle' });
});
T('Next (W4): Syed (2004) life from the stabilised cycle 5 gives about 3.5×10⁵ cycles at ΔTj = 40 K (energy and strain models agree), then a mesh convergence check', { x: 0.5, y: 6.75, w: 12.33, h: 0.3, fontSize: 12, color: H.muted, italic: true });
s.addNotes('W3 maps the W2 temperature history into a thermal stress model. Validation: on a uniform 100 K strip the FE curvature matches bimetal beam theory to under 0.1 percent. With plasticity only, the die attach yielded in cycle 1 and then cycled elastically, which predicts infinite life and is not physical for SAC305 at over 0.6 homologous temperature. Adding Garofalo creep with Schubert constants, and starting stress free at the 217 C reflow temperature, the creep strain per cycle in the die-attach band drops from 156 to 60 microstrain and stabilises (4 percent change in the last cycle). Residual warpage is minus 93 microns, close to a hand scaling of minus 83. Die-attach residual von Mises is 15 MPa after creep relaxation. The ceramic and die peaks are singular corner stresses. Next, W4 converts the cycle 5 creep strain and energy into life with Syed models, about 3.5e5 cycles, and checks mesh convergence.');
(async () => { await pres.writeFile({ fileName: 'w3_thermal_stress_results.pptx' }); await applyTheme('w3_thermal_stress_results.pptx', THEME); })();
