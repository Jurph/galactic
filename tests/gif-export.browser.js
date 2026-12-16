// Evaluate in system-browser.html after a non-star world is selected.
(() => {
  const canvas = document.getElementById('heroCanvas'), controls = document.getElementById('gifControls');
  const button = document.getElementById('exportGif'), includeName = document.getElementById('gifSystemName');
  if (!canvas || !controls || !button || !includeName) throw Error('GIF controls are incomplete');
  const imageBox = canvas.getBoundingClientRect(), controlBox = controls.getBoundingClientRect();
  if (controlBox.top < imageBox.bottom) throw Error('GIF controls are not beneath the planet image');
  if (button.disabled || button.textContent !== 'Export GIF') throw Error('GIF export is unavailable for the selected world');
  if (includeName.checked) throw Error('System-name caption should be opt-in');

  const black = new Uint8Array(320 * 240 * 4);
  for (let i = 3; i < black.length; i += 4) black[i] = 255;
  const captioned = captionGifFrame(black, 320, 240, systemLabel());
  let greenPixels = 0;
  for (let i = 0; i < captioned.length; i += 4) {
    if (captioned[i + 1] > captioned[i] * 1.25 && captioned[i + 1] > captioned[i + 2] * 1.1) greenPixels++;
  }
  if (greenPixels < 20) throw Error('System-name caption is not rendered in terminal green');

  const click = HTMLAnchorElement.prototype.click;
  HTMLAnchorElement.prototype.click = function () {};
  let filename;
  try {
    filename = downloadBodyGif({ name: 'GX 829-3+1-55 d', display_name: 'Bodai', view_seed: 0x0d2506b0 },
      { bytes: new Uint8Array(1), seconds: 10, width: 640, height: 480 });
  } finally {
    HTMLAnchorElement.prototype.click = click;
  }
  if (filename !== 'Bodai-0d2506b0-10s-640x480.gif') throw Error(`GIF filename ignores the given name: ${filename}`);

  // An exact endpoint check alone skips the shader's left-hand limit at the wrap.
  const K = { ...DEFAULT_KNOBS, colorMode: 0, dither: 0, neb: 0, stars: 0 };
  const fixtures = [
    { view_seed: 2337508784, composition: { ice: 0 }, belt: { origin: 'impact_debris', inner_au: 1, outer_au: 2, mass_kg: 1e19 } },
    { view_seed: 2337508784, composition: { ice: 0 }, belt: { origin: 'impact_debris', inner_au: 1, outer_au: 2, mass_kg: 1e25 } },
    { view_seed: 2337508784, composition: { ice: 1 }, belt: { origin: 'impact_debris', inner_au: 1, outer_au: 2, mass_kg: 1e19 } },
  ];
  const samples = [];
  for (const body of fixtures) {
    const { view_seed } = body, plan = gifExportPlan(body, K);
    const frame = turn => renderGifFrame(body, plan, turn, 1, 320, 240, 0, K, 0, '');
    const start = frame(0), delta = 1 / 160000; // one thousandth of a default GIF frame
    const peak = other => {
      let max = 0;
      for (let i = 0; i < start.length; i += 4) {
        max = Math.max(max, Math.abs(start[i] - other[i]) + Math.abs(start[i + 1] - other[i + 1])
          + Math.abs(start[i + 2] - other[i + 2]));
      }
      return max;
    };
    if (peak(frame(1)) !== 0) throw Error(`Belt ${view_seed} does not repeat`);
    const before = peak(frame(1 - delta)), after = peak(frame(delta));
    if (Math.max(before, after) > 64) throw Error(`Belt ${view_seed} pops at wrap (${before} before, ${after} after)`);
    if (peak(frame(1 / 160)) <= 64) throw Error(`Belt ${view_seed} does not move between frames`);
    let fragments = 0, blueMinusRed = 0;
    for (let i = 0; i < start.length; i += 4) {
      if (start[i+1] > 64) fragments++;
      blueMinusRed += start[i+2] - start[i];
    }
    samples.push({ fragments, blueMinusRed });
  }
  const [sparse, dense, icy] = samples;
  if (dense.fragments <= sparse.fragments) throw Error('A denser belt does not put more visible debris in the frame');
  if (sparse.blueMinusRed >= 0 || icy.blueMinusRed <= 0) throw Error('Source composition does not tint the belt');
  return { systemName: systemLabel(), greenPixels, filename, controlsTop: controlBox.top, imageBottom: imageBox.bottom };
})();
