(function () {
    "use strict";

    function slugifyLabel(txt, fallback) {
        var s = String(txt || "")
            .toLowerCase()
            .replace(/ä/g, "ae").replace(/ö/g, "oe").replace(/ü/g, "ue").replace(/ß/g, "ss")
            .replace(/[^a-z0-9]+/g, "_")
            .replace(/^_+|_+$/g, "")
            .slice(0, 48);
        return s || fallback;
    }

    function getCsrf() {
        var inp = document.querySelector('input[name="csrfmiddlewaretoken"]');
        if (inp && inp.value) return inp.value;
        var m = document.cookie.match(/(?:^|;\s*)csrftoken=([^;]+)/);
        return m ? decodeURIComponent(m[1]) : "";
    }

    function discoverKpis(kpiGrid) {
        if (!kpiGrid) return [];
        var list = [];
        Array.prototype.forEach.call(kpiGrid.children, function (wrapper, idx) {
            var card = wrapper.querySelector(".metric-card") || (wrapper.classList.contains("metric-card") ? wrapper : null);
            if (!card) return;
            var titleEl = card.querySelector(".kpi-title");
            var label = titleEl ? titleEl.textContent.trim() : ("KPI " + (idx + 1));
            var id = card.getAttribute("data-kpi-id") || wrapper.getAttribute("data-kpi-id") || slugifyLabel(label, "kpi_" + idx);
            wrapper.dataset.dsKpiKey = id;
            list.push({ id: id, label: label, el: wrapper });
        });
        return list;
    }

    function extractCleanTitle(el, fallback) {
        var hdr = el.querySelector(".card-header, h2, h3, h4, h5");
        if (!hdr) return fallback;
        var clone = hdr.cloneNode(true);
        clone.querySelectorAll("a, button, .badge, .btn, .small.text-muted").forEach(function (n) { n.remove(); });
        var txt = clone.textContent.trim().replace(/\s+/g, " ").slice(0, 48);
        return txt || fallback;
    }

    function unwrapStackedCardCols(row) {
        if (!row) return;
        Array.prototype.slice.call(row.children).forEach(function (col) {
            if (!col || col.nodeType !== 1) return;
            if (col.hasAttribute("data-ds-widget-id")) return;
            var directCards = Array.prototype.filter.call(col.children, function (ch) {
                return ch.nodeType === 1 && ch.classList.contains("card");
            });
            if (directCards.length >= 2 && directCards.length === col.children.length) {
                directCards.forEach(function (card) {
                    var wrap = document.createElement("div");
                    wrap.className = "col-12 col-lg-6";
                    card.classList.add("h-100");
                    wrap.appendChild(card);
                    row.insertBefore(wrap, col);
                });
                col.remove();
            }
        });
    }

    function discoverWidgets(containers) {
        var list = [];
        var idx = 0;
        containers.forEach(function (row) {
            if (!row) return;
            unwrapStackedCardCols(row);
            Array.prototype.forEach.call(row.children, function (col) {
                if (!col || col.nodeType !== 1) return;
                idx += 1;
                var wid = col.getAttribute("data-ds-widget-id");
                var title = col.getAttribute("data-ds-widget-title") || extractCleanTitle(col, "Bereich " + idx);
                if (!wid) wid = slugifyLabel(title, "widget_" + idx);
                col.dataset.dsWidgetKey = wid;
                if (!col.dataset.dsOrigClasses) {
                    col.dataset.dsOrigClasses = col.className;
                }
                list.push({ id: wid, label: title, el: col, parent: row });
            });
        });
        return list;
    }

    function applySpan(col, spanVal) {
        var orig = col.dataset.dsOrigClasses || col.className;
        if (!spanVal || spanVal === "auto") {
            col.className = orig;
            return;
        }
        var cleaned = orig.replace(/\bcol-(?:sm-|md-|lg-|xl-|xxl-)?\d+\b/g, "").replace(/\s+/g, " ").trim();
        var cls = spanVal === "12" ? "col-12" : ("col-12 col-lg-" + spanVal);
        col.className = (cleaned ? cleaned + " " : "") + cls;
    }

    function applyLayout(state, kpis, widgets) {
        if (state.kpi_card_size) document.body.setAttribute("data-kpi-size", state.kpi_card_size);
        if (state.kpi_columns) document.body.setAttribute("data-kpi-cols", state.kpi_columns);
        if (state.kpi_style) document.body.setAttribute("data-kpi-style", state.kpi_style);

        var hiddenKpis = new Set(state.hidden_kpis || []);
        var kpiOrder = state.kpi_order || [];
        kpis.forEach(function (k, idx) {
            k.el.classList.toggle("d-none", hiddenKpis.has(k.id));
            var pos = kpiOrder.indexOf(k.id);
            k.el.style.order = pos >= 0 ? String(pos) : String(100 + idx);
        });

        var hiddenWidgets = new Set(state.hidden_widgets || []);
        var widgetOrder = state.widget_order || [];
        var widgetSpans = state.widget_spans || {};
        widgets.forEach(function (w, idx) {
            w.el.classList.toggle("d-none", hiddenWidgets.has(w.id));
            var pos = widgetOrder.indexOf(w.id);
            w.el.style.order = pos >= 0 ? String(pos) : String(100 + idx);
            applySpan(w.el, widgetSpans[w.id] || "auto");
        });

        ["dsDashKpiGrid", "dsDashChartsRow", "dsDashTablesRow"].forEach(function (cid) {
            var c = document.getElementById(cid);
            if (!c) return;
            var hasVisible = Array.prototype.some.call(c.children, function (ch) {
                return ch.nodeType === 1 && !ch.classList.contains("d-none");
            });
            c.classList.toggle("d-none", !hasVisible);
        });
    }

    document.addEventListener("DOMContentLoaded", function () {
        var rootEl = document.getElementById("dsDashboardRoot");
        if (!rootEl) return;

        var pageKey = rootEl.dataset.dsDashPage || "dashboard";
        var saveUrl = rootEl.dataset.dsDashSaveUrl || "/design-studio/dashboard-layout/";
        var previewRoleUrl = rootEl.dataset.dsPreviewRoleUrl || "/design-studio/preview-role/";
        var kpiGrid = document.getElementById("dsDashKpiGrid");
        var chartsRow = document.getElementById("dsDashChartsRow");
        var tablesRow = document.getElementById("dsDashTablesRow");

        var kpis = discoverKpis(kpiGrid);
        var widgets = discoverWidgets([chartsRow, tablesRow]);

        function readJsonScript(elId) {
            try {
                var el = document.getElementById(elId);
                if (el && el.textContent) return JSON.parse(el.textContent) || {};
            } catch (e) {}
            return {};
        }

        var allLayouts = readJsonScript("dsDashboardLayoutsJson");
        var siteLayouts = readJsonScript("dsDashboardSiteLayoutsJson");
        var roleLayouts = readJsonScript("dsDashboardRoleLayoutsJson");

        var baseBodyDefaults = {
            kpi_card_size: document.body.getAttribute("data-kpi-size") || "compact",
            kpi_columns: document.body.getAttribute("data-kpi-cols") || "auto",
            kpi_style: document.body.getAttribute("data-kpi-style") || "auto"
        };

        function buildStateFromSaved(savedObj) {
            var s = (savedObj && typeof savedObj === "object") ? savedObj : {};
            var st = {
                kpi_card_size: s.kpi_card_size || baseBodyDefaults.kpi_card_size,
                kpi_columns: s.kpi_columns || baseBodyDefaults.kpi_columns,
                kpi_style: s.kpi_style || baseBodyDefaults.kpi_style,
                hidden_kpis: Array.isArray(s.hidden_kpis) ? s.hidden_kpis.slice() : [],
                kpi_order: Array.isArray(s.kpi_order) && s.kpi_order.length ? s.kpi_order.slice() : kpis.map(function (k) { return k.id; }),
                hidden_widgets: Array.isArray(s.hidden_widgets) ? s.hidden_widgets.slice() : [],
                widget_order: Array.isArray(s.widget_order) && s.widget_order.length ? s.widget_order.slice() : widgets.map(function (w) { return w.id; }),
                widget_spans: (s.widget_spans && typeof s.widget_spans === "object") ? Object.assign({}, s.widget_spans) : {}
            };
            kpis.forEach(function (k) { if (st.kpi_order.indexOf(k.id) === -1) st.kpi_order.push(k.id); });
            widgets.forEach(function (w) { if (st.widget_order.indexOf(w.id) === -1) st.widget_order.push(w.id); });
            return st;
        }

        var activeTargetRole = (rootEl.dataset.dsPreviewRole || "").trim();
        var state = buildStateFromSaved(allLayouts[pageKey]);

        applyLayout(state, kpis, widgets);

        // Offcanvas controls
        var sizeSel = document.getElementById("dsDashKpiSize");
        var colsSel = document.getElementById("dsDashKpiCols");
        var styleSel = document.getElementById("dsDashKpiStyle");
        var kpiListEl = document.getElementById("dsDashKpiList");
        var widgetListEl = document.getElementById("dsDashWidgetList");
        var statusEl = document.getElementById("dsDashSaveStatus");
        var roleSel = document.getElementById("dsDashTargetRole");
        var roleHintEl = document.getElementById("dsDashTargetRoleHint");
        var btnUser = document.getElementById("dsDashSaveUserBtn");
        var btnSite = document.getElementById("dsDashSaveSiteBtn");
        var btnReset = document.getElementById("dsDashResetBtn");

        function updateRoleOptionLabels() {
            if (!roleSel) return;
            Array.prototype.forEach.call(roleSel.options, function (opt) {
                if (!opt.value) return;
                if (!opt.dataset.baseLabel) opt.dataset.baseLabel = opt.textContent;
                var hasCustom = !!(roleLayouts[opt.value] && roleLayouts[opt.value][pageKey] && Object.keys(roleLayouts[opt.value][pageKey]).length);
                opt.textContent = hasCustom ? (opt.dataset.baseLabel + " (angepasst)") : opt.dataset.baseLabel;
            });
        }

        function syncTargetUi() {
            updateRoleOptionLabels();
            if (activeTargetRole) {
                var hasCustom = !!(roleLayouts[activeTargetRole] && roleLayouts[activeTargetRole][pageKey] && Object.keys(roleLayouts[activeTargetRole][pageKey]).length);
                if (roleHintEl) {
                    roleHintEl.classList.remove("d-none");
                    roleHintEl.textContent = hasCustom
                        ? ("Vorschau & Bearbeitung für Rolle „" + activeTargetRole + "“ (eigenes Rollen-Layout aktiv).")
                        : ("Vorschau & Bearbeitung für Rolle „" + activeTargetRole + "“ (erbt aktuell App-Standard).");
                }
                if (btnUser) btnUser.innerHTML = '<i class="bi bi-check2 me-1"></i>Für Rolle speichern';
                if (btnSite) btnSite.classList.add("d-none");
                if (btnReset) btnReset.innerHTML = '<i class="bi bi-arrow-counterclockwise me-1"></i>Rollen-Layout zurücksetzen';
            } else {
                if (roleHintEl) {
                    roleHintEl.classList.add("d-none");
                    roleHintEl.textContent = "";
                }
                if (btnUser) btnUser.innerHTML = '<i class="bi bi-check2 me-1"></i>Für mich speichern';
                if (btnSite) btnSite.classList.remove("d-none");
                if (btnReset) btnReset.innerHTML = '<i class="bi bi-arrow-counterclockwise me-1"></i>Auf Standard zurücksetzen';
            }
        }

        function loadStateForTarget(targetRole) {
            activeTargetRole = targetRole || "";
            if (activeTargetRole) {
                var perRole = roleLayouts[activeTargetRole] && typeof roleLayouts[activeTargetRole] === "object"
                    ? roleLayouts[activeTargetRole]
                    : {};
                var roleSaved = perRole[pageKey];
                var fallback = (roleSaved && Object.keys(roleSaved).length) ? roleSaved : (siteLayouts[pageKey] || {});
                state = buildStateFromSaved(fallback);
            } else {
                state = buildStateFromSaved(allLayouts[pageKey]);
            }
            applyLayout(state, kpis, widgets);
            syncFormControls();
            syncTargetUi();
            if (statusEl) statusEl.textContent = "";
        }

        function syncFormControls() {
            if (sizeSel) sizeSel.value = state.kpi_card_size;
            if (colsSel) colsSel.value = state.kpi_columns;
            if (styleSel) styleSel.value = state.kpi_style;
            renderKpiEditor();
            renderWidgetEditor();
        }

        function moveInArray(arr, id, delta) {
            var i = arr.indexOf(id);
            if (i < 0) return;
            var j = i + delta;
            if (j < 0 || j >= arr.length) return;
            var tmp = arr[i];
            arr[i] = arr[j];
            arr[j] = tmp;
        }

        function renderKpiEditor() {
            if (!kpiListEl) return;
            if (!kpis.length) {
                kpiListEl.innerHTML = '<div class="small text-muted">Keine KPI-Karten auf dieser Seite.</div>';
                return;
            }
            var byId = {};
            kpis.forEach(function (k) { byId[k.id] = k; });
            var hidden = new Set(state.hidden_kpis);
            kpiListEl.innerHTML = "";
            state.kpi_order.forEach(function (id) {
                var item = byId[id];
                if (!item) return;
                var row = document.createElement("div");
                row.className = "d-flex align-items-center justify-content-between gap-2 py-1 border-bottom";
                row.innerHTML =
                    '<label class="form-check mb-0 d-flex align-items-center gap-2 flex-grow-1 min-w-0">' +
                        '<input type="checkbox" class="form-check-input mt-0" ' + (hidden.has(id) ? "" : "checked") + '>' +
                        '<span class="small text-truncate"></span>' +
                    '</label>' +
                    '<div class="btn-group btn-group-sm flex-shrink-0">' +
                        '<button type="button" class="btn btn-outline-secondary py-0 px-1" data-dir="-1" title="Nach oben"><i class="bi bi-arrow-up"></i></button>' +
                        '<button type="button" class="btn btn-outline-secondary py-0 px-1" data-dir="1" title="Nach unten"><i class="bi bi-arrow-down"></i></button>' +
                    '</div>';
                row.querySelector("span").textContent = item.label;
                row.querySelector("input").addEventListener("change", function (ev) {
                    if (ev.target.checked) {
                        state.hidden_kpis = state.hidden_kpis.filter(function (x) { return x !== id; });
                    } else if (state.hidden_kpis.indexOf(id) === -1) {
                        state.hidden_kpis.push(id);
                    }
                    applyLayout(state, kpis, widgets);
                });
                row.querySelectorAll("button[data-dir]").forEach(function (b) {
                    b.addEventListener("click", function () {
                        moveInArray(state.kpi_order, id, parseInt(b.dataset.dir, 10));
                        applyLayout(state, kpis, widgets);
                        renderKpiEditor();
                    });
                });
                kpiListEl.appendChild(row);
            });
        }

        function renderWidgetEditor() {
            if (!widgetListEl) return;
            if (!widgets.length) {
                widgetListEl.innerHTML = '<div class="small text-muted">Keine Bereiche auf dieser Seite erkannt.</div>';
                return;
            }
            var byId = {};
            widgets.forEach(function (w) { byId[w.id] = w; });
            var hidden = new Set(state.hidden_widgets);
            widgetListEl.innerHTML = "";
            state.widget_order.forEach(function (id) {
                var item = byId[id];
                if (!item) return;
                var curSpan = state.widget_spans[id] || "auto";
                var row = document.createElement("div");
                row.className = "d-flex flex-wrap align-items-center justify-content-between gap-2 py-1 border-bottom";
                row.innerHTML =
                    '<label class="form-check mb-0 d-flex align-items-center gap-2 flex-grow-1 min-w-0">' +
                        '<input type="checkbox" class="form-check-input mt-0" ' + (hidden.has(id) ? "" : "checked") + '>' +
                        '<span class="small text-truncate"></span>' +
                    '</label>' +
                    '<div class="d-flex align-items-center gap-1 flex-shrink-0">' +
                        '<select class="form-select form-select-sm py-0" style="width:auto; font-size:0.75rem;" title="Breite">' +
                            '<option value="auto">Auto</option>' +
                            '<option value="12">12/12</option>' +
                            '<option value="8">8/12</option>' +
                            '<option value="6">6/12</option>' +
                            '<option value="4">4/12</option>' +
                        '</select>' +
                        '<div class="btn-group btn-group-sm">' +
                            '<button type="button" class="btn btn-outline-secondary py-0 px-1" data-dir="-1" title="Nach oben"><i class="bi bi-arrow-up"></i></button>' +
                            '<button type="button" class="btn btn-outline-secondary py-0 px-1" data-dir="1" title="Nach unten"><i class="bi bi-arrow-down"></i></button>' +
                        '</div>' +
                    '</div>';
                row.querySelector("span").textContent = item.label;
                var sel = row.querySelector("select");
                sel.value = curSpan;
                sel.addEventListener("change", function () {
                    state.widget_spans[id] = sel.value;
                    applyLayout(state, kpis, widgets);
                });
                row.querySelector("input").addEventListener("change", function (ev) {
                    if (ev.target.checked) {
                        state.hidden_widgets = state.hidden_widgets.filter(function (x) { return x !== id; });
                    } else if (state.hidden_widgets.indexOf(id) === -1) {
                        state.hidden_widgets.push(id);
                    }
                    applyLayout(state, kpis, widgets);
                });
                row.querySelectorAll("button[data-dir]").forEach(function (b) {
                    b.addEventListener("click", function () {
                        moveInArray(state.widget_order, id, parseInt(b.dataset.dir, 10));
                        applyLayout(state, kpis, widgets);
                        renderWidgetEditor();
                    });
                });
                widgetListEl.appendChild(row);
            });
        }

        if (sizeSel) sizeSel.addEventListener("change", function () { state.kpi_card_size = sizeSel.value; applyLayout(state, kpis, widgets); });
        if (colsSel) colsSel.addEventListener("change", function () { state.kpi_columns = colsSel.value; applyLayout(state, kpis, widgets); });
        if (styleSel) styleSel.addEventListener("change", function () { state.kpi_style = styleSel.value; applyLayout(state, kpis, widgets); });

        function switchPreviewRole(roleName) {
            if (roleSel) roleSel.disabled = true;
            if (statusEl) {
                statusEl.className = "small text-muted";
                statusEl.textContent = roleName
                    ? ("Wechsle Ansicht auf Rolle „" + roleName + "“…")
                    : "Wechsle zurück zur Admin-Ansicht…";
            }
            try {
                window.sessionStorage.setItem("ds_reopen_customizer", "1");
            } catch (e) {}
            fetch(previewRoleUrl, {
                method: "POST",
                headers: {
                    "Content-Type": "application/json",
                    "X-CSRFToken": getCsrf(),
                    "X-Requested-With": "XMLHttpRequest"
                },
                body: JSON.stringify({ role: roleName || "" })
            })
            .then(function (r) { return r.json().then(function (d) { return { ok: r.ok, data: d }; }); })
            .then(function (res) {
                if (res.ok && res.data && res.data.ok) {
                    window.location.reload();
                    return;
                }
                if (roleSel) {
                    roleSel.disabled = false;
                    roleSel.value = activeTargetRole;
                }
                if (statusEl) {
                    statusEl.className = "small text-danger";
                    statusEl.textContent = (res.data && res.data.error) || "Rollenwechsel fehlgeschlagen.";
                }
            })
            .catch(function () {
                if (roleSel) {
                    roleSel.disabled = false;
                    roleSel.value = activeTargetRole;
                }
                if (statusEl) {
                    statusEl.className = "small text-danger";
                    statusEl.textContent = "Netzwerkfehler beim Rollenwechsel.";
                }
            });
        }

        var offcanvasEl = document.getElementById("dsDashCustomizeOffcanvas");
        if (offcanvasEl) {
            offcanvasEl.addEventListener("show.bs.offcanvas", function () {
                syncFormControls();
                syncTargetUi();
            });
            try {
                if (window.sessionStorage.getItem("ds_reopen_customizer") === "1") {
                    window.sessionStorage.removeItem("ds_reopen_customizer");
                    if (window.bootstrap && window.bootstrap.Offcanvas) {
                        window.bootstrap.Offcanvas.getOrCreateInstance(offcanvasEl).show();
                    }
                }
            } catch (e) {}
        }

        if (roleSel) {
            roleSel.value = activeTargetRole;
            roleSel.addEventListener("change", function () {
                switchPreviewRole(roleSel.value);
            });
        }

        function persist(scope, reset, roleName) {
            if (statusEl) {
                statusEl.className = "small text-muted";
                statusEl.textContent = "Speichere…";
            }
            var payload = {
                page_key: pageKey,
                scope: scope,
                reset: !!reset,
                layout: reset ? {} : state
            };
            if (scope === "role") {
                payload.role = roleName || activeTargetRole;
            }
            fetch(saveUrl, {
                method: "POST",
                headers: {
                    "Content-Type": "application/json",
                    "X-CSRFToken": getCsrf(),
                    "X-Requested-With": "XMLHttpRequest"
                },
                body: JSON.stringify(payload)
            })
            .then(function (r) { return r.json().then(function (d) { return { ok: r.ok, data: d }; }); })
            .then(function (res) {
                if (res.ok && res.data && res.data.ok) {
                    if (scope === "role") {
                        var rn = payload.role;
                        if (!roleLayouts[rn] || typeof roleLayouts[rn] !== "object") roleLayouts[rn] = {};
                        if (reset) {
                            delete roleLayouts[rn][pageKey];
                            loadStateForTarget(rn);
                            if (statusEl) {
                                statusEl.className = "small text-success fw-semibold";
                                statusEl.textContent = "Rollen-Layout für „" + rn + "“ zurückgesetzt.";
                            }
                            return;
                        }
                        roleLayouts[rn][pageKey] = res.data.layout || Object.assign({}, state);
                        syncTargetUi();
                        if (statusEl) {
                            statusEl.className = "small text-success fw-semibold";
                            statusEl.textContent = "Layout für Rolle „" + rn + "“ gespeichert.";
                        }
                        return;
                    }
                    if (reset) {
                        window.location.reload();
                        return;
                    }
                    if (scope === "site") {
                        siteLayouts[pageKey] = res.data.layout || Object.assign({}, state);
                    }
                    allLayouts[pageKey] = res.data.layout || Object.assign({}, state);
                    if (statusEl) {
                        statusEl.className = "small text-success fw-semibold";
                        statusEl.textContent = scope === "site" ? "Als App-Standard gespeichert." : "Persönliche Ansicht gespeichert.";
                    }
                } else if (statusEl) {
                    statusEl.className = "small text-danger";
                    statusEl.textContent = (res.data && res.data.error) || "Speichern fehlgeschlagen.";
                }
            })
            .catch(function () {
                if (statusEl) {
                    statusEl.className = "small text-danger";
                    statusEl.textContent = "Netzwerkfehler beim Speichern.";
                }
            });
        }

        if (btnUser) {
            btnUser.addEventListener("click", function () {
                if (activeTargetRole) {
                    persist("role", false, activeTargetRole);
                } else {
                    persist("user", false);
                }
            });
        }
        if (btnSite) btnSite.addEventListener("click", function () { persist("site", false); });
        if (btnReset) {
            btnReset.addEventListener("click", function () {
                if (activeTargetRole) {
                    persist("role", true, activeTargetRole);
                } else {
                    persist("user", true);
                }
            });
        }
    });
})();
