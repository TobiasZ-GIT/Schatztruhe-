// Admersive website: menu, contact, current section, copy, swipe dots, step player. Used by index, marken, impressum, datenschutz.
{
// PLATZHALTER: echte Adresse eintragen; leer lässt die Kontaktknöpfe verschwinden
const CONTACT = 'pilot@admersive.example';
const $ = (id) => document.getElementById(id);
document.documentElement.classList.add('js');

// mail buttons: data-kontakt holds the subject line
document.querySelectorAll('[data-kontakt]').forEach((a) => {
  if (!CONTACT) return;
  a.href = `mailto:${CONTACT}?subject=${encodeURIComponent(a.dataset.kontakt || 'Anfrage an Admersive')}`;
  a.hidden = false;
});

// the address itself, copied with one tap; a short pulse and a check confirm it
document.querySelectorAll('.kopieren').forEach((b) => {
  if (!CONTACT) { b.hidden = true; return; }
  b.querySelector('.adresse').textContent = CONTACT;
  b.hidden = false;
  let t;
  b.addEventListener('click', async () => {
    // without clipboard access the address is selected, ready to copy by hand
    try { await navigator.clipboard.writeText(CONTACT); } catch { getSelection().selectAllChildren(b.querySelector('.adresse')); return; }
    b.classList.remove('fertig'); void b.offsetWidth; b.classList.add('fertig');
    b.setAttribute('aria-label', 'Adresse kopiert');
    clearTimeout(t); t = setTimeout(() => { b.classList.remove('fertig'); b.removeAttribute('aria-label'); }, 1800);
  });
});

// menu: slides in from the right; under the current page it lists that page's sections
const menue = $('menue'), knopf = document.querySelector('.menue-knopf');
if (menue && knopf) {
  const hier = menue.querySelector('a[aria-current="page"]');
  const teile = [...document.querySelectorAll('main section[data-titel]')].filter((t) => t.id !== 'kontakt');
  if (hier && teile.length) {
    const ul = document.createElement('ul');
    ul.className = 'unter';
    ul.innerHTML = teile.map((t) => `<li><a href="#${t.id}">${t.dataset.titel}</a></li>`).join('');
    hier.after(ul);
  }
  knopf.onclick = () => { menue.showModal(); knopf.setAttribute('aria-expanded', 'true'); };
  menue.addEventListener('close', () => { knopf.setAttribute('aria-expanded', 'false'); knopf.focus({ preventScroll: true }); });
  menue.addEventListener('click', (e) => {
    const r = menue.getBoundingClientRect();
    if (e.clientX < r.left || e.target.closest('a,[data-zu]')) menue.close();
  });
}

// current section marked in the menu
const ziele = [...document.querySelectorAll('.menue a[href^="#"]')];
if (ziele.length) {
  const setze = (sec) => ziele.forEach((a) => (a.getAttribute('href') === '#' + sec.id ? a.setAttribute('aria-current', 'true') : a.removeAttribute('aria-current')));
  const spy = new IntersectionObserver((es) => es.forEach((e) => { if (e.isIntersecting) setze(e.target); }), { rootMargin: '-30% 0px -65% 0px' });
  document.querySelectorAll('main .band[id]').forEach((s) => spy.observe(s));
}

// dots under swipe rows
document.querySelectorAll('.punkte').forEach((p) => {
  const row = $(p.dataset.fuer), kids = [...row.children];
  p.innerHTML = kids.map(() => '<i></i>').join('');
  const dots = [...p.children];
  const mark = () => {
    const w = kids[0].getBoundingClientRect().width + 14, end = row.scrollLeft >= row.scrollWidth - row.clientWidth - 4;
    const i = end ? kids.length - 1 : Math.min(kids.length - 1, Math.round(row.scrollLeft / w));
    dots.forEach((d, k) => d.classList.toggle('an', k === i));
  };
  row.addEventListener('scroll', mark, { passive: true }); mark();
});

// brand page, large screens: the real game in a frame, loaded only when shown
const scr = $('scr'), live = $('live');
if (scr && live) {
  const gross = matchMedia('(min-width:640px)');
  const fit = () => { if (scr.clientWidth) live.style.transform = `scale(${scr.clientWidth / 390})`; };
  const frame = () => { if (gross.matches && !live.getAttribute('src')) { live.src = live.dataset.src; fit(); } };
  new ResizeObserver(fit).observe(scr); gross.addEventListener('change', frame); frame();
}

// step player: the phone shows the chosen step; it moves on by itself only while in view
const sp = $('spieler');
if (sp) {
  const schritte = [...sp.querySelectorAll('.schritt')], bilder = [...sp.querySelectorAll('.handy img')], pause = $('pause');
  let jetzt = 0, auto = !matchMedia('(prefers-reduced-motion:reduce)').matches;
  const zeige = (k) => {
    jetzt = k;
    schritte.forEach((b, n) => (n === k ? b.setAttribute('aria-current', 'step') : b.removeAttribute('aria-current')));
    bilder.forEach((im, n) => { im.classList.toggle('an', n === k); im.setAttribute('aria-hidden', String(n !== k)); });
  };
  const stopp = () => { auto = false; sp.classList.remove('laeuft', 'halt'); pause.hidden = true; };
  schritte.forEach((b, n) => b.addEventListener('click', () => { stopp(); zeige(n); }));
  sp.addEventListener('animationend', (e) => { if (e.animationName === 'fuell') zeige((jetzt + 1) % schritte.length); });
  if (auto) {
    pause.hidden = false;
    pause.onclick = () => { const h = sp.classList.toggle('halt'); pause.textContent = h ? 'Weiter' : 'Anhalten'; };
    new IntersectionObserver(([e]) => { if (auto) sp.classList.toggle('laeuft', e.isIntersecting); }, { threshold: 0.5 }).observe(sp);
  }
}
}
