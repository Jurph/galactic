// Shared offline GIF export for the rendering sandbox and System Browser.
'use strict';

const GIF_EXPORT_FPS = 20;
const GIF_EXPORT_SIZES = [
  { label: '320×240', h: 240, scale: 1 },
  { label: '320×240 ×2', h: 240, scale: 2 },
  { label: '640×480', h: 480, scale: 1 },
];

function gifExportPlan(body, K) {
  if (body.spin.tidal_lock === 'star') return { mode: 'orbit', seconds: 10 };
  const periodHours = body.spin.tidal_lock === 'parent'
    ? body.orbit.period_days * 24
    : Math.abs(body.spin.rotation_period_hours);
  const onScreen = K.timeScale > 0 ? periodHours / K.timeScale : Infinity;
  return { mode: 'spin', periodHours, seconds: onScreen > 20 ? 10 : Math.max(2, onScreen) };
}

function captionGifFrame(rgba, w, h, caption) {
  if (!caption) return rgba;
  const canvas = document.createElement('canvas');
  canvas.width = w; canvas.height = h;
  const ctx = canvas.getContext('2d');
  ctx.putImageData(new ImageData(new Uint8ClampedArray(rgba), w, h), 0, 0);
  const fontSize = Math.max(10, Math.round(h / 20)), pad = Math.max(6, Math.round(fontSize / 2));
  ctx.font = `${fontSize}px Consolas, "Lucida Console", monospace`;
  ctx.textBaseline = 'top'; ctx.lineJoin = 'round';
  let label = caption, limit = w - 2 * pad;
  while (label.length > 1 && ctx.measureText(label).width > limit) label = label.slice(0, -1);
  if (label !== caption) label = label.slice(0, -1) + '…';
  ctx.strokeStyle = 'rgba(0,0,0,0.9)'; ctx.lineWidth = Math.max(2, Math.round(fontSize / 5));
  ctx.strokeText(label, pad, pad);
  ctx.fillStyle = '#83f6be'; ctx.fillText(label, pad, pad);
  const pixels = ctx.getImageData(0, 0, w, h).data;
  return new Uint8Array(pixels.buffer, pixels.byteOffset, pixels.byteLength);
}

function renderGifFrame(body, plan, k, n, w, h, startHours, K, debug, caption) {
  // Frames sit at k/n of a turn, k < n, so frame n would be frame 0 again. Clouds keep their starting
  // drift and turn with the surface, which closes the loop without a cloud jump.
  const turn = k / n;
  const opts = plan.mode === 'spin'
    ? { hours: startHours + turn * plan.periodHours }
    : { hours: startHours, K: { ...K, phase: K.phase + 360 * turn } };
  renderBody(body, w, h, { bg: 1, debug, cloudHours: startHours, ...opts });
  const px = new Uint8Array(w * h * 4);
  gl.readPixels(0, 0, w, h, gl.RGBA, gl.UNSIGNED_BYTE, px);
  const rgba = new Uint8Array(w * h * 4), row = w * 4;  // WebGL rows run bottom-up
  for (let y = 0; y < h; y++) rgba.set(px.subarray((h - 1 - y) * row, (h - y) * row), y * row);
  for (let i = 3; i < rgba.length; i += 4) rgba[i] = 255;
  return captionGifFrame(rgba, w, h, caption);
}

function upscaleGifIndex(index, w, h, scale) {
  const out = new Uint8Array(w * h * scale * scale), W = w * scale;
  for (let y = 0; y < h * scale; y++) {
    for (let x = 0; x < W; x++) out[y * W + x] = index[((y / scale) | 0) * w + ((x / scale) | 0)];
  }
  return out;
}

async function encodeBodyGif({ body, sizeIndex = 0, K, debug = 0, startHours = 0, caption = '', cancelled, onProgress }) {
  const size = GIF_EXPORT_SIZES[sizeIndex], plan = gifExportPlan(body, K);
  const h = size.h, w = Math.round(h * 4 / 3), n = Math.max(2, Math.round(plan.seconds * GIF_EXPORT_FPS));
  const isCancelled = cancelled || (() => false), progress = onProgress || (() => {});
  const tick = () => new Promise(resolve => setTimeout(resolve));

  // One global palette prevents the frame-to-frame color flicker produced by per-frame quantization.
  const exact = new Map(), samples = [];
  let overflow = false;
  for (let k = 0; k < n; k++) {
    if (isCancelled()) return null;
    const rgba = renderGifFrame(body, plan, k, n, w, h, startHours, K, debug, caption);
    for (let i = 0; i < rgba.length; i += 4) {
      const key = (rgba[i] << 16) | (rgba[i + 1] << 8) | rgba[i + 2];
      if (!overflow && !exact.has(key)) { exact.set(key, exact.size); overflow = exact.size > 256; }
    }
    const stride = Math.max(1, Math.floor(n * w * h / 400000)) * 4;
    for (let i = 0; i < rgba.length; i += stride) samples.push(rgba[i], rgba[i + 1], rgba[i + 2], 255);
    progress('palette', k + 1, n);
    await tick();
  }
  const palette = overflow
    ? gifenc.quantize(new Uint8Array(samples), 256)
    : [...exact.keys()].map(key => [key >> 16, (key >> 8) & 255, key & 255]);

  const gif = gifenc.GIFEncoder(), W = w * size.scale, H = h * size.scale;
  for (let k = 0; k < n; k++) {
    if (isCancelled()) return null;
    const rgba = renderGifFrame(body, plan, k, n, w, h, startHours, K, debug, caption);
    let index = new Uint8Array(w * h);
    if (overflow) index = gifenc.applyPalette(rgba, palette);
    else {
      for (let i = 0, p = 0; i < rgba.length; i += 4, p++) {
        index[p] = exact.get((rgba[i] << 16) | (rgba[i + 1] << 8) | rgba[i + 2]);
      }
    }
    if (size.scale > 1) index = upscaleGifIndex(index, w, h, size.scale);
    gif.writeFrame(index, W, H, { palette: k === 0 ? palette : undefined, delay: 1000 / GIF_EXPORT_FPS, repeat: 0 });
    progress('encoding', k + 1, n);
    await tick();
  }
  gif.finish();
  return {
    bytes: gif.bytes(), frames: n, colors: palette.length, seconds: +(n / GIF_EXPORT_FPS).toFixed(2),
    width: W, height: H, mode: plan.mode,
  };
}

function downloadBodyGif(body, result) {
  const link = document.createElement('a');
  link.href = URL.createObjectURL(new Blob([result.bytes], { type: 'image/gif' }));
  link.download = `${bodyLabel(body).replace(/[^\p{L}\p{N}_-]+/gu, '_')}-${(body.view_seed >>> 0).toString(16).padStart(8, '0')}-${result.seconds}s-${result.width}x${result.height}.gif`;
  link.click();
  setTimeout(() => URL.revokeObjectURL(link.href), 10000);
  return link.download;
}
