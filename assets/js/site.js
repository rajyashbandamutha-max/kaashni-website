/* Kaashni — site behaviour.
   One requestAnimationFrame loop reads scroll progress and writes CSS variables.
   Every module checks that its element exists, so the same file runs on every page.
   With "reduce motion" switched on, the page is static and fully visible.
   Projects, clients and form entries come from the sekkei.in backend when assets/js/cms-config.js has its address. */
(() => {
  const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v));
  const ease = t => 1 - Math.pow(1 - t, 3);
  const seg = (p, a, b) => clamp((p - a) / (b - a));
  const lerp = (a, b, t) => a + (b - a) * t;
  const $ = (s, el = document) => el.querySelector(s);
  const $$ = (s, el = document) => [...el.querySelectorAll(s)];
  const ROOT = document.body.dataset.root || '';
  const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  const pinned = el => { const r = el.getBoundingClientRect(); return clamp(-r.top / (r.height - innerHeight)); };
  const passing = el => { const r = el.getBoundingClientRect(); return clamp((innerHeight - r.top) / (innerHeight + r.height)); };

  /* ---------- mobile menu ---------- */
  const toggle = $('.nav__toggle'), menu = $('#menu');
  toggle?.addEventListener('click', () => {
    const open = toggle.getAttribute('aria-expanded') !== 'true';
    toggle.setAttribute('aria-expanded', open);
    menu.classList.toggle('open', open);
  });
  addEventListener('keydown', e => { if (e.key === 'Escape' && menu?.classList.contains('open')) toggle.click(); });

  /* ---------- background colour follows the section in the middle of the screen ---------- */
  const base = document.body.dataset.baseTheme || 'white';
  const zones = $$('[data-theme-zone]');
  const zoneIO = new IntersectionObserver(es => es.forEach(en => {
    if (en.isIntersecting) document.body.dataset.theme = en.target.dataset.themeZone;
  }), { rootMargin: '-50% 0px -50% 0px' });
  zones.forEach(z => zoneIO.observe(z));
  const resetTheme = () => {
    if (zones[0] && zones[0].getBoundingClientRect().top > innerHeight / 2) document.body.dataset.theme = base;
  };

  /* ---------- reveal blocks once ---------- */
  const revealIO = new IntersectionObserver(es => es.forEach(en => {
    if (en.isIntersecting) { en.target.classList.add('in'); revealIO.unobserve(en.target); }
  }), { rootMargin: '0px 0px -12% 0px' });
  $$('[data-reveal], [data-ava]').forEach(el => reduce ? el.classList.add('in') : revealIO.observe(el));

  /* ---------- statement words (home) ---------- */
  $$('[data-words]').forEach(el => {
    el.innerHTML = el.textContent.trim().split(/\s+/).map(w => `<span class="w">${w}</span>`).join(' ');
  });

  /* ---------- chapters & timeline: whichever item is in the middle is active ---------- */
  function activeByMiddle(items, onChange) {
    const io = new IntersectionObserver(es => es.forEach(en => { if (en.isIntersecting) onChange(en.target); }),
      { rootMargin: '-45% 0px -45% 0px' });
    items.forEach(i => io.observe(i));
  }
  $$('[data-chapters]').forEach(sec => {
    const media = $$('.chapters__stick > *', sec), chaps = $$('.chap', sec);
    chaps[0]?.classList.add('on');
    activeByMiddle(chaps, c => {
      chaps.forEach(x => x.classList.toggle('on', x === c));
      media.forEach(m => m.classList.toggle('on', m.dataset.i === c.dataset.i));
    });
  });
  $$('[data-timeline]').forEach(sec => {
    const year = $('.tl__year', sec), items = $$('.tl__item', sec);
    items[0]?.classList.add('on');
    activeByMiddle(items, it => {
      items.forEach(x => x.classList.toggle('on', x === it));
      if (year.textContent === it.dataset.year) return;
      if (reduce) { year.textContent = it.dataset.year; return; }
      year.animate([{ opacity: 1, transform: 'none' }, { opacity: 0, transform: 'translateY(-20px)' }], { duration: 180, easing: 'ease-in' })
        .onfinish = () => {
          year.textContent = it.dataset.year;
          year.animate([{ opacity: 0, transform: 'translateY(20px)' }, { opacity: 1, transform: 'none' }], { duration: 380, easing: 'cubic-bezier(.22,.9,.18,1)' });
        };
    });
  });

  /* ---------- horizontal strips ---------- */
  $$('.strip').forEach(sec => {
    const track = $('.strip__track', sec);
    $$('[data-strip]', sec).forEach(b => b.addEventListener('click', () =>
      track.scrollBy({ left: +b.dataset.strip * track.clientWidth * 0.8, behavior: reduce ? 'auto' : 'smooth' })));
  });

  /* ---------- portfolio filter ---------- */
  function bindChips() {
    const tiles = $$('[data-tiles] .tile');
    $$('.chip').forEach(chip => chip.onclick = () => {
      $$('.chip').forEach(c => { c.classList.toggle('on', c === chip); c.setAttribute('aria-pressed', c === chip); });
      const f = chip.dataset.filter;
      const apply = () => tiles.forEach(t => t.classList.toggle('hide', f !== 'all' && t.dataset.type !== f));
      if (document.startViewTransition && !reduce) document.startViewTransition(apply); else apply();
    });
  }
  bindChips();

  /* ---------- gallery lightbox ---------- */
  function bindLightbox() {
    const lb = $('.lightbox');
    if (!lb) return;
    const items = $$('.gallery__item'), img = $('img', lb);
    let at = 0;
    const show = i => { at = (i + items.length) % items.length; img.src = items[at].dataset.full; img.style.animation = 'none'; img.offsetWidth; img.style.animation = ''; };
    items.forEach((it, i) => it.onclick = () => { show(i); lb.showModal(); });
    $('.lightbox__close', lb).onclick = () => lb.close();
    $('.lightbox__prev', lb).onclick = () => show(at - 1);
    $('.lightbox__next', lb).onclick = () => show(at + 1);
    lb.onclick = e => { if (e.target === lb) lb.close(); };
    lb.onclose = () => items[at]?.focus();
    lb.onkeydown = e => { if (e.key === 'ArrowRight') show(at + 1); if (e.key === 'ArrowLeft') show(at - 1); };
  }
  bindLightbox();

  /* =================================================================== sekkei.in backend
     Projects, clients and form entries are managed on sekkei.in (logged-in backend).
     sekkei.in exposes them through Velo HTTP functions (velo/http-functions.js in this repo). */
  const CMS = window.KAASHNI_CMS || {};
  const api = (CMS.api || '').replace(/\/$/, '');
  async function cmsQuery(name) {
    if (!api) return [];
    const res = await fetch(`${api}/${name}`, { headers: { Accept: 'application/json' } });
    if (!res.ok) throw new Error(`${name}: ${res.status}`);
    return (await res.json()).items || [];
  }
  async function cmsInsert(data) {
    if (!api) throw new Error('no backend');
    const res = await fetch(`${api}/kaashniSubmission`, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(data) });
    if (!res.ok) throw new Error(`submission: ${res.status}`);
    return res.json();
  }
  // wix:image://v1/<mediaId>/<name>#... → CDN URL; plain URLs pass through
  function media(v, w = 900, h = 1100, mode = 'fill') {
    if (!v) return '';
    if (typeof v === 'object') v = v.src || v.url || '';
    const m = /^wix:image:\/\/v1\/([^/]+)\//.exec(v);
    if (!m) return v;
    return `https://static.wixstatic.com/media/${m[1]}/v1/${mode}/w_${w},h_${h},al_c,q_85,enc_avif,quality_auto/${m[1]}`;
  }
  const slugify = s => String(s || '').toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '');
  const projUrl = p => `${ROOT}project.html?slug=${encodeURIComponent(p.slug || slugify(p.title))}`;
  const xy = (lat, lng) => [(lng + 180) / 360 * 1000, (90 - lat) / 180 * 500];

  async function loadProjects() {
    const needed = $('[data-tiles]') || $('[data-cms-recent]') || $('[data-map-dots]') || $('[data-p]');
    if (!needed || !api) return;
    let list;
    try { list = (await cmsQuery('kaashniProjects')).filter(p => p.published !== false && p.title); } catch (e) { console.warn('CMS projects', e); return; }
    list.forEach(p => { p.slug = p.slug || slugify(p.title); });
    list.sort((a, b) => String(b.date || '').localeCompare(String(a.date || '')));
    const known = new Set($$('[data-slug]').map(el => el.dataset.slug));
    const fresh = list.filter(p => !known.has(p.slug));
    const tile = p => `<a class="tile" href="${projUrl(p)}" data-type="${esc(p.type || '')}" data-slug="${esc(p.slug)}">
      <span class="tile__img"><img src="${esc(media(p.cover))}" alt="${esc(p.title)}" loading="lazy"></span>
      <span class="tile__meta">${esc([p.type, p.city, String(p.date || '').slice(0, 4)].filter(Boolean).join(', '))}</span>
      <span class="tile__title">${esc(p.title)}</span></a>`;
    const grid = $('[data-tiles]');
    if (grid && fresh.length) {
      grid.insertAdjacentHTML('beforeend', fresh.map(tile).join(''));
      const chips = $('[data-chips]');
      fresh.forEach(p => { if (p.type && chips && !$(`.chip[data-filter="${CSS.escape(p.type)}"]`)) chips.insertAdjacentHTML('beforeend', `<button class="chip" data-filter="${esc(p.type)}" aria-pressed="false">${esc(p.type)}</button>`); });
      bindChips();
    }
    const recent = $('[data-cms-recent]');
    if (recent && fresh.length) { recent.insertAdjacentHTML('afterbegin', fresh.slice(0, 6).map(tile).join('')); $$('.tile', recent).slice(6).forEach(t => t.remove()); }
    const dots = $('[data-map-dots]');
    if (dots) fresh.filter(p => +p.lat && +p.lng).forEach(p => {
      const [x, y] = xy(+p.lat, +p.lng);
      dots.insertAdjacentHTML('beforeend', `<a href="${projUrl(p)}" class="pdot" data-slug="${esc(p.slug)}"><circle cx="${x}" cy="${y}" r=".8" data-r="4.5"><title>${esc(p.title)}</title></circle></a>`);
    });
    // the template page for CMS-only projects
    const slot = $('[data-p="title"]');
    if (slot) {
      const want = new URLSearchParams(location.search).get('slug');
      const p = list.find(x => x.slug === want);
      if (!p) { slot.textContent = 'Project not found'; return; }
      document.title = `${p.title} — Kaashni`;
      slot.textContent = p.title;
      $('[data-p="summary"]').textContent = p.summary || '';
      const cover = $('[data-p="cover"]'); cover.src = media(p.cover, 2000, 1200); cover.alt = p.title;
      const facts = [['Completed', p.date], ['Type', p.type], ['Location', p.city], ['Client', p.client], ['Architect', p.architect], ['Delivered by', p.by || 'Sekkei'], ['Systems', p.systems]];
      $('[data-p="facts"]').innerHTML = facts.filter(f => f[1]).map(([k, v]) => `<div><dt>${k}</dt><dd>${esc(v)}</dd></div>`).join('');
      $('[data-p="body"]').innerHTML = String(p.story || '').split(/\n{2,}/).filter(Boolean).map(t => `<p>${esc(t)}</p>`).join('');
      const gal = Array.isArray(p.gallery) ? p.gallery : [];
      $('[data-p="gallery"]').innerHTML = gal.map((g, j) => `<button class="gallery__item" data-full="${esc(media(g, 2000, 2000, 'fit'))}" aria-label="Open photo ${j + 1}"><img src="${esc(media(g, 900, 900, 'fit'))}" alt="${esc(p.title)}" loading="lazy"></button>`).join('');
      bindLightbox();
      request();
    }
  }

  async function loadClients() {
    const marquee = $('[data-cms-clients]'), grid = $('[data-cms-clients-grid]');
    if ((!marquee && !grid) || !api) return;
    let list;
    try { list = (await cmsQuery('kaashniClients')).filter(c => c.logo && c.show !== false); } catch (e) { console.warn('CMS clients', e); return; }
    if (!list.length) return;
    list.sort((a, b) => (+a.order || 999) - (+b.order || 999));
    const li = (c, hidden) => `<li${hidden ? ' aria-hidden="true"' : ''}><img src="${esc(media(c.logo, 360, 200, 'fit'))}" alt="${hidden ? '' : esc(c.name)}" loading="lazy"></li>`;
    if (marquee) {
      const half = Math.ceil(list.length / 2);
      marquee.innerHTML = [list.slice(0, half), list.slice(half)].map((part, i) =>
        `<ul class="marquee__row${i ? ' marquee__row--rev' : ''}">${part.map(c => li(c)).join('')}${part.map(c => li(c, true)).join('')}</ul>`).join('');
    }
    if (grid) grid.innerHTML = list.map(c => li(c)).join('');
  }

  /* ---------- forms: saved to the CMS; without it, the visitor's email app opens ---------- */
  $$('form[data-cms-form]').forEach(f => f.addEventListener('submit', async e => {
    e.preventDefault();
    const note = $('.form__note', f), btn = $('button[type="submit"]', f);
    const data = Object.fromEntries(new FormData(f).entries());
    data.kind = f.dataset.cmsForm; data.page = location.pathname; data.received = new Date().toISOString();
    btn.disabled = true; note.textContent = 'Sending…';
    try {
      await cmsInsert(data);
      f.reset(); note.textContent = 'Thank you. We have received it and will reply within a working day.';
    } catch (err) {
      const body = Object.entries(data).filter(([k]) => !['page', 'received'].includes(k)).map(([k, v]) => `${k}: ${v}`).join('\n');
      location.href = `mailto:${f.dataset.mailto}?subject=${encodeURIComponent(`${data.kind}: ${data.name || ''}`)}&body=${encodeURIComponent(body)}`;
      note.textContent = `Your email app should open with this ready to send. If it doesn't, write to ${f.dataset.mailto}.`;
    } finally { btn.disabled = false; }
  }));

  loadProjects(); loadClients();

  if (reduce) { addEventListener('scroll', resetTheme, { passive: true }); return; }

  /* ---------- scroll-scrubbed pieces ---------- */
  const hero = $('[data-scrub="hero"]');
  const heroStage = hero && $('.hero__stage', hero);
  const panels = hero ? $$('.door__panel', hero) : [];
  const statement = $('[data-scrub="statement"]');
  const words = statement ? $$('.w', statement) : [];
  const pearl = $('[data-scrub="pearl"]');
  const handles = pearl ? $$('.handle', pearl) : [];
  const ventures = $$('.venture:not(.venture--page)');
  const systems = $('[data-scrub="systems"]');
  const track = systems && $('.systems__track', systems);
  const way = $('[data-scrub="way"]');
  const steps = way ? $$('.step', way) : [];
  const foot = $('[data-scrub="foot"]');
  const zooms = $$('[data-zoom]');
  const readbar = $('.readbar');
  const article = $('.article');
  const fan = $('[data-scrub="fan"]');
  const fanEl = fan && $('.fan', fan);
  const lghero = $('[data-scrub="lghero"]');
  const stack = lghero && $('.stack', lghero);
  const map = $('[data-scrub="map"]');
  const mapSvg = map && $('.map__svg', map);

  let ticking = false;
  function frame() {
    ticking = false;
    const vw = innerWidth / 100;

    if (hero) { // telescopic door opens, headline settles behind it
      const hp = pinned(hero), open = ease(seg(hp, 0.04, 0.72));
      panels.forEach((el, i) => {
        if (i === 3 && innerWidth >= 720) return;
        const target = innerWidth < 720 ? 104 + (3 - i) * 2 : 75 - (3 - i) * 2.2;
        el.style.setProperty('--x', `${(target - i * 25) * open * vw}px`);
      });
      heroStage.style.setProperty('--hs', (1.08 - 0.08 * ease(seg(hp, 0.1, 0.8))).toFixed(4));
      heroStage.style.setProperty('--lede', ease(seg(hp, 0.6, 0.85)).toFixed(3));
      heroStage.style.setProperty('--hint', (1 - seg(hp, 0, 0.08)).toFixed(3));
    }
    if (statement) {
      const lit = Math.round(seg(pinned(statement), 0.05, 0.85) * words.length);
      words.forEach((w, i) => w.classList.toggle('on', i < lit));
    }
    ventures.forEach(v => v.style.setProperty('--vo', ease(seg(passing(v), 0.04, 0.32)).toFixed(3)));
    if (pearl) {
      const pp = passing(pearl);
      handles.forEach((b, i) => {
        b.style.setProperty('--rise', ease(seg(pp, 0.12 + i * 0.03, 0.36 + i * 0.03)).toFixed(3));
        b.style.setProperty('--sheen', seg(pp, 0.38 + i * 0.02, 0.7 + i * 0.02).toFixed(3));
      });
    }
    if (systems) {
      const yp = pinned(systems);
      track.style.setProperty('--tx', `${-Math.max(0, track.scrollWidth - innerWidth) * yp}px`);
      systems.style.setProperty('--p', yp.toFixed(3));
    }
    if (fan) fanEl.style.setProperty('--f', ease(seg(pinned(fan), 0.05, 0.6)).toFixed(3));
    if (lghero) stack.style.setProperty('--s', ease(seg(pinned(lghero), 0.05, 0.75)).toFixed(3));
    if (map) { // world view → India
      const t = ease(seg(pinned(map), 0.12, 0.75));
      const vb = [lerp(0, 600, t), lerp(40, 138, t), lerp(1000, 240, t), lerp(380, 91.2, t)];
      mapSvg.setAttribute('viewBox', vb.map(n => n.toFixed(2)).join(' '));
      const s = Math.max(vb[2] / Math.max(1, mapSvg.clientWidth), vb[3] / Math.max(1, mapSvg.clientHeight)); // SVG units per screen pixel
      $$('.pin', mapSvg).forEach(g => g.setAttribute('transform', `translate(${g.dataset.x} ${g.dataset.y}) scale(${s.toFixed(4)})`));
      $$('.pdot circle', mapSvg).forEach(c => c.setAttribute('r', (+(c.dataset.r || 3) * s).toFixed(3)));
      mapSvg.style.setProperty('--lbl', seg(t, 0.55, 0.9).toFixed(3));
    }
    if (way) {
      const wp = pinned(way);
      way.style.setProperty('--p', wp.toFixed(3));
      const active = Math.min(steps.length, Math.floor(seg(wp, 0.05, 0.85) * steps.length) + 1);
      steps.forEach((s, i) => s.classList.toggle('on', i < active));
    }
    zooms.forEach(z => { // rounded card grows to full width
      const r = z.getBoundingClientRect();
      z.style.setProperty('--z', ease(clamp((innerHeight - r.top) / (innerHeight * 0.9))).toFixed(3));
    });
    if (readbar && article) {
      const r = article.getBoundingClientRect();
      readbar.style.setProperty('--read', clamp(-r.top / (r.height - innerHeight)).toFixed(4));
    }
    if (foot) { // 1 once the bottom of the page is reached
      const r = foot.getBoundingClientRect();
      foot.style.setProperty('--fo', ease(seg(clamp((innerHeight - r.top) / r.height), 0.25, 0.92)).toFixed(3));
    }
    resetTheme();
  }
  function request() { if (!ticking) { ticking = true; requestAnimationFrame(frame); } }
  addEventListener('scroll', request, { passive: true });
  addEventListener('resize', request);
  frame();
})();
