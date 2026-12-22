// 3D hero scenes. Source for js/hero.js; rebuild with `npm run build`.
// Scene data (heroes/<name>.bin): a JSON header followed by quantized vertex/index buffers.
import {
  BackSide, BufferAttribute, BufferGeometry, DoubleSide, Group, LineSegments, LinearFilter,
  Mesh, NoColorSpace, PerspectiveCamera, Scene, ShaderMaterial, TextureLoader, Vector2, WebGLRenderer,
} from 'three';

const TAU = Math.PI * 2;
const ease = (t) => (t < 0.5 ? 2 * t * t : 1 - 2 * (1 - t) ** 2);
const pingPong = (s, period) => { const t = (s / period) % 1; return ease(t < 0.5 ? t * 2 : 2 - t * 2); };

// How each named group moves (s = seconds)
const motion = {
  'by-logo-frame': (o, s) => { o.rotation.y = 0.189 - TAU * ease((s / 10) % 1); },
  Paddle: (o, s) => { o.rotation.y = 0.16 - TAU * ease((s / 10) % 1); },
  'Color Chips': (o, s) => { o.position.y = -698.3 - 48 * pingPong(s, 8); },
  Ball: (o, s) => { o.position.y = -593.8 - 119.8 * pingPong(s, 4); },
};

// n.w picks the finish: 0 solid, 1 toon wood/rubber, 2 car paint, 3 flat, 4 lettering
const solid = () => new ShaderMaterial({
  side: DoubleSide,
  transparent: true,
  vertexShader: `
    attribute vec4 n; attribute vec4 c;
    varying vec3 vN; varying vec3 vV; varying vec4 vC; varying float vK;
    void main() {
      vec4 p = modelViewMatrix * vec4(position, 1.);
      vN = normalMatrix * n.xyz; vV = -p.xyz; vC = c; vK = n.w;
      gl_Position = projectionMatrix * p;
    }`,
  fragmentShader: `
    varying vec3 vN; varying vec3 vV; varying vec4 vC; varying float vK;
    void main() {
      vec3 N = normalize(vN), V = normalize(vV);
      if (dot(N, V) < 0.) N = -N;
      vec3 L = normalize(vec3(.65, .35, .75));
      float d = max(dot(N, L), 0.), f = dot(N, V);
      float s = pow(max(dot(N, normalize(L + V)), 0.), 40.);
      vec3 col = vC.rgb;
      if (vK < .5) col *= .9 + .13 * d;
      else if (vK < 1.5) col *= .62 + .46 * d;
      else if (vK < 2.5) col = col * (.38 + .75 * d) + s * .35 + pow(1. - f, 4.) * .12;
      else if (vK > 3.5) col *= .45 + .65 * f;
      gl_FragColor = vec4(col, vC.a);
    }`,
});

// Black silhouette: back faces pushed outwards by a constant number of pixels
const outline = (res) => new ShaderMaterial({
  side: BackSide,
  uniforms: { res },
  vertexShader: `
    attribute vec4 e; uniform vec2 res;
    void main() {
      vec4 p = projectionMatrix * modelViewMatrix * vec4(position, 1.);
      vec2 d = (projectionMatrix * vec4(normalMatrix * e.xyz, 0.)).xy;
      p.xy += normalize(d + 1e-5) * e.w * 5. / res * p.w;
      gl_Position = p;
    }`,
  fragmentShader: 'void main() { gl_FragColor = vec4(.05, .05, .05, 1.); }',
});

const edges = () => new ShaderMaterial({
  vertexShader: 'void main() { gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); gl_Position.z -= .0004 * gl_Position.w; }',
  fragmentShader: 'void main() { gl_FragColor = vec4(.087, .087, .087, 1.); }',
});

const picture = (map, alpha) => new ShaderMaterial({
  transparent: true,
  side: DoubleSide,
  depthWrite: false,
  uniforms: { map: { value: map }, a: { value: alpha } },
  vertexShader: 'varying vec2 u; void main() { u = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }',
  fragmentShader: 'uniform sampler2D map; uniform float a; varying vec2 u; void main() { gl_FragColor = texture2D(map, u); gl_FragColor.a *= a; }',
});

const base = new URL('../heroes/', import.meta.url);

