(() => {
  const root = document.documentElement;
  let mode;
  try {
    mode = localStorage.getItem('skyexit-mode');
    if (root.lang === 'de' && localStorage.getItem('skyexit-lang') === 'en') {
      const alternate = document.querySelector('link[hreflang="en"]');
      if (alternate) location.replace(new URL(alternate.href).pathname + location.search + location.hash);
    }
  } catch { /* Storage is optional. */ }
  root.dataset.theme = ['light', 'dark'].includes(mode) ? mode :
    (matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light');
})();
