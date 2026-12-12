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
    const query = normalize(search.value).trim();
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
    if (transition) {
      gridTransition?.cancel();
      gridTransition = reveal(visible ? grid : empty);
    }
    clear.hidden = search.value.length === 0;
    favoritesButton.setAttribute('aria-pressed', String(favoritesOnly));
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

  try {
    if (document.documentElement.lang === 'zh-CN' && !hasTransferredFilters && !location.hash
        && localStorage.getItem('freekit.lang') === 'en') {
      location.replace(language.href);
    }
  } catch {
    languageWritable = false;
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
  $('#start').addEventListener('click', () => {
    search.value = '';
    kind.value = 'webtool';
    selectCategory('all');
    favoritesOnly = false;
    render(true);
  });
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
    const feedback = entry.querySelector('[role="status"]');
    let hideFeedback;
    entry.querySelector('button').addEventListener('click', async () => {
      const copied = await copyWeChat(entry.querySelector('code'));
      clearTimeout(hideFeedback);
      feedback.textContent = copied ? labels.copied : labels.copyHelp;
      hideFeedback = setTimeout(() => { feedback.textContent = ''; }, copied ? 3200 : 8500);
    });
  });

  // Convert only the bundled example. No file picker, network or storage.
  function sampleConverter() {
    const image = $('#sample');
    const link = $('#save-sample');
    const size = $('#sample-size');
    const buttons = [...document.querySelectorAll('[data-format]')];
    const canvas = document.createElement('canvas');
    let request = 0;
    let previousURL;
    function useOriginalTool() {
      size.textContent = labels.convertError;
      link.removeAttribute('download');
      link.removeAttribute('aria-disabled');
      link.href = $('.art-photo').closest('a').href;
      link.textContent = 'FreePhoto';
      $('.formats').hidden = true;
    }
    async function convert(format) {
      const token = ++request;
      buttons.forEach((b) => b.setAttribute('aria-pressed', String(b.dataset.format === format)));
      link.removeAttribute('href');
      link.setAttribute('aria-disabled', 'true');
      try {
        await image.decode();
        if (request !== token) return;
        if (canvas.width !== image.naturalWidth || canvas.height !== image.naturalHeight) {
          canvas.width = image.naturalWidth;
          canvas.height = image.naturalHeight;
          canvas.getContext('2d').drawImage(image, 0, 0);
        }
        const blob = await new Promise(resolve => canvas.toBlob(resolve, 'image/' + format, 0.89));
        if (request !== token) return;
        if (!blob || blob.type !== 'image/' + format) throw new Error('Unsupported image format');
        if (previousURL) URL.revokeObjectURL(previousURL);
        previousURL = URL.createObjectURL(blob);
        link.download = 'FreeKit.' + (format === 'jpeg' ? 'jpg' : 'png');
        link.href = previousURL;
        link.removeAttribute('aria-disabled');
        const dimensions = document.createElement('span');
        dimensions.className = 'dimensions';
        dimensions.textContent = canvas.width + ' × ' + canvas.height + ' · ';
        size.replaceChildren(dimensions, Math.round(blob.size / 1024) + ' KB');
        if (token > 1) reveal(size);
      } catch {
        if (request === token) useOriginalTool();
      }
    }
    buttons.forEach(b => b.addEventListener('click', () => convert(b.dataset.format)));
    convert('jpeg');
  }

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
  showStorageStatus();
  document.documentElement.classList.add('enhanced');
  sampleConverter();
  if (hasTransferredFilters) $('#catalog').scrollIntoView({ behavior: 'instant' });
})();
