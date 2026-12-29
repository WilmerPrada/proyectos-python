// Waveform Podcast Studio - Copyright (c) 2026 Wilmer Prada. All rights reserved.
document.addEventListener('DOMContentLoaded', () => {
  const revealItems = document.querySelectorAll('.reveal');
  if ('IntersectionObserver' in window) {
    const observer = new IntersectionObserver((entries) => {
      entries.forEach((entry) => {
        if (entry.isIntersecting) {
          entry.target.classList.add('visible');
          observer.unobserve(entry.target);
        }
      });
    }, { threshold: 0.12 });
    revealItems.forEach((item) => observer.observe(item));
  } else {
    revealItems.forEach((item) => item.classList.add('visible'));
  }

  document.querySelectorAll('[data-player]').forEach((player) => {
    const button = player.querySelector('[data-play]');
    const progress = player.querySelector('[data-progress]');
    const time = player.querySelector('[data-time]');
    const totalMinutes = parseInt((time.textContent.split('/')[1] || '30'), 10) || 30;
    const totalSeconds = totalMinutes * 60;
    let elapsed = 0;
    let timer = null;
    const format = (seconds) => {
      const m = String(Math.floor(seconds / 60)).padStart(2, '0');
      const s = String(seconds % 60).padStart(2, '0');
      return m + ':' + s;
    };
    const render = () => {
      progress.style.width = Math.min(100, (elapsed / totalSeconds) * 100) + '%';
      time.textContent = format(elapsed) + ' / ' + totalMinutes + ':00';
    };
    button.addEventListener('click', () => {
      if (timer) {
        clearInterval(timer);
        timer = null;
        button.innerHTML = '<i class="bi bi-play-fill"></i>';
        return;
      }
      button.innerHTML = '<i class="bi bi-pause-fill"></i>';
      timer = setInterval(() => {
        elapsed += 5;
        if (elapsed >= totalSeconds) {
          elapsed = totalSeconds;
          clearInterval(timer);
          timer = null;
          button.innerHTML = '<i class="bi bi-arrow-counterclockwise"></i>';
        }
        render();
      }, 500);
    });
    render();
  });
});
