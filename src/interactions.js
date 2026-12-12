  // No analytics endpoints or visitor IDs. These counters live only on this page.
  function measure(action) {
    if (typeof performance.mark === 'function') {
      performance.clearMarks('freekit.' + action);
      performance.mark('freekit.' + action, {detail: {count: (counts[action] = (counts[action] || 0) + 1)}});
    }
  }
  const counts = Object.create(null);
  function setupNavigation() {
    const menu = $('#menu');
    const nav = $('#main-nav');
    function setOpen(open) {
      menu.setAttribute('aria-expanded', String(open));
      menu.setAttribute('aria-label', open ? labels.collapse : labels.menu);
      nav.classList.toggle('open', open);
    }
    const narrow = matchMedia('(max-width: 920px)');
    menu.addEventListener('click', () => {
      const open = !nav.classList.contains('open');
      setOpen(open);
      // The navigation precedes its trigger in source order. Enter it on open.
      if (open) nav.querySelector('a').focus({ preventScroll: true });
    });
    document.addEventListener('focusin', event => {
      if (nav.classList.contains('open') && !nav.contains(event.target) && !menu.contains(event.target)) {
        setOpen(false);
      }
    });
    narrow.addEventListener?.('change', () => {
      const focusWasInside = nav.contains(document.activeElement);
      setOpen(false);
      if (narrow.matches && focusWasInside) menu.focus({ preventScroll: true });
    });
    document.addEventListener('click', e => {
      if (!menu.contains(e.target)) setOpen(false);
      const item = e.target.closest('a,button');
      if (!item) return;
      if (item.closest('[data-wechat], .official-links, .brand-entries')) measure('contact');
      else if (item.closest('.project,.spotlight li,#matches') && item.href) measure('open');
      else if (item.classList.contains('star')) measure('favorite');
      else if (item.id === 'save-sample') measure('sample_download');
    });
    document.addEventListener('keydown', e => {
      if (e.key === 'Escape' && nav.classList.contains('open')) {
        setOpen(false);
        menu.focus();
      }
    });
    $('#share-filter').addEventListener('click', async () => {
      const params = new URLSearchParams({category, kind: kind.value});
      const url = new URL(location.href);
      url.search = '';
      url.hash = 'filter?' + params;
      const out = $('#share-out');
      // Never include user queries, private favorites or an absolute local file path.
      if (url.protocol === 'file:') {
        const path = document.documentElement.lang === 'en' ? 'en/' : '';
        url.href = (document.querySelector('link[rel=canonical]')?.href || 'https://aipmandy.github.io/FreeKit/' + path) + url.hash;
      }
      try {
        await navigator.clipboard.writeText(url.href);
        out.textContent = labels.copiedFilter;
        measure('share');
      } catch {
        out.textContent = url.href;
        const range = document.createRange();
        range.selectNodeContents(out);
        window.getSelection()?.removeAllRanges();
        window.getSelection()?.addRange(range);
      }
    });
  }

  function setupLauncher() {
    const input = $('#intent');
    const list = $('#matches');
    const clearIntent = $('#intent-clear');
    const box = $('.launch-box');
    let active = -1;
    function dismiss() {
      list.hidden = true;
      input.setAttribute('aria-expanded', 'false');
      input.removeAttribute('aria-activedescendant');
      active = -1;
    }
    function jump() {
      dismiss();
      favoritesOnly = false;
      kind.value = 'all';
      selectCategory('all');
      search.value = input.value.trim();
      render(true);
      measure('search');
      search.focus({preventScroll: true});
      $('#catalog').scrollIntoView({block: 'start'});
    }
    function updateClearButton() {
      clearIntent.hidden = !input.value;
      $('#key-hint').hidden = !clearIntent.hidden;
    }
    function resetLauncher() {
      input.value = '';
      updateClearButton();
      dismiss();
    }
    reset.addEventListener('click', resetLauncher);
    $('#start').addEventListener('click', resetLauncher);
    function mark(index) {
      active = index;
      for (const [n, item] of [...list.children].entries()) {
        item.setAttribute('aria-selected', String(n === index));
      }
      input.setAttribute('aria-activedescendant', list.children[index].id);
      list.children[index].scrollIntoView({ block: 'nearest' });
    }
    function suggest() {
      updateClearButton();
      const query = normalize(input.value).trim();
      const terms = query.split(/[\s,，]+/).filter(Boolean);
      const items = projects.filter(p => terms.every(word => p.terms.includes(word)))
        .sort((a, b) => rank(b, query) - rank(a, query)).slice(0, 4);
      list.replaceChildren();
      active = -1;
      input.removeAttribute('aria-activedescendant');
      for (const p of items) {
        const target = p.el.querySelector('h3 a').cloneNode(true);
        const desc = document.createElement('small');
        desc.textContent = p.el.querySelector('.project-action.primary').textContent + ' ↗';
        target.append(desc);
        target.addEventListener('click', dismiss);
        list.append(target);
      }
      const all = document.createElement('button');
      all.textContent = items.length ? labels.openAll + ' ↓' : labels.clearIntent;
      all.type = 'button';
      all.addEventListener('click', () => {
        if (!items.length) { clearIntent.click(); }
        else jump();
      });
      list.append(all);
      [...list.children].forEach((node, i) => {
        node.setAttribute('role', 'option');
        node.id = 'match-' + i;
        node.tabIndex = -1;
      });
      list.hidden = false;
      input.setAttribute('aria-expanded', 'true');
    }
    input.addEventListener('focus', suggest);
    clearIntent.addEventListener('click', () => {
      input.value = '';
      input.focus();
      suggest();
    });
    input.addEventListener('input', suggest);
    input.addEventListener('click', () => { if (list.hidden) suggest(); });
    input.addEventListener('keydown', event => {
      if (event.isComposing) return;
      if (event.key === 'Escape' || event.key === 'Tab') {
        // A search input would otherwise clear itself and reopen the list on Escape.
        if (event.key === 'Escape' && !list.hidden) event.preventDefault();
        dismiss();
      } else if (event.key === 'ArrowDown' || event.key === 'ArrowUp') {
        event.preventDefault();
        if (list.hidden) suggest();
        const n = list.children.length;
        mark(event.key === 'ArrowDown' ? (active + 1) % n : (active <= 0 ? n - 1 : active - 1));
      }
    });
    $('#launch').addEventListener('submit', e => {
      e.preventDefault();
      if (active >= 0 && !list.hidden) list.children[active].click();
      else jump();
    });
    document.addEventListener('pointerdown', e => { if (!box.contains(e.target)) dismiss(); });
    document.addEventListener('focusin', e => { if (!box.contains(e.target)) dismiss(); });
  }

  function setupTryouts() {
    const dialog = $('#trial');
    const mount = $('#trial-content');
    let restore;
    for (const pin of document.querySelectorAll('.pin')) {
      pin.addEventListener('click', () => {
        const pane = document.getElementById(pin.dataset.demo);
        if (pane.id === 'demo-photo') loadSample();
        if (!dialog.showModal) { pane.scrollIntoView({block: 'center'}); return; }
        const placeholder = document.createComment('active example');
        pane.replaceWith(placeholder);
        restore = () => { placeholder.replaceWith(pane); pin.focus({preventScroll:true}); };
        mount.replaceChildren(pane);
        $('#trial-title').textContent = pin.getAttribute('aria-label');
        const r = pin.getBoundingClientRect();
        dialog.showModal();
        const bounds = dialog.getBoundingClientRect();
        if (!reducedMotion.matches && dialog.animate) {
          const x = r.x + r.width/2 - (bounds.x + bounds.width/2);
          const y = r.y + r.height/2 - (bounds.y + bounds.height/2);
          dialog.animate([{transform: 'translate(' + x + 'px,' + y + 'px) scale(.35)', opacity: 0},
            {transform: 'translate(0,0) scale(1)', opacity: 1}], {duration:330, easing:'cubic-bezier(.16,1,.32,1)'});
        }
        measure('try_' + pane.id);
      });
    }
    dialog.querySelector('button').addEventListener('click', () => dialog.close());
    dialog.addEventListener('close', () => restore?.());
    dialog.addEventListener('click', e => {
      const b = dialog.getBoundingClientRect();
      if (e.target === dialog && (e.clientX < b.left || e.clientX > b.right || e.clientY < b.top || e.clientY > b.bottom)) dialog.close();
    });
  }
