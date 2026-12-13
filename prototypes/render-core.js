// Shared renderer for the galactic prototypes (planet sandbox, system view): knobs, model → uniform
// interpretation, the planet/star shader, WebGL plumbing and the flattened body list. A classic script, so
// pages opened from file:// can load it; its top-level declarations are shared with the page's own script.
// Pages provide `let knobs` (the active art direction) and an element with id="err" for shader errors.
'use strict';

// ============================================================================
// Knobs: art direction and camera placement only. Physics is in the data.
// ============================================================================
const KNOBS = [
  ['Pixel pipeline', [
    ['tileRes', 'Tile resolution', 32, 256, 8, 256, 'Internal pixels per gallery tile (shown upscaled, nearest-neighbour).'],
    ['heroRes', 'Hero height px', 60, 480, 4, 480, 'Internal vertical resolution of the large view (4:3).'],
    ['colorMode', 'Color depth', ['Truecolor', 'Posterize (levels/channel)', 'Indexed (per-body VGA palette)'], 1],
    ['levels', 'Levels / channel', 2, 64, 1, 10, '32 = PlayStation 15-bit color.'],
    ['shades', 'Indexed shades', 2, 8, 1, 8, 'Shades per palette color in indexed mode (≤64 colors total).'],
    ['dither', 'Dither', ['None', 'Bayer 4×4', 'Bayer 8×8'], 2],
    ['ditherAmt', 'Dither strength', 0, 2, 0.05, 1],
  ]],
  ['Camera & exposure', [
    ['phase', 'Viewer phase angle', 0, 175, 1, 32, 'Camera position around the body, degrees from the star direction, in the ecliptic.'],
    ['viewEl', 'Viewer elevation', -60, 60, 1, 5, 'Camera height above the ecliptic. 0 = the star sits on the screen horizon.'],
    ['timeScale', 'Time (hours / s)', 0, 48, 0.5, 2, 'Simulation hours per real second. Every body turns at its own physical rate.'],
    ['animate', 'Animate', ['Hero only', 'Everything', 'Nothing'], 1],
    ['sizeByRadius', 'Size by radius', 0, 1, 0.05, 0.1, '0 = every body fills its tile; 1 = log-scaled by physical radius.'],
    ['exposure', 'Exposure compression', 0, 0.5, 0.01, 0, 'Brightness ∝ insolation^γ. 0 = all equally exposed; 0.5 = Neptune visibly dim.'],
    ['ambient', 'Ambient floor', 0, 0.3, 0.005, 0.02, 'Art lift added to the physical planetshine.'],
    ['planetshine', 'Planetshine gain', 0, 50, 1, 0, 'Multiplies the model’s planetshine ratio (moons lit by their parent).'],
    ['terminator', 'Terminator ×', 0, 4, 0.05, 1.55, 'Multiplies the model’s terminator width (stellar disc + atmospheric twilight).'],
  ]],
  ['Terrain noise', [
    ['freq', 'Base frequency', 0.3, 8, 0.05, 1.8],
    ['oct', 'Octaves', 1, 10, 1, 10],
    ['lac', 'Lacunarity', 1.5, 3, 0.05, 1.95],
    ['gain', 'Gain', 0.2, 0.8, 0.01, 0.59],
    ['warp', 'Domain warp', 0, 2, 0.05, 0],
    ['ridge', 'Ridged', 0, 1, 0.05, 0.3],
    ['elevSigma', 'Elevation σ', 0.03, 0.3, 0.005, 0.125, 'Noise spread; turns the model’s basin_fraction into a sea level. Calibrate with "Measure σ".'],
    ['craterFreq', 'Crater scale', 1, 12, 0.25, 3.25],
  ]],
  ['Layering', [
    ['shell', 'Shell spacing', 0, 0.05, 0.001, 0, '0 = single heightfield. >0 = basins, land, vegetation and snow on concentric spheres.'],
    ['ink', 'Edge ink', 0, 1, 0.05, 0.2, 'Darkens coastlines and snowlines.'],
  ]],
  ['Surface expression', [
    ['relief', 'Relief ×', 0, 2, 0.05, 0.5, 'Multiplies the model’s relief_scale (gravity-driven).'],
    ['craterK', 'Craters ×', 0, 3, 0.05, 1, 'Multiplies the model’s crater_density.'],
    ['basinDepth', 'Basin depth', 0, 0.4, 0.01, 0.14, 'Relief of the model’s impact basins (floor, rim, ring scarps). 0 hides their relief; fills still show.'],
    ['lineaeK', 'Ice lineae ×', 0, 2, 0.05, 0.6, 'Crack networks, scaled by the water-ice surface fraction.'],
    ['rust', 'Rust pigment', 0.5, 4, 0.05, 4, 'Oxidised iron tints far beyond its area fraction.'],
    ['vegK', 'Vegetation strength', 0, 1, 0.05, 1, 'Only on bodies the model gives a biosphere.'],
    ['albedoK', 'Albedo influence', 0, 1, 0.05, 0.6, 'Pulls surface brightness toward the body’s Bond albedo.'],
    ['highland', 'Highland contrast', 0, 0.8, 0.02, 0.25],
    ['lapse', 'Altitude cooling', 0, 2, 0.05, 0.5, 'Extra snow on high ground (bodies with air only).'],
    ['lavaGlow', 'Lava glow', 0, 3, 0.05, 1.2],
  ]],
  ['Clouds & atmosphere', [
    ['cloudK', 'Cloud amount ×', 0, 2, 0.05, 1, 'Multiplies partial cloud coverage from the model (overcast stays overcast).'],
    ['cloudFreq', 'Cloud scale', 0.5, 10, 0.1, 2.4],
    ['cloudWarp', 'Cloud swirl', 0, 2, 0.05, 0.7],
    ['cloudSoft', 'Cloud softness', 0, 0.5, 0.01, 0.12],
    ['cloudShell', 'Cloud altitude', 0, 0.06, 0.002, 0],
    ['atmoK', 'Atmosphere rim', 0, 3, 0.05, 3, 'Strength from log(pressure).'],
    ['atmoExag', 'Rim thickness ×', 0, 40, 0.5, 10, 'Exaggerates the model’s atmosphere height / radius.'],
  ]],
  ['Gas giants', [
    ['bands', 'Bands', 2, 30, 0.5, 10, 'Scaled by rotation rate and radius.'],
    ['bandWarp', 'Band wobble', 0, 2, 0.05, 0.35],
    ['bandStretch', 'Band stretch', 1, 8, 0.1, 3],
    ['turb', 'Turbulence', 0, 2, 0.05, 0.6],
    ['bandContrast', 'Band contrast', 0, 1.5, 0.05, 0.8, 'Reduced for colder giants (blander, like Uranus).'],
    ['methaneK', 'Methane blue ×', 0, 2, 0.05, 1, 'Multiplies the model’s methane_absorption.'],
    ['hazeK', 'Chromophore ×', 0, 2, 0.05, 1, 'Multiplies the model’s chromophore_haze.'],
    ['gasEmitK', 'Thermal glow ×', 0, 3, 0.05, 1, 'Multiplies the model’s thermal_glow.'],
  ]],
  ['Stars', [
    ['limb', 'Limb darkening', 0, 1, 0.02, 0],
    ['gran', 'Granulation', 0, 1, 0.02, 0.25],
    ['granFreq', 'Granule scale', 2, 30, 0.5, 10],
    ['glow', 'Corona', 0, 2, 0.05, 0.5],
  ]],
  ['Rings', [
    ['ringOpacity', 'Ring opacity ×', 0, 2, 0.05, 0.6, 'Multiplies the model’s optical depth.'],
    ['ringGain', 'Faint ring lift', 0, 300, 1, 40, 'Art lift for dusty rings (τ ≪ 0.1) so Jupiter/Neptune-style rings read at all.'],
    ['ringBands', 'Ringlets & gaps', 0, 1, 0.02, 1, 'Radial structure contrast.'],
  ]],
  ['Background (hero)', [
    ['neb', 'Nebula ×', 0, 3, 0.05, 1.5, 'Multiplies the system’s nebula strength (gas density and spiral-arm proximity).'],
    ['stars', 'Starfield ×', 0, 3, 0.05, 0.18, 'Multiplies the system’s starfield density (local star density).'],
  ]],
  ['Material palette', [
    ['mIce', 'Water ice', '#dfe8ee'], ['mTholin', 'Tholins', '#9a5a2c'],
    ['mDeep', 'Ocean deep', '#0d2448'], ['mShallow', 'Ocean shallow', '#24609a'],
    ['mVeg', 'Vegetation', '#3f6b2e'], ['mSand', 'Desert sand', '#c8ac74'], ['mSnow', 'Snow', '#f2f5f7'],
    ['mCo2', 'CO2 frost', '#f4f0ee'], ['mLava', 'Lava', '#ff5a10'],
    ['cWater', 'Cloud: water', '#f0f0ec'], ['cSulfuric', 'Cloud: sulfuric acid', '#e8d8a0'], ['cHaze', 'Cloud: organic haze', '#c08038'],
    ['cDust', 'Cloud: dust', '#c08a5a'], ['cSteam', 'Cloud: steam', '#f6f8fa'], ['cSO2', 'Cloud: SO2', '#d8c860'],
    ['mRayleigh', 'Rayleigh sky', '#5a8fe0'],
    ['gClassI', 'Giant I (ammonia)', '#d2b48a'], ['gClassII', 'Giant II (water)', '#e6eaee'], ['gClassIII', 'Giant III (clear)', '#4a6ab0'],
    ['gClassIV', 'Giant IV (alkali)', '#4a3a40'], ['gClassV', 'Giant V (silicate)', '#a09890'], ['gMethane', 'Giant methane', '#6ac8e0'],
    ['gChromo', 'Giant chromophore', '#b0602a'], ['nebA', 'Nebula: HII emission', '#5a1030'], ['nebB', 'Nebula: reflection', '#10204a'],
    ['rIce', 'Ring: ice', '#d8cbb0'], ['rRock', 'Ring: rock', '#8a7f74'], ['rDust', 'Ring: dust', '#6a5a50'],
  ]],
];

const DEFAULT_KNOBS = {};
for (const [, items] of KNOBS) for (const k of items) DEFAULT_KNOBS[k[0]] = k.length === 3 ? k[2] : Array.isArray(k[2]) ? k[3] : k[5];

const DEBRIS_LOOP_HOURS = 16;  // visual loop, not the belt's orbital period
const DEBRIS_MATERIALS = [
  [0.68, 0.57, 0.44], // silicate
  [0.54, 0.57, 0.59], // metal
  [0.85, 0.93, 1.0],  // ice
  [0.28, 0.22, 0.19], // carbon-rich material
  [0.87, 0.72, 0.31], // sulfur
];

