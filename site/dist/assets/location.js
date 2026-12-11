(() => {
  const section = document.getElementById('location');
  const points = section.querySelectorAll('.destination-map [data-destination]');
  const pointer = window.matchMedia('(any-hover: hover) and (any-pointer: fine)');
  let hovered = null;
  let focused = null;

  function highlight() {
    const name = hovered || focused;
    for (const point of points) {
      point.classList.toggle('is-active', point.dataset.destination === name);
    }
  }

  for (const link of section.querySelectorAll('a[data-map-place]')) {
    link.addEventListener('pointerenter', event => {
      if (!pointer.matches || event.pointerType === 'touch') return;
      hovered = link.dataset.mapPlace;
      highlight();
    });
    link.addEventListener('pointerleave', () => {
      hovered = null;
      highlight();
    });
    link.addEventListener('focus', () => {
      focused = link.matches(':focus-visible') ? link.dataset.mapPlace : null;
      if (focused) hovered = null;
      highlight();
    });
    link.addEventListener('blur', () => {
      focused = null;
      highlight();
    });
  }
})();
