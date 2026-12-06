// Run in the loaded sandbox's page context (browser evaluate). Uses its real renderer and data.
(() => {
  let checked = 0;
  for (const system of systems) {
    const originals = system.planets.flatMap(planet => [planet, ...planet.moons]);
    for (const original of originals) {
      const body = allBodies.find(body => body.system === system.name && body.name === original.name);
      if (!body || body.sky !== original.sky) throw Error(`${original.name}: atmospheric sky overwritten`);
      if (body.galaxy !== system.galaxy) throw Error(`${original.name}: wrong galactic backdrop`);
      const backdrop = skyUniforms(body, DEFAULT_KNOBS, 1);
      if (![backdrop.uStars, backdrop.uNeb, ...backdrop.cNebA].every(Number.isFinite)) {
        throw Error(`${original.name}: invalid backdrop uniforms`);
      }
      checked++;
    }
  }
  const earth = allBodies.find(body => body.system === 'Sol System' && body.name === 'Earth');
  if (!earth || earth.sky.cloud_type !== 'water' || earth.sky.cloud_coverage <= 0) {
    throw Error('Earth must retain water clouds');
  }
  const { U } = interpret(earth, DEFAULT_KNOBS, 0);
  if (!(U.uCloudCov > 0 && U.uCloudAlpha > 0)) throw Error('Earth clouds absent from renderer');
  if (document.body.textContent.includes('undefined undefined')) throw Error('Undefined sky readout');
  return { checked, earthCloudCoverage: earth.sky.cloud_coverage };
})();
