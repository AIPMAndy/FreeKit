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
