/* Kaashni — coded motion. Product rooms, glass shimmer, Sekkei Core, the Pearl Concept store walk
   and the recycling loop. Loaded after site.js on every page; each part checks its element exists. */
(() => {
  const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v));
  const lerp = (a, b, t) => a + (b - a) * t;
  const ease = t => 1 - Math.pow(1 - t, 3);
  const easeIO = t => t < .5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2;
  const seg = (p, a, b) => clamp((p - a) / (b - a));
  const $ = (s, el = document) => el.querySelector(s);
  const $$ = (s, el = document) => [...el.querySelectorAll(s)];
  const pinned = el => { const r = el.getBoundingClientRect(); return clamp(-r.top / Math.max(1, r.height - innerHeight)); };
  const passing = el => { const r = el.getBoundingClientRect(); return clamp((innerHeight - r.top) / (innerHeight + r.height)); };
  const jobs = [];

  /* ---------- product rooms: fit to the card, play only when on screen, camera follows scroll ---------- */
  const scenes = $$('[data-scene]');
  const fitRO = new ResizeObserver(es => es.forEach(en => {
    const { width, height } = en.contentRect;
    en.target.style.setProperty('--k', Math.max(width / 400, height / 500).toFixed(4));
  }));
  const playIO = new IntersectionObserver(es => es.forEach(en => en.target.classList.toggle('on', en.isIntersecting && !reduce)), { rootMargin: '10% 0px' });
  scenes.forEach(s => { fitRO.observe(s); playIO.observe(s); });
  if (!reduce) jobs.push(() => scenes.forEach(s => {
    const r = s.getBoundingClientRect();
    if (r.bottom < -50 || r.top > innerHeight + 50 || r.right < -50 || r.left > innerWidth + 50) return;
    // vertical travel through the screen plus horizontal position (for the sideways product track)
    const py = clamp((innerHeight - r.top) / (innerHeight + r.height));
    const px = clamp((innerWidth - r.left) / (innerWidth + r.width));
    const t = s.closest('.systems__track') ? px : py;
    s.style.setProperty('--yaw', `${lerp(9, -9, t).toFixed(2)}deg`);
    s.style.setProperty('--dolly', `${lerp(90, 190, ease(t)).toFixed(1)}px`);
  }));


  /* ---------- Pearl Concept: a line sketch of the store, walked through as you scroll ----------
     The store is described in metres (x across, y up, z into the store) and projected every frame. */
  function storeModel() {
    const L = [];
    const add = (cls, pts, closed) => L.push({ cls, pts: closed ? [...pts, pts[0]] : pts });
    const rect = (cls, a, b, c, d) => add(cls, [a, b, c, d], true);
    const circle = (cls, cx, cy, cz, r, plane = 'xz', n = 16, a0 = 0, a1 = Math.PI * 2) => {
      const pts = [];
      for (let i = 0; i <= n; i++) {
        const a = a0 + (a1 - a0) * i / n, u = Math.cos(a) * r, v = Math.sin(a) * r;
        pts.push(plane === 'xz' ? [cx + u, cy, cz + v] : plane === 'yz' ? [cx, cy + u, cz + v] : [cx + u, cy + v, cz]);
      }
      add(cls, pts);
    };
    const W = 2.2, H = 3, D = 14;
    // shell
    add('k', [[-W, 0, 0], [-W, 0, D]]); add('k', [[W, 0, 0], [W, 0, D]]);
    add('k', [[-W, H, 0], [-W, H, D]]); add('k', [[W, H, 0], [W, H, D]]);
    rect('k', [-W, 0, D], [W, 0, D], [W, H, D], [-W, H, D]);
    for (let z = 1.2; z < D; z += 1.2) add('f', [[-W, 0, z], [W, 0, z]]);
    for (let x = -1.6; x < W; x += .8) add('f', [[x, 0, 0], [x, 0, D]]);
    // entrance: glass front with a door and the sign
    rect('k', [-W, 0, .3], [W, 0, .3], [W, H, .3], [-W, H, .3]);
    add('m', [[-.2, 0, .3], [-.2, 2.6, .3]]); add('m', [[1.2, 0, .3], [1.2, 2.6, .3]]); add('m', [[-W, 2.6, .3], [W, 2.6, .3]]);
    add('gold', [[1.05, .9, .32], [1.05, 1.7, .32]]);
    // ceiling: two track rails with spotlights and their light
    [-.9, .7].forEach((x, k) => {
      add('k', [[x, 2.96, .8], [x, 2.96, 13.4]]);
      for (let z = 1.4; z < 13; z += 1.3) {
        const tx = x + (k ? .14 : -.14);
        add('spot', [[x, 2.95, z], [tx, 2.74, z + .1]]);
        L.push({ cls: 'beam', pts: [[tx, 2.74, z + .1], [k ? W : -W, 1.2, z - .25], [k ? W : -W, 2.2, z + .45], [tx, 2.74, z + .1]] });
      }
    });
    rect('m', [-.35, 2.99, 7.2], [.35, 2.99, 7.2], [.35, 2.99, 7.9], [-.35, 2.99, 7.9]);
    // right: oak cove and backlit display niches
    for (let z = .3; z <= 12.5; z += 2.05) circle('oak', W, 2.72, z, .28, 'xy', 8, Math.PI / 2, Math.PI);
    add('oak', [[W - .28, 2.72, .3], [W - .28, 2.72, 12.6]]);
    for (let z = 2; z < 11; z += .68) {
      rect('m', [W - .06, .95, z], [W - .06, .95, z + .6], [W - .06, 2.5, z + .6], [W - .06, 2.5, z]);
      for (let r = 0; r < 6; r++) for (let c = 0; c < 3; c++) circle('dot', W - .07, 1.12 + r * .25, z + .12 + c * .18, .025, 'yz', 6);
    }
    add('glow', [[W - .05, .92, 2], [W - .05, .92, 11]]); add('glow', [[W - .05, 2.53, 2], [W - .05, 2.53, 11]]);
    // the long counter with a rounded end
    const cx0 = 1.0, cx1 = 1.7, cz0 = 2.55, cz1 = 10.6;
    [[.78, 'oak'], [.05, 'm']].forEach(([y, cls]) => {
      add(cls, [[cx0, y, cz0], [cx0, y, cz1]]); add(cls, [[cx1, y, cz0], [cx1, y, cz1]]); add(cls, [[cx0, y, cz1], [cx1, y, cz1]]);
      circle(cls, (cx0 + cx1) / 2, y, cz0, (cx1 - cx0) / 2, 'xz', 12, Math.PI, Math.PI * 2);
    });
    add('oak', [[cx0, .05, cz0], [cx0, .78, cz0]]); add('oak', [[cx0, .05, cz1], [cx0, .78, cz1]]);
    // plant on the counter
    circle('m', 1.35, .78, 4.7, .1, 'xz', 10); circle('m', 1.35, .98, 4.7, .12, 'xz', 10);
    add('m', [[1.25, .78, 4.7], [1.23, .98, 4.7]]); add('m', [[1.45, .78, 4.7], [1.47, .98, 4.7]]);
    [[-.25, .5], [.2, .55], [-.05, .62], [.28, .4], [-.3, .35]].forEach(([dx, h]) => add('leaf', [[1.35, .98, 4.7], [1.35 + dx * .6, .98 + h * .7, 4.7 + dx * .3], [1.35 + dx, .98 + h, 4.7 + dx * .2]]));
    // blue tub chairs along the counter
    [3.6, 5.5, 7.4].forEach(z => {
      circle('blue', .62, .46, z, .28, 'xz', 14);
      circle('blue', .62, .8, z, .3, 'xz', 12, Math.PI / 2, Math.PI * 1.5);
      add('blue', [[.62, .46, z + .28], [.62, .8, z + .3]]); add('blue', [[.62, .46, z - .28], [.62, .8, z - .3]]); add('blue', [[.34, .46, z], [.32, .8, z]]);
      [[.42, -.2], [.82, -.2], [.42, .2], [.82, .2]].forEach(([x, dz]) => add('gold', [[x, .44, z + dz], [x + (x < .6 ? -.05 : .05), 0, z + dz * 1.2]]));
    });
    // left: the handle wall, tall boards with pull handles
    let k = 0;
    for (let z = .9; z < 12.2; z += .62) {
      rect('m', [-W + .04, .15, z], [-W + .04, .15, z + .56], [-W + .04, 2.7, z + .56], [-W + .04, 2.7, z]);
      [[.14, .9, 2.05], [.3, 1.1, 1.7], [.44, .7, 2.3]].forEach(([dz, y0, y1], j) => {
        const cls = (k + j) % 3 === 0 ? 'ink2' : 'gold';
        const x = -W + .1;
        add(cls, [[x, y0, z + dz], [x, y1, z + dz]]);
        add(cls, [[x, y0 + .06, z + dz], [-W + .04, y0 + .06, z + dz]]); add(cls, [[x, y1 - .06, z + dz], [-W + .04, y1 - .06, z + dz]]);
      });
      k++;
    }
    // the round wooden table in the middle of the store, with a pendant above it
    const tx = .05, tz = 12;
    circle('oakfill', tx, .76, tz, .62, 'xz', 32); circle('oak', tx, .72, tz, .62, 'xz', 28);
    [-.4, -.15, .1, .35].forEach((o, i) => { const h = Math.sqrt(.62 * .62 - o * o) * .9; add('grain', [[tx - h, .761, tz + o], [tx - h * .3, .761, tz + o + .03 * (i % 2 ? 1 : -1)], [tx + h, .761, tz + o]]); });
    circle('oak', tx, .72, tz, .5, 'xz', 24, 0, Math.PI);
    add('oak', [[tx - .07, .05, tz], [tx - .07, .72, tz]]); add('oak', [[tx + .07, .05, tz], [tx + .07, .72, tz]]);
    circle('oak', tx, .03, tz, .34, 'xz', 20); circle('oak', tx, .72, tz, .1, 'xz', 10);
    circle('m', tx + .18, .77, tz - .1, .09, 'xz', 10); add('m', [[tx - .3, .77, tz + .05], [tx - .05, .77, tz + .22]]);
    add('k', [[tx, 3, tz], [tx, 2.15, tz]]); circle('k', tx, 2.15, tz, .2, 'xz', 16); add('k', [[tx - .2, 2.15, tz], [tx - .06, 2.32, tz]]); add('k', [[tx + .2, 2.15, tz], [tx + .06, 2.32, tz]]);
    L.push({ cls: 'beam', pts: [[tx - .2, 2.15, tz], [tx - .62, .76, tz], [tx + .62, .76, tz], [tx + .2, 2.15, tz]] });
    // back: pantry cabinets and the glass room
    rect('m', [-W, 0, 13.4], [-.6, 0, 13.4], [-.6, .9, 13.4], [-W, .9, 13.4]); add('m', [[-W, .9, 13.4], [-W, .9, D]]); add('m', [[-.6, .9, 13.4], [-.6, .9, D]]);
    for (let x = -W; x < -.6; x += .4) add('m', [[x, 0, 13.4], [x, .9, 13.4]]);
    rect('m', [-W, 1.6, 13.7], [-.6, 1.6, 13.7], [-.6, 2.3, 13.7], [-W, 2.3, 13.7]);
    rect('k', [.2, 0, 13.9], [1.7, 0, 13.9], [1.7, 2.5, 13.9], [.2, 2.5, 13.9]);
    [.7, 1.2].forEach(x => add('m', [[x, 0, 13.9], [x, 2.5, 13.9]])); [.9, 1.7].forEach(y => add('m', [[.2, y, 13.9], [1.7, y, 13.9]]));
    return L;
  }

  $$('[data-walk]').forEach(sec => {
    const svg = $('svg.walk__svg', sec);
    if (!svg) return;
    const model = storeModel(), NS = 'http://www.w3.org/2000/svg', VW = 1600, VH = 1000;
    const groups = {};
    ['beam', 'oakfill', 'f', 'k', 'm', 'dot', 'oak', 'grain', 'blue', 'leaf', 'gold', 'ink', 'ink2', 'spot', 'glow'].forEach(c => { const g = document.createElementNS(NS, 'path'); g.setAttribute('class', `w-${c}`); g.setAttribute('pathLength', '1'); svg.appendChild(g); groups[c] = g; });
    const mode = sec.dataset.walk; // "pin" = pinned page section, "pass" = background of a scrolling section
    const draw = p => {
      // camera path: outside the door → handle wall on the left → display and counter on the right → the back
      const cz = lerp(-1.4, 8.4, easeIO(p));
      const cx = lerp(0, -.35, seg(p, .15, .45)) + lerp(0, .3, seg(p, .5, .85));
      const yaw = lerp(0, -.42, easeIO(seg(p, .18, .4))) + lerp(0, .42 + .5, easeIO(seg(p, .42, .66))) + lerp(0, -.62, easeIO(seg(p, .72, .92)));
      const cy = 1.55, f = 760, ox = VW / 2, oy = VH * .5, cs = Math.cos(yaw), sn = Math.sin(yaw);
      const proj = ([x, y, z]) => { const dx = x - cx, dz = z - cz; return [dx * cs - dz * sn, y - cy, dx * sn + dz * cs]; };
      const out = {};
      const NEAR = .12;
      for (const l of model) {
        let d = out[l.cls] || '';
        const q = l.pts.map(proj);
        let pen = false;
        for (let i = 0; i < q.length; i++) {
          let a = q[i];
          if (i === 0) { if (a[2] > NEAR) { d += `M${(ox + f * a[0] / a[2]).toFixed(1)} ${(oy - f * a[1] / a[2]).toFixed(1)}`; pen = true; } continue; }
          let b = a, s = q[i - 1];
          if (s[2] <= NEAR && b[2] <= NEAR) { pen = false; continue; }
          if (s[2] <= NEAR) { const t = (NEAR - s[2]) / (b[2] - s[2]); s = [s[0] + (b[0] - s[0]) * t, s[1] + (b[1] - s[1]) * t, NEAR]; pen = false; }
          if (b[2] <= NEAR) { const t = (NEAR - s[2]) / (b[2] - s[2]); b = [s[0] + (b[0] - s[0]) * t, s[1] + (b[1] - s[1]) * t, NEAR]; }
          if (!pen) d += `M${(ox + f * s[0] / s[2]).toFixed(1)} ${(oy - f * s[1] / s[2]).toFixed(1)}`;
          d += `L${(ox + f * b[0] / b[2]).toFixed(1)} ${(oy - f * b[1] / b[2]).toFixed(1)}`;
          pen = b === a;
        }
        if (l.cls === 'beam' && pen) d += 'Z';
        out[l.cls] = d;
      }
      for (const c in groups) groups[c].setAttribute('d', out[c] || '');
    };
    let last = -1;
    const job = () => {
      const r = sec.getBoundingClientRect();
      if (r.bottom < -100 || r.top > innerHeight + 100) return;
      const p = mode === 'pin' ? pinned(sec) : clamp((innerHeight - r.top) / (innerHeight + r.height) * 1.15 - .08);
      sec.style.setProperty('--draw', ease(clamp(mode === 'pin' ? (innerHeight - r.top) / innerHeight : p * 4)).toFixed(3));
      if (Math.abs(p - last) < .0005) return;
      last = p; draw(p);
      // which caption is in view
      if (mode === 'pin') {
        const caps = $$('.walk__cap', sec);
        const i = Math.min(caps.length - 1, Math.floor(p * caps.length * .999));
        caps.forEach((c, j) => c.classList.toggle('on', j === i));
      }
    };
    if (reduce) { draw(mode === 'pin' ? .3 : .25); sec.style.setProperty('--draw', 1); $$('.walk__cap', sec).forEach(c => c.classList.add('on')); }
    else jobs.push(job);
  });


  /* ---------- recycling loop: the ring fills as you scroll, each stage lights in turn ---------- */
  $$('[data-loop]').forEach(sec => {
    const nodes = $$('.ln', sec);
    new IntersectionObserver(es => sec.classList.toggle('on', es[0].isIntersecting)).observe(sec);
    if (reduce) return;
    jobs.push(() => {
      const r = sec.getBoundingClientRect();
      if (r.bottom < 0 || r.top > innerHeight) return;
      const p = ease(seg(clamp((innerHeight - r.top) / (innerHeight + r.height)), .15, .6));
      sec.style.setProperty('--lp', p.toFixed(3));
      nodes.forEach((n, i) => n.classList.toggle('on', p >= i / nodes.length + .02));
    });
  });


  /* ---------- try the glass: the chosen pattern fills the doors ---------- */
  $$('[data-tryglass]').forEach(sec => {
    const sc = $('.scene', sec), now = $('[data-gtry-now]', sec), sws = $$('.gtry__sw', sec), tabs = $$('.gtry__tab', sec);
    const apply = b => {
      const svg = $('svg', b).outerHTML;
      sc.style.setProperty('--pat', `url("data:image/svg+xml,${encodeURIComponent(svg)}")`);
      sc.classList.add('has-pat');
      sws.forEach(x => x.setAttribute('aria-pressed', x === b));
      now.textContent = b.dataset.name;
    };
    sws.forEach(b => b.addEventListener('click', () => apply(b)));
    tabs.forEach(t => t.addEventListener('click', () => {
      tabs.forEach(x => x.setAttribute('aria-pressed', x === t));
      sws.forEach(b => { b.hidden = b.dataset.fam !== t.dataset.fam; });
      apply(sws.find(b => b.dataset.fam === t.dataset.fam));
    }));
    apply(sws[0]);
  });

  /* ---------- numbers count up when they come into view ---------- */
  const countIO = new IntersectionObserver(es => es.forEach(en => {
    if (!en.isIntersecting) return; countIO.unobserve(en.target);
    const el = en.target, txt = el.dataset.count, m = /^(\d+)(.*)$/.exec(txt);
    if (!m || reduce) return;
    const end = +m[1], from = end > 1000 ? end - 25 : 0, t0 = performance.now(), dur = 1400;
    const step = now => { const t = Math.min(1, (now - t0) / dur); el.textContent = Math.round(from + (end - from) * ease(t)) + m[2]; if (t < 1) requestAnimationFrame(step); };
    requestAnimationFrame(step);
  }), { threshold: .6 });
  $$('[data-count]').forEach(el => countIO.observe(el));

  /* ---------- frame loop ---------- */
  let ticking = false;
  function frame() { ticking = false; jobs.forEach(f => f()); }
  function request() { if (!ticking) { ticking = true; requestAnimationFrame(frame); } }
  window.KMotion = { jobs, request, clamp, lerp, ease, easeIO, seg, pinned, passing, reduce };
  addEventListener('scroll', request, { passive: true });
  addEventListener('resize', request);
  requestAnimationFrame(frame);
})();
