  // Static directory URLs stay canonical on the web and also work in a downloaded copy.
  if (location.protocol === 'file:') {
    document.querySelectorAll('.lessons a, .lesson .brand, .lesson .crumb, .lesson #language, .photo-entry a, .open-compressor').forEach(link => {
      const url = new URL(link.href);
      if (url.pathname.endsWith('/')) url.pathname += 'index.html';
      link.href = url.href;
    });
  }

  // Convert only the bundled example. No file picker, network or storage.
  function sampleConverter() {
    const image = $('#sample');
    const figure = $('#demo-photo');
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
      link.href = $('#demo-photo .launch-tool').href;
      link.textContent = 'FreePhoto';
      $('.formats').hidden = true;
    }
    async function convert(format) {
      const token = ++request;
      buttons.forEach((b) => b.setAttribute('aria-pressed', String(b.dataset.format === format)));
      link.removeAttribute('href');
      link.setAttribute('aria-disabled', 'true');
      figure.setAttribute('aria-busy', 'true');
      size.textContent = labels.converting.replace('{format}', format === 'jpeg' ? 'JPG' : 'PNG');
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
      } finally {
        if (request === token) figure.setAttribute('aria-busy', 'false');
      }
    }
    buttons.forEach(b => b.addEventListener('click', () => convert(b.dataset.format)));
    convert('jpeg');
  }

  const coverage = $('#coverage');
  coverage?.addEventListener('input', () => {
    const value = coverage.value + '%';
    $('#redaction-preview').style.setProperty('--cover', value);
    $('#coverage-value').textContent = value;
  });

  function setupJSONL() {
    const code = $('#code-area');
    if (!code) return;
    const status = $('#check');
    const sample = code.defaultValue;
    function validate() {
      const rows = code.value.trimEnd().split(/\r?\n/);
      let bad = -1;
      for (const [i, row] of rows.entries()) {
        try { JSON.parse(row); } catch { bad = i; break; }
      }
      const blank = !code.value.trim();
      const message = blank ? labels.blank : bad >= 0 ? labels.invalid : rows.length === 1 ? labels.passOne : labels.pass;
      code.setAttribute('aria-invalid', String(!blank && bad >= 0));
      status.textContent = message.replace('{n}', bad < 0 ? rows.length : bad + 1);
      status.classList.toggle('valid', !blank && bad < 0);
      $('#correct').hidden = code.value !== sample;
    }
    code.addEventListener('input', validate);
    $('#correct').addEventListener('click', () => {
      code.value = sample.replace(',}', '}');
      validate();
      code.focus();
      reveal(status);
    });
    validate();
  }
