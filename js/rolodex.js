// Turns the project rolodex: flip to a neighbouring card, then open its page at the same scroll position.
// Without JavaScript, or with reduced motion, the tabs and knobs are ordinary links.
(() => {
  const rolo = document.querySelector('.rolo');
  if (!rolo) return;
  const KEY = 'rolodex-scroll';
  const cards = [...rolo.querySelectorAll('.rolo-card')];
  const depth = (card, k) => card.style.setProperty('--k', k);
  const calm = matchMedia('(prefers-reduced-motion: reduce)');

  let from = null;
  try { from = sessionStorage.getItem(KEY); sessionStorage.removeItem(KEY); } catch { /* storage blocked */ }

  if (from !== null) {
    // Arrived by turning a card: pick up exactly where the last page left off
    scrollTo({ top: +from, behavior: 'instant' });
  } else if (!calm.matches && 'IntersectionObserver' in window) {
    // First visit: deal the front card once the deck comes into view
    rolo.classList.add('is-waiting');
    const seen = new IntersectionObserver(([e]) => {
      if (!e.isIntersecting) return;
      seen.disconnect();
      rolo.classList.replace('is-waiting', 'is-dealt');
      setTimeout(() => rolo.classList.remove('is-dealt'), 900);
    }, { threshold: 0.15 });
    seen.observe(rolo);
  }

  rolo.addEventListener('click', (ev) => {
    const link = ev.target.closest('a');
    if (!link || ev.button || ev.metaKey || ev.ctrlKey || ev.shiftKey || ev.altKey) return;
    if (rolo.classList.contains('is-turning')) return ev.preventDefault();
    try { sessionStorage.setItem(KEY, String(scrollY)); } catch { /* the page just opens at the top */ }
    if (calm.matches) return;
    ev.preventDefault();
    const card = cards.find((c) => c.dataset.page === link.getAttribute('href'));
    card.classList.add('is-coming');
    rolo.classList.remove('is-waiting', 'is-dealt');
    const back = link.dataset.turn === 'prev';
    rolo.classList.add('is-turning', back ? 'turn-prev' : 'turn-next');
    // Everything else in the stack shuffles along by one
    cards.forEach((c, k) => depth(c, c === card ? 0 : Math.max(0, k + (back ? 1 : -1))));
    setTimeout(() => { location.href = link.href; }, back ? 700 : 630);
  });

  // Coming back with the browser's Back button restores the page mid-turn: reset it
  addEventListener('pageshow', (ev) => {
    if (!ev.persisted) return;
    rolo.classList.remove('is-turning', 'turn-next', 'turn-prev');
    cards.forEach((c, k) => { c.classList.remove('is-coming'); depth(c, k); });
    try { sessionStorage.removeItem(KEY); } catch { /* nothing stored */ }
  });
})();
