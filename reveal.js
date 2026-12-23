/* Fades repeating content blocks in as they scroll into view. Adds
   .js-ready to <html> immediately so index.css can key the initial
   opacity:0 off it — without this class (JS disabled, or this script
   fails to load) everything stays fully visible by default. */
(function () {
  document.documentElement.classList.add('js-ready');

  if (!('IntersectionObserver' in window)) return;
  if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) return;

  /* Counts the homepage stats (300+ / 30+ / 7) up from 0 once scrolled
     into view, then leaves them alone — each element is unobserved
     before the animation starts so re-entering the viewport can't
     restart it. Zeroed out up front (not just at animation start) so
     JS-enabled visitors never see the final number flash before the
     count-up begins; the target/suffix are parsed and stored now,
     since by animation time the live text has already been zeroed. */
  const stats = Array.from(document.querySelectorAll('.home-stat strong'))
    .map((el) => {
      const match = el.textContent.match(/^(\d+)(.*)$/);
      if (!match) return null;
      const target = parseInt(match[1], 10);
      const suffix = match[2];
      el.textContent = '0' + suffix;
      return { el, target, suffix };
    })
    .filter(Boolean);

  if (stats.length) {
    const statObserver = new IntersectionObserver((entries) => {
      entries.forEach((entry) => {
        if (!entry.isIntersecting) return;
        statObserver.unobserve(entry.target);

        const stat = stats.find((s) => s.el === entry.target);
        if (!stat) return;
        const duration = 1400;
        const start = performance.now();

        function tick(now) {
          const progress = Math.min((now - start) / duration, 1);
          const eased = 1 - Math.pow(1 - progress, 3);
          stat.el.textContent = Math.round(eased * stat.target) + stat.suffix;
          if (progress < 1) requestAnimationFrame(tick);
        }
        requestAnimationFrame(tick);
      });
    }, { threshold: 0.15, rootMargin: '0px 0px -40px 0px' });

    stats.forEach((s) => statObserver.observe(s.el));
  }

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
