// Reconnaissance brief shared by exploration views. Rendering diagnostics stay in the sandbox.
'use strict';

const EARTH_MASS_KG = 5.972e24, STANDARD_GRAVITY = 9.80665;
const AIR_NAMES = {
  NONE: 'Airless', N2_O2: 'Nitrogen–oxygen', N2: 'Nitrogen', O2: 'Oxygen', H2_HE: 'Hydrogen–helium',
  CO2_THIN: 'Carbon dioxide', CO2_THICK: 'Carbon dioxide', N2_CH4: 'Nitrogen–methane', SO2: 'Sulfur dioxide', H2O: 'Steam',
};

function briefEscape(value) {
  return String(value).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
}
function briefNumber(value) {
  return Math.abs(value) >= 1e5 || (Math.abs(value) < 1e-2 && value !== 0) ? value.toExponential(3) : +value.toFixed(3);
}
function earthRatio(value) { return value !== 0 && Math.abs(value) < 0.01 ? value.toPrecision(2) : value.toFixed(2); }
function elapsedYears(years) {
  return years >= 1e9 ? `${briefNumber(years / 1e9)} billion years` : years >= 1e6 ? `${briefNumber(years / 1e6)} million years` : `${Math.round(years)} years`;
}
function briefSection(title, rows) {
  return `<section><h3>${briefEscape(title)}</h3><table>${rows.filter(Boolean).map(([key, value]) =>
    `<tr><td>${briefEscape(key)}</td><td>${briefEscape(value)}</td></tr>`).join('')}</table></section>`;
}
function briefHistory(events) {
  if (!events.length) return '<p>No major events recorded.</p>';
  const line = e => `<li><strong>${briefEscape(elapsedYears(e.time_myr * 1e6))} after formation</strong><br>${briefEscape(e.kind.replaceAll('_', ' '))}: ${briefEscape(e.note)}</li>`;
  return `<ol class="history">${events.slice(0, 8).map(line).join('')}</ol>` +
    (events.length > 8 ? `<details><summary>${events.length - 8} more events</summary><ol class="history" start="9">${events.slice(8).map(line).join('')}</ol></details>` : '');
}
function craterAbundance(density) {
  return density < 0.01 ? 'Very sparse cratering' : density < 0.1 ? 'Sparse cratering' : density < 0.4 ? 'Moderate cratering' :
    density < 0.75 ? 'Heavily cratered' : 'Near-saturation cratering';
}
function bodyType(b) {
  if (b.kind === 'moon') {
    return ({ R: 'Rocky Moon', I: 'Icy Moon', O: 'Organic Moon', T: 'Terrestrial Moon', M: 'Metallic Moon' })[b.type_code] || 'Moon';
  }
  return ({ SI: 'Silicate Planet', TE: 'Terrestrial Planet', SE: 'Super-Earth', CT: 'Cthonian Planet',
    IG: 'Ice Giant', GG: 'Gas Giant' })[b.type_code] || 'Planet';
}
function compactDuration(value, unit) {
  const rounded = Math.abs(value) < 10 ? Number(value.toFixed(2)) : Math.round(value);
  return `${rounded}-${unit}`;
}
function spinObliquity(b) {
  const axial = Math.abs(b.spin.axial_tilt_deg);
  const seasonal = Math.min(axial, 180 - axial);
  return { axial, seasonal, retrograde: axial > 90 };
}
function periodText(hours) {
  const days = hours / 24;
  if (hours < 1) return `${briefNumber(hours * 60)} min`;
  if (hours < 48) return `${briefNumber(hours)} h`;
  if (days < 365.25) return `${briefNumber(days)} days`;
  const years = days / 365.25;
  return `${years < 1000 ? briefNumber(years) : years.toLocaleString('en-US', { maximumSignificantDigits: 3 })} years`;
}
function meanSolarDayHours(b, parent) {
  const annualOrbit = parent ? parent.orbit : b.orbit;
  const orbitHours = annualOrbit.period_days * 24;
  const retrograde = spinObliquity(b).retrograde !== Boolean(parent && b.orbit.inclination_deg > 90);
  const spin = (retrograde ? -1 : 1) / b.spin.rotation_period_hours;
  const meanMotion = 1 / orbitHours;
  const relative = Math.abs(spin - meanMotion);
  return relative <= 1e-10 * Math.max(Math.abs(spin), meanMotion) ? Infinity : 1 / relative;
}
function seasons(b, parent) {
  if (b.spin.tidal_lock === 'star') return 'Fixed day and night sides';
  const { seasonal } = spinObliquity(b);
  const tiltText = seasonal < 5 ? 'Negligible seasonal tilt' : seasonal > 30 ? 'Strong seasonal tilt' : 'Mild seasonal tilt';
  const orbit = b.kind === 'moon' ? parent?.orbit : b.orbit;
  const year = orbit?.period_days;
  let text = `${tiltText} (${briefNumber(seasonal)}°), ${compactDuration(year, 'day')} year`;
  if (orbit?.eccentricity > 0.05) {
    const swing = (1 + orbit.eccentricity) ** 2 / (1 - orbit.eccentricity) ** 2;
    text += `, ${briefNumber(swing)}× insolation swing`;
  }
  return text;
}
function basinSummary(basins) {
  if (!basins?.length) return null;
  const fills = basins.map(x => x.fill === 'none' ? 'unfilled' : x.fill === 'magma' ? 'lava-plains' : `${x.fill}-filled`);
  const common = fills.every(x => x === fills[0]) ? fills[0] : 'mixed-fill';
  if (basins.length === 1) return `One ${Math.round(basins[0].diameter_km).toLocaleString('en-US')} km ${common} basin`;
  const smallest = Math.min(...basins.map(x => x.diameter_km));
  const magnitude = 10 ** Math.max(0, Math.floor(Math.log10(smallest)));
  const floorDiameter = Math.floor(smallest / magnitude) * magnitude;
  const diameter = floorDiameter.toLocaleString('en-US');
  const count = basins.length === 2 ? 'Two' : basins.length === 3 ? 'Three' : basins.length === 4 ? 'Four' : `${basins.length}`;
  return `${count} major ${common} basins larger than ${diameter} km`;
}
const BELT_KINDS = {
  inner: ['Asteroid Belt', 'Leftover rock and metal where a giant planet kept a planet from forming'],
  outer: ['Kuiper Belt', 'Icy leftovers beyond the planets since the system formed; the source of its comets'],
  impact_debris: ['Impact Debris Ring', 'Ejecta from a recent giant impact, spreading along the planet\'s orbit'],
};
function beltBrief(b, system) {
  const belt = b.belt, [title, origin] = BELT_KINDS[belt.origin];
  const starName = hostLabel(b, system);
  return briefSection(title, [
    ['Origin', origin],
    ['Extent', `${briefNumber(belt.inner_au)} to ${briefNumber(belt.outer_au)} AU from ${starName}`],
    ['Total mass', `${belt.mass_kg.toExponential(3)} kg (${earthRatio(belt.mass_kg / EARTH_MASS_KG)} Earth)`],
    belt.fractional_luminosity != null ? ['Dust glow', `${belt.fractional_luminosity.toExponential(1)} of the star's light`] : null,
    ['Starlight', `${briefNumber(b.illumination.insolation_earth)} × Earth at the middle`],
    ['Temperature', `${Math.round(b.climate.surface_temperature_k - 273.15)}°C at the middle`],
    belt.age_myr != null ? ['Since the impact', elapsedYears(belt.age_myr * 1e6)] : null,
  ]);
}
const componentsOf = label => label.replace(/[()]/g, '').split('');
function stellarName(system, component) {
  const name = system.stars.find(s => s.component === component)?.name || component;
  return nameOf(system.name, name);
}
function namesOfComponents(system, components) {
  return components.map(c => stellarName(system, c)).join(' and ');
}
function hostLabel(b, system) {
  const host = b.host || system?.stars?.[0]?.component;
  return host ? namesOfComponents(system, componentsOf(host)) : 'the star';
}
function starlightText(b, system) {
  const { insolation_earth, sources } = b.illumination;
  const total = `${briefNumber(insolation_earth)} × Earth`;
  if (!sources?.length) return total;
  return `${total} total · ${sources.map(s => `${briefNumber(s.irradiance_w_m2)} W/m² from ${stellarName(system, s.component)}`).join(' · ')}`;
}
function stellarOrbitRows(star, system) {
  const rows = [];
  let part = star.component;
  for (const pair of [...(system?.pairs || [])].reverse()) {
    if (pair.primary !== part && pair.secondary !== part) continue;
    const sibling = pair.primary === part ? pair.secondary : pair.primary;
    const label = namesOfComponents(system, componentsOf(sibling));
    const geometry = `${periodText(pair.period_days * 24)} · ${briefNumber(pair.semi_major_axis_au)} AU relative orbit` +
      ` · inclination ${briefNumber(pair.inclination_deg)}° · e ${briefNumber(pair.eccentricity)}`;
    rows.push([part === star.component ? 'Shared orbit' : 'Outer orbit', `With ${label} · ${geometry}`]);
    part = pair.label;
  }
  return rows;
}

