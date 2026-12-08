// Evaluate in system-browser.html after opening a generated system.
(() => {
  if (!current || current.source !== 'generated') throw Error('Select a generated system first');
  const actual = catalogFacts(currentSystem);
  const fields = ['planet_count', 'total_bodies', 'variety', 'habitable_worlds', 'asteroid_belt',
    'opaque_rings', 'captured_moons', 'molten_worlds'];
  for (const field of fields) {
    if (current[field] !== actual[field]) throw Error(`Stale ${field}: picker has ${current[field]}, model has ${actual[field]}`);
  }
  const expectedCards = allBodies.filter(body => body.system === currentSystem.name).length;
  const renderedCards = document.querySelectorAll('#worlds .world').length;
  if (renderedCards !== expectedCards) throw Error(`Rendered ${renderedCards} of ${expectedCards} world cards`);
  return { system: currentSystem.name, planets: actual.planet_count, bodies: actual.total_bodies, cards: renderedCards };
})();
