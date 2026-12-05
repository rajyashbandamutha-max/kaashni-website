/* Sekkei aluminium profiles in 3D: a cross-section that extrudes and turns as you scroll.
   Pick a profile and a finish; everything is built in code with three.js. */
const root = document.querySelector('[data-profile3d]');
if (root) {
  const io = new IntersectionObserver(es => { if (es[0].isIntersecting) { io.disconnect(); boot(); } }, { rootMargin: '400px 0px' });
  io.observe(root);
}

// sections in millimetres, drawn for illustration
const PROFILES = {
  frame: { name: 'Shutter frame', size: '22 × 40 mm', outer: [[0, 0], [22, 0], [22, 36], [19, 40], [16, 40], [16, 10], [8, 10], [8, 40], [3, 40], [0, 37]], holes: [] },
  post: { name: 'Partition post', size: '45 × 45 mm', outer: [[0, 0], [45, 0], [45, 18], [41, 18], [41, 27], [45, 27], [45, 45], [0, 45], [0, 27], [4, 27], [4, 18], [0, 18]], holes: [[[9, 9], [36, 9], [36, 36], [9, 36]]] },
  handle: { name: 'Slim handle', size: '16 × 45 mm', outer: [[0, 0], [16, 0], [16, 45], [2, 45], [0, 43], [0, 38], [10, 38], [10, 7], [0, 7], [0, 2], [2, 0]], holes: [] },
  track: { name: 'Telescopic top track', size: '120 × 45 mm', outer: [[0, 45], [120, 45], [120, 0], [111, 0], [111, 30], [84, 30], [84, 0], [76, 0], [76, 30], [44, 30], [44, 0], [36, 0], [36, 30], [9, 30], [9, 0], [0, 0]], holes: [] },
};
const FINISHES = {
  black: ['Matte black', 0x1f1f21, .55, .9], champagne: ['Champagne', 0xc6ae86, .3, 1], gold: ['Brushed gold', 0xc9a24a, .32, 1],
  rose: ['Rose gold', 0xcf9f8c, .3, 1], coffee: ['Coffee brown', 0x4a3426, .45, .95], silver: ['Silver', 0xc9cdd2, .26, 1],
  oak: ['Light wood grain', 0xc39a6b, .6, .1, 'wood'], walnut: ['Dark wood grain', 0x5e3f2a, .55, .1, 'wood'],
};

