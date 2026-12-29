(function () {
    function isTouchPrimary() {
        return !!(window.matchMedia && window.matchMedia('(hover: none), (pointer: coarse)').matches);
    }

    function toggleTouchKpiDetails(card) {
        if (!card) return false;
        var details = card.querySelector('.widget-hover-details');
        if (!details) return false;
        var willExpand = !card.classList.contains('is-touch-expanded');
        var parentRow = card.closest('.kpi-bento-grid, .row');
        if (parentRow && willExpand) {
            parentRow.querySelectorAll('.widget-expand-card.is-touch-expanded').forEach(function (other) {
                if (other !== card) other.classList.remove('is-touch-expanded');
            });
        }
        card.classList.toggle('is-touch-expanded', willExpand);
        return true;
    }

    function activateKpiTarget(card, targetUrl, targetTab) {
        if (!document.body || document.body.dataset.kpiClick === 'false') return;
        if (targetTab) {
            var handledTab = false;
            var alpineRoot = card ? card.closest('[x-data]') : null;
            if (alpineRoot && alpineRoot._x_dataStack && alpineRoot._x_dataStack[0]) {
                var data = alpineRoot._x_dataStack[0];
                if (typeof data.setTab === 'function') {
                    data.setTab(targetTab);
                    handledTab = true;
                } else if ('activeTab' in data) {
                    data.activeTab = targetTab;
                    handledTab = true;
                }
            }
            if (!handledTab && targetTab.charAt(0) === '#') {
                var bsTrigger = document.querySelector('[data-bs-toggle="tab"][data-bs-target="' + targetTab + '"], [data-bs-toggle="pill"][data-bs-target="' + targetTab + '"], a[data-bs-toggle="tab"][href="' + targetTab + '"], a[data-bs-toggle="pill"][href="' + targetTab + '"]');
                if (bsTrigger) {
                    if (window.bootstrap && window.bootstrap.Tab) {
                        window.bootstrap.Tab.getOrCreateInstance(bsTrigger).show();
                    } else {
                        bsTrigger.click();
                    }
                    handledTab = true;
                } else {
                    var anchorEl = document.querySelector(targetTab);
                    if (anchorEl && typeof anchorEl.scrollIntoView === 'function') {
                        anchorEl.scrollIntoView({ behavior: 'smooth', block: 'start' });
                        return;
                    }
                }
            }
            var scrollAnchor = document.querySelector('.folder-tabs-bar') ||
                               (card && card.closest('.row, .kpi-bento-grid') ? card.closest('.row, .kpi-bento-grid').nextElementSibling : null);
            if (scrollAnchor && typeof scrollAnchor.scrollIntoView === 'function') {
                setTimeout(function () {
                    scrollAnchor.scrollIntoView({ behavior: 'smooth', block: 'start' });
                }, 60);
            }
            return;
        }
        if (targetUrl) {
            window.location.href = targetUrl;
        }
    }

    window.navigateDesignStudioKpiCard = function (evt, targetUrl) {
        if (evt && evt.target && evt.target.closest('a, button, input, select, .bi-info-circle, .kpi-nav-pill, .kpi-details-nav-link')) return;
        var card = evt && evt.currentTarget ? evt.currentTarget : (evt && evt.target && evt.target.closest ? evt.target.closest('.metric-card') : null);
        if (isTouchPrimary() && card && card.querySelector('.widget-hover-details')) {
            if (evt && evt.target && evt.target.closest('.widget-hover-details')) return;
            toggleTouchKpiDetails(card);
            return;
        }
        if (evt && evt.target && evt.target.closest('.widget-hover-details')) return;
        if (!document.body || document.body.dataset.kpiClick === 'false' || !targetUrl || targetUrl === '#dsPreviewNoop') return;
        window.location.href = targetUrl;
    };

    function getKpiOverrides() {
        if (!document.body || !document.body.dataset.kpiOverrides) return null;
        try {
            return JSON.parse(document.body.dataset.kpiOverrides);
        } catch (e) {
            return null;
        }
    }

    function enhanceKpiCards(root) {
        var scope = root || document;
        var kpiOverrides = getKpiOverrides();
        scope.querySelectorAll('.metric-card').forEach(function (card) {
            if (!card.style.getPropertyValue('--card-accent')) {
                var inlineStyle = card.getAttribute('style') || '';
                var hexMatch = inlineStyle.match(/#[0-9a-fA-F]{6}\b/);
                if (hexMatch) {
                    card.style.setProperty('--card-accent', hexMatch[0]);
                }
            }
            if (!card.querySelector('.kpi-decor-clip')) {
                var clip = document.createElement('div');
                clip.className = 'kpi-decor-clip';
                var spot = document.createElement('div');
                spot.className = 'kpi-spotlight';
                clip.appendChild(spot);
                var iconEl = card.querySelector('.bi:not(.bi-info-circle):not(.bi-calendar3):not(.bi-file-earmark-text):not(.bi-box-arrow-up-right):not(.bi-arrow-up-right):not(.bi-arrow-right):not(.bi-chevron-down)');
                if (iconEl) {
                    var wm = document.createElement('i');
                    var iconClasses = Array.from(iconEl.classList).filter(function (c) {
                        return c === 'bi' || c.indexOf('bi-') === 0;
                    });
                    wm.className = iconClasses.join(' ') + ' kpi-watermark-icon';
                    clip.appendChild(wm);
                }
                card.insertBefore(clip, card.firstChild);
            }
            var targetUrl = card.getAttribute('data-target-url');
            var targetTab = card.getAttribute('data-target-tab');
            if (kpiOverrides) {
                var kpiId = card.getAttribute('data-kpi-id') || '';
                var titleEl = card.querySelector('.kpi-title');
                var kpiTitle = titleEl ? titleEl.textContent.trim() : '';
                var ov = (kpiId && kpiOverrides[kpiId]) || (kpiTitle && kpiOverrides[kpiTitle]) || '';
                if (ov) {
                    if (ov.indexOf('tab:') === 0) {
                        targetTab = ov.slice(4).trim();
                        targetUrl = '';
                        card.setAttribute('data-target-tab', targetTab);
                        card.removeAttribute('data-target-url');
                        card.removeAttribute('onclick');
                    } else {
                        targetUrl = ov;
                        targetTab = '';
                        card.setAttribute('data-target-url', targetUrl);
                        card.removeAttribute('data-target-tab');
                        card.removeAttribute('onclick');
                    }
                    card.classList.add('kpi-clickable');
                }
            }
            if (!targetTab) {
                var alpineClick = card.getAttribute('@click') || card.getAttribute('x-on:click') || '';
                var mTab = alpineClick.match(/setTab\(\s*['"]([^'"]+)['"]\s*\)/);
                if (mTab) {
                    targetTab = mTab[1];
                    card.setAttribute('data-target-tab', targetTab);
                }
            }
            var detailsEl = card.querySelector('.widget-hover-details');
            if (detailsEl && detailsEl.parentElement && detailsEl.parentElement !== card && detailsEl.parentElement.classList.contains('card-body')) {
                card.appendChild(detailsEl);
            }
            if ((targetUrl || targetTab) && !card.querySelector('.kpi-nav-pill')) {
                var actionsWrap = card.querySelector('.kpi-header-actions');
                var headerRow = card.querySelector('.kpi-header-row') || card.querySelector('.card-body > .d-flex.justify-content-between') || card.querySelector('.d-flex.justify-content-between');
                if (actionsWrap || headerRow) {
                    var pill = document.createElement('a');
                    pill.href = targetUrl || 'javascript:void(0)';
                    pill.className = 'kpi-nav-pill';
                    pill.title = targetTab ? 'Zum Bereich springen' : 'Zur Detailseite';
                    pill.setAttribute('aria-label', pill.title);
                    pill.innerHTML = '<i class="bi bi-arrow-up-right"></i>';
                    pill.addEventListener('click', function (ev) {
                        ev.stopPropagation();
                        if (targetTab) {
                            ev.preventDefault();
                            activateKpiTarget(card, null, targetTab);
                        }
                    });
                    if (actionsWrap) {
                        actionsWrap.appendChild(pill);
                    } else {
                        var existingIcon = null;
                        Array.prototype.forEach.call(headerRow.children, function (ch) {
                            if (!existingIcon && ch.tagName === 'I' && ch.classList.contains('bi')) {
                                existingIcon = ch;
                            }
                        });
                        var wrap = document.createElement('span');
                        wrap.className = 'kpi-header-actions d-inline-flex align-items-center gap-2 flex-shrink-0 ms-auto';
                        if (existingIcon) {
                            existingIcon.classList.remove('ms-2');
                            existingIcon.classList.add('kpi-header-icon');
                            wrap.appendChild(existingIcon);
                        }
                        wrap.appendChild(pill);
                        headerRow.appendChild(wrap);
                    }
                }
            }
            if (detailsEl) {
                if ((targetUrl || targetTab) && !detailsEl.querySelector('.kpi-details-nav-link')) {
                    var footerLink = document.createElement('a');
                    footerLink.href = targetUrl || 'javascript:void(0)';
                    footerLink.className = 'kpi-details-nav-link';
                    footerLink.innerHTML = '<span>' + (targetTab ? 'Zum Bereich' : 'Zur Detailseite') + '</span><i class="bi bi-arrow-right ms-1"></i>';
                    footerLink.addEventListener('click', function (ev) {
                        ev.stopPropagation();
                        if (targetTab) {
                            ev.preventDefault();
                            activateKpiTarget(card, null, targetTab);
                        }
                    });
                    detailsEl.appendChild(footerLink);
                }
                if (!card.querySelector('.kpi-expand-hint')) {
                    var metricVal = card.querySelector('.metric-value') || card.querySelector('.card-body') || card;
                    var hint = document.createElement('div');
                    hint.className = 'kpi-expand-hint';
                    hint.setAttribute('aria-hidden', 'true');
                    hint.innerHTML = '<i class="bi bi-chevron-down"></i>';
                    if (metricVal === card && detailsEl.parentElement === card) {
                        card.insertBefore(hint, detailsEl);
                    } else {
                        metricVal.appendChild(hint);
                    }
                }
            }
            if (!card.dataset.kpiTouchBound) {
                card.dataset.kpiTouchBound = '1';
                var onclickAttr = card.getAttribute('onclick') || '';
                if (onclickAttr.indexOf('navigateDesignStudioKpiCard') === -1) {
                    card.addEventListener('click', function (ev) {
                        var liveUrl = card.getAttribute('data-target-url');
                        if (liveUrl) {
                            window.navigateDesignStudioKpiCard(ev, liveUrl);
                            return;
                        }
                        if (ev.target && ev.target.closest('a, button, input, select, .bi-info-circle, .kpi-nav-pill, .kpi-details-nav-link, .widget-hover-details')) return;
                        if (isTouchPrimary() && detailsEl) {
                            ev.stopPropagation();
                            toggleTouchKpiDetails(card);
                            return;
                        }
                        if (targetTab && !(card.hasAttribute('@click') || card.hasAttribute('x-on:click'))) {
                            activateKpiTarget(card, targetUrl, targetTab);
                        }
                    }, true);
                }
            }
        });
    }

    document.addEventListener('DOMContentLoaded', function () { enhanceKpiCards(document); });
    document.body.addEventListener('htmx:afterSettle', function (e) { enhanceKpiCards(e.target || document); });
    document.body.addEventListener('htmx:oobAfterSwap', function (e) { enhanceKpiCards(e.target || document); });

    function animateKpiCounters(root) {
        if (document.body && document.body.getAttribute('data-kpi-animate') === 'false') return;
        if (window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches) return;
        var scope = (root && root.querySelectorAll) ? root : document;
        scope.querySelectorAll('.metric-card h3, .metric-card h4').forEach(function (hEl) {
            if (hEl.dataset.kpiAnimated === '1') return;
            var targetNode = null;
            for (var i = 0; i < hEl.childNodes.length; i++) {
                var n = hEl.childNodes[i];
                if (n.nodeType === 3 && /\d/.test(n.nodeValue)) { targetNode = n; break; }
            }
            if (!targetNode) return;
            var raw = targetNode.textContent;
            var m = raw.match(/^(\s*[+\-−]?\s*)(\d[\d.,]*)(.*)$/);
            if (!m) return;
            var prefix = m[1], numStr = m[2], suffix = m[3];
            var decMatch = numStr.match(/([.,])(\d{1,2})$/);
            var decimals = 0, decSep = ',', thouSep = '.', clean = numStr;
            if (decMatch && !(numStr.indexOf('.') !== -1 && decMatch[1] === '.' && decMatch[2].length === 3)) {
                if (decMatch[1] === ',' || decMatch[2].length <= 2) {
                    decimals = decMatch[2].length;
                    decSep = decMatch[1];
                    thouSep = decSep === ',' ? '.' : ',';
                    clean = numStr.slice(0, numStr.length - decMatch[0].length).replace(/[.,]/g, '') + '.' + decMatch[2];
                }
            } else {
                clean = numStr.replace(/[.,]/g, '');
                if (numStr.indexOf(',') !== -1 && numStr.indexOf('.') === -1) thouSep = ',';
            }
            var targetVal = parseFloat(clean);
            if (isNaN(targetVal) || targetVal === 0) return;
            hEl.dataset.kpiAnimated = '1';
            var duration = 650, startTs = null;
            function formatVal(val) {
                var fixed = val.toFixed(decimals);
                var parts = fixed.split('.');
                var intPart = parts[0].replace(/\B(?=(\d{3})+(?!\d))/g, thouSep);
                return decimals > 0 ? intPart + decSep + parts[1] : intPart;
            }
            function step(ts) {
                if (!startTs) startTs = ts;
                var p = Math.min(1, (ts - startTs) / duration);
                var eased = 1 - Math.pow(1 - p, 3);
                targetNode.textContent = prefix + formatVal(targetVal * eased) + suffix;
                if (p < 1) requestAnimationFrame(step);
                else targetNode.textContent = raw;
            }
            requestAnimationFrame(step);
        });
    }
    document.addEventListener('DOMContentLoaded', function () { animateKpiCounters(document); });
    document.body.addEventListener('htmx:afterSettle', function (e) { animateKpiCounters(e.target || document); });
    document.body.addEventListener('htmx:oobAfterSwap', function (e) { animateKpiCounters(e.target || document); });

    document.addEventListener('pointermove', function (e) {
        if (!document.body || document.body.dataset.kpiSpotlight === 'false') return;
        var card = e.target && e.target.closest ? e.target.closest('.metric-card, .card, .ds-tab-panel') : null;
        if (!card) return;
        var rect = card.getBoundingClientRect();
        card.style.setProperty('--mouse-x', (e.clientX - rect.left) + 'px');
        card.style.setProperty('--mouse-y', (e.clientY - rect.top) + 'px');
    }, { passive: true });
})();

(function () {
    function onDomReady() {
        try {
            if (localStorage.getItem('ds_sidebar_collapsed') === '1') {
                document.body.classList.add('sidebar-collapsed');
            }
        } catch (err) {}
        var sbBtn = document.getElementById('sidebarCollapseBtn');
        if (sbBtn && !sbBtn.dataset.dsSidebarBound) {
            sbBtn.dataset.dsSidebarBound = '1';
            sbBtn.addEventListener('click', function () {
                document.body.classList.toggle('sidebar-collapsed');
                try {
                    localStorage.setItem('ds_sidebar_collapsed', document.body.classList.contains('sidebar-collapsed') ? '1' : '0');
                } catch (err) {}
            });
        }

        var lastTouchTs = 0;
        document.addEventListener('touchstart', function () { lastTouchTs = Date.now(); }, { passive: true, capture: true });

        function initNavSlidingPills() {
            document.querySelectorAll('.nav-pill-track').forEach(function (track) {
                if (track.dataset.dsPillInit === '1') return;
                var pill = track.querySelector('.nav-sliding-pill');
                if (!pill) return;
                track.dataset.dsPillInit = '1';

                var nav = track.closest('.app-navbar');
                var allowActiveRest = !(nav && (nav.classList.contains('site-webnav-active-underline') || nav.classList.contains('site-webnav-active-bold')));
                var currentTarget = null;
                var isInteracting = false;

                function getActiveLink() {
                    if (!allowActiveRest) return null;
                    return track.querySelector(':scope > .nav-item > .nav-link.active');
                }

                function setTargetClass(el) {
                    track.querySelectorAll('.nav-link.ds-pill-target').forEach(function (prev) {
                        if (prev !== el) prev.classList.remove('ds-pill-target');
                    });
                    if (el) el.classList.add('ds-pill-target');
                }

                function movePillTo(el, instant) {
                    if (!el) {
                        pill.style.opacity = '0';
                        return false;
                    }
                    var tRect = track.getBoundingClientRect();
                    var elRect = el.getBoundingClientRect();
                    if (!elRect.width || !elRect.height) {
                        pill.style.opacity = '0';
                        return false;
                    }
                    var x = elRect.left - tRect.left - (track.clientLeft || 0);
                    var y = elRect.top - tRect.top - (track.clientTop || 0);
                    if (instant) {
                        pill.style.transition = 'none';
                    }
                    pill.style.width = elRect.width + 'px';
                    pill.style.height = elRect.height + 'px';
                    pill.style.transform = 'translate3d(' + x + 'px, ' + y + 'px, 0)';
                    pill.style.opacity = '1';
                    if (instant) {
                        void pill.offsetWidth;
                        pill.style.transition = '';
                    }
                    return true;
                }

                function syncRestState(instant) {
                    var act = getActiveLink();
                    if (act) {
                        track.classList.add('ds-pill-has-active');
                        currentTarget = act;
                        setTargetClass(act);
                        movePillTo(act, instant);
                    } else {
                        track.classList.remove('ds-pill-has-active');
                        currentTarget = null;
                        setTargetClass(null);
                        pill.style.opacity = '0';
                    }
                }

                track.classList.add('ds-pill-ready');
                syncRestState(true);

                track.addEventListener('mouseover', function (ev) {
                    if (Date.now() - lastTouchTs < 600) return;
                    var link = ev.target && ev.target.closest ? ev.target.closest('.nav-link') : null;
                    if (!link || !track.contains(link) || link.closest('.dropdown-menu')) return;
                    isInteracting = true;
                    if (currentTarget !== link || pill.style.opacity !== '1') {
                        var wasHidden = pill.style.opacity !== '1';
                        currentTarget = link;
                        setTargetClass(link);
                        movePillTo(link, wasHidden);
                    }
                });

                track.addEventListener('mouseleave', function () {
                    isInteracting = false;
                    syncRestState(false);
                });

                track.addEventListener('focusin', function (ev) {
                    var link = ev.target && ev.target.closest ? ev.target.closest('.nav-link') : null;
                    if (!link || !track.contains(link) || link.closest('.dropdown-menu')) return;
                    isInteracting = true;
                    var wasHidden = pill.style.opacity !== '1';
                    currentTarget = link;
                    setTargetClass(link);
                    movePillTo(link, wasHidden);
                });

                track.addEventListener('focusout', function (ev) {
                    if (!track.contains(ev.relatedTarget)) {
                        isInteracting = false;
                        syncRestState(false);
                    }
                });

                var collapse = track.closest('.navbar-collapse');
                if (collapse) {
                    collapse.addEventListener('shown.bs.collapse', function () {
                        syncRestState(true);
                    });
                }

                var reposition = function () {
                    if (isInteracting && currentTarget && track.contains(currentTarget)) {
                        movePillTo(currentTarget, true);
                    } else {
                        syncRestState(true);
                    }
                };
                window.addEventListener('resize', reposition, { passive: true });
                if (typeof ResizeObserver !== 'undefined') {
                    new ResizeObserver(reposition).observe(track);
                }
                if (document.fonts && document.fonts.ready) {
                    document.fonts.ready.then(reposition);
                }
            });
        }
        initNavSlidingPills();

        // Hoist modals to document.body so table-responsive/card/backdrop-filter stacking contexts never trap them behind backdrop
        document.querySelectorAll('.modal').forEach(function (m) {
            if (m.parentNode !== document.body) document.body.appendChild(m);
        });
    }
    if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', onDomReady);
    } else {
        onDomReady();
    }

    document.addEventListener('show.bs.modal', function (e) {
        if (e.target && e.target.parentNode !== document.body) {
            document.body.appendChild(e.target);
        }
    });

    function updateLiquidGlassOptics() {
        if (window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches) return;
        var bgLayer = document.querySelector('.app-bg-svg-layer');
        if (bgLayer) {
            var scrollY = window.scrollY || window.pageYOffset || 0;
            bgLayer.style.transform = 'translate3d(0, ' + (-(scrollY * 0.08)).toFixed(1) + 'px, 0)';
        }
        if (!document.body || document.body.getAttribute('data-card-surface') !== 'liquid') return;
        var vh = window.innerHeight || 800;
        document.querySelectorAll('.card, .metric-card, .ds-tab-panel').forEach(function (card) {
            var rect = card.getBoundingClientRect();
            var centerProgress = ((rect.top + rect.height / 2) - vh / 2) / (vh / 2);
            var clamped = Math.max(-1.2, Math.min(1.2, centerProgress));
            var shinePos = 50 + clamped * 38;
            var shineAngle = 125 + clamped * 22;
            card.style.setProperty('--shine-pos', shinePos.toFixed(1) + '%');
            card.style.setProperty('--shine-angle', shineAngle.toFixed(1) + 'deg');
        });
    }
    window.addEventListener('scroll', function () {
        requestAnimationFrame(updateLiquidGlassOptics);
    }, { passive: true });
    window.addEventListener('resize', updateLiquidGlassOptics, { passive: true });
    document.addEventListener('DOMContentLoaded', updateLiquidGlassOptics);

    function isTabBarSingleRow(tabBar) {
        var allLinks = tabBar.querySelectorAll('.nav-link');
        if (!allLinks.length) return false;
        var firstTop = allLinks[0].getBoundingClientRect().top;
        for (var i = 1; i < allLinks.length; i++) {
            if (Math.abs(allLinks[i].getBoundingClientRect().top - firstTop) > 10) return false;
        }
        return true;
    }

    function applyWrappedTabFallback(tabBar, panel) {
        tabBar.classList.remove('ds-tabs-seamless');
        tabBar.classList.add('ds-tabs-wrapped');
        tabBar.style.removeProperty('--ds-tab-h');
        panel.classList.remove('ds-plate-ready');
        panel.style.removeProperty('--ds-plate-clip');
        panel.style.removeProperty('--ds-tab-h');
        var oldSvg = panel.querySelector('.ds-tab-outline-svg');
        if (oldSvg) oldSvg.style.display = 'none';
    }

    function updateSeamlessPlate(tabBar, panel) {
        if (!tabBar || !panel) return;
        if (document.body && document.body.getAttribute('data-card-surface') === 'brutal') {
            tabBar.classList.remove('ds-tabs-seamless');
            panel.classList.remove('ds-plate-ready');
            panel.style.removeProperty('--ds-plate-clip');
            return;
        }
        var activeLink = tabBar.querySelector('.nav-link.active');
        if (!activeLink) return;
        if (!isTabBarSingleRow(tabBar)) {
            applyWrappedTabFallback(tabBar, panel);
            return;
        }
        tabBar.classList.remove('ds-tabs-wrapped');
        var tabH = Math.max(Math.ceil(activeLink.offsetHeight), 44);
        tabBar.style.setProperty('--ds-tab-h', tabH + 'px');
        panel.style.setProperty('--ds-tab-h', tabH + 'px');
        tabBar.classList.add('ds-tabs-seamless');
        panel.classList.add('ds-plate-ready');
        // Re-check AFTER adding .ds-tabs-seamless (active dot / gap can push last tab onto row 2)
        if (!isTabBarSingleRow(tabBar)) {
            applyWrappedTabFallback(tabBar, panel);
            return;
        }
        tabH = Math.max(Math.ceil(activeLink.offsetHeight), 44);
        tabBar.style.setProperty('--ds-tab-h', tabH + 'px');
        panel.style.setProperty('--ds-tab-h', tabH + 'px');

        var pRect = panel.getBoundingClientRect();
        var aRect = activeLink.getBoundingClientRect();
        var w = Math.round(panel.offsetWidth);
        var h = Math.round(panel.offsetHeight);
        if (w < 40 || h < tabH + 20) return;

        var scale = (pRect.width > 0 && w > 0) ? (pRect.width / w) : 1;
        var x1 = Math.round(Math.max(0, (aRect.left - pRect.left) / scale));
        var x2 = Math.round(Math.min(w, (aRect.right - pRect.left) / scale));
        var r = 22, tr = 14, flare = 12;
        var d = '';
        if (x1 <= 6) {
            d = 'M 0,' + tr + ' Q 0,0 ' + tr + ',0 L ' + (x2 - tr) + ',0 Q ' + x2 + ',0 ' + x2 + ',' + tr +
                ' L ' + x2 + ',' + (tabH - flare) + ' Q ' + x2 + ',' + tabH + ' ' + (x2 + flare) + ',' + tabH +
                ' L ' + (w - r) + ',' + tabH + ' Q ' + w + ',' + tabH + ' ' + w + ',' + (tabH + r) +
                ' L ' + w + ',' + (h - r) + ' Q ' + w + ',' + h + ' ' + (w - r) + ',' + h +
                ' L ' + r + ',' + h + ' Q 0,' + h + ' 0,' + (h - r) + ' Z';
        } else if (x2 >= w - 6) {
            d = 'M 0,' + (tabH + r) + ' Q 0,' + tabH + ' ' + r + ',' + tabH +
                ' L ' + (x1 - flare) + ',' + tabH + ' Q ' + x1 + ',' + tabH + ' ' + x1 + ',' + (tabH - flare) +
                ' L ' + x1 + ',' + tr + ' Q ' + x1 + ',0 ' + (x1 + tr) + ',0' +
                ' L ' + (w - tr) + ',0 Q ' + w + ',0 ' + w + ',' + tr +
                ' L ' + w + ',' + (h - r) + ' Q ' + w + ',' + h + ' ' + (w - r) + ',' + h +
                ' L ' + r + ',' + h + ' Q 0,' + h + ' 0,' + (h - r) + ' Z';
        } else {
            d = 'M 0,' + (tabH + r) + ' Q 0,' + tabH + ' ' + r + ',' + tabH +
                ' L ' + (x1 - flare) + ',' + tabH + ' Q ' + x1 + ',' + tabH + ' ' + x1 + ',' + (tabH - flare) +
                ' L ' + x1 + ',' + tr + ' Q ' + x1 + ',0 ' + (x1 + tr) + ',0' +
                ' L ' + (x2 - tr) + ',0 Q ' + x2 + ',0 ' + x2 + ',' + tr +
                ' L ' + x2 + ',' + (tabH - flare) + ' Q ' + x2 + ',' + tabH + ' ' + (x2 + flare) + ',' + tabH +
                ' L ' + (w - r) + ',' + tabH + ' Q ' + w + ',' + tabH + ' ' + w + ',' + (tabH + r) +
                ' L ' + w + ',' + (h - r) + ' Q ' + w + ',' + h + ' ' + (w - r) + ',' + h +
                ' L ' + r + ',' + h + ' Q 0,' + h + ' 0,' + (h - r) + ' Z';
        }
        var clipVal = "path('" + d + "')";
        panel.style.setProperty('--ds-plate-clip', clipVal);
        panel.style.clipPath = clipVal;
        panel.style.webkitClipPath = clipVal;

        var svg = panel.querySelector('.ds-tab-outline-svg');
        if (!svg) {
            svg = document.createElementNS('http://www.w3.org/2000/svg', 'svg');
            svg.setAttribute('class', 'ds-tab-outline-svg');
            svg.setAttribute('aria-hidden', 'true');
            var pathEl = document.createElementNS('http://www.w3.org/2000/svg', 'path');
            pathEl.setAttribute('class', 'ds-tab-outline-path');
            svg.appendChild(pathEl);
            panel.insertBefore(svg, panel.firstChild);
        }
        svg.style.display = '';
        svg.setAttribute('viewBox', '0 0 ' + w + ' ' + h);
        var outlinePath = svg.querySelector('.ds-tab-outline-path');
        if (outlinePath) outlinePath.setAttribute('d', d);
    }

    function initTabSlidingHover(tabBar) {
        if (!tabBar || tabBar.dataset.dsHoverInit === '1') return;
        tabBar.dataset.dsHoverInit = '1';
        var pill = tabBar.querySelector('.ds-tab-sliding-pill');
        if (!pill) {
            pill = document.createElement('li');
            pill.className = 'ds-tab-sliding-pill';
            pill.setAttribute('aria-hidden', 'true');
            tabBar.insertBefore(pill, tabBar.firstChild);
        }
        function movePillTo(el) {
            if (!el || window.innerWidth < 992) {
                pill.style.opacity = '0';
                return;
            }
            var tRect = tabBar.getBoundingClientRect();
            var elRect = el.getBoundingClientRect();
            pill.style.width = elRect.width + 'px';
            pill.style.height = elRect.height + 'px';
            pill.style.transform = 'translate3d(' + (elRect.left - tRect.left + (tabBar.scrollLeft || 0)) + 'px, ' + (elRect.top - tRect.top) + 'px, 0)';
            pill.style.opacity = '1';
        }
        tabBar.querySelectorAll('.nav-link').forEach(function (lnk) {
            lnk.addEventListener('pointerenter', function () {
                if (lnk.classList.contains('active')) {
                    pill.style.opacity = '0';
                    return;
                }
                movePillTo(lnk);
            });
        });
        tabBar.addEventListener('pointerleave', function () {
            pill.style.opacity = '0';
        });
    }

    function initSeamlessTabPlates() {
        document.querySelectorAll('.folder-tabs-bar').forEach(function (bar) {
            var next = bar.nextElementSibling;
            if (next && next.classList.contains('tab-content') && !next.classList.contains('ds-tab-panel')) {
                next.classList.add('ds-tab-panel');
            }
            initTabSlidingHover(bar);
        });
        document.querySelectorAll('.nav-tabs.ds-tabs').forEach(function (bar) {
            initTabSlidingHover(bar);
            var next = bar.nextElementSibling;
            if (!next || !next.classList.contains('ds-tab-panel')) {
                var checkWrap = function () {
                    var links = bar.querySelectorAll('.nav-link');
                    if (!links.length) return;
                    var t0 = links[0].getBoundingClientRect().top;
                    var wrapped = false;
                    links.forEach(function (l) { if (Math.abs(l.getBoundingClientRect().top - t0) > 10) wrapped = true; });
                    bar.classList.toggle('ds-tabs-wrapped', wrapped);
                };
                checkWrap();
                if (!bar.dataset.dsWrapObserved && typeof ResizeObserver !== 'undefined') {
                    bar.dataset.dsWrapObserved = '1';
                    new ResizeObserver(checkWrap).observe(bar);
                }
            }
        });
        document.querySelectorAll('.ds-tab-panel').forEach(function (panel) {
            var tabBar = panel.previousElementSibling;
            if (!tabBar || (!tabBar.classList.contains('nav-tabs') && !tabBar.classList.contains('folder-tabs-bar'))) return;
            updateSeamlessPlate(tabBar, panel);
            if (!panel.dataset.dsPlateObserved && typeof ResizeObserver !== 'undefined') {
                panel.dataset.dsPlateObserved = '1';
                var ro = new ResizeObserver(function () {
                    updateSeamlessPlate(tabBar, panel);
                });
                ro.observe(panel);
                ro.observe(tabBar);
            }
        });
    }

    document.addEventListener('DOMContentLoaded', initSeamlessTabPlates);
    window.addEventListener('load', initSeamlessTabPlates);
    if (document.fonts && document.fonts.ready) {
        document.fonts.ready.then(initSeamlessTabPlates);
    }
    window.addEventListener('resize', initSeamlessTabPlates, { passive: true });
    document.addEventListener('shown.bs.tab', initSeamlessTabPlates);
    document.body.addEventListener('htmx:afterSettle', initSeamlessTabPlates);

    function initNavOverflowMore() {
        document.querySelectorAll('ul.navbar-nav[data-ds-overflow="auto_more"]').forEach(function (nav) {
            if (document.body.getAttribute('data-menu-layout') === 'sidebar' && nav.id === 'navMainList') return;
            var collapse = nav.closest('.navbar-collapse');
            if (!collapse) return;

            var moreLi = nav.querySelector(':scope > .ds-nav-more-item');
            if (!moreLi) {
                moreLi = document.createElement('li');
                moreLi.className = 'nav-item dropdown ds-nav-more-item d-none';
                moreLi.innerHTML = '<a class="nav-link dropdown-toggle" href="#" role="button" data-bs-toggle="dropdown" aria-expanded="false">Mehr</a><ul class="dropdown-menu dropdown-menu-end"></ul>';
                nav.appendChild(moreLi);
            }
            var moreMenu = moreLi.querySelector('.dropdown-menu');

            Array.from(moreMenu.querySelectorAll(':scope > li[data-ds-moved-sub="1"]')).forEach(function (subLi) {
                subLi.remove();
            });
            Array.from(moreMenu.querySelectorAll(':scope > li[data-ds-moved="1"]')).forEach(function (moved) {
                var a = moved.querySelector(':scope > a');
                if (a) {
                    a.classList.remove('dropdown-item');
                    a.classList.add('nav-link');
                    if (moved.dataset.dsHadBsToggle === '1') {
                        a.classList.add('dropdown-toggle');
                        a.setAttribute('data-bs-toggle', 'dropdown');
                        a.setAttribute('role', 'button');
                        a.setAttribute('aria-expanded', 'false');
                        delete moved.dataset.dsHadBsToggle;
                    }
                }
                var nestedUl = moved.querySelector(':scope > ul.dropdown-menu');
                if (nestedUl) nestedUl.classList.remove('d-none');
                moved.className = moved.dataset.dsOrigClass || 'nav-item';
                delete moved.dataset.dsMoved;
                nav.insertBefore(moved, moreLi);
            });
            moreLi.classList.add('d-none');

            if (window.innerWidth < 992) return;

            var siblingWidth = 0;
            Array.from(collapse.children).forEach(function (child) {
                if (child !== nav) siblingWidth += child.getBoundingClientRect().width + 16;
            });
            var maxNavWidth = collapse.clientWidth - siblingWidth - 16;
            if (maxNavWidth <= 120) return;

            var items = Array.from(nav.children).filter(function (el) {
                return el.classList.contains('nav-item') && !el.classList.contains('ds-nav-more-item');
            });
            if (!items.length) return;

            var used = 0;
            var moreReserve = 95;
            var overflowStart = -1;
            for (var i = 0; i < items.length; i++) {
                var w = items[i].getBoundingClientRect().width + 4;
                var limit = (i < items.length - 1) ? (maxNavWidth - moreReserve) : maxNavWidth;
                if (used + w > limit && i > 0) {
                    overflowStart = i;
                    break;
                }
                used += w;
            }
            if (overflowStart === -1) return;

            moreLi.classList.remove('d-none');
            for (var j = overflowStart; j < items.length; j++) {
                var li = items[j];
                li.dataset.dsOrigClass = li.className;
                li.dataset.dsMoved = '1';
                li.className = '';
                var link = li.querySelector(':scope > a');
                var parentHref = link ? (link.getAttribute('href') || '') : '';
                if (link) {
                    if (link.getAttribute('data-bs-toggle') === 'dropdown') {
                        li.dataset.dsHadBsToggle = '1';
                        link.removeAttribute('data-bs-toggle');
                        link.removeAttribute('role');
                        link.removeAttribute('aria-expanded');
                    }
                    link.classList.remove('nav-link', 'dropdown-toggle');
                    link.classList.add('dropdown-item');
                }
                var nestedUl = li.querySelector(':scope > ul.dropdown-menu');
                if (nestedUl) nestedUl.classList.add('d-none');
                moreMenu.appendChild(li);
                if (nestedUl) {
                    Array.from(nestedUl.querySelectorAll('a.dropdown-item')).forEach(function (subA) {
                        var subHref = subA.getAttribute('href') || '';
                        if (subHref && subHref === parentHref) return;
                        var subLi = document.createElement('li');
                        subLi.dataset.dsMovedSub = '1';
                        var clonedA = subA.cloneNode(true);
                        clonedA.classList.add('ps-4', 'small');
                        subLi.appendChild(clonedA);
                        moreMenu.appendChild(subLi);
                    });
                }
            }
        });
    }

    document.addEventListener('DOMContentLoaded', initNavOverflowMore);
    window.addEventListener('load', initNavOverflowMore);
    window.addEventListener('resize', initNavOverflowMore, { passive: true });

    function initMultiSelectDropdowns() {
        document.querySelectorAll('.ds-multiselect').forEach(function (wrap) {
            if (wrap.dataset.dsMultiInit === '1') return;
            wrap.dataset.dsMultiInit = '1';
            var labelEl = wrap.querySelector('.ds-multiselect-label');
            var placeholder = wrap.getAttribute('data-placeholder') || '— Auswählen —';
            var searchEl = wrap.querySelector('.ds-multiselect-search');

            function updateLabel() {
                if (!labelEl) return;
                var checked = Array.from(wrap.querySelectorAll('input[type="checkbox"]:checked')).map(function (cb) {
                    return cb.getAttribute('data-label') || cb.value;
                });
                if (!checked.length) {
                    labelEl.textContent = placeholder;
                    labelEl.classList.add('text-muted');
                } else {
                    labelEl.classList.remove('text-muted');
                    labelEl.textContent = checked.length + ' ausgewählt: ' + checked.join(', ');
                }
            }

            wrap.addEventListener('change', function (e) {
                if (e.target && e.target.type === 'checkbox') updateLabel();
            });
            if (searchEl) {
                searchEl.addEventListener('input', function () {
                    var q = (searchEl.value || '').trim().toLowerCase();
                    wrap.querySelectorAll('.ds-multiselect-item').forEach(function (row) {
                        var txt = (row.getAttribute('data-search') || row.textContent || '').toLowerCase();
                        row.classList.toggle('d-none', Boolean(q && txt.indexOf(q) === -1));
                    });
                });
            }
            updateLabel();
        });
    }
    document.addEventListener('DOMContentLoaded', initMultiSelectDropdowns);
    document.addEventListener('shown.bs.modal', initMultiSelectDropdowns);

    document.addEventListener('pointermove', function (e) {
        var btn = e.target && e.target.closest ? e.target.closest('.ds-glass-btn') : null;
        if (!btn) return;
        var rect = btn.getBoundingClientRect();
        btn.style.setProperty('--ds-mx', (e.clientX - rect.left) + 'px');
        btn.style.setProperty('--ds-my', (e.clientY - rect.top) + 'px');
    }, { passive: true });

    function initPwaBackButton() {
        var isStandalone = Boolean(
            window.navigator.standalone === true ||
            (window.matchMedia && window.matchMedia('(display-mode: standalone)').matches)
        );
        if (!isStandalone) return;
        document.documentElement.classList.add('ds-pwa-standalone');

        var buttons = document.querySelectorAll('[data-ds-pwa-back="1"]');
        if (!buttons.length) return;

        function normPath(p) {
            return (p || '/').replace(/\/+$/, '') || '/';
        }

        var currentPath = normPath(window.location.pathname);
        var hasHistory = window.history.length > 1;

        buttons.forEach(function (btn) {
            var homeUrl = btn.getAttribute('data-home-url') || '/';
            var homePath = normPath(homeUrl);
            var isHome = (currentPath === '/' || currentPath === homePath);

            if (isHome && !hasHistory) {
                btn.removeAttribute('data-pwa-back-visible');
                return;
            }
            btn.setAttribute('data-pwa-back-visible', '1');

            if (btn.dataset.dsPwaBackInit === '1') return;
            btn.dataset.dsPwaBackInit = '1';
            btn.addEventListener('click', function () {
                if (window.history.length > 1) {
                    var prevHref = window.location.href;
                    window.history.back();
                    setTimeout(function () {
                        if (window.location.href === prevHref && homeUrl) {
                            window.location.href = homeUrl;
                        }
                    }, 250);
                } else if (homeUrl) {
                    window.location.href = homeUrl;
                }
            });
        });
    }
    document.addEventListener('DOMContentLoaded', initPwaBackButton);

    /* === Central Design Studio Fullscreen Lightbox (DSLightbox) === */
    (function () {
        var items = [], idx = 0, zoomed = false, slideTimer = null;

        function getModal() {
            var m = document.getElementById('dsLightboxModal');
            if (m && m.parentElement !== document.body) document.body.appendChild(m);
            return m;
        }

        function stopSlideshow() {
            if (slideTimer) {
                clearInterval(slideTimer);
                slideTimer = null;
            }
            var pb = document.getElementById('dsLbPlayBtn');
            if (pb) pb.innerHTML = '<i class="bi bi-play-fill"></i>';
        }

        function setZoom(flag) {
            zoomed = !!flag;
            var wrap = document.getElementById('dsLbImgWrap');
            var btn = document.getElementById('dsLbZoomBtn');
            if (wrap) wrap.classList.toggle('ds-lb-zoomed', zoomed);
            if (btn) btn.innerHTML = zoomed ? '<i class="bi bi-zoom-out"></i>' : '<i class="bi bi-zoom-in"></i>';
        }

        function render() {
            if (!items.length) return;
            idx = (idx + items.length) % items.length;
            var cur = items[idx] || {};
            setZoom(false);
            var imgEl = document.getElementById('dsLbImg');
            var titleEl = document.getElementById('dsLbTitle');
            var cntEl = document.getElementById('dsLbCounter');
            var rawEl = document.getElementById('dsLbRawLink');
            var capEl = document.getElementById('dsLbCaption');
            var notesEl = document.getElementById('dsLbNotes');
            var creditEl = document.getElementById('dsLbCredit');
            var infoBar = document.getElementById('dsLbInfoBar');
            var prevBtn = document.getElementById('dsLbPrev');
            var nextBtn = document.getElementById('dsLbNext');
            var playBtn = document.getElementById('dsLbPlayBtn');
            var thumbsEl = document.getElementById('dsLbThumbs');

            if (imgEl) {
                imgEl.src = cur.src || cur.url || '';
                imgEl.alt = cur.title || cur.caption || '';
            }
            if (titleEl) titleEl.textContent = cur.title || cur.caption || 'Bild';
            if (cntEl) cntEl.textContent = (idx + 1) + ' / ' + items.length;
            if (rawEl) rawEl.href = cur.src || cur.url || '#';
            if (capEl) capEl.textContent = cur.caption || '';
            if (notesEl) notesEl.textContent = cur.notes || '';
            if (creditEl) {
                var cr = (cur.credit || '').trim();
                creditEl.textContent = cr ? ('© ' + cr) : '';
                creditEl.classList.toggle('d-none', !cr);
            }
            if (infoBar) infoBar.classList.toggle('d-none', !(cur.caption || cur.notes || cur.credit));

            var multi = items.length > 1;
            if (prevBtn) prevBtn.classList.toggle('d-none', !multi);
            if (nextBtn) nextBtn.classList.toggle('d-none', !multi);
            if (playBtn) playBtn.classList.toggle('d-none', !multi);

            if (thumbsEl) {
                thumbsEl.classList.toggle('d-none', !multi);
                if (multi) {
                    thumbsEl.innerHTML = '';
                    items.forEach(function (it, i) {
                        var t = document.createElement('img');
                        t.src = it.thumb || it.src || it.url || '';
                        t.alt = it.title || it.caption || '';
                        t.className = 'ds-lb-thumb' + (i === idx ? ' active' : '');
                        t.addEventListener('click', function () {
                            stopSlideshow();
                            idx = i;
                            render();
                        });
                        thumbsEl.appendChild(t);
                    });
                }
            }
        }

        function openList(list, startIndex) {
            if (!Array.isArray(list) || !list.length) return;
            var modal = getModal();
            if (!modal) return;
            items = list;
            idx = Math.max(0, Math.min(parseInt(startIndex || 0, 10) || 0, items.length - 1));
            stopSlideshow();
            render();
            if (typeof bootstrap !== 'undefined' && bootstrap.Modal) {
                bootstrap.Modal.getOrCreateInstance(modal).show();
            }
        }

        function openFromTrigger(el) {
            if (!el) return;
            var holder = el.closest('[data-ds-photos]');
            if (holder) {
                try {
                    var directList = JSON.parse(holder.getAttribute('data-ds-photos') || '[]').filter(function (x) { return x && (x.src || x.url); });
                    if (directList.length) {
                        var startIdx = parseInt(el.getAttribute('data-ds-idx') || el.getAttribute('data-gal-idx') || '0', 10) || 0;
                        openList(directList, startIdx);
                        return;
                    }
                } catch (e) {}
            }
            var grp = el.getAttribute('data-gal-group');
            var nodes = grp ? document.querySelectorAll('[data-gal-group="' + grp + '"]') : [el];
            var list = Array.from(nodes).map(function (n) {
                var img = n.tagName === 'IMG' ? n : n.querySelector('img');
                return {
                    src: n.getAttribute('data-gal-src') || (img ? img.src : ''),
                    thumb: img ? img.src : (n.getAttribute('data-gal-src') || ''),
                    title: n.getAttribute('data-gal-title') || n.getAttribute('data-gal-caption') || '',
                    caption: n.getAttribute('data-gal-caption') || '',
                    notes: n.getAttribute('data-gal-notes') || ''
                };
            });
            openList(list, parseInt(el.getAttribute('data-gal-idx') || '0', 10) || 0);
        }

        function toggleFullscreen() {
            var modal = getModal();
            if (!modal) return;
            if (!document.fullscreenElement) {
                if (modal.requestFullscreen) modal.requestFullscreen().catch(function () {});
            } else if (document.exitFullscreen) {
                document.exitFullscreen().catch(function () {});
            }
        }

        function toggleSlideshow() {
            var pb = document.getElementById('dsLbPlayBtn');
            if (slideTimer) {
                stopSlideshow();
            } else if (items.length > 1) {
                slideTimer = setInterval(function () { idx++; render(); }, 4000);
                if (pb) pb.innerHTML = '<i class="bi bi-pause-fill"></i>';
            }
        }

        document.addEventListener('DOMContentLoaded', function () {
            var modal = getModal();
            if (!modal) return;
            var prev = document.getElementById('dsLbPrev');
            var next = document.getElementById('dsLbNext');
            var zoomBtn = document.getElementById('dsLbZoomBtn');
            var fsBtn = document.getElementById('dsLbFsBtn');
            var playBtn = document.getElementById('dsLbPlayBtn');
            var imgEl = document.getElementById('dsLbImg');
            var stage = document.getElementById('dsLbStage');

            if (prev) prev.addEventListener('click', function () { stopSlideshow(); idx--; render(); });
            if (next) next.addEventListener('click', function () { stopSlideshow(); idx++; render(); });
            if (zoomBtn) zoomBtn.addEventListener('click', function () { setZoom(!zoomed); });
            if (imgEl) imgEl.addEventListener('click', function () { setZoom(!zoomed); });
            if (fsBtn) fsBtn.addEventListener('click', toggleFullscreen);
            if (playBtn) playBtn.addEventListener('click', toggleSlideshow);

            modal.addEventListener('hidden.bs.modal', function () {
                stopSlideshow();
                setZoom(false);
                if (document.fullscreenElement && document.exitFullscreen) {
                    document.exitFullscreen().catch(function () {});
                }
            });

            var sx = null;
            if (stage) {
                stage.addEventListener('touchstart', function (e) {
                    if (e.touches && e.touches.length === 1) sx = e.touches[0].clientX;
                }, { passive: true });
                stage.addEventListener('touchend', function (e) {
                    if (sx === null || zoomed || !e.changedTouches || !e.changedTouches.length) return;
                    var dx = e.changedTouches[0].clientX - sx;
                    sx = null;
                    if (Math.abs(dx) > 45) {
                        stopSlideshow();
                        idx += (dx > 0 ? -1 : 1);
                        render();
                    }
                }, { passive: true });
            }

            document.addEventListener('keydown', function (e) {
                if (!modal.classList.contains('show')) return;
                if (e.key === 'ArrowLeft') { stopSlideshow(); idx--; render(); }
                else if (e.key === 'ArrowRight') { stopSlideshow(); idx++; render(); }
                else if (e.key.toLowerCase() === 'f') { toggleFullscreen(); }
                else if (e.key === ' ') { e.preventDefault(); toggleSlideshow(); }
                else if (e.key === '+' || e.key === '=') { setZoom(true); }
                else if (e.key === '-') { setZoom(false); }
            });
        });

        window.DSLightbox = { open: openList, openFromTrigger: openFromTrigger };
    })();

    // Smart Sticky Top Navbar + Elegant Scroll-to-Top Button (App & Web)
    (function initSmartStickyAndScrollTop() {
        document.addEventListener('DOMContentLoaded', function () {
            var nav = document.querySelector('.app-navbar');
            var topBtn = document.getElementById('dsScrollTopBtn');
            var lastY = window.scrollY || 0;
            var ticking = false;

            function isNavMenuOpen() {
                return Boolean(nav && nav.querySelector('.navbar-collapse.show'));
            }

            if (nav) {
                var navCollapse = nav.querySelector('.navbar-collapse');
                function setMobileMenuOpenState(open) {
                    var active = Boolean(open && window.innerWidth < 992);
                    nav.classList.toggle('ds-mobile-menu-open', active);
                    document.body.classList.toggle('ds-mobile-nav-open', active);
                    if (active) {
                        nav.classList.remove('ds-nav-hidden');
                    }
                }
                if (navCollapse) {
                    navCollapse.addEventListener('show.bs.collapse', function () { setMobileMenuOpenState(true); });
                    navCollapse.addEventListener('shown.bs.collapse', function () { setMobileMenuOpenState(true); });
                    navCollapse.addEventListener('hide.bs.collapse', function () { setMobileMenuOpenState(false); });
                    navCollapse.addEventListener('hidden.bs.collapse', function () { setMobileMenuOpenState(false); });
                }
                window.addEventListener('resize', function () {
                    if (window.innerWidth >= 992) {
                        setMobileMenuOpenState(false);
                    }
                });
            }

            function onScrollFrame() {
                ticking = false;
                var y = window.scrollY || 0;
                var delta = y - lastY;
                var mode = document.body.getAttribute('data-sticky-mode') || 'smart';
                var isSidebar = document.body.getAttribute('data-menu-layout') === 'sidebar';

                if (nav && !isSidebar && mode !== 'off') {
                    nav.classList.toggle('ds-nav-scrolled', y > 12);
                    if (mode === 'smart' && window.innerWidth < 992) {
                        if (isNavMenuOpen() || y <= 72) {
                            nav.classList.remove('ds-nav-hidden');
                        } else if (delta > 8) {
                            nav.classList.add('ds-nav-hidden');
                        } else if (delta < -6) {
                            nav.classList.remove('ds-nav-hidden');
                        }
                    } else {
                        nav.classList.remove('ds-nav-hidden');
                    }
                }

                if (topBtn) {
                    var threshold = Math.max(700, Math.round(window.innerHeight * 1.3));
                    topBtn.classList.toggle('is-visible', y > threshold);
                }
                lastY = y;
            }

            window.addEventListener('scroll', function () {
                if (!ticking) {
                    ticking = true;
                    window.requestAnimationFrame(onScrollFrame);
                }
            }, { passive: true });

            if (topBtn) {
                topBtn.addEventListener('click', function () {
                    var reduced = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
                    window.scrollTo({ top: 0, behavior: reduced ? 'auto' : 'smooth' });
                });
            }
            onScrollFrame();
        });
    })();

    // Full-card click/tap navigation with iOS Safari & touch scroll protection
    (function () {
        if (window.__dsCardHrefBound) return;
        window.__dsCardHrefBound = true;

        var INTERACTIVE = 'a, button, input, select, textarea, label, form, summary, details, [role="button"], [data-bs-toggle], [data-ds-lightbox], [onclick], [data-no-card-nav]';
        var startX = 0;
        var startY = 0;
        var moved = false;

        function isSafeCardUrl(raw) {
            if (!raw) return false;
            var u = String(raw).trim();
            if (!u || u === '#') return false;
            if (/^\s*(javascript|data|vbscript):/i.test(u)) return false;
            return true;
        }

        function hasTextSelection() {
            if (!window.getSelection) return false;
            var sel = window.getSelection();
            return !!(sel && sel.toString && sel.toString().trim().length > 0);
        }

        document.addEventListener('touchstart', function (ev) {
            var t = ev.touches && ev.touches[0];
            if (!t) return;
            startX = t.clientX;
            startY = t.clientY;
            moved = false;
        }, { passive: true });

        document.addEventListener('touchmove', function (ev) {
            if (moved) return;
            var t = ev.touches && ev.touches[0];
            if (!t) return;
            if (Math.abs(t.clientX - startX) > 10 || Math.abs(t.clientY - startY) > 10) {
                moved = true;
            }
        }, { passive: true });

        document.addEventListener('pointerdown', function (ev) {
            startX = ev.clientX;
            startY = ev.clientY;
            moved = false;
        }, { passive: true });

        document.addEventListener('pointermove', function (ev) {
            if (moved || ev.pointerType === 'mouse') return;
            if (Math.abs(ev.clientX - startX) > 10 || Math.abs(ev.clientY - startY) > 10) {
                moved = true;
            }
        }, { passive: true });

        document.addEventListener('click', function (ev) {
            if (moved) {
                moved = false;
                return;
            }
            var card = ev.target && ev.target.closest ? ev.target.closest('[data-card-href]') : null;
            if (!card) return;
            var hit = ev.target.closest(INTERACTIVE);
            if (hit && hit !== card && card.contains(hit)) return;
            if (hasTextSelection()) return;
            var url = card.getAttribute('data-card-href');
            if (!isSafeCardUrl(url)) return;
            if (ev.metaKey || ev.ctrlKey || ev.shiftKey) {
                window.open(url, '_blank', 'noopener');
                return;
            }
            window.location.href = url;
        });

        document.addEventListener('auxclick', function (ev) {
            if (ev.button !== 1) return;
            var card = ev.target && ev.target.closest ? ev.target.closest('[data-card-href]') : null;
            if (!card) return;
            var hit = ev.target.closest(INTERACTIVE);
            if (hit && hit !== card && card.contains(hit)) return;
            var url = card.getAttribute('data-card-href');
            if (!isSafeCardUrl(url)) return;
            ev.preventDefault();
            window.open(url, '_blank', 'noopener');
        });

        document.addEventListener('keydown', function (ev) {
            if (ev.key !== 'Enter') return;
            var card = ev.target;
            if (!card || !card.hasAttribute || !card.hasAttribute('data-card-href')) return;
            var url = card.getAttribute('data-card-href');
            if (!isSafeCardUrl(url)) return;
            ev.preventDefault();
            window.location.href = url;
        });
    })();
})();
