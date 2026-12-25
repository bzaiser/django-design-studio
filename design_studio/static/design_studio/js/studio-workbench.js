/* django-design-studio: Interactive Live Preview Workbench & Pinned UI Token Engine */
(function () {
    'use strict';

    var MOODS = {
        modern:    { s: 70, l: 50, bg: '#f4f6f9', dark: false, shift: 0.06, surface: 'tinted', svg: 'topography', font: 'sans' },
        dualtone:  { s: 78, l: 52, bg: '#f4f6f9', dark: false, shift: 0.00, dual: true, surface: 'tinted', svg: 'curves', font: 'sans' },
        serioes:   { s: 42, l: 45, bg: '#f1f5f9', dark: false, shift: 0.10, surface: 'glass', svg: 'grid', font: 'serif' },
        dunkel:    { s: 65, l: 52, bg: '#0f172a', dark: true,  shift: 0.08, surface: 'glass', svg: 'grid', font: 'tech' },
        brutalism: { s: 92, l: 56, bg: '#050505', dark: true,  shift: 0.00, brutal: true, surface: 'brutal', svg: 'brutal_grid', font: 'mono' },
        wellness:  { s: 36, l: 74, bg: '#f6f7f4', dark: false, shift: 0.18, surface: 'tinted', svg: 'topography', font: 'rounded' },
        ecofuture: { s: 88, l: 52, bg: '#141d18', dark: true,  shift: 0.05, eco: true, surface: 'tinted', svg: 'curves', font: 'tech' },
        moody:     { s: 58, l: 36, bg: '#16131c', dark: true,  shift: 0.12, surface: 'tinted', svg: 'aura', font: 'tech' },
        fancy:     { s: 65, l: 68, bg: '#f8f5fc', dark: false, shift: 0.12, surface: 'tinted', svg: 'aura', font: 'rounded' },
        vintage:   { s: 48, l: 54, bg: '#f5f0e6', dark: false, shift: 0.25, warm: true, surface: 'tinted', svg: 'aura', font: 'serif' },
        knallbunt: { s: 95, l: 52, bg: '#f4f6f9', dark: false, shift: 0.02, surface: 'solid', svg: 'curves', font: 'rounded' },
        neon:      { s: 100,l: 55, bg: '#090a0f', dark: true,  shift: 0.00, glow: true, surface: 'tinted', svg: 'curves', font: 'tech' },
        duester:   { s: 35, l: 38, bg: '#111317', dark: true,  shift: 0.15, surface: 'glass', svg: 'aura', font: 'tech' },
        earth:     { s: 32, l: 48, bg: '#ede6dc', dark: false, shift: 0.15, earth: true, surface: 'tinted', svg: 'topography', font: 'serif' },
        monochrom: { s: 55, l: 50, bg: '#f4f6f9', dark: false, shift: 0.88, surface: 'glass', svg: 'grid', font: 'sans' },
        grayscale: { s: 0,  l: 50, bg: '#efefef', dark: false, shift: 0.00, surface: 'glass', svg: 'grid', font: 'sans' },
        liquid_light:    { s: 68, l: 48, bg: '#e7ecf0', dark: false, shift: 0.06, surface: 'liquid', svg: 'topography', font: 'sans', scale: 'normal' },
        liquid_dark:     { s: 72, l: 52, bg: '#0b0d11', dark: true,  shift: 0.06, surface: 'liquid', svg: 'grid', font: 'tech', scale: 'normal' },
        cockpit_compact: { s: 70, l: 50, bg: '#0f172a', dark: true,  shift: 0.08, surface: 'liquid', svg: 'grid', font: 'tech', scale: 'compact' },
        editorial_air:   { s: 50, l: 52, bg: '#f8fafc', dark: false, shift: 0.12, surface: 'tinted', svg: 'aura', font: 'serif', scale: 'comfortable' }
    };

    var STATES_DEF = [
        { index: 1, n: 'OK / Ampel Grün (Success)', h: 142, t: '✓ Stabil', side: 1 },
        { index: 2, n: 'Positiv / Info (Info)', h: 185, t: 'ℹ Info', side: 1 },
        { index: 3, n: 'Mittel / Achtung (Warning)', h: 43, t: '⚠ Achtung', side: 2 },
        { index: 4, n: 'Warnung', h: 26, t: '⚡ Warnung', side: 2 },
        { index: 5, n: 'Schlecht / Negativ (Danger)', h: 4, t: '✕ Fehler', side: 2 },
        { index: 6, n: 'Gefahr / Kritisch', h: 338, t: '🛑 Gefahr', side: 2 },
        { index: 7, n: 'Neutral / Inaktiv (Secondary)', h: null, t: '• Inaktiv', side: 0 },
        { index: 8, n: 'Fokus / Highlight', h: 272, t: '★ Fokus', side: 1 }
    ];

    var SVG_MAP = {
        topography: '<svg viewBox="0 0 800 400" width="100%" height="100%" preserveAspectRatio="xMidYMid slice" xmlns="http://www.w3.org/2000/svg"><defs><radialGradient id="dsPvTopA" cx="20%" cy="20%" r="55%"><stop offset="0%" stop-color="var(--app-primary)" stop-opacity="0.24"/><stop offset="100%" stop-color="var(--app-primary)" stop-opacity="0"/></radialGradient><radialGradient id="dsPvTopB" cx="85%" cy="80%" r="55%"><stop offset="0%" stop-color="var(--theme-state-8, var(--app-primary))" stop-opacity="0.20"/><stop offset="100%" stop-color="var(--theme-state-8, var(--app-primary))" stop-opacity="0"/></radialGradient></defs><rect width="800" height="400" fill="url(#dsPvTopA)"/><rect width="800" height="400" fill="url(#dsPvTopB)"/><g fill="none" stroke="var(--app-primary)" stroke-width="1.3" opacity="0.20"><path d="M-30,90 C180,20 420,190 830,80"/><path d="M-30,140 C200,70 440,240 830,130"/><path d="M-30,280 C220,200 500,360 830,250"/></g></svg>',
        grid: '<svg viewBox="0 0 800 400" width="100%" height="100%" preserveAspectRatio="xMidYMid slice" xmlns="http://www.w3.org/2000/svg"><defs><pattern id="dsPvGrid" width="45" height="45" patternUnits="userSpaceOnUse"><path d="M 45 0 L 0 0 0 45" fill="none" stroke="var(--app-primary)" stroke-width="0.7" opacity="0.18"/><path d="M -3 0 L 3 0 M 0 -3 L 0 3" stroke="var(--app-primary)" stroke-width="1.2" opacity="0.32"/></pattern></defs><rect width="800" height="400" fill="url(#dsPvGrid)"/></svg>',
        curves: '<svg viewBox="0 0 800 400" width="100%" height="100%" preserveAspectRatio="xMidYMid slice" xmlns="http://www.w3.org/2000/svg"><defs><linearGradient id="dsPvCurve" x1="0%" y1="100%" x2="100%" y2="0%"><stop offset="0%" stop-color="var(--app-primary)" stop-opacity="0.24"/><stop offset="100%" stop-color="var(--app-primary)" stop-opacity="0.03"/></linearGradient></defs><path d="M 0 400 Q 360 360 800 40 L 800 400 Z" fill="url(#dsPvCurve)"/><path d="M 0 400 Q 420 370 800 130" fill="none" stroke="var(--app-primary)" stroke-width="1.5" opacity="0.28"/></svg>',
        aura: '<svg viewBox="0 0 800 400" width="100%" height="100%" preserveAspectRatio="xMidYMid slice" xmlns="http://www.w3.org/2000/svg"><defs><radialGradient id="dsPvAuraA" cx="25%" cy="30%" r="55%"><stop offset="0%" stop-color="var(--app-primary)" stop-opacity="0.28"/><stop offset="100%" stop-color="var(--app-primary)" stop-opacity="0"/></radialGradient><radialGradient id="dsPvAuraB" cx="78%" cy="75%" r="55%"><stop offset="0%" stop-color="var(--theme-state-8, var(--app-primary))" stop-opacity="0.24"/><stop offset="100%" stop-color="var(--theme-state-8, var(--app-primary))" stop-opacity="0"/></radialGradient></defs><rect width="800" height="400" fill="url(#dsPvAuraA)"/><rect width="800" height="400" fill="url(#dsPvAuraB)"/></svg>',
        brutal_grid: '<svg viewBox="0 0 800 400" width="100%" height="100%" preserveAspectRatio="xMidYMid slice" xmlns="http://www.w3.org/2000/svg"><defs><pattern id="dsPvBrutal" width="32" height="32" patternUnits="userSpaceOnUse"><path d="M 32 0 L 0 0 0 32" fill="none" stroke="var(--app-primary)" stroke-width="1" opacity="0.18"/></pattern></defs><rect width="800" height="400" fill="url(#dsPvBrutal)"/></svg>',
        none: ''
    };

    function cleanHex(val) {
        if (typeof val !== 'string') return '';
        var s = val.trim();
        if (s.charAt(0) !== '#') return '';
        var body = s.slice(1);
        if (/^[0-9a-fA-F]{3}$/.test(body)) {
            body = body[0] + body[0] + body[1] + body[1] + body[2] + body[2];
        }
        if (/^[0-9a-fA-F]{6}$/.test(body)) return '#' + body.toUpperCase();
        return '';
    }

    function hexToHsl(hex) {
        var hx = cleanHex(hex) || '#3B82F6';
        var r = parseInt(hx.slice(1, 3), 16) / 255;
        var g = parseInt(hx.slice(3, 5), 16) / 255;
        var b = parseInt(hx.slice(5, 7), 16) / 255;
        var mx = Math.max(r, g, b), mn = Math.min(r, g, b);
        var h = 0, s = 0, l = (mx + mn) / 2;
        if (mx !== mn) {
            var d = mx - mn;
            s = l > 0.5 ? d / (2 - mx - mn) : d / (mx + mn);
            h = mx === r ? (g - b) / d + (g < b ? 6 : 0) : (mx === g ? (b - r) / d + 2 : (r - g) / d + 4);
            h *= 60;
        }
        return { h: Math.round(h) % 360, s: Math.round(s * 100), l: Math.round(l * 100) };
    }

    function hslToHex(h, s, l) {
        h = ((h % 360) + 360) % 360;
        s = Math.max(0, Math.min(100, s));
        l = Math.max(0, Math.min(100, l));
        var ln = l / 100;
        var a = s * Math.min(ln, 1 - ln) / 100;
        var f = function (n) {
            var k = (n + h / 30) % 12;
            return Math.round(255 * (ln - a * Math.max(Math.min(k - 3, 9 - k, 1), -1))).toString(16).padStart(2, '0');
        };
        return ('#' + f(0) + f(8) + f(4)).toUpperCase();
    }

    function contrastTxt(hex, mode) {
        var hx = cleanHex(hex) || '#0D6EFD';
        var cW = contrastRatio('#FFFFFF', hx);
        var cD = contrastRatio('#1E293B', hx);
        if (mode === 'strict') return cW >= cD ? '#FFFFFF' : '#1E293B';
        if (mode === 'prefer_white') return cW >= 1.9 ? '#FFFFFF' : '#1E293B';
        return cW >= 2.4 ? '#FFFFFF' : '#1E293B';
    }

    function relativeLuminance(hex) {
        var hx = cleanHex(hex) || '#000000';
        var ch = [
            parseInt(hx.slice(1, 3), 16) / 255,
            parseInt(hx.slice(3, 5), 16) / 255,
            parseInt(hx.slice(5, 7), 16) / 255
        ].map(function (c) {
            return c <= 0.03928 ? c / 12.92 : Math.pow((c + 0.055) / 1.055, 2.4);
        });
        return 0.2126 * ch[0] + 0.7152 * ch[1] + 0.0722 * ch[2];
    }

    function contrastRatio(hex1, hex2) {
        var l1 = relativeLuminance(hex1);
        var l2 = relativeLuminance(hex2);
        var hi = Math.max(l1, l2), lo = Math.min(l1, l2);
        return (hi + 0.05) / (lo + 0.05);
    }

    function ensureMinContrast(fgHex, bgHex, isDark, minRatio) {
        var fg = cleanHex(fgHex) || (isDark ? '#60A5FA' : '#1D4ED8');
        var bg = cleanHex(bgHex) || (isDark ? '#0F172A' : '#F4F6F9');
        if (contrastRatio(fg, bg) >= minRatio) return fg;
        var hsl = hexToHsl(fg);
        var l = hsl.l;
        var step = isDark ? 4 : -4;
        for (var i = 0; i < 20; i++) {
            l = Math.max(12, Math.min(92, l + step));
            var cand = hslToHex(hsl.h, hsl.s, l);
            if (contrastRatio(cand, bg) >= minRatio) return cand;
            if (l === 12 || l === 92) break;
        }
        return hslToHex(hsl.h, hsl.s, l);
    }

    function hexToRgbCsv(hex) {
        var hx = cleanHex(hex) || '#0D6EFD';
        return parseInt(hx.slice(1, 3), 16) + ', ' + parseInt(hx.slice(3, 5), 16) + ', ' + parseInt(hx.slice(5, 7), 16);
    }

    function initWorkbench() {
        var uiTokensInput = document.getElementById('dsUiTokensInput');
        if (!uiTokensInput) return;

        var uiTokens = { light: {}, dark: {} };
        try {
            var parsed = JSON.parse(uiTokensInput.value || '{}');
            if (parsed && typeof parsed === 'object') {
                if (parsed.light && typeof parsed.light === 'object') uiTokens.light = parsed.light;
                if (parsed.dark && typeof parsed.dark === 'object') uiTokens.dark = parsed.dark;
            }
        } catch (e) {
            uiTokens = { light: {}, dark: {} };
        }

        var currentMode = 'light';
        var filterPinnedOnly = false;
        var activePickerState = null;

        function persistUiTokens() {
            uiTokensInput.value = JSON.stringify(uiTokens);
        }

        function setContrastBadge(elId, fgHex, bgHex, labelPrefix, minRatio) {
            var el = document.getElementById(elId);
            if (!el) return;
            var thresh = minRatio || 4.5;
            var ratio = contrastRatio(fgHex, bgHex);
            var ok = ratio >= thresh;
            el.className = 'ds-contrast-badge ' + (ok ? 'pass' : 'warn');
            el.textContent = (labelPrefix ? labelPrefix + ' ' : '') + ratio.toFixed(1) + ':1 ' + (ok ? (thresh < 4.5 ? 'OK ✓' : 'AA ✓') : '⚠');
            el.title = ok
                ? 'Guter Kontrast (' + ratio.toFixed(2) + ':1)'
                : 'Niedriger Kontrast (' + ratio.toFixed(2) + ':1 — empfohlen ≥ 4.5:1)';
        }

        function switchWorkbenchTab(tabKey) {
            document.querySelectorAll('.ds-workbench-tab-btn').forEach(function (btn) {
                btn.classList.toggle('active', btn.dataset.dsTab === tabKey);
            });
            document.querySelectorAll('.ds-workbench-pane').forEach(function (pane) {
                pane.classList.toggle('d-none', pane.dataset.dsPane !== tabKey);
            });
        }

        document.querySelectorAll('.ds-workbench-tab-btn').forEach(function (btn) {
            btn.addEventListener('click', function () {
                switchWorkbenchTab(btn.dataset.dsTab);
            });
        });

        function applyDsLivePreview() {
            var c1El = document.getElementById('dsC1');
            var c2El = document.getElementById('dsC2');
            var moodEl = document.getElementById('dsMood');
            var bgModeEl = document.getElementById('dsBgMode');
            var bgCustomEl = document.getElementById('dsBgCustom');
            var surfEl = document.getElementById('dsCardSurface');
            var svgEl = document.getElementById('dsBgSvg');
            if (!c1El || !c2El || !moodEl) return;

            var c1 = c1El.value;
            var c2 = c2El.value;
            var moodKey = moodEl.value || 'modern';
            var bgMode = bgModeEl ? bgModeEl.value : 'auto';
            var m = MOODS[moodKey] || MOODS.modern;

            var pageBg = m.bg;
            var isDark = !!m.dark;
            if (bgMode === 'light') { pageBg = '#F4F6F9'; isDark = false; }
            else if (bgMode === 'dark') { pageBg = '#0F172A'; isDark = true; }
            else if (bgMode === 'custom' && bgCustomEl) {
                pageBg = bgCustomEl.value;
                isDark = hexToHsl(pageBg).l < 50;
            }

            currentMode = isDark ? 'dark' : 'light';
            var modePins = uiTokens[currentMode] || {};
            if (modePins.page_bg) pageBg = modePins.page_bg;

            var gStart = moodKey === 'grayscale' ? '#333333' : c1;
            var gEnd = moodKey === 'grayscale' ? '#888888' : c2;
            var primary = moodKey === 'grayscale' ? '#555555' : c1;
            var base1 = hexToHsl(c1);
            var primaryHsl = hexToHsl(primary);
            var rawAccentFg = isDark
                ? hslToHex(primaryHsl.h, moodKey === 'grayscale' ? 0 : Math.max(35, primaryHsl.s), Math.max(66, primaryHsl.l))
                : hslToHex(primaryHsl.h, primaryHsl.s, Math.min(44, primaryHsl.l));
            var accentFg = ensureMinContrast(rawAccentFg, pageBg, isDark, 4.5);

            var autoText = isDark ? '#F8FAFC' : '#1E293B';
            var autoBorder = isDark ? '#334155' : '#DEE2E6';
            var autoTableBodyBg = bgMode !== 'custom'
                ? hslToHex(base1.h, Math.min(18, m.s), isDark ? 11 : 99)
                : pageBg;

            var thInput = document.getElementById('dsTableHeaderInput');
            var legacyTh = thInput ? cleanHex(thInput.value || '') : '';
            var autoThBg = legacyTh || gStart;

            var contrastModeEl = document.getElementById('dsContrastMode');
            var contrastMode = (contrastModeEl && contrastModeEl.value) ? contrastModeEl.value : 'balanced';
            var resolvedBtnBg = modePins.btn_primary_bg || primary;
            var resolvedBtnStyle = modePins.btn_primary_style
                ? modePins.btn_primary_style
                : (modePins.btn_primary_bg ? 'solid' : 'gradient');
            var btnBgHsl = hexToHsl(resolvedBtnBg);
            var autoBtnHover = hslToHex(
                btnBgHsl.h,
                btnBgHsl.s,
                isDark ? Math.min(82, btnBgHsl.l + 8) : Math.max(18, btnBgHsl.l - 8)
            );
            var resolvedBtnText = modePins.btn_primary_text || contrastTxt(resolvedBtnBg, contrastMode);
            var resolvedBtnHover = modePins.btn_primary_hover_bg || autoBtnHover;

            var resolvedText = modePins.text_color || autoText;
            var resolvedHeading = modePins.heading_color || resolvedText;
            var resolvedMuted = modePins.muted_text_color || (isDark ? '#94A3B8' : '#475569');
            var resolvedLink = modePins.link_color || accentFg;
            var linkHsl = hexToHsl(resolvedLink);
            var autoLinkHover = hslToHex(
                linkHsl.h,
                linkHsl.s,
                isDark ? Math.min(90, linkHsl.l + 10) : Math.max(14, linkHsl.l - 10)
            );
            var resolvedLinkHover = modePins.link_hover_color || autoLinkHover;
            var resolvedLinkUnderline = modePins.link_underline || 'hover';

            var resolvedCardBg = modePins.card_bg || pageBg;
            var resolvedCardBorder = modePins.card_border || autoBorder;
            var resolvedThBg = modePins.table_header_bg || autoThBg;
            var resolvedThText = modePins.table_header_text || contrastTxt(resolvedThBg);
            var resolvedInputBg = modePins.input_bg || autoTableBodyBg;
            var resolvedInputBorder = modePins.input_border || resolvedCardBorder;
            var resolvedInputFocus = modePins.input_focus_color || primary;
            var resolvedInputDisBg = modePins.input_disabled_bg || (isDark ? '#0F172A' : '#E9ECEF');

            var resolvedCtrlActive = modePins.control_active_bg || primary;
            var resolvedCtrlPassBg = modePins.control_passive_bg || (isDark ? '#334155' : '#CBD5E1');
            var resolvedCtrlPassBorder = modePins.control_passive_border || (isDark ? '#475569' : '#94A3B8');

            var resolvedBtnSecText = modePins.btn_secondary_text || resolvedText;
            var resolvedBtnSecBorder = modePins.btn_secondary_border || (isDark ? '#64748B' : '#94A3B8');
            var resolvedBtnDisBg = modePins.btn_disabled_bg || (isDark ? '#1E293B' : '#E2E8F0');
            var resolvedBtnDisText = modePins.btn_disabled_text || (isDark ? '#94A3B8' : '#64748B');

            var resolvedTabActiveBg = modePins.tab_active_bg || resolvedCardBg;
            var resolvedTabActiveAccent = modePins.tab_active_accent || primary;
            var resolvedTabActiveText = modePins.tab_active_text || (
                (modePins.tab_active_bg && contrastRatio(accentFg, resolvedTabActiveBg) < 4.5)
                    ? contrastTxt(resolvedTabActiveBg)
                    : ensureMinContrast(accentFg, resolvedTabActiveBg, isDark, 4.5)
            );
            var resolvedTabPassiveBg = modePins.tab_passive_bg || (isDark ? '#1E293B' : '#E8EEF5');
            var resolvedTabPassiveText = modePins.tab_passive_text || resolvedMuted;
            var resolvedTabPassiveBorder = modePins.tab_passive_border || resolvedCardBorder;
            var resolvedTabHoverBg = modePins.tab_hover_bg || (isDark ? '#293548' : '#DCE6F2');
            var resolvedTabHoverText = modePins.tab_hover_text || resolvedLink;

            var resolvedDropdownBg = modePins.dropdown_bg || (isDark ? '#132238' : '#F4F8FC');
            var resolvedDropdownText = modePins.dropdown_text || resolvedText;
            var resolvedDropdownBorder = modePins.dropdown_border || resolvedCardBorder;
            var resolvedDropdownHoverBg = modePins.dropdown_hover_bg || (isDark ? '#1F3556' : '#DCE8F7');
            var resolvedFilterPillBg = modePins.filter_pill_bg || (isDark ? '#16263E' : '#EEF4FB');
            var resolvedFilterPillBorder = modePins.filter_pill_border || resolvedCardBorder;

            var resolved = {
                btn_primary_style: resolvedBtnStyle,
                btn_primary_bg: resolvedBtnBg,
                btn_primary_text: resolvedBtnText,
                btn_primary_hover_bg: resolvedBtnHover,
                btn_secondary_text: resolvedBtnSecText,
                btn_secondary_border: resolvedBtnSecBorder,
                btn_disabled_bg: resolvedBtnDisBg,
                btn_disabled_text: resolvedBtnDisText,
                link_color: resolvedLink,
                link_hover_color: resolvedLinkHover,
                link_underline: resolvedLinkUnderline,
                heading_color: resolvedHeading,
                text_color: resolvedText,
                muted_text_color: resolvedMuted,
                control_active_bg: resolvedCtrlActive,
                control_passive_bg: resolvedCtrlPassBg,
                control_passive_border: resolvedCtrlPassBorder,
                input_bg: resolvedInputBg,
                input_border: resolvedInputBorder,
                input_focus_color: resolvedInputFocus,
                input_disabled_bg: resolvedInputDisBg,
                tab_active_bg: resolvedTabActiveBg,
                tab_active_text: resolvedTabActiveText,
                tab_active_accent: resolvedTabActiveAccent,
                tab_passive_bg: resolvedTabPassiveBg,
                tab_passive_text: resolvedTabPassiveText,
                tab_passive_border: resolvedTabPassiveBorder,
                tab_hover_bg: resolvedTabHoverBg,
                tab_hover_text: resolvedTabHoverText,
                page_bg: pageBg,
                card_bg: resolvedCardBg,
                card_border: resolvedCardBorder,
                table_header_bg: resolvedThBg,
                table_header_text: resolvedThText,
                dropdown_bg: resolvedDropdownBg,
                dropdown_text: resolvedDropdownText,
                dropdown_border: resolvedDropdownBorder,
                dropdown_hover_bg: resolvedDropdownHoverBg,
                filter_pill_bg: resolvedFilterPillBg,
                filter_pill_border: resolvedFilterPillBorder
            };

            var root = document.documentElement;
            root.setAttribute('data-bs-theme', isDark ? 'dark' : 'light');
            var gradCss = (function () {
                var gTypeEl = document.getElementById('dsGradType');
                var gSpaceEl = document.getElementById('dsGradSpace');
                var gHueEl = document.getElementById('dsGradHueMode');
                var gAngleEl = document.getElementById('dsGradAngle');
                var gShapeEl = document.getElementById('dsGradRadialShape');
                var gUseC3El = document.getElementById('dsGradUseC3');
                var gC3El = document.getElementById('dsC3');
                var gMidPosEl = document.getElementById('dsGradMidPos');

                var gType = gTypeEl ? gTypeEl.value : 'linear';
                var gSpace = gSpaceEl ? gSpaceEl.value : 'oklch';
                var gHue = gHueEl ? gHueEl.value : 'shorter';
                var gAngle = gAngleEl ? parseInt(gAngleEl.value || '135', 10) : 135;
                var gShape = gShapeEl ? gShapeEl.value : 'circle at center';
                var useC3 = !!(gUseC3El && gUseC3El.checked);
                var gMid = (gC3El && gC3El.value) ? gC3El.value : '#ec4899';
                var midPos = gMidPosEl ? parseInt(gMidPosEl.value || '50', 10) : 50;

                var angVal = document.getElementById('dsGradAngleVal');
                if (angVal) angVal.textContent = gAngle + '°';
                var midVal = document.getElementById('dsGradMidPosVal');
                if (midVal) midVal.textContent = midPos + '%';
                var angWrap = document.getElementById('dsGradAngleWrap');
                if (angWrap) angWrap.style.display = (gType === 'radial') ? 'none' : '';
                var radWrap = document.getElementById('dsGradRadialWrap');
                if (radWrap) radWrap.style.display = (gType === 'radial') ? '' : 'none';
                var hueWrap = document.getElementById('dsGradHueWrap');
                if (hueWrap) hueWrap.style.display = (gSpace === 'oklch') ? '' : 'none';
                var c3Ctrl = document.getElementById('dsGradC3Controls');
                if (c3Ctrl) {
                    c3Ctrl.style.opacity = useC3 ? '1' : '0.4';
                    c3Ctrl.style.pointerEvents = useC3 ? 'auto' : 'none';
                }

                var dir = gType === 'radial' ? gShape : (gType === 'conic' ? ('from ' + gAngle + 'deg') : (gAngle + 'deg'));
                var sp = gSpace === 'srgb' ? '' : (gSpace === 'oklch' && gHue === 'longer' ? ' in oklch longer hue' : (' in ' + gSpace));
                var stops = useC3 ? (gStart + ' 0%, ' + gMid + ' ' + midPos + '%, ' + gEnd + ' 100%') : (gStart + ' 0%, ' + gEnd + ' 100%');
                var css = gType + '-gradient(' + dir + sp + ', ' + stops + ')';
                var barEl = document.getElementById('dsGradPreviewBar');
                if (barEl) barEl.style.background = css;
                var outEl = document.getElementById('dsGradCssOut');
                if (outEl) outEl.textContent = css;
                return css;
            })();

            root.style.setProperty('--bs-primary', primary);
            root.style.setProperty('--bs-primary-rgb', hexToRgbCsv(primary));
            root.style.setProperty('--app-primary', primary);
            root.style.setProperty('--app-accent-fg', resolvedLink);
            root.style.setProperty('--app-gradient', gradCss);
            root.style.setProperty('--bs-body-bg', pageBg);
            root.style.setProperty('--bs-body-color', resolvedText);
            root.style.setProperty('--bs-heading-color', resolvedHeading);
            root.style.setProperty('--bs-secondary-color', resolvedMuted);
            root.style.setProperty('--app-card-bg', resolvedCardBg);
            root.style.setProperty('--app-card-color', resolvedText);
            root.style.setProperty('--app-table-header-bg', resolvedThBg);
            root.style.setProperty('--app-table-header-text', resolvedThText);
            root.style.setProperty('--app-table-body-bg', autoTableBodyBg);
            root.style.setProperty('--app-table-body-text', resolvedText);
            root.style.setProperty('--app-table-border-color', resolvedCardBorder);
            root.style.setProperty('--app-input-bg', resolvedInputBg);
            root.style.setProperty('--app-input-color', resolvedText);
            root.style.setProperty('--app-input-border', resolvedInputBorder);

            root.style.setProperty('--ds-btn-primary-bg', resolvedBtnBg);
            root.style.setProperty('--ds-btn-primary-fill', resolvedBtnStyle === 'solid' ? resolvedBtnBg : gradCss);
            root.style.setProperty('--ds-btn-primary-text', resolvedBtnText);
            root.style.setProperty('--ds-primary-contrast', contrastTxt(primary, contrastMode));
            root.style.setProperty('--ds-btn-primary-hover-bg', resolvedBtnHover);
            root.style.setProperty('--ds-btn-secondary-text', resolvedBtnSecText);
            root.style.setProperty('--ds-btn-secondary-border', resolvedBtnSecBorder);
            root.style.setProperty('--ds-btn-disabled-bg', resolvedBtnDisBg);
            root.style.setProperty('--ds-btn-disabled-text', resolvedBtnDisText);
            root.style.setProperty('--ds-link-color', resolvedLink);
            root.style.setProperty('--ds-link-hover-color', resolvedLinkHover);
            root.style.setProperty('--ds-link-decoration', resolvedLinkUnderline === 'always' ? 'underline' : 'none');
            root.style.setProperty('--ds-link-hover-decoration', resolvedLinkUnderline === 'none' ? 'none' : 'underline');
            root.style.setProperty('--bs-link-color', resolvedLink);
            root.style.setProperty('--bs-link-hover-color', resolvedLinkHover);
            root.style.setProperty('--ds-heading-color', resolvedHeading);
            root.style.setProperty('--ds-muted-color', resolvedMuted);
            root.style.setProperty('--ds-control-active-bg', resolvedCtrlActive);
            root.style.setProperty('--ds-control-passive-bg', resolvedCtrlPassBg);
            root.style.setProperty('--ds-control-passive-border', resolvedCtrlPassBorder);
            root.style.setProperty('--ds-input-focus', resolvedInputFocus);
            root.style.setProperty('--ds-input-disabled-bg', resolvedInputDisBg);
            root.style.setProperty('--ds-tab-active-bg', resolvedTabActiveBg);
            root.style.setProperty('--ds-tab-active-text', resolvedTabActiveText);
            root.style.setProperty('--ds-tab-active-accent', resolvedTabActiveAccent);
            root.style.setProperty('--ds-tab-passive-bg', resolvedTabPassiveBg);
            root.style.setProperty('--ds-tab-passive-text', resolvedTabPassiveText);
            root.style.setProperty('--ds-tab-passive-border', resolvedTabPassiveBorder);
            root.style.setProperty('--ds-tab-hover-bg', resolvedTabHoverBg);
            root.style.setProperty('--ds-tab-hover-text', resolvedTabHoverText);
            root.style.setProperty('--ds-tab-seamless-active-bg', modePins.tab_active_bg ? resolvedTabActiveBg : 'transparent');
            var _optVars = [
                ['dropdown_bg', '--ds-dropdown-bg', resolvedDropdownBg],
                ['dropdown_text', '--ds-dropdown-text', resolvedDropdownText],
                ['dropdown_border', '--ds-dropdown-border', resolvedDropdownBorder],
                ['dropdown_hover_bg', '--ds-dropdown-hover-bg', resolvedDropdownHoverBg],
                ['filter_pill_bg', '--ds-filter-pill-bg', resolvedFilterPillBg],
                ['filter_pill_border', '--ds-filter-pill-border', resolvedFilterPillBorder]
            ];
            _optVars.forEach(function (ov) {
                if (modePins[ov[0]]) { root.style.setProperty(ov[1], ov[2]); }
                else { root.style.removeProperty(ov[1]); }
            });

            // Genre background guard when page_bg is pinned
            if (modePins.page_bg) {
                document.body.style.backgroundColor = pageBg;
            }

            // Semantic 8 states (stored & available under Erweitert)
            var ovInput = document.getElementById('studioStateOverrides');
            var stateOverrides = {};
            try {
                var parsedOv = JSON.parse(ovInput ? (ovInput.value || '{}') : '{}');
                if (parsedOv && typeof parsedOv === 'object' && !Array.isArray(parsedOv)) stateOverrides = parsedOv;
            } catch (e) { stateOverrides = {}; }

            var swatchGrid = document.getElementById('studioSwatchGrid');
            var swatchHtml = '';
            STATES_DEF.forEach(function (st, idx) {
                var hue = st.h === null ? base1.h : Math.round(st.h + (base1.h - st.h) * m.shift);
                var s = st.h === null ? (m.s === 0 ? 0 : 12) : m.s;
                var l = m.l;
                if (m.dual) {
                    if (st.side === 1) { hue = base1.h; l = idx === 0 ? 46 : (idx === 1 ? 56 : 38); }
                    else if (st.side === 2) { hue = hexToHsl(c2).h; l = 38 + (idx - 2) * 7; }
                    else { hue = Math.round((base1.h + hexToHsl(c2).h) / 2); s = 14; l = 50; }
                }
                if (m.warm && st.h !== null) hue = Math.round(hue * 0.85 + 35 * 0.15);
                if (m.earth) { hue = st.h === null ? 32 : Math.round(hue * 0.35 + 28 * 0.65); l = 35 + (idx * 4); }
                if (m.eco && st.h !== null) { if (st.h === 142 || st.h === 185) { s = 48; l = 44; } else { s = 98; l = 56; } }
                if (moodKey === 'monochrom' || moodKey === 'grayscale') { l = 24 + (idx * 7); }
                else if (!m.dual && st.h !== null && st.h >= 35 && st.h <= 55 && !isDark && moodKey !== 'wellness') { l = Math.max(48, l); }

                var hex = hslToHex(hue, s, l);
                var stKey = String(st.index);
                var isOverridden = false;
                if (typeof stateOverrides[stKey] === 'string' && /^#[0-9A-Fa-f]{6}$/.test(stateOverrides[stKey].trim())) {
                    hex = stateOverrides[stKey].trim().toUpperCase();
                    isOverridden = true;
                }
                var hsl = hexToHsl(hex);
                var bgTint = 'hsla(' + hsl.h + ', ' + hsl.s + '%, ' + hsl.l + '%, ' + (isDark ? '0.24' : '0.15') + ')';
                var txtTint = hslToHex(hsl.h, hsl.s, isDark ? Math.min(86, hsl.l + 24) : Math.max(22, hsl.l - 26));
                var hdrTxt = contrastTxt(hex);

                root.style.setProperty('--theme-state-' + st.index, hex);
                root.style.setProperty('--theme-state-' + st.index + '-bg', bgTint);
                root.style.setProperty('--theme-state-' + st.index + '-txt', txtTint);
                root.style.setProperty('--theme-state-' + st.index + '-contrast', hdrTxt);
                if (st.index === 1) { root.style.setProperty('--bs-success', hex); root.style.setProperty('--ds-success-contrast', hdrTxt); }
                if (st.index === 2) { root.style.setProperty('--bs-info', hex); root.style.setProperty('--ds-info-contrast', hdrTxt); }
                if (st.index === 3) { root.style.setProperty('--bs-warning', hex); root.style.setProperty('--ds-warning-contrast', hdrTxt); }
                if (st.index === 5) { root.style.setProperty('--bs-danger', hex); root.style.setProperty('--ds-danger-contrast', hdrTxt); }
                if (st.index === 7) { root.style.setProperty('--bs-secondary', hex); root.style.setProperty('--ds-secondary-contrast', hdrTxt); }

                swatchHtml += '<div class="col">' +
                    '<div class="card h-100 border shadow-sm overflow-hidden ds-state-card" data-state="' + stKey + '" style="border-radius: 10px;">' +
                    '<div class="px-2 py-1 d-flex justify-content-between align-items-center position-relative ds-state-hdr" style="background:' + hex + '; color:' + hdrTxt + '; cursor:pointer;" title="Klick zum Ändern">' +
                    '<input type="color" class="ds-state-picker position-absolute top-0 start-0 w-100 h-100 opacity-0" style="cursor:pointer; z-index:1;" data-state="' + stKey + '" value="' + hex + '">' +
                    '<span class="font-monospace fw-bold ds-state-hex" style="font-size:0.72rem; pointer-events:none;">' + hex + '</span>' +
                    '<span class="d-flex gap-1 position-relative" style="z-index:2;">' +
                    (isOverridden ? '<button type="button" class="btn btn-sm p-0 border-0 ds-state-reset" data-state="' + stKey + '" style="color:' + hdrTxt + ';" title="Zurücksetzen"><i class="bi bi-arrow-counterclockwise"></i></button>' : '') +
                    '<button type="button" class="btn btn-sm p-0 border-0 ds-state-copy" data-hex="' + hex + '" style="color:' + hdrTxt + ';" title="HEX kopieren"><i class="bi bi-copy"></i></button>' +
                    '</span></div>' +
                    '<div class="p-2 small">' +
                    '<div class="fw-bold text-truncate" style="font-size:0.7rem;">' + st.n + '</div>' +
                    '<span class="badge mt-1 ds-state-badge" style="background:' + bgTint + '; color:' + txtTint + '; font-size:0.65rem;">' + st.t + '</span>' +
                    '</div></div></div>';
            });
            if (swatchGrid && !activePickerState) swatchGrid.innerHTML = swatchHtml;

            // Surface, SVG, Font, Scale, Sliders
            var surf = (surfEl && surfEl.value !== 'auto') ? surfEl.value : (m.surface || 'tinted');
            var svgKey = (svgEl && svgEl.value !== 'auto') ? svgEl.value : (m.svg || 'topography');
            var ffEl = document.getElementById('dsFontFamily');
            var fsEl = document.getElementById('dsFontScale');
            var fontKey = (ffEl && ffEl.value !== 'auto') ? ffEl.value : (m.font || 'sans');
            var scaleKey = (fsEl && fsEl.value && fsEl.value !== 'auto') ? fsEl.value : (m.scale || 'normal');
            document.body.setAttribute('data-card-surface', surf);
            var kpiSizeEl = document.getElementById('dsKpiSize');
            var kpiColsEl = document.getElementById('dsKpiCols');
            var kpiStyleEl = document.getElementById('dsKpiStyle');
            if (kpiSizeEl) document.body.setAttribute('data-kpi-size', kpiSizeEl.value || 'compact');
            if (kpiColsEl) document.body.setAttribute('data-kpi-cols', kpiColsEl.value || 'auto');
            if (kpiStyleEl) document.body.setAttribute('data-kpi-style', kpiStyleEl.value || 'auto');
            var prodSizeEl = document.getElementById('dsProdSize');
            var prodColsEl = document.getElementById('dsProdCols');
            var prodStyleEl = document.getElementById('dsProdStyle');
            var prodGlowEl = document.getElementById('dsProdGlow');
            var prodLiftEl = document.getElementById('dsProdLift');
            var prodPriceEl = document.getElementById('dsProdPriceAccent');
            var prodCatEl = document.getElementById('dsProdCatPill');
            var prodMoodEl = document.getElementById('dsProdMoodBadges');
            if (prodSizeEl) document.body.setAttribute('data-product-card-size', prodSizeEl.value || 'normal');
            if (prodColsEl) document.body.setAttribute('data-product-card-cols', prodColsEl.value || 'auto');
            if (prodStyleEl) document.body.setAttribute('data-product-card-style', prodStyleEl.value || 'auto');
            if (prodGlowEl) document.body.setAttribute('data-product-card-glow', prodGlowEl.checked ? 'true' : 'false');
            if (prodLiftEl) document.body.setAttribute('data-product-card-lift', prodLiftEl.checked ? 'true' : 'false');
            if (prodPriceEl) document.body.setAttribute('data-product-card-price-accent', prodPriceEl.checked ? 'true' : 'false');
            if (prodCatEl) document.body.setAttribute('data-product-card-cat-pill', prodCatEl.checked ? 'true' : 'false');
            if (prodMoodEl) document.body.setAttribute('data-product-card-mood-badges', prodMoodEl.checked ? 'true' : 'false');
            document.body.setAttribute('data-bg-svg', svgKey);
            document.body.setAttribute('data-font-family', fontKey);
            document.body.setAttribute('data-font-scale', scaleKey);

            // Progressive disclosure for glass sliders
            var glassRow = document.getElementById('dsGlassSlidersBox');
            if (glassRow) {
                var usesGlass = (surf === 'glass' || surf === 'tinted' || surf === 'liquid');
                glassRow.classList.toggle('d-none', !usesGlass);
            }

            var zoomEl = document.getElementById('dsUiZoom');
            var gaEl = document.getElementById('dsGlassAlpha');
            var gbEl = document.getElementById('dsGlassBlur');
            var bgStEl = document.getElementById('dsBgStrength');
            if (zoomEl) {
                var zv = parseInt(zoomEl.value || '100', 10);
                root.style.setProperty('--app-ui-zoom', zv);
                document.body.setAttribute('data-ui-zoom', zv);
                var zvLbl = document.getElementById('dsUiZoomVal');
                if (zvLbl) zvLbl.textContent = zv + '%';
            }
            if (gaEl) {
                var gav = parseInt(gaEl.value || '32', 10);
                root.style.setProperty('--glass-alpha', (gav / 100).toFixed(2));
                var gavLbl = document.getElementById('dsGlassAlphaVal');
                if (gavLbl) gavLbl.textContent = gav + '%';
            }
            if (gbEl) {
                var gbv = parseInt(gbEl.value || '14', 10);
                root.style.setProperty('--glass-blur', gbv + 'px');
                var gbvLbl = document.getElementById('dsGlassBlurVal');
                if (gbvLbl) gbvLbl.textContent = gbv + 'px';
            }
            if (bgStEl) {
                var bsv = parseInt(bgStEl.value || '65', 10);
                root.style.setProperty('--bg-strength', (bsv / 100).toFixed(2));
                var bsvLbl = document.getElementById('dsBgStrengthVal');
                if (bsvLbl) bsvLbl.textContent = bsv + '%';
            }

            var chkSp = document.getElementById('dsSpark');
            var chkPr = document.getElementById('dsProg');
            var chkWm = document.getElementById('dsWater');
            var chkSl = document.getElementById('dsSpot');
            var chkCl = document.getElementById('dsClick');
            if (chkSp) document.body.setAttribute('data-kpi-sparklines', chkSp.checked ? 'true' : 'false');
            if (chkPr) document.body.setAttribute('data-kpi-progress', chkPr.checked ? 'true' : 'false');
            if (chkWm) document.body.setAttribute('data-kpi-watermarks', chkWm.checked ? 'true' : 'false');
            if (chkSl) document.body.setAttribute('data-kpi-spotlight', chkSl.checked ? 'true' : 'false');
            if (chkCl) document.body.setAttribute('data-kpi-click', chkCl.checked ? 'true' : 'false');

            var stage = document.getElementById('dsLiveStage');
            var stageSvg = document.getElementById('dsLiveStageSvg');
            if (stage) stage.style.backgroundColor = pageBg;
            if (stageSvg) stageSvg.innerHTML = SVG_MAP[svgKey] || '';
            var globalSvg = document.querySelector('.app-bg-svg-layer');
            if (!globalSvg && svgKey !== 'none') {
                globalSvg = document.createElement('div');
                globalSvg.className = 'app-bg-svg-layer';
                globalSvg.setAttribute('aria-hidden', 'true');
                document.body.insertBefore(globalSvg, document.body.firstChild);
            }
            if (globalSvg) globalSvg.innerHTML = SVG_MAP[svgKey] || '';

            var badge = document.getElementById('dsLiveBadge');
            if (badge) badge.textContent = surf + ' · ' + fontKey + ' · ' + (isDark ? 'Dunkel' : 'Hell');

            var modePill = document.getElementById('dsActiveModeLabel');
            if (modePill) {
                modePill.innerHTML = isDark
                    ? '<i class="bi bi-moon-stars-fill me-1"></i>Dunkel-Modus'
                    : '<i class="bi bi-sun-fill me-1"></i>Hell-Modus';
            }
            var quickModeBtn = document.getElementById('dsQuickPreviewModeBtn');
            if (quickModeBtn) {
                quickModeBtn.innerHTML = isDark
                    ? '<i class="bi bi-sun me-1 text-warning"></i>Hell testen'
                    : '<i class="bi bi-moon-stars me-1 text-primary"></i>Dunkel testen';
            }

            var mlEl = document.getElementById('dsMenuLayout');
            var msEl = document.getElementById('dsMenuStyle');
            if (mlEl) document.body.setAttribute('data-menu-layout', mlEl.value || 'top');
            if (msEl) {
                var rawMs = msEl.value || 'auto';
                var resMs = rawMs === 'auto' ? (surf === 'brutal' ? 'brutal' : 'gradient') : rawMs;
                document.body.setAttribute('data-menu-style', resMs);
            }

            // Sync all Token Inspector rows
            var pinnedCount = 0;
            var groupCounts = {};
            document.querySelectorAll('.ds-token-row[data-token-key]').forEach(function (row) {
                var key = row.dataset.tokenKey;
                var grp = row.dataset.tokenGroup || '';
                var isPinned = Object.prototype.hasOwnProperty.call(modePins, key);
                if (isPinned) {
                    pinnedCount++;
                    groupCounts[grp] = (groupCounts[grp] || 0) + 1;
                }
                row.classList.toggle('is-pinned', isPinned);
                row.classList.toggle('d-none', filterPinnedOnly && !isPinned);

                var inp = row.querySelector('.ds-token-input');
                var hexOut = row.querySelector('.ds-token-hex');
                var pinPill = row.querySelector('.ds-pin-pill');
                var resetBtn = row.querySelector('.ds-token-reset');
                var val = resolved[key];
                if (inp && document.activeElement !== inp && val !== undefined) {
                    inp.value = inp.type === 'color' ? val.toLowerCase() : val;
                }
                if (hexOut && val !== undefined) hexOut.textContent = String(val).toUpperCase();
                if (pinPill) {
                    pinPill.className = 'ds-pin-pill ' + (isPinned ? 'pinned' : 'auto');
                    pinPill.textContent = isPinned ? '🔒 Fixiert' : 'Auto';
                }
                if (resetBtn) resetBtn.classList.toggle('d-none', !isPinned);
            });

            document.querySelectorAll('.ds-group-pin-badge[data-group]').forEach(function (b) {
                var cnt = groupCounts[b.dataset.group] || 0;
                b.textContent = '🔒 ' + cnt;
                b.classList.toggle('d-none', cnt === 0);
            });

            var totalBadge = document.getElementById('dsPinnedCountBadge');
            if (totalBadge) {
                totalBadge.textContent = '🔒 ' + pinnedCount + ' fixiert';
                totalBadge.classList.toggle('d-none', pinnedCount === 0);
            }
            var tabPinBadge = document.getElementById('dsTabElementsPinCount');
            if (tabPinBadge) {
                tabPinBadge.textContent = String(pinnedCount);
                tabPinBadge.classList.toggle('d-none', pinnedCount === 0);
            }
            var resetAllBtn = document.getElementById('dsResetAllPinsBtn');
            if (resetAllBtn) resetAllBtn.classList.toggle('d-none', pinnedCount === 0);

            // Live Contrast Checks
            var btnThresh = contrastMode === 'strict' ? 4.5 : (contrastMode === 'prefer_white' ? 1.9 : 2.4);
            setContrastBadge('dsContrastLink', resolvedLink, pageBg, 'Link');
            setContrastBadge('dsContrastText', resolvedText, resolvedCardBg, 'Text');
            setContrastBadge('dsContrastBtn', resolvedBtnText, resolvedBtnBg, 'Button', btnThresh);
            setContrastBadge('dsContrastTab', resolvedTabActiveText, resolvedTabActiveBg, 'Tab');

            persistUiTokens();
        }

        // Bind Basis & Erweitert controls
        ['dsC1', 'dsC2', 'dsC3', 'dsGradType', 'dsGradSpace', 'dsGradHueMode', 'dsGradAngle', 'dsGradRadialShape', 'dsGradUseC3', 'dsGradMidPos', 'dsMood', 'dsBgMode', 'dsBgCustom', 'dsCardSurface', 'dsContrastMode', 'dsBgSvg', 'dsFontFamily', 'dsFontScale', 'dsUiZoom', 'dsGlassAlpha', 'dsGlassBlur', 'dsBgStrength', 'dsKpiSize', 'dsKpiCols', 'dsKpiStyle', 'dsSpark', 'dsProg', 'dsWater', 'dsSpot', 'dsClick', 'dsProdSize', 'dsProdCols', 'dsProdStyle', 'dsProdGlow', 'dsProdLift', 'dsProdPriceAccent', 'dsProdCatPill', 'dsProdMoodBadges', 'dsMenuLayout', 'dsMenuStyle'].forEach(function (id) {
            var el = document.getElementById(id);
            if (el) {
                el.addEventListener('input', applyDsLivePreview);
                el.addEventListener('change', applyDsLivePreview);
            }
        });

        var swapBtn = document.getElementById('dsGradSwapBtn');
        if (swapBtn) {
            swapBtn.addEventListener('click', function () {
                var c1El = document.getElementById('dsC1');
                var c2El = document.getElementById('dsC2');
                if (!c1El || !c2El) return;
                var tmp = c1El.value;
                c1El.value = c2El.value;
                c2El.value = tmp;
                applyDsLivePreview();
            });
        }
        document.querySelectorAll('.ds-grad-angle-preset').forEach(function (btn) {
            btn.addEventListener('click', function () {
                var angEl = document.getElementById('dsGradAngle');
                if (!angEl) return;
                angEl.value = btn.dataset.angle || '135';
                applyDsLivePreview();
            });
        });
        var copyGradBtn = document.getElementById('dsGradCopyBtn');
        if (copyGradBtn) {
            copyGradBtn.addEventListener('click', function () {
                var outEl = document.getElementById('dsGradCssOut');
                if (!outEl || !navigator.clipboard) return;
                navigator.clipboard.writeText('background: ' + outEl.textContent + ';').then(function () {
                    var orig = copyGradBtn.innerHTML;
                    copyGradBtn.innerHTML = '<i class="bi bi-check2 text-success"></i>';
                    setTimeout(function () { copyGradBtn.innerHTML = orig; }, 1400);
                });
            });
        }

        // Bind Token Inspector controls (auto-pin on change!)
        document.querySelectorAll('.ds-token-input').forEach(function (inp) {
            var handler = function () {
                var row = inp.closest('.ds-token-row');
                if (!row) return;
                var key = row.dataset.tokenKey;
                if (!uiTokens[currentMode]) uiTokens[currentMode] = {};
                var val = inp.type === 'color' ? inp.value.toUpperCase() : inp.value;
                uiTokens[currentMode][key] = val;
                // When pinning btn_primary_bg, automatically switch style to solid unless user explicitly pinned gradient
                if (key === 'btn_primary_bg' && !uiTokens[currentMode].btn_primary_style) {
                    uiTokens[currentMode].btn_primary_style = 'solid';
                }
                if (key === 'table_header_bg') {
                    var thHidden = document.getElementById('dsTableHeaderInput');
                    if (thHidden) thHidden.value = val;
                }
                applyDsLivePreview();
            };
            inp.addEventListener('input', handler);
            inp.addEventListener('change', handler);
        });

        // Reset single token pin
        document.addEventListener('click', function (e) {
            var resetBtn = e.target.closest('.ds-token-reset');
            if (!resetBtn) return;
            var row = resetBtn.closest('.ds-token-row');
            if (!row) return;
            var key = row.dataset.tokenKey;
            if (uiTokens[currentMode]) {
                delete uiTokens[currentMode][key];
                if (key === 'table_header_bg') {
                    var thHidden = document.getElementById('dsTableHeaderInput');
                    if (thHidden) thHidden.value = '';
                }
            }
            applyDsLivePreview();
        });

        // Reset all pins for active mode
        var resetAllBtn = document.getElementById('dsResetAllPinsBtn');
        if (resetAllBtn) {
            resetAllBtn.addEventListener('click', function () {
                uiTokens[currentMode] = {};
                var thHidden = document.getElementById('dsTableHeaderInput');
                if (thHidden) thHidden.value = '';
                applyDsLivePreview();
            });
        }

        // Filter: show only pinned tokens
        var filterBtn = document.getElementById('dsFilterPinnedBtn');
        if (filterBtn) {
            filterBtn.addEventListener('click', function () {
                filterPinnedOnly = !filterPinnedOnly;
                filterBtn.classList.toggle('btn-primary', filterPinnedOnly);
                filterBtn.classList.toggle('btn-outline-secondary', !filterPinnedOnly);
                if (filterPinnedOnly) {
                    document.querySelectorAll('#dsTokenAccordion .accordion-collapse').forEach(function (col) {
                        col.classList.add('show');
                    });
                }
                applyDsLivePreview();
            });
        }

        // Quick Hell / Dunkel preview toggle button
        var quickModeBtn = document.getElementById('dsQuickPreviewModeBtn');
        if (quickModeBtn) {
            quickModeBtn.addEventListener('click', function () {
                var bgModeEl = document.getElementById('dsBgMode');
                var bgCustomEl = document.getElementById('dsBgCustom');
                if (!bgModeEl) return;
                bgModeEl.value = (currentMode === 'dark') ? 'light' : 'dark';
                if (bgCustomEl) bgCustomEl.style.display = 'none';
                applyDsLivePreview();
            });
        }

        // Clicking Pinned Badge jumps straight to Elements tab
        var totalBadgeEl = document.getElementById('dsPinnedCountBadge');
        if (totalBadgeEl) {
            totalBadgeEl.addEventListener('click', function () {
                switchWorkbenchTab('elements');
            });
        }

        // Direct Manipulation: Click any element in Live Preview -> open Elements tab & highlight token
        function pickPreviewTarget(groupKey, tokenKey) {
            document.querySelectorAll('.ds-pickable').forEach(function (el) {
                el.classList.toggle('ds-pick-active', el.dataset.dsPick === groupKey);
            });
            switchWorkbenchTab('elements');
            var colEl = document.getElementById('dsTokCol-' + groupKey);
            if (colEl) {
                if (typeof bootstrap !== 'undefined' && bootstrap.Collapse) {
                    bootstrap.Collapse.getOrCreateInstance(colEl, { toggle: false }).show();
                } else {
                    colEl.classList.add('show');
                }
            }
            document.querySelectorAll('.ds-token-row.is-highlighted').forEach(function (r) {
                r.classList.remove('is-highlighted');
            });
            var targetRow = tokenKey
                ? document.querySelector('.ds-token-row[data-token-key="' + tokenKey + '"]')
                : document.querySelector('.ds-token-row[data-token-group="' + groupKey + '"]');
            if (targetRow) {
                targetRow.classList.add('is-highlighted');
                setTimeout(function () {
                    targetRow.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
                    var inp = targetRow.querySelector('.ds-token-input');
                    if (inp) inp.focus({ preventScroll: true });
                }, 120);
            }
        }

        document.querySelectorAll('[data-ds-pick]').forEach(function (zone) {
            zone.addEventListener('click', function (e) {
                // Allow interacting with live demo slider/switch/input without blocking it,
                // while still selecting the matching inspector group!
                var tokenHit = e.target.closest('[data-ds-token]');
                var tokenKey = tokenHit ? tokenHit.dataset.dsToken : (zone.dataset.dsDefaultToken || '');
                var groupKey = zone.dataset.dsPick;
                if (e.target.closest('a[href="#dsPreviewNoop"]')) {
                    e.preventDefault();
                }
                pickPreviewTarget(groupKey, tokenKey);
            });
        });

        // Demo preview slider live value display
        var demoSlider = document.getElementById('dsDemoRangeActive');
        var demoSliderVal = document.getElementById('dsDemoRangeVal');
        if (demoSlider && demoSliderVal) {
            demoSlider.addEventListener('input', function () {
                demoSliderVal.textContent = demoSlider.value + '%';
            });
        }

        // Semantic 8-state pickers (under Erweitert)
        document.addEventListener('input', function (e) {
            if (!e.target.classList.contains('ds-state-picker')) return;
            var stKey = e.target.dataset.state;
            var hex = e.target.value.toUpperCase();
            var ovInput = document.getElementById('studioStateOverrides');
            if (!ovInput) return;
            var ov = {};
            try { ov = JSON.parse(ovInput.value || '{}') || {}; } catch (err) { ov = {}; }
            ov[stKey] = hex;
            ovInput.value = JSON.stringify(ov);
            activePickerState = stKey;
            var card = e.target.closest('.ds-state-card');
            if (card) {
                var hdr = card.querySelector('.ds-state-hdr');
                var hexSpan = card.querySelector('.ds-state-hex');
                var copyBtn = card.querySelector('.ds-state-copy');
                var txt = contrastTxt(hex);
                if (hdr) { hdr.style.background = hex; hdr.style.color = txt; }
                if (hexSpan) hexSpan.textContent = hex;
                if (copyBtn) { copyBtn.dataset.hex = hex; copyBtn.style.color = txt; }
            }
            applyDsLivePreview();
        });
        document.addEventListener('change', function (e) {
            if (!e.target.classList.contains('ds-state-picker')) return;
            activePickerState = null;
            applyDsLivePreview();
        });
        document.addEventListener('click', function (e) {
            var resetBtn = e.target.closest('.ds-state-reset');
            if (resetBtn) {
                var ovInput = document.getElementById('studioStateOverrides');
                if (ovInput) {
                    var ov = {};
                    try { ov = JSON.parse(ovInput.value || '{}') || {}; } catch (err) { ov = {}; }
                    delete ov[resetBtn.dataset.state];
                    ovInput.value = JSON.stringify(ov);
                    applyDsLivePreview();
                }
                return;
            }
            var copyBtn = e.target.closest('.ds-state-copy');
            if (copyBtn && navigator.clipboard) {
                navigator.clipboard.writeText(copyBtn.dataset.hex || '').catch(function () {});
            }
        });

        // Expose globally for Genre preview integration
        window.applyDsLivePreview = applyDsLivePreview;
        window.dsHasPinnedPageBg = function () {
            return !!(uiTokens[currentMode] && uiTokens[currentMode].page_bg);
        };
        applyDsLivePreview();
    }

    if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', initWorkbench);
    } else {
        initWorkbench();
    }
})();
