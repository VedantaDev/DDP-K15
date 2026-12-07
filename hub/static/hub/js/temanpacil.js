/**
 * TemanPacil Interactive UI Controller
 * - Theme switcher (Mode Siang Bright Gradient / Mode Malam)
 * - Global '/' & 'Ctrl+K' search focus shortcut
 * - #tag chip renderer
 * - canvas-confetti celebration burst & encouraging modal controller
 */

function showToast(msg) {
  const container = document.getElementById('toast-container');
  if (!container) return;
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
  showToast(
    next === 'light'
      ? 'Mode Cerah aktif — segar, bersih, dan penuh semangat!'
      : 'Mode Malam aktif — nyaman untuk belajar larut malam.'
  );
}

/**
 * Fire colorful confetti bursts using canvas-confetti CDN.
 */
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

  // Turn comma-separated resource tags into neat #tag chips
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

  // Trigger confetti celebration if server flagged a successful submission
  const celebrateFlag = document.querySelector('[data-celebrate-message]');
  if (celebrateFlag) {
    const messageText = celebrateFlag.getAttribute('data-celebrate-message') || '';
    const isReview = celebrateFlag.getAttribute('data-celebrate-kind') === 'review';
    if (isReview) {
      launchCelebrationConfetti();
      showToast('Yeay! Ulasanmu berhasil disimpan!');
    } else {
      openCelebrationModal(
        'Yeay! Tugas & Materi Berhasil Dikumpulkan!',
        messageText || 'Keren banget! Kontribusimu sudah tersimpan dan siap membantu teman-teman belajar.'
      );
    }
  }
});
