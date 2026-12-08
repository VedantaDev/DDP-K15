/* TemanPacil first-visit tour: vanilla JS, no dependencies. */
(function () {
  'use strict';

  var STORAGE_KEY = 'temanpacil_onboarding_v1';
  var node = document.getElementById('tour-i18n-data');
  if (!node) return;

  var i18n;
  try { i18n = JSON.parse(node.textContent); } catch (e) { return; }
  if (!i18n || !i18n.steps || !i18n.steps.length) return;

  // target: data-tour value; null means centered modal (no spotlight).
  var TARGETS = [null, 'search', 'filters', 'account'];
  var PAD = 8;

  var overlay, spot, card, titleEl, bodyEl, progressEl, skipBtn, backBtn, nextBtn;
  var index = 0, active = false, lastFocus = null;

  function storageGet() {
    try { return window.localStorage.getItem(STORAGE_KEY); } catch (e) { return null; }
  }
  function storageSet() {
    try { window.localStorage.setItem(STORAGE_KEY, '1'); } catch (e) { /* ignore */ }
  }

  function el(tag, cls, text) {
    var n = document.createElement(tag);
    if (cls) n.className = cls;
    if (text != null) n.textContent = text;
    return n;
  }

  function cloneOwl() {
    var src = document.querySelector('header a svg');
    if (!src) return null;
    var c = src.cloneNode(true);
    c.setAttribute('aria-hidden', 'true');
    // Avoid duplicate gradient ids from the navbar copy.
    c.querySelectorAll('[id]').forEach(function (n) { n.removeAttribute('id'); });
    return c;
  }

  function build() {
    overlay = el('div', 'tp-tour-overlay');
    spot = el('div', 'tp-tour-spot');
    card = el('div', 'tp-tour-card');
    card.setAttribute('role', 'dialog');
    card.setAttribute('aria-modal', 'true');
    card.setAttribute('aria-label', i18n.label || 'Tour');
    card.setAttribute('aria-live', 'polite');

    var head = el('div', 'tp-tour-head');
    var owl = el('div', 'tp-tour-owl');
    var svg = cloneOwl();
    if (svg) owl.appendChild(svg);
    titleEl = el('h2', 'tp-tour-title');
    progressEl = el('span', 'tp-tour-progress');
    head.appendChild(owl);
    head.appendChild(titleEl);
    head.appendChild(progressEl);

    bodyEl = el('p', 'tp-tour-body');

    var actions = el('div', 'tp-tour-actions');
    skipBtn = el('button', 'tp-tour-skip', i18n.skip);
    backBtn = el('button', 'tp-tour-btn tp-tour-back', i18n.back);
    nextBtn = el('button', 'tp-tour-btn tp-tour-next');
    [skipBtn, backBtn, nextBtn].forEach(function (b) { b.type = 'button'; });
    var right = el('div', 'tp-tour-right');
    right.appendChild(backBtn);
    right.appendChild(nextBtn);
    actions.appendChild(skipBtn);
    actions.appendChild(right);

    card.appendChild(head);
    card.appendChild(bodyEl);
    card.appendChild(actions);
    overlay.appendChild(spot);
    overlay.appendChild(card);

    skipBtn.addEventListener('click', function () { close(); });
    backBtn.addEventListener('click', function () { go(index - 1); });
    nextBtn.addEventListener('click', function () {
      if (index >= i18n.steps.length - 1) close(); else go(index + 1);
    });
    overlay.addEventListener('click', function (e) {
      if (e.target === overlay) close();
    });
  }

  function findTarget(i) {
    var key = TARGETS[i];
    if (!key) return null;
    var t = document.querySelector('[data-tour="' + key + '"]');
    if (!t) return null;
    var r = t.getBoundingClientRect();
    if (r.width < 2 || r.height < 2) return null;
    return t;
  }

  function centerCard() {
    spot.style.display = 'none';
    card.style.position = 'fixed';
    card.style.left = '50%';
    card.style.top = '50%';
    card.style.bottom = 'auto';
    card.style.transform = 'translate(-50%, -50%)';
  }

  function place() {
    if (!active) return;
    var target = findTarget(index);
    if (!target) { centerCard(); overlay.classList.add('tp-tour-dim'); return; }

    var r = target.getBoundingClientRect();
    var vw = window.innerWidth, vh = window.innerHeight;
    spot.style.display = 'block';
    spot.style.left = (r.left - PAD) + 'px';
    spot.style.top = (r.top - PAD) + 'px';
    spot.style.width = (r.width + PAD * 2) + 'px';
    spot.style.height = (r.height + PAD * 2) + 'px';
    overlay.classList.remove('tp-tour-dim');

    card.style.transform = 'none';
    if (vw < 640) {
      card.style.left = '12px';
      card.style.right = '12px';
      card.style.width = 'auto';
      card.style.top = 'auto';
      card.style.bottom = '12px';
      return;
    }
    card.style.right = 'auto';
    card.style.bottom = 'auto';
    card.style.width = '';
    var cw = card.offsetWidth, ch = card.offsetHeight;
    var below = r.bottom + PAD + 14;
    var top;
    if (below + ch <= vh - 12) top = below;
    else if (r.top - PAD - 14 - ch >= 12) top = r.top - PAD - 14 - ch;
    else top = Math.max(12, vh - ch - 12);
    var left = Math.min(Math.max(12, r.left), vw - cw - 12);
    card.style.left = left + 'px';
    card.style.top = top + 'px';
  }

  function render() {
    var s = i18n.steps[index];
    var last = index === i18n.steps.length - 1;
    titleEl.textContent = s.title;
    bodyEl.textContent = s.body;
    progressEl.textContent = (index + 1) + '/' + i18n.steps.length;
    backBtn.style.display = index === 0 ? 'none' : '';
    nextBtn.textContent = last ? i18n.start : i18n.next;
    skipBtn.style.display = last ? 'none' : '';

    var target = findTarget(index);
    if (target) {
      var key = TARGETS[index];
      if (key === 'account') {
        window.scrollTo(0, 0);
      } else {
        try { target.scrollIntoView({ block: 'center', behavior: 'auto' }); } catch (e) { /* ignore */ }
      }
    }
    place();
    nextBtn.focus({ preventScroll: true });
  }

  function go(i) {
    if (i < 0 || i >= i18n.steps.length) return;
    index = i;
    render();
  }

  function onKey(e) {
    if (!active) return;
    if (e.key === 'Escape') { e.preventDefault(); close(); return; }
    if (e.key === 'Tab') {
      var items = [skipBtn, backBtn, nextBtn].filter(function (b) { return b.style.display !== 'none'; });
      var first = items[0], lastItem = items[items.length - 1];
      if (e.shiftKey && document.activeElement === first) { e.preventDefault(); lastItem.focus(); }
      else if (!e.shiftKey && document.activeElement === lastItem) { e.preventDefault(); first.focus(); }
    }
  }

  var raf = 0;
  function onViewport() {
    if (!active || raf) return;
    raf = window.requestAnimationFrame(function () { raf = 0; place(); });
  }

  function open() {
    if (active) return;
    if (!overlay) build();
    active = true;
    index = 0;
    lastFocus = document.activeElement;
    document.body.appendChild(overlay);
    document.addEventListener('keydown', onKey, true);
    window.addEventListener('resize', onViewport);
    window.addEventListener('scroll', onViewport, true);
    render();
  }

  function close() {
    if (!active) return;
    active = false;
    storageSet();
    document.removeEventListener('keydown', onKey, true);
    window.removeEventListener('resize', onViewport);
    window.removeEventListener('scroll', onViewport, true);
    if (overlay && overlay.parentNode) overlay.parentNode.removeChild(overlay);
    if (lastFocus && typeof lastFocus.focus === 'function') {
      try { lastFocus.focus({ preventScroll: true }); } catch (e) { /* ignore */ }
    }
  }

  function init() {
    var btn = document.getElementById('tour-replay-btn');
    if (btn) btn.addEventListener('click', open);
    if (!storageGet()) window.setTimeout(open, 700);
  }

  window.TemanPacilTour = { open: open, close: close };

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
  else init();
})();
