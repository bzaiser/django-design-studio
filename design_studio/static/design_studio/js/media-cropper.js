/* Interactive drag-to-position & zoom crop preview for Design Studio Media Uploads (Vanilla JS, offline-safe) */
(function () {
    'use strict';

    var PRESET_RATIOS = {
        page_bg:  { landscape: [16, 9], portrait: [9, 16], square: [1, 1] },
        hero:     { landscape: [16, 9], portrait: [4, 5],  square: [1, 1] },
        banner:   { landscape: [16, 5], portrait: [2, 3],  square: [1, 1] },
        cards:    { landscape: [3, 2],  portrait: [4, 5],  square: [1, 1] },
        gallery:  { landscape: [3, 2],  portrait: [2, 3],  square: [1, 1] },
        profile:  { landscape: [3, 1],  portrait: [3, 4],  square: [1, 1] },
        social:   { landscape: [191, 100], portrait: [9, 16], square: [1, 1] }
    };

    function getTargetRatio(cat, ori) {
        var c = PRESET_RATIOS[cat] || PRESET_RATIOS.cards;
        var pair = c[ori] || c.landscape || [3, 2];
        return pair[0] / pair[1];
    }

    function getRatioLabel(cat, ori) {
        var c = PRESET_RATIOS[cat] || PRESET_RATIOS.cards;
        var pair = c[ori] || c.landscape || [3, 2];
        if (pair[0] === 191 && pair[1] === 100) return '1.91:1';
        return pair[0] + ':' + pair[1];
    }

    function attach(opts) {
        if (!opts || !opts.fileInput || !opts.hostEl) return null;
        var fileInput = opts.fileInput;
        var catSelect = opts.catSelect || null;
        var oriSelect = opts.oriSelect || null;
        var keepAspectInput = opts.keepAspectInput || null;
        var dropzoneEl = opts.dropzoneEl || null;
        var hostEl = opts.hostEl;
        var cropInput = opts.cropInput || null;

        var state = {
            objectUrl: '',
            natW: 0,
            natH: 0,
            vpW: 260,
            vpH: 200,
            zoom: 1,
            offX: 0,
            offY: 0,
            dragging: false,
            startX: 0,
            startY: 0,
            startOffX: 0,
            startOffY: 0
        };

        hostEl.innerHTML =
            '<div class="border rounded-4 p-3 bg-body-tertiary d-flex flex-column gap-2">' +
            '  <div class="d-flex flex-wrap justify-content-between align-items-center gap-2">' +
            '    <div class="small fw-semibold"><i class="bi bi-crop text-primary me-1"></i>Ausschnitt wählen <span class="badge bg-body text-body border ms-1" data-crop-ratio-badge>3:2</span></div>' +
            '    <div class="d-flex align-items-center gap-1">' +
            '      <button type="button" class="btn btn-sm btn-outline-secondary rounded-pill py-0 px-2" data-crop-reset title="Zentrieren"><i class="bi bi-arrows-fullscreen me-1"></i>Zentrieren</button>' +
            '      <button type="button" class="btn btn-sm btn-outline-secondary rounded-pill py-0 px-2" data-crop-change title="Anderes Bild wählen"><i class="bi bi-arrow-repeat me-1"></i>Bild ändern</button>' +
            '    </div>' +
            '  </div>' +
            '  <div class="d-flex justify-content-center align-items-center py-1">' +
            '    <div class="position-relative overflow-hidden bg-dark rounded-3 shadow-sm user-select-none" data-crop-viewport style="touch-action: none; cursor: grab;">' +
            '      <img alt="Vorschau" draggable="false" data-crop-img style="position: absolute; top: 0; left: 0; max-width: none; pointer-events: none; user-select: none;">' +
            '      <div data-crop-circle-mask class="d-none" style="position: absolute; inset: 0; pointer-events: none; border-radius: 50%; box-shadow: 0 0 0 9999px rgba(0,0,0,0.48), inset 0 0 0 2px rgba(255,255,255,0.85);"></div>' +
            '      <div data-crop-grid style="position: absolute; inset: 0; pointer-events: none; border: 1px solid rgba(255,255,255,0.35); background-image: linear-gradient(to right, transparent 33.3%, rgba(255,255,255,0.22) 33.3%, rgba(255,255,255,0.22) 33.6%, transparent 33.6%, transparent 66.6%, rgba(255,255,255,0.22) 66.6%, rgba(255,255,255,0.22) 66.9%, transparent 66.9%), linear-gradient(to bottom, transparent 33.3%, rgba(255,255,255,0.22) 33.3%, rgba(255,255,255,0.22) 33.6%, transparent 33.6%, transparent 66.6%, rgba(255,255,255,0.22) 66.6%, rgba(255,255,255,0.22) 66.9%, transparent 66.9%);"></div>' +
            '    </div>' +
            '  </div>' +
            '  <div class="d-flex align-items-center gap-2" data-crop-zoom-row>' +
            '    <i class="bi bi-zoom-out text-muted small"></i>' +
            '    <input type="range" class="form-range flex-grow-1" min="0.5" max="3" step="0.02" value="1" data-crop-zoom aria-label="Zoom">' +
            '    <i class="bi bi-zoom-in text-muted small"></i>' +
            '    <span class="small text-muted font-monospace" style="min-width: 38px; text-align: right;" data-crop-zoom-val>1.0×</span>' +
            '  </div>' +
            '  <div class="small text-muted text-center" data-crop-hint>Bild mit der Maus oder dem Finger verschieben, um den sichtbaren Ausschnitt festzulegen.</div>' +
            '</div>';

        var viewport = hostEl.querySelector('[data-crop-viewport]');
        var imgEl = hostEl.querySelector('[data-crop-img]');
        var circleMask = hostEl.querySelector('[data-crop-circle-mask]');
        var gridEl = hostEl.querySelector('[data-crop-grid]');
        var ratioBadge = hostEl.querySelector('[data-crop-ratio-badge]');
        var zoomRow = hostEl.querySelector('[data-crop-zoom-row]');
        var zoomSlider = hostEl.querySelector('[data-crop-zoom]');
        var zoomVal = hostEl.querySelector('[data-crop-zoom-val]');
        var hintEl = hostEl.querySelector('[data-crop-hint]');
        var resetBtn = hostEl.querySelector('[data-crop-reset]');
        var changeBtn = hostEl.querySelector('[data-crop-change]');

        function currentCat() { return (catSelect && catSelect.value) ? catSelect.value : 'cards'; }
        function currentOri() { return (oriSelect && oriSelect.value) ? oriSelect.value : 'landscape'; }
        function isKeepAspect() { return !!(keepAspectInput && keepAspectInput.checked); }

        function computeDispSize() {
            if (!state.natW || !state.natH) return { w: state.vpW, h: state.vpH };
            var baseScale = Math.max(state.vpW / state.natW, state.vpH / state.natH);
            return {
                w: state.natW * baseScale * state.zoom,
                h: state.natH * baseScale * state.zoom
            };
        }

        function clampOffsets() {
            var d = computeDispSize();
            if (d.w <= state.vpW) {
                state.offX = (state.vpW - d.w) / 2;
            } else {
                state.offX = Math.max(state.vpW - d.w, Math.min(0, state.offX));
            }
            if (d.h <= state.vpH) {
                state.offY = (state.vpH - d.h) / 2;
            } else {
                state.offY = Math.max(state.vpH - d.h, Math.min(0, state.offY));
            }
        }

        function syncCropInput() {
            if (!cropInput) return;
            if (!state.natW || !state.natH || isKeepAspect()) {
                cropInput.value = '';
                return;
            }
            var d = computeDispSize();
            if (d.w <= 0 || d.h <= 0) {
                cropInput.value = '';
                return;
            }
            var box = {
                x: -state.offX / d.w,
                y: -state.offY / d.h,
                w: Math.max(0.01, state.vpW / d.w),
                h: Math.max(0.01, state.vpH / d.h)
            };
            cropInput.value = JSON.stringify(box);
        }

        function renderTransform() {
            if (!state.natW || !state.natH) return;
            if (isKeepAspect()) {
                imgEl.style.position = 'static';
                imgEl.style.width = '100%';
                imgEl.style.height = '100%';
                imgEl.style.objectFit = 'contain';
                imgEl.style.transform = '';
                syncCropInput();
                return;
            }
            clampOffsets();
            var d = computeDispSize();
            imgEl.style.position = 'absolute';
            imgEl.style.objectFit = '';
            imgEl.style.width = d.w.toFixed(2) + 'px';
            imgEl.style.height = d.h.toFixed(2) + 'px';
            imgEl.style.transform = 'translate3d(' + state.offX.toFixed(2) + 'px, ' + state.offY.toFixed(2) + 'px, 0)';
            if (zoomVal) zoomVal.textContent = state.zoom.toFixed(1) + '×';
            syncCropInput();
        }

        function centerImage() {
            state.zoom = 1;
            if (zoomSlider) zoomSlider.value = '1';
            var d = computeDispSize();
            state.offX = (state.vpW - d.w) / 2;
            state.offY = (state.vpH - d.h) / 2;
            renderTransform();
        }

        function updateViewportLayout(recenter) {
            var cat = currentCat();
            var ori = currentOri();
            var keep = isKeepAspect();
            var maxW = Math.min(380, Math.max(220, (hostEl.clientWidth || 360) - 36));
            var maxH = 260;

            var ratio = keep && state.natW && state.natH
                ? (state.natW / state.natH)
                : getTargetRatio(cat, ori);

            var vpW = maxW;
            var vpH = Math.round(vpW / ratio);
            if (vpH > maxH) {
                vpH = maxH;
                vpW = Math.round(vpH * ratio);
            }
            state.vpW = Math.max(120, vpW);
            state.vpH = Math.max(90, vpH);

            viewport.style.width = state.vpW + 'px';
            viewport.style.height = state.vpH + 'px';
            viewport.style.cursor = keep ? 'default' : 'grab';

            var isAvatar = !keep && cat === 'profile' && ori === 'square';
            if (circleMask) circleMask.classList.toggle('d-none', !isAvatar);
            if (gridEl) gridEl.classList.toggle('d-none', keep || isAvatar);
            if (zoomRow) zoomRow.classList.toggle('d-none', keep);
            if (resetBtn) resetBtn.classList.toggle('d-none', keep);
            if (ratioBadge) {
                ratioBadge.textContent = keep
                    ? 'Original'
                    : (getRatioLabel(cat, ori) + (isAvatar ? ' · Rund' : ''));
            }
            if (hintEl) {
                hintEl.textContent = keep
                    ? 'Original-Seitenverhältnis aktiv — Bild wird vollständig ohne Beschnitt gespeichert.'
                    : 'Bild mit der Maus oder dem Finger verschieben, um den sichtbaren Ausschnitt festzulegen.';
            }

            if (recenter) centerImage();
            else renderTransform();
        }

        function isSvgFile(f) {
            return !!(f && ((f.type && f.type.toLowerCase().indexOf('svg') !== -1) || /\.svg$/i.test(f.name || '')));
        }
        function getCsrfToken() {
            var m = document.cookie.match(/(?:^|;\s*)csrftoken=([^;]+)/);
            if (m) return decodeURIComponent(m[1]);
            var inp = document.querySelector('input[name="csrfmiddlewaretoken"]');
            return inp ? inp.value : '';
        }
        function loadFile(file) {
            if (!file || isSvgFile(file)) {
                clear();
                return;
            }
            if (state.objectUrl) {
                try { URL.revokeObjectURL(state.objectUrl); } catch (e) {}
            }
            var retriedPreview = false;
            state.objectUrl = URL.createObjectURL(file);
            imgEl.onload = function () {
                state.natW = imgEl.naturalWidth || 0;
                state.natH = imgEl.naturalHeight || 0;
                hostEl.classList.remove('d-none');
                if (dropzoneEl) dropzoneEl.classList.add('d-none');
                updateViewportLayout(true);
            };
            imgEl.onerror = function () {
                if (retriedPreview) return;
                retriedPreview = true;
                var fd = new FormData();
                fd.append('file', file);
                fetch('/design-studio/api/media/preview/', {
                    method: 'POST',
                    headers: { 'X-CSRFToken': getCsrfToken() },
                    body: fd,
                    credentials: 'same-origin'
                }).then(function (r) {
                    if (!r.ok) throw new Error('preview');
                    return r.blob();
                }).then(function (blob) {
                    if (state.objectUrl) {
                        try { URL.revokeObjectURL(state.objectUrl); } catch (e) {}
                    }
                    state.objectUrl = URL.createObjectURL(blob);
                    imgEl.src = state.objectUrl;
                }).catch(function () {
                    // Keep dropzone visible if preview unavailable
                });
            };
            imgEl.src = state.objectUrl;
        }

        function clear() {
            if (state.objectUrl) {
                try { URL.revokeObjectURL(state.objectUrl); } catch (e) {}
                state.objectUrl = '';
            }
            state.natW = 0;
            state.natH = 0;
            imgEl.removeAttribute('src');
            hostEl.classList.add('d-none');
            if (dropzoneEl) dropzoneEl.classList.remove('d-none');
            if (cropInput) cropInput.value = '';
        }

        viewport.addEventListener('pointerdown', function (e) {
            if (isKeepAspect() || !state.natW) return;
            e.preventDefault();
            state.dragging = true;
            state.startX = e.clientX;
            state.startY = e.clientY;
            state.startOffX = state.offX;
            state.startOffY = state.offY;
            viewport.style.cursor = 'grabbing';
            if (viewport.setPointerCapture) {
                try { viewport.setPointerCapture(e.pointerId); } catch (err) {}
            }
        });
        viewport.addEventListener('pointermove', function (e) {
            if (!state.dragging) return;
            state.offX = state.startOffX + (e.clientX - state.startX);
            state.offY = state.startOffY + (e.clientY - state.startY);
            renderTransform();
        });
        function endDrag() {
            if (!state.dragging) return;
            state.dragging = false;
            viewport.style.cursor = isKeepAspect() ? 'default' : 'grab';
        }
        viewport.addEventListener('pointerup', endDrag);
        viewport.addEventListener('pointercancel', endDrag);

        viewport.addEventListener('wheel', function (e) {
            if (isKeepAspect() || !state.natW || !zoomSlider) return;
            e.preventDefault();
            var prev = state.zoom;
            var next = Math.max(0.5, Math.min(3, prev + (e.deltaY < 0 ? 0.12 : -0.12)));
            applyZoomCentered(next);
        }, { passive: false });

        function applyZoomCentered(nextZoom) {
            var oldD = computeDispSize();
            var cx = (state.vpW / 2 - state.offX) / (oldD.w || 1);
            var cy = (state.vpH / 2 - state.offY) / (oldD.h || 1);
            state.zoom = nextZoom;
            if (zoomSlider) zoomSlider.value = String(nextZoom);
            var newD = computeDispSize();
            state.offX = state.vpW / 2 - cx * newD.w;
            state.offY = state.vpH / 2 - cy * newD.h;
            renderTransform();
        }

        if (zoomSlider) {
            zoomSlider.addEventListener('input', function () {
                applyZoomCentered(parseFloat(zoomSlider.value) || 1);
            });
        }
        if (resetBtn) {
            resetBtn.addEventListener('click', centerImage);
        }
        if (changeBtn) {
            changeBtn.addEventListener('click', function () { fileInput.click(); });
        }

        fileInput.addEventListener('change', function () {
            if (fileInput.files && fileInput.files.length === 1) loadFile(fileInput.files[0]);
            else clear();
        });
        if (catSelect) catSelect.addEventListener('change', function () { if (state.natW) updateViewportLayout(true); });
        if (oriSelect) oriSelect.addEventListener('change', function () { if (state.natW) updateViewportLayout(true); });
        if (keepAspectInput) keepAspectInput.addEventListener('change', function () { if (state.natW) updateViewportLayout(true); });

        return {
            clear: clear,
            refresh: function () { if (state.natW) updateViewportLayout(true); },
            getState: function () { return { imgEl: imgEl, natW: state.natW, natH: state.natH, cat: currentCat(), ori: currentOri(), keepAspect: isKeepAspect() }; }
        };
    }

    function dataUrlToBlob(dataUrl) {
        var parts = dataUrl.split(',');
        var mime = (parts[0].match(/:(.*?);/) || [])[1] || 'image/webp';
        var bin = atob(parts[1]);
        var arr = new Uint8Array(bin.length);
        for (var i = 0; i < bin.length; i++) arr[i] = bin.charCodeAt(i);
        return new Blob([arr], { type: mime });
    }

    function buildCroppedFile(cropperInst, cropBoxStr, origFile) {
        if (!cropperInst || !origFile) return null;
        var st = cropperInst.getState();
        if (!st || !st.natW || !st.natH || st.keepAspect) return null;
        var box = null;
        try { box = cropBoxStr ? JSON.parse(cropBoxStr) : null; } catch (e) { box = null; }
        if (!box || !box.w || !box.h) return null;

        var rawW = box.w * st.natW;
        var rawH = box.h * st.natH;
        var isZoomedOut = box.x < -0.001 || box.y < -0.001 || (box.x + box.w) > 1.001 || (box.y + box.h) > 1.001;

        var maxDim = (st.cat === 'profile' && st.ori === 'square') ? 512 : 1600;
        var canvas = document.createElement('canvas');
        var ctx = null;
        if (isZoomedOut) {
            var zScale = Math.min(1, maxDim / Math.max(rawW, rawH));
            var cw = Math.max(1, Math.round(rawW * zScale));
            var ch = Math.max(1, Math.round(rawH * zScale));
            canvas.width = cw;
            canvas.height = ch;
            ctx = canvas.getContext('2d');
            if (!ctx) return null;
            // Soft blurred cover backdrop matching the photo colors when zoomed out
            ctx.fillStyle = '#1f1d1a';
            ctx.fillRect(0, 0, cw, ch);
            try {
                var covScale = Math.max(cw / st.natW, ch / st.natH);
                var bw = st.natW * covScale;
                var bh = st.natH * covScale;
                ctx.save();
                ctx.filter = 'blur(18px) brightness(0.75)';
                ctx.drawImage(st.imgEl, (cw - bw) / 2, (ch - bh) / 2, bw, bh);
                ctx.restore();
            } catch (e) { /* keep neutral dark fallback */ }
            var dx = (-box.x * st.natW) * zScale;
            var dy = (-box.y * st.natH) * zScale;
            ctx.drawImage(st.imgEl, 0, 0, st.natW, st.natH, dx, dy, st.natW * zScale, st.natH * zScale);
        } else {
            var sx = Math.max(0, Math.min(st.natW - 1, Math.round(box.x * st.natW)));
            var sy = Math.max(0, Math.min(st.natH - 1, Math.round(box.y * st.natH)));
            var sw = Math.max(1, Math.min(st.natW - sx, Math.round(rawW)));
            var sh = Math.max(1, Math.min(st.natH - sy, Math.round(rawH)));
            var scale = Math.min(1, maxDim / Math.max(sw, sh));
            var dw = Math.max(1, Math.round(sw * scale));
            var dh = Math.max(1, Math.round(sh * scale));
            canvas.width = dw;
            canvas.height = dh;
            ctx = canvas.getContext('2d');
            if (!ctx) return null;
            ctx.drawImage(st.imgEl, sx, sy, sw, sh, 0, 0, dw, dh);
        }

        var dataUrl = canvas.toDataURL('image/webp', 0.86);
        var ext = 'webp';
        if (dataUrl.indexOf('data:image/webp') !== 0) {
            dataUrl = canvas.toDataURL('image/png');
            ext = 'png';
        }
        var blob = dataUrlToBlob(dataUrl);
        var baseName = (origFile.name || 'bild').replace(/\.[^.]+$/, '');
        return new File([blob], baseName + '.' + ext, { type: blob.type, lastModified: Date.now() });
    }

    function attachInline(fileInput) {
        if (!fileInput || fileInput.dataset.dsCropAttached === '1') return null;
        fileInput.dataset.dsCropAttached = '1';

        var spec = (fileInput.dataset.dsCrop || 'cards:landscape').trim();
        var initKeep = (spec === 'keep');
        var parts = initKeep ? ['cards', 'landscape'] : spec.split(':');
        var initCat = parts[0] || 'cards';
        var initOri = parts[1] || 'landscape';

        var wrap = document.createElement('div');
        wrap.className = 'mt-2 d-none';
        var uid = 'dsc-' + Math.random().toString(36).slice(2, 7);
        wrap.innerHTML =
            '<div class="d-flex flex-wrap align-items-center gap-2 mb-2">' +
            '  <select class="form-select form-select-sm w-auto" data-dsc-fmt>' +
            '    <option value="profile:square">Profil / Avatar (1:1 rund)</option>' +
            '    <option value="cards:square">Quadrat (1:1)</option>' +
            '    <option value="cards:landscape">Karte / Quer (3:2)</option>' +
            '    <option value="hero:landscape">Breit / Hero (16:9)</option>' +
            '    <option value="cards:portrait">Hochformat (4:5)</option>' +
            '  </select>' +
            '  <div class="form-check form-switch mb-0">' +
            '    <input class="form-check-input" type="checkbox" id="' + uid + '-keep" data-dsc-keep>' +
            '    <label class="form-check-label small" for="' + uid + '-keep">Original behalten</label>' +
            '  </div>' +
            '</div>' +
            '<input type="hidden" data-dsc-box>' +
            '<div data-dsc-host class="d-none"></div>';
        fileInput.insertAdjacentElement('afterend', wrap);

        var fmtSel = wrap.querySelector('[data-dsc-fmt]');
        var keepChk = wrap.querySelector('[data-dsc-keep]');
        var boxInp = wrap.querySelector('[data-dsc-box]');
        var hostEl = wrap.querySelector('[data-dsc-host]');
        var catProxy = { value: initCat, addEventListener: function () {} };
        var oriProxy = { value: initOri, addEventListener: function () {} };

        var initFmtVal = initCat + ':' + initOri;
        if (Array.prototype.some.call(fmtSel.options, function (o) { return o.value === initFmtVal; })) {
            fmtSel.value = initFmtVal;
        } else {
            fmtSel.value = 'cards:landscape';
        }
        keepChk.checked = initKeep;

        var inst = attach({
            fileInput: fileInput,
            catSelect: catProxy,
            oriSelect: oriProxy,
            keepAspectInput: keepChk,
            hostEl: hostEl,
            cropInput: boxInp
        });

        fmtSel.addEventListener('change', function () {
            var p = (fmtSel.value || 'cards:landscape').split(':');
            catProxy.value = p[0] || 'cards';
            oriProxy.value = p[1] || 'landscape';
            if (inst) inst.refresh();
        });
        keepChk.addEventListener('change', function () {
            if (inst) inst.refresh();
        });

        fileInput.addEventListener('change', function () {
            if (fileInput.dataset.dsCropUpdating === '1') return;
            var f0 = fileInput.files && fileInput.files[0];
            var isSvg = !!(f0 && ((f0.type && f0.type.toLowerCase().indexOf('svg') !== -1) || /\.svg$/i.test(f0.name || '')));
            wrap.classList.toggle('d-none', !f0 || isSvg);
        });

        var form = fileInput.closest('form');
        if (form) {
            form.addEventListener('submit', function () {
                if (!fileInput.files || !fileInput.files[0] || !window.DataTransfer) return;
                var f0 = fileInput.files[0];
                if ((f0.type && f0.type.toLowerCase().indexOf('svg') !== -1) || /\.svg$/i.test(f0.name || '')) return;
                var cropped = buildCroppedFile(inst, boxInp.value, f0);
                if (!cropped) return;
                try {
                    var dt = new DataTransfer();
                    dt.items.add(cropped);
                    fileInput.dataset.dsCropUpdating = '1';
                    fileInput.files = dt.files;
                    setTimeout(function () { delete fileInput.dataset.dsCropUpdating; }, 0);
                } catch (err) {}
            });
        }
        return inst;
    }

    function autoAttachInputs(root) {
        var scope = root || document;
        var inputs = scope.querySelectorAll('input[type="file"][accept*="image"]');
        inputs.forEach(function (inp) {
            if (inp.multiple) return;
            if (inp.id === 'dsMpUpFile' || inp.id === 'dsLibFile') return;
            if (inp.dataset.noCrop === '1' || inp.dataset.dsCropAttached === '1') return;
            attachInline(inp);
        });
    }

    document.addEventListener('DOMContentLoaded', function () {
        autoAttachInputs(document);
    });

    window.DSMediaCropper = { attach: attach, attachInline: attachInline, autoAttachInputs: autoAttachInputs };
})();
