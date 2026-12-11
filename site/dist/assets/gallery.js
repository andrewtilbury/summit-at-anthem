(() => {
  const archive = document.querySelector('[data-gallery-archive]');
  if (archive) {
    const destination = new URL(archive.querySelector('a').href);
    if (/^#photo-[a-z0-9-]+$/i.test(location.hash)) destination.hash = location.hash;
    location.replace(destination.href);
    return;
  }

  const track = document.querySelector('.album-track');
  if (!track) return;
  const slides = [...track.querySelectorAll('.album-slide')];
  if (!slides.length) return;
  const section = track.closest('.property-album');
  const controls = section.querySelector('.album-controls');
  const previous = controls.querySelector('[data-step="-1"]');
  const next = controls.querySelector('[data-step="1"]');
  const count = controls.querySelector('.album-count');
  const status = section.querySelector('.album-announcement');
  const motion = window.matchMedia('(prefers-reduced-motion: reduce)');
  let active = -1;
  let frame = 0;

  function update() {
    frame = 0;
    const left = track.scrollLeft;
    let nearest = 0;
    let shortest = Infinity;
    for (const [i, slide] of slides.entries()) {
      const delta = slide.offsetLeft - left;
      if (Math.abs(delta) < shortest) {
        nearest = i;
        shortest = Math.abs(delta);
      }
      if (!motion.matches) {
        const shift = Math.max(-1, Math.min(1, delta / slide.offsetWidth)) * -12;
        slide.style.setProperty('--photo-shift', shift.toFixed(2) + 'px');
      }
    }
    if (active === nearest) return;
    if (active >= 0) slides[active].classList.remove('current');
    active = nearest;
    slides[active].classList.add('current');
    previous.disabled = active === 0;
    next.disabled = active === slides.length - 1;
    count.textContent = (active + 1) + ' / ' + slides.length;
    if (section.contains(document.activeElement)) {
      status.textContent = count.textContent + '. ' + slides[active].querySelector('figcaption').textContent;
    }
  }

  function select(index, instant = false) {
    if (index < 0 || index >= slides.length) return;
    track.scrollTo({left:slides[index].offsetLeft, behavior:instant || motion.matches ? 'instant' : 'smooth'});
  }

  function followPhotoLink() {
    const index = slides.findIndex(slide => '#' + slide.id === location.hash);
    if (index >= 0) select(index, true);
  }

  previous.addEventListener('click', () => select(active - 1));
  next.addEventListener('click', () => select(active + 1));
  track.addEventListener('keydown', event => {
    const destination = {ArrowLeft:active - 1, ArrowRight:active + 1, Home:0, End:slides.length - 1}[event.key];
    if (destination === undefined || event.altKey || event.ctrlKey || event.metaKey || event.shiftKey) return;
    event.preventDefault();
    select(destination);
  });
  function scheduleUpdate() {
    if (!frame) frame = requestAnimationFrame(update);
  }
  track.addEventListener('scroll', scheduleUpdate, {passive:true});
  window.addEventListener('resize', scheduleUpdate);
  window.addEventListener('hashchange', followPhotoLink);
  motion.addEventListener('change', scheduleUpdate);
  followPhotoLink();
  update();
  section.classList.add('album-ready');
  controls.hidden = slides.length < 2;
})();
