(() => {
  const $ = (selector) => document.querySelector(selector);
  const labels = JSON.parse($('#ui-copy').textContent);
  const search = $('#q');
  const clear = $('#clear-search');
  const categories = [...document.querySelectorAll('button[data-category]')];
  const kind = $('#kind');
  const favoritesButton = $('#favorites');
  const language = $('#language');
  const grid = $('#projects');
  const results = $('#results');
  const empty = $('#empty');
  const emptyHeading = empty.querySelector('h3');
  const emptyHelp = empty.querySelector('p');
  const reset = $('#reset');
  const defaultEmpty = [emptyHeading.textContent, emptyHelp.textContent, reset.textContent];
  const normalize = (value) => value.normalize('NFKC').toLowerCase();
  const projects = [...grid.querySelectorAll('article')].map((el) => ({
    el,
    name: normalize(el.dataset.name),
    terms: normalize(el.dataset.terms),
    star: el.querySelector('.star'),
  }));

  const projectNames = new Set(projects.map((project) => project.name));
  const storageStatus = $('#storage-status');
  let favoritesWritable = true;
  let languageWritable = true;
  const favorites = new Set(readFavorites().map(normalize));
  let category = 'all';
  let favoritesOnly = false;
  let lastQuery;
  const reducedMotion = matchMedia('(prefers-reduced-motion: reduce)');
  let gridTransition;
  function reveal(element) {
    if (reducedMotion.matches || !element.animate) return;
    return element.animate([
      { opacity: 0.68, transform: 'translateY(5px)' },
      { opacity: 1, transform: 'translateY(0)' },
    ], { duration: 235, easing: 'cubic-bezier(.2,.75,.3,1)' });
  }

  /* @@INTERACTIONS@@ */

  function readFavorites() {
    try {
      const saved = JSON.parse(localStorage.getItem('freekit.favorites') ?? '[]');
      if (Array.isArray(saved) && saved.every((name) => typeof name === 'string')) return saved;
    } catch {
      // Preserve damaged or inaccessible data in the browser.
    }
    favoritesWritable = false;
    return [];
  }

  function showStorageStatus() {
    const unavailable = !favoritesWritable || !languageWritable;
    storageStatus.hidden = !unavailable;
    storageStatus.textContent = unavailable ? labels.storageStatus : '';
  }

  function saveFavorites() {
    if (favoritesWritable) {
      try {
        localStorage.setItem('freekit.favorites',
          JSON.stringify(projects.filter((project) => favorites.has(project.name))
            .map((project) => project.el.dataset.name)));
      } catch {
        favoritesWritable = false;
      }
    }
    showStorageStatus();
  }

  function paintFavorite(project) {
    const saved = favorites.has(project.name);
    project.star.setAttribute('aria-pressed', String(saved));
    project.star.setAttribute('aria-label',
      (saved ? labels.unfavorite : labels.favorite) + ' ' + project.el.dataset.name);
  }

  function rank(project, query) {
    if (project.name === query) return 3;
    if (project.name.startsWith(query)) return 2;
    return project.name.includes(query) ? 1 : 0;
  }

  function render(transition = false) {
    const query = normalize(search.value).replace(/[\u00ad\u200b\u2060\ufeff]/g, '').trim();
    const terms = query.split(/[\s,，]+/).filter(Boolean);
    const type = kind.value;
    let visible = 0;
    for (const project of projects) {
      const data = project.el.dataset;
      const matchesType = type === 'all' || type === data.kind
        || (type === 'online' && data.online === 'true')
        || (type === 'webtool' && data.entry === 'tool');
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
    const noFavorites = favoritesOnly && favorites.size === 0;
    if (!visible) {
      const copy = noFavorites ? [labels.savedEmpty, labels.savedHelp, labels.browse] : defaultEmpty;
      [emptyHeading.textContent, emptyHelp.textContent, reset.textContent] = copy;
    }
    if (transition) {
      gridTransition?.cancel();
      gridTransition = reveal(visible ? grid : empty);
    }
    clear.hidden = search.value.length === 0;
    favoritesButton.setAttribute('aria-pressed', String(favoritesOnly));
    $('#move-saved').hidden = !favoritesOnly;
    $('#export-saved').disabled = !projects.some(({name}) => favorites.has(name));
    $('#unfilter').hidden = noFavorites || !(query || category !== 'all' || type !== 'all' || favoritesOnly);
    $('#share-filter').hidden = !(category !== 'all' || type !== 'all');
    $('#share-out').textContent = '';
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
    if (state.get('sessionFavorites') === '1') {
      favoritesWritable = false;
      favorites.clear();
      for (const name of state.getAll('saved')) {
        const key = normalize(name);
        if (projectNames.has(key)) favorites.add(key);
      }
    }
    if (state.get('sessionLanguage') === '1') languageWritable = false;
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

  language.addEventListener('click', () => {
    try {
      localStorage.setItem('freekit.lang', language.hreflang === 'en' ? 'en' : 'zh');
    } catch {
      languageWritable = false;
    }
    const state = new URLSearchParams();
    if (search.value) state.set('q', search.value);
    if (category !== 'all') state.set('category', category);
    if (kind.value !== 'all') state.set('kind', kind.value);
    if (favoritesOnly) state.set('favorites', '1');
    if (!favoritesWritable) {
      state.set('sessionFavorites', '1');
      for (const name of favorites) {
        if (projectNames.has(name)) state.append('saved', name);
      }
    }
    if (!languageWritable) state.set('sessionLanguage', '1');
    language.hash = state.size ? 'filter?' + state.toString() : '';
    if (language.hreflang === 'zh-CN') language.search = '?lang=zh';
  });

  categories.forEach((button) => button.addEventListener('click', () => {
    selectCategory(button.dataset.category);
    render(true);
  }));
  kind.addEventListener('change', () => render(true));
  $('.find').addEventListener('click', (event) => {
    event.preventDefault();
    search.focus({ preventScroll: true });
    $('#catalog').scrollIntoView({ block: 'start' });
  });
  $('#start').addEventListener('click', (event) => {
    event.preventDefault();
    search.value = '';
    kind.value = 'webtool';
    selectCategory('all');
    favoritesOnly = false;
    render(true);
    $('#catalog-title').focus({ preventScroll: true });
    $('#catalog').scrollIntoView({ block: 'start', behavior: reducedMotion.matches ? 'instant' : 'smooth' });
  });
  projects.forEach((project) => {
    paintFavorite(project);
    project.star.addEventListener('click', () => {
      const shown = favoritesOnly ? [...grid.querySelectorAll('article:not([hidden]) .star')] : [];
      const position = shown.indexOf(project.star);
      if (favorites.has(project.name)) favorites.delete(project.name);
      else favorites.add(project.name);
      paintFavorite(project);
      saveFavorites();
      render();
      if (project.el.hidden) {
        const next = shown[position + 1] || shown[position - 1] || reset;
        next.focus({preventScroll: true});
        next.scrollIntoView({block: 'nearest'});
      }
    });
  });
  // Browser storage is origin-specific. Transfer project names only, on explicit request.
  $('#export-saved').addEventListener('click', () => {
    const names = projects.filter(p => favorites.has(p.name)).map(p => p.el.dataset.name);
    const file = new Blob([JSON.stringify({ format: 'FreeKit/1', favorites: names })],
      { type: 'application/json' });
    const link = document.createElement('a');
    link.href = URL.createObjectURL(file);
    link.download = 'FreeKit-favorites.json';
    document.body.append(link);
    link.click();
    link.remove();
    setTimeout(() => URL.revokeObjectURL(link.href), 30000);
  });
  const upload = $('#saved-json');
  $('#import-saved').addEventListener('click', () => upload.click());
  upload.addEventListener('change', async () => {
    const [file] = upload.files;
    if (!file) return;
    upload.value = '';
    const notice = $('#move-status');
    try {
      if (file.size > 65536) throw new Error();
      const pack = JSON.parse(await file.text());
      const names = pack.favorites;
      if (pack.format !== 'FreeKit/1' || !Array.isArray(names) ||
          !names.every(name => typeof name === 'string' && name.length <= 180)) throw new Error();
      const found = names.map(normalize).filter(name => projectNames.has(name));
      if (!found.length) throw new Error();
      const before = favorites.size;
      found.forEach(name => favorites.add(name));
      if (favorites.size > before) saveFavorites();
      projects.forEach(paintFavorite);
      render(true);
      notice.textContent = labels.importOK.replace('{count}', favorites.size - before);
    } catch {
      notice.textContent = labels.importInvalid;
    }
  });
  favoritesButton.addEventListener('click', () => {
    favoritesOnly = !favoritesOnly;
    render(true);
    $('#catalog-title').focus();
  });
  $('#search').addEventListener('submit', (event) => {
    event.preventDefault();
    (grid.querySelector('article:not([hidden]) h3 a') ?? $('#catalog-title')).focus();
  });
  search.addEventListener('input', () => render(true));
  clear.addEventListener('click', () => {
    search.value = '';
    render();
    search.focus();
  });
  $('#unfilter').addEventListener('click', () => reset.click());
  reset.addEventListener('click', () => {
    const browse = favoritesOnly && !favorites.size;
    search.value = '';
    kind.value = 'all';
    selectCategory('all');
    favoritesOnly = false;
    render();
    if (browse) {
      const first = grid.querySelector('article:not([hidden]) h3 a');
      first.focus({preventScroll:true});
      grid.scrollIntoView({block:'start'});
    } else search.focus();
  });
  document.addEventListener('keydown', (event) => {
    if (event.isComposing) return;
    if ((event.metaKey || event.ctrlKey) && event.key.toLowerCase() === 'k') {
      event.preventDefault();
      search.focus({ preventScroll: true });
      search.select();
      $('#catalog').scrollIntoView({ block: 'start' });
    }
    if (event.key === 'Escape' && document.activeElement === search && search.value) {
      event.preventDefault();
      search.value = '';
      render();
    }
  });
  $('#key-hint').textContent = $('#shortcut').textContent = /Mac|iPhone|iPad/.test(navigator.platform) ? '⌘ K' : 'Ctrl K';

  /* @@DEMOS@@ */
  window.addEventListener('pageshow', (event) => {
    if (event.persisted) render();
  });
  render();
  showStorageStatus();
  const fallbackFocused = document.activeElement === $('.catalog-fallback');
  document.documentElement.classList.add('enhanced');
  if (fallbackFocused) $('#intent').focus({ preventScroll: true });
  // Defer full resolution conversion until the example is needed.
  let loaded = false;
  function loadSample() {
    if (loaded) return;
    loaded = true;
    sampleConverter();
  }
  if ('IntersectionObserver' in window) {
    const monitor = new IntersectionObserver(entries => {
      if (entries.some(e => e.isIntersecting)) { loadSample(); monitor.disconnect(); }
    }, {rootMargin: '600px'});
    monitor.observe($('#sample'));
    $('.formats').addEventListener('pointerdown', loadSample, {once: true});
    $('.formats').addEventListener('focusin', loadSample, {once: true});
  } else loadSample();
  setupLauncher();
  setupTryouts();
  setupJSONL();
  setupNavigation();
  if (hasTransferredFilters) $('#catalog').scrollIntoView({ behavior: 'instant' });
})();
