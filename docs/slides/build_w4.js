const pptxgen = require('pptxgenjs');
const { applyTheme } = require(process.env.SK + '/scripts/apply_theme.js');
const THEME = { name: 'SiC Thermal', headFontFace: 'Cambria', bodyFontFace: 'Calibri',
  colors: { dk1:'1F2A36', lt1:'FFFFFF', dk2:'4A5866', lt2:'EEF1F4', accent1:'D9541E', accent2:'B87333',
    accent3:'2E6F95', accent4:'3C8D5A', accent5:'9AA5B1', accent6:'6B4E9B', hlink:'2E6F95', folHlink:'6B4E9B' } };
const H = { ink:'1F2A36', muted:'4A5866', tint:'EEF1F4', heat:'D9541E', cold:'2E6F95', done:'3C8D5A', line:'9AA5B1' };
const pres = new pptxgen(); pres.layout = 'LAYOUT_WIDE';
pres.theme = { headFontFace: 'Cambria', bodyFontFace: 'Calibri' };
pres.title = 'W4 fatigue life results';
pres.defineSlideMaster({ title: 'TITLE_ONLY', background: { color: 'FFFFFF' },
  objects: [{ placeholder: { options: { name: 'title', type: 'title', x: 0.5, y: 0.3, w: 12.33, h: 0.65,
    fontSize: 30, bold: true, color: H.ink, fontFace: 'Cambria', valign: 'middle', align: 'left', margin: 0 }, text: '' } }] });
pres.addSection({ title: 'W4 results' });
const s = pres.addSlide({ masterName: 'TITLE_ONLY', sectionTitle: 'W4 results' });
s.addText('W4: die-attach fatigue life is about 3.7×10⁵ power cycles', { placeholder: 'title' });
const T = (txt, o) => s.addText(txt, Object.assign({ isTextBox: true, margin: 0, fontFace: 'Calibri', color: H.ink }, o));
T('Syed (2004) SAC solder models on the stabilised W3 cycle 5, Tj peak 65.1 °C (ΔTj ≈ 40 K), 0.5 mm die-edge band average, 1931-node mesh', { x: 0.5, y: 0.98, w: 12.33, h: 0.5, fontSize: 15, italic: true, color: H.muted });
const card = (x, w, title) => {
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y: 1.7, w, h: 3.95, fill: { color: H.tint }, line: { color: H.tint }, rectRadius: 0.08, objectName: 'card ' + title });
  T(title, { x: x + 0.2, y: 1.82, w: w - 0.4, h: 0.35, fontSize: 17, bold: true, fontFace: 'Cambria' });
};
card(0.5, 6.95, 'Die-attach creep energy per cycle, ΔW (J/m³)');
card(7.75, 5.08, 'Predicted life');

const cyc = ['Cycle 1', 'Cycle 2', 'Cycle 3', 'Cycle 4', 'Cycle 5'];
const tr = [3947, 1979, 1622, 1492, 0], st = [0, 0, 0, 0, 1431];
s.addChart(pres.charts.BAR, [{ name: 'Settling cycles', labels: cyc, values: tr }, { name: 'Stabilised cycle (used for life)', labels: cyc, values: st }], {
  x: 0.65, y: 2.2, w: 6.65, h: 2.75, barDir: 'col', barGrouping: 'stacked', barGapWidthPct: 60,
  chartColors: ['9AA5B1', 'D9541E'], showValue: true, dataLabelPosition: 'inEnd', dataLabelFormatCode: '#,##0;;', dataLabelColor: 'FFFFFF', dataLabelFontSize: 11, dataLabelFontBold: true, dataLabelFontFace: '+mn-lt',
  showLegend: true, legendPos: 't', legendFontSize: 11, legendFontFace: '+mn-lt', legendColor: '4A5866',
  catAxisLabelColor: '4A5866', valAxisLabelColor: '4A5866', catAxisLabelFontSize: 11, valAxisLabelFontSize: 10, catAxisLabelFontFace: '+mn-lt', valAxisLabelFontFace: '+mn-lt',
  valGridLine: { color: 'D5DBE1', size: 0.5 }, catGridLine: { style: 'none' }, valAxisMaxVal: 5000, valAxisMajorUnit: 1000, valAxisLabelFormatCode: '#,##0', objectName: 'creep energy chart' });
T('Cycle 5 changes 4.2 % from cycle 4 (stable, under 5 %). Creep strain per cycle falls from 145 to 58.4 µε over the same five cycles.',
  { x: 0.7, y: 5.0, w: 6.55, h: 0.55, fontSize: 11, italic: true, color: H.muted });

