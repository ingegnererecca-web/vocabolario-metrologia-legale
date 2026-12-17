/* Disegni animati e formule per le schede del vocabolario.
 * Ogni disegno è un'illustrazione della redazione: spiega il concetto con uno strumento di misura
 * adatto e, dove la fisica o la fonte la danno, con la formula. La definizione valida resta solo
 * quella ufficiale, parola per parola, mostrata nella scheda (blocco a1).
 * Le animazioni sono SVG puri (nessuna libreria esterna) e si fermano se il dispositivo chiede
 * "meno movimento".
 */
(function () {
  "use strict";
  var NS = 'xmlns="http://www.w3.org/2000/svg"';
  var C = { linea: "#1f3a5f", acc: "#0b6bcb", ok: "#1b8a4b", no: "#c0392b", tenue: "#9fb3c8", fondo: "#f4f7fb", giallo: "#e0a100" };
  function svg(corpo, alt) {
    return '<svg ' + NS + ' viewBox="0 0 360 200" role="img" aria-label="' + alt + '" class="disegno-svg">' +
      '<rect x="0" y="0" width="360" height="200" rx="10" fill="' + C.fondo + '"/>' + corpo + '</svg>';
  }
  function t(x, y, s, opz) {
    opz = opz || {};
    return '<text x="' + x + '" y="' + y + '" font-family="Segoe UI,Arial,sans-serif" font-size="' + (opz.f || 12) + '" fill="' + (opz.c || C.linea) + '"' +
      (opz.a ? ' text-anchor="' + opz.a + '"' : '') + (opz.b ? ' font-weight="bold"' : '') + (opz.extra || '') + '>' + s + '</text>';
  }
  /* testi che si alternano: valori[i] visibile nella fascia i di un ciclo di dur secondi */
  function sequenza(x, y, valori, dur, opz) {
    var n = valori.length;
    return valori.map(function (v, i) {
      var vals = [], kt = [];
      for (var k = 0; k < n; k++) { vals.push(k === i ? 1 : 0); kt.push((k / n).toFixed(3)); }
      return t(x, y, v, Object.assign({}, opz, { extra: ' opacity="' + (i === 0 ? 1 : 0) + '"' })).replace('</text>',
        '<animate attributeName="opacity" values="' + vals.join(';') + '" keyTimes="' + kt.join(';') + '" dur="' + dur + 's" calcMode="discrete" repeatCount="indefinite"/></text>');
    }).join('');
  }
  /* bilancia elettronica: piatto, corpo, display */
  function bilancia(x, y, displayHtml) {
    return '<g>' +
      '<rect x="' + (x - 70) + '" y="' + (y + 18) + '" width="140" height="44" rx="6" fill="#dfe6ee" stroke="' + C.linea + '"/>' +
      '<rect x="' + (x - 80) + '" y="' + (y + 8) + '" width="160" height="10" rx="3" fill="#c9d3de" stroke="' + C.linea + '"/>' +
      '<rect x="' + (x - 46) + '" y="' + (y + 28) + '" width="92" height="24" rx="3" fill="#102030"/>' +
      (displayHtml || '') + '</g>';
  }
  function peso(x, y, etichetta, cade) {
    var g = '<g>' + (cade ? '<animateTransform attributeName="transform" type="translate" values="0,-70;0,0;0,0;0,-70" keyTimes="0;0.2;0.85;1" dur="6s" repeatCount="indefinite"/>' : '') +
      '<path d="M' + (x - 22) + ' ' + y + ' L' + (x + 22) + ' ' + y + ' L' + (x + 16) + ' ' + (y - 30) + ' L' + (x - 16) + ' ' + (y - 30) + ' Z" fill="#8a96a3" stroke="' + C.linea + '"/>' +
      '<rect x="' + (x - 6) + '" y="' + (y - 38) + '" width="12" height="8" rx="2" fill="#8a96a3" stroke="' + C.linea + '"/>' +
      t(x, y - 10, etichetta, { a: "middle", f: 10, c: "#fff", b: true }) + '</g>';
    return g;
  }
  function bersaglio(cx, cy, colpi, colore) {
    var h = [44, 30, 16].map(function (r) { return '<circle cx="' + cx + '" cy="' + cy + '" r="' + r + '" fill="none" stroke="' + C.tenue + '"/>'; }).join('') +
      '<circle cx="' + cx + '" cy="' + cy + '" r="3" fill="' + C.no + '"/>';
    colpi.forEach(function (p, i) {
      h += '<circle cx="' + (cx + p[0]) + '" cy="' + (cy + p[1]) + '" r="4" fill="' + (colore || C.acc) + '" opacity="0">' +
        '<animate attributeName="opacity" values="0;0;1;1;0" keyTimes="0;' + (0.08 * i).toFixed(2) + ';' + (0.08 * i + 0.04).toFixed(2) + ';0.9;1" dur="7s" repeatCount="indefinite"/></circle>';
    });
    return h;
  }
  function gauss(x0, y0, larg, alt, sigma, colore) {
    var pts = [];
    for (var i = -3.2; i <= 3.21; i += 0.2) pts.push((x0 + i * larg / 6.4).toFixed(1) + ',' + (y0 - alt * Math.exp(-i * i / 2)).toFixed(1));
    return '<polyline points="' + pts.join(' ') + '" fill="none" stroke="' + (colore || C.acc) + '" stroke-width="2"/>' +
      '<line x1="' + (x0 - larg / 2) + '" y1="' + y0 + '" x2="' + (x0 + larg / 2) + '" y2="' + y0 + '" stroke="' + C.linea + '"/>';
  }
  function freccia(x1, y1, x2, y2, col) {
    var a = Math.atan2(y2 - y1, x2 - x1), l = 7;
    return '<line x1="' + x1 + '" y1="' + y1 + '" x2="' + x2 + '" y2="' + y2 + '" stroke="' + (col || C.linea) + '" stroke-width="1.6"/>' +
      '<path d="M' + x2 + ' ' + y2 + ' L' + (x2 - l * Math.cos(a - 0.4)).toFixed(1) + ' ' + (y2 - l * Math.sin(a - 0.4)).toFixed(1) +
      ' L' + (x2 - l * Math.cos(a + 0.4)).toFixed(1) + ' ' + (y2 - l * Math.sin(a + 0.4)).toFixed(1) + ' Z" fill="' + (col || C.linea) + '"/>';
  }
  function disp(x, y, valori, dur) { return sequenza(x, y, valori, dur, { a: "middle", f: 15, c: "#5cf28a", b: true }); }

  var D = {};

  D["misurazione"] = {
    svg: svg(peso(180, 112, "?", true) + bilancia(180, 112, disp(180, 157, ["0,000 kg", "0,000 kg", "1,000 kg", "1,000 kg", "1,000 kg"], 6)) +
      t(20, 28, "si appoggia l'oggetto → si confronta → si legge", { f: 12 }), "Una bilancia misura la massa di un peso"),
    formula: "risultato = <i>x</i> ± <i>U</i> &nbsp; [unità]",
    spiega: "Misurare vuol dire ottenere sperimentalmente un valore, confrontando la grandezza con un riferimento (qui la bilancia, tarata con masse campione). Il risultato completo è sempre un numero, la sua incertezza <i>U</i> e l'unità di misura."
  };
  D["misurando"] = {
    svg: svg(peso(110, 150, "m", false) + freccia(150, 90, 125, 112, C.acc) + t(155, 85, "misurando: la massa m", { f: 13, b: true, c: C.acc }) +
      t(155, 103, "di QUESTO oggetto, a 20 °C", { f: 11 }) + t(155, 140, "non la bilancia, non il numero letto:", { f: 11 }) +
      t(155, 156, "la grandezza che si vuole conoscere", { f: 11 }) +
      '<circle cx="110" cy="132" r="34" fill="none" stroke="' + C.giallo + '" stroke-width="2" stroke-dasharray="6 4"><animate attributeName="r" values="30;38;30" dur="2.5s" repeatCount="indefinite"/></circle>', "Il misurando è la grandezza che si vuole misurare"),
    formula: null,
    spiega: "Prima di misurare bisogna dire esattamente che cosa si misura: quale grandezza, di quale oggetto, in quali condizioni (per esempio la temperatura)."
  };
  D["valore-vero"] = {
    svg: svg(bersaglio(110, 100, [[6, -4], [-5, 7], [9, 3], [-2, -8], [4, 9], [-8, -1]]) + t(110, 170, "centro mai visto esattamente", { a: "middle", f: 10 }) +
      gauss(265, 150, 150, 80) + '<line x1="265" y1="150" x2="265" y2="62" stroke="' + C.no + '" stroke-dasharray="4 3"/>' + t(265, 56, "valore vero (ignoto)", { a: "middle", f: 11, c: C.no }) +
      t(265, 170, "misure distribuite attorno", { a: "middle", f: 10 }), "Il valore vero è il centro ideale, mai conosciuto esattamente"),
    formula: "<i>x</i><sub>misurato</sub> = <i>x</i><sub>vero</sub> + <i>E</i> &nbsp; (con <i>E</i> errore, sconosciuto)",
    spiega: "Ogni misura si avvicina al valore vero ma non lo raggiunge mai con certezza: per questo si usa un valore di riferimento (campione) e si dichiara l'incertezza."
  };
  D["errore-di-misura"] = {
    svg: svg(peso(140, 112, "1 kg", true) + bilancia(140, 112, disp(140, 157, ["0,000 kg", "0,000 kg", "1,002 kg", "1,002 kg", "1,002 kg"], 6)) +
      t(232, 70, "riferimento: 1,000 kg", { f: 12 }) + t(232, 90, "letto: 1,002 kg", { f: 12 }) +
      t(232, 116, "errore = +0,002 kg", { f: 13, b: true, c: C.no }) + t(232, 136, "(la bilancia segna", { f: 11 }) + t(232, 150, " 2 grammi in più)", { f: 11 }) +
      t(20, 28, "Si pesa un peso campione di valore noto", { f: 11 }), "Errore di misura su una bilancia"),
    formula: "<i>E</i> = <i>x</i><sub>misurato</sub> − <i>x</i><sub>riferimento</sub>",
    spiega: "L'errore è la differenza tra ciò che lo strumento indica e il valore di riferimento (per esempio un peso campione). Positivo: lo strumento segna in più; negativo: segna in meno."
  };
  D["errore-di-indicazione"] = { alias: "errore-di-misura" };
  D["errore-sistematico-di-misura"] = {
    svg: svg(bersaglio(100, 100, [[20, -14], [24, -10], [18, -18], [23, -15], [21, -11], [26, -16]]) + '<circle cx="122" cy="86" r="3" fill="' + C.linea + '"/>' +
      freccia(100, 100, 120, 87, C.no) + t(200, 70, "tutti i colpi spostati", { f: 12 }) + t(200, 88, "dalla stessa parte:", { f: 12 }) + t(200, 112, "errore sistematico", { f: 13, b: true, c: C.no }) +
      t(200, 132, "si corregge con la taratura", { f: 11 }), "Errore sistematico: misure spostate sempre nello stesso verso"),
    formula: "<i>E</i><sub>sist</sub> ≈ <i>x̄</i> − <i>x</i><sub>riferimento</sub> &nbsp; (<i>x̄</i> = media di molte misure)",
    spiega: "È la parte dell'errore che si ripete uguale, misura dopo misura. Facendo la media non sparisce; si scopre confrontando lo strumento con un campione e si toglie con una correzione."
  };
  D["errore-casuale-di-misura"] = {
    svg: svg(bersaglio(100, 100, [[8, -12], [-14, 5], [11, 13], [-6, -16], [15, 2], [-10, 12]]) + t(200, 70, "i colpi si sparpagliano", { f: 12 }) + t(200, 88, "a caso attorno alla media:", { f: 12 }) +
      t(200, 112, "errore casuale", { f: 13, b: true, c: C.acc }) + t(200, 132, "si riduce facendo la media", { f: 11 }) + t(200, 148, "di più misure", { f: 11 }), "Errore casuale: misure sparse a caso"),
    formula: "<i>E</i><sub>cas, i</sub> = <i>x</i><sub>i</sub> − <i>x̄</i>",
    spiega: "È la parte dell'errore che cambia in modo imprevedibile da una misura all'altra (vibrazioni, correnti d'aria, rumore elettrico). Non si corregge, ma si stima e si riduce ripetendo le misure."
  };
  D["incertezza-di-misura"] = {
    svg: svg(gauss(180, 160, 260, 110) +
      '<rect x="130" y="50" width="100" height="110" fill="' + C.acc + '" opacity="0.15"><animate attributeName="width" values="0;100;100" dur="4s" repeatCount="indefinite"/><animate attributeName="x" values="180;130;130" dur="4s" repeatCount="indefinite"/></rect>' +
      '<line x1="180" y1="50" x2="180" y2="160" stroke="' + C.linea + '" stroke-dasharray="4 3"/>' + t(180, 178, "x = 1,002 kg", { a: "middle", f: 12, b: true }) +
      t(130, 192, "x − U", { a: "middle", f: 11 }) + t(230, 192, "x + U", { a: "middle", f: 11 }) + t(180, 38, "intervallo in cui si trova, con alta probabilità, il valore", { a: "middle", f: 11 }), "Incertezza: fascia attorno al valore misurato"),
    formula: "<i>m</i> = (1,002 ± 0,001) kg &nbsp;→&nbsp; <i>x</i> − <i>U</i> ≤ valore ≤ <i>x</i> + <i>U</i>",
    spiega: "Nessuna misura è perfetta: l'incertezza dice quanto ci si può fidare del numero letto. Una misura senza incertezza non permette di decidere se uno strumento o un prodotto è a norma."
  };
  D["incertezza-tipo"] = {
    svg: svg(gauss(180, 160, 260, 110) + '<line x1="139" y1="160" x2="139" y2="93" stroke="' + C.acc + '" stroke-width="2"/><line x1="221" y1="160" x2="221" y2="93" stroke="' + C.acc + '" stroke-width="2"/>' +
      freccia(180, 100, 221, 100, C.acc) + freccia(180, 100, 139, 100, C.acc) + t(180, 92, "± u", { a: "middle", f: 13, b: true, c: C.acc }) +
      sequenza(180, 40, ["letture: 1,001 · 1,003 · 1,002 · 1,002 · 1,001 kg", "media x̄ = 1,0018 kg", "scarto tipo s = 0,0008 kg", "u = s / √n = 0,0004 kg"], 8, { a: "middle", f: 12 }), "Incertezza tipo come scarto tipo"),
    formula: "<i>s</i> = √[ Σ(<i>x</i><sub>i</sub> − <i>x̄</i>)² / (<i>n</i> − 1) ] &nbsp;&nbsp; <i>u</i>(<i>x̄</i>) = <i>s</i> / √<i>n</i>",
    spiega: "L'incertezza tipo è l'incertezza espressa come scarto tipo: dice di quanto, in media, le misure si allontanano dal loro valore medio. La formula è quella della valutazione \"di tipo A\" della guida JCGM 100:2008 (GUM), §4.2."
  };
  D["incertezza-tipo-composta"] = {
    svg: svg(t(30, 50, "u(massa letta)", { f: 12 }) + t(30, 90, "u(taratura)", { f: 12 }) + t(30, 130, "u(temperatura)", { f: 12 }) +
      freccia(130, 46, 220, 90, C.acc) + freccia(130, 86, 220, 92, C.acc) + freccia(130, 126, 220, 96, C.acc) +
      '<circle cx="245" cy="93" r="24" fill="' + C.acc + '" opacity="0.2"><animate attributeName="r" values="14;26;14" dur="3s" repeatCount="indefinite"/></circle>' +
      t(245, 98, "u<tspan baseline-shift=\"sub\" font-size=\"9\">c</tspan>", { a: "middle", f: 15, b: true }) +
      t(180, 175, "le incertezze si sommano \"al quadrato\", non semplicemente", { a: "middle", f: 11 }), "Incertezza composta da più contributi"),
    formula: "<i>u</i><sub>c</sub>²(<i>y</i>) = Σ<sub>i</sub> (∂<i>f</i>/∂<i>x</i><sub>i</sub>)² · <i>u</i>²(<i>x</i><sub>i</sub>)",
    spiega: "Quando il risultato dipende da più grandezze, ogni loro incertezza contribuisce. Per contributi indipendenti si sommano i quadrati e si fa la radice (legge di propagazione, JCGM 100:2008 GUM, §5.1.2)."
  };
  D["incertezza-estesa"] = {
    svg: svg(gauss(180, 160, 300, 110) +
      '<rect x="146" y="50" width="68" height="110" fill="' + C.acc + '" opacity="0.18"/>' +
      '<rect x="112" y="50" width="136" height="110" fill="' + C.ok + '" opacity="0"><animate attributeName="opacity" values="0;0;0.18;0.18;0" keyTimes="0;0.4;0.5;0.9;1" dur="6s" repeatCount="indefinite"/></rect>' +
      t(180, 40, "± u (circa 68 %)  →  ± U = ± 2u (circa 95 %)", { a: "middle", f: 12 }) + t(180, 180, "U = k · u<tspan baseline-shift=\"sub\" font-size=\"9\">c</tspan>   con k = 2", { a: "middle", f: 12, b: true }), "Incertezza estesa: fascia allargata"),
    formula: "<i>U</i> = <i>k</i> · <i>u</i><sub>c</sub>(<i>y</i>) &nbsp; (di solito <i>k</i> = 2, livello di fiducia circa 95 %)",
    spiega: "Si allarga l'incertezza tipo con un fattore di copertura <i>k</i> per avere un intervallo che contiene il valore con alta probabilità (JCGM 100:2008 GUM, §6.2). È il numero che compare nei certificati di taratura."
  };
  D["errore-massimo-tollerato"] = {
    svg: svg('<rect x="40" y="70" width="280" height="60" fill="' + C.ok + '" opacity="0.15"/>' +
      '<line x1="40" y1="70" x2="320" y2="70" stroke="' + C.ok + '" stroke-width="2"/><line x1="40" y1="130" x2="320" y2="130" stroke="' + C.ok + '" stroke-width="2"/>' +
      '<line x1="40" y1="100" x2="320" y2="100" stroke="' + C.linea + '" stroke-dasharray="4 3"/>' +
      t(324, 74, "+EMT", { f: 11, c: C.ok }) + t(324, 134, "−EMT", { f: 11, c: C.ok }) + t(324, 104, "0", { f: 11 }) +
      '<circle cx="80" cy="100" r="6" fill="' + C.ok + '"><animate attributeName="cy" values="100;84;112;92;150;150;100" keyTimes="0;0.15;0.3;0.45;0.6;0.85;1" dur="7s" repeatCount="indefinite"/>' +
      '<animate attributeName="fill" values="' + [C.ok, C.ok, C.ok, C.ok, C.no, C.no, C.ok].join(';') + '" keyTimes="0;0.15;0.3;0.45;0.6;0.85;1" dur="7s" repeatCount="indefinite" calcMode="discrete"/></circle>' +
      t(40, 160, "● = errore trovato in verifica", { f: 11 }) + t(40, 40, "dentro la fascia: conforme · fuori: non conforme", { f: 12, b: true }) +
      t(40, 178, "l'ampiezza della fascia la fissa la legge o la norma", { f: 11 }), "Errore massimo tollerato: fascia di accettazione"),
    formula: "| <i>E</i> | ≤ EMT &nbsp;⇒&nbsp; conforme",
    spiega: "È il limite di errore che la legge o la norma consente a uno strumento. In verifica si confronta l'errore trovato con questo limite: se lo supera, lo strumento non può essere usato per scopi legali (commercio, tariffe)."
  };
  D["taratura"] = {
    svg: svg(peso(90, 112, "1 kg", true) + bilancia(90, 112, disp(90, 157, ["0,000", "0,000", "1,002", "1,002", "1,002"], 6)) +
      t(176, 40, "campione: 1,000 0 kg ± 0,000 1 kg", { f: 10 }) +
      '<rect x="176" y="56" width="160" height="96" fill="#fff" stroke="' + C.linea + '"/>' + t(256, 74, "CERTIFICATO DI TARATURA", { a: "middle", f: 9, b: true }) +
      t(184, 96, "indicazione: 1,002 kg", { f: 10 }) + t(184, 114, "correzione: −0,002 kg", { f: 10, c: C.acc, b: true }) + t(184, 132, "incertezza U: 0,0005 kg (k=2)", { f: 10 }) +
      t(20, 192, "La taratura confronta con un campione e scrive correzione e incertezza", { f: 10 }), "Taratura di una bilancia con un peso campione"),
    formula: "<i>C</i> = <i>x</i><sub>riferimento</sub> − <i>x</i><sub>indicato</sub> = −<i>E</i> &nbsp;&nbsp; <i>x</i><sub>corretto</sub> = <i>x</i><sub>indicato</sub> + <i>C</i>",
    spiega: "Tarare non vuol dire \"aggiustare\": vuol dire confrontare lo strumento con un campione più preciso e scrivere quanto sbaglia (correzione) e con quale incertezza. Così le misure diventano riferibili alle unità SI."
  };
  D["ripetibilita-di-misura"] = {
    svg: svg(peso(110, 112, "1 kg", true) + bilancia(110, 112, disp(110, 157, ["1,001 kg", "1,002 kg", "1,002 kg", "1,003 kg", "1,001 kg", "1,002 kg"], 6)) +
      t(210, 60, "stesso operatore", { f: 12 }) + t(210, 78, "stessa bilancia e peso", { f: 12 }) + t(210, 96, "stesso posto, subito", { f: 12 }) +
      t(210, 124, "→ letture quasi uguali", { f: 12, b: true, c: C.ok }), "Ripetibilità: stesse condizioni, letture vicine"),
    formula: "<i>s</i><sub>r</sub> = √[ Σ(<i>x</i><sub>i</sub> − <i>x̄</i>)² / (<i>n</i> − 1) ]",
    spiega: "Ripetendo la stessa misura nelle stesse condizioni, le letture devono restare vicine. Quanto si sparpagliano (scarto tipo <i>s</i><sub>r</sub>) dice quanto è \"ferma\" la misura."
  };
  D["riproducibilita-di-misura"] = {
    svg: svg(peso(95, 112, "1 kg", true) + bilancia(95, 112, disp(95, 157, ["1,002", "1,002", "1,002"], 6)) +
      peso(265, 112, "1 kg", true) + bilancia(265, 112, disp(265, 157, ["1,000", "1,000", "1,000"], 6)) +
      t(95, 30, "Laboratorio A", { a: "middle", f: 11, b: true }) + t(265, 30, "Laboratorio B", { a: "middle", f: 11, b: true }) +
      t(180, 192, "persone, strumenti e luoghi diversi", { a: "middle", f: 11 }), "Riproducibilità tra due laboratori"),
    formula: "<i>s</i><sub>R</sub> ≥ <i>s</i><sub>r</sub>",
    spiega: "La stessa grandezza misurata da persone diverse, con strumenti diversi, in luoghi diversi: la differenza tra i risultati è la riproducibilità. È sempre più larga della ripetibilità."
  };
  D["risoluzione"] = {
    svg: svg(bilancia(110, 100, disp(110, 145, ["1,000 kg", "1,000 kg", "1,001 kg", "1,001 kg", "1,002 kg"], 5)) +
      t(210, 60, "l'ultima cifra scatta", { f: 12 }) + t(210, 78, "di 1 g alla volta:", { f: 12 }) + t(210, 104, "risoluzione d = 1 g", { f: 13, b: true, c: C.acc }) +
      t(210, 128, "variazioni più piccole", { f: 11 }) + t(210, 142, "non si vedono", { f: 11 }), "Risoluzione: il più piccolo passo visibile"),
    formula: "<i>d</i> = più piccola variazione leggibile &nbsp;&nbsp; <i>u</i><sub>ris</sub> = <i>d</i> / √12",
    spiega: "È il più piccolo cambiamento che lo strumento riesce a mostrare. Una risoluzione fine non garantisce una misura giusta: la bilancia può mostrare i grammi e sbagliare di dieci."
  };
  D["risoluzione-di-un-dispositivo-visualizzatore"] = { alias: "risoluzione" };
  D["divisione-di-verifica"] = {
    svg: svg(bilancia(100, 100, disp(100, 145, ["Max 15 kg", "e = 5 g", "n = 3000"], 6)) +
      '<line x1="200" y1="150" x2="340" y2="150" stroke="' + C.linea + '"/>' +
      [0, 1, 2, 3, 4, 5, 6, 7].map(function (i) { return '<line x1="' + (205 + i * 18) + '" y1="142" x2="' + (205 + i * 18) + '" y2="158" stroke="' + C.linea + '"/>'; }).join('') +
      freccia(205, 130, 223, 130, C.acc) + t(214, 122, "e", { a: "middle", f: 13, b: true, c: C.acc }) +
      t(200, 60, "valore usato dalla legge", { f: 11 }) + t(200, 76, "per classificare la bilancia", { f: 11 }) + t(200, 92, "e fissare gli errori ammessi", { f: 11 }), "Divisione di verifica e"),
    formula: "<i>n</i> = Max / <i>e</i>",
    spiega: "La divisione di verifica <i>e</i> è il passo, scritto sulla targa della bilancia, che serve a classificarla e a calcolare gli errori massimi tollerati. Il numero di divisioni <i>n</i> si ottiene dividendo la portata massima per <i>e</i>."
  };
  D["verification-scale-interval-e"] = { alias: "divisione-di-verifica" };
  D["deriva-strumentale"] = {
    svg: svg('<line x1="40" y1="160" x2="330" y2="160" stroke="' + C.linea + '"/><line x1="40" y1="160" x2="40" y2="40" stroke="' + C.linea + '"/>' +
      '<line x1="40" y1="120" x2="330" y2="120" stroke="' + C.tenue + '" stroke-dasharray="4 3"/>' + t(44, 114, "valore del campione", { f: 10 }) +
      '<polyline points="40,120 80,118 120,114 160,108 200,103 240,96 280,90 320,84" fill="none" stroke="' + C.no + '" stroke-width="2" stroke-dasharray="320" stroke-dashoffset="320"><animate attributeName="stroke-dashoffset" values="320;0;0" keyTimes="0;0.7;1" dur="6s" repeatCount="indefinite"/></polyline>' +
      t(330, 176, "tempo (mesi)", { a: "end", f: 10 }) + t(46, 36, "indicazione con lo stesso peso", { f: 10 }) + t(190, 70, "lenta deriva nel tempo", { f: 11, c: C.no }), "Deriva: lento cambiamento nel tempo"),
    formula: "deriva ≈ Δ<i>x</i><sub>indicato</sub> / Δ<i>t</i> &nbsp; (a misurando costante)",
    spiega: "Anche senza guasti, molti strumenti cambiano lentamente nel tempo (usura, invecchiamento dei componenti). Per questo la legge prevede verifiche periodiche."
  };
  D["sensibilita-di-un-sistema-di-misura"] = {
    svg: svg('<line x1="40" y1="160" x2="320" y2="160" stroke="' + C.linea + '"/><line x1="40" y1="160" x2="40" y2="40" stroke="' + C.linea + '"/>' +
      '<line x1="40" y1="160" x2="300" y2="50" stroke="' + C.acc + '" stroke-width="2"/>' +
      '<line x1="150" y1="113.5" x2="220" y2="113.5" stroke="' + C.no + '" stroke-width="2"/><line x1="220" y1="113.5" x2="220" y2="84" stroke="' + C.no + '" stroke-width="2"/>' +
      t(185, 128, "Δx", { a: "middle", f: 12, c: C.no }) + t(226, 102, "Δy", { f: 12, c: C.no }) +
      t(316, 176, "grandezza misurata x", { a: "end", f: 10 }) + t(46, 36, "risposta y (indicazione)", { f: 10 }) +
      '<circle cx="40" cy="160" r="5" fill="' + C.acc + '"><animateMotion path="M0,0 L260,-110" dur="4s" repeatCount="indefinite"/></circle>', "Sensibilità: pendenza della risposta"),
    formula: "<i>S</i> = Δ<i>y</i> / Δ<i>x</i>",
    spiega: "Dice quanto cambia l'indicazione quando cambia la grandezza misurata. Più la retta è ripida, più lo strumento \"sente\" piccole variazioni."
  };
  D["riferibilita-metrologica"] = {
    svg: svg([["SI: definizione del kg", 30], ["campione nazionale (INRiM)", 66], ["laboratorio accreditato", 102], ["pesi del verificatore", 138], ["bilancia del negozio", 174]].map(function (r, i) {
      return '<rect x="60" y="' + (r[1] - 16) + '" width="190" height="24" rx="5" fill="#fff" stroke="' + C.linea + '"><animate attributeName="stroke" values="' + C.linea + ';' + C.acc + ';' + C.linea + '" begin="' + i + 's" dur="5s" repeatCount="indefinite"/></rect>' +
        t(155, r[1], r[0], { a: "middle", f: 11 }) + (i < 4 ? freccia(155, r[1] + 8, 155, r[1] + 19, C.acc) : '');
    }).join('') + t(262, 60, "ogni anello è", { f: 10 }) + t(262, 74, "una taratura con", { f: 10 }) + t(262, 88, "la sua incertezza", { f: 10 }) +
      t(262, 130, "l'incertezza", { f: 10, c: C.no }) + t(262, 144, "cresce scendendo", { f: 10, c: C.no }), "Catena di riferibilità dalla definizione SI allo strumento"),
    formula: "<i>u</i><sub>strumento</sub>² = <i>u</i><sub>campione</sub>² + <i>u</i><sub>confronto</sub>² + …",
    spiega: "Una misura è riferibile quando si può risalire, con una catena ininterrotta di tarature documentate, fino alla definizione dell'unità nel Sistema Internazionale. È ciò che rende confrontabili le misure in tutto il mondo."
  };
  D["riferibilita-metrologica-a-un-unita-di-misura"] = { alias: "riferibilita-metrologica" };
  D["accuratezza-di-misura"] = {
    svg: svg(bersaglio(70, 95, [[2, -3], [-3, 2], [3, 3], [-2, -2]], C.ok) + bersaglio(180, 95, [[22, -18], [25, -15], [20, -20], [24, -16]], C.giallo) + bersaglio(290, 95, [[10, -14], [-14, 9], [16, 12], [-9, -15]], C.no) +
      t(70, 160, "accurata", { a: "middle", f: 10, b: true, c: C.ok }) + t(70, 176, "giusta e precisa", { a: "middle", f: 10 }) +
      t(180, 160, "precisa, non giusta", { a: "middle", f: 10, b: true, c: C.giallo }) + t(180, 176, "errore sistematico", { a: "middle", f: 10 }) +
      t(290, 160, "né precisa né giusta", { a: "middle", f: 10, b: true, c: C.no }) + t(290, 176, "errore casuale grande", { a: "middle", f: 10 }), "Accuratezza, esattezza e precisione con tre bersagli"),
    formula: null,
    spiega: "Accuratezza = vicinanza al valore vero. Richiede due cose insieme: misure raccolte (precisione) e centrate (esattezza). Non è un numero: si esprime con errori e incertezze."
  };
  D["precisione-di-misura"] = { alias: "accuratezza-di-misura" };
  D["errore-di-zero"] = {
    svg: svg(bilancia(120, 100, disp(120, 145, ["0,003 kg", "0,003 kg"], 4)) + t(120, 70, "piatto vuoto", { a: "middle", f: 12 }) +
      t(220, 80, "senza nulla sopra", { f: 12 }) + t(220, 98, "dovrebbe segnare 0", { f: 12 }) + t(220, 124, "errore di zero = 3 g", { f: 13, b: true, c: C.no }), "Errore di zero su bilancia vuota"),
    formula: "<i>E</i><sub>0</sub> = <i>x</i><sub>indicato</sub> (con misurando nullo)",
    spiega: "È l'indicazione dello strumento quando la grandezza misurata vale zero. Se non è zero, quell'errore si aggiunge a tutte le pesate."
  };
  D["strumento-per-pesare"] = {
    svg: svg(peso(180, 112, "2 kg", true) + bilancia(180, 112, disp(180, 157, ["0,000 kg", "0,000 kg", "2,000 kg", "2,000 kg", "2,000 kg"], 6)) +
      freccia(240, 60, 240, 100, C.acc) + t(250, 74, "F = m · g", { f: 12, b: true, c: C.acc }) + t(20, 28, "la bilancia sente la forza peso e la converte in massa", { f: 11 }), "Strumento per pesare"),
    formula: "<i>m</i> = <i>F</i> / <i>g</i> &nbsp; (g = accelerazione di gravità del luogo)",
    spiega: "La bilancia misura la forza con cui la gravità tira l'oggetto e la trasforma in massa. Poiché <i>g</i> cambia da luogo a luogo, le bilance si regolano per la zona in cui si usano."
  };
  D["strumento-per-pesare-a-funzionamento-non-automatico"] = { alias: "strumento-per-pesare" };
  D["valore-di-una-grandezza"] = {
    svg: svg(t(180, 80, "m = 2,5 kg", { a: "middle", f: 34, b: true }) +
      freccia(150, 100, 150, 130, C.acc) + t(150, 146, "numero {m}", { a: "middle", f: 12, c: C.acc }) +
      freccia(218, 100, 218, 130, C.ok) + t(218, 146, "unità [m]", { a: "middle", f: 12, c: C.ok }) +
      t(180, 182, "senza l'unità il numero non dice nulla", { a: "middle", f: 11 }), "Valore di una grandezza = numero per unità"),
    formula: "<i>Q</i> = {<i>Q</i>} · [<i>Q</i>]",
    spiega: "Il valore di una grandezza è un numero moltiplicato per un'unità di misura: 2,5 kg = 2500 g è lo stesso valore scritto con unità diverse."
  };
  D["preimballaggio"] = {
    svg: svg('<g><animateTransform attributeName="transform" type="translate" values="0,-70;0,0;0,0;0,-70" keyTimes="0;0.2;0.85;1" dur="6s" repeatCount="indefinite"/>' +
      '<rect x="150" y="62" width="60" height="50" rx="3" fill="#e9c98f" stroke="' + C.linea + '"/>' + t(180, 84, "500 g", { a: "middle", f: 12, b: true }) + t(180, 100, "℮", { a: "middle", f: 14, b: true }) + '</g>' +
      bilancia(180, 112, disp(180, 157, ["0,0 g", "0,0 g", "498,7 g", "498,7 g", "498,7 g"], 6)) +
      t(20, 28, "quantità nominale scritta  ↔  quantità effettiva pesata", { f: 11 }), "Preimballaggio controllato con una bilancia"),
    formula: "scarto = <i>Q</i><sub>effettiva</sub> − <i>Q</i><sub>nominale</sub>",
    spiega: "È un prodotto confezionato senza il cliente presente, con la quantità scritta sull'etichetta. I controlli pesano le confezioni per verificare che, in media e una per una, il contenuto non sia inferiore a quanto dichiarato oltre i limiti di legge."
  };
  D["grandezza-d-influenza"] = {
    svg: svg('<rect x="40" y="40" width="16" height="110" rx="8" fill="#fff" stroke="' + C.linea + '"/><circle cx="48" cy="158" r="12" fill="' + C.no + '"/>' +
      '<rect x="44" y="90" width="8" height="64" fill="' + C.no + '"><animate attributeName="y" values="110;60;110" dur="5s" repeatCount="indefinite"/><animate attributeName="height" values="44;94;44" dur="5s" repeatCount="indefinite"/></rect>' +
      t(70, 50, "temperatura", { f: 11 }) +
      bilancia(220, 100, disp(220, 145, ["1,000 kg", "1,001 kg", "1,002 kg", "1,001 kg"], 5)) + t(220, 70, "stesso peso, letture diverse", { a: "middle", f: 11 }), "Grandezza d'influenza: la temperatura cambia la lettura"),
    formula: "<i>x</i><sub>indicato</sub> = <i>f</i>(<i>misurando</i>, <i>T</i>, <i>umidità</i>, …)",
    spiega: "È una grandezza che non si vuole misurare ma che cambia il risultato (temperatura, umidità, vibrazioni, tensione di alimentazione). Le norme fissano le condizioni in cui lo strumento deve restare nei limiti."
  };
  D["campione-di-misura"] = {
    svg: svg(peso(110, 150, "1 kg", false) + '<rect x="70" y="150" width="80" height="8" fill="#c9d3de" stroke="' + C.linea + '"/>' +
      '<circle cx="110" cy="130" r="40" fill="none" stroke="' + C.giallo + '" stroke-width="2"><animate attributeName="opacity" values="0.2;1;0.2" dur="3s" repeatCount="indefinite"/></circle>' +
      t(180, 80, "valore noto: 1,000 0 kg", { f: 12, b: true }) + t(180, 100, "incertezza: ± 0,000 1 kg", { f: 12 }) + t(180, 128, "serve da riferimento", { f: 11 }) + t(180, 144, "per tarare gli strumenti", { f: 11 }), "Campione di misura: peso di valore noto"),
    formula: "valore del campione: <i>x</i><sub>c</sub> ± <i>U</i><sub>c</sub>",
    spiega: "Un campione è un oggetto o uno strumento il cui valore è noto con una certa incertezza, usato come riferimento per confrontare e tarare altri strumenti."
  };

  function prendi(id) {
    var d = D[id], giri = 0;
    while (d && d.alias && giri++ < 3) d = D[d.alias];
    return d || null;
  }
  var stileMesso = false;
  function stile() {
    if (stileMesso) return; stileMesso = true;
    var s = document.createElement("style");
    s.textContent = ".disegno{background:#fff;border:1px solid #d5dee8;border-radius:10px;padding:10px;margin:6px 0}" +
      ".disegno-svg{width:100%;max-width:560px;height:auto;display:block;margin:0 auto}" +
      ".disegno .formula{font-family:'Cambria Math','STIX Two Math',Cambria,'Times New Roman',serif;font-size:1.15em;text-align:center;margin:10px 0 4px;padding:6px;background:#f4f7fb;border-radius:6px}" +
      ".disegno .nota{font-size:.85em;color:#55657a;margin-top:6px}" +
      "@media (prefers-reduced-motion: reduce){.disegno-svg *{animation:none!important}}";
    document.head.appendChild(s);
  }
  window.disegnoScheda = function (s) {
    var d = s && prendi(s.id);
    if (!d) return "";
    stile();
    return '<section class="sez"><h3>e) Disegno animato e formula</h3><div class="disegno">' + d.svg +
      (d.formula ? '<div class="formula">' + d.formula + '</div>' : '') +
      '<div>' + d.spiega + '</div>' +
      '<div class="nota">Illustrazione della redazione, con valori di esempio: spiega il concetto, non sostituisce la definizione ufficiale riportata sopra.</div></div></section>';
  };
  window.disegniDisponibili = function () { return Object.keys(D); };
  /* con "meno movimento" si fermano anche le animazioni SVG native */
  if (window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches) {
    document.addEventListener("DOMContentLoaded", function () {
      new MutationObserver(function () { Array.prototype.forEach.call(document.querySelectorAll(".disegno-svg"), function (e) { if (e.pauseAnimations) e.pauseAnimations(); }); })
        .observe(document.body, { childList: true, subtree: true });
    });
  }
})();
