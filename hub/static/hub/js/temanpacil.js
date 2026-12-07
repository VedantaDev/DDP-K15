/**
 * TemanPacil Interactive UI Controller
 * - Theme switcher (Light / Dark)
 * - Global '/' & 'Ctrl+K' search focus shortcut
 * - #tag chip renderer
 * - Progressive AJAX bookmark toggle
 * - Celebration modal controller
 */

function showToast(msg) {
  const container = document.getElementById('toast-container');
  if (!container || !msg) return;
  const el = document.createElement('div');
  el.className = 'toast-el pointer-events-auto px-4 py-2.5 rounded-2xl border text-xs sm:text-sm font-bold flex items-center gap-2';
  el.style.backgroundColor = 'var(--bg-surface)';
  el.style.borderColor = 'var(--border-strong)';
  el.style.boxShadow = 'var(--card-shadow)';
  el.style.color = 'var(--text-primary)';
  el.textContent = msg;
  container.appendChild(el);
  setTimeout(() => {
    el.style.opacity = '0';
    el.style.transition = 'opacity 0.2s ease';
    setTimeout(() => el.remove(), 220);
  }, 2600);
}

function toggleTheme() {
  const current = document.documentElement.getAttribute('data-theme') || 'light';
  const next = current === 'light' ? 'dark' : 'light';
  document.documentElement.setAttribute('data-theme', next);
  try {
    localStorage.setItem('temanpacil-theme', next);
  } catch (e) {}
  const i18n = window.TEMANPACIL_I18N || {};
  showToast(
    next === 'light'
      ? (i18n.themeLightToast || 'Mode Cerah aktif.')
      : (i18n.themeDarkToast || 'Mode Malam aktif.')
  );
}

function launchCelebrationConfetti() {
  if (typeof window.confetti !== 'function') return;

  const colors = ['#0EA5E9', '#14B8A6', '#8B5CF6', '#10B981', '#F59E0B', '#EC4899'];

  window.confetti({
    particleCount: 85,
    spread: 75,
    origin: { y: 0.62 },
    colors: colors,
    disableForReducedMotion: true,
  });

  setTimeout(() => {
    window.confetti({
      particleCount: 55,
      angle: 60,
      spread: 60,
      origin: { x: 0.12, y: 0.68 },
      colors: colors,
      disableForReducedMotion: true,
    });
    window.confetti({
      particleCount: 55,
      angle: 120,
      spread: 60,
      origin: { x: 0.88, y: 0.68 },
      colors: colors,
      disableForReducedMotion: true,
    });
  }, 240);
}

function openCelebrationModal(customTitle, customSubtitle) {
  const modal = document.getElementById('celebration-modal');
  if (!modal) return;
  const titleEl = document.getElementById('celebration-modal-title');
  const subtitleEl = document.getElementById('celebration-modal-subtitle');
  if (customTitle && titleEl) titleEl.textContent = customTitle;
  if (customSubtitle && subtitleEl) subtitleEl.textContent = customSubtitle;
  modal.classList.remove('hidden');
  modal.classList.add('flex');
  launchCelebrationConfetti();
}

function closeCelebrationModal() {
  const modal = document.getElementById('celebration-modal');
  if (!modal) return;
  modal.classList.add('hidden');
  modal.classList.remove('flex');
}

function _applyBookmarkButtonVisual(btn, isBookmarked, labelText) {
  if (!btn) return;
  btn.setAttribute('aria-pressed', isBookmarked ? 'true' : 'false');
  if (isBookmarked) {
    btn.style.backgroundColor = 'var(--sky-soft)';
    btn.style.borderColor = 'var(--sky)';
    btn.style.color = 'var(--sky)';
  } else {
    btn.style.backgroundColor = 'var(--bg-surface)';
    btn.style.borderColor = 'var(--border-main)';
    btn.style.color = 'var(--text-muted)';
  }
  const icon = btn.querySelector('[data-bookmark-icon]');
  if (icon) {
    icon.setAttribute('fill', isBookmarked ? 'currentColor' : 'none');
  }
  const label = btn.querySelector('[data-bookmark-label]');
  if (label && labelText) {
    label.textContent = labelText;
  }
}

document.addEventListener('keydown', (e) => {
  if (e.key === 'Escape') {
    closeCelebrationModal();
  }
  const active = document.activeElement;
  const isTyping =
    active &&
    (active.tagName === 'INPUT' ||
      active.tagName === 'TEXTAREA' ||
      active.tagName === 'SELECT' ||
      active.isContentEditable);

  if ((e.key === '/' && !isTyping) || ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === 'k')) {
    const searchBox = document.getElementById('smart-search-input');
    if (searchBox) {
      e.preventDefault();
      searchBox.focus();
      searchBox.select();
    }
  }
});

