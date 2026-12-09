/* ============================================================
   ArtLux – consent.js
   Cookie/analytics consent banner. Gates Google Analytics (gtag.js)
   behind an explicit visitor choice. The GA stub in every page's
   <head> only queues calls into window.dataLayer — this file decides
   whether the real gtag.js script (the thing that actually sends
   data to Google) ever gets loaded.
   ============================================================ */
(function () {
  var STORAGE_KEY = 'artlux-consent';
  var GA_ID = 'G-K633438JBQ';

  function getChoice() {
    try { return localStorage.getItem(STORAGE_KEY); } catch (e) { return null; }
  }
  function setChoice(value) {
    try { localStorage.setItem(STORAGE_KEY, value); } catch (e) {}
  }

  function applyChoice(choice) {
    // Official GA opt-out flag: gtag.js checks this before sending any hit.
    window['ga-disable-' + GA_ID] = choice !== 'accepted';
    if (choice === 'accepted') loadGA();
  }

  var gaLoaded = false;
  function loadGA() {
    if (gaLoaded) return;
    gaLoaded = true;
    var s = document.createElement('script');
    s.async = true;
    s.src = 'https://www.googletagmanager.com/gtag/js?id=' + GA_ID;
    document.head.appendChild(s);
  }

  // Apply any existing choice immediately — no need to wait for anything.
  var existing = getChoice();
  if (existing) applyChoice(existing);

  function t(key, fallback) {
    return (window.ArtLuxLang && window.ArtLuxLang.t(key)) || fallback;
  }

  var banner, prefsLink;

  function buildBanner() {
    if (banner) return banner;
    banner = document.createElement('div');
    banner.id = 'cookieBanner';
    banner.className = 'cookie-banner';
    banner.setAttribute('role', 'dialog');
    banner.setAttribute('aria-live', 'polite');
    banner.setAttribute('aria-label', 'Cookie notice');
    banner.hidden = true;
    banner.innerHTML =
      '<div class="cookie-banner__inner">' +
        '<p class="cookie-banner__text" data-i18n="cookie.text"></p>' +
        '<div class="cookie-banner__actions">' +
          '<button type="button" class="cookie-banner__decline" data-i18n="cookie.decline"></button>' +
          '<button type="button" class="cookie-banner__accept" data-i18n="cookie.accept"></button>' +
        '</div>' +
      '</div>';
    document.body.appendChild(banner);

    banner.querySelector('.cookie-banner__accept').addEventListener('click', function () {
      setChoice('accepted');
      applyChoice('accepted');
      hideBanner();
    });
    banner.querySelector('.cookie-banner__decline').addEventListener('click', function () {
      setChoice('declined');
      applyChoice('declined');
      hideBanner();
    });

    refreshBannerText();
    return banner;
  }

  function refreshBannerText() {
    if (!banner) return;
    var textEl = banner.querySelector('.cookie-banner__text');
    textEl.innerHTML = t('cookie.text',
      'We use Google Analytics to understand how visitors use this site. You can accept or decline — essential site features work either way.') +
      ' <a href="privacy.html">' + t('cookie.link', 'Read our Privacy Policy') + '</a>.';
    banner.querySelector('.cookie-banner__decline').textContent = t('cookie.decline', 'Decline');
    banner.querySelector('.cookie-banner__accept').textContent = t('cookie.accept', 'Accept');
  }

  function showBanner() {
    buildBanner();
    refreshBannerText();
    banner.hidden = false;
    requestAnimationFrame(function () { banner.classList.add('is-visible'); });
  }

  function hideBanner() {
    if (!banner) return;
    banner.classList.remove('is-visible');
    setTimeout(function () { banner.hidden = true; }, 300);
  }

  function addPreferencesLink() {
    var legalList = document.querySelector('.footer-links[aria-label="Legal"] ul');
    if (!legalList || prefsLink) return;
    var li = document.createElement('li');
    prefsLink = document.createElement('a');
    prefsLink.href = '#';
    prefsLink.setAttribute('data-i18n', 'footer.cookiePrefs');
    prefsLink.textContent = t('footer.cookiePrefs', 'Cookie Preferences');
    prefsLink.addEventListener('click', function (e) {
      e.preventDefault();
      showBanner();
    });
    li.appendChild(prefsLink);
    legalList.appendChild(li);
  }

  function init() {
    addPreferencesLink();
    if (!getChoice()) showBanner();
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', init);
  } else {
    init();
  }

  document.addEventListener('artlux:langchange', function () {
    refreshBannerText();
    if (prefsLink) prefsLink.textContent = t('footer.cookiePrefs', 'Cookie Preferences');
  });

  window.ArtLuxConsent = { open: showBanner };
}());
