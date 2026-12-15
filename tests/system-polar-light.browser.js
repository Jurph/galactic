// Evaluate on a loaded Sol System map in system-view.html.
(() => {
  const previous = { ...cam }, previousDrawn = drawn;
  const earth = planets.find(p => p.name === 'Earth');
  const saturn = planets.find(p => p.name === 'Saturn');
  if (!earth || !saturn?.rings) throw Error('Load the Sol System map first');
  const samples = [];
  try {
    // From this position the camera passes directly over the sprite near 87°, before it reaches
    // the system's pole. The sprite's local azimuth reverses, but its screen up must not.
    Object.assign(cam, { yaw: 0, dist: 10, target: [0, 0, 0] });
    const pos = [0.5, 0, 0];
    for (const body of [earth, saturn]) {
      let previousLight;
      for (const pitch of [86, 87, 88, 89, 90]) {
        cam.pitch = rad(pitch);
        const cv = camera(), sprite = project(cv, pos), sun = project(cv, [0, 0, 0]);
        drawSprite(body, pos, cv);
        const light = gl.getUniform(gl.getParameter(gl.CURRENT_PROGRAM), loc('uL'));
        // WebGL Y points up; the map canvas Y points down.
        const sunward = (sun.x - sprite.x) * light[0] - (sun.y - sprite.y) * light[1];
        if (!Number.isFinite(sunward) || sunward <= 0 || (previousLight && dot(light, previousLight) < 0.99)) {
          throw Error(`${body.name} points away from the star or flips at ${pitch}°: ${Array.from(light)}`);
        }
        samples.push([body.name, pitch, light[1]]);
        previousLight = light;
      }
    }
  } finally {
    Object.assign(cam, previous);
    drawn = previousDrawn;
    drawMap();
  }
  return samples;
})();