// Photopic response sampled every 50 nm. Compare blackbody lux per bolometric watt with the Sun;
// the brightness bands describe overhead light above the atmosphere, not visibility by latitude.
const VISUAL_RESPONSE = [0.0004, 0.038, 0.323, 0.995, 0.631, 0.107, 0.0041];
function visualFraction(temperature) {
  let weighted = 0;
  for (let i = 0; i < VISUAL_RESPONSE.length; i++) {
    const wavelength = 400 + 50 * i;
    const x = 1.4388e7 / (temperature * wavelength);
    weighted += VISUAL_RESPONSE[i] * x ** 4 / (wavelength * Math.expm1(x));
  }
  return weighted;
}
const SOLAR_VISUAL_FRACTION = visualFraction(5772);
function dayNightText(b, system, parent) {
  const orbit = parent ? parent.orbit : b.orbit;
  const host = b.host || system.stars[0].component;
  const components = componentsOf(host), name = hostLabel(b, system);
  const lock = b.spin.tidal_lock;
  const hours = meanSolarDayHours(b, parent);
  const day = Number.isFinite(hours) ? `Mean solar day: ${periodText(hours)}` : 'No repeating mean solar day';
  let text;
  if (lock === 'star') {
    text = components.length > 1
      ? `Tidally locked to the barycentre of ${name}; the suns move around it in the sky.`
      : `Tidally locked to ${name}; ${orbit.eccentricity >= 0.01
          ? 'fixed day and night sides on average; the star shifts near the horizon' : 'fixed day and night sides'}.`;
  } else {
    const spin = `${periodText(b.spin.rotation_period_hours)} ${spinObliquity(b).retrograde ? 'retrograde ' : ''}rotation`;
    const anchor = components.length > 1 ? ` relative to the barycentre of ${name}` :
      b.illumination.sources?.length ? ` relative to ${name}` : '';
    const resonance = b.spin.spin_orbit_ratio === 1.5 ? ' · 3:2 spin–orbit resonance' : '';
    text = `${day}${anchor} · ${spin}${resonance}.`;
    if (lock === 'parent') text = `Tidally locked; always faces ${nameOf(system.name, b.parent)}. ${text}`;
  }
  const sources = (b.illumination.sources || []).map(source => ({
    component: source.component,
    // Direct solar illuminance at Earth's orbit, per unit model irradiance.
    lux: source.irradiance_w_m2 * 93 * visualFraction(source.temperature_k) / SOLAR_VISUAL_FRACTION,
  })).sort((a, z) => z.lux - a.lux);
  if (!sources.length) return text;
  const bright = sources.filter(s => components.includes(s.component) && s.lux >= Math.max(100, 0.1 * sources[0].lux));
  if (bright.length) {
    const suns = namesOfComponents(system, bright.map(s => s.component));
    text += ` ${suns} ${bright.length === 1 ? 'defines' : 'define'} the main daylight.`;
  }
  const bands = [
    [100, Infinity, ['can provide daylight on its own', 'can each provide daylight on their own']],
    [1, 100, ['can cast twilight-level light', 'can cast twilight-level light']],
    [0.03, 1, ['can cast moonlight-level light', 'can cast moonlight-level light']],
    [1e-8, 0.03, ['is visible against a dark sky', 'are visible against a dark sky']],
  ];
  for (const [low, high, descriptions] of bands) {
    const companions = sources.filter(s => !bright.includes(s) && low <= s.lux && s.lux < high);
    if (companions.length) text += ` ${namesOfComponents(system, companions.map(s => s.component))} ${descriptions[+(companions.length > 1)]}.`;
  }
  return text;
}
function systemBrief(b, system) {
  const age = system?.age_years;
  if (b.kind === 'star') return briefSection('Stellar environment', [
    ['Spectral class', b.spectral_class], ['Temperature', `${Math.round(b.temperature_k)} K`],
    ['Luminosity', `${briefNumber(b.luminosity_solar)} × Sun`],
    ['Mass', `${b.mass_kg.toExponential(3)} kg`], ['Radius', `${briefNumber(b.radius_km)} km`],
    age != null ? ['Age', elapsedYears(age)] : null,
    ...stellarOrbitRows(b, system),
  ]);
  if (b.belt) return beltBrief(b, system);
  const c = b.climate, s = b.surface, profile = c.profile_k;
  const percent = v => `${Math.round(v * 100)}%`, celsius = k => `${Math.round(k - 273.15)}°C`;
  const km = v => `${Math.round(v).toLocaleString('en-US')} km`;
  const airless = b.atmosphere.kind === 'NONE' || !(b.atmosphere.surface_pressure_bar > 0);
  const air = AIR_NAMES[b.atmosphere.kind] || b.atmosphere.kind;
  const parent = b.parent && system?.planets?.find(p => p.name === b.parent);
  const starName = hostLabel(b, system);
  const parentName = b.parent ? nameOf(b.system, b.parent) : null;
  const spin = spinObliquity(b);
  let html = briefSection(bodyType(b), [
    ['Host', starName],
    ['Life', s?.biosphere ? 'Biosphere' : c.ocean_fraction > 0.01 ? 'Liquid surface water, no biosphere' : 'No biosphere'],
    ['Landing', b.giant ? 'No solid landing surface' :
      c.melt_fraction > 0.05 ? `Molten surface, ${percent(c.melt_fraction)} lava` : 'Solid surface'],
    b.parent ? ['Parent planet', parentName] : null,
  ]);
  html += briefSection('Environment', [
    ['Atmosphere', b.giant ? air : airless ? 'None' : `${air} · ${+b.atmosphere.surface_pressure_bar.toPrecision(2)} bar`],
    ['Temperature', b.giant ? `${celsius(c.surface_temperature_k)} at the 1-bar level` :
      `${celsius(c.surface_temperature_k)} average · ${celsius(Math.min(...profile))} to ${celsius(Math.max(...profile))} ${c.profile_axis === 'stellar_angle' ? 'night side to day side' : 'pole to equator'}`],
    !b.giant ? (() => {
      const ocean = c.ocean_fraction || 0, ice = c.ice_cover_fraction || 0, co2 = c.co2_frost_fraction || 0;
      if (ocean <= 0.005 && ice <= 0.005 && co2 <= 0.005) return ['Water & ice', 'None'];
      let iceText = '';
      if (ice > 0.005) {
        const atEnd = profile[profile.length - 1] <= profile[0];
        const region = c.profile_axis === 'latitude' ? (atEnd ? 'Polar ice caps' : 'Equatorial ice belt') :
          (atEnd ? 'Night-side ice' : 'Day-side ice');
        iceText = `${region}, ${percent(ice)} of surface`;
      }
      const parts = [ocean > 0.005 && `${percent(ocean)} liquid ocean`, iceText, co2 > 0.005 && `Seasonal CO2 frost caps to ${percent(co2)}`].filter(Boolean);
      return ['Water & ice', parts.join(' · ')];
    })() : null,
    !airless ? ['Clouds', b.sky.cloud_type === 'none' ? 'No clouds' : `${b.sky.cloud_type.replaceAll('_', ' ')} clouds, ${percent(b.sky.cloud_coverage)} cover`] : null,
    ['Starlight', starlightText(b, system)],
    ['Day & night', dayNightText(b, system, parent)],
    ['Seasons', seasons(b, parent)],
  ]);
  html += briefSection('Physical characteristics', [
    ['Mass', `${b.mass_kg.toExponential(3)} kg (${earthRatio(b.mass_kg / EARTH_MASS_KG)} Earth)`],
    ['Radius', km(b.radius_km)],
    ['Gravity', `${briefNumber(b.surface_gravity_m_s2)} m/s² (${earthRatio(b.surface_gravity_m_s2 / STANDARD_GRAVITY)}g)`],
    ['Escape speed', `${briefNumber(b.escape_velocity_km_s)} km/s`],
    ['Axial tilt', `${briefNumber(spin.axial)}° · ${spin.retrograde ? `retrograde (${briefNumber(spin.seasonal)}° seasonal tilt)` : 'prograde'}`],
    ['Orbit', `${briefNumber(b.heliocentric_distance_au)} AU from ${starName}${b.parent ? ` · ${km(b.orbit.semi_major_axis_km)} from ${parentName}` : ''}`],
  ]);
  if (s) html += briefSection('Surface survey', [
    ['Materials', Object.entries(s.materials).sort((a, z) => z[1] - a[1]).map(([k, v]) => `${k === 'sulfur' ? 'sulfur deposits' : k.replaceAll('_', ' ')} ${percent(v)}`).join(' · ')],
    ['Cratering', craterAbundance(s.crater_density)],
    basinSummary(s.basins) ? ['Large basins', basinSummary(s.basins)] : null,
    ['Surface renewal', s.resurfacing > 0.5 ? 'Active resurfacing' : s.resurfacing > 0.1 ? 'Some resurfacing' : 'Ancient, stable surface'],
  ]);
  if (b.giant) {
    const structure = b.giant.structure;
    html += briefSection('Atmospheric survey', [
      ['Structure', `${Math.round(b.giant.band_count)} broad bands · ${b.giant.vortices.length} prominent vortices`],
      ['Distinct belt', b.giant.belt_strength > 0 ? `Near ${Math.abs(Math.round(b.giant.belt_latitude_deg))}° ${b.giant.belt_latitude_deg < 0 ? 'south' : 'north'}` : 'No distinct belt'],
    ]);
    if (structure) {
      // Inside out: core, the fluid layer around it, then the atmosphere.
      const layerTop = structure.transition_depth_km >= 0.99 * b.radius_km ? null : b.radius_km - structure.transition_depth_km;
      const layer = top => `out to ${km(top)} from the centre, ${km(b.radius_km - top)} below the 1-bar level, ${briefNumber(structure.transition_pressure_gpa)} GPa`;
      html += briefSection('Interior', [
        ['Core', `${structure.core_material === 'rock' ? 'Rocky' : 'Rock and iron'}, ${km(structure.core_radius_km)} radius`],
        structure.envelope_transition === 'ionic_ocean' ? ['Ionic ocean', `Water–ammonia, ${layer(layerTop ?? b.radius_km)}`] :
          ['Metallic hydrogen', layerTop == null ? 'None; central pressure stays below the transition' : `Liquid metal, ${layer(layerTop)}`],
        ['Upper atmosphere', `${km(structure.upper_atmosphere_km)} above the 1-bar level`],
        ['Scale height', km(structure.scale_height_km)],
      ]);
    }
  }
  if (b.rings) html += briefSection('Orbital surroundings', [
    ['Rings', `${b.rings.composition} · ${km(b.rings.inner_radius_planet_radii * b.radius_km)} to ${km(b.rings.outer_radius_planet_radii * b.radius_km)} from the centre`],
  ]);
  html += briefSection('Age & history', [
    ['Age', age == null ? 'Unknown' : elapsedYears(age)],
    s?.last_global_reset_myr != null ? ['Last global surface reset', `${elapsedYears(s.last_global_reset_myr * 1e6)} ago`] : null,
  ]) + briefHistory(b.history || []);
  return html;
}
