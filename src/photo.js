  // The source and result are tab-local object URLs. Shared links only encode allowlisted controls.
  function setupPhoto() {
    const file = $('#photo-file'), choose = $('#choose-photo'), reset = $('#reset-photo');
    const formatButtons = [...document.querySelectorAll('[data-format]')];
    // Decoding WebP does not guarantee that the canvas can export it.
    const webp = $('[data-format="webp"]');
    const probe = document.createElement('canvas');
    probe.width = probe.height = 1;
    try {
      webp.hidden = !probe.toDataURL('image/webp').startsWith('data:image/webp;');
    } catch {
      webp.hidden = true;
    }
    const edge = $('#long-side'), save = $('#save-sample'), status = $('#sample-size');
    const compare = $('#compare'), view = $('#proof-view'), original = $('#photo-original'), output = $('#photo-output');
    const error = $('#photo-error'), share = $('#share-recipe'), copyStatus = $('#recipe-output');
    const address = $('#recipe-address'), sample = original.src, alt = original.alt;
    const base = $('link[rel=canonical]')?.href;
    const fromCatalog = document.referrer && new URL(document.referrer).origin === location.origin;
    let incoming, format;
    let source, currentURL, resultURL, encoding = 0, loading = 0;
    const size = bytes => (bytes < 1024 ? bytes + ' B' : bytes < 1048576 ? (bytes / 1024).toFixed(1) + ' KB' : (bytes / 1048576).toFixed(2) + ' MB');
    // Explicit output dimensions also prevent small originals from being enlarged.
    function invalidate() {
      encoding++;
      save.removeAttribute('href');
      save.setAttribute('aria-disabled','true');
      share.disabled = compare.disabled = true;
      if (resultURL) URL.revokeObjectURL(resultURL);
      resultURL = undefined;
      output.hidden = true;
      output.removeAttribute('src');
      $('#difference').textContent = $('#bytes-out').textContent = '';
      copyStatus.textContent = address.value = '';
      address.hidden = true;
      view.setAttribute('aria-busy','true');
    }
    async function convert() {
      if (!source) return;
      invalidate();
      const version = encoding;
      const type = 'image/' + format;
      const name = format === 'jpeg' ? 'JPG' : format.toUpperCase();
      const {image, bytes, own} = source;
      const scale = Math.min(1, Number(edge.value) / Math.max(image.naturalWidth,image.naturalHeight));
      const canvas = document.createElement('canvas');
      canvas.width = Math.max(1,Math.round(image.naturalWidth * scale));
      canvas.height = Math.max(1,Math.round(image.naturalHeight * scale));
      formatButtons.forEach(el => el.setAttribute('aria-pressed',String(el.dataset.format === format)));
      $('#opaque-note').textContent = labels.white;
      $('#opaque-note').hidden = format !== 'jpeg' || !source.alphaPossible;
      status.textContent = labels.converting.replace('{format}', name);
      try {
        const gfx = canvas.getContext('2d');
        if (format === 'jpeg') {
          gfx.fillStyle = '#fff';
          gfx.fillRect(0,0,canvas.width,canvas.height);
        }
        gfx.imageSmoothingQuality = 'high';
        gfx.drawImage(image,0,0,canvas.width,canvas.height);
        const blob = await new Promise(resolve=>canvas.toBlob(resolve,type,.78));
        if (version !== encoding) return;
        if (!blob || blob.type !== type || !blob.size) throw new Error();
        resultURL = URL.createObjectURL(blob);
        output.src = resultURL;
        await output.decode();
        if (version !== encoding) return;
        output.hidden = false;
        save.href = resultURL;
        save.download = 'FreeKit-' + Math.max(canvas.width,canvas.height) + '.' + (format === 'jpeg' ? 'jpg' : format);
        save.removeAttribute('aria-disabled');
        share.disabled = !base;
        compare.disabled = false;
        const delta = Math.round((1 - blob.size/bytes)*100);
        const diff = $('#difference');
        diff.textContent = (delta === 0 ? labels.equal : delta > 0 ? labels.saved : labels.larger).replace('{percent}',Math.abs(delta));
        diff.classList.toggle('positive',delta>0);
        $('#bytes-out').textContent = size(blob.size);
        status.textContent = canvas.width + ' × ' + canvas.height + ' · ' + name + ' · ' + size(blob.size);
        measure(own ? 'image.ready.own' : 'image.ready.sample');
      } catch {
        if (version === encoding) {
          invalidate();
          status.textContent = labels.encodeFailed;
          view.setAttribute('aria-busy','false');
          measure('image.encode_error');
        }
      } finally {
        if (version === encoding) view.setAttribute('aria-busy','false');
        canvas.width = canvas.height = 0;
      }
    }
    function fail(message) {
      error.textContent = message;
      status.textContent = '';
      original.hidden = true;
      view.setAttribute('aria-busy','false');
      reset.hidden = false;
      measure('image.input_error');
    }
    function releaseSource() {
      if (currentURL) URL.revokeObjectURL(currentURL);
      source = currentURL = undefined;
    }
    async function openImage(files) {
      const token = ++loading;
      const own = files !== null, pick = files?.[0];
      invalidate();
      releaseSource();
      original.src = sample;
      original.alt = alt;
      original.hidden = false;
      $('#bytes-in').textContent = '';
      $('#photo-kind').textContent = labels.exampleName;
      $('#opaque-note').hidden = true;
      error.textContent = '';
      reset.hidden = !own;
      choose.querySelector('span').textContent = own ? labels.rechoose : labels.pick;
      status.textContent = labels.reading;
      if (own) {
        $('#recipe-state').textContent = '';
        if (files.length !== 1 || !pick.size || !['image/png','image/webp','image/jpeg'].includes(pick.type)) return fail(labels.invalidImage);
        if (pick.size > 16 * 1024 * 1024) return fail(labels.limits);
      }
      const image = new Image();
      try {
        if (own) {
          // Keep animated formats out of a still image export.
          if (pick.type !== 'image/jpeg') {
            const header = new Uint8Array(await pick.slice(0,65536).arrayBuffer());
            if (token !== loading) return;
            const meta = new TextDecoder('latin1').decode(header);
            const animatedWebP = pick.type === 'image/webp' && meta.slice(12,16)==='VP8X' && (header[20]&2);
            const animatedPNG = pick.type === 'image/png' && meta.includes('acTL') &&
              (!meta.includes('IDAT') || meta.indexOf('acTL') < meta.indexOf('IDAT'));
            if (animatedWebP || animatedPNG) return fail(labels.invalidImage);
          }
          currentURL = URL.createObjectURL(pick);
        }
        image.src = own ? currentURL : sample;
        await image.decode();
        if (token !== loading) return;
        if (!image.naturalWidth || !image.naturalHeight) return fail(labels.invalidImage);
        if (image.naturalWidth * image.naturalHeight > 24000000) {
          releaseSource();
          return fail(labels.limits);
        }
        const bytes = own ? pick.size : atob(sample.split(',')[1]).length;
        source = {image, bytes, own, alphaPossible: own && pick.type !== 'image/jpeg'};
        original.src = image.src;
        original.alt = own ? labels.provided : alt;
        $('#photo-kind').textContent = own ? labels.provided : labels.exampleName;
        $('#bytes-in').textContent = size(bytes);
        await convert();
      } catch {
        if (token !== loading) return;
        releaseSource();
        fail(labels.invalidImage);
      }
    }
    choose.addEventListener('click',()=>file.click());
    file.addEventListener('change',()=>{
      if (file.files.length) openImage(Array.from(file.files));
      file.value='';
    });
    reset.addEventListener('click',()=>{openImage(null); choose.focus({preventScroll:true});});
    document.addEventListener('dragover',event=>{
      if (!event.dataTransfer.types.includes('Files')) return;
      event.preventDefault();view.classList.add('dragging');
    });
    document.addEventListener('dragleave',event=>{
      if (!event.relatedTarget) view.classList.remove('dragging');
    });
    document.addEventListener('drop',event=>{
      if (!event.dataTransfer.types.includes('Files')) return;
      event.preventDefault();view.classList.remove('dragging');
      openImage(Array.from(event.dataTransfer.files));
    });
    edge.addEventListener('change',convert);
    formatButtons.forEach(b=>b.addEventListener('click',()=>{
      format=b.dataset.format;
      $('#recipe-state').textContent = '';
      convert();
    }));
    compare.addEventListener('input',()=>view.style.setProperty('--split', compare.value + '%'));
    save.addEventListener('click',event=>{
      if (!save.hasAttribute('href')) {event.preventDefault();return;}
      measure(source.own ? 'image.download.own' : 'image.download.sample');
      if (source.own && incoming) measure('image.shared_activation');
    });
    share.hidden = !base;
    share.addEventListener('click',async()=>{
      if (!base || share.disabled) return;
      const v = encoding;
      const link = base + '#recipe=' + edge.value + '-' + format;
      address.hidden = true;
      try {
        await navigator.clipboard.writeText(link);
        if (v !== encoding) return;
        copyStatus.textContent = labels.presetDone;
        measure('image.share_copied');
      } catch {
        if (v !== encoding) return;
        copyStatus.textContent = labels.presetFail;
        address.value=link;
        address.hidden=false;
        address.focus();address.select();
      }
    });
    address.addEventListener('keydown',event=>{
      if(event.key==='Escape'){address.hidden=true;share.focus();}
    });
    const rate = $('#post-rate'), need = $('#bottleneck'), brief = $('#brief'), reply = $('#brief-status');
    $('#coaching').addEventListener('click',()=>measure('coaching.open'));
    function draft() {
      reply.textContent = brief.value = '';
      $('#proposal').hidden = !rate.value || !need.value;
      if (!rate.value || !need.value) return;
      const describe = el => el.selectedOptions[0].textContent;
      brief.value = labels.draft.replace('{frequency}',describe(rate)).replace('{need}',describe(need));
      measure('coaching.draft_ready');
    }
    [rate,need].forEach(el=>el.addEventListener('change',draft));
    $('#copy-brief').addEventListener('click',async()=>{
      if(!brief.value)return;
      try {
        await navigator.clipboard.writeText(brief.value);
        reply.textContent = labels.draftDone;
        measure('coaching.draft_copied');
      } catch {
        brief.focus();brief.select();reply.textContent = labels.draftFail;
      }
    });
    // Opening a shared link in the current tab must not keep a private picture or draft visible.
    function start() {
      incoming = /^#recipe=(960|1600|2400)-(jpeg|png|webp)$/.exec(location.hash);
      measure('image.entry.' + (incoming ? 'shared' : fromCatalog ? 'catalog' : document.referrer ? 'external' : 'direct'));
      edge.value = incoming ? incoming[1] : '960';
      format = incoming ? incoming[2] : 'jpeg';
      const fallback = format === 'webp' && webp.hidden;
      if (fallback) format = 'png'; // Preserve transparency when the shared encoder is unavailable.
      $('#recipe-state').textContent = fallback ? labels.webpFallback :
        incoming ? labels.incoming : location.hash.startsWith('#recipe') ? labels.expired : '';
      rate.value = need.value = '';
      draft();
      $('#plan').open = false;
      view.style.setProperty('--split', '50%');
      compare.value = '50';
      openImage(null);
    }
    window.addEventListener('hashchange',()=>{if (location.hash.startsWith('#recipe')) start();});
    start();
  }
