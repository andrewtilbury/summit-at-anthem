(() => {
  'use strict';
  document.documentElement.classList.add('js');

  const es = document.documentElement.lang === 'es';
  const languageLink = document.querySelector('.lang-switch');
  function syncLanguageLink() {
    const counterpart = new URL(languageLink.href);
    counterpart.search = location.search;
    counterpart.hash = location.hash;
    languageLink.href = counterpart.href;
  }
  syncLanguageLink();
  languageLink.addEventListener('click', syncLanguageLink);
  window.addEventListener('hashchange', syncLanguageLink);
  window.addEventListener('popstate', syncLanguageLink);

  const tourContext = document.querySelector('.tour-suite-context');
  function syncTourSuite() {
    if (!tourContext) return '';
    const requested = new URLSearchParams(location.search).get('suite');
    const suite = requested && (/^\d{3}$/.test(requested) && document.getElementById('suite-' + requested)) ? requested : '';
    tourContext.hidden = !suite;
    tourContext.textContent = suite ? (es ? 'Visita a la oficina ' : 'Touring Suite ') + suite : '';
    return suite;
  }
  syncTourSuite();
  window.addEventListener('popstate', syncTourSuite);
  window.addEventListener('pageshow', syncTourSuite);

  const hoverStyle = new URLSearchParams(location.search).get('hover');
  if (['copper', 'slide', 'rise'].includes(hoverStyle)) {
    if (!window.matchMedia('(prefers-reduced-motion: reduce)').matches) {
      const button = document.querySelector('.film-cta');
      if (button) {
        setTimeout(() => button.classList.add('preview-hover'), 700);
        setTimeout(() => button.classList.remove('preview-hover'), 2400);
      }
    }
  }

  const header = document.getElementById('site-header');
  const menu = header.querySelector('.head-toggle');
  const nav = document.getElementById('mobile-nav');
  const narrow = window.matchMedia('(max-width: 950px)');

  function closeMenu(restoreFocus = false) {
    nav.hidden = true;
    document.body.classList.remove('menu-open');
    menu.setAttribute('aria-expanded', 'false');
    menu.setAttribute('aria-label', (es ? 'Abrir menú' : 'Open menu'));
    if (restoreFocus) menu.focus();
  }

  menu.addEventListener('click', () => {
    if (!nav.hidden) return closeMenu(true);
    nav.hidden = false;
    document.body.classList.add('menu-open');
    menu.setAttribute('aria-expanded', 'true');
    menu.setAttribute('aria-label', (es ? 'Cerrar menú' : 'Close menu'));
    nav.querySelector('a').focus();
  });
  header.addEventListener('click', event => {
    if (!nav.hidden && event.target.closest('a')) closeMenu();
  });
  document.addEventListener('keydown', event => {
    if (event.key === 'Escape' && !nav.hidden) closeMenu(true);
    if (event.key !== 'Tab' || nav.hidden) return;
    const focusable = Array.from(header.querySelectorAll('a,button')).filter(el => el.getClientRects().length);
    if (event.shiftKey && document.activeElement === focusable[0]) {
      event.preventDefault();
      focusable.at(-1).focus();
    } else if (!event.shiftKey && document.activeElement === focusable.at(-1)) {
      event.preventDefault();
      focusable[0].focus();
    }
  });
  narrow.addEventListener('change', () => closeMenu());

  function updateHeader() {
    if (window.scrollY >= 90) header.classList.add('compact');
    if (window.scrollY <= 18) header.classList.remove('compact');
  }
  window.addEventListener('scroll', updateHeader, {passive:true});
  window.addEventListener('pageshow', updateHeader);
  updateHeader();

  // Give the photos depth while keeping measured drawings stationary.
  const layers = [...document.querySelectorAll('.film-hero, .leasing-title')];
  if (layers.length) {
    const preference = window.matchMedia('(prefers-reduced-motion: reduce)');
    const visible = new Set();
    let frame = 0;
    function paintDepth() {
      frame = 0;
      const height = document.documentElement.clientHeight;
      for (const el of visible) {
        const rect = el.getBoundingClientRect();
        const travel = el.matches('.film-hero') ? 25 : 6;
        const progress = 1 - 2 * (rect.top + rect.height) / (height + rect.height);
        const shift = travel * Math.max(-1, Math.min(1, progress));
        el.style.setProperty('--shift', shift.toFixed(2) + 'px');
      }
    }
    function queuePaint() {
      if (!frame && visible.size && !preference.matches) frame = requestAnimationFrame(paintDepth);
    }
    const observer = new IntersectionObserver(entries => {
      for (const entry of entries) {
        if (entry.isIntersecting) visible.add(entry.target);
        else visible.delete(entry.target);
      }
      queuePaint();
    });
    function applyMotion() {
      cancelAnimationFrame(frame);
      frame = 0;
      observer.disconnect();
      visible.clear();
      window.removeEventListener('scroll', queuePaint);
      window.removeEventListener('resize', queuePaint);
      if (preference.matches) {
        layers.forEach(el => el.style.removeProperty('--shift'));
        return;
      }
      layers.forEach(el => observer.observe(el));
      window.addEventListener('scroll', queuePaint, {passive:true});
      window.addEventListener('resize', queuePaint);
    }
    preference.addEventListener('change',applyMotion);
    applyMotion();
  }

  // Start each group as it reaches the viewport. Without motion support,
  // its ordinary, fully visible text and the static brand mark are used.
  if ('IntersectionObserver' in window) {
    const footerLogo = document.querySelector('.footer-lockup');
    const preference = window.matchMedia('(prefers-reduced-motion: reduce)');
    const textGroups = [
      '.space-story h2, .space-story > p, .building-features li',
      '.distances li',
      '.leasing-facts > div, .leasing-actions > a',
      '.album-heading h2, .tour-copy h2, .tour-copy .leasing-credit',
    ];
    const appeared = new WeakSet();
    const observer = new IntersectionObserver(entries => {
      let order = 0;
      for (const entry of entries) {
        const element = entry.target;
        if (element === footerLogo) {
          element.classList.toggle('is-visible', entry.isIntersecting && !preference.matches);
        } else if (entry.isIntersecting && !preference.matches) {
          element.style.setProperty('--entrance-delay', Math.min(order++, 5) * 65 + 'ms');
          element.classList.add('text-enter');
          appeared.add(element);
          observer.unobserve(element);
        }
      }
    }, {threshold:.12});
    function applyEntrances() {
      observer.disconnect();
      footerLogo?.classList.remove('is-visible');
      document.querySelectorAll(textGroups.join(',')).forEach(element => {
        element.classList.remove('text-enter');
        if (!preference.matches && !appeared.has(element)) observer.observe(element);
      });
      if (!preference.matches && footerLogo) observer.observe(footerLogo);
    }
    preference.addEventListener('change',applyEntrances);
    applyEntrances();
  }

  const video = document.querySelector('.hero-video');
  if (video) {
    const stage = video.closest('.film-hero');
    const control = stage.querySelector('.film-control');
    const motion = window.matchMedia('(prefers-reduced-motion: reduce)');
    const phone = window.matchMedia('(max-width: 650px)');
    let userPaused = motion.matches || navigator.connection?.saveData === true;
    let visible = true;
    let request = 0;
    function actionLabel(playing) {
      control.classList.toggle('playing', playing);
      control.setAttribute('aria-label', playing ? (es ? 'Pausar video' : 'Pause video') : (es ? 'Reproducir video' : 'Play video'));
    }
    function updatePlayback() {
      const version = ++request;
      if (userPaused || !visible || document.hidden) {
        video.pause();
        actionLabel(false);
        return;
      }
      const src = phone.matches ? video.dataset.phone : video.dataset.desktop;
      if (video.getAttribute('src') !== src) {
        stage.classList.remove('playing-film');
        video.src = src;
      }
      video.play().catch(() => { if (version === request) actionLabel(false); });
    }
    video.addEventListener('playing', () => { stage.classList.add('playing-film'); actionLabel(true); });
    video.addEventListener('pause', () => actionLabel(false));
    video.addEventListener('error', () => { stage.classList.remove('playing-film'); control.hidden = true; });
    control.addEventListener('click', () => {
      userPaused = !video.paused;
      updatePlayback();
    });
    phone.addEventListener('change', () => { stage.classList.remove('playing-film'); updatePlayback(); });
    motion.addEventListener('change', () => { userPaused = motion.matches; updatePlayback(); });
    document.addEventListener('visibilitychange', updatePlayback);
    new IntersectionObserver(entries => {
      visible = entries[0].isIntersecting;
      updatePlayback();
    }).observe(stage);
    control.hidden = false;
    actionLabel(false);
    updatePlayback();
  }

  const directory = document.querySelector('.directory');
  if (directory) {
    const query = directory.querySelector('#directory-query');
    const floor = directory.querySelector('[name="directory-floor"]');
    const rows = Array.from(directory.querySelectorAll('tbody tr'));
    const normalize = text => text.toLowerCase().replace(/[^a-z0-9]+/g, ' ').trim();
    function filterDirectory() {
      const words = normalize(query.value).split(' ').filter(Boolean);
      let total = 0;
      for (const row of rows) {
        const cells = [...row.cells].map(cell => cell.textContent);
        const searchable = normalize(cells[0] + ' oficina suite ' + cells[2] + ' ' + cells[1] + ' floor');
        const matches = (floor.value === 'all' || row.dataset.floor === floor.value) && words.every(word => searchable.includes(word));
        row.hidden = !matches;
        if (matches) total++;
      }
      directory.querySelector('.directory-count').textContent = total + (es ? (total === 1 ? ' empresa' : ' empresas') : (total === 1 ? ' business' : ' businesses'));
      directory.querySelector('.directory-empty').hidden = total > 0;
    }
    query.addEventListener('input', filterDirectory);
    floor.addEventListener('change', filterDirectory);
    directory.querySelector('#clear-directory').addEventListener('click', () => {
      query.value = ''; floor.value = 'all'; filterDirectory(); query.focus();
    });
  }

  // The suite URL remains a standalone link. Keep the visitor's place when
  // they explicitly return from a suite opened in this tab.
  const visitKey = 'summit-availability-visit';
  function readVisit() {
    try { return JSON.parse(sessionStorage.getItem(visitKey)) || {}; }
    catch { return {}; }
  }
  function saveVisit(visit) {
    try { sessionStorage.setItem(visitKey, JSON.stringify(visit)); } catch {}
  }

  const inventory = document.querySelector('.availability');
  if (inventory) {
    const rows = [...inventory.querySelectorAll('tr[data-suite]')];
    const plans = [...inventory.querySelectorAll('.floor-view')];
    const floorChoices = [...inventory.querySelectorAll('[data-floor-choice]')];
    const suiteLinks = [...inventory.querySelectorAll('[data-select]')];
    const fit = inventory.querySelector('[name="fit"]');
    const count = inventory.querySelector('.inventory-count');
    const heading = inventory.querySelector('.inventory-heading h3');
    const mapLinks = new Map(suiteLinks.filter(link => link.closest('svg')).map(link => [link.dataset.select,link]));
    const floorExists = n => plans.some(plan => plan.dataset.floor === n);
    let floor;
    const drawer = document.getElementById('suite-drawer');
    const canSlide = typeof drawer?.showModal === 'function';
    const panelContent = drawer?.querySelector('.drawer-content');
    const reduced = window.matchMedia('(prefers-reduced-motion: reduce)');
    let invoker;
    let panelAnimation;

    function slidePanel(keyframes, duration) {
      panelAnimation?.cancel();
      if (reduced.matches || !drawer.animate) return null;
      panelAnimation = drawer.animate(keyframes, {duration, easing:'cubic-bezier(.2,.72,.22,1)'});
      return panelAnimation;
    }

    function openSuite(id, trigger) {
      const template = document.getElementById('detail-' + id);
      if (!canSlide || !template) return false;
      if (drawer.open && drawer.dataset.suite === id && !drawer.classList.contains('is-closing')) return true;
      panelContent.replaceChildren(template.content.cloneNode(true));
      invoker = trigger || rows.find(row => row.dataset.suite === id)?.querySelector('a');
      drawer.dataset.suite = id;
      drawer.classList.remove('is-closing');
      document.documentElement.classList.add('suite-open');
      if (!drawer.open) drawer.showModal();
      drawer.scrollTop = 0;
      drawer.querySelector('.drawer-close').focus({preventScroll:true});
      slidePanel([{transform:'translateX(100%)'},{transform:'translateX(0)'}], 430);
      return true;
    }

    async function hideSuite() {
      if (!drawer?.open || drawer.classList.contains('is-closing')) return;
      drawer.classList.add('is-closing');
      const animation = slidePanel([{transform:'translateX(0)'},{transform:'translateX(100%)'}], 240);
      if (animation) {
        try { await animation.finished; } catch { return; }
      }
      drawer.close();
      drawer.classList.remove('is-closing');
      document.documentElement.classList.remove('suite-open');
      panelContent.replaceChildren();
      delete drawer.dataset.suite;
      invoker?.focus({preventScroll:true});
    }

    function dismissSuite() {
      if (drawer.classList.contains('is-closing')) return;
      if (history.state?.summitSuiteDrawer) {
        history.back();
      } else {
        const url = new URL(location.href);
        url.searchParams.delete('detail');
        url.hash = 'availability';
        history.replaceState(history.state, '', url);
        hideSuite();
      }
    }

    if (canSlide) {
      suiteLinks.filter(link => document.getElementById('detail-' + link.dataset.select)).forEach(link => link.setAttribute('aria-haspopup','dialog'));
      drawer.querySelector('.drawer-close').addEventListener('click', dismissSuite);
      drawer.addEventListener('cancel', event => {
        event.preventDefault();
        dismissSuite();
      });
      drawer.addEventListener('click', event => {
        if (event.target === drawer) {
          const bounds = drawer.getBoundingClientRect();
          if (event.clientX < bounds.left || event.clientX > bounds.right) dismissSuite();
        }
        const tourLink = event.target.closest('.leasing-actions a[href$="#tour"]');
        if (!tourLink || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
        event.preventDefault();
        const url = new URL(location.href);
        url.searchParams.delete('detail');
        url.searchParams.set('suite',drawer.dataset.suite);
        url.hash = 'tour';
        history.replaceState(null, '', url);
        syncTourSuite();
        hideSuite().then(() => {
          const section = document.getElementById('tour');
          const title = section.querySelector('h2');
          title.tabIndex = -1;
          title.focus({preventScroll:true});
          section.scrollIntoView({behavior:reduced.matches ? 'instant' : 'smooth'});
        });
      });
    }


    function render() {
      const active = floorChoices.find(link => link.dataset.floorChoice === floor);
      for (const link of floorChoices) {
        if (link === active) link.setAttribute('aria-current', 'true');
        else link.removeAttribute('aria-current');
      }
      for (const plan of plans) plan.hidden = plan.dataset.floor !== floor;
      let matches = 0;
      for (const row of rows) {
        const id = row.dataset.suite;
        const teamMatch = fit.value === 'all' || (+fit.value >= +row.dataset.min && +fit.value <= +row.dataset.max);
        row.hidden = row.dataset.floor !== floor || !teamMatch;
        row.classList.remove('selected');
        if (!row.hidden) matches++;
        const marker = mapLinks.get(id);
        if (marker) {
          marker.classList.toggle('filtered', !teamMatch);
          marker.classList.remove('current');
        }
      }
      heading.textContent = es ? 'Oficinas de la ' + active.firstChild.textContent.trim().toLowerCase() : active.firstChild.textContent.trim() + ' suites';
      count.textContent = es
        ? matches + (matches === 1 ? ' oficina' : ' oficinas') + (fit.value === 'all' ? (matches === 1 ? ' disponible' : ' disponibles') : ' para este tamaño de equipo')
        : matches + (matches === 1 ? ' suite' : ' suites') + (fit.value === 'all' ? ' available' : ' matching this team size');
      inventory.querySelector('.empty').hidden = matches !== 0;
      for (const link of suiteLinks) {
        const url = new URL(link.getAttribute('href'), location.href);
        if (fit.value === 'all') url.searchParams.delete('fit');
        else url.searchParams.set('fit', fit.value);
        link.setAttribute('href', url.pathname + url.search + url.hash);
      }
    }
    function readLocation() {
      const query = new URLSearchParams(location.search);
      const suiteId = query.get('detail') || location.hash.match(/^#suite-(\d+)$/)?.[1] || query.get('suite');
      const selected = rows.find(row => row.dataset.suite === suiteId);
      const requested = query.get('floor') || location.hash.match(/^#floor-([12])$/)?.[1] || selected?.dataset.floor;
      floor = floorExists(requested) ? requested : floorExists('2') ? '2' : plans[0].dataset.floor;
      fit.value = [...fit.options].some(option => option.value === query.get('fit')) ? query.get('fit') : 'all';
      render();
      if (!openSuite(query.get('detail'))) hideSuite();
    }
    function setLocation() {
      const url = new URL(location.href);
      url.searchParams.set('floor', floor);
      url.searchParams.delete('suite');
      if (fit.value === 'all') url.searchParams.delete('fit');
      else url.searchParams.set('fit', fit.value);
      url.hash = 'availability';
      history.replaceState(history.state, '', url);
      syncTourSuite();
      render();
    }
    for (const link of floorChoices) {
      link.addEventListener('click', event => {
        if (event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
        event.preventDefault();
        floor = link.dataset.floorChoice;
        setLocation();
      });
    }
    fit.addEventListener('change', setLocation);
    inventory.querySelector('#reset').addEventListener('click', () => {
      fit.value = 'all';
      setLocation();
      fit.focus();
    });
    function highlight(id) {
      rows.forEach(row => row.classList.toggle('selected', row.dataset.suite === id));
      mapLinks.forEach((link,n) => link.classList.toggle('current', n === id));
    }
    const surfaces = [...rows, ...mapLinks.values()];
    for (const surface of surfaces) {
      const id = surface.dataset.suite || surface.dataset.select;
      surface.addEventListener('pointerenter', () => highlight(id));
      surface.addEventListener('pointerleave', () => highlight(inventory.querySelector('[data-select]:focus-visible')?.dataset.select));
      surface.addEventListener('focusin', () => highlight(id));
      surface.addEventListener('focusout', () => highlight(null));
    }
    inventory.addEventListener('click', event => {
      const zoom = event.target.closest('.map-zoom');
      if (zoom) {
        const surface = document.getElementById(zoom.getAttribute('aria-controls'));
        const enlarged = surface.classList.toggle('is-zoomed');
        const name = surface.closest('.floor-view').getAttribute('aria-label').toLowerCase();
        zoom.setAttribute('aria-pressed', enlarged);
        zoom.setAttribute('aria-label', (es ? (enlarged ? 'Ajustar ' : 'Ampliar ') : (enlarged ? 'Fit ' : 'Enlarge ')) + name);
        zoom.textContent = enlarged ? (es ? 'Ajustar plano' : 'Fit plan') : (es ? 'Ampliar plano' : 'Enlarge plan');
        surface.scrollLeft = enlarged ? (surface.scrollWidth - surface.clientWidth)/2 : 0;
        surface.scrollTop = 0;
        return;
      }
      if (event.metaKey || event.ctrlKey || event.shiftKey || event.altKey || event.button !== 0) return;
      const link = event.target.closest('[data-select]');
      if (link) {
        if (openSuite(link.dataset.select, link)) {
          event.preventDefault();
          const url = new URL(location.href);
          url.searchParams.set('detail', link.dataset.select);
          url.searchParams.set('floor', floor);
          url.hash = 'availability';
          history.pushState({...history.state, summitSuiteDrawer:true}, '', url);
          return;
        }
        const atlas = link.closest('svg');
        saveVisit({suite:link.dataset.select, floor, fit:fit.value, origin:atlas ? 'map' : 'list', y:window.scrollY});
      } else {
        const row = event.target.closest('tr[data-suite]');
        if (row && !event.target.closest('a') && !window.getSelection()?.toString()) row.querySelector('a').click();
      }
    });
    readLocation();
    window.addEventListener('popstate', readLocation);
    const visit = readVisit();
    if (visit.restore && visit.floor === floor && visit.fit === fit.value) {
      saveVisit({...visit,restore:false});
      window.addEventListener('pageshow', () => {
        window.scrollTo({top:visit.y,behavior:'instant'});
      },{once:true});
    }
  }

  const back = document.querySelector('.return-to-floor');
  if (back) {
    const sheet = back.closest('.leasing-sheet');
    const visit = readVisit();
    const url = new URL(back.href);
    const fit = new URLSearchParams(location.search).get('fit') || 'all';
    if (fit !== 'all') url.searchParams.set('fit', fit);
    const matches = visit.suite === sheet.dataset.suite && visit.floor === sheet.dataset.floor && visit.fit === fit;
    if (matches && visit.origin === 'map') url.hash = 'floor-' + visit.floor;
    back.href = url.href;
    if (matches) back.addEventListener('click', event => {
      if (!event.metaKey && !event.ctrlKey && !event.shiftKey && !event.altKey) saveVisit({...visit,restore:true});
    });
  }

  document.querySelectorAll('form[data-kind]').forEach(form => {
    const submit = form.querySelector('[type="submit"]');
    let receipt;
    let receiptSuite;
    form.addEventListener('input', () => { receipt = null; form.querySelector('.form-status').textContent = ''; });
    form.addEventListener('submit', event => {
      event.preventDefault();
      if (!form.reportValidity()) return;
      const status = form.querySelector('.form-status');
      const maintenance = form.dataset.kind === 'maintenance';
      const suite = maintenance ? '' : syncTourSuite();
      const type = maintenance ? 'Maintenance' : 'Tour';
      try {
        const storagePrefix = 'summit-preview-' + form.dataset.kind + '-';
        if (!receipt || receiptSuite !== suite || sessionStorage.getItem(storagePrefix + receipt) === null) {
          const reference = (maintenance ? 'M-' : 'T-') + crypto.randomUUID().slice(0, 8).toUpperCase();
          const record = { reference, type, time: new Date().toISOString() };
          if (suite) record.suite = suite;
          if (maintenance) record.subject = form.elements.issue.value;
          sessionStorage.setItem(storagePrefix + reference, JSON.stringify(record));
          receipt = reference;
          receiptSuite = suite;
        }
        status.textContent = es
          ? 'Comprobante de prueba ' + receipt + ' guardado en esta pestaña. ' + (maintenance ? 'No se envió una orden de trabajo.' : 'No se ha reservado una visita.')
          : type + ' test receipt ' + receipt + ' saved in this tab. ' + (maintenance ? 'No work order was sent.' : 'No tour has been booked.');
        if (suite) status.textContent += es ? ' Oficina ' + suite + '.' : ' Suite ' + suite + '.';
      } catch {
        status.textContent = (es ? 'El navegador no pudo guardar el comprobante. Los datos siguen en el formulario.' : 'The browser could not save this test receipt. Your entries are still here.');
      }
      status.focus();
    });
    submit.disabled = false;
  });

  const clearReceipts = document.getElementById('clear-receipts');
  if (clearReceipts) {
    clearReceipts.addEventListener('click', () => {
      const status = document.getElementById('receipt-status');
      try {
        const keys = Object.keys(sessionStorage).filter(key => key === visitKey || /^summit-preview-(leasing-T|maintenance-M)-[0-9A-F]{8}$/.test(key));
        for (const key of keys) sessionStorage.removeItem(key);
        status.textContent = keys.length ? (es ? 'Se borraron los comprobantes y el historial de oficinas de esta pestaña.' : 'Receipts and suite history cleared from this tab.') : (es ? 'No hay registros de Summit en esta pestaña.' : 'There are no Summit records in this tab.');
      } catch {
        status.textContent = (es ? 'El almacenamiento no está disponible. Puede borrar los datos del sitio en los ajustes del navegador.' : 'Storage is unavailable. You can clear site data in your browser settings.');
      }
    });
  }
})();
