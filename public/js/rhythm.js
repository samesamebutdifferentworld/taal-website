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

/* Typing on a phone: the floating bars step aside, and once the keyboard is up the field you're in sits
   in the space that's left, with its label (and any live preview marked data-keep) above it. One small
   move, only when it's needed, so the page doesn't jump about while you type. */
(function () {
  const touch = matchMedia('(hover: none) and (pointer: coarse)');
  const TEXT = 'input:not([type=checkbox]):not([type=radio]):not([type=color]):not([type=file]):not([type=range]):not([type=submit]):not([type=button]), textarea, select';
  const vv = window.visualViewport;
  let field = null, timer = 0;
  const scroller = (el) => {
    for (let p = el.parentElement; p && p !== document.body; p = p.parentElement) {
      const o = getComputedStyle(p).overflowY;
      if ((o === 'auto' || o === 'scroll') && p.scrollHeight > p.clientHeight + 2) return p;
    }
    return null;
  };
  // Anything pinned at the top while typing (a sticky preview) covers that much of the screen.
  const cover = () => {
    let h = 0;
    document.querySelectorAll('[data-keep-top]').forEach((x) => {
      const cs = getComputedStyle(x);
      if (cs.position === 'sticky' && x.offsetHeight) h = Math.max(h, x.offsetHeight + (parseFloat(cs.top) || 0));
    });
    return h;
  };
  function place() {
    if (!field || document.activeElement !== field) return;
    const top = (vv ? vv.offsetTop : 0) + cover() + 14;
    const bottom = (vv ? vv.offsetTop + vv.height : innerHeight) - 14;
    const box = field.closest('[data-keep]') || (field.id && document.querySelector(`label[for="${field.id}"]`)) || field.closest('label') || field;
    // The top of what should stay in sight: the label, or anything laid over above it (a live preview).
    const a = Math.min(box.getBoundingClientRect().top, field.getBoundingClientRect().top, ...[...box.children].map((c) => (c.offsetParent ? c.getBoundingClientRect().top : Infinity))), f = field.getBoundingClientRect();
    let d = 0;
    if (f.bottom > bottom) d = f.bottom - bottom;          // the field is under the keyboard
    if (a - d < top) d = a - top;                           // keep its label in sight too
    if (f.bottom - d > bottom) d = f.bottom - bottom;       // but never lose the field itself
    if (Math.abs(d) < 4) return;
    const sc = scroller(field);
    const smooth = matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth';
    if (sc) sc.scrollBy({ top: d, behavior: smooth }); else window.scrollBy({ top: d, behavior: smooth });
  }
  document.addEventListener('focusin', (e) => {
    if (!touch.matches || !e.target.matches || !e.target.matches(TEXT)) return;
    field = e.target;
    document.body.classList.add('typing');
    clearTimeout(timer);
    timer = setTimeout(place, 320); // after the keyboard has come up (and the browser's own scroll)
  });
  document.addEventListener('focusout', () => {
    setTimeout(() => { if (!document.activeElement || !document.activeElement.matches(TEXT)) { field = null; document.body.classList.remove('typing'); } }, 60);
  });
  if (vv) vv.addEventListener('resize', () => { if (field) { clearTimeout(timer); timer = setTimeout(place, 120); } });
})();
