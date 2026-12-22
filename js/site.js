// Site behaviour: scroll reveals, scroll-linked motion, looping videos, poster mosaic, lightbox. No dependencies.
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

  // Poster mosaic: the hovered (or keyboard-focused) tile grows and the tiles around it shrink to make room.
  // Neighbours only ever shrink inside their own cell, so nothing overlaps and the hover target can't flicker.
  all('.mosaic').forEach((grid) => {
    if (matchMedia('(prefers-reduced-motion: reduce)').matches) return;
    const tiles = [...grid.children];
    let active = null;

    const reset = () => {
      active = null;
      tiles.forEach((t) => { t.style.transform = ''; t.classList.remove('is-active'); });
    };

    const focusTile = (tile) => {
      if (tile === active) return;
      active = tile;
      const W = grid.clientWidth, H = grid.clientHeight;
      const gap = parseFloat(getComputedStyle(grid).columnGap) || 0;
      // offset* ignores transforms, so these are always the resting boxes
      const box = (t) => ({ x: t.offsetLeft, y: t.offsetTop, w: t.offsetWidth, h: t.offsetHeight });
      const small = box(tiles.find((t) => !t.classList.contains('mosaic-lg')));
      const a = box(tile);

      // Growth in small-tile units: 0.7 split over both sides, or 0.42 on one side at the grid's edge
      const room = (pos, size, total) => {
        const start = pos > 2, end = pos + size < total - 2;
        return start && end ? 0.7 : start || end ? 0.42 : 0;
      };
      const k = 1 + Math.min(room(a.x, a.w, W) * small.w / a.w, room(a.y, a.h, H) * small.h / a.h);
      const place = (pos, size, total) =>
        Math.max(0, Math.min(total - size * k, pos - size * (k - 1) / 2));
      const big = { x: place(a.x, a.w, W), y: place(a.y, a.h, H), w: a.w * k, h: a.h * k };

      tiles.forEach((t) => {
        t.classList.toggle('is-active', t === tile);
        if (t === tile) {
          t.style.transform = `translate(${big.x - a.x}px, ${big.y - a.y}px) scale(${k})`;
          return;
        }
        const b = box(t);
        // Space left beside the grown tile on each axis, on the side this tile sits
        const fit = (pos, size, aPos, aSize, bigPos, bigSize) =>
          pos >= aPos + aSize ? { s: (pos + size - bigPos - bigSize - gap) / size, far: 1 }
          : pos + size <= aPos ? { s: (bigPos - gap - pos) / size, far: 0 }
          : { s: 0, far: (pos + size / 2 - aPos) / aSize };
        const fx = fit(b.x, b.w, a.x, a.w, big.x, big.w);
        const fy = fit(b.y, b.h, a.y, a.h, big.y, big.h);
        const s = Math.min(1, Math.max(fx.s, fy.s));
        if (s > 0.999) { t.style.transform = ''; return; }
        // Shrink towards the side away from the grown tile
        const ox = Math.min(1, Math.max(0, fx.far)), oy = Math.min(1, Math.max(0, fy.far));
        t.style.transform = `translate(${b.w * (1 - s) * ox}px, ${b.h * (1 - s) * oy}px) scale(${s})`;
      });
    };

    const tileOf = (ev) => ev.target.closest('.mosaic-tile');
    grid.addEventListener('pointerover', (ev) => {
      const t = tileOf(ev);
      if (t && ev.pointerType === 'mouse') focusTile(t);
    });
    grid.addEventListener('pointerleave', reset);
    grid.addEventListener('focusin', (ev) => {
      const t = tileOf(ev);
      if (t && t.matches(':focus-visible')) focusTile(t);
    });
    grid.addEventListener('focusout', reset);
    addEventListener('resize', reset);
  });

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