async function load(name, res) {
  const buf = await (await fetch(new URL(`${name}.bin`, base))).arrayBuffer();
  const size = new DataView(buf).getUint32(0, true);
  const head = JSON.parse(new TextDecoder().decode(new Uint8Array(buf, 4, size)));
  const view = (T, [at, length]) => new T(buf, 4 + size + at, length);

  const scene = new Scene();
  const groups = {};
  const materials = { solid: solid(), outline: outline(res), edges: edges() };

  for (const [key, g] of Object.entries(head.groups)) {
    const node = groups[key] = new Group();
    if (g.m) {
      node.position.fromArray(g.m.pos);
      node.rotation.fromArray(g.m.rot);
      node.scale.fromArray(g.m.scale);
    }
    const attrs = {
      position: new BufferAttribute(view(Int16Array, g.p), 3, true),
      n: new BufferAttribute(Float32Array.from(view(Int8Array, g.n), (v, i) => (i % 4 === 3 ? v : v / 127)), 4),
      c: new BufferAttribute(view(Uint8Array, g.c), 4, true),
      e: new BufferAttribute(view(Int8Array, g.e), 4, true),
    };
    const part = (range, Type, material) => {
      if (!range[1]) return;
      const geometry = new BufferGeometry();
      for (const a in attrs) geometry.setAttribute(a, attrs[a]);
      geometry.setIndex(new BufferAttribute(view(g.u32 ? Uint32Array : Uint16Array, range), 1));
      const mesh = new Type(geometry, material);
      mesh.scale.setScalar(g.s);
      mesh.frustumCulled = false;
      node.add(mesh);
    };
    part(g.i, Mesh, materials.solid);
    part(g.o, Mesh, materials.outline);
    part(g.l, LineSegments, materials.edges);
    scene.add(node);
  }

  const loader = new TextureLoader();
  await Promise.all(head.planes.map(async (p) => {
    const map = await loader.loadAsync(new URL(p.img, base).href);
    map.colorSpace = NoColorSpace;
    map.minFilter = LinearFilter;
    map.generateMipmaps = false;
    const geometry = new BufferGeometry();
    geometry.setAttribute('position', new BufferAttribute(Float32Array.from(p.p), 3));
    geometry.setAttribute('uv', new BufferAttribute(Float32Array.from(p.uv), 2));
    geometry.setIndex(p.ix);
    const mesh = new Mesh(geometry, picture(map, p.a));
    mesh.renderOrder = p.img.includes('-bg') ? -1 : 1;
    (groups[p.g] || scene).add(mesh);
  }));

  return { scene, moving: Object.entries(motion).filter(([k]) => groups[k]).map(([k, fn]) => (s) => fn(groups[k], s)) };
}

async function start(canvas) {
  const res = { value: new Vector2(1, 1) };
  const renderer = new WebGLRenderer({ canvas, alpha: true, antialias: true, powerPreference: 'low-power' });
  const { scene, moving } = await load(canvas.dataset.hero, res);
  const camera = new PerspectiveCamera(45, 1, 500, 12000);
  const calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const aim = new Vector2(), tilt = new Vector2();
  let time = 0, last = 0;

  const render = (now = 0) => {
    // Clamp the step so the scene resumes where it paused instead of jumping
    const dt = Math.min(0.1, (now - last) / 1000);
    last = now;
    time += dt;
    moving.forEach((move) => move(time));
    tilt.lerp(aim, 1 - Math.exp(-8 * dt));
    // Orbit the camera a few degrees with the pointer
    camera.position.set(-17 + Math.sin(tilt.x) * 4718, -37 + Math.sin(tilt.y) * 4718, Math.cos(tilt.x) * Math.cos(tilt.y) * 4718);
    camera.lookAt(-17, -37, 0);
    renderer.render(scene, camera);
  };

  new ResizeObserver(() => {
    const { clientWidth: w, clientHeight: h } = canvas.parentElement;
    if (!w || !h) return;
    renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
    renderer.setSize(w, h, false);
    res.value.set(w, h);
    camera.aspect = w / h;
    camera.updateProjectionMatrix();
    render(last);
  }).observe(canvas.parentElement);

  canvas.parentElement.classList.add('is-live');
  if (calm) return;

  // Only animate while on screen (requestAnimationFrame already stops in hidden tabs)
  new IntersectionObserver(([e]) => renderer.setAnimationLoop(e.isIntersecting ? render : null)).observe(canvas);

  if (matchMedia('(hover: hover)').matches) {
    canvas.addEventListener('pointermove', (ev) => {
      const r = canvas.getBoundingClientRect();
      const max = 3 * Math.PI / 180;
      aim.set(-((ev.clientX - r.left) / r.width * 2 - 1) * max, ((ev.clientY - r.top) / r.height * 2 - 1) * max);
    });
    canvas.addEventListener('pointerleave', () => aim.set(0, 0));
  }
}

// If WebGL is unavailable the poster image simply stays visible
document.querySelectorAll('canvas[data-hero]').forEach((c) => start(c).catch((e) => console.warn('3D hero unavailable:', e.message)));
