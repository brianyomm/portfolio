// Site behaviour: scroll reveals, scroll-linked motion, looping videos, lightbox. No dependencies.
(() => {
  const calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const all = (s) => [...document.querySelectorAll(s)];

  // Reveal once on first view (states live in site.css)
  const seen = new IntersectionObserver((entries) => {
    for (const e of entries) if (e.isIntersecting) { e.target.classList.add('is-in'); seen.unobserve(e.target); }
  });
  all('[data-reveal]').forEach((el) => seen.observe(el));

  // Looping videos: nothing downloads until they're near the viewport; pause when out of view
  const near = new IntersectionObserver((entries) => {
    for (const { target: v, isIntersecting } of entries) isIntersecting ? v.play().catch(() => {}) : v.pause();
  }, { rootMargin: '200px' });
  all('video[data-loop]').forEach((v) => (calm ? (v.controls = true) : near.observe(v)));

  // Scroll-linked transforms
  if (!calm) {
    const clamp = (n) => Math.min(1, Math.max(0, n));
    // p: 0 as the element enters the viewport, 1 as it leaves. page: whole-page progress.
    const fx = {
      marquee: (p) => `translateX(${-100 * p}%)`,
      grow: (p) => {
        const t = clamp(p / 0.36);
        return t === 1 ? '' : `translateY(${179 * (1 - t)}px) scale(${0.65 + 0.35 * t})`;
      },
      'drop-in': (_, page) => `translateY(${400 * (1 - clamp(page / 0.17))}%)`,
      'drop-end': (_, page) => `translateY(${400 * (1 - clamp((page - 0.79) / 0.17))}%)`,
    };
    const items = all('[data-fx]').flatMap((el) => {
      const run = fx[el.dataset.fx.split(' ')[0]];
      return run ? [{ el, run }] : [];
    });
    const spinners = all('[data-fx~="spin"]');
    let max = 1, queued = false, lastY = scrollY, dir = 0;

    const draw = () => {
      queued = false;
      const y = scrollY, vh = innerHeight;
      for (const i of items) {
        const t = i.run(clamp((y + vh - i.top) / (vh + i.height)), y / max);
        if (t !== i.last) i.el.style.transform = i.last = t;
      }
      const d = Math.sign(y - lastY);
      if (d && d !== dir) {
        dir = d;
        spinners.forEach((s) => s.animate({ rotate: ['0deg', `${-180 * d}deg`] }, { duration: 500 }));
      }
      lastY = y;
    };
    const measure = () => {
      items.forEach((i) => { i.el.style.transform = i.last = ''; });
      for (const i of items) {
        const r = i.el.getBoundingClientRect();
        i.top = r.top + scrollY;
        i.height = r.height;
      }
      max = Math.max(1, document.documentElement.scrollHeight - innerHeight);
      draw();
    };
    if (items.length || spinners.length) {
      new ResizeObserver(measure).observe(document.body);
      addEventListener('scroll', () => {
        if (!queued) { queued = true; requestAnimationFrame(draw); }
      }, { passive: true });
    }
    all('[data-fx~="pop"]').forEach((el) => el.addEventListener('click', () =>
      el.animate({ scale: [1, 0.75, 1.12, 0.96, 1] }, { duration: 700, easing: 'ease-out' })));
  }

  // Lightbox (without JS it's a plain link to the image)
  all('a[data-lightbox]').forEach((a) => a.addEventListener('click', (ev) => {
    ev.preventDefault();
    const box = document.createElement('dialog');
    box.className = 'lightbox';
    box.setAttribute('aria-label', 'Enlarged image, click to close');
    const img = new Image();
    img.src = a.href;
    img.alt = a.querySelector('img')?.alt || '';
    box.append(img);
    box.addEventListener('click', () => box.close());
    box.addEventListener('close', () => box.replaceWith());
    document.body.append(box);
    box.showModal();
  }));
})();
