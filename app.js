(() => {
  const root = document.documentElement;
  function save(key, value) {
    try { localStorage.setItem('skyexit-' + key, value); } catch { /* Optional preference */ }
  }
  const theme = document.querySelector('#theme');
  function labelTheme() {
    const next = root.dataset.theme === 'dark' ? 'light' : 'dark';
    theme.title = theme.dataset[next];
    theme.setAttribute('aria-label', theme.title);
  }
  theme.addEventListener('click', () => {
    root.dataset.theme = root.dataset.theme === 'dark' ? 'light' : 'dark';
    save('mode', root.dataset.theme);
    labelTheme();
  });
  labelTheme();

  document.querySelectorAll('.languages a').forEach(link => {
    link.addEventListener('click', () => save('lang', link.lang));
  });

  const search = document.querySelector('#search');
  if (!search) return;
  const empty = document.querySelector('#empty');
  const clear = document.querySelector('search button');
  const groups = [...document.querySelectorAll('.group')];
  const clean = text => text.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f’'\s-]/g, '');
  function update() {
    const query = clean(search.value);
    let count = 0;
    for (const group of groups) {
      const category = clean(group.querySelector('h2').textContent);
      const items = [...group.querySelectorAll('li')];
      for (const item of items) {
        const text = clean(item.textContent + item.dataset.project);
        item.hidden = !category.includes(query) && !text.includes(query);
        if (!item.hidden) count++;
      }
      group.hidden = items.every(item => item.hidden);
    }
    empty.hidden = count > 0;
    clear.hidden = !search.value;
    document.querySelector('search kbd').hidden = !clear.hidden;
    document.querySelector('#results').textContent = root.lang === 'de'
      ? count + (count === 1 ? ' Projekt' : ' Projekte')
      : count + (count === 1 ? ' project' : ' projects');
  }
  function reset() {
    search.value = '';
    update();
    search.focus();
  }
  search.addEventListener('input', update);
  clear.addEventListener('click', reset);
  empty.querySelector('button').addEventListener('click', reset);
  document.addEventListener('keydown', event => {
    if (event.key === '/' && !event.ctrlKey && !event.metaKey && !event.altKey && document.activeElement !== search) {
      event.preventDefault();
      search.focus();
    }
    if (event.key === 'Escape' && document.activeElement === search) reset();
  });
  window.addEventListener('pageshow', update);
})();
