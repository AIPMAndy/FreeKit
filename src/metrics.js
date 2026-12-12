  // No analytics endpoints or visitor IDs. These counters live only on this page.
  function measure(action) {
    if (typeof performance.mark === 'function') {
      performance.clearMarks('freekit.' + action);
      performance.mark('freekit.' + action, {detail: {count: (counts[action] = (counts[action] || 0) + 1)}});
    }
  }
  const counts = Object.create(null);
