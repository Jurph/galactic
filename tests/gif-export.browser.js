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
  return { systemName: systemLabel(), greenPixels, controlsTop: controlBox.top, imageBottom: imageBox.bottom };
})();
