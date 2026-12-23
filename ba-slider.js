/* Drag-to-reveal before/after comparison slider on the homepage. */
(function () {
  var slider = document.getElementById('baSlider');
  if (!slider) return;

  var frame = slider.querySelector('.ba-slider__frame');
  var before = document.getElementById('baBefore');
  var handle = document.getElementById('baHandle');
  var dragging = false;

  function setPercent(pct) {
    pct = Math.max(0, Math.min(100, pct));
    before.style.clipPath = 'inset(0 ' + (100 - pct) + '% 0 0)';
    handle.style.left = pct + '%';
    handle.setAttribute('aria-valuenow', Math.round(pct));
  }

  function percentFromEvent(e) {
    var rect = frame.getBoundingClientRect();
    return ((e.clientX - rect.left) / rect.width) * 100;
  }

  function onPointerDown(e) {
    dragging = true;
    frame.setPointerCapture && frame.setPointerCapture(e.pointerId);
    setPercent(percentFromEvent(e));
  }

  function onPointerMove(e) {
    if (!dragging) return;
    setPercent(percentFromEvent(e));
  }

  function onPointerUp() {
    dragging = false;
  }

  frame.addEventListener('pointerdown', onPointerDown);
  frame.addEventListener('pointermove', onPointerMove);
  frame.addEventListener('pointerup', onPointerUp);
  frame.addEventListener('pointercancel', onPointerUp);

  handle.addEventListener('keydown', function (e) {
    var current = parseFloat(handle.style.left) || 50;
    if (e.key === 'ArrowLeft') { setPercent(current - 5); e.preventDefault(); }
    else if (e.key === 'ArrowRight') { setPercent(current + 5); e.preventDefault(); }
    else if (e.key === 'Home') { setPercent(0); e.preventDefault(); }
    else if (e.key === 'End') { setPercent(100); e.preventDefault(); }
  });
}());
