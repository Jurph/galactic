// Run in System Browser with Proxima Cen b selected. Exercise the visible brief and mean-day edge cases.
(() => {
  function expect(condition, message) { if (!condition) throw Error(message); }
  const prox = allBodies.find(b => b.name === 'Proxima Cen b');
  const sys = systems.find(s => s.name === prox.system);
  const brief = document.getElementById('brief').innerText;
  expect(brief.includes('× Earth total') && brief.includes('W/m² from Proxima Centauri'), 'Missing total or component flux');
  expect(brief.includes('Tidally locked to Proxima Centauri') && brief.includes('visible against a dark sky'), 'Missing Proxima daylight or visual companion description');
  const earth = allBodies.find(b => b.name === 'Earth');
  const venus = allBodies.find(b => b.name === 'Venus');
  const mercury = allBodies.find(b => b.name === 'Mercury');
  const moon = allBodies.find(b => b.name === 'Luna');
  expect(Math.abs(meanSolarDayHours(earth) - 24) < 0.01, 'Earth’s solar day should be 24 hours');
  expect(Math.abs(meanSolarDayHours(venus) / 24 - 116.75) < 0.1, 'Venus’s retrograde solar day should be about 117 days');
  expect(Math.abs(meanSolarDayHours(mercury) / 24 - 175.94) < 0.1, 'Mercury’s 3:2 resonance should give a 176-day solar day');
  expect(Math.abs(meanSolarDayHours(moon, earth) / 24 - 29.53) < 0.1, 'Lunar daylight follows the 29.53-day synodic month, not the lock period');

  const sources = prox.illumination.sources.map(s => ({ ...s, irradiance_w_m2: { A: 4, B: 1200, C: 1e-6 }[s.component] }));
  const year = 3.235;
  const close = { ...prox, host: 'B', orbit: { ...prox.orbit, period_days: year },
    spin: { ...prox.spin, tidal_lock: 'none', rotation_period_hours: 24 / (1 / 82 + 1 / year) },
    illumination: { ...prox.illumination, sources } };
  const aboutB = dayNightText(close, sys);
  expect(aboutB.includes('Mean solar day: 82 days relative to alpha Cen B') &&
    aboutB.includes('alpha Cen A can provide daylight on its own'), aboutB);
  const aboutAB = dayNightText({ ...close, host: 'AB', spin: { ...close.spin, tidal_lock: 'star' } }, sys);
  expect(aboutAB.includes('Tidally locked to the barycentre') && !aboutAB.includes('fixed day and night sides'), aboutAB);

  const rows = stellarOrbitRows(sys.stars[0], sys);
  expect(rows.length === 2 && rows[0][1].includes('79.762 years') && rows[1][1].includes('547,000 years'), 'The star card should distinguish the inner and outer orbit');
  return 'Earth, Venus, Mercury, Moon, 82-day binary, circumbinary lock, and stellar hierarchy';
})();
