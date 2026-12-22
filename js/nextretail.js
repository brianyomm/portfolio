// Plays clips while they are on screen. Without this script, clips keep their native controls.
(function () {
  if (!('IntersectionObserver' in window)) return;
  var calm = window.matchMedia('(prefers-reduced-motion: reduce)').matches ||
    !!(navigator.connection && navigator.connection.saveData);

  document.querySelectorAll('.nr-media video').forEach(function (video) {
    var held = calm; // true once the visitor (or their settings) wants it paused
    var button = document.createElement('button');
    button.type = 'button';
    button.className = 'nr-toggle';

    function label() {
      var word = video.paused ? 'Play' : 'Pause';
      button.textContent = word;
      button.setAttribute('aria-label', word + ' clip: ' + video.getAttribute('aria-label'));
    }
    function play() {
      var started = video.play();
      if (started) started.catch(label); // autoplay blocked: the button still says Play
    }

    video.controls = false;
    video.muted = true;
    video.after(button);
    video.addEventListener('play', label);
    video.addEventListener('pause', label);
    button.addEventListener('click', function () {
      held = !video.paused;
      if (held) video.pause(); else play();
    });
    label();

    new IntersectionObserver(function (entries) {
      var ratio = entries[entries.length - 1].intersectionRatio;
      if (ratio === 0) video.pause();
      else if (ratio >= 0.35 && !held) play();
    }, { threshold: [0, 0.35] }).observe(video);
  });
})();
