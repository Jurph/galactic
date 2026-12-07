// Evaluate in system-browser.html. Loads the reported systems through the real API and exercises the
// reconnaissance brief and renderer interpretation used by the visible UI.
(async () => {
  async function load(code) {
    const response = await fetch('/api/system/' + encodeURIComponent(code));
    const system = await response.json();
    if (!response.ok) throw Error(system.error || response.statusText);
    addSystem(system);
    return {
      system,
      bodies: allBodies.filter(body => body.system === system.name),
    };
  }
  function body(loaded, name) {
    const found = loaded.bodies.find(candidate => candidate.name === name);
    if (!found) throw Error(`${name}: body not found`);
    return found;
  }
  function matricesDiffer(left, right) {
    return left.some((value, index) => Math.abs(value - right[index]) > 1e-5);
  }

  const hannoverSystem = await load('GX 827-3+4-52');
  const hannover = body(hannoverSystem, 'GX 827-3+4-52 h');
  const parent = hannoverSystem.system.planets.find(candidate => candidate.name === hannover.parent);
  const seasonText = seasons(hannover, parent);
  if (!seasonText.startsWith('Negligible seasonal tilt')) {
    throw Error(`New Hannover: retrograde obliquity misclassified as ${seasonText}`);
  }
  const brief = systemBrief(hannover, hannoverSystem.system);
  if (!brief.includes('<td>Axial tilt</td>') || !brief.includes('retrograde')) {
    throw Error('New Hannover: numeric axial tilt and rotation sense are absent from the brief');
  }
  const thalassa = body(hannoverSystem, 'GX 827-3+4-52 g II');
  const thalassaBrief = systemBrief(thalassa, hannoverSystem.system);
  if (!thalassaBrief.includes('<td>Surface expression</td>') || !thalassaBrief.includes('sulfur deposits')) {
    throw Error('Thalassa: visual sulfur expression is presented as bulk or dissolved composition');
  }
  const siderealHours = hannover.spin.rotation_period_hours;
  const orbitHours = hannover.orbit.period_days * 24;
  const expectedSolarDays = 1 / (1 / siderealHours + 1 / orbitHours) / 24;
  if (!solarDay(hannover, parent).startsWith(compactDuration(expectedSolarDays, 'day'))) {
    throw Error(`New Hannover: retrograde solar day uses the prograde frequency`);
  }

  const frozenSystem = await load('GX 826-3+3-39');
  const frozen = body(frozenSystem, 'GX 826-3+3-39 g');
  const frozenUniforms = interpret(frozen, DEFAULT_KNOBS, 0).U;
  if (frozen.climate.ocean_fraction !== 0 || frozenUniforms.uLiquid !== 0) {
    throw Error('GX 826-3+3-39 g: renderer exposes liquid water absent from the climate');
  }

  const slowSystem = await load('GX 828-2+5-25');
  for (const name of ['GX 828-2+5-25 f', 'GX 828-2+5-25 g']) {
    const slow = body(slowSystem, name);
    const start = viewGeometry(slow, DEFAULT_KNOBS, 0).rot;
    const quarterTurn = viewGeometry(slow, DEFAULT_KNOBS, slow.spin.rotation_period_hours / 4).rot;
    if (!matricesDiffer(start, quarterTurn)) throw Error(`${name}: free rotation is not rendered`);
  }

  const lockedSystem = await load('GX 829-3+1-55');
  const locked = body(lockedSystem, 'GX 829-3+1-55 c');
  const lockedStart = viewGeometry(locked, DEFAULT_KNOBS, 0).rot;
  const lockedLater = viewGeometry(locked, DEFAULT_KNOBS, locked.spin.rotation_period_hours / 4).rot;
  if (matricesDiffer(lockedStart, lockedLater)) {
    throw Error('GX 829-3+1-55 c: star-locked body no longer keeps one face toward its star');
  }

  return {
    hannoverSeason: seasonText,
    hannoverSolarDay: solarDay(hannover, parent),
    frozenLiquidUniform: frozenUniforms.uLiquid,
    rotations: 'two free rotators move; one star-locked body stays fixed',
  };
})();
