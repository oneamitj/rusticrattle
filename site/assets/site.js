(async () => {
const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)];
// Progress is a per-browser convenience; the page works without storage.
const load = k => { try { return JSON.parse(localStorage.getItem(k) || '{}') || {}; } catch (e) { return {}; } };
const save = (k, v) => { try { localStorage.setItem(k, JSON.stringify(v)); } catch (e) {} };
const watched = load('rattle-course-watched'), done = load('rattle-course-done');
const boxes = $$('[data-task]');
function paint() {
  $$('[data-mark]').forEach(b => { const on = !!watched[b.dataset.mark]; b.setAttribute('aria-pressed', on); b.textContent = on ? 'Done' : 'Mark as done'; });
  $$('[data-ep]').forEach(el => el.classList.toggle('done', !!watched[el.dataset.ep]));
  boxes.forEach(b => { b.checked = !!done[b.dataset.task]; });
  const w = Object.values(watched).filter(Boolean).length;
  $('#count').textContent = w + ' of 12 done';
  $('#done').textContent = boxes.filter(b => b.checked).length + ' of ' + boxes.length + ' exercises';
  $('#meter').style.setProperty('--p', (w / 12 * 100) + '%');
  let next = 1; while (next <= 12 && watched[next]) next++;
  const go = $('#go');   // only the home page has it
  if (!go) return;
  if (w && next <= 12) { go.href = '#episode-' + next; go.textContent = 'Continue with episode ' + next; }
  else if (w) { go.href = '#episode-1'; go.textContent = 'Start again from episode 1'; }
}
$$('[data-mark]').forEach(b => b.addEventListener('click', () => { watched[b.dataset.mark] = !watched[b.dataset.mark]; save('rattle-course-watched', watched); paint(); }));
boxes.forEach(b => b.addEventListener('change', () => { done[b.dataset.task] = b.checked; save('rattle-course-done', done); paint(); }));
$$('video').forEach(v => v.addEventListener('ended', () => { watched[v.closest('.view').id.split('-')[1]] = true; save('rattle-course-watched', watched); paint(); }));
paint();
// YouTube loads only when the reader presses play; without scripts the link opens the video on YouTube.
$$('.yt a').forEach(a => a.addEventListener('click', ev => {
  if (ev.metaKey || ev.ctrlKey || ev.shiftKey) return;
  ev.preventDefault();
  const f = document.createElement('iframe'), box = a.parentElement;
  f.src = 'https://www.youtube-nocookie.com/embed/' + box.dataset.yt + '?autoplay=1&rel=0';
  f.title = a.firstChild.textContent; f.allow = 'autoplay; encrypted-media; picture-in-picture; fullscreen'; f.allowFullscreen = true;
  f.referrerPolicy = 'strict-origin-when-cross-origin';
  a.replaceWith(f); f.focus();
}));

// Light and dark: follows the system until the button is used.
const root = document.documentElement, themeBtn = $('#theme');
const isDark = () => root.dataset.theme ? root.dataset.theme === 'dark' : matchMedia('(prefers-color-scheme: dark)').matches;
const label = () => { themeBtn.textContent = isDark() ? 'Light' : 'Dark'; themeBtn.setAttribute('aria-label', 'Switch to ' + (isDark() ? 'light' : 'dark') + ' theme'); };
themeBtn.addEventListener('click', () => { root.dataset.theme = isDark() ? 'light' : 'dark'; try { localStorage.setItem('rr-theme', root.dataset.theme); } catch (e) {} label(); });
label();

// One page, several views. The address after # names a view, or a section inside one.
const views = $$('.view');
let current = views.find(v => v.classList.contains('on')), live = null, embed = null;
try { embed = await globalThis.claude?.use?.('embed'); } catch (e) {}
async function film(view) {
  // inside Claude an episode's film plays live in its page; only the open episode holds one
  if (live) { try { live.remove(); } catch (e) {} live = null; }
  $$('.film.live').forEach(f => f.classList.remove('live'));
  const el = $('.film', view);
  if (!el || !embed?.render) return;
  const fit = s => el.classList.toggle('live', s === 'loading' || s === 'live');
  fit('loading');
  try {
    live = await embed.render(el, { server: 'Artifacts', tool: 'render_artifact', input: { slug: el.dataset.film }, editable: false });
    fit(live?.status); live?.onStatus?.(s => fit(s?.status));
  } catch (e) { fit('fallback'); }
}
function route(first) {
  const id = location.hash.slice(1) || 'home';
  const target = document.getElementById(id), view = target?.closest('.view') || (first ? current : null);
  if (!view) return;
  const changed = view !== current;
  if (changed) {
    views.forEach(v => v.classList.toggle('on', v === view));
    current = view; document.title = view.dataset.title;
    $$('video').forEach(v => v.pause());
    $$('.dots a, .bar nav a').forEach(a => a.getAttribute('href') === '#' + view.id ? a.setAttribute('aria-current', 'page') : a.removeAttribute('aria-current'));
  }
  if (changed || first) film(view);
  if (target && target !== view && view.contains(target)) target.scrollIntoView();
  else if (changed || (first && !location.hash)) scrollTo({ top: 0, behavior: 'instant' });
}
addEventListener('hashchange', () => route(false));
route(true);
})();
