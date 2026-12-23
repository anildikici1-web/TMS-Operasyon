/* ---- TRAV: kanal kesitinde ölçüm noktaları (ASHRAE Handbook Fundamentals 2005 Bölüm 14 Şekil 7; ISO 3966:2020 11.1–11.2) ----
   Dikdörtgen: log-Tchebycheff, her kenarda 5 / 6 / 7 hat (kenar < 750 mm / 750–900 mm / > 900 mm), en az 25 nokta.
   Dairesel: log-linear, çap başına 6 (yarıçapta 3) veya 10 (yarıçapta 5) nokta, 2 dik ya da 3 çap.
   Yalnız standart dağılım kullanılır (eşit aralık seçeneği kaldırıldı, ag115).
   Debi: noktaların aritmetik ortalaması × kesit alanı. Nokta belirsizliği: Tip A = okumaların std sapması,
   Tip B = 410i doğruluğu (0,2 m/s + %2 okuma) / √3, U = 2·√(A²+B²).
   Ortalama hız (GUM): u_A = √Σ(s_i²/n_i) / N (noktalar bağımsız), u_B = a(ort)/√3 (aynı cihaz: sistematik, ortalamada küçülmez), U = 2·√(u_A²+u_B²).
   Serbest gezdirme: u_A = s/√n_eff (n_eff = art arda aynı olmayan okuma sayısı; 410i aynı değeri iki kez verebilir), u_B = a(ort)/√3. (tools/trav.js — test.html ve tmm.html'de aynı) */
