// Evaluate in system-browser.html with a loaded system containing a rocky planet.
(() => {
  const body = bodies.find(b => b.kind === 'planet' && b.surface && !b.belt && !b.giant);
  if (!body) throw Error('This check needs a rocky planet');
  const K = { ...DEFAULT_KNOBS, colorMode: 0, dither: 0 };
  const w = 240, h = 240;
  function column(annual, coldest, frostPoint, iceCover, season) {
    const climate = { ...body.climate, profile_axis: 'latitude', profile_k: [annual, annual],
      profile_coldest_k: [coldest, coldest], co2_frost_point_k: frostPoint,
      ice_cover_fraction: iceCover, ice_line_k: annual, ocean_fraction: 0 };
    const spin = { ...body.spin, axial_tilt_deg: 15 };
    const illumination = { ...body.illumination, subsolar_latitude_deg: season };
    renderBody({ ...body, climate, spin, illumination }, w, h, { bg: 0, hours: 0, K });
    const flat = { uSea: 1, uAmb: 1, uLightCol: [1, 1, 1], uExposure: 1, uAtmo: 0, uCloudCov: 0,
      uBasinN: 0, uRingOut: 0, uInk: 0, uShell: 0, uRot: new Float32Array([1, 0, 0, 0, 1, 0, 0, 0, 1]) };
    for (const [key, value] of Object.entries(flat)) setUniform(key, value);
    gl.drawArrays(gl.TRIANGLES, 0, 3);
    const px = new Uint8Array(81 * 4);
    gl.readPixels(w / 2, h / 2 - 40, 1, 81, gl.RGBA, gl.UNSIGNED_BYTE, px);
    return px.filter((_, i) => i % 4 === 0);
  }
  const southWinter = column(235, 220, 229, 0, 15);
  const northWinter = column(235, 220, 229, 0, -15);
  const maxStep = Math.max(...southWinter.slice(1).map((v, i) => Math.abs(v - southWinter[i])));
  if (maxStep > 16) throw Error(`Seasonal frost draws a ${maxStep}-level equatorial step`);
  if (southWinter[0] < southWinter[80] + 30 || northWinter[80] < northWinter[0] + 30) {
    throw Error('Seasonal frost is not stronger in the winter hemisphere');
  }
  const perennial = column(220, 215, 229, 0, 15);
  if (perennial[80] < southWinter[80] + 30) throw Error('Perennial frost is missing from the summer hemisphere');
  const frozen = column(229, 229, null, 1, 15);
  const dry = column(229, 229, null, 0, 15);
  if (frozen[40] < dry[40] + 60) throw Error('Global water ice vanished at the rounded ice line');
  return { maxStep, frozenCenter: frozen[40], dryCenter: dry[40] };
})();
