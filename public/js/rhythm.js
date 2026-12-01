/* taal Rhythm on the website: the floating header lifts on scroll, the phone pill shows the way on,
   and swipe rows keep their beats in time with what's on screen. No tracking, nothing sent anywhere. */
(function () {
  var nav = document.querySelector('body > nav');
  if (nav) {
    var lift = function () { nav.classList.toggle('lifted', window.scrollY > 24); };
    addEventListener('scroll', lift, { passive: true }); lift();
  }

  // the phone pill: shown once the page's first way on has scrolled away, hidden again wherever
  // another way on (the demo form, the closing band, the footer) is already on screen
  var go = document.querySelector('.float-go');
  if (go && 'IntersectionObserver' in window) {
    var start = document.querySelector('[data-float-start]') || document.querySelector('.head .go, .head');
    var stops = document.querySelectorAll('[data-float-stop], .coda, section.demo, body > footer');
    var past = !start, seen = new Set();
    var show = function () { var on = past && seen.size === 0; go.classList.toggle('on', on); if (!go.classList.contains('live')) document.body.classList.toggle('float-on', on); };
    if (start) new IntersectionObserver(function (es) {
      es.forEach(function (e) { past = !e.isIntersecting && e.boundingClientRect.top < 0; }); show();
    }).observe(start);
    var io = new IntersectionObserver(function (es) {
      es.forEach(function (e) { if (e.isIntersecting) seen.add(e.target); else seen.delete(e.target); }); show();
    }, { rootMargin: '0px 0px -60px 0px' });
    stops.forEach(function (s) { io.observe(s); });
  }

  // swipe rows: beats under the row fill in for the card in view, and take you to a card when tapped
  document.querySelectorAll('[data-swipe]').forEach(function (row) {
    var beats = document.getElementById(row.getAttribute('data-swipe'));
    if (!beats) return;
    var cards = Array.prototype.slice.call(row.children);
    var dots = Array.prototype.slice.call(beats.querySelectorAll('button'));
    var mark = function () {
      var left = row.getBoundingClientRect().left + parseFloat(getComputedStyle(row).paddingLeft || 0), best = 0, bestD = 1e9;
      cards.forEach(function (c, i) { var d = Math.abs(c.getBoundingClientRect().left - left); if (d < bestD) { bestD = d; best = i; } });
      if (row.scrollLeft + row.clientWidth >= row.scrollWidth - 4) best = cards.length - 1;
      dots.forEach(function (d, i) { d.classList.toggle('on', i === best); d.setAttribute('aria-current', i === best ? 'true' : 'false'); });
    };
    row.addEventListener('scroll', function () { requestAnimationFrame(mark); }, { passive: true });
    dots.forEach(function (d, i) {
      d.addEventListener('click', function () { row.scrollBy({ left: cards[i].getBoundingClientRect().left - row.getBoundingClientRect().left - parseFloat(getComputedStyle(row).paddingLeft || 0), behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth' }); });
    });
    mark();
  });
})();
