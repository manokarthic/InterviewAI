document.addEventListener('DOMContentLoaded', () => {
  const clock = document.querySelector('[data-countdown]');
  if (!clock) return;
  const output = clock.querySelector('span');
  let remaining = Math.max(0, Number.parseInt(clock.dataset.countdown, 10) || 0);
  const draw = () => {
    const minutes = Math.floor(remaining / 60).toString().padStart(2, '0');
    const seconds = (remaining % 60).toString().padStart(2, '0');
    output.textContent = `${minutes}:${seconds}`;
    clock.classList.toggle('urgent', remaining <= 60);
    if (remaining > 0) remaining -= 1;
    else window.clearInterval(timer);
  };
  draw();
  const timer = window.setInterval(draw, 1000);
});
