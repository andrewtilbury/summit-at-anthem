// All messages stay inside the Summit origin. Never pass form contact details.
const origin = location.origin;
const frame = document.querySelector('iframe[data-summit-form]');
if (frame) {
  function sendSuite() {
    const requested = new URLSearchParams(location.search).get('suite');
    const suite = /^\d{3}$/.test(requested || '') && document.getElementById('suite-' + requested) ? requested : '';
    frame.contentWindow.postMessage({type: 'summit-suite', suite}, origin);
  }
  frame.addEventListener('load', sendSuite);
  window.addEventListener('pageshow', sendSuite);
  window.addEventListener('popstate', sendSuite);
  document.addEventListener('click', () => requestAnimationFrame(sendSuite));
  window.addEventListener('message', event => {
    if (event.source !== frame.contentWindow || event.origin !== origin) return;
    if (event.data?.type === 'summit-ready') sendSuite();
    if (event.data?.type === 'summit-height' && Number.isFinite(event.data.height))
      frame.style.height = Math.max(200, Math.min(5000, event.data.height + 12)) + 'px';
  });
} else if (window.parent !== window && document.querySelector('.frm-fluent-form')) {
  window.addEventListener('message', event => {
    if (event.source !== window.parent || event.origin !== origin || event.data?.type !== 'summit-suite') return;
    const input = document.querySelector('input[type="hidden"][name="suite"]');
    if (input) input.value = /^\d{3}$/.test(event.data.suite) ? event.data.suite : '';
  });
  window.parent.postMessage({type: 'summit-ready'}, origin);
  new ResizeObserver(() => window.parent.postMessage({type: 'summit-height', height: document.body.offsetHeight}, origin)).observe(document.body);
}
