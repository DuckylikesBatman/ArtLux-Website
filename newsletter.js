document.querySelectorAll('.newsletter-form').forEach(function (form) {
  var button = form.querySelector('button[type="submit"]');
  var status = form.querySelector('.newsletter-status');
  var email = form.querySelector('input[type="email"]');

  form.addEventListener('input', function (event) { ArtLuxEnquiry.clear(event.target); });

  form.addEventListener('submit', async function (event) {
    event.preventDefault();
    if (button.disabled) return;

    var invalid = ArtLuxEnquiry.validate([email]);
    if (invalid) { invalid.reportValidity(); return; }

    button.disabled = true;
    status.className = 'newsletter-status';
    status.textContent = ArtLuxLang.t('footer.newsletter.sending');

    var error;
    try {
      error = await ArtLuxEnquiry.send(form, new FormData(form));
    } catch {
      error = 'error';
    } finally {
      button.disabled = false;
    }

    status.className = error ? 'newsletter-status error' : 'newsletter-status success';
    status.textContent = ArtLuxLang.t(error ? 'footer.newsletter.error' : 'footer.newsletter.success');
    if (!error) {
      form.reset();
      if (typeof gtag === 'function') gtag('event', 'generate_lead', { event_category: 'newsletter_signup' });
    }
  });
});
