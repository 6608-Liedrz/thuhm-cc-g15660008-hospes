/* 本頁目錄標出目前章節、窄螢幕選單與進度線、hospes 主客互換 */
(() => {
  document.documentElement.classList.add('js');
  const links = [...document.querySelectorAll('.rail a')], fab = document.querySelector('.toc-fab');
  const fabLinks = fab ? [...fab.querySelectorAll('a')] : [];
  const rail = document.querySelector('.rail');
  const chapters = links.map(a => document.querySelector(a.getAttribute('href')));
  const tone = el => el.classList.contains('ch-night') || el.classList.contains('on-night') ? 'on-night' : el.classList.contains('ch-yellow') ? 'on-yellow'
    : el.classList.contains('ch-paper') ? 'on-paper' : el.classList.contains('ch-dawn') ? 'on-dawn' : '';
  let current = -1;
  const setCurrent = i => {
    if (i === current) return; current = i;
    [links, fabLinks].forEach(g => g.forEach((a, j) => i === j ? a.setAttribute('aria-current', 'true') : a.removeAttribute('aria-current')));
    rail.className = 'rail ' + tone(chapters[i]);
  };
  const bar = document.querySelector('.progress span');
  let raf = 0;
  const onScroll = () => {
    raf = 0;
    const mid = innerHeight * 0.4;
    let i = 0;
    chapters.forEach((c, j) => { if (c.getBoundingClientRect().top <= mid) i = j; });
    setCurrent(i);
    if (fab) fab.classList.toggle('is-on', scrollY > innerHeight * .7);
    if (bar) { const h = document.documentElement; bar.style.transform = `scaleX(${h.scrollTop / Math.max(1, h.scrollHeight - innerHeight)})`; }
  };
  addEventListener('scroll', () => { if (!raf) raf = requestAnimationFrame(onScroll); }, { passive: true });
  addEventListener('resize', onScroll); onScroll();

  /* 窄螢幕的「本頁目錄」：選好、按 Esc 或點旁邊就收起來 */
  if (fab) {
    fab.addEventListener('click', e => { if (e.target.closest('a')) fab.open = false; });
    addEventListener('keydown', e => { if (e.key === 'Escape' && fab.open) { fab.open = false; fab.querySelector('summary').focus(); } });
    addEventListener('pointerdown', e => { if (fab.open && !fab.contains(e.target)) fab.open = false; });
  }

  /* 開場：拖曳比較原本與現在的信封 */
  const ba = document.querySelector('.ba');
  if (ba) { const r = ba.querySelector('input'); const set = () => { ba.style.setProperty('--p', r.value + '%'); r.setAttribute('aria-valuetext', `露出現在的信封 ${100 - r.value}%`); }; r.addEventListener('input', set); set(); }

  /* 主人＝客人：兩個詞交換位置，同一個字的兩個意思 */
  const swap = document.querySelector('.swap');
  if (swap) {
    const a = swap.querySelector('.a'), b = swap.querySelector('.b');
    const measure = () => swap.style.setProperty('--d', (b.offsetLeft - a.offsetLeft) + 'px');
    measure(); addEventListener('resize', measure);
    new IntersectionObserver(es => es.forEach(e => swap.classList.toggle('is-on', e.isIntersecting)), { threshold: .6 }).observe(swap);
  }
})();
