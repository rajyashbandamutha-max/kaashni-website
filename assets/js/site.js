/* Kaashni — site behaviour.
   One requestAnimationFrame loop reads scroll progress and writes CSS variables.
   Every module checks that its element exists, so the same file runs on every page.
   With "reduce motion" switched on, the page is static and fully visible. */
(() => {
  const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v));
  const ease = t => 1 - Math.pow(1 - t, 3);
  const seg = (p, a, b) => clamp((p - a) / (b - a));
  const $ = (s, el = document) => el.querySelector(s);
  const $$ = (s, el = document) => [...el.querySelectorAll(s)];
  const pinned = el => { const r = el.getBoundingClientRect(); return clamp(-r.top / (r.height - innerHeight)); };
  const passing = el => { const r = el.getBoundingClientRect(); return clamp((innerHeight - r.top) / (innerHeight + r.height)); };

  /* ---------- opening animation: remember it played, then remove it ---------- */
  const splash = $('.splash');
  if (document.documentElement.classList.contains('intro') && splash) {
    try { sessionStorage.setItem('kIntro', '1'); } catch (e) {}
    const done = () => { document.documentElement.classList.remove('intro'); splash.remove(); };
    splash.addEventListener('animationend', e => { if (e.animationName === 'splash-out') done(); });
    splash.addEventListener('click', done);
    setTimeout(done, 4000); // safety net
  }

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
  $$('[data-reveal]').forEach(el => reduce ? el.classList.add('in') : revealIO.observe(el));

  /* ---------- clickable table rows (home) ---------- */
  $$('tr[data-go]').forEach(tr => tr.addEventListener('click', e => {
    if (!e.target.closest('a')) location.href = tr.dataset.go;
  }));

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
    const imgs = $$('.chapters__stick img', sec), chaps = $$('.chap', sec);
    chaps[0]?.classList.add('on');
    activeByMiddle(chaps, c => {
      chaps.forEach(x => x.classList.toggle('on', x === c));
      imgs.forEach(im => im.classList.toggle('on', im.dataset.i === c.dataset.i));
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
  const tiles = $$('[data-tiles] .tile');
  $$('.chip').forEach(chip => chip.addEventListener('click', () => {
    $$('.chip').forEach(c => { c.classList.toggle('on', c === chip); c.setAttribute('aria-pressed', c === chip); });
    const f = chip.dataset.filter;
    const apply = () => tiles.forEach(t => t.classList.toggle('hide', f !== 'all' && t.dataset.type !== f));
    if (document.startViewTransition && !reduce) document.startViewTransition(apply); else apply();
  }));

  /* ---------- gallery lightbox ---------- */
  const lb = $('.lightbox');
  if (lb) {
    const items = $$('.gallery__item'), img = $('img', lb);
    let at = 0;
    const show = i => { at = (i + items.length) % items.length; img.src = items[at].dataset.full; img.style.animation = 'none'; img.offsetWidth; img.style.animation = ''; };
    items.forEach((it, i) => it.addEventListener('click', () => { show(i); lb.showModal(); }));
    $('.lightbox__close', lb).addEventListener('click', () => lb.close());
    $('.lightbox__prev', lb).addEventListener('click', () => show(at - 1));
    $('.lightbox__next', lb).addEventListener('click', () => show(at + 1));
    lb.addEventListener('click', e => { if (e.target === lb) lb.close(); });
    lb.addEventListener('close', () => items[at].focus());
    addEventListener('keydown', e => {
      if (!lb.open) return;
      if (e.key === 'ArrowRight') show(at + 1);
      if (e.key === 'ArrowLeft') show(at - 1);
    });
  }

  /* ---------- contact form: opens the visitor's email app with the message filled in ---------- */
  $$('form[data-mailto]').forEach(f => f.addEventListener('submit', e => {
    e.preventDefault();
    const d = new FormData(f);
    const name = `${d.get('first')} ${d.get('last')}`.trim();
    const body = `${d.get('message')}\n\n${name}\n${d.get('email')}\n${d.get('phone') || ''}`;
    location.href = `mailto:${f.dataset.mailto}?subject=${encodeURIComponent(`${d.get('topic')}: enquiry from ${name}`)}&body=${encodeURIComponent(body)}`;
    $('.form__note', f).textContent = 'Your email app should open with the message ready to send. If it doesn\'t, write to ' + f.dataset.mailto + '.';
  }));

  if (reduce) { addEventListener('scroll', resetTheme, { passive: true }); return; }

  /* ---------- scroll-scrubbed pieces ---------- */
  const hero = $('[data-scrub="hero"]');
  const heroStage = hero && $('.hero__stage', hero);
  const panels = hero ? $$('.door__panel', hero) : [];
  const statement = $('[data-scrub="statement"]');
  const words = statement ? $$('.w', statement) : [];
  const pearl = $('[data-scrub="pearl"]');
  const bars = pearl ? $$('.handle', pearl) : [];
  const ventures = $$('.venture:not(.venture--page)');
  const systems = $('[data-scrub="systems"]');
  const track = systems && $('.systems__track', systems);
  const sysCards = track ? $$('.sys', track) : [];
  const way = $('[data-scrub="way"]');
  const steps = way ? $$('.step', way) : [];
  const foot = $('[data-scrub="foot"]');
  const zooms = $$('[data-zoom]');
  const readbar = $('.readbar');
  const article = $('.article');

  let ticking = false;
  function frame() {
    ticking = false;
    const vw = innerWidth / 100;

    if (hero) { // telescopic door opens, headline settles behind it
      const hp = pinned(hero), open = ease(seg(hp, 0.04, 0.72));
      panels.forEach((el, i) => {
        if (i === 3 && innerWidth >= 720) return; // the fixed panel stays, except on phones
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
      bars.forEach((b, i) => {
        b.style.setProperty('--rise', ease(seg(pp, 0.12 + i * 0.03, 0.36 + i * 0.03)).toFixed(3));
        b.style.setProperty('--sheen', seg(pp, 0.38 + i * 0.02, 0.7 + i * 0.02).toFixed(3));
      });
    }
    if (systems) {
      const yp = pinned(systems);
      track.style.setProperty('--tx', `${-Math.max(0, track.scrollWidth - innerWidth) * yp}px`);
      systems.style.setProperty('--p', yp.toFixed(3));
      sysCards.forEach(c => {
        const d = clamp((innerWidth - c.getBoundingClientRect().left) / (innerWidth * 0.55));
        c.style.setProperty('--draw', (1 - ease(d)).toFixed(3));
      });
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
  const request = () => { if (!ticking) { ticking = true; requestAnimationFrame(frame); } };
  addEventListener('scroll', request, { passive: true });
  addEventListener('resize', request);
  frame();
})();