// ============================================================================
// Math helpers
// ============================================================================
const clamp = (x, a, b) => Math.min(b, Math.max(a, x));
const hex = h => [1, 3, 5].map(i => parseInt(h.slice(i, i + 2), 16) / 255);
const toHex = c => '#' + c.map(v => Math.round(clamp(v, 0, 1) * 255).toString(16).padStart(2, '0')).join('');
const mix = (a, b, t) => a.map((v, i) => v + (b[i] - v) * t);
const mul = (a, s) => a.map(v => v * s);
const lum = c => 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2];
const rad = d => d * Math.PI / 180;
const dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
const cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
const norm = a => { const l = Math.hypot(a[0], a[1], a[2]) || 1; return [a[0] / l, a[1] / l, a[2] / l]; };
const sub = (a, b) => [a[0] - b[0], a[1] - b[1], a[2] - b[2]];
function rotateAbout(v, k, angle) { // Rodrigues
  const c = Math.cos(angle), s = Math.sin(angle), kv = cross(k, v), kd = dot(k, v);
  return [0, 1, 2].map(i => v[i] * c + kv[i] * s + k[i] * kd * (1 - c));
}
function blackbody(T) { // only for the hot-giant thermal glow color; stars carry their own chromaticity
  const t = T / 100; let r, g, b;
  if (t <= 66) { r = 255; g = 99.4708025861 * Math.log(t) - 161.1195681661; b = t <= 19 ? 0 : 138.5177312231 * Math.log(t - 10) - 305.0447927307; }
  else { r = 329.698727446 * Math.pow(t - 60, -0.1332047592); g = 288.1221695283 * Math.pow(t - 60, -0.0755148492); b = 255; }
  const c = [r, g, b].map(v => clamp(v, 0, 255) / 255); const m = Math.max(...c);
  return c.map(v => v / m);
}
function erfinv(x) { const a = 0.147, ln = Math.log(1 - x * x), t = 2 / (Math.PI * a) + ln / 2; return Math.sign(x) * Math.sqrt(Math.sqrt(t * t - ln / a) - t); }
const probit = p => Math.SQRT2 * erfinv(2 * clamp(p, 0.001, 0.999) - 1);

// ============================================================================
// Geometry: camera, star direction and body orientation, all in the ecliptic frame
// (x, y in the body's orbital plane, z = ecliptic north). The light IS the host star.
// ============================================================================
// cloudHours sets the clouds' drift against the surface; holding it fixed makes them turn with the
// surface (the GIF export does this so the loop closes).
function viewGeometry(b, K, hours, cloudHours = hours) {
  const s = [Math.cos(rad(b.helioLon) + Math.PI), Math.sin(rad(b.helioLon) + Math.PI), 0]; // body → star
  let c = rotateAbout(s, [0, 0, 1], rad(K.phase));                                          // body → camera
  c = norm([c[0] * Math.cos(rad(K.viewEl)), c[1] * Math.cos(rad(K.viewEl)), Math.sin(rad(K.viewEl))]);
  const spin = b.spin, tilt = rad(spin.axial_tilt_deg), poleLon = rad(spin.pole_longitude_deg);
  const pole = [Math.sin(tilt) * Math.cos(poleLon), Math.sin(tilt) * Math.sin(poleLon), Math.cos(tilt)];
  // Camera choice: with rings, look at their sunlit face (mirror the camera across the ring plane).
  if (b.rings && Math.sign(dot(c, pole)) !== Math.sign(dot(s, pole))) c = sub(c, mul(pole, 2 * dot(c, pole)));
  const up = norm(sub([0, 0, 1], mul(c, c[2])));
  const right = cross(up, c);
  const toView = v => [dot(v, right), dot(v, up), dot(v, c)];

  let meridian; // the body-fixed prime meridian, before projecting onto the equator plane
  if (spin.tidal_lock === 'star') meridian = s;                       // same face to the star, always
  else if (spin.tidal_lock === 'parent') {                            // same face to the parent planet
    const around = rad(b.orbit.longitude_at_epoch_deg) + 2 * Math.PI * hours / (b.orbit.period_days * 24);
    meridian = [Math.cos(around + Math.PI), Math.sin(around + Math.PI), 0];
  } else if (spin.spin_orbit_ratio) {
    // Use the chart's unwrapped mean anomaly so half-integer resonances alternate faces at periapsis.
    const peri = rad(b.orbit.longitude_of_periapsis_deg);
    const mean = b.meanAnomaly ?? (rad(b.orbit.longitude_at_epoch_deg) - peri
                                  + 2 * Math.PI * hours / (b.orbit.period_days * 24));
    const angle = peri + Math.PI + spin.spin_orbit_ratio * mean;
    meridian = [Math.cos(angle), Math.sin(angle), 0];
  } else {
    const ref = Math.abs(pole[0]) < 0.9 ? [1, 0, 0] : [0, 1, 0];
    meridian = rotateAbout(ref, pole, rad(b.view_seed % 360) + 2 * Math.PI * hours / spin.rotation_period_hours);
  }
  const basis = m => {
    const x = norm(sub(m, mul(pole, dot(m, pole))));
    const xs = toView(x), ys = toView(pole), zs = toView(cross(x, pole));
    return new Float32Array([xs[0], ys[0], zs[0], xs[1], ys[1], zs[1], xs[2], ys[2], zs[2]]); // GLSL: d = R·v
  };
  return { L: toView(s), rot: basis(meridian), cloudRot: basis(rotateAbout(meridian, pole, 0.7 + 0.05 * 2 * Math.PI * cloudHours / Math.max(spin.rotation_period_hours, 1))) };
}

// ============================================================================
// Interpretation: model values → render parameters. No physics is computed here.
// ============================================================================
const CONSTANTS = (window.GALAXY && window.GALAXY.constants) || { water_freeze_k: 273.15, rock_solidus_k: 1150 };
const MATERIAL_COLOR = { tholins: 'mTholin' };  // materials without a measured spectrum
// Cloud type → [palette key, texture contrast, latitudinal stretch]. Overcast decks are smooth and banded.
const CLOUD_LOOK = { water: ['cWater', 1, 1], sulfuric_acid: ['cSulfuric', 0.25, 4], organic_haze: ['cHaze', 0.15, 3], dust: ['cDust', 1, 1], steam: ['cSteam', 0.4, 2], sulfur_dioxide: ['cSO2', 1, 1] };
const RIM_COLOR = { N2_O2: 'mRayleigh', N2: 'mRayleigh', O2: 'mRayleigh', CO2_THIN: 'cDust', CO2_THICK: 'cSulfuric', N2_CH4: 'cHaze', H2O: 'cSteam', SO2: 'cSO2' };
const GIANT_COLOR = { I: 'gClassI', II: 'gClassII', III: 'gClassIII', IV: 'gClassIV', V: 'gClassV' };
const GIANT_DEFAULTS = { gClassI: '#d2b48a', gClassII: '#e6eaee', gClassIII: '#4a6ab0', gClassIV: '#4a3a40', gClassV: '#a09890', gMethane: '#6ac8e0', gChromo: '#b0602a' };
const PROFILE_SLOTS = 40; // packed into vec4[10]

function giantArtTint(model, knobColor, defaultColor) {
  const ref = hex(defaultColor), k = knobColor || defaultColor;
  return model.map((v, i) => clamp(v * clamp(hex(k)[i] / Math.max(ref[i], 0.04), 0.5, 1.8), 0, 1));
}

function packProfile(values) {
  const out = new Float32Array(PROFILE_SLOTS); out.set(values.slice(0, PROFILE_SLOTS)); return out;
}

function interpretDebris(body, hours) {
  const { belt, composition = {} } = body;
  const { iron = 0, ice = 0, carbon = 0, sulfur = 0 } = composition;
  // Outer-belt planetesimals get an icy bias in the illustration; impact debris uses its source
  // planet's composition as-is. Surface water and atmospheric constituents aren't bulk solids.
  const icy = belt.origin === 'outer' ? 0.5 + 0.5 * ice : ice;
  const fractions = [Math.max(0, 1 - iron - icy - carbon - sulfur), iron, icy, carbon, sulfur];
  const total = fractions.reduce((sum, f) => sum + f, 0);
  const tint = [0, 0, 0];
  for (let i = 0; i < fractions.length; i++) {
    const weight = fractions[i] / total, material = DEBRIS_MATERIALS[i];
    for (let c = 0; c < 3; c++) tint[c] += weight * material[c];
  }
  // Mass per face-on annulus area is a crowding proxy, not a measurement of optical depth.
  // Map 10^19–10^23 kg/au² logarithmically to the 3–13 visual layers.
  const area = Math.PI * (belt.outer_au - belt.inner_au) * (belt.outer_au + belt.inner_au);
  const density = area > 0 ? belt.mass_kg / area : 0;
  const layers = 3 + Math.round(10 * clamp((Math.log10(density) - 19) / 4, 0, 1));
  return {
    U: { uKind: 3, uScale: 1, uSeed: body.view_seed >>> 0, cDebris: tint,
         uDebrisLayers: layers, uDebrisTurn: (hours / DEBRIS_LOOP_HOURS) % 1 },
    palette: [tint],
  };
}

