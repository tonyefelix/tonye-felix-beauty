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
      msg.style.display = 'block';
      msg.textContent = ok
        ? (f.getAttribute('name') === 'newsletter' ? "You're on the list! Look out for the next monthly email." : "Thank you! Your enquiry has been received. We'll be in touch soon.")
        : (f.getAttribute('name') === 'newsletter' ? 'This is a preview, so nobody was subscribed. Once the site is live, sign-ups will go to your mailing list.' : 'This is a preview, so nothing was sent. Once the site is live, this form will send to tonyefelixbeauty@gmail.com.');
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
