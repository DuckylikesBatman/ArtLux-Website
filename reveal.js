/* Fades repeating content blocks in as they scroll into view. Adds
   .js-ready to <html> immediately so index.css can key the initial
   opacity:0 off it — without this class (JS disabled, or this script
   fails to load) everything stays fully visible by default. */
(function () {
  document.documentElement.classList.add('js-ready');

  if (!('IntersectionObserver' in window)) return;
  if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) return;

  const selector = [
    '.section__header', '.step', '.card', '.portfolio-card', '.project-card',
    '.gallery-item', '.service-card', '.process-card', '.info-card',
    '.policy-card', '.policy-section', '.faq-item', '.partner-tile',
    '.contact-item', '.crew__item', '.thanks-card'
  ].join(', ');

  const targets = document.querySelectorAll(selector);
  if (!targets.length) return;

  const observer = new IntersectionObserver((entries) => {
    entries.forEach((entry) => {
      if (!entry.isIntersecting) return;
      entry.target.classList.add('is-visible');
      observer.unobserve(entry.target);
    });
  }, { threshold: 0.15, rootMargin: '0px 0px -40px 0px' });

  targets.forEach((el, i) => {
    el.classList.add('al-reveal');
    el.style.animationDelay = (i % 4) * 90 + 'ms';
    observer.observe(el);
  });
}());
