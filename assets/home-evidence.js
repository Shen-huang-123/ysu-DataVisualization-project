document.querySelectorAll('.home-rank-proof').forEach(panel => {
  const controls = [...panel.querySelectorAll('[data-ranks]')];
  const figures = panel.querySelectorAll('[data-rank-result]');
  controls.forEach(button => button.addEventListener('click', () => {
    controls.forEach(control => control.setAttribute('aria-pressed', String(control === button)));
    button.dataset.ranks.split(',').forEach((rank, i) => { figures[i].textContent = rank; });
  }));
});

document.querySelector('[data-open-home-proof]')?.addEventListener('click', event => {
  const chapter = document.querySelector('[data-voyage-go="1"]');
  if (!chapter || !document.body.classList.contains('voyage-live')) return;
  event.preventDefault();
  chapter.click();
});
