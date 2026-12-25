/* Filter the project list by status. A button for a status that no listed project has stays hidden. */
(function () {
  'use strict';
  const bar = document.querySelector('.project-filter');
  if (!bar) return;
  const cards = Array.from(document.querySelectorAll('.project-card'));
  const buttons = Array.from(bar.querySelectorAll('button'));
  buttons.forEach(b => {
    const f = b.dataset.filter;
    b.hidden = !!f && !cards.some(c => c.dataset.state === f);
    b.addEventListener('click', () => {
      buttons.forEach(x => x.setAttribute('aria-pressed', x === b ? 'true' : 'false'));
      cards.forEach(c => { c.hidden = !!f && c.dataset.state !== f; });
      document.querySelectorAll('.project-group').forEach(g => { g.hidden = !g.querySelector('.project-card:not([hidden])'); });
    });
  });
  bar.hidden = false;
})();
