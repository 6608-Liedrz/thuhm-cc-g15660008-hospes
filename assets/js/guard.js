/* 防冒用：別的網站把本站放進框架時，不顯示內容，只留一個連回正本的連結 */
(() => {
  if (window.top === window.self) return;
  const show = () => {
    const a = document.createElement('a');
    a.href = location.href; a.target = '_blank'; a.rel = 'noopener noreferrer';
    a.textContent = '這一頁被放在別的網站裡。請點這裡，打開東海餐旅的正本網站。';
    a.style.cssText = 'display:block;padding:32px;font:18px/1.7 sans-serif;color:#595757;background:#FDDB5D';
    document.body.replaceChildren(a);
  };
  document.readyState === 'loading' ? addEventListener('DOMContentLoaded', show) : show();
})();