function interpret(b, K, hours, cloudHours = hours) {
  const C = {}; for (const k in K) if (typeof K[k] === 'string' && K[k][0] === '#') C[k] = hex(K[k]);
  const U = { uSeed: b.view_seed >>> 0 };
  const rel = clamp((Math.log10(b.radius_km) - 3) / (Math.log10(150000) - 3), 0, 1);

  if (b.kind === 'star') {
    U.uKind = 0; U.uScale = 0.62;
    U.uRot = new Float32Array([1, 0, 0, 0, 1, 0, 0, 0, 1]);
    U.uStarCol = b.chromaticity_rgb;
    U.uLimb = K.limb; U.uGran = K.gran; U.uGranFreq = K.granFreq;
    U.uGlow = K.glow * clamp(0.5 + 0.15 * Math.log10(b.luminosity_solar || 1), 0.2, 1.6);
    return { U, palette: [U.uStarCol, [1, 1, 1]] };
  }

  const geo = viewGeometry(b, K, hours, cloudHours);
  const ill = b.illumination;
  U.uRot = geo.rot; U.uCloudRot = geo.cloudRot; U.uL = geo.L;
  U.uScale = 0.86 * (1 - K.sizeByRadius) + (0.22 + 0.64 * rel) * K.sizeByRadius;
  U.uLightCol = b.starObj.chromaticity_rgb;
  U.uExposure = clamp(Math.pow(ill.insolation_earth, K.exposure), 0.15, 3);
  U.uAmb = K.ambient + ill.planetshine_ratio * K.planetshine;
  U.uWrap = K.terminator * Math.sin(rad(Math.min(ill.terminator_width_deg, 60)));

  if (b.giant) {
    const g = b.giant, teq = b.equilibrium_temperature_k;
    U.uKind = 1;
    const classKey = GIANT_COLOR[g.sudarsky_class] || 'gClassIII';
    const cloudTint = giantArtTint(g.cloud_tint_rgb, C[classKey] ? K[classKey] : null, GIANT_DEFAULTS[classKey]);
    const methaneTint = giantArtTint(g.cloud_tint_rgb, K.gMethane, GIANT_DEFAULTS.gMethane);
    const chromoTint = giantArtTint([0.66, 0.27, 0.1], K.gChromo, GIANT_DEFAULTS.gChromo);
    let base = mix(cloudTint, methaneTint, clamp(g.methane_absorption * K.methaneK, 0, 1));
    const chroma = clamp(g.chromophore_haze * K.hazeK * (1 - 0.5 * g.methane_absorption), 0, 1);
    const contrast = clamp(g.band_contrast * K.bandContrast / 0.8, 0, 1.5);
    const ramp = [mul(base, 1.08), mix(base, chromoTint, 0.5 * chroma), mix(base, [1, 1, 1], 0.18), mix(base, chromoTint, chroma)];
    [U.cB0, U.cB1, U.cB2, U.cB3] = ramp.map(c => mix(base, c, contrast));
    U.cChromo = mix(mul(base, 0.65), chromoTint, 1 - 0.95 * g.methane_absorption);
    U.uBands = g.band_count * K.bands / 10;
    U.uBandWarp = g.band_waviness * K.bandWarp / 0.35; U.uBandStretch = K.bandStretch / 3; U.uTurb = K.turb;
    U.uBeltLat = rad(g.belt_latitude_deg); U.uBeltWidth = rad(g.belt_width_deg); U.uBeltStrength = g.belt_strength;
    const vortices = g.vortices;
    U.uVortexN = vortices.length;
    U.uVortexGeo = new Float32Array(16); U.uVortexFx = new Float32Array(16);
    vortices.forEach((v, i) => {
      U.uVortexGeo.set([rad(v.latitude_deg), rad(v.longitude_deg), rad(v.radius_deg), v.aspect_ratio], i * 4);
      U.uVortexFx.set([v.strength, v.chromophore, 0, 0], i * 4);
    });
    U.uGasEmit = K.gasEmitK * g.thermal_glow; U.cGasEmit = blackbody(teq * 1.6);
    U.cAtmo = mix(base, C.mRayleigh, 0.4); U.uAtmo = 0.5 * K.atmoK; U.uAtmoThick = 0.035;
    applyRings(U, b, K, C);
    return { U, palette: [...ramp, U.cGasEmit, U.cAtmo, U.cRing || [0, 0, 0]] };
  }

  // Solid bodies
  const cl = b.climate, s = b.surface, atm = b.atmosphere, sky = b.sky;
  U.uKind = 2;
  U.uProfile = packProfile(cl.profile_k); U.uProfileCold = packProfile(cl.profile_coldest_k);
  U.uProfileN = cl.profile_k.length; U.uProfileSpan = cl.profile_axis === 'latitude' ? 90 : 180;
  U.uProfileAxis = cl.profile_axis === 'latitude' ? 0 : 1;
  U.uFreeze = CONSTANTS.water_freeze_k; U.uLavaK = CONSTANTS.rock_solidus_k; U.uLavaGlow = K.lavaGlow;
  U.uIceLine = cl.ice_cover_fraction > 0 && cl.ice_line_k != null ? cl.ice_line_k : 0;
  U.uBoil = cl.water_boiling_point_k || 0; U.uLiquid = cl.ocean_fraction > 0 ? 1 : 0;
  U.uHasWater = b.composition.water_coverage > 0.01 ? 1 : 0;
  U.uIceCover = cl.ice_cover_fraction;
  U.uCo2Frost = cl.co2_frost_point_k || 0;
  // Seasonal CO2 frost lies in the winter hemisphere: +0.5 at northern summer solstice, -0.5 at southern.
  const obliquity = Math.min(b.spin.axial_tilt_deg, 180 - b.spin.axial_tilt_deg);
  U.uSeason = cl.profile_axis === 'latitude' ? 0.5 * clamp(b.illumination.subsolar_latitude_deg / Math.max(obliquity, 1), -1, 1) : 0;
  U.uLapse = atm.kind !== 'NONE' && atm.surface_pressure_bar > 0.05 ? K.lapse : 0;
  U.uSea = 0.5 + K.elevSigma * probit(s.basin_fraction);

  let land = [0, 0, 0];
  let weight = 0;
  for (const [material, fraction] of Object.entries(s.materials)) {
    // Measured spectra give most materials their colour (surface.colours); the palette covers the rest.
    const colour = s.colours[material] || C[MATERIAL_COLOR[material]];
    const w = fraction * (material === 'fe_oxidized' ? K.rust : 1);
    land = land.map((v, i) => v + colour[i] * w); weight += w;
  }
  land = mul(land, 1 / weight);
  const target = Math.pow(clamp(b.albedo, 0.02, 0.98), 0.6);
  land = mul(land, 1 + (target / Math.max(lum(land), 0.02) - 1) * K.albedoK);
  U.cHigh = mix(land, [1, 1, 1], K.highland * 0.5).map(v => clamp(v, 0, 1));
  U.cLow = mul(land, 1 - K.highland * 0.5).map(v => clamp(v, 0, 1));
  U.cBasin = mul(U.cLow, 0.72);
  U.cMare = mix(mul(U.cLow, 0.6), [0.12, 0.12, 0.13], 0.35);  // solidified magma: basalt plains
  U.cDeep = C.mDeep; U.cShallow = C.mShallow; U.cIce = C.mIce; U.cSnow = C.mSnow; U.cCo2 = C.mCo2; U.cLava = C.mLava;
  U.cVeg = C.mVeg; U.cDesert = C.mSand;
  U.uVeg = s.biosphere ? K.vegK : 0;
  U.uRelief = K.relief * s.relief_scale;
  U.uCrater = K.craterK * s.crater_density; U.uCraterFreq = K.craterFreq;
  applyBasins(U, b, K);
  U.uLineae = K.lineaeK * (s.materials.water_ice || 0);
  U.uSpec = 0.35; U.uShine = 28;

  const look = CLOUD_LOOK[sky.cloud_type];
  if (look) {
    U.uCloudCov = sky.cloud_coverage >= 1 ? 1 : clamp(sky.cloud_coverage * K.cloudK, 0, 0.98);
    U.cCloud = C[look[0]]; U.uCloudAlpha = sky.cloud_coverage >= 1 ? 1 : 0.85;
    U.uCloudContrast = look[1]; U.uCloudStretch = look[2];
  }
  U.cAtmo = RIM_COLOR[atm.kind] ? C[RIM_COLOR[atm.kind]] : [0, 0, 0];
  U.uAtmo = atm.kind !== 'NONE' ? K.atmoK * clamp(0.35 + 0.25 * Math.log10(atm.surface_pressure_bar + 1e-3), 0.05, 1) : 0;
  U.uAtmoThick = clamp(atm.height_km / b.radius_km * K.atmoExag, 0.01, 0.12);
  applyRings(U, b, K, C);
  return { U, palette: [U.cHigh, U.cLow, U.cBasin, U.cMare, U.cDeep, U.cShallow, U.cSnow, U.cVeg, U.cDesert, U.cLava, U.cCloud || [1, 1, 1], U.cAtmo, U.cRing || [0, 0, 0]] };
}

// Impact basins from the model, biggest first: centre (planet frame, y = pole) and angular radius;
// info = (fill code, ring count, relaxed, unused).
const BASIN_FILL = { none: 0, water: 1, ice: 2, magma: 3, lava: 4 };
function applyBasins(U, b, K) {
  const basins = (b.surface.basins || []).slice(0, 8);
  U.uBasin = new Float32Array(32); U.uBasinInfo = new Float32Array(32); U.uBasinN = basins.length;
  U.uBasinDepth = K.basinDepth;
  basins.forEach((basin, i) => {
    const lat = basin.latitude_deg * Math.PI / 180, lon = basin.longitude_deg * Math.PI / 180;
    U.uBasin.set([Math.cos(lat) * Math.cos(lon), Math.sin(lat), Math.cos(lat) * Math.sin(lon),
                  basin.diameter_km / 2 / b.radius_km], i * 4);
    // Freshness: rays and dark basalt read for ~1 Gyr before regolith gardening and dust mute them.
    U.uBasinInfo.set([BASIN_FILL[basin.fill], basin.rings, basin.relaxed ? 1 : 0, Math.exp(-basin.age_myr / 1000)], i * 4);
  });
}
// Rings from the model: equatorial, so their plane is the planet's equator (shader works in planet frame).
const RING_COLOR = { ice: 'rIce', rock: 'rRock', dust: 'rDust' };
function applyRings(U, b, K, C) {
  if (!b.rings) return;
  const r = b.rings;
  U.uRingIn = r.inner_radius_planet_radii; U.uRingOut = r.outer_radius_planet_radii;
  U.uRingTau = r.optical_depth * K.ringOpacity; U.uRingAlbedo = r.albedo;
  U.uRingGain = K.ringGain; U.uRingBands = K.ringBands; U.cRing = C[RING_COLOR[r.composition]];
  const gaps = (r.gaps || []).slice(0, 4);
  U.uRingGaps = new Float32Array(12); gaps.forEach((g, i) => U.uRingGaps.set(g, i * 3)); U.uRingGapN = gaps.length;
  U.uScale = Math.min(U.uScale, 0.95 / r.outer_radius_planet_radii); // keep the whole ring system in frame
}

// ============================================================================
// Shader
// ============================================================================
const VERT = `#version 300 es
void main(){ vec2 p = vec2((gl_VertexID << 1) & 2, gl_VertexID & 2); gl_Position = vec4(p * 2.0 - 1.0, 0.0, 1.0); }`;