document.addEventListener('DOMContentLoaded', () => {
  const indexUrl = window.TEMANPACIL_INDEX_URL || '/';
  const i18n = window.TEMANPACIL_I18N || {};

  // Render comma-separated resource tags into #tag chips
  document.querySelectorAll('[data-raw-tags]').forEach((container) => {
    const raw = container.getAttribute('data-raw-tags') || '';
    const clickable = container.getAttribute('data-clickable-tags') === 'true';
    const tags = raw.split(',').map((t) => t.trim()).filter(Boolean);
    if (!tags.length) return;
    container.innerHTML = '';
    tags.forEach((tag) => {
      const clean = '#' + tag.replace(/^#+/, '');
      if (clickable) {
        const a = document.createElement('a');
        a.href = indexUrl + '?q=' + encodeURIComponent(tag.replace(/^#+/, ''));
        a.className = 'font-mono-code text-[11px] font-semibold px-2.5 py-0.5 rounded-full hover:underline transition-colors';
        a.style.backgroundColor = 'var(--sky-soft)';
        a.style.color = 'var(--sky)';
        a.textContent = clean;
        container.appendChild(a);
      } else {
        const span = document.createElement('span');
        span.className = 'font-mono-code text-[11px] font-medium px-2.5 py-0.5 rounded-full';
        span.style.backgroundColor = 'var(--bg-elevated)';
        span.style.color = 'var(--text-muted)';
        span.textContent = clean;
        container.appendChild(span);
      }
    });
  });

  // Progressive AJAX Bookmark Toggle
  document.querySelectorAll('form[data-bookmark-form]').forEach((form) => {
    form.addEventListener('submit', async (e) => {
      if (form.getAttribute('data-bookmark-reload') === 'true') {
        return;
      }
      e.preventDefault();
      e.stopPropagation();
      const btn = form.querySelector('[data-bookmark-btn]');
      const csrfInput = form.querySelector('input[name="csrfmiddlewaretoken"]');
      if (!btn || btn.disabled) return;

      btn.disabled = true;
      try {
        const resp = await fetch(form.action, {
          method: 'POST',
          headers: {
            'X-Requested-With': 'XMLHttpRequest',
            'Accept': 'application/json',
            'X-CSRFToken': csrfInput ? csrfInput.value : '',
          },
          credentials: 'same-origin',
        });
        if (!resp.ok) {
          form.submit();
          return;
        }
        const data = await resp.json();
        _applyBookmarkButtonVisual(btn, Boolean(data.bookmarked), data.label);
        if (data.toast) {
          showToast(data.toast);
        }
      } catch (err) {
        form.submit();
      } finally {
        btn.disabled = false;
      }
    });
  });

  // Trigger confetti celebration if server flagged a successful submission
  const celebrateFlag = document.querySelector('[data-celebrate-message]');
  if (celebrateFlag) {
    const messageText = celebrateFlag.getAttribute('data-celebrate-message') || '';
    const isReview = celebrateFlag.getAttribute('data-celebrate-kind') === 'review';
    if (isReview) {
      launchCelebrationConfetti();
      showToast(i18n.reviewSavedToast || 'Ulasan berhasil disimpan.');
    } else {
      openCelebrationModal(
        i18n.modalTitleDefault || 'Yeay! Tugas & Materi Berhasil Dikumpulkan!',
        messageText || i18n.modalSubtitleDefault || ''
      );
    }
  }
});  
// === Simple App/Game BGM Controller ===
const BGM_STATE_KEY = 'temanpacil-bgm-on';
const BGM_TIME_KEY = 'temanpacil-bgm-time';

function updateBgmUI(isPlaying) {
  const icon = document.getElementById('bgm-icon');
  const label = document.getElementById('bgm-label');
  if (icon) icon.textContent = isPlaying ? '🔊' : '🔇';
  if (label) label.textContent = isPlaying ? 'Sound: On' : 'Sound: Off';
}

function toggleBacksound() {
  const audio = document.getElementById('bg-music');
  if (!audio) return;

  if (audio.paused) {
    audio.volume = 0.2;
    audio.play()
      .then(() => {
        localStorage.setItem(BGM_STATE_KEY, 'true');
        updateBgmUI(true);
      })
      .catch(() => {
        showToast('Klik sekali lagi untuk menyalakan suara.');
      });
  } else {
    audio.pause();
    localStorage.setItem(BGM_STATE_KEY, 'false');
    updateBgmUI(false);
  }
}

document.addEventListener('DOMContentLoaded', () => {
  const audio = document.getElementById('bg-music');
  if (!audio) return;

  const isOn = localStorage.getItem(BGM_STATE_KEY) === 'true';
  const savedTime = parseFloat(localStorage.getItem(BGM_TIME_KEY) || '0');

  if (!isNaN(savedTime) && savedTime > 0) {
    audio.currentTime = savedTime;
  }

  if (isOn) {
    audio.volume = 0.2;
    audio.play()
      .then(() => updateBgmUI(true))
      .catch(() => updateBgmUI(false));
  } else {
    updateBgmUI(false);
  }
});

window.addEventListener('beforeunload', () => {
  const audio = document.getElementById('bg-music');
  if (audio) {
    localStorage.setItem(BGM_TIME_KEY, String(audio.currentTime || 0));
  }
});