{
  // Mobile menu
  const btn = document.querySelector('.menu'), nav = document.querySelector('.nav');
  btn?.addEventListener('click', () => {
    const open = nav.classList.toggle('open');
    btn.setAttribute('aria-expanded', open);
    btn.textContent = open ? 'Close' : 'Menu';
  });

  // Reviews: previous / next buttons and arrow keys
  const track = document.querySelector('.reviews');
  const move = d => track && track.scrollBy({ left: d * (track.firstElementChild.offsetWidth + 24), behavior: 'smooth' });
  document.querySelector('[data-prev]')?.addEventListener('click', () => move(-1));
  document.querySelector('[data-next]')?.addEventListener('click', () => move(1));
  track?.addEventListener('keydown', e => { if (e.key === 'ArrowRight') move(1); if (e.key === 'ArrowLeft') move(-1); });

  // Forms: sent to the site's form inbox when the site is live (Netlify Forms).
  document.querySelectorAll('form[data-netlify]').forEach(f => {
    f.addEventListener('submit', async e => {
      e.preventDefault();
      const msg = f.querySelector('.sent'), go = f.querySelector('button[type=submit]');
      go.disabled = true;
      let ok = false;
      try {
        const r = await fetch('/', { method: 'POST', headers: { 'Content-Type': 'application/x-www-form-urlencoded' }, body: new URLSearchParams(new FormData(f)).toString() });
        ok = r.ok;
      } catch (err) {}
      const kind = f.getAttribute('name'), thanks = f.parentElement.querySelector('.thanks');
      if (ok && kind === 'bridal-enquiry' && thanks) {
        const first = (f.elements.name.value || '').trim().split(/\s+/)[0];
        const d = f.elements['wedding-date'].value;
        if (first) thanks.querySelector('[data-fill=name]').textContent = first;
        if (d) thanks.querySelector('[data-fill=date]').textContent = new Date(d + 'T12:00').toLocaleDateString('en-CA', { weekday: 'long', year: 'numeric', month: 'long', day: 'numeric' });
        else thanks.querySelector('[data-show=date]').hidden = true;
        f.hidden = true; thanks.hidden = false;
        thanks.scrollIntoView({ behavior: 'smooth', block: 'center' }); thanks.focus({ preventScroll: true });
        return;
      }
      msg.style.display = 'block';
      const first = f.elements.name ? (f.elements.name.value || '').trim().split(/\s+/)[0] : '';
      msg.textContent = ok
        ? (kind === 'newsletter' ? "You're on the list! Look out for the next monthly email." : 'Thank you' + (first ? ', ' + first : '') + '! Your message has been received. You\'ll hear back by email soon.')
        : 'Sorry, something went wrong and your ' + (kind === 'newsletter' ? 'sign-up' : 'message') + ' wasn\'t sent. Please try again, or email tonyefelixbeauty@gmail.com.';
      if (ok) f.reset();
      go.disabled = false;
    });
  });
}
{
  // Light / dark / auto theme, remembered on this device
  const root = document.documentElement, btns = document.querySelectorAll('.theme button');
  const get = () => { try { return localStorage.getItem('tfb-theme') || root.dataset.siteDefault || 'auto'; } catch (e) { return 'auto'; } };
  const show = t => btns.forEach(b => b.setAttribute('aria-pressed', b.dataset.t === t));
  const set = t => {
    if (t === 'auto') delete root.dataset.theme; else root.dataset.theme = t;
    try { localStorage.setItem('tfb-theme', t); } catch (e) {}
    show(t);
  };
  show(get());
  btns.forEach(b => b.addEventListener('click', () => set(b.dataset.t)));
}