const FRAG = `#version 300 es
precision highp float;
precision highp int;
out vec4 outColor;

uniform vec2 uRes; uniform uint uSeed; uniform int uKind; uniform int uDebug; uniform int uBg;
uniform float uDebrisTurn; uniform vec3 cDebris; uniform int uDebrisLayers;
uniform mat3 uRot; uniform mat3 uCloudRot; uniform float uScale;
uniform vec3 uL; uniform vec3 uLightCol; uniform float uAmb, uWrap, uExposure;
uniform float uFreq, uLac, uGain, uWarp, uRidge; uniform int uOct;
uniform vec3 uStarCol; uniform float uLimb, uGran, uGranFreq, uGlow;
uniform vec3 cB0, cB1, cB2, cB3, cGasEmit, cChromo; uniform float uBands, uBandWarp, uBandStretch, uTurb, uGasEmit;
uniform float uBeltLat, uBeltWidth, uBeltStrength; uniform int uVortexN;
uniform vec4 uVortexGeo[4], uVortexFx[4];
uniform vec4 uProfile[10], uProfileCold[10]; uniform int uProfileN, uProfileAxis; uniform float uProfileSpan;
uniform float uSea, uLapse, uFreeze, uIceLine, uBoil, uLiquid, uHasWater, uCo2Frost, uSeason, uIceCover, uLavaK, uLavaGlow;
uniform vec3 cHigh, cLow, cBasin, cDeep, cShallow, cIce, cSnow, cCo2, cVeg, cDesert, cLava, cMare;
uniform vec4 uBasin[8], uBasinInfo[8]; uniform int uBasinN; uniform float uBasinDepth;
uniform float uVeg, uRelief, uCrater, uCraterFreq, uLineae, uShell, uInk, uSpec, uShine;
uniform float uCloudCov, uCloudAlpha, uCloudFreq, uCloudWarp, uCloudSoft, uCloudContrast, uCloudStretch, uCloudShell;
uniform vec3 cCloud, cAtmo; uniform float uAtmo, uAtmoThick;
uniform float uRingIn, uRingOut, uRingTau, uRingAlbedo, uRingGain, uRingBands; uniform vec3 cRing;
uniform vec3 uRingGaps[4]; uniform int uRingGapN;  // model gaps: (radius, width, depth) in planet radii
uniform vec3 cNebA, cNebB; uniform float uNeb, uStars;
uniform int uColorMode, uDither, uPalN; uniform float uLevels, uDitherAmt, uPalStep; uniform vec3 uPal[64];
// 1 = sprite: no sky behind the body, and everything off the disc (corona, ring, atmosphere glow) becomes
// translucent so it composites over a map.
uniform int uAlpha;
// Always 0. Added to loop bounds so the compiler can't see a constant trip count: ANGLE→Direct3D's
// shader compiler otherwise unrolls and inlines every loop, and the cold compile took ~110 s.
uniform int uZero;

// ---- integer hash + Perlin gradient noise (deterministic per seed) ----
uvec3 pcg3d(uvec3 v){
  v = v * 1664525u + 1013904223u;
  v.x += v.y * v.z; v.y += v.z * v.x; v.z += v.x * v.y;
  v ^= v >> 16u;
  v.x += v.y * v.z; v.y += v.z * v.x; v.z += v.x * v.y;
  return v;
}
vec3 grad(ivec3 c, uint s){
  uvec3 h = pcg3d(uvec3(c + 32768) ^ uvec3(s, s * 0x9E3779B9u, s * 0x85EBCA6Bu));
  return vec3(h & 0xFFFFu) * (2.0 / 65535.0) - 1.0;
}
float perlin(vec3 p, uint s){
  ivec3 i = ivec3(floor(p)); vec3 f = fract(p);
  vec3 u = f * f * f * (f * (f * 6.0 - 15.0) + 10.0);
  float n[8];  // corners indexed by bits x=1, y=2, z=4; one hash call site keeps compiles fast
  for (int c = 0; c < 8 + uZero; c++){
    ivec3 o = ivec3(c & 1, (c >> 1) & 1, (c >> 2) & 1);
    n[c] = dot(grad(i + o, s), f - vec3(o));
  }
  return mix(mix(mix(n[0], n[1], u.x), mix(n[2], n[3], u.x), u.y), mix(mix(n[4], n[5], u.x), mix(n[6], n[7], u.x), u.y), u.z);
}
float fbm(vec3 p, uint s, int oct, float ridge){
  float a = 1.0, sum = 0.0, norm = 0.0;
  int octaves = min(oct, 10) + uZero;
  for (int k = 0; k < octaves; k++){
    float n = perlin(p, s + uint(k) * 0x9E3779B9u);
    if (ridge > 0.0){ float r = 1.0 - abs(n) * 2.0; n = mix(n, (r - 0.6) * 0.6, ridge); }
    sum += a * n; norm += a; a *= uGain; p = p * uLac + vec3(19.1, 7.3, 3.7);
  }
  return sum / norm;
}
float craters(vec3 p, uint s){
  ivec3 i = ivec3(floor(p)); vec3 f = fract(p); float h = 0.0;
  int lo = -1 - uZero, hi = 1 + uZero;
  for (int z = lo; z <= hi; z++) for (int y = lo; y <= hi; y++) for (int x = lo; x <= hi; x++){
    ivec3 o = ivec3(x, y, z);
    uvec3 hh = pcg3d(uvec3(i + o + 32768) ^ uvec3(s, s * 0x85EBCA6Bu, s * 0xC2B2AE35u));
    if (float(hh.z >> 24u) / 255.0 > 0.55) continue;
    vec3 c = vec3(o) + vec3(hh & 0xFFFFu) / 65535.0;
    float r = 0.18 + 0.32 * float(hh.x >> 16u) / 65535.0;
    float q = length(f - c) / r;
    if (q < 1.0) h += (q * q - 1.0) * 0.8;
    if (q < 2.0) h += 0.3 * exp(-pow((q - 1.0) * 5.0, 2.0));
  }
  return h;
}
// Impact basins: a shallow bowl, a soft rim, and faint outer ring scarps at ~√2 spacing (multi-ring basins).
// Collapse, slumping and later infill keep them from being clean circles, so the radius wobbles.
// Relaxed ones (palimpsests) have flowed flat and carve nothing.
float basinWobble(vec3 d){ return 0.22 * fbm(d * 4.5, uSeed ^ 0x2545F491u, 4, 0.0); }
float basinRelief(vec3 d){
  float e = 0.0, wobble = basinWobble(d);
  for (int i = 0; i < uBasinN; i++){
    vec4 b = uBasin[i], info = uBasinInfo[i];
    if (info.z > 0.5) continue;
    float t = acos(clamp(dot(d, b.xyz), -1.0, 1.0)) / (b.w * (1.0 + wobble));
    if (t > 3.0) continue;
    float depth = uBasinDepth * sqrt(min(b.w, 1.0));
    e -= depth * (1.0 - smoothstep(0.4, 1.05, t));
    e += 0.2 * depth * exp(-pow((t - 1.0) * 5.0, 2.0));
    for (int k = 1; k < 4 + uZero; k++){
      if (float(k) >= info.y) break;
      e += 0.1 * depth * exp(-pow((t - pow(1.45, float(k))) * 10.0, 2.0));
    }
  }
  return e;
}
// The basin whose floor holds this point: (fill code, relaxed, coverage 0..1, freshness 0..1), or fill −1
// outside every floor. Fills follow local topography, so the shoreline wobbles and feathers out.
vec4 basinFloor(vec3 d){
  float wobble = basinWobble(d);
  for (int i = 0; i < uBasinN; i++){
    float t = acos(clamp(dot(d, uBasin[i].xyz), -1.0, 1.0)) / (uBasin[i].w * (1.0 + wobble));
    float cover = 1.0 - smoothstep(0.55, 0.95, t);
    if (cover > 0.0) return vec4(uBasinInfo[i].xz, cover, uBasinInfo[i].w);
  }
  return vec4(-1.0, 0.0, 0.0, 0.0);
}
float terrain(vec3 d){
  vec3 p = d * uFreq;
  if (uWarp > 0.0){
    vec3 offsets[3] = vec3[3](vec3(1.7, 9.2, 3.1), vec3(8.3, 2.8, 5.5), vec3(4.4, 6.6, 1.1));
    uint seeds[3] = uint[3](0xA511E9B3u, 0x63D83595u, 0x2F6B1C8Du);
    vec3 q = vec3(0.0);
    for (int axis = 0; axis < 3 + uZero; axis++) q[axis] = fbm(p + offsets[axis], uSeed ^ seeds[axis], 3, 0.0);
    p += uWarp * 2.0 * q;
  }
  float e = 0.5 + fbm(p, uSeed, uOct, uRidge);
  if (uCrater > 0.0){
    float scale = 1.0, weight = 1.0, h = 0.0;
    for (int layer = 0; layer < 2 + uZero; layer++){
      h += weight * craters(d * uCraterFreq * scale, uSeed ^ (0x01234567u + uint(layer) * 0x06420000u));
      scale *= 2.7; weight *= 0.6;
    }
    e += uCrater * 0.04 * h;
  }
  if (uBasinN > 0) e += basinRelief(d);
  return e;
}
// ---- lighting: the host star, scaled by exposure ----
vec3 shade(vec3 col, vec3 nG, vec3 nB, float ocean, float emit, vec3 emitCol){
  float diff = clamp((dot(nB, uL) + uWrap) / (1.0 + uWrap), 0.0, 1.0);
  float term = clamp((dot(nG, uL) + uWrap) / (1.0 + uWrap) * 4.0, 0.0, 1.0);
  vec3 c = col * uLightCol * uExposure * (uAmb + (1.0 - uAmb) * diff * term);
  if (ocean > 0.0){ vec3 r = reflect(-uL, nG); c += ocean * uSpec * uLightCol * uExposure * pow(max(r.z, 0.0), uShine) * step(0.0, dot(nG, uL)); }
  return c + emit * emitCol;
}

// ---- model temperature profile lookup ----
float profileAt(vec4 table[10], float angleDeg){
  float x = clamp(angleDeg / uProfileSpan, 0.0, 1.0) * float(uProfileN - 1);
  int i0 = int(floor(x)); int i1 = min(i0 + 1, uProfileN - 1);
  float a = table[i0 / 4][i0 % 4]; float b = table[i1 / 4][i1 % 4];
  return mix(a, b, fract(x));
}
float profileAngle(vec3 dP, vec3 nW){
  return uProfileAxis == 0 ? degrees(asin(clamp(abs(dP.y), 0.0, 1.0))) : degrees(acos(clamp(dot(nW, uL), -1.0, 1.0)));
}

// ---- rocky surfaces ----
struct Surf { vec3 col; float ocean; float emit; int cls; float edge; float T; };
Surf rockyBase(vec3 d, vec3 nW, float e){
  Surf s; s.ocean = 0.0; s.emit = 0.0; s.cls = 0;
  // Real climate boundaries follow terrain and weather, not parallels: jitter the profile lookup so caps,
  // snowlines and sea ice come out ragged.
  float angle = profileAngle(d, nW) + 14.0 * fbm(d * 2.5, uSeed ^ 0x7F4A7C15u, 4, 0.0);
  float T = profileAt(uProfile, angle) - uLapse * max(e - uSea, 0.0) * 200.0; s.T = T;
  float Tcold = profileAt(uProfileCold, angle);
  // Annual cold supports frost in either hemisphere; the seasonal contribution fades through the equator.
  float winter = uProfileAxis == 0
    ? smoothstep(0.25, 0.75, 0.5 - (2.0 * smoothstep(-0.25, 0.25, d.y) - 1.0) * uSeason)
    : 1.0;
  float frost = 0.0;
  if (uCo2Frost > 0.0){
    float perennial = 1.0 - smoothstep(uCo2Frost - 3.0, uCo2Frost + 3.0, T);
    float seasonal = 1.0 - smoothstep(uCo2Frost - 3.0, uCo2Frost + 3.0, Tcold);
    frost = max(perennial, winter * seasonal);
  }
  // A flat temperature profile can equal its ice line after export rounding. Honor global coverage.
  float snow = uIceCover >= 1.0 ? 1.0
    : (uIceLine > 0.0 ? 1.0 - smoothstep(uIceLine - 4.0, uIceLine + 4.0, T) : 0.0);
  float lava = smoothstep(uLavaK - 150.0, uLavaK + 100.0, T);
  float coast = abs(e - uSea) * 40.0;
  s.edge = coast;
  if (e < uSea){
    float depth = smoothstep(uSea - 0.15, uSea, e);
    if (uHasWater > 0.5 && uLiquid > 0.5 && T < uBoil){ s.col = mix(cDeep, cShallow, depth); s.ocean = 1.0 - snow; }
    else s.col = cBasin * (0.85 + 0.3 * depth);
    s.col = mix(s.col, mix(cIce, cSnow, 0.5), snow);
    s.col = mix(s.col, cCo2, 0.85 * frost);
    s.col = mix(s.col, cLava, lava); s.emit = lava; s.ocean *= 1.0 - lava;
    return s;
  }
  s.cls = 1;
  float h = clamp((e - uSea) / 0.35, 0.0, 1.0);
  vec3 land = mix(cLow, cHigh, smoothstep(0.1, 0.8, h));
  if (uVeg > 0.0 && T > uFreeze + 3.0 && T < 325.0){
    float m = clamp(0.5 + 1.2 * fbm(d * 2.3 + 7.0, uSeed ^ 0x51ED270Bu, 4, 0.0), 0.0, 1.0);
    float v = uVeg * smoothstep(0.35, 0.6, m) * (1.0 - smoothstep(0.55, 0.9, h));
    land = mix(mix(land, cDesert, (1.0 - m) * uVeg * 0.6), cVeg, v);
    if (v > 0.5) s.cls = 2;
  }
  if (uLineae > 0.0){
    float l = clamp(1.0 - abs(fbm(d * uFreq * 3.0, uSeed ^ 0x3C6EF372u, 4, 0.0)) * 14.0, 0.0, 1.0);
    land = mix(land, land * 0.5, uLineae * l);
  }
  if (max(snow, frost) > 0.5) s.cls = 3;
  land = mix(land, cSnow, snow);
  land = mix(land, cCo2, frost);
  float crack = clamp(1.0 - abs(fbm(d * uFreq * 4.0, uSeed ^ 0x6A09E667u, 3, 0.0)) * 8.0, 0.0, 1.0);
  land = mix(land, cLava, lava * crack);
  s.emit = lava * crack;
  s.col = land;
  if (uIceLine > 0.0 && uIceCover < 1.0) s.edge = min(s.edge, abs(T - uIceLine) / 6.0);
  return s;
}
// Basin floors hold what the model filled them with: seas (frozen where it's cold), ice, mare basalt, or
// molten lava; palimpsests show as faint bright ghosts. Old basalt is gardened into regolith and dusted
// over, so solidified fills fade toward the surroundings with age.
Surf rockySurface(vec3 d, vec3 nW, float e){
  Surf s = rockyBase(d, nW, e);
  vec4 floorFill = basinFloor(d);
  if (floorFill.x < 0.0) return s;
  float cover = floorFill.z, fresh = floorFill.w;
  if (floorFill.y > 0.5){ s.col = mix(s.col, cIce, 0.25 * cover); return s; }
  int fill = int(floorFill.x + 0.5);
  if (fill == 0) return s;
  if (fill == 1){
    if (cover < 0.5) return s;
    if (s.T < uIceLine) s.col = mix(cIce, cSnow, 0.5);
    else { s.col = mix(cDeep, cShallow, 0.35); s.ocean = 1.0; }
    s.cls = 0; s.edge = clamp((cover - 0.5) * 8.0, 0.0, 1.0);
  } else if (fill == 2) s.col = mix(s.col, mix(cIce, cSnow, 0.4), cover);
  else if (fill == 3) s.col = mix(s.col, cMare, cover * (0.35 + 0.45 * fresh));
  else if (cover > 0.5){ s.col = cLava; s.emit = 1.0; }
  return s;
}
vec3 renderRocky(vec2 xy, float r2, out bool hit, out Surf surf){
  hit = false;
  int top = uShell > 0.0 ? 3 : 0;
  for (int k = top; k >= 0; k--){
    float r = 1.0 + float(k) * uShell;
    if (r2 >= r * r) continue;
    vec3 nG = vec3(xy, sqrt(r * r - r2)) / r;
    vec3 d = uRot * nG;
    // Elevation and the two tangent samples for the bump normal share one terrain() call site.
    vec3 up = abs(d.y) < 0.99 ? vec3(0, 1, 0) : vec3(1, 0, 0);
    vec3 t1 = normalize(cross(up, d)), t2 = cross(d, t1);
    float eps = 0.0035, h[3];
    int samples = (uRelief > 0.0 ? 3 : 1) + uZero;
    for (int i = 0; i < samples; i++) h[i] = terrain(i == 0 ? d : normalize(d + eps * (i == 1 ? t1 : t2)));
    float e = h[0];
    Surf s = rockySurface(d, nG, e);
    if (s.cls < k) continue;
    hit = true; surf = s;
    if (uDebug == 1) return vec3(clamp(e, 0.0, 1.0));
    vec3 nB = nG;
    if (s.ocean < 0.5 && uRelief > 0.0)
      nB = transpose(uRot) * normalize(d - uRelief * 0.08 * ((h[1] - e) * t1 + (h[2] - e) * t2) / eps);
    vec3 c = s.col * (1.0 - uInk * (1.0 - clamp(s.edge, 0.0, 1.0)));
    return shade(c, nG, nB, s.ocean, s.emit * uLavaGlow, cLava);
  }
  return vec3(0.0);
}

// ---- gas giants ----
vec3 rotateVortex(vec3 d, vec3 axis, float angle){
  float c = cos(angle), s = sin(angle);
  return d * c + cross(axis, d) * s + axis * dot(axis, d) * (1.0 - c);
}
vec3 gasColor(vec3 d){
  for (int i = 0; i < 4 + uZero; i++){
    if (i >= uVortexN) break;
    vec4 geo = uVortexGeo[i], fx = uVortexFx[i];
    float lat = geo.x, lon = geo.y;
    vec3 center = vec3(cos(lat) * cos(lon), sin(lat), cos(lat) * sin(lon));
    vec3 ref = abs(center.y) < 0.9 ? vec3(0.0, 1.0, 0.0) : vec3(1.0, 0.0, 0.0);
    vec3 tangent = normalize(cross(ref, center)), bitangent = cross(center, tangent);
    float xx = dot(d, tangent), yy = dot(d, bitangent);
    float rr = max(geo.z, 0.004), aspect = max(geo.w, 0.2);
    float qv = length(vec2(xx / (rr * aspect), yy / rr));
    float front = smoothstep(0.0, 0.12, dot(d, center));
    float edge = (1.0 - smoothstep(0.72, 1.12, qv)) * front;
    d = rotateVortex(d, center, fx.x * edge * 0.42);
  }
  vec3 p = vec3(d.x, d.y * uBandStretch, d.z) * uFreq;
  vec3 q = vec3(0.0);
  for (int axis = 0; axis < 3 + uZero; axis++)
    q[axis] = fbm(p + vec3(5.2, 1.3, 9.1)[axis], uSeed ^ uvec3(0xA54FF53Au, 0x510E527Fu, 0x9B05688Cu)[axis], 3, 0.0);
  float w = fbm(p + uTurb * 2.0 * q, uSeed ^ 0x3C6EF372u, uOct, 0.0);
  float belt = 1.0 - smoothstep(max(uBeltWidth * 0.35, 0.002), max(uBeltWidth, 0.004),
                                abs(asin(clamp(d.y, -1.0, 1.0)) - uBeltLat));
  float spacing = 1.0 + 0.22 * uBandWarp * fbm(d * 2.1, uSeed ^ 0x68E31DA4u, 3, 0.0);
  float t = (d.y * 0.5 + 0.5) * uBands * spacing + uBandWarp * w * (4.0 + 2.0 * belt * uBeltStrength);
  float f = fract(t * 0.25) * 4.0;
  int i0 = int(floor(f)) % 4; int i1 = (i0 + 1) % 4;
  vec3 cs[4] = vec3[4](cB0, cB1, cB2, cB3);
  vec3 c = mix(cs[i0], cs[i1], smoothstep(0.2, 0.8, fract(f)));
  c = mix(c, mix(c, cChromo, 0.75), belt * uBeltStrength);
  for (int i = 0; i < 4 + uZero; i++){
    if (i >= uVortexN) break;
    vec4 geo = uVortexGeo[i], fx = uVortexFx[i];
    float lat = geo.x, lon = geo.y;
    vec3 center = vec3(cos(lat) * cos(lon), sin(lat), cos(lat) * sin(lon));
    vec3 ref = abs(center.y) < 0.9 ? vec3(0.0, 1.0, 0.0) : vec3(1.0, 0.0, 0.0);
    vec3 tangent = normalize(cross(ref, center)), bitangent = cross(center, tangent);
    float xx = dot(d, tangent), yy = dot(d, bitangent);
    float rr = max(geo.z, 0.004), aspect = max(geo.w, 0.2);
    float qv = length(vec2(xx / (rr * aspect), yy / rr));
    float front = smoothstep(0.0, 0.12, dot(d, center));
    float edge = (1.0 - smoothstep(0.72, 1.12, qv)) * front;
    float trail = 1.0 - smoothstep(0.0, 1.0, max(0.0, -xx / (rr * aspect)));
    float influence = edge * (0.72 + 0.28 * trail);
    c = mix(c, mix(c, cChromo, 0.8), clamp(fx.y, 0.0, 1.0) * influence);
  }
  return c * (0.9 + 0.4 * w);
}

// ---- stars ----
vec3 renderStar(vec2 xy, float r2){
  if (r2 < 1.0){
    float mu = sqrt(1.0 - r2);
    vec3 d = uRot * vec3(xy, mu);
    float g = fbm(d * uGranFreq, uSeed, 4, 0.6);
    float limb = 1.0 - uLimb * (1.0 - pow(mu, 0.6));
    return uStarCol * limb * (1.0 + uGran * g * 2.0);
  }
  return uStarCol * uGlow * exp(-(sqrt(r2) - 1.0) * 6.0);
}

// ---- background, atmosphere, post ----
vec3 background(vec2 frag){
  vec3 c = vec3(0.0);
  if (uAlpha == 1) return c;
  if (uBg == 1 && uNeb > 0.0){
    vec2 uv = frag / uRes.y;
    float n = fbm(vec3(uv * 2.2, 0.37), uSeed ^ 0x9E3779B1u, 6, 0.0);
    float n2 = fbm(vec3(uv * 3.7, 4.1), uSeed ^ 0x85EBCA77u, 5, 0.0);
    c = mix(cNebA, cNebB, smoothstep(-0.3, 0.3, n2)) * smoothstep(-0.1, 0.45, n) * uNeb;
  }
  uvec3 h = pcg3d(uvec3(uvec2(frag), uSeed ^ 0xC2B2AE3Du));
  float r = float(h.x & 0xFFFFFFu) / 16777215.0;
  float th = uStars * (uBg == 1 ? 0.02 : 0.006);
  if (r < th) c += vec3(0.35 + 0.65 * (r / th));
  return c;
}
vec3 atmosphere(vec3 col, vec2 xy, float r2){
  if (uAtmo <= 0.0) return col;
  float rr = sqrt(r2);
  vec3 n = rr <= 1.0 ? vec3(xy, sqrt(max(1.0 - r2, 0.0))) : vec3(xy / rr, 0.0);
  float light = clamp(dot(n, uL) + 0.35, 0.0, 1.0);
  float a = rr <= 1.0 ? pow(1.0 - n.z, 3.0) : pow(max(1.0 - (rr - 1.0) / max(uAtmoThick, 1e-3), 0.0), 2.0);
  return col + cAtmo * uLightCol * uExposure * uAtmo * a * light;
}
float bayer2(vec2 a){ a = floor(a); return fract(dot(a, vec2(0.5, a.y * 0.75))); }
float bayer4(vec2 a){ return bayer2(0.5 * a) * 0.25 + bayer2(a); }
float bayer8(vec2 a){ return bayer4(0.5 * a) * 0.25 + bayer2(a); }
vec3 post(vec3 c){
  c = clamp(c, 0.0, 1.0);
  float b = 0.0;
  if (uDither == 1) b = bayer4(gl_FragCoord.xy) - 0.5 + 1.0 / 32.0;
  else if (uDither == 2) b = bayer8(gl_FragCoord.xy) - 0.5 + 1.0 / 128.0;
  if (uColorMode == 1){
    float L = uLevels - 1.0;
    c = floor(c * L + 0.5 + b * uDitherAmt) / L;
  } else if (uColorMode == 2){
    c += b * uDitherAmt * uPalStep;
    float best = 1e9; vec3 bc = vec3(0.0);
    for (int i = 0; i < uPalN; i++){
      vec3 dd = (c - uPal[i]) * vec3(0.55, 0.77, 0.33);
      float dist = dot(dd, dd);
      if (dist < best){ best = dist; bc = uPal[i]; }
    }
    c = bc;
  } else if (uDither > 0) c += b * uDitherAmt / 255.0;
  return clamp(c, 0.0, 1.0);
}
vec3 heat(float t){ return clamp(vec3(1.5 * t, 1.5 * t - 0.5, 2.0 * t - 1.5) + vec3(0.0, 0.0, 0.4 - t), 0.0, 1.0); }

// ---- rings: a thin slab in the planet's equatorial plane (planet frame y = 0) ----
// Radial structure: broad zones, sharp ringlets (art), and the model's resonance gaps (physics).
float ringStructure(float r){
  float zones = 1.0 + 1.8 * fbm(vec3(r * 4.0, 0.31, 0.77), uSeed ^ 0x2545F491u, 3, 0.0);
  float ringlets = 1.0 - abs(sin(r * 140.0 + 6.0 * perlin(vec3(r * 25.0, 1.7, 0.2), uSeed ^ 0x68E31DA4u)));
  float s = mix(1.0, zones * (0.6 + 0.8 * ringlets), uRingBands);
  for (int g = 0; g < uRingGapN; g++){
    vec3 gap = uRingGaps[g];
    s *= 1.0 - gap.z * exp(-pow((r - gap.x) / (0.5 * gap.y), 4.0));
  }
  return clamp(s, 0.0, 2.5);
}
float ringTauFrom(float r, float structure){
  if (uRingOut <= 0.0 || r < uRingIn || r > uRingOut) return 0.0;
  float x = (r - uRingIn) / (uRingOut - uRingIn);
  float tau = uRingTau * structure * smoothstep(0.0, 0.04, x) * smoothstep(1.0, 0.96, x);
  return tau + min(tau * uRingGain, 0.15);  // art lift so dusty rings read at all
}
float ringTau(float r){ return ringTauFrom(r, ringStructure(r)); }
// Gentle radial color variation (composition and particle size change across real rings).
vec3 ringTint(float r){
  float n = fbm(vec3(r * 9.0, 4.4, 2.2), uSeed ^ 0x1B56C4E9u, 2, 0.0);
  return mix(vec3(1.0), vec3(1.08, 0.96, 0.82), clamp(0.5 + 2.0 * n, 0.0, 1.0)) * (0.9 + 0.3 * n);
}
// Light path: does a world-space point see the star past the planet (unit sphere at the origin)?
float planetShadow(vec3 pw){
  float b = dot(pw, uL), c = dot(pw, pw) - 1.0, disc = b * b - c;
  return (disc > 0.0 && -b - sqrt(disc) > 0.0) ? 1.0 : 0.0;
}
// Starlight transmitted through the rings to a point on the planet.
float ringTransmission(vec3 pw){
  vec3 p = uRot * pw, l = uRot * uL;
  if (abs(l.y) < 1e-4) return 1.0;
  float s = -p.y / l.y;
  if (s <= 0.0) return 1.0;
  vec3 h = p + s * l;
  return exp(-ringTau(length(h.xz)) / max(abs(l.y), 0.05));
}
// Color and opacity of the ring where this pixel's sight line crosses the ring plane; t = depth.
vec4 ringSample(vec2 xy, out float t){
  t = -1e9;
  if (uRingOut <= 0.0) return vec4(0.0);
  vec3 a = uRot * vec3(xy, 0.0), view = uRot * vec3(0.0, 0.0, 1.0);
  if (abs(view.y) < 1e-4) return vec4(0.0);  // exactly edge-on
  t = -a.y / view.y;
  float radius = length((a + t * view).xz);
  float structure = ringStructure(radius);
  float tau = ringTauFrom(radius, structure);
  if (tau <= 0.0) return vec4(0.0);
  float alpha = 1.0 - exp(-tau / max(abs(view.y), 0.03));
  vec3 l = uRot * uL;
  // Lommel–Seeliger: a particle layer reflects ∝ μ₀/(μ₀+μ), so rings stay bright with the sun low;
  // the dark face only sees light that leaks through.
  float mu0 = abs(l.y), mu = max(abs(view.y), 0.03);
  float scatter = 2.0 * mu0 / (mu0 + mu);
  bool sunlitFace = (l.y > 0.0) == (view.y > 0.0);
  float light = sunlitFace ? scatter : scatter * 0.35 * exp(-tau);
  float lit = 1.0 - planetShadow(vec3(xy, t));
  // Opaque rings hide density changes, but particle size and albedo vary with them (Saturn's bright B
  // ring vs dark C ring), so brightness follows the same radial structure.
  float banding = 0.55 + 0.3 * structure;
  vec3 c = cRing * ringTint(radius) * banding * (uRingAlbedo / 0.5) * uLightCol * uExposure * (uAmb + (1.0 - uAmb) * light * lit);
  return vec4(c, alpha);
}

// Output: opaque, or for sprites a straight-alpha color where light added over black becomes coverage.
vec4 sprite(vec3 c, bool solid){
  if (uAlpha == 0 || solid) return vec4(c, 1.0);
  float a = max(c.r, max(c.g, c.b));
  return a > 0.0 ? vec4(c / a, a) : vec4(0.0);
}

// First-pass belt close-up: a diagonal stream, with nearer fragments overtaking fine dust.
// Scatter sparsely on staggered rows with wide jitter. Check adjacent cells where a rock can overlap
// their edge instead of clipping particles to cell interiors. Only the cell identity wraps.
vec3 debrisField(vec2 frag, vec3 col){
  vec2 p = (frag - 0.5 * uRes) / min(uRes.x, uRes.y);
  p.y -= 0.23 * p.x;
  float lane = exp(-36.0 * p.y * p.y);
  float crowding = float(uDebrisLayers - 3) / 10.0;
  float haze = mix(0.05, 0.14, crowding) * lane * (0.8 + 0.2 * cos(6.2831853 * (p.x - uDebrisTurn)));
  col += cDebris * haze;
  for (int i = 0; i < uDebrisLayers; i++){
    float layer = float(i), depth = layer / float(uDebrisLayers - 1);
    float cells = 38.0 / (1.0 + depth * 3.4);
    // The same scatter kernel serves every plane. Longer tiles give foreground planes a higher
    // scroll speed, and one tile per turn preserves the loop. Mirror alternate planes.
    uint tile = uint(round(cells * mix(1.7, 5.1, depth)));
    vec2 q = vec2(p.x, p.y / 0.8660254) * cells
           - vec2(uDebrisTurn * float(tile), layer * 0.37);
    q.x *= (i & 1) == 0 ? 1.0 : -1.0;
    float aa = min(0.06, 0.45 * cells / min(uRes.x, uRes.y));
    for (float y = floor(q.y - 0.30); y <= floor(q.y + 0.30); y++){
      float x = q.x - 0.5 * mod(y, 2.0);
      for (float colId = floor(x - 0.30); colId <= floor(x + 0.30); colId++){
        // Float mod can miswrap exact negative multiples on the GPU. Keep the hash index integral
        // and take remainders only of nonnegative values.
        int column = int(colId);
        uint wrapped = column < 0 ? tile - 1u - uint(-1 - column) % tile : uint(column) % tile;
        uvec3 hash = pcg3d(uvec3(wrapped, uint(int(y) + 128), uSeed ^ uint(i + 71)));
        vec3 r = vec3(hash & 0xFFFFu) / 65535.0;
        vec3 style = vec3(hash >> 16u) / 65535.0;
        vec2 center = 0.15 + 0.70 * r.xy;
        float across = (y + center.y + layer * 0.37) * 0.8660254 / cells * mix(6.5, 4.5, depth);
        if (r.z > mix(0.72, 0.38, crowding) * exp(-across * across)) continue;
        vec2 d = (vec2(x - colId, q.y - y) - center) * vec2(1.0, 0.8660254);
        d.x += (style.y - 0.5) * d.y;
        float radius = mix(0.045, 0.21, style.x * sqrt(style.x)) * mix(0.75, 0.99, depth);
        float shape = max(abs(d.x) * 0.8 + abs(d.y) * 0.48, abs(d.y + 0.24 * d.x));
        float coverage = 1.0 - smoothstep(max(0.0, radius - aa), radius + aa, shape);
        float facet = smoothstep(-aa, aa, d.y - d.x * 0.45) * 0.44
                    + smoothstep(-aa, aa, d.x + d.y) * 0.16;
        col = mix(col, cDebris * mix(0.55, 1.0, depth) * (0.15 + facet + 0.48 * style.z), coverage);
      }
    }
  }
  return col;
}

void main(){
  vec2 frag = gl_FragCoord.xy;
  vec2 xy = (frag - 0.5 * uRes) / (0.5 * min(uRes.x, uRes.y) * uScale);
  float r2 = dot(xy, xy);
  vec3 col = background(frag);
  if (uKind == 3){
    outColor = sprite(post(uScale > 0.01 ? debrisField(frag, col) : col), false);
    return;
  }
  if (uKind == 0){  // the photosphere is opaque; only the corona outside it adds to the background
    vec3 star = renderStar(xy, r2);
    outColor = sprite(post(r2 < 1.0 ? star : col + star), r2 < 1.0);
    return;
  }
  float tRing;
  vec4 ring = ringSample(xy, tRing);
  bool ringInFront = ring.a > 0.0 && tRing > (r2 < 1.0 ? sqrt(1.0 - r2) : 0.0);
  if (ring.a > 0.0 && !ringInFront && uDebug == 0) col = mix(col, ring.rgb, ring.a);  // behind; the planet paints over
  bool hit = false;
  Surf surf;
  if (uKind == 1){
    if (r2 < 1.0){
      vec3 nG = vec3(xy, sqrt(1.0 - r2));
      float night = 1.0 - clamp(dot(nG, uL) * 2.0 + 0.5, 0.0, 1.0);
      col = shade(gasColor(uRot * nG), nG, nG, 0.0, uGasEmit * (0.3 + 0.7 * night), cGasEmit);
      hit = true;
    }
  } else {
    vec3 rc = renderRocky(xy, r2, hit, surf);
    if (hit) col = rc;
    if (uDebug > 0){
      if (!hit){ outColor = vec4(0.0); return; }
      if (uDebug == 1) { outColor = vec4(rc, 1.0); return; }
      if (uDebug == 2) { outColor = vec4(heat(clamp(log(max(surf.T, 20.0) / 20.0) / log(100.0), 0.0, 1.0)), 1.0); return; } // 20 K → 2000 K, log
      vec3 cls[4] = vec3[4](vec3(0.1, 0.3, 0.8), vec3(0.6, 0.5, 0.3), vec3(0.2, 0.7, 0.2), vec3(1.0));
      outColor = vec4(cls[surf.cls] * (surf.ocean > 0.5 ? 1.2 : 0.8) + vec3(surf.emit, 0.0, 0.0), 1.0); return;
    }
    if (uCloudCov > 0.0){
      float rc2 = 1.0 + uCloudShell + 3.0 * uShell;
      if (r2 < rc2 * rc2){
        vec3 nc = vec3(xy, sqrt(rc2 * rc2 - r2)) / rc2;
        vec3 dc = uCloudRot * nc;
        vec3 p = vec3(dc.x, dc.y * uCloudStretch, dc.z) * uCloudFreq;
        vec3 q = vec3(0.0);
        for (int axis = 0; axis < 3 + uZero; axis++)
          q[axis] = fbm(p + vec3(3.3, 7.7, 1.9)[axis], uSeed ^ uvec3(0x1B873593u, 0xCC9E2D51u, 0xE6546B64u)[axis], 3, 0.0);
        float n = 0.5 + 1.2 * fbm(p + uCloudWarp * 2.0 * q, uSeed ^ 0x7F4A7C15u, 6, 0.0);
        float a = uCloudCov >= 0.99 ? 1.0 : smoothstep(1.0 - uCloudCov, 1.0 - uCloudCov + uCloudSoft + 1e-3, n)
          * mix(0.4, 1.0, smoothstep(1.0 - uCloudCov, 1.0 - uCloudCov + 0.4, n));  // thin edges, thick cores
        a *= uCloudAlpha;
        vec3 cc = cCloud * mix(1.0, 0.7 + 0.6 * n, uCloudContrast);
        float diff = clamp((dot(nc, uL) + uWrap) / (1.0 + uWrap), 0.0, 1.0);
        col = mix(col, cc * uLightCol * uExposure * (uAmb + (1.0 - uAmb) * diff), a);
      }
    }
  }
  if (hit && uRingOut > 0.0) {  // the rings' shadow on the planet dims the starlit part
    col *= mix(1.0, ringTransmission(vec3(xy, sqrt(max(1.0 - r2, 0.0)))), 1.0 - uAmb);
  }
  col = atmosphere(col, xy, r2);
  if (ringInFront) col = mix(col, ring.rgb, ring.a);
  outColor = sprite(post(col), hit);
}`;

