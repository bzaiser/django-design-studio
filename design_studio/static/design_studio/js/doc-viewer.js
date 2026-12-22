/* Design Studio Universal Document Viewer (PDF.js Canvas + Images + Media + Office Preview)
 * Works consistently across Desktop, Android Tablet/Phone, iOS Safari & Standalone PWAs.
 */
(function () {
    if (window.DSDocViewer) return;

    var pdfJsPromise = null;

    function injectStyles() {
        if (document.getElementById('dsDocViewerStyles')) return;
        var st = document.createElement('style');
        st.id = 'dsDocViewerStyles';
        st.textContent = [
            '.ds-doc-viewer-modal .modal-dialog { max-width: min(96vw, 1320px); }',
            '@media (min-width: 992px) { .ds-doc-viewer-modal .modal-content { height: 92vh; } }',
            '@media (max-width: 991.98px) {',
            '  .ds-doc-viewer-modal .modal-dialog { margin: 0; width: 100%; max-width: 100%; height: 100dvh; }',
            '  .ds-doc-viewer-modal .modal-content { height: 100dvh; border: 0; border-radius: 0; }',
            '}',
            '.ds-doc-viewer-modal .modal-header {',
            '  padding: max(0.5rem, env(safe-area-inset-top)) 0.75rem 0.5rem 0.75rem;',
            '  gap: 0.5rem;',
            '}',
            '.ds-doc-viewer-modal .modal-body { padding: 0.35rem; overflow: auto; -webkit-overflow-scrolling: touch; background: var(--bs-tertiary-bg, #f1f5f9); }',
            '.ds-doc-viewer-modal .modal-footer {',
            '  padding: 0.45rem 0.75rem max(0.5rem, env(safe-area-inset-bottom)) 0.75rem;',
            '  gap: 0.5rem;',
            '}',
            '.ds-pdf-toolbar {',
            '  position: sticky; top: 0; z-index: 5;',
            '  display: flex; flex-wrap: wrap; align-items: center; justify-content: center; gap: 0.35rem;',
            '  padding: 0.35rem 0.5rem; margin-bottom: 0.5rem;',
            '  background: var(--bs-body-bg, #fff); border-bottom: 1px solid var(--bs-border-color, #dee2e6);',
            '  border-radius: 0.5rem; box-shadow: 0 1px 3px rgba(0,0,0,0.06);',
            '}',
            '.ds-pdf-pages { display: flex; flex-direction: column; align-items: center; gap: 0.65rem; padding-bottom: 0.75rem; }',
            '.ds-pdf-page-wrap { background: #fff; box-shadow: 0 2px 10px rgba(15,23,42,0.12); border-radius: 4px; overflow: hidden; max-width: 100%; }',
            '.ds-pdf-page-wrap canvas { display: block; height: auto; }',
            '.ds-doc-viewer-modal .ds-md-preview {',
            '  max-width: 820px; margin: 0.5rem auto; padding: clamp(1rem, 3vw, 2.25rem);',
            '  background: var(--bs-body-bg, #fff); border: 1px solid var(--bs-border-color, #dee2e6);',
            '  border-radius: 0.5rem; box-shadow: 0 1px 4px rgba(15,23,42,0.06);',
            '}',
            '.ds-md-preview { line-height: 1.65; word-break: break-word; color: var(--bs-body-color, inherit); }',
            '.ds-md-preview > :first-child { margin-top: 0; }',
            '.ds-md-preview > :last-child { margin-bottom: 0; }',
            '.ds-md-preview h1, .ds-md-preview h2, .ds-md-preview h3, .ds-md-preview h4, .ds-md-preview h5, .ds-md-preview h6 { font-weight: 700; line-height: 1.3; margin-top: 1.35em; margin-bottom: 0.55em; }',
            '.ds-md-preview h1 { font-size: 1.65rem; padding-bottom: 0.35rem; border-bottom: 1px solid var(--bs-border-color, #dee2e6); }',
            '.ds-md-preview h2 { font-size: 1.35rem; padding-bottom: 0.25rem; border-bottom: 1px solid var(--bs-border-color, #dee2e6); }',
            '.ds-md-preview h3 { font-size: 1.15rem; }',
            '.ds-md-preview h4, .ds-md-preview h5, .ds-md-preview h6 { font-size: 1rem; }',
            '.ds-md-preview p { margin-bottom: 0.85rem; }',
            '.ds-md-preview ul, .ds-md-preview ol { padding-left: 1.5rem; margin-bottom: 0.85rem; }',
            '.ds-md-preview ul.list-unstyled { padding-left: 0.25rem; }',
            '.ds-md-preview li + li { margin-top: 0.2rem; }',
            '.ds-md-preview blockquote { margin: 1rem 0; padding: 0.5rem 1rem; border-left: 4px solid var(--bs-primary, #0d6efd); background: var(--bs-tertiary-bg, #f8f9fa); border-radius: 0 0.375rem 0.375rem 0; color: var(--bs-secondary-color, #495057); }',
            '.ds-md-preview code { font-size: 0.88em; padding: 0.12em 0.35em; border-radius: 0.25rem; background: var(--bs-tertiary-bg, #f1f5f9); }',
            '.ds-md-preview pre.ds-md-code { margin: 1rem 0; padding: 0.85rem 1rem; border-radius: 0.5rem; background: var(--bs-tertiary-bg, #f1f5f9); border: 1px solid var(--bs-border-color, #dee2e6); overflow-x: auto; }',
            '.ds-md-preview pre.ds-md-code code { padding: 0; background: transparent; font-size: 0.85rem; }',
            '.ds-md-preview hr { margin: 1.25rem 0; opacity: 0.25; }',
            '.ds-md-preview img.ds-md-inline-img { display: inline-block; vertical-align: middle; margin: 0 0.35rem 0 0; border-radius: 0.25rem; object-fit: contain; }',
            '.ds-doc-editor-wrap { width: 100%; max-width: 1240px; height: 100%; margin: 0 auto; text-align: left; display: flex; flex-direction: column; gap: 0.5rem; }',
            '.ds-doc-editor-toolbar { display: flex; flex-wrap: wrap; align-items: center; gap: 0.35rem; padding: 0.45rem 0.6rem; background: var(--bs-body-bg, #fff); border: 1px solid var(--bs-border-color, #dee2e6); border-radius: 0.5rem; }',
            'textarea.form-control.ds-doc-editor-textarea { flex: 1 1 auto; width: 100%; min-height: max(58vh, 460px); height: 68vh; font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace; font-size: 0.9rem; line-height: 1.55; resize: vertical; background: var(--bs-body-bg, #fff); color: var(--bs-body-color, inherit); }',
            '.ds-doc-backups-menu { min-width: 290px; max-height: 280px; overflow-y: auto; }',
            '.ds-doc-media-panel { padding: 0.6rem; background: var(--bs-body-bg, #fff); border: 1px solid var(--bs-border-color, #dee2e6); border-radius: 0.5rem; }',
            '.ds-doc-media-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(105px, 1fr)); gap: 0.5rem; max-height: 240px; overflow-y: auto; }',
            '.ds-doc-media-card { cursor: pointer; border: 1px solid var(--bs-border-color, #dee2e6); border-radius: 0.375rem; padding: 0.25rem; background: var(--bs-tertiary-bg, #f8f9fa); text-align: center; transition: border-color 0.15s, transform 0.12s; }',
            '.ds-doc-media-card:hover { border-color: var(--bs-primary, #0d6efd); transform: translateY(-1px); }',
            '.ds-doc-media-card img { width: 100%; height: 68px; object-fit: cover; border-radius: 0.25rem; display: block; }'
        ].join('\n');
        document.head.appendChild(st);
    }

    function loadPdfJs(pdfJsUrl, workerUrl) {
        if (window.pdfjsLib) {
            if (workerUrl) window.pdfjsLib.GlobalWorkerOptions.workerSrc = workerUrl;
            return Promise.resolve(window.pdfjsLib);
        }
        if (pdfJsPromise) return pdfJsPromise;
        var src = pdfJsUrl || '/static/design_studio/vendor/pdfjs/pdf.min.js';
        var wSrc = workerUrl || '/static/design_studio/vendor/pdfjs/pdf.worker.min.js';
        pdfJsPromise = new Promise(function (resolve, reject) {
            var s = document.createElement('script');
            s.src = src;
            s.async = true;
            s.onload = function () {
                if (!window.pdfjsLib) { reject(new Error('pdfjsLib missing')); return; }
                window.pdfjsLib.GlobalWorkerOptions.workerSrc = wSrc;
                resolve(window.pdfjsLib);
            };
            s.onerror = function () {
                pdfJsPromise = null;
                reject(new Error('Failed to load pdf.js'));
            };
            document.head.appendChild(s);
        });
        return pdfJsPromise;
    }

    function renderPdfFallback(container, viewUrl, dlUrl) {
        container.innerHTML =
            '<div class="py-5 px-3 text-center">' +
                '<i class="bi bi-file-earmark-pdf fs-1 text-danger d-block mb-2"></i>' +
                '<div class="fw-semibold mb-2">PDF-Vorschau konnte nicht direkt gerendert werden.</div>' +
                '<div class="d-flex flex-wrap justify-content-center gap-2">' +
                    (viewUrl ? '<a href="' + viewUrl + '" target="_blank" rel="noopener noreferrer" class="btn btn-sm btn-outline-primary rounded-pill px-3"><i class="bi bi-box-arrow-up-right me-1"></i>Im Tab öffnen</a>' : '') +
                    (dlUrl ? '<a href="' + dlUrl + '" download class="btn btn-sm btn-primary rounded-pill px-3"><i class="bi bi-download me-1"></i>Herunterladen</a>' : '') +
                '</div>' +
            '</div>';
    }

    function renderPdf(container, viewUrl, opts) {
        opts = opts || {};
        container.innerHTML =
            '<div class="py-5 text-muted small text-center">' +
                '<span class="spinner-border spinner-border-sm me-2"></span>PDF wird geladen…' +
            '</div>';

        var renderToken = String(Date.now()) + '-' + Math.random();
        container.dataset.dsPdfToken = renderToken;

        loadPdfJs(opts.pdfJsUrl, opts.pdfWorkerUrl)
            .then(function (pdfjsLib) {
                return pdfjsLib.getDocument({ url: viewUrl, withCredentials: true }).promise;
            })
            .then(function (pdfDoc) {
                if (container.dataset.dsPdfToken !== renderToken) return;
                var totalPages = pdfDoc.numPages;
                var zoomFactor = 1.0;

                container.innerHTML = '';
                var tb = document.createElement('div');
                tb.className = 'ds-pdf-toolbar';
                tb.innerHTML =
                    '<button type="button" class="btn btn-sm btn-outline-secondary py-0 px-2" data-act="zoom-out" title="Verkleinern"><i class="bi bi-dash-lg"></i></button>' +
                    '<span class="small fw-semibold px-1" data-role="zoom-lbl">100%</span>' +
                    '<button type="button" class="btn btn-sm btn-outline-secondary py-0 px-2" data-act="zoom-in" title="Vergrößern"><i class="bi bi-plus-lg"></i></button>' +
                    '<button type="button" class="btn btn-sm btn-outline-secondary py-0 px-2" data-act="zoom-fit" title="An Breite anpassen"><i class="bi bi-arrows-angle-expand me-1"></i>Anpassen</button>' +
                    '<span class="small text-muted ms-2">' + totalPages + (totalPages === 1 ? ' Seite' : ' Seiten') + '</span>';
                var pagesWrap = document.createElement('div');
                pagesWrap.className = 'ds-pdf-pages';
                container.appendChild(tb);
                container.appendChild(pagesWrap);

                var zoomLbl = tb.querySelector('[data-role="zoom-lbl"]');

                function drawAllPages() {
                    if (container.dataset.dsPdfToken !== renderToken) return;
                    if (zoomLbl) zoomLbl.textContent = Math.round(zoomFactor * 100) + '%';
                    pagesWrap.innerHTML = '';
                    var availW = Math.max(260, (container.clientWidth || window.innerWidth) - 20);
                    var dpr = Math.min(window.devicePixelRatio || 1, 2.25);

                    var chain = Promise.resolve();
                    for (var p = 1; p <= totalPages; p++) {
                        (function (pageNum) {
                            chain = chain.then(function () {
                                if (container.dataset.dsPdfToken !== renderToken) return;
                                return pdfDoc.getPage(pageNum).then(function (page) {
                                    if (container.dataset.dsPdfToken !== renderToken) return;
                                    var baseVp = page.getViewport({ scale: 1 });
                                    var fitScale = Math.min(availW / baseVp.width, 2.2);
                                    var cssScale = Math.max(0.35, fitScale * zoomFactor);
                                    var cssVp = page.getViewport({ scale: cssScale });
                                    var renderVp = page.getViewport({ scale: cssScale * dpr });

                                    var wrap = document.createElement('div');
                                    wrap.className = 'ds-pdf-page-wrap';
                                    var canvas = document.createElement('canvas');
                                    canvas.width = Math.floor(renderVp.width);
                                    canvas.height = Math.floor(renderVp.height);
                                    canvas.style.width = Math.floor(cssVp.width) + 'px';
                                    canvas.style.height = Math.floor(cssVp.height) + 'px';
                                    wrap.appendChild(canvas);
                                    pagesWrap.appendChild(wrap);

                                    return page.render({
                                        canvasContext: canvas.getContext('2d'),
                                        viewport: renderVp
                                    }).promise;
                                });
                            });
                        })(p);
                    }
                }

                tb.addEventListener('click', function (ev) {
                    var b = ev.target.closest('[data-act]');
                    if (!b) return;
                    var act = b.dataset.act;
                    if (act === 'zoom-in') zoomFactor = Math.min(2.5, Math.round((zoomFactor + 0.25) * 100) / 100);
                    else if (act === 'zoom-out') zoomFactor = Math.max(0.5, Math.round((zoomFactor - 0.25) * 100) / 100);
                    else if (act === 'zoom-fit') zoomFactor = 1.0;
                    drawAllPages();
                });

                // Wait one frame so modal width is measured accurately
                requestAnimationFrame(function () { drawAllPages(); });
            })
            .catch(function () {
                if (container.dataset.dsPdfToken !== renderToken) return;
                renderPdfFallback(container, viewUrl, opts.downloadUrl || viewUrl);
            });
    }

    function guessExt(fname, url) {
        var clean = function (s) {
            if (!s) return '';
            var base = String(s).split('?')[0].split('#')[0];
            var dot = base.lastIndexOf('.');
            return dot !== -1 ? base.slice(dot + 1).toLowerCase() : '';
        };
        return clean(fname) || clean(url);
    }

    function getCsrfToken(explicitToken) {
        if (explicitToken) return explicitToken;
        var m = document.cookie.match(/(?:^|;\s*)csrftoken=([^;]+)/);
        return m ? decodeURIComponent(m[1]) : '';
    }

    function escapeHtml(s) {
        return String(s || '').replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
    }

    function insertAroundSelection(ta, before, after, placeholder, savedCursor) {
        var start = (savedCursor && typeof savedCursor.start === 'number') ? savedCursor.start : (ta.selectionStart || 0);
        var end = (savedCursor && typeof savedCursor.end === 'number') ? savedCursor.end : (ta.selectionEnd || 0);
        var taScroll = (savedCursor && typeof savedCursor.scrollTop === 'number') ? savedCursor.scrollTop : (ta.scrollTop || 0);
        var scrollHost = ta.closest('.modal-body');
        var hostScroll = scrollHost ? scrollHost.scrollTop : null;
        var winX = window.scrollX;
        var winY = window.scrollY;

        var len = ta.value.length;
        start = Math.max(0, Math.min(start, len));
        end = Math.max(start, Math.min(end, len));
        var sel = ta.value.slice(start, end) || placeholder || '';
        var inserted = before + sel + after;

        if (typeof ta.setRangeText === 'function') {
            ta.setRangeText(inserted, start, end, 'preserve');
        } else {
            ta.value = ta.value.slice(0, start) + inserted + ta.value.slice(end);
        }

        var caretStart = start + before.length;
        var caretEnd = (!after && !placeholder) ? caretStart : (caretStart + sel.length);

        var restorePos = function () {
            try {
                ta.focus({ preventScroll: true });
            } catch (e) {
                ta.focus();
            }
            ta.setSelectionRange(caretStart, caretEnd);
            ta.scrollTop = taScroll;
            if (scrollHost && hostScroll !== null) scrollHost.scrollTop = hostScroll;
            if (!scrollHost) window.scrollTo(winX, winY);
        };
        restorePos();
        requestAnimationFrame(restorePos);
        return { start: caretStart, end: caretEnd, scrollTop: taScroll };
    }

    function openInlineEditor(container, editorOpts) {
        injectStyles();
        if (!container) return;
        editorOpts = editorOpts || {};
        var editUrl = editorOpts.editUrl || '';
        if (!editUrl) return;
        var ext = String(editorOpts.ext || '').toLowerCase();
        var isMd = ext === '.md' || ext === '.markdown' || ext === 'md' || ext === 'markdown';
        var state = {
            rawContent: typeof editorOpts.rawContent === 'string' ? editorOpts.rawContent : '',
            previewHtml: typeof editorOpts.previewHtml === 'string' ? editorOpts.previewHtml : container.innerHTML,
            backups: Array.isArray(editorOpts.backups) ? editorOpts.backups.slice() : []
        };
        var csrfToken = getCsrfToken(editorOpts.csrfToken);

        container.innerHTML = '';
        var wrap = document.createElement('div');
        wrap.className = 'ds-doc-editor-wrap';

        var tb = document.createElement('div');
        tb.className = 'ds-doc-editor-toolbar';

        var leftGroup = document.createElement('div');
        leftGroup.className = 'd-flex flex-wrap align-items-center gap-1';
        var mediaApiUrl = editorOpts.mediaApiUrl || '';
        var mediaPanel = null;
        var lastCursor = { start: 0, end: 0, scrollTop: 0 };
        var captureCursor = function () {
            if (!ta) return;
            lastCursor = {
                start: ta.selectionStart || 0,
                end: ta.selectionEnd || 0,
                scrollTop: ta.scrollTop || 0
            };
        };
        if (isMd) {
            var mdBtns = [
                { lbl: 'H2', title: 'Überschrift', fn: function (ta) { lastCursor = insertAroundSelection(ta, '\n## ', '\n', 'Überschrift', lastCursor); } },
                { lbl: 'B', title: 'Fett', cls: 'fw-bold', fn: function (ta) { lastCursor = insertAroundSelection(ta, '**', '**', 'Fett', lastCursor); } },
                { lbl: 'I', title: 'Kursiv', cls: 'fst-italic', fn: function (ta) { lastCursor = insertAroundSelection(ta, '*', '*', 'Kursiv', lastCursor); } },
                { lbl: '• Liste', title: 'Liste', fn: function (ta) { lastCursor = insertAroundSelection(ta, '\n- ', '', 'Listenpunkt', lastCursor); } },
                { lbl: 'Link', title: 'Link einfügen', fn: function (ta) { lastCursor = insertAroundSelection(ta, '[', '](https://)', 'Linktext', lastCursor); } },
                { lbl: 'Tabelle', title: 'Tabelle einfügen', fn: function (ta) { lastCursor = insertAroundSelection(ta, '\n| Spalte 1 | Spalte 2 |\n| --- | --- |\n| ', ' | Wert |\n', 'Wert', lastCursor); } }
            ];
            mdBtns.forEach(function (spec) {
                var b = document.createElement('button');
                b.type = 'button';
                b.className = 'btn btn-sm btn-outline-secondary py-0 px-2 ' + (spec.cls || '');
                b.title = spec.title;
                b.textContent = spec.lbl;
                b.addEventListener('mousedown', captureCursor);
                b.addEventListener('click', function () { spec.fn(ta); });
                leftGroup.appendChild(b);
            });
            if (mediaApiUrl) {
                var mediaBtn = document.createElement('button');
                mediaBtn.type = 'button';
                mediaBtn.className = 'btn btn-sm btn-outline-primary py-0 px-2';
                mediaBtn.title = 'Bild aus der Mediathek einfügen';
                mediaBtn.innerHTML = '<i class="bi bi-images me-1"></i>Mediathek';
                mediaBtn.addEventListener('mousedown', captureCursor);
                leftGroup.appendChild(mediaBtn);

                mediaPanel = document.createElement('div');
                mediaPanel.className = 'ds-doc-media-panel d-none';
                mediaPanel.innerHTML =
                    '<div class="d-flex flex-wrap align-items-center gap-2 mb-2">' +
                        '<input type="search" class="form-control form-control-sm flex-grow-1" style="min-width:160px; max-width:280px;" placeholder="Mediathek durchsuchen…" data-role="media-q">' +
                        '<select class="form-select form-select-sm" style="width:auto;" data-role="media-size" title="Einfüge-Größe">' +
                            '<option value="md">Original (Markdown)</option>' +
                            '<option value="32">Icon (32 px inline)</option>' +
                            '<option value="48" selected>Logo (48 px inline)</option>' +
                            '<option value="64">Logo groß (64 px inline)</option>' +
                            '<option value="200">Klein (200 px)</option>' +
                            '<option value="420">Mittel (420 px)</option>' +
                        '</select>' +
                        '<button type="button" class="btn btn-sm btn-outline-secondary py-0 px-2 ms-auto" data-role="media-close" title="Schließen"><i class="bi bi-x-lg"></i></button>' +
                    '</div>' +
                    '<div class="ds-doc-media-grid" data-role="media-grid"><div class="small text-muted py-2">Lade Mediathek…</div></div>';

                var qInp = mediaPanel.querySelector('[data-role="media-q"]');
                var szSel = mediaPanel.querySelector('[data-role="media-size"]');
                var mGrid = mediaPanel.querySelector('[data-role="media-grid"]');
                var mClose = mediaPanel.querySelector('[data-role="media-close"]');
                var mLoaded = false;
                var mTimer = null;

                function loadMediaGrid(qStr) {
                    mGrid.innerHTML = '<div class="small text-muted py-2"><span class="spinner-border spinner-border-sm me-1"></span>Lade…</div>';
                    var sep = mediaApiUrl.indexOf('?') === -1 ? '?' : '&';
                    var url = mediaApiUrl + sep + 'relaxed=1&limit=36' + (qStr ? ('&q=' + encodeURIComponent(qStr)) : '');
                    fetch(url, { headers: { 'X-Requested-With': 'XMLHttpRequest' }, credentials: 'same-origin' })
                        .then(function (r) { if (!r.ok) throw new Error(r.status); return r.json(); })
                        .then(function (d) {
                            var items = (d && Array.isArray(d.items)) ? d.items : [];
                            mGrid.innerHTML = '';
                            if (!items.length) {
                                mGrid.innerHTML = '<div class="small text-muted py-2">Keine Bilder gefunden.</div>';
                                return;
                            }
                            items.forEach(function (a) {
                                var card = document.createElement('button');
                                card.type = 'button';
                                card.className = 'ds-doc-media-card';
                                card.title = a.title || a.original_filename || 'Bild einfügen';
                                var altTxt = (a.alt_text || a.title || a.original_filename || 'Bild').replace(/"/g, '');
                                card.innerHTML =
                                    '<img src="' + escapeHtml(a.thumb_url || a.url) + '" alt="' + escapeHtml(altTxt) + '" loading="lazy">' +
                                    '<div class="small text-truncate mt-1" style="font-size:0.72rem;">' + escapeHtml(a.title || a.original_filename || 'Bild') + '</div>';
                                card.addEventListener('click', function () {
                                    var sz = szSel ? szSel.value : 'md';
                                    var snippet = '';
                                    if (sz === 'md') {
                                        snippet = '![' + altTxt + '](' + a.url + ')';
                                    } else if (sz === '32' || sz === '48' || sz === '64') {
                                        snippet = '<img src="' + a.url + '" width="' + sz + '" height="' + sz + '" valign="middle" alt="' + altTxt + '"> ';
                                    } else {
                                        snippet = '<img src="' + a.url + '" width="' + sz + '" alt="' + altTxt + '">';
                                    }
                                    mediaPanel.classList.add('d-none');
                                    lastCursor = insertAroundSelection(ta, snippet, '', '', lastCursor);
                                });
                                mGrid.appendChild(card);
                            });
                        })
                        .catch(function () {
                            mGrid.innerHTML = '<div class="small text-danger py-2">Mediathek konnte nicht geladen werden.</div>';
                        });
                }

                mediaBtn.addEventListener('click', function () {
                    var willShow = mediaPanel.classList.contains('d-none');
                    mediaPanel.classList.toggle('d-none', !willShow);
                    if (willShow && !mLoaded) {
                        mLoaded = true;
                        loadMediaGrid('');
                    }
                    if (willShow && qInp) qInp.focus();
                });
                if (mClose) mClose.addEventListener('click', function () { mediaPanel.classList.add('d-none'); });
                if (qInp) {
                    qInp.addEventListener('input', function () {
                        clearTimeout(mTimer);
                        mTimer = setTimeout(function () { loadMediaGrid(qInp.value.trim()); }, 220);
                    });
                }
            }
        }

        var bkpDrop = document.createElement('div');
        bkpDrop.className = 'dropdown';
        var bkpToggle = document.createElement('button');
        bkpToggle.type = 'button';
        bkpToggle.className = 'btn btn-sm btn-outline-secondary rounded-pill py-0 px-2 dropdown-toggle';
        bkpToggle.setAttribute('data-bs-toggle', 'dropdown');
        bkpToggle.setAttribute('aria-expanded', 'false');
        var bkpMenu = document.createElement('div');
        bkpMenu.className = 'dropdown-menu ds-doc-backups-menu p-2 shadow-sm';
        bkpDrop.appendChild(bkpToggle);
        bkpDrop.appendChild(bkpMenu);
        leftGroup.appendChild(bkpDrop);

        var rightGroup = document.createElement('div');
        rightGroup.className = 'd-flex flex-wrap align-items-center gap-2 ms-auto';
        var statusEl = document.createElement('span');
        statusEl.className = 'small text-muted';
        var cancelBtn = document.createElement('button');
        cancelBtn.type = 'button';
        cancelBtn.className = 'btn btn-sm btn-outline-secondary rounded-pill px-3';
        cancelBtn.textContent = 'Abbrechen';
        var saveBtn = document.createElement('button');
        saveBtn.type = 'button';
        saveBtn.className = 'btn btn-sm btn-primary rounded-pill px-3 fw-semibold';
        saveBtn.innerHTML = '<i class="bi bi-check2 me-1"></i>Speichern';
        rightGroup.appendChild(statusEl);
        rightGroup.appendChild(cancelBtn);
        rightGroup.appendChild(saveBtn);

        tb.appendChild(leftGroup);
        tb.appendChild(rightGroup);

        var ta = document.createElement('textarea');
        ta.className = 'form-control ds-doc-editor-textarea';
        ta.value = state.rawContent;
        ta.spellcheck = true;
        ['keyup', 'mouseup', 'select', 'input', 'blur', 'scroll'].forEach(function (evName) {
            ta.addEventListener(evName, captureCursor);
        });

        var hintEl = document.createElement('div');
        hintEl.className = 'small text-muted px-1';
        hintEl.innerHTML = '<i class="bi bi-shield-check me-1"></i>Beim Speichern wird automatisch eine Sicherheitskopie des bisherigen Stands angelegt. Tipp: <kbd>Strg</kbd>+<kbd>S</kbd> speichert direkt.';

        wrap.appendChild(tb);
        if (mediaPanel) wrap.appendChild(mediaPanel);
        wrap.appendChild(ta);
        wrap.appendChild(hintEl);
        container.appendChild(wrap);

        function notifyUpdate() {
            if (typeof editorOpts.onUpdate === 'function') {
                editorOpts.onUpdate({
                    rawContent: state.rawContent,
                    previewHtml: state.previewHtml,
                    backups: state.backups
                });
            }
        }

        function postAction(payload) {
            return fetch(editUrl, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                    'X-CSRFToken': csrfToken,
                    'X-Requested-With': 'XMLHttpRequest'
                },
                body: JSON.stringify(payload)
            }).then(function (r) {
                return r.json().then(function (data) {
                    if (!r.ok || data.status !== 'ok') {
                        throw new Error((data && data.message) || ('Fehler ' + r.status));
                    }
                    return data;
                });
            });
        }

        function renderBackupsMenu() {
            var count = state.backups.length;
            bkpDrop.classList.toggle('d-none', count === 0);
            bkpToggle.innerHTML = '<i class="bi bi-clock-history me-1"></i>Sicherungen (' + count + ')';
            bkpMenu.innerHTML = '';
            if (!count) return;
            state.backups.forEach(function (b) {
                var row = document.createElement('div');
                row.className = 'd-flex align-items-center justify-content-between gap-2 py-1 border-bottom small';
                var meta = document.createElement('div');
                meta.className = 'min-w-0';
                meta.innerHTML = '<div class="fw-semibold text-truncate">' + escapeHtml(b.created_at) + '</div>' +
                    '<div class="text-muted text-truncate" style="font-size:0.75rem;">' +
                    (b.created_by ? escapeHtml(b.created_by) + ' · ' : '') +
                    Math.max(1, Math.round((b.size_bytes || 0) / 1024)) + ' KB</div>';
                var acts = document.createElement('div');
                acts.className = 'd-flex align-items-center gap-1 flex-shrink-0';

                var rBtn = document.createElement('button');
                rBtn.type = 'button';
                rBtn.className = 'btn btn-sm btn-outline-primary py-0 px-2';
                rBtn.title = 'Diesen Stand wiederherstellen';
                rBtn.innerHTML = '<i class="bi bi-arrow-counterclockwise"></i>';
                rBtn.addEventListener('click', function () {
                    if (!window.confirm('Sicherung vom ' + b.created_at + ' wiederherstellen? (Der aktuelle Stand wird ebenfalls gesichert.)')) return;
                    statusEl.textContent = 'Stelle wieder her…';
                    postAction({ action: 'restore', backup_id: b.id })
                        .then(function (data) {
                            state.rawContent = typeof data.raw_content === 'string' ? data.raw_content : state.rawContent;
                            state.previewHtml = data.html || state.previewHtml;
                            state.backups = Array.isArray(data.backups) ? data.backups : state.backups;
                            notifyUpdate();
                            container.innerHTML = state.previewHtml;
                        })
                        .catch(function (err) {
                            statusEl.textContent = err.message || 'Wiederherstellen fehlgeschlagen.';
                            statusEl.className = 'small text-danger';
                        });
                });

                var dBtn = document.createElement('button');
                dBtn.type = 'button';
                dBtn.className = 'btn btn-sm btn-outline-danger py-0 px-2';
                dBtn.title = 'Diese Sicherung löschen';
                dBtn.innerHTML = '<i class="bi bi-trash"></i>';
                dBtn.addEventListener('click', function () {
                    postAction({ action: 'delete_backup', backup_id: b.id })
                        .then(function (data) {
                            state.backups = Array.isArray(data.backups) ? data.backups : [];
                            notifyUpdate();
                            renderBackupsMenu();
                        })
                        .catch(function (err) {
                            statusEl.textContent = err.message || 'Löschen fehlgeschlagen.';
                            statusEl.className = 'small text-danger';
                        });
                });

                acts.appendChild(rBtn);
                acts.appendChild(dBtn);
                row.appendChild(meta);
                row.appendChild(acts);
                bkpMenu.appendChild(row);
            });

            var purgeBtn = document.createElement('button');
            purgeBtn.type = 'button';
            purgeBtn.className = 'btn btn-sm btn-outline-danger w-100 mt-2';
            purgeBtn.innerHTML = '<i class="bi bi-trash3 me-1"></i>Alle Sicherungen bereinigen';
            purgeBtn.addEventListener('click', function () {
                if (!window.confirm('Alle ' + state.backups.length + ' Sicherungen dieses Dokuments endgültig löschen?')) return;
                postAction({ action: 'purge_backups' })
                    .then(function () {
                        state.backups = [];
                        notifyUpdate();
                        renderBackupsMenu();
                        statusEl.textContent = 'Sicherungen bereinigt.';
                        statusEl.className = 'small text-success';
                    })
                    .catch(function (err) {
                        statusEl.textContent = err.message || 'Bereinigen fehlgeschlagen.';
                        statusEl.className = 'small text-danger';
                    });
            });
            bkpMenu.appendChild(purgeBtn);
        }

        function doSave() {
            saveBtn.disabled = true;
            statusEl.textContent = 'Speichere…';
            statusEl.className = 'small text-muted';
            postAction({ action: 'save', content: ta.value })
                .then(function (data) {
                    state.rawContent = typeof data.raw_content === 'string' ? data.raw_content : ta.value;
                    state.previewHtml = data.html || state.previewHtml;
                    state.backups = Array.isArray(data.backups) ? data.backups : state.backups;
                    notifyUpdate();
                    container.innerHTML = state.previewHtml;
                })
                .catch(function (err) {
                    saveBtn.disabled = false;
                    statusEl.textContent = err.message || 'Speichern fehlgeschlagen.';
                    statusEl.className = 'small text-danger';
                });
        }

        saveBtn.addEventListener('click', doSave);
        cancelBtn.addEventListener('click', function () {
            container.innerHTML = state.previewHtml;
        });
        ta.addEventListener('keydown', function (ev) {
            if ((ev.ctrlKey || ev.metaKey) && ev.key.toLowerCase() === 's') {
                ev.preventDefault();
                doSave();
            }
        });

        renderBackupsMenu();
        ta.focus();
    }

    function render(container, opts) {
        injectStyles();
        if (!container) return;
        opts = opts || {};
        var title = opts.title || 'Dokument';
        var fname = opts.filename || '';
        var viewUrl = opts.viewUrl || '';
        var previewUrl = opts.previewUrl || '';
        var dlUrl = opts.downloadUrl || viewUrl;
        var extracted = opts.extracted || '';
        var editBtn = opts.editBtn || null;
        var ext = guessExt(fname, viewUrl);

        container.innerHTML = '';
        delete container.dataset.dsPdfToken;
        if (editBtn) {
            editBtn.classList.add('d-none');
            editBtn.onclick = null;
        }

        if (viewUrl && ['png', 'jpg', 'jpeg', 'gif', 'webp', 'svg', 'bmp'].indexOf(ext) !== -1) {
            var img = document.createElement('img');
            img.src = viewUrl;
            img.alt = title;
            img.className = 'img-fluid rounded shadow-sm';
            img.style.maxHeight = 'calc(100dvh - 140px)';
            img.style.cursor = 'zoom-in';
            img.addEventListener('click', function () {
                var zoomed = img.dataset.zoomed === '1';
                img.dataset.zoomed = zoomed ? '0' : '1';
                img.style.maxHeight = zoomed ? 'calc(100dvh - 140px)' : 'none';
                img.style.maxWidth = zoomed ? '100%' : 'none';
                img.style.cursor = zoomed ? 'zoom-in' : 'zoom-out';
            });
            container.appendChild(img);
        } else if (viewUrl && ext === 'pdf') {
            renderPdf(container, viewUrl, opts);
        } else if (viewUrl && ['mp3', 'wav', 'ogg', 'm4a'].indexOf(ext) !== -1) {
            var aud = document.createElement('audio');
            aud.src = viewUrl;
            aud.controls = true;
            aud.className = 'w-100 my-4';
            container.appendChild(aud);
        } else if (viewUrl && ['mp4', 'webm', 'mov'].indexOf(ext) !== -1) {
            var vid = document.createElement('video');
            vid.src = viewUrl;
            vid.controls = true;
            vid.playsInline = true;
            vid.className = 'w-100 rounded';
            vid.style.maxHeight = 'calc(100dvh - 140px)';
            container.appendChild(vid);
        } else if (previewUrl) {
            container.innerHTML = '<div class="py-5 text-muted small text-center"><span class="spinner-border spinner-border-sm me-2"></span>Vorschau wird geladen…</div>';
            fetch(previewUrl, { headers: { 'X-Requested-With': 'XMLHttpRequest' } })
                .then(function (r) { if (!r.ok) throw new Error(r.status); return r.json(); })
                .then(function (data) {
                    if (typeof opts.onMeta === 'function') opts.onMeta(data);
                    var dfExt = guessExt(data.filename || fname, data.view_url || viewUrl);
                    var vUrl = data.view_url || viewUrl;
                    if (vUrl && dfExt === 'pdf') {
                        renderPdf(container, vUrl, Object.assign({}, opts, { downloadUrl: data.download_url || dlUrl }));
                    } else if (vUrl && ['png', 'jpg', 'jpeg', 'gif', 'webp', 'svg', 'bmp'].indexOf(dfExt) !== -1) {
                        render(container, Object.assign({}, opts, { filename: data.filename || fname, viewUrl: vUrl, previewUrl: '' }));
                    } else {
                        container.innerHTML = data.html || '<div class="text-muted py-4">Keine Vorschau verfügbar.</div>';
                        if (editBtn && data.can_edit && data.edit_url) {
                            var editState = {
                                rawContent: typeof data.raw_content === 'string' ? data.raw_content : '',
                                previewHtml: container.innerHTML,
                                backups: Array.isArray(data.backups) ? data.backups : [],
                                ext: data.ext || ('.' + dfExt),
                                editUrl: data.edit_url,
                                mediaApiUrl: data.media_api_url || ''
                            };
                            editBtn.classList.remove('d-none');
                            editBtn.onclick = function () {
                                openInlineEditor(container, {
                                    rawContent: editState.rawContent,
                                    previewHtml: editState.previewHtml,
                                    backups: editState.backups,
                                    ext: editState.ext,
                                    editUrl: editState.editUrl,
                                    mediaApiUrl: editState.mediaApiUrl,
                                    csrfToken: opts.csrfToken || '',
                                    onUpdate: function (next) {
                                        if (typeof next.rawContent === 'string') editState.rawContent = next.rawContent;
                                        if (typeof next.previewHtml === 'string') editState.previewHtml = next.previewHtml;
                                        if (Array.isArray(next.backups)) editState.backups = next.backups;
                                    }
                                });
                            };
                        }
                    }
                })
                .catch(function () {
                    container.innerHTML = '<div class="text-danger py-4 small">Vorschau konnte nicht geladen werden.</div>';
                });
        } else if (extracted && extracted.trim()) {
            var pre = document.createElement('pre');
            pre.className = 'text-start small p-3 rounded border bg-body mb-0';
            pre.style.whiteSpace = 'pre-wrap';
            pre.textContent = extracted;
            container.appendChild(pre);
        } else {
            renderPdfFallback(container, viewUrl, dlUrl);
        }
    }

    function bindModalBackButton(modalEl) {
        if (!modalEl || modalEl.dataset.dsBackBound === '1') return;
        modalEl.dataset.dsBackBound = '1';
        var pushed = false;

        modalEl.addEventListener('shown.bs.modal', function () {
            try {
                if (!pushed && window.history && window.history.pushState) {
                    window.history.pushState({ dsDocViewerModal: modalEl.id }, '');
                    pushed = true;
                }
            } catch (e) {}
        });

        modalEl.addEventListener('hidden.bs.modal', function () {
            if (pushed) {
                pushed = false;
                try {
                    if (window.history.state && window.history.state.dsDocViewerModal === modalEl.id) {
                        window.history.back();
                    }
                } catch (e) {}
            }
        });

        window.addEventListener('popstate', function () {
            if (pushed && modalEl.classList.contains('show')) {
                pushed = false;
                if (window.bootstrap) {
                    var inst = bootstrap.Modal.getInstance(modalEl);
                    if (inst) inst.hide();
                }
            }
        });
    }

    injectStyles();
    window.DSDocViewer = {
        render: render,
        openInlineEditor: openInlineEditor,
        bindModalBackButton: bindModalBackButton
    };
})();