const stat = (y, big, col, head, sub) => {
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 7.95, y, w: 4.68, h: 0.86, fill: { color: 'FFFFFF' }, line: { color: 'D5DBE1', width: 0.75 }, rectRadius: 0.06, objectName: 'stat ' + head });
  T(big, { x: 8.08, y, w: 1.55, h: 0.86, fontSize: 24, bold: true, color: col, fontFace: 'Cambria', valign: 'middle' });
  T([{ text: head, options: { bold: true, fontSize: 13, breakLine: true } }, { text: sub, options: { fontSize: 11, color: H.muted } }],
    { x: 9.7, y: y + 0.06, w: 2.85, h: 0.74, valign: 'middle' });
};
stat(2.28, '3.7×10⁵', H.heat, 'Energy model', 'N_f = 1 / (0.0019·ΔW), ΔW in MJ/m³');
stat(3.24, '3.7×10⁵', H.cold, 'Strain model', 'N_f = 1 / (0.0468·Δε), Δε = 5.84×10⁻⁵');
stat(4.2, '2.1%', H.done, 'Mesh converged', 'Cycle 5 ΔW change, 511 → 1931 nodes');
T('Models agree within 1 % (3.68 vs 3.66×10⁵). Order-of-magnitude estimate for comparing designs; Cu/SAC305 curves are placeholders.',
  { x: 7.95, y: 5.1, w: 4.68, h: 0.5, fontSize: 10, italic: true, color: H.muted });

// ---- workflow strip
const wk = [['W1', 'Steady thermal', 'done'], ['W2', 'Pulsed Joule heating', 'done'], ['W3', 'Stress + creep', 'done'], ['W4', 'Fatigue life + mesh', 'done'], ['W5', 'Design sweep (Python)', 'now'], ['W6', 'GitHub repo + report']];
const cw = 2.1, gap = -0.054;
wk.forEach(([w, t, st], i) => {
  const x = 0.5 + i * (cw + gap);
  const fill = st === 'done' ? H.done : st === 'now' ? H.heat : H.tint;
  const fc = st ? 'FFFFFF' : H.ink;
  s.addShape(i === 0 ? pres.shapes.PENTAGON : pres.shapes.CHEVRON, { x, y: 5.98, w: cw, h: 0.62, fill: { color: fill }, line: { color: 'FFFFFF', width: 1.5 } });
  T([{ text: w + (st === 'done' ? ' ✓' : st === 'now' ? ' (now)' : ''), options: { bold: true, fontSize: 12, breakLine: true } }, { text: t, options: { fontSize: 11 } }],
    { x: x + (i ? 0.33 : 0.18), y: 5.98, w: cw - 0.6, h: 0.62, color: fc, valign: 'middle' });
});
T('Next (W5): Python design sweep, using life to rank designs. Residual (refined mesh): warpage −92.8 µm, die-attach 15.4 MPa von Mises', { x: 0.5, y: 6.75, w: 12.33, h: 0.3, fontSize: 12, color: H.muted, italic: true });
s.addNotes('W4 converts the stabilised W3 cycle into die-attach fatigue life, using the refined mesh (mesh_refine 2.0, 1931 nodes). The creep energy density per cycle in the 0.5 mm band at the die edge drops from 3947 to 1431 J per cubic metre over five power cycles, and the last two cycles differ by 4.2 percent, so cycle 5 is treated as stabilised. Syed 2004 energy model: N_f = 1 / (0.0019 times delta W in MJ per cubic metre) gives 3.68e5 cycles. Syed strain model: N_f = 1 / (0.0468 times creep strain per cycle) with 5.84e-5 gives 3.66e5 cycles. The two models agree within 1 percent. Mesh convergence: going from 511 to 1931 nodes changes cycle 5 delta W by 2.1 percent and life by 2 to 3 percent (3.6e5 to 3.68e5 energy, 3.54e5 to 3.66e5 strain), well under the 10 percent limit. Tj peaks at 65.1 C, a swing of about 40 K. Residual warpage is minus 92.8 microns and die-attach residual von Mises 15.4 MPa. Caveat: copper and SAC305 material curves are literature placeholders, so treat the life as an order-of-magnitude figure for comparing designs in W5.');
(async () => { await pres.writeFile({ fileName: 'w4_fatigue_life_results.pptx' }); await applyTheme('w4_fatigue_life_results.pptx', THEME); })();