// ============================================================================
// WebGL plumbing: one offscreen GL canvas renders every body, then blits.
// ============================================================================
const glc = document.createElement('canvas');
const gl = glc.getContext('webgl2', { preserveDrawingBuffer: true, antialias: false, premultipliedAlpha: false });
const errBox = document.getElementById('err');
if (!gl) errBox.textContent = 'WebGL2 is not available in this browser.';

// Compile without blocking: with KHR_parallel_shader_compile the driver compiles in the background
// and the page stays responsive. Status is only queried once the link has finished.
const parallelCompile = gl.getExtension('KHR_parallel_shader_compile');
const prog = gl.createProgram();
const shaders = [[gl.VERTEX_SHADER, VERT], [gl.FRAGMENT_SHADER, FRAG]].map(([type, src]) => {
  const s = gl.createShader(type); gl.shaderSource(s, src); gl.compileShader(s); gl.attachShader(prog, s); return s;
});
gl.linkProgram(prog);
function whenProgramReady(onReady) {
  if (parallelCompile && !gl.getProgramParameter(prog, parallelCompile.COMPLETION_STATUS_KHR)) {
    requestAnimationFrame(() => whenProgramReady(onReady));
    return;
  }
  if (!gl.getProgramParameter(prog, gl.LINK_STATUS)) {
    errBox.textContent = 'Shader error:\n' + shaders.map(s => gl.getShaderInfoLog(s)).join('\n') + gl.getProgramInfoLog(prog);
    return;
  }
  gl.useProgram(prog);
  gl.bindVertexArray(gl.createVertexArray());
  onReady();
}

