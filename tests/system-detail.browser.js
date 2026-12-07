// Evaluate in system-view.html with a body detail card open, once per phosphor palette.
(() => {
  const term = document.getElementById('term');
  const style = getComputedStyle(term);
  const expected = getComputedStyle(document.getElementById('browserCardLink')).color;
  if (style.color !== expected) throw Error('Detail text does not use the selected phosphor colour');
  if (!['pre', 'pre-wrap', 'break-spaces'].includes(style.whiteSpace)) {
    throw Error('Detail rows and dotted column alignment collapse');
  }
  if (style.position !== 'relative') throw Error('Scanlines escape the detail text panel');
  if (!term.textContent.includes('\n') || !term.textContent.includes('CLASS')) {
    throw Error('Open a populated detail card before running this check');
  }
  if (!term.textContent.includes('AXIAL TILT')) throw Error('Body detail omits axial tilt');
  return { colour: style.color, whitespace: style.whiteSpace, position: style.position };
})();
