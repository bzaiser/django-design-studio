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
            '.ds-md-preview hr { margin: 1.25rem 0; opacity: 0.25; }'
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
        var ext = guessExt(fname, viewUrl);

        container.innerHTML = '';
        delete container.dataset.dsPdfToken;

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
        bindModalBackButton: bindModalBackButton
    };
})();