const INT_UNIFORMS = new Set(['uKind', 'uOct', 'uDebug', 'uBg', 'uColorMode', 'uDither', 'uPalN', 'uProfileN', 'uProfileAxis', 'uZero', 'uRingGapN', 'uBasinN', 'uVortexN', 'uAlpha', 'uDebrisLayers']);
const locCache = {};
const loc = n => (n in locCache ? locCache[n] : (locCache[n] = gl.getUniformLocation(prog, n)));
function setUniform(name, v) {
  if (name === 'uProfile' || name === 'uProfileCold') { const l = loc(name + '[0]'); if (l !== null) gl.uniform4fv(l, v); return; }
  if (name === 'uRingGaps') { const l = loc('uRingGaps[0]'); if (l !== null) gl.uniform3fv(l, v); return; }
  if (name === 'uVortexGeo' || name === 'uVortexFx') { const l = loc(name + '[0]'); if (l !== null) gl.uniform4fv(l, v); return; }
  if (name === 'uBasin' || name === 'uBasinInfo') { const l = loc(name + '[0]'); if (l !== null) gl.uniform4fv(l, v); return; }
  const l = loc(name); if (l === null) return;
  if (name === 'uSeed') gl.uniform1ui(l, v >>> 0);
  else if (v instanceof Float32Array && v.length === 9) gl.uniformMatrix3fv(l, false, v);
  else if (Array.isArray(v)) v.length === 2 ? gl.uniform2fv(l, v) : gl.uniform3fv(l, v);
  else if (INT_UNIFORMS.has(name)) gl.uniform1i(l, v);
  else gl.uniform1f(l, v);
}

