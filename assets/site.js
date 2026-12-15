// Admersive website: contact, navigation, copy, swipe dots, step player. Used by index, marken, impressum, datenschutz.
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

// large screens: the rail toggle pushes the page aside and shows the names
const zug = $('zug');
if (zug) zug.onclick = () => zug.setAttribute('aria-expanded', String(document.documentElement.classList.toggle('breit')));

// current section marked in bar and rail (links to sections on this page only)
const ziele = [...document.querySelectorAll('.dock a[href^="#"],.seite a[href^="#"]')];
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

// brand page, large screens: the real game in a frame, loaded only when shown, and a QR code to it
const scr = $('scr'), live = $('live');
if (scr && live) {
  const gross = matchMedia('(min-width:640px)');
  const fit = () => { if (scr.clientWidth) live.style.transform = `scale(${scr.clientWidth / 390})`; };
  const frame = () => { if (gross.matches && !live.getAttribute('src')) { live.src = live.dataset.src; fit(); } };
  new ResizeObserver(fit).observe(scr); gross.addEventListener('change', frame); frame();
}
const qrC = $('qr');
if (qrC) {
  try {
    const q = qrcode(0, 'M'); q.addData(new URL('schatztruhe.html', location.href).href); q.make();
    const x = qrC.getContext('2d'), n = q.getModuleCount(), s = qrC.width / n;
    x.fillStyle = '#fff'; x.fillRect(0, 0, qrC.width, qrC.height); x.fillStyle = '#000';
    for (let r = 0; r < n; r++) for (let k = 0; k < n; k++) if (q.isDark(r, k)) x.fillRect(Math.floor(k * s), Math.floor(r * s), Math.ceil(s), Math.ceil(s));
  } catch { qrC.parentElement.hidden = true; }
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

// timeline draws once when it comes into view
const zs = $('zeitstrahl');
if (zs) new IntersectionObserver((es, o) => es.forEach((e) => { if (e.isIntersecting) { e.target.classList.add('sichtbar'); o.unobserve(e.target); } }), { threshold: 0.5 }).observe(zs);
}
