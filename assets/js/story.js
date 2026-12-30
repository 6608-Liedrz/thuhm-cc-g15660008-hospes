/* 章節列標出目前章節、新舊信封比較、hospes 主客互換 */
(() => {
  document.documentElement.classList.add('js');
  const list = document.querySelector('.chapters ol');
  if (list) {
    const links = [...list.querySelectorAll('a')], parts = links.map(a => document.querySelector(a.getAttribute('href')));
    let current = -1, raf = 0;
    const onScroll = () => {
      raf = 0;
      let i = 0;
      parts.forEach((c, j) => { if (c.getBoundingClientRect().top <= innerHeight * .4) i = j; });
      if (i === current) return;
      current = i;
      links.forEach((a, j) => i === j ? a.setAttribute('aria-current', 'true') : a.removeAttribute('aria-current'));
      /* 手機放不下全部章節：把目前這一章移到看得見的位置 */
      list.scrollTo({ left: links[i].offsetLeft - list.offsetLeft - (list.clientWidth - links[i].offsetWidth) / 2 });
    };
    addEventListener('scroll', () => { if (!raf) raf = requestAnimationFrame(onScroll); }, { passive: true });
    addEventListener('resize', onScroll); onScroll();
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
