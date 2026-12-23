// Poster mosaic (passion page): the hovered tile grows and every tile around it is resized so the grid stays packed.
// Neighbouring tiles share walls. A hover only moves walls, so there can be no holes or overlaps, even mid-animation.
(() => {
  const GROW_SMALL = 1.5, GROW_LARGE = 1.35; // size of the hovered tile
  const KEEP_SHAPE = 1, KEEP_SIZE = 0.35;    // how hard the other tiles resist cropping / resizing
  const HOVER_DELAY = 70;                    // ms the pointer must stay on a tile before it grows
  const SPEED = 110;                         // ms, smaller is snappier

  const grid = document.querySelector('.mosaic');
  if (!grid || matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  if (getComputedStyle(grid).display !== 'grid') return; // stylesheet missing or out of date: leave the page alone
  const tiles = [...grid.children];

  // Which walls exist. Each tile side (left, right, top, bottom) points at a shared wall.
  // Where four corners meet, one wall runs through and the other is split; `through[i]` picks which.
  const buildWalls = (cells, cols, rows, crossings, through) => {
    const parent = cells.flatMap((_, i) => [0, 1, 2, 3].map((s) => i * 4 + s));
    const find = (n) => { while (parent[n] !== n) n = parent[n]; return n; };
    const join = (a, b) => { parent[find(a)] = find(b); };
    const at = (c, r) => cells.findIndex((t) => c >= t.x && c < t.x + t.s && r >= t.y && r < t.y + t.s);
    for (let r = 0; r < rows; r++) for (let c = 0; c < cols; c++) {
      const t = at(c, r), right = c + 1 < cols ? at(c + 1, r) : t, below = r + 1 < rows ? at(c, r + 1) : t;
      if (right !== t) join(t * 4 + 1, right * 4);
      if (below !== t) join(t * 4 + 3, below * 4 + 2);
    }
    crossings.forEach(([nw, ne, sw], i) => (through[i] ? join(nw * 4 + 1, sw * 4 + 1) : join(nw * 4 + 3, ne * 4 + 3)));
    const ids = new Map(), rest = [], fixed = [];
    const side = parent.map((_, n) => {
      const root = find(n), t = cells[n >> 2], s = n & 3;
      if (!ids.has(root)) {
        const v = [t.x, t.x + t.s, t.y, t.y + t.s][s];
        ids.set(root, rest.length);
        rest.push(v);
        fixed.push(v === 0 || v === (s < 2 ? cols : rows));
      }
      return ids.get(root);
    });
    return { side, rest, fixed };
  };

  // Least squares: where the walls go when tile `hot` grows. Works on offsets from the resting position.
  const solve = (cells, { side, rest, fixed }, hot) => {
    const n = rest.length;
    const M = Array.from({ length: n }, () => new Float64Array(n + 1));
    const want = (terms, value, weight) => terms.forEach(([i, a]) => {
      terms.forEach(([j, b]) => { M[i][j] += weight * a * b; });
      M[i][n] += weight * a * value;
    });
    cells.forEach((t, i) => {
      const [l, r, u, d] = side.slice(i * 4, i * 4 + 4), f = 1 / t.s;
      const w = [[r, f], [l, -f]], h = [[d, f], [u, -f]];
      if (i === hot) {
        const g = (t.s > 1 ? GROW_LARGE : GROW_SMALL) - 1;
        want(w, g, 200);
        want(h, g, 200);
        return;
      }
      want([...w, [d, -f], [u, f]], 0, KEEP_SHAPE);
      want(w, 0, KEEP_SIZE);
      want(h, 0, KEEP_SIZE);
    });
    fixed.forEach((f, i) => { if (f) M[i][i] += 1e7; });
    for (let i = 0; i < n; i++) for (let k = i + 1; k < n; k++) {
      const m = M[k][i] / M[i][i];
      if (m) for (let j = i; j <= n; j++) M[k][j] -= m * M[i][j];
    }
    const x = new Float64Array(n);
    for (let i = n - 1; i >= 0; i--) {
      let v = M[i][n];
      for (let j = i + 1; j < n; j++) v -= M[i][j] * x[j];
      x[i] = v / M[i][i];
    }
    return rest.map((v, i) => (fixed[i] ? v : v + x[i]));
  };

  // How bad a layout looks: cropped tiles, tiny tiles, and tiles other than the hovered one growing
  const badness = (cells, walls, pos, hot) => cells.reduce((sum, t, i) => {
    if (i === hot) return sum;
    const [l, r, u, d] = walls.side.slice(i * 4, i * 4 + 4).map((w) => pos[w]);
    const w = (r - l) / t.s, h = (d - u) / t.s;
    if (w < 0.3 || h < 0.3) return sum + 100;
    return sum + Math.log(w / h) ** 2 + 2 * Math.max(0, w * h - 1) ** 2 + 4 * Math.max(0, 0.55 - Math.min(w, h));
  }, 0);

  let cells, walls, layouts, unitX, unitY, gap;
  const cache = {};

  // Read the resting layout from CSS, then work out the grown layout for every tile (once per column count)
  const measure = () => {
    const css = getComputedStyle(grid);
    const cols = css.gridTemplateColumns.split(' ').length, rows = css.gridTemplateRows.split(' ').length;
    gap = parseFloat(css.columnGap) || 0;
    const box = grid.getBoundingClientRect();
    unitX = (box.width + gap) / cols;
    unitY = (box.height + gap) / rows;
    if (!cache[cols]) {
      const c = tiles.map((t) => ({
        x: Math.round(t.offsetLeft / unitX),
        y: Math.round(t.offsetTop / unitY),
        s: Math.round((t.offsetWidth + gap) / unitX),
      }));
      const at = (x, y) => c.findIndex((t) => x >= t.x && x < t.x + t.s && y >= t.y && y < t.y + t.s);
      const crossings = [];
      for (let y = 1; y < rows; y++) for (let x = 1; x < cols; x++) {
        const four = [at(x - 1, y - 1), at(x, y - 1), at(x - 1, y), at(x, y)];
        if (new Set(four).size === 4) crossings.push(four);
      }
      const evaluate = (through) => {
        const w = buildWalls(c, cols, rows, crossings, through);
        const l = c.map((_, i) => solve(c, w, i));
        return { walls: w, layouts: l, score: l.reduce((s, p, i) => s + badness(c, w, p, i), 0) };
      };
      const through = crossings.map(() => true);
      let best = evaluate(through);
      for (let improved = true, pass = 0; improved && pass < 3; pass++) {
        improved = false;
        through.forEach((_, i) => {
          through[i] = !through[i];
          const next = evaluate(through);
          if (next.score < best.score - 1e-9) { best = next; improved = true; } else through[i] = !through[i];
        });
      }
      cache[cols] = { cells: c, ...best };
    }
    ({ cells, walls, layouts } = cache[cols]);
  };

  let active = -1, pos = null, target = null, frame = 0, last = 0;

  const release = () => {
    cancelAnimationFrame(frame);
    frame = 0; active = -1; pos = null;
    grid.style.height = '';
    grid.classList.remove('is-live');
    tiles.forEach((t) => { t.style.cssText = ''; });
  };

  // Walls sit in the middle of the gaps; each tile is inset by half a gap (the grid's outer edge has none)
  const draw = () => tiles.forEach((t, i) => {
    const [l, r, u, d] = walls.side.slice(i * 4, i * 4 + 4).map((w) => pos[w]);
    t.style.cssText = `position:absolute;left:${l * unitX}px;top:${u * unitY}px;` +
      `width:${(r - l) * unitX - gap}px;height:${(d - u) * unitY - gap}px`;
  });

  const step = (now) => {
    // Only compare frame times with each other. A frame's time can be earlier than performance.now(),
    // which would make the step negative and run the animation backwards.
    const elapsed = last ? Math.min(50, Math.max(0, now - last)) : 16;
    const ease = 1 - Math.exp(-elapsed / SPEED);
    last = now;
    let moving = 0;
    pos = pos.map((v, i) => {
      const gapLeft = target[i] - v;
      moving = Math.max(moving, Math.abs(gapLeft));
      return v + gapLeft * ease;
    });
    if (moving < 0.0008) {
      if (active < 0) { release(); return; }
      pos = [...target];
      frame = 0;
      draw();
      return;
    }
    draw();
    frame = requestAnimationFrame(step);
  };

  const focusTile = (i) => {
    if (i === active || (i < 0 && !pos)) return;
    if (!pos) {
      measure();
      grid.style.height = `${grid.getBoundingClientRect().height}px`;
      // Stops being a CSS grid while tiles are placed by hand: Firefox would add the grid offset on top of ours
      grid.classList.add('is-live');
      pos = [...walls.rest];
      draw(); // same frame as the switch, so the tiles are never unplaced
    }
    active = i;
    target = i < 0 ? walls.rest : layouts[i];
    if (!frame) { last = 0; frame = requestAnimationFrame(step); }
  };

  // Pick the tile under the pointer from where the tiles are settling, not from their mid-animation positions,
  // and only when the pointer really moved over the grid: tiles sliding under a still pointer change nothing.
  let seenX = -1, seenY = -1, pickedX = 0, pickedY = 0, next = -1, timer = 0;
  const tileAtPointer = () => {
    const x = (seenX + gap / 2) / unitX, y = (seenY + gap / 2) / unitY;
    const at = active < 0 ? walls.rest : target;
    return cells.findIndex((_, n) => {
      const [l, r, u, d] = walls.side.slice(n * 4, n * 4 + 4).map((w) => at[w]);
      return x >= l && x < r && y >= u && y < d;
    });
  };
  const cancel = () => { clearTimeout(timer); next = -1; };
  const track = (ev) => {
    if (ev.pointerType !== 'mouse') return;
    if (!pos) measure();
    const box = grid.getBoundingClientRect();
    const px = ev.clientX - box.left, py = ev.clientY - box.top;
    if (active >= 0 && Math.hypot(px - seenX, py - seenY) < 1) return;
    seenX = px; seenY = py;
    const i = tileAtPointer();
    if (i === active) { cancel(); return; }
    // Ignore a few px of jitter right after a switch, in case the new tile grew away from the pointer
    if (i < 0 || i === next || (active >= 0 && Math.hypot(px - pickedX, py - pickedY) < 12)) return;
    // Wait a moment, so tiles the pointer only crosses don't grow over the one it is heading for
    cancel();
    next = i;
    timer = setTimeout(() => {
      next = -1;
      pickedX = seenX; pickedY = seenY;
      focusTile(i);
    }, HOVER_DELAY);
  };
  // Work the layouts out ahead of time so the first hover doesn't stall
  const warmUp = () => { if (!pos) measure(); };
  if (window.requestIdleCallback) requestIdleCallback(warmUp, { timeout: 2000 }); else setTimeout(warmUp, 300);

  grid.addEventListener('pointerover', track);
  grid.addEventListener('pointermove', track);
  grid.addEventListener('pointerleave', () => { cancel(); focusTile(-1); });
  grid.addEventListener('focusin', (ev) => {
    const t = ev.target.closest('.mosaic-tile');
    if (t && t.matches(':focus-visible')) focusTile(tiles.indexOf(t));
  });
  grid.addEventListener('focusout', () => focusTile(-1));
  let width = innerWidth;
  addEventListener('resize', () => { if (innerWidth !== width) { width = innerWidth; cancel(); if (pos) release(); } });
})();
