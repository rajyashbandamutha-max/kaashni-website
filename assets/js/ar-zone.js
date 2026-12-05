/* Sekkei AR Zone — Sekkei systems in 3D, built from code (no model files).
   Drag to turn, pinch or scroll to zoom, shuffle sizes, glass and finishes,
   or put the model over your own camera picture. The camera picture never leaves the device. */
const VIEWERS = [...document.querySelectorAll('[data-arz]')];
const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;

const KINDS = {
  telescopic: { name: 'Telescopic sliding wall', line: 'Genesis', desc: 'Three or four panels hung from the top that stack to one side, with no track on the floor.' },
  synchro: { name: 'Synchro sliding doors', line: 'Genesis', desc: 'Two leaves that part from the centre together, like a lift door.' },
  slidefold: { name: 'Slide and fold', line: 'Genesis', desc: 'Slim leaves that fold away to one side to open a whole wall.' },
  single: { name: 'Single sliding door', line: 'Genesis', desc: 'One panel that glides on a top track past a fixed glass.' },
  shutters: { name: 'Profile shutters', line: 'Matrix', desc: 'Slim aluminium-framed cabinet shutters with glass or fabric inserts and a profile handle.' },
  cabin: { name: 'Office cabin', line: 'Axiom', desc: 'A glass and aluminium cabin with a sliding door, which can be taken down and rebuilt.' },
  wardrobe: { name: 'Sliding wardrobe', line: 'Origin', desc: 'Top-hung sliding shutters on two tracks, all in one finish.' },
};
const FINISHES = [['Black', 0x1d1d1f, .45], ['Champagne', 0xc2ab84, .3], ['Brushed gold', 0xc49a4a, .28], ['Coffee brown', 0x4a3426, .4], ['Rose gold', 0xc99a86, .3], ['Silver', 0xbfc3c8, .25]];
const GLASSES = ['Clear', 'Frosted', 'Fluted', 'Bronze tint', 'Loom fabric', 'Filament'];
const pick = a => a[Math.floor(Math.random() * a.length)];
const rnd = (a, b, step = 50) => Math.round((a + Math.random() * (b - a)) / step) * step;

const io = new IntersectionObserver(es => es.forEach(en => {
  if (en.isIntersecting) { io.unobserve(en.target); boot(en.target); }
}), { rootMargin: '300px 0px' });
VIEWERS.forEach(v => io.observe(v));

