import * as CookieConsent from 'vanilla-cookieconsent';
import 'vanilla-cookieconsent/dist/cookieconsent.css';

const es = document.documentElement.lang.startsWith('es');
const id = document.querySelector('meta[name="summit-ga4"]')?.content;
const valid = /^G-[A-Z0-9]+$/.test(id || '');
const labels = (spanish) => {
  const title = spanish ? 'Preferencias de privacidad' : 'Privacy preferences';
  const accept = spanish ? 'Aceptar analíticas' : 'Allow analytics';
  const reject = spanish ? 'Solo necesarias' : 'Necessary only';
  const manage = spanish ? 'Preferencias de cookies' : 'Cookie settings';
  const description = spanish
    ? 'Con su permiso medimos qué suites y planos interesan a los visitantes.'
    : 'With your permission, we measure which suites and floor plans interest visitors.';
  return {
    consentModal: { title, description, acceptAllBtn: accept, acceptNecessaryBtn: reject, showPreferencesBtn: manage },
    preferencesModal: { title, acceptAllBtn: accept, acceptNecessaryBtn: reject,
      savePreferencesBtn: spanish ? 'Guardar' : 'Save preferences', closeIconLabel: spanish ? 'Cerrar' : 'Close',
      sections: [{ title: spanish ? 'Necesarias' : 'Necessary', linkedCategory: 'necessary',
        description: spanish ? 'Guardan sus preferencias.' : 'These remember your privacy preferences.' },
        {title: spanish ? 'Analíticas' : 'Analytics', description, linkedCategory: 'analytics'}] }
  };
};
let started = false;
function sync() {
  if (!valid) return;
  const allowed = CookieConsent.acceptedCategory('analytics');
  window['ga-disable-' + id] = !allowed;
  if (!allowed || started) return;
  started = true;
  window.dataLayer = window.dataLayer || [];
  window.gtag = function () { window.dataLayer.push(arguments); };
  window.gtag('js', new Date());
  window.gtag('config', id, {page_location: location.origin + location.pathname, page_referrer: '', allow_google_signals: false});
  const tag = document.createElement('script');
  tag.src = 'https://www.googletagmanager.com/gtag/js?id=' + encodeURIComponent(id);
  document.head.append(tag);
}
CookieConsent.run({ mode: 'opt-in', categories: {necessary: {enabled:true,readOnly:true},
  analytics: {autoClear: {cookies:[{name:/^_ga($|_)/}]}}}, language: {
  default: es ? 'es' : 'en', translations:{en:labels(false),es:labels(true)}}, onConsent:sync,onChange:sync });
const footer = document.querySelector('footer');
if (footer) {
  const button = document.createElement('button');
  button.type = 'button';
  button.textContent = es ? 'Preferencias de cookies' : 'Cookie settings';
  button.addEventListener('click', () => CookieConsent.showPreferences());
  footer.append(button);
}
function track(name, suite) {
  if (!started || !CookieConsent.acceptedCategory('analytics')) return;
  const fields = {language: es ? 'es' : 'en', page_location:location.origin + location.pathname};
  if (/^\d{3}$/.test(suite || '')) fields.suite = suite;
  window.gtag('event', name, fields);
}
document.addEventListener('click', event => {
  const link = event.target.closest('a[href]');
  if (!link) return;
  const href = link.getAttribute('href');
  if (/^tel:/i.test(href)) track('click_to_call');
  else if (/\.pdf(?:[?#]|$)/i.test(href)) track('suite_pdf_download', href.match(/leasing-(\d{3})/)?.[1]);
  else if (/suites\/\d{3}/.test(href)) track('suite_detail_click', href.match(/suites\/(\d{3})/)?.[1]);
});
// Dispatch only from the leasing form's confirmed server-success callback.
document.addEventListener('summit:leasing-confirmed', event => track('generate_lead', event.detail?.suite));