const TRAV = (() => {
  const LOGT = { 5: [0.074, 0.288, 0.500, 0.712, 0.926], 6: [0.061, 0.235, 0.437, 0.563, 0.765, 0.939], 7: [0.053, 0.203, 0.366, 0.500, 0.634, 0.797, 0.947] };
  const LOGL = { 6: [0.032, 0.135, 0.321, 0.679, 0.865, 0.968], 10: [0.019, 0.077, 0.153, 0.217, 0.361, 0.639, 0.783, 0.847, 0.923, 0.981] };
  const nLines = mm => mm > 900 ? 7 : mm >= 750 ? 6 : 5;
  const ROWS = 'ABCDEFG';
  /** p: {shape, w, h, d (mm), dia, ppd} → [{n, x, y, k}] x,y 0..1 (sol üstten), sıra: yılan gibi (probu en az gezdiren) */
  function grid(p) {
    if (p.shape === 'round') { if (!(p.d > 0)) return [];
      const ppd = LOGL[p.ppd] ? p.ppd : 6, nd = p.dia === 3 ? 3 : 2, out = [];
      /* standart: log-lineer (ISO 3966 11.1 / ASHRAE) */
      const POS = LOGL[ppd];
      for (let k = 0; k < nd; k++) { const a = Math.PI * k / nd, pos = k % 2 ? POS.slice().reverse() : POS;
        pos.forEach((y, j) => { const r = y - 0.5, x0 = 0.5 + r * Math.cos(a), y0 = 0.5 - r * Math.sin(a), L = Math.hypot(x0 - 0.5, y0 - 0.5) || 1; out.push({ n: 'D' + (k + 1) + '-' + (k % 2 ? ppd - j : j + 1), x: x0, y: y0, k, wall: [0.5 + 0.5 * (x0 - 0.5) / L, 0.5 + 0.5 * (y0 - 0.5) / L] }); }); }
      return out; }
    if (!(p.w > 0 && p.h > 0)) return [];
    /* standart: log-Tchebycheff (ISO 3966 11.2 / ASHRAE) */
    const X = LOGT[nLines(p.w)], Y = LOGT[nLines(p.h)], out = [];
    Y.forEach((y, r) => { const cols = r % 2 ? X.map((x, c) => [x, c]).reverse() : X.map((x, c) => [x, c]); cols.forEach(([x, c]) => out.push({ n: ROWS[r] + (c + 1), x, y, k: c, wall: [x, 0] })); });
    return out;
  }
  const sd = a => { if (a.length < 2) return 0; const m = a.reduce((x, y) => x + y, 0) / a.length; return Math.sqrt(a.reduce((x, y) => x + (y - m) ** 2, 0) / (a.length - 1)); };
  const acc = v => 0.2 + 0.02 * Math.abs(v);    // testo 410i hız doğruluğu
  /** p.rd [{v, pt}] → nokta istatistikleri ve ortalama hız */
  function calc(p, G) {
    G = G || grid(p); const nPer = p.nPer > 0 ? p.nPer : 10;
    const P = G.map(g => { const v = (p.rd || []).filter(x => x.pt === g.n && isFinite(x.v)).map(x => +x.v); const m = v.length ? v.reduce((a, b) => a + b, 0) / v.length : null;
      const A = sd(v), B = m != null ? acc(m) / Math.sqrt(3) : null, u = B != null ? Math.sqrt(A * A + B * B) : null;
      return Object.assign({}, g, { v, c: v.length, m, A, B, U: u != null ? 2 * u : null, done: v.length >= nPer }); });
    const M = P.filter(x => x.m != null), N = M.length, avg = N ? M.reduce((a, b) => a + b.m, 0) / N : null;
    const uA = N ? Math.sqrt(M.reduce((a, b) => a + (b.c > 1 ? b.A * b.A / b.c : (acc(b.m) / Math.sqrt(3)) ** 2), 0)) / N : null, uB = avg != null ? acc(avg) / Math.sqrt(3) : null, U = N ? 2 * Math.sqrt(uA * uA + uB * uB) : null;
    return { P, N, total: G.length, nPer, avg, U, uA, uB, complete: N === G.length && P.every(x => x.done), next: (P.find(x => !x.done) || {}).n || null };
  }
  /** serbest gezdirme: okumalar → ortalama ve belirsizlik */
  function free(vals) { const v = (vals || []).filter(x => isFinite(x)).map(Number); if (!v.length) return null; const n = v.length, avg = v.reduce((a, b) => a + b, 0) / n, s = sd(v);
    let neff = 1; for (let i = 1; i < n; i++) if (v[i] !== v[i - 1]) neff++;
    const uA = n > 1 ? s / Math.sqrt(neff) : acc(avg) / Math.sqrt(3), uB = acc(avg) / Math.sqrt(3); return { n, neff, avg, s, uA, uB, U: 2 * Math.sqrt(uA * uA + uB * uB) }; }
  /** kesit + noktalar + 410i (animasyonlu) SVG; R = calc sonucu, cur = ölçülen nokta, W genişlik px */
  function svg(p, R, cur, W) {
    W = W || 420; const rnd = p.shape === 'round', ar = rnd ? 1 : Math.max(0.3, Math.min(2.5, p.h / p.w)), pad = 34, iw = W - 2 * pad, ih = rnd ? iw : Math.min(iw * ar, 520), H = ih + 2 * pad + 18;
    const X = x => pad + x * iw, Y = y => pad + y * ih, c = R.P.find(x => x.n === cur) || null;
    let s = `<svg class="trav" viewBox="0 0 ${W} ${H}" width="100%" style="max-width:${W}px;display:block;font-family:Arial,Helvetica,sans-serif" role="img" aria-label="Kanal kesiti ve ölçüm noktaları">`;
    s += rnd ? `<circle cx="${X(.5)}" cy="${Y(.5)}" r="${iw / 2}" fill="#eaf2fb" stroke="#33465a" stroke-width="3"/>` : `<rect x="${pad}" y="${pad}" width="${iw}" height="${ih}" fill="#eaf2fb" stroke="#33465a" stroke-width="3"/>`;
    if (rnd) { const nd = p.dia === 3 ? 3 : 2; for (let k = 0; k < nd; k++) { const a = Math.PI * k / nd; s += `<line x1="${X(.5 - .5 * Math.cos(a))}" y1="${Y(.5 + .5 * Math.sin(a))}" x2="${X(.5 + .5 * Math.cos(a))}" y2="${Y(.5 - .5 * Math.sin(a))}" stroke="#9fb4c8" stroke-dasharray="4 4"/>`; } }
    else { [...new Set(R.P.map(q => q.x))].forEach(x => s += `<line x1="${X(x)}" y1="${pad}" x2="${X(x)}" y2="${pad + ih}" stroke="#9fb4c8" stroke-dasharray="4 4"/><rect x="${X(x) - 4}" y="${pad - 6}" width="8" height="6" fill="#33465a"/>`);
      [...new Set(R.P.map(q => q.y))].forEach(y => s += `<line x1="${pad}" y1="${Y(y)}" x2="${pad + iw}" y2="${Y(y)}" stroke="#c9d6e3" stroke-dasharray="2 5"/>`); }
    if (c) { const wx = X(c.wall[0]), wy = Y(c.wall[1]), px = X(c.x), py = Y(c.y), dx = px - wx, dy = py - wy, L = Math.hypot(dx, dy) || 1, ex = wx - dx / L * 26, ey = wy - dy / L * 26;
      s += `<g class="probe" style="transition:transform .9s ease"><line x1="${ex}" y1="${ey}" x2="${px}" y2="${py}" stroke="#555" stroke-width="4" stroke-linecap="round"><animate attributeName="x1" from="${ex - dx / L * 40}" to="${ex}" dur=".9s" fill="freeze"/><animate attributeName="y1" from="${ey - dy / L * 40}" to="${ey}" dur=".9s" fill="freeze"/></line>
        <rect x="${ex - 9}" y="${ey - 9}" width="18" height="18" rx="4" fill="#f28c00" stroke="#7a4a00"/>
</g>`; }
    for (const q of R.P) { const on = q.n === cur, col = q.done ? '#1a8f5c' : q.c ? '#c98500' : '#ffffff';
      s += `<g data-tp="${q.n}" style="cursor:pointer"><title>${q.n}: ${mmTxt(p, q)}</title><circle cx="${X(q.x)}" cy="${Y(q.y)}" r="${on ? 11 : 9}" fill="${col}" stroke="${on ? '#c8372d' : '#33465a'}" stroke-width="${on ? 3 : 1.5}">${on ? '<animate attributeName="r" values="9;13;9" dur="1.2s" repeatCount="indefinite"/>' : ''}</circle>
        <text x="${X(q.x)}" y="${Y(q.y) - 13}" text-anchor="middle" font-size="10" font-weight="700" fill="#17202a" style="paint-order:stroke;stroke:#eaf2fb;stroke-width:3px">${q.n}</text>${q.c ? `<text x="${X(q.x)}" y="${Y(q.y) + 3.5}" text-anchor="middle" font-size="8.5" font-weight="700" fill="${q.done ? '#fff' : '#17202a'}">${q.c}</text>` : ''}</g>`; }
    if (c) { const px = X(c.x), py = Y(c.y);
      s += `<g transform="translate(${px} ${py})"><circle r="9" fill="none" stroke="#f28c00" stroke-width="3"/><g><line x1="-7" y1="0" x2="7" y2="0" stroke="#7a4a00" stroke-width="2"/><line x1="0" y1="-7" x2="0" y2="7" stroke="#7a4a00" stroke-width="2"/><animateTransform attributeName="transform" type="rotate" from="0" to="360" dur=".6s" repeatCount="indefinite"/></g></g>`; }
    s += `<text x="${W / 2}" y="${H - 6}" text-anchor="middle" font-size="11" fill="#5d6b78">${rnd ? 'Ø ' + p.d + ' mm · ' + (p.dia === 3 ? 3 : 2) + ' çap × ' + (LOGL[p.ppd] ? p.ppd : 6) + ' nokta (' + 'log-linear' + ')' : p.w + ' × ' + p.h + ' mm · ' + R.total + ' nokta (' + 'log-Tchebycheff' + ')'}</text>`;
    return s + '</svg>';
  }
  /** noktanın kenardan ölçüsü (mm): dairesel → yakın kanal duvarından prob derinliği; dikdörtgen → delik soldan, derinlik üst kenardan */
  const mmOf = (p, q) => p.shape === 'round' ? { d: Math.round(Math.hypot(q.x - q.wall[0], q.y - q.wall[1]) * p.d) } : { l: Math.round(q.x * p.w), d: Math.round(q.y * p.h) };
  const mmTxt = (p, q) => { const m = mmOf(p, q); return p.shape === 'round' ? `kenardan ${m.d} mm` : `soldan ${m.l} mm, üstten ${m.d} mm`; };
  /** ölçü tablosu (svg'nin altına) */
  function mmHTML(p, R) { if (!R || !R.P || !R.P.length) return ''; const st = 'style="border:1px solid #c9d6e3;padding:3px 7px;text-align:center"';
    if (p.shape === 'round') { const by = {}; for (const q of R.P) (by[q.k] = by[q.k] || []).push(q);
      return `<div style="overflow-x:auto;margin-top:6px"><table style="border-collapse:collapse;font-size:12px;font-family:Arial,Helvetica,sans-serif"><tr><th ${st}>Çap</th>${(by[0] || []).map((_, j) => `<th ${st}>${j + 1}</th>`).join('')}</tr>${Object.keys(by).map(k => { const L = by[k].slice().sort((a, b) => +a.n.split('-')[1] - +b.n.split('-')[1]), w0 = L[0].wall; return `<tr><th ${st}>D${+k + 1}</th>${L.map(q => `<td ${st} title="${q.n}">${mmOf(p, q).d}</td>`).join('')}</tr><tr><th ${st} style="font-weight:400">tek delikten</th>${L.map(q => `<td ${st} style="color:#5d6b78">${Math.round(Math.hypot(q.x - w0[0], q.y - w0[1]) * p.d)}</td>`).join('')}</tr>`; }).join('')}</table><div style="font-size:11px;color:#5d6b78;margin-top:3px">Prob derinliği, mm, kanalın iç yüzeyinden: üst satır noktanın yakın olduğu duvardaki delikten, "tek delikten" satırı 1. noktanın deliğinden karşı duvara doğru.</div></div>`; }
    const X = [...new Set(R.P.map(q => q.x))].sort((a, b) => a - b), Y = [...new Set(R.P.map(q => q.y))].sort((a, b) => a - b);
    return `<div style="overflow-x:auto;margin-top:6px"><table style="border-collapse:collapse;font-size:12px;font-family:Arial,Helvetica,sans-serif"><tr><th ${st}>Delik (soldan, mm)</th>${X.map((x, i) => `<td ${st}><b>${i + 1}</b>: ${Math.round(x * p.w)}</td>`).join('')}</tr><tr><th ${st}>Derinlik (üstten, mm)</th>${Y.map((y, i) => `<td ${st}><b>${'ABCDEFG'[i]}</b>: ${Math.round(y * p.h)}</td>`).join('')}</tr></table><div style="font-size:11px;color:#5d6b78;margin-top:3px">Ölçüler kanalın iç kenarından: delikler üst kenarda soldan, prob derinliği üst iç yüzeyden.</div></div>`; }
  /** yalnız sayıları/renkleri günceller (animasyon baştan başlamasın) */
  function patch(el, R) { for (const q of R.P) { const g = el.querySelector(`g[data-tp="${q.n}"]`); if (!g) continue; const ci = g.querySelector('circle'); ci.setAttribute('fill', q.done ? '#1a8f5c' : q.c ? '#c98500' : '#ffffff');
      let t = g.querySelectorAll('text')[1]; if (q.c) { if (!t) { t = document.createElementNS('http://www.w3.org/2000/svg', 'text'); t.setAttribute('text-anchor', 'middle'); t.setAttribute('font-size', '8.5'); t.setAttribute('font-weight', '700'); t.setAttribute('x', ci.getAttribute('cx')); t.setAttribute('y', +ci.getAttribute('cy') + 3.5); g.appendChild(t); } t.textContent = q.c; t.setAttribute('fill', q.done ? '#fff' : '#17202a'); } else if (t) t.remove(); } }
  return { grid, calc, free, svg, patch, LOGT, LOGL, nLines, acc, mmHTML, mmTxt };
})();
