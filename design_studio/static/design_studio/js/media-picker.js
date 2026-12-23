/* Design Studio Central Media-Picker Modal Controller */
(function () {
    'use strict';

    function getCsrfToken() {
        var inp = document.querySelector('input[name="csrfmiddlewaretoken"]');
        if (inp && inp.value) return inp.value;
        var m = document.cookie.match(/(?:^|;\s*)csrftoken=([^;]+)/);
        return m ? decodeURIComponent(m[1]) : '';
    }

    function escapeHtml(str) {
        return String(str || '')
            .replace(/&/g, '&amp;')
            .replace(/</g, '&lt;')
            .replace(/>/g, '&gt;')
            .replace(/"/g, '&quot;');
    }

    function mapBlockTypeToCategory(val) {
        if (!val) return '';
        var v = String(val).toLowerCase();
        if (v === 'hero') return 'hero';
        if (v === 'photo_gallery') return 'gallery';
        if (v === 'people_grid') return 'profile';
        if (v === 'bg_image') return 'page_bg';
        return 'cards';
    }

    function mapAspectToOrientation(val) {
        var v = String(val || '').toLowerCase();
        if (v === 'portrait' || v === 'square' || v === 'landscape') return v;
        return 'landscape';
    }

    document.addEventListener('DOMContentLoaded', function () {
        var modalEl = document.getElementById('dsMediaPickerModal');
        if (!modalEl) return;
        if (modalEl.parentElement !== document.body) {
            document.body.appendChild(modalEl);
        }

        var listUrl = modalEl.dataset.listUrl || '/design-studio/api/media/';
        var uploadUrl = modalEl.dataset.uploadUrl || '/design-studio/api/media/upload/';

        var slotBadge = document.getElementById('dsMpSlotBadge');
        var filterScope = document.getElementById('dsMpFilterScope');
        var filterCat = document.getElementById('dsMpFilterCat');
        var filterOri = document.getElementById('dsMpFilterOri');
        var searchInp = document.getElementById('dsMpSearch');
        var relaxedCb = document.getElementById('dsMpRelaxed');
        var loadingEl = document.getElementById('dsMpLoading');
        var gridEl = document.getElementById('dsMpGrid');
        var emptyEl = document.getElementById('dsMpEmpty');
        var emptyUploadBtn = document.getElementById('dsMpEmptyUploadBtn');
        var emptyRelaxBtn = document.getElementById('dsMpEmptyRelaxBtn');

        var tabBrowseBtn = document.getElementById('dsMpTabBrowseBtn');
        var tabUploadBtn = document.getElementById('dsMpTabUploadBtn');
        var upForm = document.getElementById('dsMpUploadForm');
        var upCat = document.getElementById('dsMpUpCat');
        var upOri = document.getElementById('dsMpUpOri');
        var upFile = document.getElementById('dsMpUpFile');
        var upFileName = document.getElementById('dsMpUpFileName');
        var upAlt = document.getElementById('dsMpUpAlt');
        var upTags = document.getElementById('dsMpUpTags');
        var upAlert = document.getElementById('dsMpUpAlert');
        var upSubmit = document.getElementById('dsMpUpSubmit');
        var dropzone = document.getElementById('dsMpDropzone');

        var activeTrigger = null;
        var activeSlot = { category: 'cards', orientation: 'landscape', size: 'm' };
        var multiMode = false;
        var multiSelected = new Map();
        var multiFooter = document.getElementById('dsMpMultiFooter');
        var multiCountEl = document.getElementById('dsMpMultiCount');
        var multiConfirmBtn = document.getElementById('dsMpMultiConfirm');
        var searchTimer = null;

        function syncMultiFooter() {
            if (!multiFooter) return;
            multiFooter.classList.toggle('d-none', !multiMode);
            if (multiCountEl) multiCountEl.textContent = String(multiSelected.size);
            if (multiConfirmBtn) multiConfirmBtn.disabled = multiSelected.size === 0;
        }
        if (multiConfirmBtn) {
            multiConfirmBtn.addEventListener('click', function () {
                if (!multiMode || !multiSelected.size) return;
                var list = Array.from(multiSelected.values());
                modalEl.dispatchEvent(new CustomEvent('ds:media-selected-multiple', { detail: { assets: list, trigger: activeTrigger } }));
                multiSelected.clear();
                syncMultiFooter();
                if (typeof bootstrap !== 'undefined') bootstrap.Modal.getOrCreateInstance(modalEl).hide();
            });
        }

        function showUpAlert(msg, isErr) {
            if (!upAlert) return;
            if (!msg) { upAlert.classList.add('d-none'); return; }
            upAlert.className = 'alert py-2 px-3 small mb-0 ' + (isErr ? 'alert-danger' : 'alert-success');
            upAlert.textContent = msg;
        }

        function updateSlotBadge() {
            if (!slotBadge) return;
            var catText = filterCat && filterCat.selectedOptions[0] ? filterCat.selectedOptions[0].textContent : activeSlot.category;
            var oriText = activeSlot.orientation;
            var szText = activeSlot.category === 'cards' && activeSlot.size ? (' · ' + activeSlot.size.toUpperCase()) : '';
            slotBadge.textContent = catText + ' · ' + oriText + szText;
        }

        function applySelection(asset) {
            if (!activeTrigger || !asset) return;
            var scopeBox = activeTrigger.closest('.ds-media-picker-field') || activeTrigger.closest('form');
            var findEl = function (sel) {
                if (!sel) return null;
                return (scopeBox && scopeBox.querySelector(sel)) || document.querySelector(sel);
            };
            var idSel = activeTrigger.dataset.targetId;
            var urlSel = activeTrigger.dataset.targetUrl;
            var prevSel = activeTrigger.dataset.targetPreview;
            var wrapSel = activeTrigger.dataset.targetPreviewWrap;
            var lblSel = activeTrigger.dataset.targetLabel;
            var metaSel = activeTrigger.dataset.targetMeta;
            var clrSel = activeTrigger.dataset.targetClear;

            if (idSel) {
                var idEl = findEl(idSel);
                if (idEl) {
                    idEl.value = asset.id;
                    idEl.dispatchEvent(new Event('change', { bubbles: true }));
                }
            }
            if (urlSel) {
                var urlEl = findEl(urlSel);
                if (urlEl) {
                    urlEl.value = asset.url;
                    urlEl.dispatchEvent(new Event('change', { bubbles: true }));
                }
            }
            if (prevSel) {
                var prevEl = findEl(prevSel);
                if (prevEl) prevEl.src = asset.thumb_url || asset.url;
            }
            if (wrapSel) {
                var wrapEl = findEl(wrapSel);
                if (wrapEl) wrapEl.classList.remove('d-none');
            }
            if (lblSel) {
                var lblEl = findEl(lblSel);
                if (lblEl) lblEl.textContent = asset.title || asset.original_filename || 'Bild';
            }
            if (metaSel) {
                var metaEl = findEl(metaSel);
                if (metaEl) metaEl.textContent = asset.width + '×' + asset.height + ' · ' + asset.file_size_display;
            }
            if (clrSel) {
                var clrEl = findEl(clrSel);
                if (clrEl) clrEl.classList.remove('d-none');
            }

            modalEl.dispatchEvent(new CustomEvent('ds:media-selected', { detail: { asset: asset, trigger: activeTrigger } }));
            if (typeof bootstrap !== 'undefined') {
                bootstrap.Modal.getOrCreateInstance(modalEl).hide();
            }
        }

        function renderAssets(items) {
            gridEl.innerHTML = '';
            if (!items || !items.length) {
                emptyEl.classList.remove('d-none');
                return;
            }
            emptyEl.classList.add('d-none');
            items.forEach(function (a) {
                var col = document.createElement('div');
                col.className = 'col-6 col-sm-4 col-md-3';
                var exactMatch = (!activeSlot.category || a.category === activeSlot.category) && (!activeSlot.orientation || a.orientation === activeSlot.orientation);
                var isSel = multiMode && multiSelected.has(String(a.id));
                col.innerHTML =
                    '<button type="button" class="card h-100 w-100 text-start p-0 overflow-hidden rounded-3 shadow-sm bg-body ds-mp-pick-card ' + (isSel ? 'border-2 border-primary' : 'border') + '">' +
                        '<div class="bg-body-tertiary position-relative w-100" style="height: 120px;">' +
                            '<img src="' + escapeHtml(a.thumb_url || a.url) + '" alt="' + escapeHtml(a.alt_text) + '" loading="lazy" class="w-100 h-100 object-fit-cover">' +
                            '<span class="badge text-bg-primary position-absolute top-0 start-0 m-1 ds-mp-sel-badge ' + (isSel ? '' : 'd-none') + '"><i class="bi bi-check-lg"></i></span>' +
                            (exactMatch ? '<span class="badge text-bg-success position-absolute top-0 end-0 m-1" style="font-size:0.65rem;">Passend</span>' : '') +
                        '</div>' +
                        '<div class="p-2 w-100">' +
                            '<div class="fw-semibold small text-truncate">' + escapeHtml(a.title || a.original_filename) + '</div>' +
                            '<div class="text-muted text-truncate" style="font-size:0.7rem;">' + escapeHtml(a.category_label) + ' · ' + a.width + '×' + a.height + ' · ' + escapeHtml(a.file_size_display) + '</div>' +
                        '</div>' +
                    '</button>';
                var pickBtn = col.querySelector('button');
                pickBtn.addEventListener('click', function () {
                    if (multiMode) {
                        var aid = String(a.id);
                        if (multiSelected.has(aid)) {
                            multiSelected.delete(aid);
                            pickBtn.classList.remove('border-2', 'border-primary');
                            pickBtn.classList.add('border');
                            pickBtn.querySelector('.ds-mp-sel-badge').classList.add('d-none');
                        } else {
                            multiSelected.set(aid, a);
                            pickBtn.classList.remove('border');
                            pickBtn.classList.add('border-2', 'border-primary');
                            pickBtn.querySelector('.ds-mp-sel-badge').classList.remove('d-none');
                        }
                        syncMultiFooter();
                    } else {
                        applySelection(a);
                    }
                });
                gridEl.appendChild(col);
            });
        }

        function loadMedia() {
            loadingEl.classList.remove('d-none');
            emptyEl.classList.add('d-none');
            var params = new URLSearchParams();
            if (filterScope && filterScope.value) params.set('scope', filterScope.value);
            if (filterCat.value) params.set('category', filterCat.value);
            if (filterOri.value) params.set('orientation', filterOri.value);
            if (searchInp.value.trim()) params.set('q', searchInp.value.trim());
            if (relaxedCb.checked) params.set('relaxed', '1');

            fetch(listUrl + '?' + params.toString(), { credentials: 'same-origin' })
                .then(function (r) { return r.json(); })
                .then(function (d) {
                    loadingEl.classList.add('d-none');
                    renderAssets(d && d.items ? d.items : []);
                })
                .catch(function () {
                    loadingEl.classList.add('d-none');
                    renderAssets([]);
                });
        }

        document.addEventListener('click', function (e) {
            var clearBtn = e.target.closest('[data-ds-mp-clear]');
            if (clearBtn) {
                var cBox = clearBtn.closest('.ds-media-picker-field') || clearBtn.closest('form');
                var idEl = (cBox && cBox.querySelector(clearBtn.dataset.dsMpClear)) || document.querySelector(clearBtn.dataset.dsMpClear);
                if (idEl) {
                    idEl.value = '';
                    idEl.dispatchEvent(new Event('change', { bubbles: true }));
                }
                if (clearBtn.dataset.targetPreviewWrap) {
                    var wrap = (cBox && cBox.querySelector(clearBtn.dataset.targetPreviewWrap)) || document.querySelector(clearBtn.dataset.targetPreviewWrap);
                    if (wrap) wrap.classList.add('d-none');
                }
                clearBtn.classList.add('d-none');
                return;
            }

            var btn = e.target.closest('[data-ds-media-picker="1"]');
            if (!btn) return;
            activeTrigger = btn;
            multiMode = btn.dataset.multiple === '1';
            multiSelected.clear();
            syncMultiFooter();

            var cat = btn.dataset.category || 'cards';
            if (btn.dataset.categorySelect) {
                var cSel = document.querySelector(btn.dataset.categorySelect);
                if (cSel && cSel.value) cat = mapBlockTypeToCategory(cSel.value) || cat;
            }
            var ori = btn.dataset.orientation || 'landscape';
            if (btn.dataset.orientationSelect) {
                var oSel = document.querySelector(btn.dataset.orientationSelect);
                if (oSel && oSel.value) ori = mapAspectToOrientation(oSel.value);
            }
            if (ori !== 'landscape' && ori !== 'portrait' && ori !== 'square') {
                ori = 'landscape';
            }
            activeSlot = { category: cat, orientation: ori, size: btn.dataset.size || 'm' };

            filterCat.value = cat;
            filterOri.value = ori;
            searchInp.value = '';
            relaxedCb.checked = false;

            upCat.value = cat;
            upOri.value = ori;
            upFile.value = '';
            upFileName.classList.add('d-none');
            upAlt.value = '';
            upTags.value = '';
            showUpAlert('', false);
            if (mpCropper) mpCropper.clear();
            updateSlotBadge();

            if (typeof bootstrap !== 'undefined') {
                if (modalEl.parentNode !== document.body) {
                    document.body.appendChild(modalEl);
                }
                bootstrap.Tab.getOrCreateInstance(tabBrowseBtn).show();
                var parentModals = Array.from(document.querySelectorAll('.modal.show:not(#dsMediaPickerModal)'));
                var hasParentModal = parentModals.length > 0;
                modalEl._dsPausedFocusTraps = [];
                parentModals.forEach(function (pm) {
                    var pInst = bootstrap.Modal.getInstance(pm);
                    if (pInst && pInst._focustrap && typeof pInst._focustrap.deactivate === 'function') {
                        pInst._focustrap.deactivate();
                        modalEl._dsPausedFocusTraps.push(pInst._focustrap);
                    }
                });
                modalEl.style.setProperty('z-index', '2060', 'important');
                var mpInst = bootstrap.Modal.getOrCreateInstance(modalEl, { focus: true });
                mpInst.show();
                if (hasParentModal) {
                    var elevateBackdrop = function () {
                        var bds = document.querySelectorAll('.modal-backdrop');
                        if (bds.length) {
                            var topBd = bds[bds.length - 1];
                            topBd.classList.add('ds-mp-backdrop');
                            topBd.style.setProperty('z-index', '2055', 'important');
                        }
                    };
                    setTimeout(elevateBackdrop, 10);
                    setTimeout(elevateBackdrop, 80);
                }
            }
            loadMedia();
        });

        modalEl.addEventListener('hidden.bs.modal', function () {
            if (Array.isArray(modalEl._dsPausedFocusTraps)) {
                modalEl._dsPausedFocusTraps.forEach(function (ft) {
                    if (ft && typeof ft.activate === 'function') {
                        try { ft.activate(); } catch (err) {}
                    }
                });
                modalEl._dsPausedFocusTraps = [];
            }
            if (document.querySelector('.modal.show')) {
                document.body.classList.add('modal-open');
            }
        });

        if (filterScope) filterScope.addEventListener('change', loadMedia);
        filterCat.addEventListener('change', loadMedia);
        filterOri.addEventListener('change', loadMedia);
        relaxedCb.addEventListener('change', loadMedia);
        searchInp.addEventListener('input', function () {
            clearTimeout(searchTimer);
            searchTimer = setTimeout(loadMedia, 220);
        });

        if (emptyUploadBtn) {
            emptyUploadBtn.addEventListener('click', function () {
                if (typeof bootstrap !== 'undefined') bootstrap.Tab.getOrCreateInstance(tabUploadBtn).show();
            });
        }
        if (emptyRelaxBtn) {
            emptyRelaxBtn.addEventListener('click', function () {
                relaxedCb.checked = true;
                loadMedia();
            });
        }

        if (dropzone && upFile) {
            dropzone.addEventListener('click', function () { upFile.click(); });
            dropzone.addEventListener('dragover', function (e) { e.preventDefault(); dropzone.classList.add('border-primary'); });
            dropzone.addEventListener('dragleave', function () { dropzone.classList.remove('border-primary'); });
            dropzone.addEventListener('drop', function (e) {
                e.preventDefault();
                dropzone.classList.remove('border-primary');
                if (e.dataTransfer && e.dataTransfer.files && e.dataTransfer.files.length) {
                    upFile.files = e.dataTransfer.files;
                    upFile.dispatchEvent(new Event('change'));
                }
            });
            upFile.addEventListener('change', function () {
                if (upFile.files && upFile.files[0]) {
                    upFileName.textContent = upFile.files[0].name;
                    upFileName.classList.remove('d-none');
                }
            });
        }

        var mpCropper = null;
        if (window.DSMediaCropper && upFile && document.getElementById('dsMpCropHost')) {
            mpCropper = window.DSMediaCropper.attach({
                fileInput: upFile,
                catSelect: upCat,
                oriSelect: upOri,
                keepAspectInput: document.getElementById('dsMpUpKeepAspect'),
                dropzoneEl: dropzone,
                hostEl: document.getElementById('dsMpCropHost'),
                cropInput: document.getElementById('dsMpCropBox')
            });
        }

        if (upForm) {
            upForm.addEventListener('submit', function (e) {
                e.preventDefault();
                if (!upFile.files || !upFile.files.length) {
                    showUpAlert('Bitte zuerst eine Bilddatei auswählen.', true);
                    return;
                }
                showUpAlert('', false);
                upSubmit.disabled = true;
                var fd = new FormData(upForm);
                fetch(uploadUrl, {
                    method: 'POST',
                    headers: { 'X-CSRFToken': getCsrfToken() },
                    credentials: 'same-origin',
                    body: fd
                }).then(function (r) { return r.json().then(function (d) { return { ok: r.ok, data: d }; }); })
                  .then(function (res) {
                      upSubmit.disabled = false;
                      if (!res.ok || !res.data.ok) {
                          showUpAlert((res.data && res.data.error) || 'Upload fehlgeschlagen.', true);
                          return;
                      }
                      applySelection(res.data.asset);
                  }).catch(function () {
                      upSubmit.disabled = false;
                      showUpAlert('Netzwerkfehler beim Upload.', true);
                  });
            });
        }
    });
})();