async function boot(root) {
  const loadMsg = root.querySelector('.arz__load');
  let THREE, OrbitControls, RoomEnvironment;
  try {
    THREE = await import('three');
    ({ OrbitControls } = await import('three/addons/controls/OrbitControls.js'));
    ({ RoomEnvironment } = await import('three/addons/environments/RoomEnvironment.js'));
  } catch (e) {
    if (loadMsg) loadMsg.textContent = '3D could not load here. Try again, or open the AR Zone on sekkei.in.';
    console.warn('AR Zone', e); return;
  }
  const view = root.querySelector('.arz__view');
  const canvas = view.querySelector('canvas');
  const video = view.querySelector('video');
  const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: true, preserveDrawingBuffer: false });
  renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure = 1.05;
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = THREE.PCFSoftShadowMap;

  const scene = new THREE.Scene();
  const pmrem = new THREE.PMREMGenerator(renderer);
  scene.environment = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;

  const camera = new THREE.PerspectiveCamera(38, 1, 0.05, 60);
  camera.position.set(3.2, 1.8, 5.2);
  const controls = new OrbitControls(camera, canvas);
  controls.enableDamping = true; controls.dampingFactor = 0.08;
  controls.minDistance = 2; controls.maxDistance = 11;
  controls.maxPolarAngle = Math.PI * 0.49;
  controls.target.set(0, 1.15, 0);
  controls.autoRotate = !reduce; controls.autoRotateSpeed = 0.6;

  scene.add(new THREE.HemisphereLight(0xffffff, 0xd9d2c6, 0.9));
  const sun = new THREE.DirectionalLight(0xffffff, 1.6);
  sun.position.set(3, 6, 4); sun.castShadow = true;
  sun.shadow.mapSize.set(1024, 1024); sun.shadow.camera.left = -4; sun.shadow.camera.right = 4; sun.shadow.camera.top = 4; sun.shadow.camera.bottom = -4; sun.shadow.radius = 6; sun.shadow.bias = -0.0005;
  scene.add(sun);
  const ground = new THREE.Mesh(new THREE.PlaneGeometry(30, 30), new THREE.ShadowMaterial({ opacity: 0.2 }));
  ground.rotation.x = -Math.PI / 2; ground.receiveShadow = true; scene.add(ground);
  const grid = new THREE.GridHelper(12, 24, 0xcfcfd4, 0xe3e3e8); grid.position.y = 0.001; grid.material.transparent = true; grid.material.opacity = 0.55; scene.add(grid);

  /* ---------- materials ---------- */
  const texCache = {};
  function canvasTex(key, draw, rep = [1, 1]) {
    if (texCache[key]) return texCache[key];
    const c = document.createElement('canvas'); c.width = c.height = 256;
    draw(c.getContext('2d'), 256);
    const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(...rep); t.anisotropy = 4;
    return (texCache[key] = t);
  }
  const fluteTex = () => canvasTex('flute', (g, s) => { g.fillStyle = '#d9e6ea'; g.fillRect(0, 0, s, s); for (let x = 0; x < s; x += 16) { const gr = g.createLinearGradient(x, 0, x + 16, 0); gr.addColorStop(0, '#ffffff'); gr.addColorStop(.5, '#b7c9cf'); gr.addColorStop(1, '#ffffff'); g.fillStyle = gr; g.fillRect(x, 0, 16, s); } }, [6, 1]);
  const loomTex = () => canvasTex('loom', (g, s) => { g.fillStyle = '#cdb9a0'; g.fillRect(0, 0, s, s); g.globalAlpha = .55; for (let i = 0; i < s; i += 8) { g.fillStyle = i % 16 ? '#8c7258' : '#efe3d2'; g.fillRect(i, 0, 4, s); g.fillRect(0, i, s, 3); } }, [3, 5]);
  const filTex = () => canvasTex('fil', (g, s) => { g.fillStyle = '#efe9e0'; g.fillRect(0, 0, s, s); g.strokeStyle = '#b8693a'; g.lineWidth = 2; for (let i = 0; i < 10; i++) { g.beginPath(); for (let y = 0; y <= s; y += 8) { const x = 12 + i * 24 + 6 * Math.sin(y / 30 + i); y ? g.lineTo(x, y) : g.moveTo(x, y); } g.stroke(); } }, [2, 3]);
  function glassMat(type) {
    const base = { metalness: 0, roughness: 0.05, transparent: true, side: THREE.DoubleSide, depthWrite: false, envMapIntensity: 1.4 };
    switch (type) {
      case 'Frosted': return new THREE.MeshPhysicalMaterial({ ...base, color: 0xf4f6f7, roughness: 0.6, opacity: 0.62 });
      case 'Fluted': return new THREE.MeshPhysicalMaterial({ ...base, color: 0xffffff, map: fluteTex(), opacity: 0.55 });
      case 'Bronze tint': return new THREE.MeshPhysicalMaterial({ ...base, color: 0x5a3e2b, opacity: 0.5 });
      case 'Loom fabric': return new THREE.MeshPhysicalMaterial({ ...base, color: 0xffffff, map: loomTex(), opacity: 0.88, roughness: 0.3 });
      case 'Filament': return new THREE.MeshPhysicalMaterial({ ...base, color: 0xffffff, map: filTex(), opacity: 0.8, roughness: 0.2 });
      default: return new THREE.MeshPhysicalMaterial({ ...base, color: 0xd5e8ec, opacity: 0.22 });
    }
  }
  const frameMat = f => new THREE.MeshStandardMaterial({ color: f[1], metalness: 0.85, roughness: f[2], envMapIntensity: 1.2 });
  const boardMat = new THREE.MeshStandardMaterial({ color: 0xeee8df, roughness: 0.75 });
  const darkMat = new THREE.MeshStandardMaterial({ color: 0x2b2b2e, roughness: 0.6 });

  function box(w, h, d, mat, x = 0, y = 0, z = 0) {
    const m = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), mat); m.position.set(x, y, z); m.castShadow = true; m.receiveShadow = true; return m;
  }
  /* a framed panel, origin at its bottom-left corner */
  function panel(w, h, cfg, opts = {}) {
    const g = new THREE.Group(), fm = cfg.fm, p = opts.profile || 0.035, d = 0.04;
    g.add(box(w, p, d, fm, w / 2, p / 2, 0), box(w, p, d, fm, w / 2, h - p / 2, 0), box(p, h, d, fm, p / 2, h / 2, 0), box(p, h, d, fm, w - p / 2, h / 2, 0));
    const gl = new THREE.Mesh(new THREE.PlaneGeometry(w - p * 1.4, h - p * 1.4), cfg.gm); gl.position.set(w / 2, h / 2, 0); gl.renderOrder = 2; g.add(gl);
    if (opts.bars) opts.bars.forEach(f => g.add(box(w - p, p * .6, d * .8, fm, w / 2, h * f, 0)));
    if (opts.handle) g.add(box(0.022, Math.min(0.9, h * .45), 0.03, fm, opts.handle === 'left' ? p + 0.04 : w - p - 0.04, h * .5, d * .75));
    return g;
  }

  /* ---------- the systems ---------- */
  function build(kind, cfg) {
    const g = new THREE.Group(); const anim = []; const W = cfg.w / 1000, H = cfg.h / 1000;
    const track = (z, w = W) => g.add(box(w + 0.06, 0.06, 0.09, cfg.fm, 0, H + 0.03, z));
    if (kind === 'telescopic' || kind === 'synchro' || kind === 'single') {
      const n = kind === 'single' ? 2 : 4, pw = W / n + 0.02;
      track(0.06);
      for (let i = 0; i < n; i++) {
        const p = panel(pw, H, cfg, { handle: kind === 'single' && i === 1 ? 'left' : null, bars: cfg.bars });
        const x0 = -W / 2 + i * (W / n) - 0.01;
        let z = 0, dx = 0;
        if (kind === 'telescopic') { z = (n - 1 - i) * 0.05; dx = i < n - 1 ? (n - 1 - i) * (W / n) : 0; }
        if (kind === 'synchro') { const mid = i === 1 || i === 2; z = mid ? 0.05 : 0; dx = i === 1 ? -(W / n) : i === 2 ? W / n : 0; }
        if (kind === 'single') { z = i === 1 ? 0.05 : 0; dx = i === 1 ? -(W / n) * .96 : 0; }
        p.position.set(x0, 0, z); g.add(p);
        anim.push(t => { p.position.x = x0 + dx * t; });
      }
    }
    if (kind === 'slidefold') {
      const n = 4, pw = W / n; track(0);
      const leaves = [...Array(n)].map(() => { const p = panel(pw, H, cfg, { bars: cfg.bars }); g.add(p); return p; });
      anim.push(t => {
        const a = t * 1.35; let x = -W / 2, z = 0;
        leaves.forEach((p, i) => {
          const th = i % 2 ? -a : a;
          p.position.set(x, 0, z); p.rotation.y = th;
          x += pw * Math.cos(th); z -= pw * Math.sin(th);
        });
      });
    }
    if (kind === 'shutters') {
      const n = Math.max(2, Math.round(W / 0.5)), sw = W / n, D = 0.55;
      g.add(box(W, 0.02, D, boardMat, 0, 0.11, -D / 2), box(W, 0.02, D, boardMat, 0, H - 0.01, -D / 2), box(0.02, H, D, boardMat, -W / 2, H / 2, -D / 2), box(0.02, H, D, boardMat, W / 2, H / 2, -D / 2), box(W, H, 0.02, boardMat, 0, H / 2, -D));
      g.add(box(W, 0.1, D - 0.04, darkMat, 0, 0.05, -D / 2 + 0.02));
      [0.35, 0.6, 0.82].forEach(f => g.add(box(W - 0.04, 0.02, D - 0.04, boardMat, 0, H * f, -D / 2)));
      for (let i = 0; i < n; i++) {
        const left = i % 2 === 0, hinge = new THREE.Group();
        hinge.position.set(-W / 2 + (left ? i : i + 1) * sw, 0.12, 0.02); g.add(hinge);
        const p = panel(sw - 0.006, H - 0.13, cfg, { handle: left ? 'right' : 'left', profile: 0.025 });
        p.position.x = left ? 0.003 : -(sw - 0.003); hinge.add(p);
        anim.push(t => { hinge.rotation.y = (left ? -1 : 1) * t * 1.75 * Math.min(1, Math.max(0, t * 1.4 - i * 0.08)); });
      }
    }
    if (kind === 'cabin') {
      const D = 2.2, fm = cfg.fm, pw = W / 4;
      [0, 1, 2].forEach(i => { const p = panel(pw, H, { ...cfg, gm: cfg.band }, {}); p.position.set(-W / 2 + i * pw, 0, 0); g.add(p); });
      const door = panel(pw, H, { ...cfg, gm: cfg.band }, { handle: 'left' }); door.position.set(W / 2 - pw, 0, 0.06); g.add(door);
      anim.push(t => { door.position.x = W / 2 - pw - pw * 0.95 * t; });
      [-1, 1].forEach(s => { for (let k = 0; k < 2; k++) { const p = panel(D / 2, H, { ...cfg, gm: cfg.band }, {}); p.rotation.y = Math.PI / 2; p.position.set(s * W / 2, 0, -k * D / 2); g.add(p); } });
      g.add(box(W + 0.04, 0.05, 0.12, fm, 0, H + 0.025, 0.03));
      g.add(box(1.3, 0.04, 0.65, new THREE.MeshStandardMaterial({ color: 0xd9c7ad, roughness: 0.5 }), 0, 0.74, -1.3), box(0.04, 0.72, 0.6, darkMat, -0.62, 0.36, -1.3), box(0.04, 0.72, 0.6, darkMat, 0.62, 0.36, -1.3));
    }
    if (kind === 'wardrobe') {
      const D = 0.62, n = 3, sw = W / n + 0.03;
      g.add(box(W, H, 0.02, boardMat, 0, H / 2, -D), box(0.02, H, D, boardMat, -W / 2, H / 2, -D / 2), box(0.02, H, D, boardMat, W / 2, H / 2, -D / 2), box(W, 0.02, D, boardMat, 0, H, -D / 2), box(W, 0.06, D, darkMat, 0, 0.03, -D / 2));
      g.add(box(W - 0.06, 0.025, 0.025, cfg.fm, 0, H * 0.78, -D / 2));
      const cols = [0xc7b9a6, 0x3d4552, 0xe9e4da, 0x8c6b52, 0x2d2d30, 0xa9b7c0, 0xd8cbb8, 0x5f6a58];
      for (let x = -W / 2 + 0.12; x < W / 2 - 0.12; x += 0.09) g.add(box(0.06, H * 0.38, 0.44, new THREE.MeshStandardMaterial({ color: pick(cols), roughness: 0.9 }), x, H * 0.78 - H * 0.2, -D / 2));
      g.add(box(W - 0.04, 0.02, D - 0.06, boardMat, 0, H * 0.3, -D / 2));
      track(0.05, W);
      for (let i = 0; i < n; i++) {
        const p = panel(sw, H - 0.08, cfg, { bars: cfg.bars || [0.33, 0.66], profile: 0.03 });
        const x0 = -W / 2 + i * (W / n) - 0.015, z = i === 1 ? 0.07 : 0.02; p.position.set(x0, 0.06, z); g.add(p);
        anim.push(t => { p.position.x = x0 + (i === 1 ? -(W / n) * Math.min(1, t * 2) : i === 2 ? -(W / n) * Math.max(0, t * 2 - 1) : 0); });
      }
    }
    g.traverse(o => { if (o.isMesh && o.material.transparent) o.castShadow = false; });
    return { group: g, anim };
  }

  /* ---------- state and UI ---------- */
  const ui = k => root.querySelector(`[data-arz-${k}]`);
  const chips = [...(root.closest('.arz') || root).querySelectorAll('[data-kind]')];
  let current = null, playing = !reduce, t0 = performance.now(), cam = null;

  function config(kind) {
    const finish = pick(FINISHES), glass = pick(GLASSES);
    const ranges = { telescopic: [2400, 4200, 2400, 3000], synchro: [1800, 3200, 2100, 2800], slidefold: [2400, 4000, 2100, 2700], single: [1500, 2400, 2100, 2700], shutters: [900, 1800, 1800, 2300], cabin: [2400, 3600, 2400, 2700], wardrobe: [1800, 2700, 2200, 2700] }[kind];
    const w = rnd(ranges[0], ranges[1]), h = rnd(ranges[2], ranges[3]);
    const fm = frameMat(finish), gm = glassMat(glass);
    const band = glass === 'Clear' ? glassMat('Frosted') : gm;
    const bars = Math.random() < 0.35 && kind !== 'cabin' ? [0.5] : null;
    return { kind, w, h, finish: finish[0], glass, fm, gm, band, bars };
  }
  function describe(c) {
    const count = { telescopic: '3 + 1 panels', synchro: '2 + 2 panels', slidefold: '4 leaves', single: '1 + 1 panels', shutters: `${Math.max(2, Math.round(c.w / 500))} shutters`, cabin: 'cabin with sliding door', wardrobe: '3 shutters' }[c.kind];
    return `${count} · ${c.w} × ${c.h} mm · ${c.finish} profile · ${c.glass} glass`;
  }
  function show(kind) {
    if (kind === 'surprise') kind = pick(Object.keys(KINDS));
    if (current) { scene.remove(current.group); current.group.traverse(o => { if (o.isMesh) o.geometry.dispose(); }); }
    const c = config(kind);
    current = build(kind, c); current.cfg = c;
    const W = c.w / 1000;
    current.group.position.x = 0; scene.add(current.group);
    controls.target.set(0, c.h / 2000, kind === 'cabin' ? -0.8 : -0.1);
    const dist = Math.max(W, c.h / 1000) * 1.7 + 1.2;
    camera.position.set(dist * 0.55, c.h / 1000 * 0.75 + 0.4, dist);
    ui('line').textContent = `Sekkei ${KINDS[kind].line}`;
    ui('name').textContent = KINDS[kind].name;
    ui('desc').textContent = KINDS[kind].desc;
    ui('cfg').textContent = describe(c);
    chips.forEach(ch => ch.setAttribute('aria-pressed', ch.dataset.kind === kind));
    t0 = performance.now();
  }
  chips.forEach(ch => ch.addEventListener('click', () => show(ch.dataset.kind)));
  ui('shuffle')?.addEventListener('click', () => show(current?.cfg.kind || 'surprise'));
  const pauseBtn = ui('pause');
  pauseBtn?.addEventListener('click', () => {
    playing = !playing; controls.autoRotate = playing && !cam;
    pauseBtn.textContent = playing ? 'Pause movement' : 'Play movement';
  });
  const camBtn = ui('camera'), note = ui('note');
  camBtn?.addEventListener('click', async () => {
    if (cam) { cam.getTracks().forEach(t => t.stop()); cam = null; video.srcObject = null; view.classList.remove('is-cam'); grid.visible = true; camBtn.textContent = 'See it in your room'; controls.autoRotate = playing; return; }
    try {
      cam = await navigator.mediaDevices.getUserMedia({ video: { facingMode: { ideal: 'environment' } }, audio: false });
      video.srcObject = cam; await video.play();
      view.classList.add('is-cam'); grid.visible = false; controls.autoRotate = false; camBtn.textContent = 'Stop camera';
      view.scrollIntoView({ behavior: reduce ? 'auto' : 'smooth', block: 'center' });
    } catch (e) {
      if (note) note.textContent = 'The camera could not open. Allow camera access in your browser, or try on your phone.';
    }
  });

  function resize() {
    const r = view.getBoundingClientRect();
    renderer.setSize(r.width, r.height, false);
    camera.aspect = r.width / Math.max(1, r.height); camera.updateProjectionMatrix();
  }
  new ResizeObserver(resize).observe(view); resize();

  let visible = true;
  new IntersectionObserver(es => { visible = es[0].isIntersecting; if (visible) loop(); }).observe(view);
  let raf = 0;
  function loop() {
    cancelAnimationFrame(raf);
    if (!visible) return;
    raf = requestAnimationFrame(loop);
    if (current && playing) {
      const s = ((performance.now() - t0) / 7000) % 1; // 7 s cycle: closed, open, hold, close
      const tt = s < .15 ? 0 : s < .45 ? (s - .15) / .3 : s < .65 ? 1 : s < .95 ? 1 - (s - .65) / .3 : 0;
      const e = tt < .5 ? 4 * tt * tt * tt : 1 - Math.pow(-2 * tt + 2, 3) / 2;
      current.anim.forEach(f => f(e)); current.posed = true;
    } else if (current && !current.posed) { current.anim.forEach(f => f(0.55)); current.posed = true; }
    controls.update();
    renderer.render(scene, camera);
  }
  show(root.dataset.arz || 'telescopic');
  loadMsg?.remove();
  view.classList.add('is-ready');
  loop();
}
