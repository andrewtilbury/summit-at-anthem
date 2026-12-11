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
  function startSwipe(signal) {
    let active = -1;
    let frame = 0;

    signal.addEventListener('abort', () => cancelAnimationFrame(frame));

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

    previous.addEventListener('click', () => select(active - 1), {signal});
    next.addEventListener('click', () => select(active + 1), {signal});
    track.addEventListener('keydown', event => {
      const destination = {ArrowLeft:active - 1, ArrowRight:active + 1, Home:0, End:slides.length - 1}[event.key];
      if (destination === undefined || event.altKey || event.ctrlKey || event.metaKey || event.shiftKey) return;
      event.preventDefault();
      select(destination);
    }, {signal});
    function scheduleUpdate() {
      if (!frame) frame = requestAnimationFrame(update);
    }
    track.addEventListener('scroll', scheduleUpdate, {passive:true, signal});
    window.addEventListener('resize', scheduleUpdate, {signal});
    window.addEventListener('hashchange', followPhotoLink, {signal});
    motion.addEventListener('change', scheduleUpdate, {signal});
    followPhotoLink();
    update();
  }

  function startAccordion(signal) {
    const entrance = slides.find(slide => slide.id === 'photo-entry') || slides[0];
    const panels = [entrance, ...slides.filter(slide => slide !== entrance)];
    const visibleCount = Math.min(wideGallery.matches ? 5 : 3, panels.length);
    let first = 0;
    let pinned = 0;
    let showing = -1;
    let hoverTimer;

    section.classList.add('album-accordion');
    track.removeAttribute('tabindex');
    track.append(...panels);

    function preview(index) {
      if (showing === index) return;
      showing = index;
      panels.forEach((panel, i) => panel.classList.toggle('current', i === index));
      count.textContent = (index + 1) + ' / ' + panels.length;
    }

    function pin(index, announce = true) {
      clearTimeout(hoverTimer);
      pinned = Math.max(0, Math.min(index, panels.length - 1));
      first = Math.max(pinned - visibleCount + 1, Math.min(first, pinned));
      panels.forEach((panel, i) => {
        panel.hidden = i < first || i >= first + visibleCount;
        panel.querySelector('button').setAttribute('aria-pressed', String(i === pinned));
      });
      previous.disabled = pinned === 0;
      next.disabled = pinned === panels.length - 1;
      preview(pinned);
      if (announce) status.textContent = count.textContent + '. ' + panels[pinned].querySelector('figcaption').textContent;
    }

    panels.forEach((panel, i) => {
      const button = panel.querySelector('button');
      button.addEventListener('pointerenter', event => {
        if (event.pointerType !== 'mouse' && event.pointerType !== 'pen') return;
        clearTimeout(hoverTimer);
        hoverTimer = setTimeout(() => preview(i), 135);
      }, {signal});
      button.addEventListener('pointerleave', () => clearTimeout(hoverTimer), {signal});
      button.addEventListener('focus', () => {
        clearTimeout(hoverTimer);
        preview(i);
      }, {signal});
      button.addEventListener('click', () => pin(i), {signal});
    });
    track.addEventListener('pointerleave', () => {
      clearTimeout(hoverTimer);
      const focused = panels.findIndex(panel => panel.querySelector('button:focus-visible'));
      preview(focused >= 0 ? focused : pinned);
    }, {signal});
    track.addEventListener('focusout', event => {
      if (!track.contains(event.relatedTarget)) preview(pinned);
    }, {signal});
    track.addEventListener('keydown', event => {
      if (event.altKey || event.ctrlKey || event.metaKey || event.shiftKey) return;
      const current = panels.indexOf(event.target.closest('.album-slide'));
      const index = {ArrowLeft:current - 1, ArrowRight:current + 1, Home:0, End:panels.length - 1}[event.key];
      if (index === undefined) return;
      event.preventDefault();
      pin(index);
      panels[pinned].querySelector('button').focus({preventScroll:true});
    }, {signal});
    previous.addEventListener('click', () => pin(pinned - 1), {signal});
    next.addEventListener('click', () => pin(pinned + 1), {signal});

    function followPhotoLink() {
      const index = panels.findIndex(panel => '#' + panel.id === location.hash);
      if (index >= 0) {
        pin(index, false);
        section.scrollIntoView({block:'start', behavior:'instant'});
      }
    }
    pin(0, false);
    followPhotoLink();
    window.addEventListener('hashchange', followPhotoLink, {signal});
    signal.addEventListener('abort', () => {
      clearTimeout(hoverTimer);
      section.classList.remove('album-accordion');
      panels.forEach(panel => {
        panel.hidden = false;
        panel.classList.remove('current');
        panel.querySelector('button').removeAttribute('aria-pressed');
      });
      track.append(...slides);
      track.tabIndex = 0;
    });
  }

  const wideGallery = matchMedia('(min-width: 700px)');
  const previewAccordion = new URLSearchParams(location.search).get('gallery') === 'accordion';
  let controller;
  function setLayout() {
    if (controller) controller.abort();
    controller = new AbortController();
    slides.forEach(slide => slide.classList.remove('current'));
    if (wideGallery.matches || previewAccordion) startAccordion(controller.signal);
    else startSwipe(controller.signal);
  }
  wideGallery.addEventListener('change', setLayout);
  setLayout();
  section.classList.add('album-ready');
  controls.hidden = slides.length < 2;
})();