// Defaults for every per-body uniform, so a giant never inherits a rocky body's leftovers.
const ZERO_BODY = {
  uL: [0, 0, 1], uLightCol: [1, 1, 1], uExposure: 1, uAmb: 0, uWrap: 0,
  uStarCol: [0, 0, 0], uLimb: 0, uGran: 0, uGranFreq: 1, uGlow: 0,
  cB0: [0, 0, 0], cB1: [0, 0, 0], cB2: [0, 0, 0], cB3: [0, 0, 0], cGasEmit: [0, 0, 0], cChromo: [0, 0, 0], uBands: 1, uBandWarp: 0, uBandStretch: 1, uTurb: 0, uGasEmit: 0,
  uBeltLat: 0, uBeltWidth: 0.1, uBeltStrength: 0, uVortexGeo: new Float32Array(16), uVortexFx: new Float32Array(16), uVortexN: 0,
  uProfile: new Float32Array(40), uProfileCold: new Float32Array(40), uProfileN: 2, uProfileAxis: 0, uProfileSpan: 90,
  uSea: 0, uLapse: 0, uFreeze: 273.15, uIceLine: 0, uBoil: 0, uLiquid: 0, uHasWater: 0, uCo2Frost: 0, uSeason: 0, uIceCover: 0, uLavaK: 1e9, uLavaGlow: 0,
  cHigh: [0, 0, 0], cLow: [0, 0, 0], cBasin: [0, 0, 0], cDeep: [0, 0, 0], cShallow: [0, 0, 0], cIce: [0, 0, 0], cSnow: [0, 0, 0], cCo2: [0, 0, 0], cVeg: [0, 0, 0], cDesert: [0, 0, 0], cLava: [0, 0, 0], cMare: [0, 0, 0],
  uBasin: new Float32Array(32), uBasinInfo: new Float32Array(32), uBasinN: 0, uBasinDepth: 0,
  uVeg: 0, uRelief: 0, uCrater: 0, uCraterFreq: 1, uLineae: 0, uSpec: 0, uShine: 8,
  uCloudCov: 0, uCloudAlpha: 0, uCloudContrast: 0, uCloudStretch: 1, cCloud: [0, 0, 0], cAtmo: [0, 0, 0], uAtmo: 0, uAtmoThick: 0.01,
  uCloudRot: new Float32Array([1, 0, 0, 0, 1, 0, 0, 0, 1]),
  uRingIn: 0, uRingOut: 0, uRingTau: 0, uRingAlbedo: 0, uRingGain: 0, uRingBands: 0, cRing: [0, 0, 0],
  uRingGaps: new Float32Array(12), uRingGapN: 0,
};

