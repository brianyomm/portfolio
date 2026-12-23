// The Rolling Stones room: a small 360° viewer. Nothing loads until the visitor opens it.
// Without this script or WebGL, the page keeps the still image.
(function () {
  var room = document.querySelector('.nr-room');
  if (!room) return;
  var probe = document.createElement('canvas').getContext('webgl');
  if (!probe || probe.getParameter(probe.MAX_TEXTURE_SIZE) < 4096) return;

  // yaw and pitch are the opening direction in degrees; yaw 0 is the middle of the image.
  // The still in the page is the overview's opening direction, so the swap is seamless.
  var SPOTS = [
    { name: 'Whole room', file: 'room-overview.webp', yaw: -92, pitch: -7 },
    { name: 'Stage', file: 'room-stage.webp', yaw: 0, pitch: 0 },
    { name: 'Instruments', file: 'room-instruments.webp', yaw: 38, pitch: -6 },
    { name: 'Posters', file: 'room-posters.webp', yaw: 8, pitch: 7 }
  ];
  var FOV = 74; // vertical, so every screen shape crops the sides, like the still
  var RAD = Math.PI / 180;
  var calm = window.matchMedia('(prefers-reduced-motion: reduce)');

  var frame = room.querySelector('.nr-room-frame');
  var view = el('div', 'nr-room-view');
  var start = el('button', 'nr-room-start', 'Look around');
  var status = el('p', 'nr-room-status');
  var spots = el('div', 'nr-room-spots');
  status.setAttribute('role', 'status');
  spots.setAttribute('role', 'group');
  spots.setAttribute('aria-label', 'Where to stand in the room');
  start.type = 'button';
  start.addEventListener('click', function () { open(0, true); });
  var buttons = SPOTS.map(function (spot, i) {
    var b = el('button', '', spot.name);
    b.type = 'button';
    b.setAttribute('aria-pressed', 'false');
    b.addEventListener('click', function () { open(i); });
    spots.append(b);
    return b;
  });
  frame.append(view, start, status);
  frame.after(spots);

  var canvas, gl, uniforms, image, request = 0, queued = false;
  var yaw = 0, pitch = 0, spinX = 0, spinY = 0, drag = null;

  function el(tag, className, text) {
    var node = document.createElement(tag);
    if (className) node.className = className;
    if (text) node.textContent = text;
    return node;
  }

  function open(i, focus) {
    var id = ++request; // a later choice wins over a slower, earlier one
    var spot = SPOTS[i], next = new Image();
    status.textContent = 'Loading…';
    next.src = 'images/nextretail/' + spot.file;
    next.decode().then(function () {
      if (id !== request) return;
      if (!canvas) setUp();
      image = next;
      yaw = spot.yaw;
      pitch = spot.pitch;
      spinX = spinY = 0;
      upload();
      resize();
      start.remove();
      view.setAttribute('aria-label', '360° view: ' + spot.name + '. Use the arrow keys to look around.');
      buttons.forEach(function (b, n) { b.setAttribute('aria-pressed', String(n === i)); });
      status.textContent = 'Drag to look around';
      if (focus) view.focus({ preventScroll: true });
    }).catch(function () {
      if (id === request) status.textContent = 'That view didn’t load. Try again.';
    });
  }

  function setUp() {
    canvas = el('canvas');
    gl = canvas.getContext('webgl', { antialias: false });
    if (!gl) { canvas = null; throw new Error('No WebGL'); }
    build();
    view.append(canvas);
    view.tabIndex = 0;
    view.setAttribute('role', 'application');
    canvas.addEventListener('webglcontextlost', function (e) { e.preventDefault(); });
    canvas.addEventListener('webglcontextrestored', function () { build(); upload(); resize(); });
    if ('ResizeObserver' in window) new ResizeObserver(resize).observe(view);
    else window.addEventListener('resize', resize);

    view.addEventListener('pointerdown', function (e) {
      if (!e.isPrimary || e.button) return;
      drag = { x: e.clientX, y: e.clientY, t: e.timeStamp };
      spinX = spinY = 0;
      view.setPointerCapture(e.pointerId);
    });
    view.addEventListener('pointermove', function (e) {
      if (!drag || !e.isPrimary) return;
      var scale = FOV / view.clientHeight;
      var dx = (drag.x - e.clientX) * scale, dy = (e.clientY - drag.y) * scale;
      var ms = Math.max(e.timeStamp - drag.t, 1);
      spinX = Math.max(-3, Math.min(3, dx / ms * 16)); // degrees per frame, capped so a flick can't whirl
      spinY = Math.max(-3, Math.min(3, dy / ms * 16));
      drag = { x: e.clientX, y: e.clientY, t: e.timeStamp };
      turn(dx, dy);
    });
    view.addEventListener('pointerup', function (e) {
      if (!drag) return;
      // Coast to a stop, unless the pointer was already resting or motion is unwelcome.
      if (calm.matches || e.timeStamp - drag.t > 60) spinX = spinY = 0;
      drag = null;
      status.textContent = '';
      draw();
    });
    view.addEventListener('pointercancel', function () { drag = null; spinX = spinY = 0; });
    view.addEventListener('keydown', function (e) {
      var step = { ArrowLeft: [-6, 0], ArrowRight: [6, 0], ArrowUp: [0, 6], ArrowDown: [0, -6] }[e.key];
      if (!step || e.altKey || e.ctrlKey || e.metaKey) return;
      e.preventDefault();
      status.textContent = '';
      spinX = spinY = 0;
      turn(step[0], step[1]);
    });
  }

  function build() {
    var program = gl.createProgram();
    [[gl.VERTEX_SHADER,
      'attribute vec2 p; varying vec2 v; void main() { v = p; gl_Position = vec4(p, 0., 1.); }'],
    [gl.FRAGMENT_SHADER,
      'precision highp float; varying vec2 v; uniform sampler2D map; uniform vec2 lens, look;' +
      'void main() {' +
      '  vec3 d = normalize(vec3(v * lens, -1.));' +
      '  float c = cos(look.y), s = sin(look.y);' +
      '  d = vec3(d.x, d.y * c - d.z * s, d.y * s + d.z * c);' +
      '  float lon = atan(d.x, -d.z) + look.x;' +
      '  gl_FragColor = texture2D(map, vec2(fract(.5 + lon / 6.2831853), .5 - asin(clamp(d.y, -1., 1.)) / 3.1415927));' +
      '}']].forEach(function (part) {
      var shader = gl.createShader(part[0]);
      gl.shaderSource(shader, part[1]);
      gl.compileShader(shader);
      gl.attachShader(program, shader);
    });
    gl.linkProgram(program);
    gl.useProgram(program);
    gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer());
    gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW);
    var p = gl.getAttribLocation(program, 'p');
    gl.enableVertexAttribArray(p);
    gl.vertexAttribPointer(p, 2, gl.FLOAT, false, 0, 0);
    uniforms = { lens: gl.getUniformLocation(program, 'lens'), look: gl.getUniformLocation(program, 'look') };
    gl.bindTexture(gl.TEXTURE_2D, gl.createTexture());
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR); // no mipmaps: they show a seam
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.REPEAT);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
  }

  function upload() {
    if (image) gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGB, gl.RGB, gl.UNSIGNED_BYTE, image);
  }

  function resize() {
    var ratio = Math.min(window.devicePixelRatio || 1, 2);
    canvas.width = Math.round(view.clientWidth * ratio);
    canvas.height = Math.round(view.clientHeight * ratio);
    gl.viewport(0, 0, canvas.width, canvas.height);
    paint(); // now, not next frame: setting the size clears the canvas
  }

  function turn(dx, dy) {
    yaw = (yaw + dx) % 360;
    pitch = Math.max(-80, Math.min(80, pitch + dy));
    draw();
  }

  function draw() {
    if (queued) return;
    queued = true;
    requestAnimationFrame(function () {
      queued = false;
      paint();
      if (drag || Math.abs(spinX) + Math.abs(spinY) < 0.02) return;
      spinX *= 0.93;
      spinY *= 0.93;
      turn(spinX, spinY);
    });
  }

  function paint() {
    var t = Math.tan(FOV * RAD / 2);
    gl.uniform2f(uniforms.lens, t * canvas.width / canvas.height, t);
    gl.uniform2f(uniforms.look, yaw * RAD, pitch * RAD);
    gl.drawArrays(gl.TRIANGLES, 0, 3);
  }
})();
