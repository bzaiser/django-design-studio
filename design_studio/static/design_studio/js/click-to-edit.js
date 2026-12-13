/* Design Studio WYSIWYG Click-to-Edit Controller */
(function () {
    'use strict';

    var SIZE_TO_TIER = {
        xs: { tier: 'sm', width: 400 },
        s: { tier: 'sm', width: 400 },
        m: { tier: 'md', width: 800 },
        l: { tier: 'md', width: 800 },
        xl: { tier: 'lg', width: 1200 }
    };

    function getCsrfToken(root) {
        var inp = (root && root.querySelector('input[name="csrfmiddlewaretoken"]')) ||
            document.querySelector('input[name="csrfmiddlewaretoken"]');
        if (inp && inp.value) return inp.value;
        var m = document.cookie.match(/(?:^|;\s*)csrftoken=([^;]+)/);
        return m ? decodeURIComponent(m[1]) : '';
    }

    function autoResizeTextarea(el) {
        if (!el || el.tagName !== 'TEXTAREA') return;
        el.style.height = 'auto';
        el.style.height = Math.max(el.scrollHeight, 24) + 'px';
    }

    function showToast(message, variant) {
        var stack = document.getElementById('dsCteToastStack');
        if (!stack) {
            stack = document.createElement('div');
            stack.id = 'dsCteToastStack';
            stack.className = 'ds-cte-toast-stack';
            document.body.appendChild(stack);
        }
        var cls = variant === 'danger' ? 'text-bg-danger' : (variant === 'warning' ? 'text-bg-warning' : 'text-bg-success');
        var icon = variant === 'danger' ? 'bi-exclamation-triangle-fill' : (variant === 'warning' ? 'bi-info-circle-fill' : 'bi-check-circle-fill');
        var toastEl = document.createElement('div');
        toastEl.className = 'toast align-items-center border-0 shadow-lg rounded-3 ' + cls;
        toastEl.setAttribute('role', 'status');
        toastEl.setAttribute('aria-live', 'polite');
        toastEl.innerHTML =
            '<div class="d-flex align-items-center">' +
                '<div class="toast-body small fw-semibold d-flex align-items-center gap-2">' +
                    '<i class="bi ' + icon + '"></i><span></span>' +
                '</div>' +
                '<button type="button" class="btn-close btn-close-white me-2 m-auto" data-bs-dismiss="toast" aria-label="Schließen"></button>' +
            '</div>';
        toastEl.querySelector('span').textContent = message;
        stack.appendChild(toastEl);
        if (typeof bootstrap !== 'undefined' && bootstrap.Toast) {
            var t = bootstrap.Toast.getOrCreateInstance(toastEl, { delay: 3200 });
            toastEl.addEventListener('hidden.bs.toast', function () { toastEl.remove(); });
            t.show();
        } else {
            toastEl.classList.add('show');
            setTimeout(function () { toastEl.remove(); }, 3200);
        }
    }

    function resolveAssetUrlForTier(asset, tier) {
        if (!asset) return '';
        var variants = asset.variants || {};
        var order = tier === 'sm' ? ['sm', 'md', 'lg'] : (tier === 'md' ? ['md', 'lg', 'sm'] : ['lg', 'md', 'sm']);
        for (var i = 0; i < order.length; i++) {
            var v = variants[order[i]];
            if (v && v.url) return v.url;
        }
        return asset.url || asset.thumb_url || '';
    }

    function initEditor(shell) {
        if (!shell || shell.dataset.dsCteBound === '1') return null;
        shell.dataset.dsCteBound = '1';

        var form = shell.querySelector('form[data-cte-form="1"]') || shell.closest('form');
        var viewport = shell.querySelector('[data-cte-viewport]');
        var cardFrame = shell.querySelector('[data-cte-card-frame]');
        var saveBtn = shell.querySelector('[data-cte-save]');
        var previewBtn = shell.querySelector('[data-cte-toggle-preview]');
        var inspectorBtn = shell.querySelector('[data-cte-toggle-inspector]');
        var statusBtn = shell.querySelector('[data-cte-status-toggle]');
        var tierBadge = shell.querySelector('[data-cte-tier-badge]');

        var state = {
            dirty: false,
            saving: false,
            preview: false,
            device: (viewport && viewport.dataset.device) || 'desktop',
            cardSize: (cardFrame && cardFrame.dataset.cardSize) || 'm',
            orientation: 'landscape',
            asset: null,
            fields: {}
        };

        // Load initial asset JSON if provided
        var assetScript = shell.querySelector('script[data-cte-initial-asset]');
        if (assetScript) {
            try { state.asset = JSON.parse(assetScript.textContent || 'null'); } catch (e) {}
        }

        function setDirty(flag) {
            state.dirty = !!flag;
            var dot = shell.querySelector('[data-cte-dirty-dot]');
            if (dot) dot.classList.toggle('d-none', !state.dirty);
            if (saveBtn) {
                saveBtn.classList.toggle('btn-warning', state.dirty);
                saveBtn.classList.toggle('btn-primary', !state.dirty);
            }
        }

        // Sync counters & auto-resize
        function updateCounter(inputEl) {
            var fieldWrap = inputEl.closest('.ds-cte-field');
            if (!fieldWrap) return;
            var counter = fieldWrap.querySelector('.ds-cte-counter');
            if (!counter) return;
            var max = parseInt(inputEl.dataset.cteMax || counter.dataset.max || '0', 10);
            var len = (inputEl.value || '').length;
            if (max > 0) {
                counter.textContent = len + ' / ' + max + ' Zeichen';
                counter.classList.toggle('ds-cte-counter-over', len > max);
                counter.classList.toggle('ds-cte-counter-warn', len > Math.floor(max * 0.85) && len <= max);
            } else {
                counter.textContent = len + ' Zeichen';
            }
        }

        shell.querySelectorAll('.ds-cte-input').forEach(function (inp) {
            autoResizeTextarea(inp);
            updateCounter(inp);
            if (inp.name) state.fields[inp.name] = inp.value;
            inp.addEventListener('input', function () {
                autoResizeTextarea(inp);
                updateCounter(inp);
                if (inp.name) state.fields[inp.name] = inp.value;
                setDirty(true);
                syncMirrors(inp.dataset.cteBind, inp.value);
            });
        });

        // Rich contenteditable fields
        shell.querySelectorAll('.ds-cte-rich-editable').forEach(function (ed) {
            var targetSel = ed.dataset.cteRichTarget;
            var hiddenTa = targetSel ? shell.querySelector(targetSel) : null;
            if (hiddenTa && hiddenTa.value && !ed.innerHTML.trim()) {
                ed.innerHTML = hiddenTa.value;
            }
            ed.addEventListener('input', function () {
                if (hiddenTa) hiddenTa.value = ed.innerHTML;
                setDirty(true);
            });
        });

        // Mini rich toolbar buttons
        shell.querySelectorAll('[data-cte-rich-cmd]').forEach(function (btn) {
            btn.addEventListener('click', function () {
                var cmd = btn.dataset.cteRichCmd;
                var wrap = btn.closest('[data-cte-rich-wrap]');
                var ed = wrap ? wrap.querySelector('.ds-cte-rich-editable') : null;
                if (!ed) return;
                ed.focus();
                if (cmd === 'createLink') {
                    var url = window.prompt('Link-URL eingeben (https://...):', 'https://');
                    if (url) document.execCommand('createLink', false, url);
                } else {
                    document.execCommand(cmd, false, null);
                }
                var targetSel = ed.dataset.cteRichTarget;
                var hiddenTa = targetSel ? shell.querySelector(targetSel) : null;
                if (hiddenTa) hiddenTa.value = ed.innerHTML;
                setDirty(true);
            });
        });

        // Two-way mirror bindings (e.g. inspector <-> canvas)
        function readBindValue(el) {
            if (!el) return '';
            if (el.type === 'checkbox') return el.checked;
            if (el.tagName === 'SELECT') {
                if (!el.value) return '';
                var opt = el.options[el.selectedIndex];
                if (opt && opt.dataset.cteLabel !== undefined) return opt.dataset.cteLabel;
                if (el.dataset.cteBindText === '1' && opt) return opt.textContent.trim();
            }
            return el.value;
        }

        function syncMirrors(bindKey, val) {
            if (!bindKey) return;
            shell.querySelectorAll('[data-cte-mirror="' + bindKey + '"]').forEach(function (el) {
                if (el.tagName === 'INPUT' || el.tagName === 'TEXTAREA' || el.tagName === 'SELECT') {
                    if (el.value !== val) el.value = val;
                } else {
                    el.textContent = val || el.dataset.ctePlaceholder || '';
                    if (el.dataset.cteHideEmpty === '1') {
                        el.classList.toggle('d-none', !val);
                    }
                }
            });
            shell.querySelectorAll('[data-cte-mirror-prefix="' + bindKey + '"]').forEach(function (el) {
                el.classList.toggle('d-none', !val);
            });
        }

        // Track inspector changes
        var inspector = shell.querySelector('[data-cte-inspector]');
        if (inspector) {
            function handleInspectorEvent(e) {
                var t = e.target;
                if (t && t.name) state.fields[t.name] = t.type === 'checkbox' ? t.checked : t.value;
                setDirty(true);
                if (t && t.dataset.cteBind) {
                    syncMirrors(t.dataset.cteBind, readBindValue(t));
                }
            }
            inspector.addEventListener('input', handleInspectorEvent);
            inspector.addEventListener('change', handleInspectorEvent);
        }

        // Card size switcher (XS / S / M / L / XL) + WebP tier hint
        function applyCardSize(sz) {
            var key = (sz || 'm').toLowerCase();
            var info = SIZE_TO_TIER[key] || SIZE_TO_TIER.m;
            state.cardSize = key;
            if (cardFrame) cardFrame.dataset.cardSize = key;
            shell.querySelectorAll('[data-cte-size]').forEach(function (b) {
                var active = b.dataset.cteSize === key;
                b.classList.toggle('btn-primary', active);
                b.classList.toggle('btn-outline-secondary', !active);
            });
            if (tierBadge) {
                tierBadge.textContent = 'WebP ' + info.tier + ' (' + info.width + ' px)';
            }
            // Update image slot picker size & preview image variant
            shell.querySelectorAll('[data-cte-img-slot]').forEach(function (slot) {
                var trigger = slot.querySelector('[data-ds-media-picker="1"]');
                if (trigger) trigger.dataset.size = key;
                if (state.asset && slot.dataset.cteImgSlot === 'primary') {
                    var img = slot.querySelector('.ds-cte-img-el');
                    var url = resolveAssetUrlForTier(state.asset, info.tier);
                    if (img && url) img.src = url;
                }
            });
            // Re-fit textareas after width change
            setTimeout(function () {
                shell.querySelectorAll('textarea.ds-cte-input').forEach(autoResizeTextarea);
            }, 240);
        }
        shell.querySelectorAll('[data-cte-size]').forEach(function (btn) {
            btn.addEventListener('click', function () { applyCardSize(btn.dataset.cteSize); });
        });
        if (cardFrame) applyCardSize(state.cardSize);

        // Device switcher (Desktop / Tablet / Mobil)
        function applyDevice(dev) {
            state.device = dev || 'desktop';
            if (viewport) viewport.dataset.device = state.device;
            shell.querySelectorAll('[data-cte-device]').forEach(function (b) {
                var active = b.dataset.cteDevice === state.device;
                b.classList.toggle('btn-primary', active);
                b.classList.toggle('btn-outline-secondary', !active);
            });
            setTimeout(function () {
                shell.querySelectorAll('textarea.ds-cte-input').forEach(autoResizeTextarea);
            }, 260);
        }
        shell.querySelectorAll('[data-cte-device]').forEach(function (btn) {
            btn.addEventListener('click', function () { applyDevice(btn.dataset.cteDevice); });
        });

        // Preview mode toggle
        if (previewBtn) {
            previewBtn.addEventListener('click', function () {
                state.preview = !state.preview;
                shell.classList.toggle('ds-cte-preview-mode', state.preview);
                previewBtn.classList.toggle('btn-primary', state.preview);
                previewBtn.classList.toggle('btn-outline-secondary', !state.preview);
                previewBtn.innerHTML = state.preview
                    ? '<i class="bi bi-pencil-square me-1"></i><span class="d-none d-sm-inline">Bearbeiten</span>'
                    : '<i class="bi bi-eye me-1"></i><span class="d-none d-sm-inline">Vorschau</span>';
                if (state.preview) {
                    shell.classList.add('ds-cte-inspector-collapsed');
                    if (inspectorBtn) {
                        inspectorBtn.classList.remove('btn-primary');
                        inspectorBtn.classList.add('btn-outline-secondary');
                    }
                } else {
                    shell.classList.remove('ds-cte-inspector-collapsed');
                    if (inspectorBtn) {
                        inspectorBtn.classList.add('btn-primary');
                        inspectorBtn.classList.remove('btn-outline-secondary');
                    }
                }
            });
        }

        // Inspector toggle
        if (inspectorBtn) {
            inspectorBtn.addEventListener('click', function () {
                var collapsed = shell.classList.toggle('ds-cte-inspector-collapsed');
                inspectorBtn.classList.toggle('btn-primary', !collapsed);
                inspectorBtn.classList.toggle('btn-outline-secondary', collapsed);
            });
        }

        // Status toggle pill (Draft <-> Published)
        if (statusBtn) {
            statusBtn.addEventListener('click', function () {
                var targetSel = statusBtn.dataset.cteStatusTarget;
                var target = targetSel ? shell.querySelector(targetSel) : null;
                var pubVal = statusBtn.dataset.pubVal || 'public';
                var draftVal = statusBtn.dataset.draftVal || 'draft';
                var isPub = statusBtn.dataset.isPublished === '1';
                var nextPub = !isPub;
                statusBtn.dataset.isPublished = nextPub ? '1' : '0';
                if (target) {
                    if (target.type === 'checkbox') {
                        target.checked = nextPub;
                    } else {
                        target.value = nextPub ? pubVal : draftVal;
                    }
                    target.dispatchEvent(new Event('change', { bubbles: true }));
                }
                renderStatusPill(statusBtn, nextPub);
                setDirty(true);
            });
            // Keep pill in sync if changed from inspector
            var stTargetSel = statusBtn.dataset.cteStatusTarget;
            var stTarget = stTargetSel ? shell.querySelector(stTargetSel) : null;
            if (stTarget) {
                stTarget.addEventListener('change', function () {
                    var pubVal = statusBtn.dataset.pubVal || 'public';
                    var nextPub = stTarget.type === 'checkbox' ? stTarget.checked : (stTarget.value === pubVal);
                    statusBtn.dataset.isPublished = nextPub ? '1' : '0';
                    renderStatusPill(statusBtn, nextPub);
                });
            }
        }

        function renderStatusPill(btn, isPub) {
            var pubLabel = btn.dataset.pubLabel || 'Veröffentlicht';
            var draftLabel = btn.dataset.draftLabel || 'Entwurf';
            btn.classList.toggle('btn-success', isPub);
            btn.classList.toggle('btn-outline-warning', !isPub);
            btn.innerHTML = isPub
                ? '<i class="bi bi-globe2 me-1"></i><span>' + pubLabel + '</span>'
                : '<i class="bi bi-pencil-square me-1"></i><span>' + draftLabel + '</span>';
        }

        // Image Slots: aspect-ratio switcher, click-to-pick, remove
        shell.querySelectorAll('[data-cte-img-slot]').forEach(function (slot) {
            var trigger = slot.querySelector('[data-ds-media-picker="1"]');
            var imgEl = slot.querySelector('.ds-cte-img-el');
            var emptyHint = slot.querySelector('.ds-cte-img-empty-hint');
            var removeBtn = slot.querySelector('.ds-cte-img-remove');
            var hiddenId = slot.dataset.targetId ? shell.querySelector(slot.dataset.targetId) : null;
            var removeFlag = slot.dataset.removeFlag ? shell.querySelector(slot.dataset.removeFlag) : null;
            var altInput = slot.dataset.altTarget ? shell.querySelector(slot.dataset.altTarget) : null;

            slot.querySelectorAll('[data-cte-aspect]').forEach(function (ab) {
                ab.addEventListener('click', function (e) {
                    e.stopPropagation();
                    var ori = ab.dataset.cteAspect;
                    slot.dataset.orientation = ori;
                    state.orientation = ori;
                    if (trigger) trigger.dataset.orientation = ori;
                    slot.querySelectorAll('[data-cte-aspect]').forEach(function (x) {
                        x.classList.toggle('active', x === ab);
                    });
                    if (slot.dataset.aspectInput) {
                        var ai = shell.querySelector(slot.dataset.aspectInput);
                        if (ai) {
                            ai.value = ori;
                            ai.dispatchEvent(new Event('change', { bubbles: true }));
                        }
                    }
                    setDirty(true);
                });
            });

            slot.addEventListener('click', function (e) {
                if (state.preview) return;
                if (e.target.closest('.ds-cte-aspect-bar') || e.target.closest('.ds-cte-img-remove')) return;
                if (trigger) trigger.click();
            });

            if (removeBtn) {
                removeBtn.addEventListener('click', function (e) {
                    e.stopPropagation();
                    if (hiddenId) hiddenId.value = '';
                    if (removeFlag) removeFlag.value = '1';
                    if (imgEl) {
                        imgEl.src = '';
                        imgEl.classList.add('d-none');
                    }
                    if (emptyHint) emptyHint.classList.remove('d-none');
                    slot.classList.add('ds-cte-img-empty');
                    removeBtn.classList.add('d-none');
                    if (slot.dataset.cteImgSlot === 'primary') state.asset = null;
                    setDirty(true);
                });
            }

            // Listen to Media-Picker selection
            var modalEl = document.getElementById('dsMediaPickerModal');
            if (modalEl && trigger) {
                modalEl.addEventListener('ds:media-selected', function (ev) {
                    if (!ev.detail || ev.detail.trigger !== trigger) return;
                    var asset = ev.detail.asset;
                    if (!asset) return;
                    if (slot.dataset.cteImgSlot === 'primary') state.asset = asset;
                    if (hiddenId) hiddenId.value = asset.id;
                    if (removeFlag) removeFlag.value = '0';
                    var tierInfo = SIZE_TO_TIER[state.cardSize] || SIZE_TO_TIER.m;
                    var bestUrl = resolveAssetUrlForTier(asset, tierInfo.tier);
                    if (imgEl) {
                        imgEl.src = bestUrl;
                        imgEl.alt = asset.alt_text || asset.title || '';
                        imgEl.classList.remove('d-none');
                    }
                    if (emptyHint) emptyHint.classList.add('d-none');
                    slot.classList.remove('ds-cte-img-empty');
                    if (removeBtn) removeBtn.classList.remove('d-none');
                    if (asset.orientation) {
                        slot.dataset.orientation = asset.orientation;
                        trigger.dataset.orientation = asset.orientation;
                        slot.querySelectorAll('[data-cte-aspect]').forEach(function (x) {
                            x.classList.toggle('active', x.dataset.cteAspect === asset.orientation);
                        });
                    }
                    if (altInput && asset.alt_text) {
                        altInput.value = asset.alt_text;
                    }
                    setDirty(true);
                });
            }
        });

        // Save via AJAX (fetch) to existing backend endpoint
        function performSave() {
            if (!form || state.saving) return;
            // Sync rich editors before submit
            shell.querySelectorAll('.ds-cte-rich-editable').forEach(function (ed) {
                var targetSel = ed.dataset.cteRichTarget;
                var hiddenTa = targetSel ? shell.querySelector(targetSel) : null;
                if (hiddenTa) hiddenTa.value = ed.innerHTML;
            });

            if (form.reportValidity && !form.reportValidity()) return;

            state.saving = true;
            var origHtml = saveBtn ? saveBtn.innerHTML : '';
            if (saveBtn) {
                saveBtn.disabled = true;
                saveBtn.innerHTML = '<span class="spinner-border spinner-border-sm me-1"></span>Speichere…';
            }

            var fd = new FormData(form);
            var actionUrl = form.getAttribute('action') || window.location.href;

            fetch(actionUrl, {
                method: 'POST',
                headers: {
                    'X-CSRFToken': getCsrfToken(form),
                    'X-Requested-With': 'XMLHttpRequest',
                    'Accept': 'application/json'
                },
                credentials: 'same-origin',
                body: fd
            })
            .then(function (r) {
                var ct = r.headers.get('content-type') || '';
                if (ct.indexOf('application/json') !== -1) {
                    return r.json().then(function (d) { return { ok: r.ok, data: d }; });
                }
                return { ok: r.ok, data: { ok: r.ok, message: r.ok ? 'Gespeichert.' : 'Fehler beim Speichern.' } };
            })
            .then(function (res) {
                state.saving = false;
                if (saveBtn) {
                    saveBtn.disabled = false;
                    saveBtn.innerHTML = origHtml;
                }
                var isOk = res.ok && res.data && (res.data.ok !== false && res.data.status !== 'error');
                if (!isOk) {
                    var errMsg = (res.data && (res.data.error || res.data.message)) || 'Speichern fehlgeschlagen.';
                    showToast(errMsg, 'danger');
                    return;
                }
                setDirty(false);
                // Update PK / form action / browser URL when newly created
                if (res.data.save_url) form.setAttribute('action', res.data.save_url);
                if (res.data.pk) {
                    var pkInp = form.querySelector('input[name="pk"]');
                    if (pkInp) pkInp.value = res.data.pk;
                }
                if (res.data.edit_url && window.history && window.history.replaceState) {
                    window.history.replaceState({}, '', res.data.edit_url);
                }
                // Optional: sync Alt-Text back to MediaAsset API
                var altInp = shell.querySelector('[data-cte-asset-alt]');
                var assetIdInp = shell.querySelector('[data-cte-primary-asset-id]');
                if (altInp && assetIdInp && assetIdInp.value && altInp.dataset.updateUrlTpl) {
                    var altUrl = altInp.dataset.updateUrlTpl.replace('00000000-0000-0000-0000-000000000000', assetIdInp.value);
                    var afd = new FormData();
                    afd.append('alt_text', altInp.value);
                    fetch(altUrl, {
                        method: 'POST',
                        headers: { 'X-CSRFToken': getCsrfToken(form), 'X-Requested-With': 'XMLHttpRequest' },
                        credentials: 'same-origin',
                        body: afd
                    }).catch(function () {});
                }
                showToast((res.data && res.data.message) || 'Änderungen gespeichert.', 'success');
                shell.dispatchEvent(new CustomEvent('ds:cte-saved', { detail: res.data }));
            })
            .catch(function () {
                state.saving = false;
                if (saveBtn) {
                    saveBtn.disabled = false;
                    saveBtn.innerHTML = origHtml;
                }
                showToast('Netzwerkfehler beim Speichern.', 'danger');
            });
        }

        if (saveBtn) {
            saveBtn.addEventListener('click', function (e) {
                e.preventDefault();
                performSave();
            });
        }
        if (form) {
            form.addEventListener('submit', function (e) {
                e.preventDefault();
                performSave();
            });
        }

        // Keyboard shortcut Ctrl+S / Cmd+S
        document.addEventListener('keydown', function (e) {
            if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === 's') {
                e.preventDefault();
                performSave();
            }
        });

        // Warn before leaving with unsaved changes
        shell.addEventListener('ds:cte-clear-dirty', function () {
            setDirty(false);
        });

        window.addEventListener('beforeunload', function (e) {
            if (state.dirty) {
                e.preventDefault();
                e.returnValue = '';
            }
        });

        return { state: state, save: performSave, setDirty: setDirty, toast: showToast };
    }

    window.DSClickToEdit = {
        init: initEditor,
        toast: showToast,
        autoResize: autoResizeTextarea
    };

    document.addEventListener('DOMContentLoaded', function () {
        document.querySelectorAll('[data-cte-shell="1"]').forEach(function (shell) {
            initEditor(shell);
        });
    });
})();
