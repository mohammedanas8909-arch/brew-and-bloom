// Brew & Bloom front-end behaviour: mobile nav, scroll reveals, menu filter, lightbox.
document.documentElement.classList.replace('no-js', 'js');

const toggle = document.querySelector('.nav-toggle');
const nav = document.getElementById('nav');
if (toggle && nav) {
  toggle.addEventListener('click', () => {
    const open = nav.classList.toggle('open');
    toggle.setAttribute('aria-expanded', String(open));
    document.body.classList.toggle('nav-open', open);
  });
}

const reveals = document.querySelectorAll('.reveal');
if ('IntersectionObserver' in window) {
  const io = new IntersectionObserver((entries) => {
    entries.forEach((entry) => {
      if (entry.isIntersecting) {
        entry.target.classList.add('visible');
        io.unobserve(entry.target);
      }
    });
  }, { threshold: 0.12 });
  reveals.forEach((el) => io.observe(el));
} else {
  reveals.forEach((el) => el.classList.add('visible'));
}

document.querySelectorAll('.chip').forEach((btn) => {
  btn.addEventListener('click', () => {
    document.querySelectorAll('.chip').forEach((b) => b.classList.toggle('is-active', b === btn));
    const filter = btn.dataset.filter;
    document.querySelectorAll('[data-category]').forEach((card) => {
      card.hidden = filter !== 'all' && card.dataset.category !== filter;
    });
  });
});

const lightbox = document.getElementById('lightbox');
if (lightbox) {
  const img = lightbox.querySelector('.lb-img');
  const caption = lightbox.querySelector('.lb-caption');
  document.querySelectorAll('.gallery-tile').forEach((t) => {
    t.addEventListener('click', () => {
      img.src = t.dataset.src;
      caption.textContent = t.dataset.caption;
      lightbox.hidden = false;
    });
  });
  lightbox.addEventListener('click', () => { lightbox.hidden = true; });
  document.addEventListener('keydown', (e) => { if (e.key === 'Escape') lightbox.hidden = true; });
}
