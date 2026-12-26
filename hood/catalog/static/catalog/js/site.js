/* IZACO — اسکریپت مشترک ظاهری سایت */
(function () {
  'use strict';

  var htmlEl = document.documentElement;

  /* ---------- تغییر تم روشن / تیره ---------- */
  var themeBtn = document.getElementById('themeBtn');
  var iconSun = document.getElementById('iconSun');
  var iconMoon = document.getElementById('iconMoon');

  function syncThemeIcons() {
    var isLight = htmlEl.classList.contains('light');
    if (iconSun) iconSun.classList.toggle('hidden', isLight);
    if (iconMoon) iconMoon.classList.toggle('hidden', !isLight);
  }

  syncThemeIcons();

  if (themeBtn) {
    themeBtn.addEventListener('click', function () {
      var makeLight = !htmlEl.classList.contains('light');
      htmlEl.classList.toggle('light', makeLight);
      htmlEl.classList.toggle('dark', !makeLight);
      syncThemeIcons();
      try {
        localStorage.setItem('izaco-theme', makeLight ? 'light' : 'dark');
      } catch (e) {}
    });
  }

  /* ---------- منوی موبایل ---------- */
  var menuBtn = document.getElementById('menuBtn');
  var mobileMenu = document.getElementById('mobileMenu');
  var menuIconOpen = document.getElementById('menuIconOpen');
  var menuIconClose = document.getElementById('menuIconClose');

  function setMenu(open) {
    if (!mobileMenu || !menuBtn) return;
    mobileMenu.classList.toggle('hidden', !open);
    menuBtn.setAttribute('aria-expanded', open ? 'true' : 'false');
    if (menuIconOpen) menuIconOpen.classList.toggle('hidden', open);
    if (menuIconClose) menuIconClose.classList.toggle('hidden', !open);
  }

  if (menuBtn && mobileMenu) {
    menuBtn.addEventListener('click', function () {
      setMenu(mobileMenu.classList.contains('hidden'));
    });
    mobileMenu.querySelectorAll('a').forEach(function (a) {
      a.addEventListener('click', function () { setMenu(false); });
    });
    document.addEventListener('keydown', function (e) {
      if (e.key === 'Escape') setMenu(false);
    });
  }

  /* ---------- سایه و بلور هدر هنگام اسکرول ---------- */
  var header = document.querySelector('.site-header');
  function onScroll() {
    if (header) header.classList.toggle('is-scrolled', window.scrollY > 12);
  }
  window.addEventListener('scroll', onScroll, { passive: true });
  onScroll();

  /* ---------- پارالاکس ملایم کلاژ هرو ---------- */
  var collage = document.getElementById('heroCollage');
  var allowMotion = window.matchMedia('(hover:hover) and (prefers-reduced-motion: no-preference)').matches;
  if (collage && allowMotion) {
    var depthItems = collage.querySelectorAll('[data-depth]');
    collage.addEventListener('mousemove', function (e) {
      var r = collage.getBoundingClientRect();
      var x = (e.clientX - r.left) / r.width - 0.5;
      var y = (e.clientY - r.top) / r.height - 0.5;
      depthItems.forEach(function (el) {
        var d = parseFloat(el.getAttribute('data-depth')) || 5;
        el.style.transform = 'translate(' + (x * d).toFixed(1) + 'px, ' + (y * d).toFixed(1) + 'px) scale(1.035)';
      });
    });
    collage.addEventListener('mouseleave', function () {
      depthItems.forEach(function (el) { el.style.transform = ''; });
    });
  }

  /* ---------- اعداد فارسی و شمارنده‌ها ---------- */
  function toFaDigits(str) {
    return String(str).replace(/[0-9]/g, function (d) {
      return '۰۱۲۳۴۵۶۷۸۹'[d];
    });
  }

  function runCounter(el) {
    if (el.dataset.done === '1') return;
    el.dataset.done = '1';
    var target = parseInt(el.getAttribute('data-counter'), 10);
    if (isNaN(target)) return;
    var start = performance.now();
    var duration = 1200;
    function tick(now) {
      var p = Math.min((now - start) / duration, 1);
      var eased = 1 - Math.pow(1 - p, 3);
      el.textContent = toFaDigits(Math.round(target * eased));
      if (p < 1) requestAnimationFrame(tick);
    }
    requestAnimationFrame(tick);
  }

  /* ---------- ظهور عناصر هنگام اسکرول ---------- */
  var revealEls = document.querySelectorAll('.reveal');
  if (!('IntersectionObserver' in window)) {
    revealEls.forEach(function (el) {
      el.classList.add('visible');
      el.querySelectorAll('[data-counter]').forEach(runCounter);
    });
  } else {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        if (!entry.isIntersecting) return;
        entry.target.classList.add('visible');
        entry.target.querySelectorAll('[data-counter]').forEach(runCounter);
        if (entry.target.hasAttribute('data-counter')) runCounter(entry.target);
        io.unobserve(entry.target);
      });
    }, { threshold: 0.12, rootMargin: '0px 0px -20px 0px' });
    revealEls.forEach(function (el) { io.observe(el); });
  }

  /* ---------- کپی شماره تماس ---------- */
  document.querySelectorAll('[data-copy]').forEach(function (btn) {
    btn.addEventListener('click', function () {
      var text = btn.getAttribute('data-copy') || '';
      var label = btn.querySelector('[data-copy-label]');
      var original = label ? label.textContent : '';

      function done() {
        if (label) label.textContent = 'کپی شد!';
        btn.classList.add('text-gold', 'border-gold');
        setTimeout(function () {
          if (label) label.textContent = original;
          btn.classList.remove('text-gold', 'border-gold');
        }, 1800);
      }

      if (navigator.clipboard && navigator.clipboard.writeText) {
        navigator.clipboard.writeText(text).then(done).catch(function () {});
      } else {
        var ta = document.createElement('textarea');
        ta.value = text;
        document.body.appendChild(ta);
        ta.select();
        try { document.execCommand('copy'); done(); } catch (e) {}
        document.body.removeChild(ta);
      }
    });
  });
})();
