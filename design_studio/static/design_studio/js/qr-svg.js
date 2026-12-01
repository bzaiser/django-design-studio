/* Offline zero-dependency QR Code SVG generator (ISO/IEC 18004, Byte Mode, EC-L, Versions 1-6). */
(function (global) {
    'use strict';

    var EXP = new Uint8Array(512);
    var LOG = new Uint8Array(256);
    (function initGF() {
        var x = 1;
        for (var i = 0; i < 255; i++) {
            EXP[i] = x;
            LOG[x] = i;
            x = (x << 1) ^ (x & 0x80 ? 0x11d : 0);
        }
        for (var j = 255; j < 512; j++) EXP[j] = EXP[j - 255];
    })();

    function gfMul(a, b) {
        return (a === 0 || b === 0) ? 0 : EXP[LOG[a] + LOG[b]];
    }

    function rsGenerator(ecLen) {
        var poly = [1];
        for (var i = 0; i < ecLen; i++) {
            var next = new Array(poly.length + 1).fill(0);
            for (var j = 0; j < poly.length; j++) {
                next[j] ^= poly[j];
                next[j + 1] ^= gfMul(poly[j], EXP[i]);
            }
            poly = next;
        }
        return poly;
    }

    function rsRemainder(data, ecLen) {
        var gen = rsGenerator(ecLen);
        var rem = new Array(ecLen).fill(0);
        for (var i = 0; i < data.length; i++) {
            var factor = data[i] ^ rem.shift();
            rem.push(0);
            if (factor !== 0) {
                for (var j = 0; j < ecLen; j++) {
                    rem[j] ^= gfMul(gen[j + 1], factor);
                }
            }
        }
        return rem;
    }

    // [version, totalDataBytes, ecBytesPerBlock, numBlocks, alignPos[]]
    var VERSIONS = [
        null,
        [1, 19, 7, 1, []],
        [2, 34, 10, 1, [6, 18]],
        [3, 55, 15, 1, [6, 22]],
        [4, 80, 20, 1, [6, 26]],
        [5, 108, 26, 1, [6, 30]],
        [6, 136, 18, 2, [6, 34]],
        [7, 156, 20, 2, [6, 22, 38]],
        [8, 194, 24, 2, [6, 24, 42]]
    ];

    function utf8Bytes(str) {
        if (typeof TextEncoder !== 'undefined') return Array.from(new TextEncoder().encode(str));
        var out = [];
        for (var i = 0; i < str.length; i++) {
            var c = str.charCodeAt(i);
            if (c < 128) out.push(c);
            else if (c < 2048) out.push(192 | (c >> 6), 128 | (c & 63));
            else out.push(224 | (c >> 12), 128 | ((c >> 6) & 63), 128 | (c & 63));
        }
        return out;
    }

    function buildMatrix(text) {
        var bytes = utf8Bytes(String(text || ''));
        var ver = 1;
        for (var v = 1; v < VERSIONS.length; v++) {
            if (bytes.length + 2 <= VERSIONS[v][1]) { ver = v; break; }
            ver = v;
        }
        var info = VERSIONS[ver];
        var dataCap = info[1], ecPerBlock = info[2], numBlocks = info[3], align = info[4];
        if (bytes.length + 2 > dataCap) bytes = bytes.slice(0, dataCap - 2);

        var bits = [];
        function pushBits(val, len) {
            for (var i = len - 1; i >= 0; i--) bits.push((val >> i) & 1);
        }
        pushBits(4, 4); // Byte mode
        pushBits(bytes.length, 8);
        for (var b = 0; b < bytes.length; b++) pushBits(bytes[b], 8);
        for (var t = 0; t < 4 && bits.length < dataCap * 8; t++) bits.push(0);
        while (bits.length % 8 !== 0) bits.push(0);
        var pad = [0xec, 0x11], pi = 0;
        while (bits.length < dataCap * 8) { pushBits(pad[pi++ & 1], 8); }

        var dataBytes = [];
        for (var i = 0; i < bits.length; i += 8) {
            var vbyte = 0;
            for (var k = 0; k < 8; k++) vbyte = (vbyte << 1) | bits[i + k];
            dataBytes.push(vbyte);
        }

        // Split blocks & compute RS EC
        var blockLen = Math.floor(dataCap / numBlocks);
        var dataBlocks = [], ecBlocks = [];
        for (var bl = 0; bl < numBlocks; bl++) {
            var slice = dataBytes.slice(bl * blockLen, (bl + 1) * blockLen);
            dataBlocks.push(slice);
            ecBlocks.push(rsRemainder(slice, ecPerBlock));
        }
        var codewords = [];
        for (var idx = 0; idx < blockLen; idx++) {
            for (var bl2 = 0; bl2 < numBlocks; bl2++) codewords.push(dataBlocks[bl2][idx]);
        }
        for (var eidx = 0; eidx < ecPerBlock; eidx++) {
            for (var bl3 = 0; bl3 < numBlocks; bl3++) codewords.push(ecBlocks[bl3][eidx]);
        }

        var size = ver * 4 + 17;
        var mat = Array.from({ length: size }, function () { return new Array(size).fill(0); });
        var reserved = Array.from({ length: size }, function () { return new Array(size).fill(false); });

        function setMod(r, c, val, isFunc) {
            if (r < 0 || c < 0 || r >= size || c >= size) return;
            mat[r][c] = val ? 1 : 0;
            if (isFunc) reserved[r][c] = true;
        }

        function drawFinder(r0, c0) {
            for (var dr = -1; dr <= 7; dr++) {
                for (var dc = -1; dc <= 7; dc++) {
                    var r = r0 + dr, c = c0 + dc;
                    if (r < 0 || c < 0 || r >= size || c >= size) continue;
                    var on = (dr >= 0 && dr <= 6 && (dc === 0 || dc === 6)) ||
                             (dc >= 0 && dc <= 6 && (dr === 0 || dr === 6)) ||
                             (dr >= 2 && dr <= 4 && dc >= 2 && dc <= 4);
                    setMod(r, c, on, true);
                }
            }
        }
        drawFinder(0, 0);
        drawFinder(0, size - 7);
        drawFinder(size - 7, 0);

        for (var a = 0; a < align.length; a++) {
            for (var a2 = 0; a2 < align.length; a2++) {
                var ar = align[a], ac = align[a2];
                if (reserved[ar][ac]) continue;
                for (var dr2 = -2; dr2 <= 2; dr2++) {
                    for (var dc2 = -2; dc2 <= 2; dc2++) {
                        setMod(ar + dr2, ac + dc2, Math.max(Math.abs(dr2), Math.abs(dc2)) !== 1, true);
                    }
                }
            }
        }
        for (var ti = 8; ti < size - 8; ti++) {
            setMod(6, ti, ti % 2 === 0, true);
            setMod(ti, 6, ti % 2 === 0, true);
        }
        setMod(size - 8, 8, 1, true);

        // Reserve format info
        for (var fi = 0; fi < 9; fi++) {
            if (fi !== 6) { reserved[8][fi] = true; reserved[fi][8] = true; }
        }
        for (var fi2 = size - 8; fi2 < size; fi2++) {
            reserved[8][fi2] = true;
            reserved[fi2][8] = true;
        }
        if (ver >= 7) {
            var vbits = ver;
            var remV = vbits;
            for (var vb = 0; vb < 12; vb++) remV = (remV << 1) ^ ((remV >> 11) * 0x1f25);
            var vdata = (vbits << 12) | remV;
            for (var vi = 0; vi < 18; vi++) {
                var bitV = (vdata >> vi) & 1;
                var vr = Math.floor(vi / 3), vc = size - 11 + (vi % 3);
                setMod(vr, vc, bitV, true);
                setMod(vc, vr, bitV, true);
            }
        }

        // Place data bits with mask 0 ((r + c) % 2 === 0)
        var bitIdx = 0;
        var totalBits = codewords.length * 8;
        var upward = true;
        for (var col = size - 1; col >= 1; col -= 2) {
            if (col === 6) col--;
            for (var step = 0; step < size; step++) {
                var row = upward ? (size - 1 - step) : step;
                for (var dx = 0; dx < 2; dx++) {
                    var cc = col - dx;
                    if (reserved[row][cc]) continue;
                    var bit = bitIdx < totalBits ? ((codewords[bitIdx >> 3] >> (7 - (bitIdx & 7))) & 1) : 0;
                    bitIdx++;
                    if ((row + cc) % 2 === 0) bit ^= 1;
                    mat[row][cc] = bit;
                }
            }
            upward = !upward;
        }

        // Format info for EC-L (01) + Mask 0 (000) -> 01000 -> BCH = 0x77c4
        var fmt = 0x77c4;
        var coords1 = [[8,0],[8,1],[8,2],[8,3],[8,4],[8,5],[8,7],[8,8],[7,8],[5,8],[4,8],[3,8],[2,8],[1,8],[0,8]];
        var coords2 = [[size-1,8],[size-2,8],[size-3,8],[size-4,8],[size-5,8],[size-6,8],[size-7,8],[8,size-8],[8,size-7],[8,size-6],[8,size-5],[8,size-4],[8,size-3],[8,size-2],[8,size-1]];
        for (var f = 0; f < 15; f++) {
            var fbit = (fmt >> (14 - f)) & 1;
            mat[coords1[f][0]][coords1[f][1]] = fbit;
            mat[coords2[f][0]][coords2[f][1]] = fbit;
        }
        return mat;
    }

    function toSvg(text, px, fg) {
        var mat = buildMatrix(text);
        var n = mat.length;
        var quiet = 2;
        var dim = n + quiet * 2;
        var s = px || 84;
        var color = fg || '#0f172a';
        var path = '';
        for (var r = 0; r < n; r++) {
            for (var c = 0; c < n; c++) {
                if (mat[r][c]) path += 'M' + (c + quiet) + ',' + (r + quiet) + 'h1v1h-1z';
            }
        }
        return '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ' + dim + ' ' + dim + '" width="' + s + '" height="' + s + '" shape-rendering="crispEdges"><rect width="' + dim + '" height="' + dim + '" fill="#ffffff"/><path d="' + path + '" fill="' + color + '"/></svg>';
    }

    global.DSQrSvg = { toSvg: toSvg };
})(window);