function buildPalette(colors, K, lightCol) {
  const shades = Math.max(2, Math.min(K.shades, Math.floor(63 / colors.length)));
  const pal = [[0, 0, 0]];
  for (const c of colors) for (let k = 0; k < shades; k++) pal.push(c.map((v, i) => clamp(v * lightCol[i] * (k + 1) / shades, 0, 1)));
  return { pal: pal.slice(0, 64), step: 1 / shades };
}

// Night sky from the system's galactic setting; Sol's sky reproduces the old default look.
const SOL_SKY = { starfield_density: 1, nebula_strength: 0.175, emission_fraction: 0.075 };
function skyUniforms(body, K, hero) {
  const g = body.galaxy || SOL_SKY;
  const emission = hex(K.nebA), reflection = hex(K.nebB);
  return {
    uNeb: K.neb * g.nebula_strength * 2.3,
    uStars: K.stars * g.starfield_density * (hero ? 0.25 : 0.4),
    cNebA: mix(reflection, emission, Math.min(1, g.emission_fraction * 1.5)),  // HII glows red where young stars ionize gas
    cNebB: mul(reflection, 0.7),
  };
}

function renderBody(body, w, h, opts) {
  // keepCanvas: grow only and draw into the bottom-left w×h, for pages that render many sizes per frame
  // (resizing reallocates the drawing buffer); copy the result out with blitRendered.
  if (opts.keepCanvas) {
    if (glc.width < w || glc.height < h) { glc.width = Math.max(w, glc.width); glc.height = Math.max(h, glc.height); }
  } else if (glc.width !== w || glc.height !== h) { glc.width = w; glc.height = h; }
  gl.viewport(0, 0, w, h);
  const K = opts.K || knobs;
  const { U, palette } = body.belt
    ? interpretDebris(body, opts.hours ?? 0)
    : interpret(body, K, opts.hours, opts.cloudHours ?? opts.hours);
  if (opts.skyOnly) U.uScale = 1e-6;  // the body shrinks to nothing: only its system's sky remains
  const global = {
    uRes: [w, h], uZero: 0,
    uFreq: K.freq, uLac: K.lac, uGain: K.gain, uWarp: K.warp, uRidge: K.ridge, uOct: K.oct,
    uShell: K.shell, uInk: K.ink, uCloudFreq: K.cloudFreq, uCloudWarp: K.cloudWarp, uCloudSoft: K.cloudSoft, uCloudShell: K.cloudShell,
    uBg: opts.bg, uAlpha: opts.alpha ? 1 : 0, ...skyUniforms(body, K, opts.bg),
    uColorMode: opts.debug ? 0 : K.colorMode, uDither: opts.debug ? 0 : K.dither, uLevels: K.levels, uDitherAmt: K.ditherAmt, uDebug: opts.debug || 0,
  };
  for (const [k, v] of Object.entries({ ...ZERO_BODY, ...global, ...U })) setUniform(k, v);
  if (K.colorMode === 2) {
    const extra = opts.bg ? [hex(K.nebA), hex(K.nebB), [1, 1, 1]] : [[1, 1, 1]];
    const { pal, step } = buildPalette([...palette, ...extra], K, U.uLightCol || [1, 1, 1]);
    const flat = new Float32Array(64 * 3); pal.forEach((c, i) => flat.set(c, i * 3));
    gl.uniform3fv(loc('uPal[0]'), flat); gl.uniform1i(loc('uPalN'), pal.length); gl.uniform1f(loc('uPalStep'), step);
  }
  gl.drawArrays(gl.TRIANGLES, 0, 3);
}

// The knob sidebar: one row per knob, grouped and collapsible; edits write the page's `knobs` and call onChange.
function buildKnobPanel(root, onChange) {
  root.innerHTML = '';
  KNOBS.forEach(([group, items], gi) => {
    const det = document.createElement('details'); det.open = gi < 3;
    det.innerHTML = `<summary>${group}</summary>`;
    for (const item of items) {
      const [key, label] = item;
      const row = document.createElement('div'); row.className = 'row';
      const lab = document.createElement('label'); lab.textContent = label; lab.title = item[item.length - 1] || label;
      let input; const out = document.createElement('output');
      if (item.length === 3) {
        input = document.createElement('input'); input.type = 'color'; input.value = knobs[key];
        input.oninput = () => { knobs[key] = input.value; onChange(); };
      } else if (Array.isArray(item[2])) {
        input = document.createElement('select');
        item[2].forEach((o, i) => { const op = document.createElement('option'); op.value = i; op.textContent = o; input.appendChild(op); });
        input.value = knobs[key];
        input.onchange = () => { knobs[key] = +input.value; onChange(); };
      } else {
        const [, , min, max, step] = item;
        input = document.createElement('input'); input.type = 'range'; input.min = min; input.max = max; input.step = step; input.value = knobs[key];
        out.textContent = knobs[key];
        input.oninput = () => { knobs[key] = +input.value; out.textContent = input.value; onChange(); };
        if (item[6]) lab.title = item[6];
      }
      row.append(lab, input, out); det.appendChild(row);
    }
    root.appendChild(det);
  });
}

// Copy the last w×h render (bottom-left of the GL canvas) onto a 2D context.
function blitRendered(ctx, w, h, dx, dy, dw = w, dh = h) {
  ctx.drawImage(glc, 0, glc.height - h, w, h, dx, dy, dw, dh);
}

// ============================================================================
// Data: flatten systems into star, planets and their moons, each knowing its star and orbit.
// ============================================================================
const systems = [];
const allBodies = [];
// The biosphere layer is speculative (how often life arises is unmeasured), so it is off unless the viewer
// turns it on. A planet the layer gives life carries `with_life`: itself as it would be, oxygenated.
const BIOSPHERE_KEY = 'galactic.biosphere';
let biosphereOn = (() => { try { return localStorage.getItem(BIOSPHERE_KEY) === 'on'; } catch { return false; } })();
function planetEntry(sys, galaxy, p) {
  const shown = biosphereOn && p.with_life
    ? { ...p.with_life, moons: p.moons, rings: p.rings, history: p.history, with_life: p.with_life } : p;
  return { ...shown, system: sys.name, galaxy, starObj: sys.star, helioLon: p.orbit.longitude_at_epoch_deg };
}
// Add one exported system (bodies.js entries, or one fetched from `python -m galactic.serve`).
function addSystem(sys) {
  if (systems.some(s => s.name === sys.name)) return;
  systems.push(sys);
  const galaxy = sys.galaxy;  // night-sky setting, separate from each body's atmospheric sky
  allBodies.push({ ...sys.star, kind: 'star', system: sys.name, galaxy, view_seed: (sys.seed * 2654435761) >>> 0 });
  for (const p of sys.planets) {
    allBodies.push(planetEntry(sys, galaxy, p));
    for (const m of p.moons) allBodies.push({ ...m, system: sys.name, galaxy, starObj: sys.star, helioLon: p.orbit.longitude_at_epoch_deg });
  }
}
((window.GALAXY && window.GALAXY.systems) || []).forEach(addSystem);
// Swap every planet the layer touches between its abiotic and living states, keeping given names.
function setBiosphere(on) {
  biosphereOn = on;
  try { localStorage.setItem(BIOSPHERE_KEY, on ? 'on' : 'off'); } catch { /* private mode: this page only */ }
  for (const sys of systems) for (const p of sys.planets) {
    if (!p.with_life) continue;
    const i = allBodies.findIndex(b => b.system === sys.name && b.kind === 'planet' && b.name === p.name);
    if (i < 0) continue;
    const { display_name, name_source } = allBodies[i];
    allBodies[i] = { ...planetEntry(sys, sys.galaxy, p), display_name, name_source };
  }
}
// The visible switch for the layer; `onChange` redraws whatever the page shows.
function biosphereToggle(onChange) {
  const label = document.createElement('label');
  label.className = 'biosphere-toggle';
  label.title = 'How often life arises is unmeasured. On: planets whose draw gives them oxygenic life show it ' +
    '(oxygen air, biosphere). Off: every world as abiotic physics leaves it.';
  const box = document.createElement('input');
  box.type = 'checkbox'; box.id = 'biosphereToggle'; box.checked = biosphereOn;
  box.onchange = () => { setBiosphere(box.checked); onChange(); };
  label.append(box, ' Biosphere layer (speculative)');
  return label;
}

// ============================================================================
// Names: given names (galactic.names) shown over the permanent generated names.
// `b.name` stays the identity for lookups, URLs and seeds; `bodyLabel(b)` is what people read.
// ============================================================================
function applyNames(systemName, names) {
  for (const b of allBodies) if (b.system === systemName) {
    const n = names[b.name];
    b.display_name = n ? n.name : b.name; b.name_source = n ? n.source : 'default';
  }
}
function systemCodeFor(systemName) {
  return systems.find(system => system.name === systemName)?.code || systemName;
}
// Fetch a system's names from the local server; a no-op when the page is opened as a file.
async function loadNames(systemName) {
  if (location.protocol !== 'http:' && location.protocol !== 'https:') return null;
  const response = await fetch('/api/names/' + encodeURIComponent(systemCodeFor(systemName)));
  const data = await response.json();
  if (!response.ok) throw Error(data.error || response.statusText);
  applyNames(systemName, data.names);
  return data;
}
// Give a body a name (empty clears it). setChildren names its planets/moons after it (Huabian I, …);
// overwriteChildren also replaces names they already have.
async function saveName(systemName, bodyName, name, { setChildren = true, overwriteChildren = false } = {}) {
  const response = await fetch('/api/names/' + encodeURIComponent(systemCodeFor(systemName)), {
    method: 'POST', headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ body: bodyName, name, set_children: setChildren, overwrite_children: overwriteChildren }),
  });
  const data = await response.json();
  if (!response.ok) throw Error(data.error || response.statusText);
  applyNames(systemName, data.names);
  return data;
}
function bodyLabel(b) { return b ? b.display_name || b.name : ''; }
function nameOf(systemName, bodyName) {
  return bodyLabel(allBodies.find(b => b.system === systemName && b.name === bodyName)) || bodyName;
}
// System pickers show a star's given name, and only that: unnamed stars keep the system's own name.
const starNames = {};
async function loadStarNames() {
  if (location.protocol !== 'http:' && location.protocol !== 'https:') return;
  const response = await fetch('/api/star-names');
  const data = await response.json();
  if (!response.ok) throw Error(data.error || response.statusText);
  Object.assign(starNames, data.names);
}
function systemTitle(systemName) { return starNames[systemName] || systemName; }

