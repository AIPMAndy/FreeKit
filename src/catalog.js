(() => {
  const $ = (selector) => document.querySelector(selector);
  const labels = JSON.parse($('#ui-copy').textContent);
  const search = $('#q');
  const clear = $('#clear-search');
  const categories = [...document.querySelectorAll('button[data-category]')];
  const kind = $('#kind');
  const favoritesButton = $('#favorites');
  const favoritesMark = favoritesButton.querySelector('[aria-hidden]');
  const language = $('#language');
  const grid = $('#projects');
  const results = $('#results');
  const empty = $('#empty');
  const normalize = (value) => value.normalize('NFKC').toLowerCase();
  const projects = [...grid.querySelectorAll('article')].map((el) => ({
    el,
    name: normalize(el.dataset.name),
    terms: normalize(el.dataset.terms),
    star: el.querySelector('.star'),
  }));

  const savedFavorites = readStorage('freekit.favorites', []);
  const favorites = new Set(Array.isArray(savedFavorites)
    ? savedFavorites.filter((name) => typeof name === 'string').map(normalize)
    : []);
  let category = 'all';
  let favoritesOnly = false;
  let lastQuery;

  function readStorage(key, fallback) {
    try {
      return JSON.parse(localStorage.getItem(key)) ?? fallback;
    } catch {
      return fallback;
    }
  }

  function saveFavorites() {
    try {
      localStorage.setItem('freekit.favorites',
        JSON.stringify(projects.filter((project) => favorites.has(project.name))
          .map((project) => project.el.dataset.name)));
    } catch {
      // A blocked store still allows favorites for the current page.
    }
  }

  function paintFavorite(project) {
    const saved = favorites.has(project.name);
    project.star.textContent = saved ? '★' : '☆';
    project.star.setAttribute('aria-pressed', String(saved));
    project.star.setAttribute('aria-label',
      (saved ? labels.unfavorite : labels.favorite) + ' ' + project.el.dataset.name);
  }

  function rank(project, query) {
    if (project.name === query) return 3;
    if (project.name.startsWith(query)) return 2;
    return project.name.includes(query) ? 1 : 0;
  }

  function render() {
    const query = normalize(search.value).trim();
    const terms = query.split(/[\s,，]+/).filter(Boolean);
    const type = kind.value;
    let visible = 0;
    for (const project of projects) {
      const data = project.el.dataset;
      const matchesType = type === 'all' || (type === 'online' ? data.online === 'true' : type === data.kind);
      const show = matchesType && (category === 'all' || category === data.category)
        && (!favoritesOnly || favorites.has(project.name))
        && terms.every((term) => project.terms.includes(term));
      project.el.hidden = !show;
      if (show) visible++;
    }
    if (query !== lastQuery) {
      const ordered = query
        ? [...projects].sort((a, b) => rank(b, query) - rank(a, query))
        : projects;
      grid.append(...ordered.map((project) => project.el));
      lastQuery = query;
    }
    results.textContent = (visible === 1 ? labels.oneResult : labels.results)
      .replace('{count}', visible.toLocaleString(document.documentElement.lang));
    empty.hidden = visible > 0;
    clear.hidden = search.value.length === 0;
    favoritesButton.setAttribute('aria-pressed', String(favoritesOnly));
    favoritesMark.textContent = favoritesOnly ? '★' : '☆';
  }

  function selectCategory(value) {
    category = value;
    categories.forEach((button) => {
      button.setAttribute('aria-pressed', String(button.dataset.category === category));
    });
  }

  // Preserve the active view when switching to the other static language page.
  // The fragment keeps search terms out of requests sent to the host.
  const hasTransferredFilters = location.hash.startsWith('#filter?');
  if (hasTransferredFilters) {
    const state = new URLSearchParams(location.hash.slice('#filter?'.length));
    search.value = state.get('q') ?? '';
    const nextCategory = state.get('category');
    if (categories.some((button) => button.dataset.category === nextCategory)) selectCategory(nextCategory);
    const nextKind = state.get('kind');
    if ([...kind.options].some((option) => option.value === nextKind)) kind.value = nextKind;
    favoritesOnly = state.get('favorites') === '1';
    try {
      history.replaceState(history.state, '', location.pathname + location.search);
    } catch {
      // The current filters remain usable when the preview disallows URL updates.
    }
  }

  if (location.protocol === 'file:') {
    $('.brand').href = 'index.html';
    language.href = document.documentElement.lang === 'en' ? '../index.html' : 'en/index.html';
  }

  try {
    if (document.documentElement.lang === 'zh-CN' && !hasTransferredFilters && !location.hash
        && localStorage.getItem('freekit.lang') === 'en') {
      location.replace(language.href);
    }
  } catch {
    // Language links still work when storage is disabled.
  }

  language.addEventListener('click', () => {
    try {
      localStorage.setItem('freekit.lang', language.hreflang === 'en' ? 'en' : 'zh');
    } catch {
      // The language is always available through its static URL.
    }
    const state = new URLSearchParams();
    if (search.value) state.set('q', search.value);
    if (category !== 'all') state.set('category', category);
    if (kind.value !== 'all') state.set('kind', kind.value);
    if (favoritesOnly) state.set('favorites', '1');
    language.hash = state.size ? 'filter?' + state.toString() : '';
  });

  categories.forEach((button) => button.addEventListener('click', () => {
    selectCategory(button.dataset.category);
    render();
  }));
  kind.addEventListener('change', render);
  projects.forEach((project) => {
    paintFavorite(project);
    project.star.addEventListener('click', () => {
      if (favorites.has(project.name)) favorites.delete(project.name);
      else favorites.add(project.name);
      paintFavorite(project);
      saveFavorites();
      render();
      if (project.el.hidden) favoritesButton.focus();
    });
  });
  favoritesButton.addEventListener('click', () => {
    favoritesOnly = !favoritesOnly;
    render();
    $('#catalog-title').focus();
  });
  $('#search').addEventListener('submit', (event) => {
    event.preventDefault();
    (grid.querySelector('article:not([hidden]) h3 a') ?? $('#catalog-title')).focus();
  });
  search.addEventListener('input', render);
  clear.addEventListener('click', () => {
    search.value = '';
    render();
    search.focus();
  });
  $('#reset').addEventListener('click', () => {
    search.value = '';
    kind.value = 'all';
    selectCategory('all');
    favoritesOnly = false;
    render();
    search.focus();
  });
  document.addEventListener('keydown', (event) => {
    if (event.isComposing) return;
    if ((event.metaKey || event.ctrlKey) && event.key.toLowerCase() === 'k') {
      event.preventDefault();
      search.focus();
      search.select();
    }
    if (event.key === 'Escape' && document.activeElement === search && search.value) {
      event.preventDefault();
      search.value = '';
      render();
    }
  });
  $('#shortcut').textContent = /Mac|iPhone|iPad/.test(navigator.platform) ? '⌘ K' : 'Ctrl K';

  async function copyWeChat(handle) {
    try {
      await navigator.clipboard.writeText(handle.textContent);
      return true;
    } catch {
      const selection = window.getSelection();
      if (!selection) return false;
      const range = document.createRange();
      range.selectNodeContents(handle);
      selection.removeAllRanges();
      selection.addRange(range);
      try {
        if (!document.execCommand('copy')) return false;
        selection.removeAllRanges();
        return true;
      } catch {
        return false;
      }
    }
  }

  document.querySelectorAll('[data-wechat]').forEach((entry) => {
    entry.querySelector('button').addEventListener('click', async () => {
      const copied = await copyWeChat(entry.querySelector('code'));
      entry.querySelector('[role="status"]').textContent = copied ? labels.copied : labels.copyHelp;
    });
  });

  const coverage = $('#coverage');
  coverage.addEventListener('input', () => {
    const value = coverage.value + '%';
    $('#redaction-preview').style.setProperty('--cover', value);
    $('#coverage-value').textContent = value;
  });

  window.addEventListener('pageshow', (event) => {
    if (event.persisted) render();
  });
  render();
  document.documentElement.classList.add('enhanced');
})();