async function boot() {
  let THREE, RoomEnvironment;
  try {
    THREE = await import('three');
    ({ RoomEnvironment } = await import('three/addons/environments/RoomEnvironment.js'));
  } catch (e) { root.classList.add('is-fallback'); return; }
  const canvas = root.querySelector('canvas'), box = canvas.parentElement;
  const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: true });
  renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 1.1;
  const scene = new THREE.Scene();
  scene.environment = new THREE.PMREMGenerator(renderer).fromScene(new RoomEnvironment(), 0.03).texture;
  const camera = new THREE.PerspectiveCamera(30, 1, .1, 100);
  camera.position.set(0, .3, 10);
  const key = new THREE.DirectionalLight(0xffffff, 2.2); key.position.set(4, 6, 8); scene.add(key);
  const rim = new THREE.DirectionalLight(0xfff1d6, 1.4); rim.position.set(-6, 2, -4); scene.add(rim);
  scene.add(new THREE.AmbientLight(0xffffff, .6));
  const fill = new THREE.DirectionalLight(0xffffff, 1.2); fill.position.set(-3, -2, 9); scene.add(fill);

  const woodTex = (dark) => {
    const c = document.createElement('canvas'); c.width = 512; c.height = 64; const g = c.getContext('2d');
    g.fillStyle = dark ? '#5e3f2a' : '#c39a6b'; g.fillRect(0, 0, 512, 64);
    for (let i = 0; i < 70; i++) { g.strokeStyle = `rgba(${dark ? '30,15,5' : '120,80,40'},${.08 + Math.random() * .2})`; g.lineWidth = 1 + Math.random() * 2; const y = Math.random() * 64; g.beginPath(); g.moveTo(0, y); for (let x = 0; x <= 512; x += 32) g.lineTo(x, y + Math.sin(x / 60 + i) * 3); g.stroke(); }
    const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(.02, .05); return t;
  };
  function material(k) {
    const [, color, rough, metal, kind] = FINISHES[k];
    if (kind === 'wood') return new THREE.MeshStandardMaterial({ color: 0xffffff, map: woodTex(k === 'walnut'), roughness: rough, metalness: metal });
    return new THREE.MeshPhysicalMaterial({ color, roughness: rough, metalness: metal, clearcoat: .25, clearcoatRoughness: .4, envMapIntensity: 1.3 });
  }
  const S = .05, LEN = 170; // 1 mm = .05 units; bar 170 units of shape length
  function geometry(k) {
    const p = PROFILES[k], shape = new THREE.Shape(p.outer.map(([x, y]) => new THREE.Vector2(x, y)));
    p.holes.forEach(h => shape.holes.push(new THREE.Path(h.map(([x, y]) => new THREE.Vector2(x, y)))));
    const g = new THREE.ExtrudeGeometry(shape, { depth: LEN, bevelEnabled: true, bevelThickness: .5, bevelSize: .4, bevelSegments: 2, curveSegments: 4 });
    g.computeBoundingBox(); const bb = g.boundingBox;
    g.translate(-(bb.min.x + bb.max.x) / 2, -(bb.min.y + bb.max.y) / 2, -LEN);
    g.scale(S, S, S);
    return g;
  }
  const pivot = new THREE.Group(); scene.add(pivot);
  const bar = new THREE.Mesh(geometry('post'), material('champagne')); pivot.add(bar);
  let prof = 'post', fin = 'champagne';
  const lbl = root.querySelector('[data-p3-label]');
  const label = () => { if (lbl) lbl.textContent = `${PROFILES[prof].name} · ${PROFILES[prof].size} · ${FINISHES[fin][0]}`; };
  root.querySelectorAll('[data-prof]').forEach(b => b.addEventListener('click', () => {
    prof = b.dataset.prof; bar.geometry.dispose(); bar.geometry = geometry(prof);
    root.querySelectorAll('[data-prof]').forEach(x => x.setAttribute('aria-pressed', x === b)); label(); spinT = performance.now();
  }));
  root.querySelectorAll('[data-fin]').forEach(b => b.addEventListener('click', () => {
    fin = b.dataset.fin; bar.material.dispose(); bar.material = material(fin);
    root.querySelectorAll('[data-fin]').forEach(x => x.setAttribute('aria-pressed', x === b)); label();
  }));
  label();

  const resize = () => { const r = box.getBoundingClientRect(); renderer.setSize(r.width, r.height, false); camera.aspect = r.width / Math.max(1, r.height); camera.updateProjectionMatrix(); };
  new ResizeObserver(resize).observe(box); resize();
  const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v));
  const ease = t => t < .5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2;
  let spinT = performance.now(), visible = true, raf = 0;
  new IntersectionObserver(es => { visible = es[0].isIntersecting; if (visible) loop(); }).observe(box);
  function progress() {
    const r = root.getBoundingClientRect();
    return reduce ? .7 : clamp(-r.top / Math.max(1, r.height - innerHeight) * 1.1 + (innerWidth < 860 ? .6 : 0));
  }
  function loop() {
    cancelAnimationFrame(raf); if (!visible) return; raf = requestAnimationFrame(loop);
    const p = ease(progress()), t = (performance.now() - spinT) / 1000;
    const grow = clamp(p / .6);
    bar.scale.z = .02 + .98 * ease(grow);
    pivot.rotation.y = .2 - .85 * p + (reduce ? 0 : Math.sin(t * .4) * .04);
    pivot.rotation.x = .14 + .28 * p;
    pivot.position.x = -.4 * p;
    camera.position.set(0, .3 + .8 * p, 10 + 3 * p);
    camera.lookAt(0, 0, -3.2 * p);
    renderer.render(scene, camera);
  }
  root.classList.add('is-ready');
  loop();
}
