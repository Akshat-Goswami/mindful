/* main.js — Global JS for Mindful app */

// ── Auto-dismiss flash messages ──────────────────────────────────────────────
document.addEventListener('DOMContentLoaded', () => {
  const flashes = document.querySelectorAll('.flash');
  flashes.forEach(f => {
    setTimeout(() => {
      f.style.transition = 'opacity 0.4s ease';
      f.style.opacity = '0';
      setTimeout(() => f.remove(), 400);
    }, 4000);
  });
});

// ── Dashboard: inject time-of-day ───────────────────────────────────────────
(function () {
  const titleEl = document.querySelector('.page-title');
  if (!titleEl) return;
  const h = new Date().getHours();
  const greeting = h < 12 ? 'morning' : h < 17 ? 'afternoon' : 'evening';
  titleEl.innerHTML = titleEl.innerHTML.replace(
    /Good (morning|afternoon|evening)/,
    `Good ${greeting}`
  );
})();
