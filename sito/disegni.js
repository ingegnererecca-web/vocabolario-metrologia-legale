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

  /* ---------- Formule in tipografia matematica (MathML, letta dal navigatore senza librerie) ---------- */
  function el(tag, x) { return '<' + tag + '>' + x + '</' + tag + '>'; }
  function I(x) { return el("mi", x); }                       /* simbolo in corsivo */
  function R(x) { return '<mi mathvariant="normal">' + x + '</mi>'; } /* simbolo dritto (unità, nomi) */
  function O(x) { return el("mo", x); }                       /* operatore */
  function N(x) { return el("mn", x); }                       /* numero */
  function T(x) { return el("mtext", String(x).replace(/ /g, "\u00a0")); }                    /* testo */
  function W() { return el("mrow", Array.prototype.join.call(arguments, "")); }
  function S(b, s) { return el("msub", W(b) + W(s)); }        /* pedice */
  function P(b, s) { return el("msup", W(b) + W(s)); }        /* esponente */
  function SP(b, s, p) { return el("msubsup", W(b) + W(s) + W(p)); }
  function F(a, b) { return el("mfrac", W(a) + W(b)); }       /* frazione */
  function Q(x) { return el("msqrt", W(x)); }                 /* radice */
  function UO(b, s, p) { return el("munderover", W(b) + W(s) + W(p)); }
  function PAR(x) { return W(O("("), x, O(")")); }
  function ABS(x) { return W('<mo fence="true" form="prefix">|</mo>', x, '<mo fence="true" form="postfix">|</mo>'); }
  function SUM(i, n) { return UO(O("∑"), W(I(i), O("="), N(1)), I(n)); }
  function BAR(x) { return '<mover accent="true">' + W(x) + O("¯") + '</mover>'; }
  function M() { return '<math display="block">' + Array.prototype.join.call(arguments, "") + '</math>'; }
  var xm = S(I("x"), T("mis")), xr = S(I("x"), T("rif")), xi = S(I("x"), I("i")), xb = BAR(I("x"));
  var Uc = S(I("u"), T("c"));
  var SC = function (n) { return '<span class="simb">' + n + '</span>'; };

  /* id → { f: formula MathML, simboli: [[simbolo, significato]], spiega?: testo se la scheda non ha disegno, fonte?: da dove viene } */
  var FORMULE = {
    "misurazione": { f: M(I("Y"), O("="), I("y"), O("±"), I("U")), simboli: [["Y", "grandezza misurata (misurando)"], ["y", "valore misurato"], ["U", "incertezza estesa"]], fonte: "JCGM 100:2008 (GUM), §7.2" },
    "risultato-di-misura": { f: M(I("Y"), O("="), I("y"), O("±"), I("U")), simboli: [["Y", "misurando"], ["y", "valore misurato attribuito"], ["U", "incertezza estesa"]], fonte: "JCGM 100:2008 (GUM), §7.2", spiega: "Il risultato di una misura non è un numero solo: è il valore trovato insieme alla sua incertezza e all'unità di misura." },
    "valore-misurato": { f: M(xb, O("="), F(N(1), I("n")), SUM("i", "n"), xi), simboli: [["x̄", "valore misurato come media delle letture"], ["x<sub>i</sub>", "singola lettura"], ["n", "numero di letture"]], fonte: "JCGM 100:2008 (GUM), §4.2.1, eq. (3)", spiega: "Quando si ripete la misura più volte, come valore misurato si usa di solito la media delle letture." },
    "valore-vero": { f: M(xm, O("="), S(I("x"), T("vero")), O("+"), I("E")), simboli: [["x<sub>mis</sub>", "valore indicato dallo strumento"], ["x<sub>vero</sub>", "valore vero, mai conosciuto esattamente"], ["E", "errore di misura, sconosciuto"]] },
    "errore-di-misura": { f: M(I("E"), O("="), xm, O("−"), xr), simboli: [["E", "errore di misura"], ["x<sub>mis</sub>", "valore misurato"], ["x<sub>rif</sub>", "valore di riferimento (campione)"]], fonte: "dalla definizione VIM 2.16" },
    "errore-di-indicazione": { f: M(I("E"), O("="), S(I("x"), T("ind")), O("−"), xr), simboli: [["x<sub>ind</sub>", "indicazione dello strumento"], ["x<sub>rif</sub>", "valore di riferimento"]] },
    "errore-di-misura-al-valore-di-riferimento": { f: M(S(I("E"), T("rif")), O("="), xm, O("−"), xr), simboli: [["E<sub>rif</sub>", "errore nel punto di misura stabilito"], ["x<sub>rif</sub>", "valore di riferimento scelto"]], spiega: "È l'errore dello strumento valutato in un punto preciso, stabilito prima (per esempio a metà della portata)." },
    "errore-intrinseco": { f: M(S(I("E"), T("int")), O("="), S(I("x"), T("ind")), O("−"), xr, T("  (condizioni di riferimento)")), simboli: [["E<sub>int</sub>", "errore intrinseco"], ["x<sub>ind</sub>", "indicazione"], ["x<sub>rif</sub>", "valore di riferimento"]], spiega: "È l'errore dello strumento misurato nelle condizioni di riferimento, cioè senza disturbi di temperatura, umidità o altro." },
    "errore-intrinseco-iniziale": { f: M(S(I("E"), T("int,0")), O("="), S(I("x"), T("ind")), O("−"), xr, T("  (prima delle prove)")), simboli: [["E<sub>int,0</sub>", "errore intrinseco misurato all'inizio delle prove"]], spiega: "È l'errore intrinseco misurato una sola volta, prima delle prove di funzionamento e di durata: serve da punto di partenza per i confronti." },
    "errore-di-durabilita": { f: M(S(I("E"), T("dur")), O("="), S(I("E"), T("int,fine")), O("−"), S(I("E"), T("int,0"))), simboli: [["E<sub>dur</sub>", "errore di durabilità"], ["E<sub>int,fine</sub>", "errore intrinseco dopo il periodo di uso o di prova"], ["E<sub>int,0</sub>", "errore intrinseco iniziale"]], spiega: "Dice quanto è cambiato l'errore dello strumento dopo un lungo periodo di uso (o una prova che lo simula)." },
    "errore-di-durabilita-significativo": { f: M(ABS(S(I("E"), T("dur"))), O(">"), S(I("E"), T("lim"))), simboli: [["E<sub>dur</sub>", "errore di durabilità"], ["E<sub>lim</sub>", "valore limite fissato dalla norma"]], spiega: "L'errore di durabilità diventa significativo quando supera il limite fissato dalla norma per quello strumento." },
    "errore-sistematico-di-misura": { f: M(S(I("E"), T("sist")), O("≈"), xb, O("−"), xr), simboli: [["x̄", "media di molte misure"], ["x<sub>rif</sub>", "valore di riferimento"]] },
    "errore-sistematico-stimato": { f: M(S('<mover accent="true">' + I("E") + O("^") + '</mover>', T("sist")), O("="), xb, O("−"), xr), simboli: [["Ê<sub>sist</sub>", "stima dell'errore sistematico (scostamento)"], ["x̄", "media delle letture"], ["x<sub>rif</sub>", "valore di riferimento"]], spiega: "L'errore sistematico vero non si conosce: se ne fa una stima con la media di molte misure di un campione." },
    "errore-sistematico-strumentale": { f: M(S(I("E"), T("sist,str")), O("="), S(xb, T("ind")), O("−"), xr), simboli: [["x̄<sub>ind</sub>", "media delle indicazioni dello strumento"], ["x<sub>rif</sub>", "valore di riferimento"]], spiega: "È la parte sistematica dell'errore dovuta allo strumento stesso." },
    "giustezza-di-misura": { f: M(I("b"), O("="), xb, O("−"), xr), simboli: [["b", "scostamento (bias): misura inversa della giustezza"], ["x̄", "media di infinite (in pratica molte) misure"], ["x<sub>rif</sub>", "valore di riferimento"]], spiega: "La giustezza dice quanto la media delle misure si avvicina al valore di riferimento. Non è un numero: si esprime con lo scostamento b, più è piccolo più la misura è giusta." },
    "errore-casuale-di-misura": { f: M(S(I("E"), T("cas,i")), O("="), xi, O("−"), xb), simboli: [["x<sub>i</sub>", "singola misura"], ["x̄", "media delle misure"]] },
    "errore-di-zero": { f: M(S(I("E"), N(0)), O("="), S(I("x"), T("ind")), ABS(W(S(I("x"), T("rif")), O("="), N(0)))), simboli: [["E<sub>0</sub>", "errore di zero"], ["x<sub>ind</sub>", "indicazione con misurando nullo"]] },
    "errore-massimo-tollerato": { f: M(ABS(I("E")), O("≤"), T("EMT"), O("⇒"), T("conforme")), simboli: [["E", "errore trovato in verifica"], ["EMT", "errore massimo tollerato fissato dalla legge o dalla norma"]] },
    "classe-di-accuratezza": { f: M(ABS(I("E")), O("≤"), S(T("EMT"), T("classe"))), simboli: [["E", "errore dello strumento"], ["EMT<sub>classe</sub>", "errore massimo tollerato previsto per quella classe"]], spiega: "Gli strumenti vengono divisi in classi: ogni classe ha i suoi limiti di errore. Uno strumento appartiene a una classe se il suo errore resta entro quei limiti." },
    "verificazione-di-uno-strumento-di-misura": { f: M(ABS(I("E")), O("≤"), T("EMT")), simboli: [["E", "errore trovato con i campioni"], ["EMT", "errore massimo tollerato"]], spiega: "Verificare vuol dire controllare, con campioni, che l'errore dello strumento resti entro i limiti di legge, e in caso positivo apporre il marchio." },
    "incertezza-di-misura": { f: M(I("y"), O("−"), I("U"), O("≤"), I("Y"), O("≤"), I("y"), O("+"), I("U")), simboli: [["y", "valore misurato"], ["U", "incertezza estesa"], ["Y", "valore del misurando"]], fonte: "JCGM 100:2008 (GUM), §6.2.1" },
    "incertezza-tipo": { f: M(I("s"), O("="), Q(W(F(N(1), W(I("n"), O("−"), N(1))), SUM("i", "n"), P(PAR(W(xi, O("−"), xb)), N(2)))), O(","), T("   "), I("u"), PAR(xb), O("="), F(I("s"), Q(I("n")))), simboli: [["s", "scarto tipo sperimentale delle letture"], ["x<sub>i</sub>", "singola lettura"], ["x̄", "media"], ["n", "numero di letture"], ["u(x̄)", "incertezza tipo della media"]], fonte: "JCGM 100:2008 (GUM), §4.2.2–4.2.3, eq. (4)–(5)" },
    "valutazione-di-tipo-a-dell-incertezza": { f: M(I("u"), PAR(xb), O("="), F(I("s"), Q(I("n"))), O("="), Q(W(F(N(1), W(I("n"), PAR(W(I("n"), O("−"), N(1))))), SUM("i", "n"), P(PAR(W(xi, O("−"), xb)), N(2))))), simboli: [["u(x̄)", "incertezza tipo della media"], ["s", "scarto tipo delle letture"], ["n", "numero di letture"]], fonte: "JCGM 100:2008 (GUM), §4.2.3, eq. (5)", spiega: "Valutazione \"di tipo A\": l'incertezza si calcola con la statistica, ripetendo la misura e guardando quanto variano le letture." },
    "valutazione-di-tipo-b-dell-incertezza": { f: M(I("u"), O("="), F(I("a"), Q(N(3)))), simboli: [["u", "incertezza tipo"], ["a", "semiampiezza dell'intervallo in cui si sa che sta il valore (es. ± a dal certificato o dalla risoluzione)"]], fonte: "JCGM 100:2008 (GUM), §4.3.7, eq. (7) (distribuzione rettangolare)", spiega: "Valutazione \"di tipo B\": l'incertezza si ricava da informazioni già note (certificati, dati del costruttore, risoluzione), senza ripetere misure. Se si sa solo che il valore sta tra −a e +a, con uguale probabilità, si usa questa formula." },
    "incertezza-tipo-relativa": { f: M(S(I("u"), T("r")), PAR(I("x")), O("="), F(W(I("u"), PAR(I("x"))), ABS(I("x")))), simboli: [["u<sub>r</sub>(x)", "incertezza tipo relativa"], ["u(x)", "incertezza tipo"], ["x", "valore misurato, diverso da zero"]], spiega: "È l'incertezza divisa per il valore misurato: permette di confrontare misure di grandezza molto diversa (spesso si dà in percentuale)." },
    "incertezza-tipo-composta": { f: M(SP(I("u"), T("c"), N(2)), PAR(I("y")), O("="), SUM("i", "N"), P(PAR(W(F(W(O("∂"), I("f")), W(O("∂"), xi)))), N(2)), P(I("u"), N(2)), PAR(xi)), simboli: [["u<sub>c</sub>(y)", "incertezza tipo composta del risultato"], ["f", "modello di misura y = f(x<sub>1</sub>, …, x<sub>N</sub>)"], ["∂f/∂x<sub>i</sub>", "coefficiente di sensibilità"], ["u(x<sub>i</sub>)", "incertezza tipo di ciascuna grandezza d'ingresso"]], fonte: "JCGM 100:2008 (GUM), §5.1.2, eq. (10) (grandezze d'ingresso non correlate)" },
    "bilancio-dell-incertezza": { f: M(Uc, O("="), Q(W(SUM("i", "N"), P(PAR(W(S(I("c"), I("i")), S(I("u"), I("i")))), N(2))))), simboli: [["u<sub>c</sub>", "incertezza tipo composta"], ["c<sub>i</sub>", "coefficiente di sensibilità del contributo i"], ["u<sub>i</sub>", "incertezza tipo del contributo i"]], fonte: "JCGM 100:2008 (GUM), §5.1.2–5.1.3", spiega: "Il bilancio è la tabella che elenca tutte le cause di incertezza, quanto pesa ciascuna e come si sommano nel risultato finale." },
    "incertezza-estesa": { f: M(I("U"), O("="), I("k"), O("·"), Uc, PAR(I("y"))), simboli: [["U", "incertezza estesa"], ["k", "fattore di copertura (di solito 2, circa 95 %)"], ["u<sub>c</sub>(y)", "incertezza tipo composta"]], fonte: "JCGM 100:2008 (GUM), §6.2.1, eq. (18)" },
    "fattore-di-copertura": { f: M(I("k"), O("="), F(I("U"), W(Uc, PAR(I("y"))))), simboli: [["k", "fattore di copertura"], ["U", "incertezza estesa"], ["u<sub>c</sub>(y)", "incertezza tipo composta"]], fonte: "JCGM 100:2008 (GUM), §6.2.1 e §6.3", spiega: "È il numero per cui si moltiplica l'incertezza tipo per ottenere un intervallo più sicuro: con k = 2 il valore cade dentro l'intervallo in circa 95 casi su 100 (distribuzione normale)." },
    "intervallo-di-copertura": { f: M(O("["), I("y"), O("−"), I("U"), O(","), I("y"), O("+"), I("U"), O("]")), simboli: [["y", "valore misurato"], ["U", "incertezza estesa"]], spiega: "È l'intervallo, attorno al valore misurato, che contiene il valore della grandezza con una probabilità dichiarata (per esempio 95 %)." },
    "probabilita-di-copertura": { f: M(I("p"), O("="), R("Pr"), O("{"), I("y"), O("−"), I("U"), O("≤"), I("Y"), O("≤"), I("y"), O("+"), I("U"), O("}")), simboli: [["p", "probabilità di copertura (es. 0,95)"], ["Y", "valore del misurando"], ["y ± U", "intervallo di copertura"]], spiega: "È la probabilità che il valore della grandezza stia davvero dentro l'intervallo dichiarato." },
    "incertezza-obiettivo": { f: M(I("U"), O("≤"), S(I("U"), T("obiettivo"))), simboli: [["U", "incertezza ottenuta"], ["U<sub>obiettivo</sub>", "incertezza massima decisa in anticipo per l'uso previsto"]], spiega: "È l'incertezza massima che si decide prima di misurare, in base all'uso del risultato. La misura è adatta allo scopo se la sua incertezza non la supera." },
    "modello-di-misura": { f: M(I("Y"), O("="), I("f"), PAR(W(S(I("X"), N(1)), O(","), S(I("X"), N(2)), O(","), O("…"), O(","), S(I("X"), I("N"))))), simboli: [["Y", "grandezza d'uscita (misurando)"], ["X<sub>1</sub> … X<sub>N</sub>", "grandezze d'ingresso (letture, correzioni, temperature…)"], ["f", "relazione matematica che le lega"]], fonte: "JCGM 100:2008 (GUM), §4.1.1, eq. (1)", spiega: "È la formula che dice come il risultato dipende da tutte le grandezze che entrano nella misura." },
    "grandezza-d-ingresso-in-un-modello-di-misura": { f: M(I("Y"), O("="), I("f"), PAR(W(S(I("X"), N(1)), O(","), O("…"), O(","), S(I("X"), I("N"))))), simboli: [["X<sub>i</sub>", "grandezze d'ingresso"]], fonte: "JCGM 100:2008 (GUM), §4.1.1, eq. (1)", spiega: "Sono le grandezze che servono per calcolare il risultato: letture, correzioni, temperatura, valori dei campioni." },
    "grandezza-d-uscita-in-un-modello-di-misura": { f: M(I("Y"), O("="), I("f"), PAR(W(S(I("X"), N(1)), O(","), O("…"), O(","), S(I("X"), I("N"))))), simboli: [["Y", "grandezza d'uscita: il misurando calcolato"]], fonte: "JCGM 100:2008 (GUM), §4.1.1, eq. (1)", spiega: "È la grandezza che si ottiene alla fine, calcolata dal modello di misura a partire dalle grandezze d'ingresso." },
    "taratura": { f: M(I("C"), O("="), xr, O("−"), S(I("x"), T("ind")), O("="), O("−"), I("E"), O(","), T("   "), S(I("x"), T("corr")), O("="), S(I("x"), T("ind")), O("+"), I("C")), simboli: [["C", "correzione"], ["x<sub>rif</sub>", "valore del campione"], ["x<sub>ind</sub>", "indicazione dello strumento"], ["x<sub>corr</sub>", "valore corretto"]] },
    "curva-di-taratura": { f: M(I("y"), O("="), I("f"), PAR(I("x")), O("⇔"), I("x"), O("="), P(I("f"), W(O("−"), N(1))), PAR(I("y"))), simboli: [["x", "valore della grandezza (dal campione)"], ["y", "indicazione dello strumento"], ["f<sup>−1</sup>", "funzione inversa: dalla lettura al valore"]], spiega: "È la curva che lega l'indicazione dello strumento al valore vero della grandezza, ottenuta con i campioni." },
    "diagramma-di-taratura": { f: M(I("x"), O("∈"), O("["), P(I("f"), W(O("−"), N(1))), PAR(I("y")), O("−"), I("U"), O(","), P(I("f"), W(O("−"), N(1))), PAR(I("y")), O("+"), I("U"), O("]")), simboli: [["y", "indicazione"], ["U", "incertezza"]], spiega: "È la curva di taratura disegnata come una striscia larga quanto l'incertezza: a ogni lettura corrisponde un intervallo di valori." },
    "ripetibilita-di-misura": { f: M(S(I("s"), T("r")), O("="), Q(W(F(N(1), W(I("n"), O("−"), N(1))), SUM("i", "n"), P(PAR(W(xi, O("−"), xb)), N(2))))), simboli: [["s<sub>r</sub>", "scarto tipo di ripetibilità"], ["x<sub>i</sub>", "letture nelle stesse condizioni"], ["n", "numero di letture"]] },
    "precisione-di-misura": { f: M(I("s"), O("="), Q(W(F(N(1), W(I("n"), O("−"), N(1))), SUM("i", "n"), P(PAR(W(xi, O("−"), xb)), N(2))))), simboli: [["s", "scarto tipo: più è piccolo, più la misura è precisa"]] },
    "precisione-intermedia": { f: M(S(I("s"), T("r")), O("≤"), S(I("s"), T("I")), O("≤"), S(I("s"), T("R"))), simboli: [["s<sub>r</sub>", "scarto tipo di ripetibilità"], ["s<sub>I</sub>", "scarto tipo di precisione intermedia (stesso laboratorio, giorni o operatori diversi)"], ["s<sub>R</sub>", "scarto tipo di riproducibilità"]], spiega: "Sta a metà tra ripetibilità e riproducibilità: stesso laboratorio e stesso metodo, ma in giorni diversi o con operatori diversi." },
    "condizione-di-precisione-intermedia": { alias: "precisione-intermedia" },
    "riproducibilita-di-misura": { f: M(S(I("s"), T("R")), O("≥"), S(I("s"), T("r"))), simboli: [["s<sub>R</sub>", "scarto tipo di riproducibilità"], ["s<sub>r</sub>", "scarto tipo di ripetibilità"]] },
    "compatibilita-metrologica": { f: M(ABS(W(S(I("y"), N(1)), O("−"), S(I("y"), N(2)))), O("≤"), I("κ"), O("·"), Q(W(SP(I("u"), N(1), N(2)), O("+"), SP(I("u"), N(2), N(2))))), simboli: [["y<sub>1</sub>, y<sub>2</sub>", "due risultati della stessa grandezza"], ["u<sub>1</sub>, u<sub>2</sub>", "loro incertezze tipo (risultati indipendenti)"], ["κ", "fattore scelto (per esempio 2)"]], fonte: "dalla definizione VIM 2.47 e sua nota", spiega: "Due risultati sono compatibili se la loro differenza è piccola rispetto alle loro incertezze messe insieme." },
    "risoluzione": { f: M(S(I("u"), T("ris")), O("="), F(I("d"), Q(N(12)))), simboli: [["d", "risoluzione: il più piccolo passo leggibile"], ["u<sub>ris</sub>", "incertezza tipo dovuta alla risoluzione"]], fonte: "JCGM 100:2008 (GUM), §F.2.2.1" },
    "risoluzione-di-un-dispositivo-visualizzatore": { alias: "risoluzione" },
    "soglia-di-discriminazione": { f: M(S(I("Δx"), T("min")), O(":"), T(" la più piccola "), I("Δx"), T(" per cui "), I("Δy"), O("≠"), N(0)), simboli: [["Δx", "piccola variazione della grandezza misurata"], ["Δy", "variazione dell'indicazione"]], spiega: "È la variazione più piccola della grandezza che fa cambiare in modo percepibile l'indicazione dello strumento." },
    "banda-morta": { f: M(I("Δy"), O("="), N(0), T("  per  "), I("x"), O("∈"), O("["), S(I("x"), N(1)), O(","), S(I("x"), N(2)), O("]")), simboli: [["[x<sub>1</sub>, x<sub>2</sub>]", "intervallo in cui l'indicazione non si muove quando la grandezza cambia verso"]], spiega: "È la zona in cui si può variare la grandezza, invertendo il verso, senza che l'indicazione cambi." },
    "sensibilita-di-un-sistema-di-misura": { f: M(I("S"), O("="), F(I("Δy"), I("Δx"))), simboli: [["S", "sensibilità"], ["Δy", "variazione dell'indicazione"], ["Δx", "variazione della grandezza misurata"]], fonte: "dalla definizione VIM 4.12" },
    "selettivita-di-un-sistema-di-misura": { f: M(F(W(O("∂"), I("y")), W(O("∂"), S(I("Q"), I("j")))), O("≈"), N(0), T("  per ogni "), I("j"), O("≠"), I("i")), simboli: [["y", "indicazione"], ["Q<sub>i</sub>", "grandezza che si vuole misurare"], ["Q<sub>j</sub>", "altre grandezze presenti"]], spiega: "Uno strumento è selettivo se risponde solo alla grandezza da misurare e non alle altre presenti insieme." },
    "deriva-strumentale": { f: M(I("D"), O("="), F(W(O("Δ"), S(I("x"), T("ind"))), W(O("Δ"), I("t")))), simboli: [["D", "deriva"], ["Δx<sub>ind</sub>", "variazione dell'indicazione con lo stesso misurando"], ["Δt", "intervallo di tempo"]] },
    "stabilita-di-uno-strumento-di-misura": { f: M(ABS(W(S(I("x"), T("ind")), PAR(W(I("t"), O("+"), O("Δ"), I("t"))), O("−"), S(I("x"), T("ind")), PAR(I("t")))), O("≤"), S(I("δ"), T("amm"))), simboli: [["x<sub>ind</sub>(t)", "indicazione allo stesso misurando nel tempo"], ["δ<sub>amm</sub>", "variazione ammessa"]], spiega: "Uno strumento è stabile se, con la stessa grandezza da misurare, la sua indicazione resta costante nel tempo." },
    "grandezza-d-influenza": { f: M(S(I("x"), T("ind")), O("="), I("f"), PAR(W(I("Y"), O(","), I("T"), O(","), I("φ"), O(","), O("…")))), simboli: [["Y", "misurando"], ["T", "temperatura"], ["φ", "umidità relativa"]] },
    "fattore-d-influenza": { alias: "grandezza-d-influenza" },
    "variazione-dovuta-a-una-grandezza-d-influenza": { f: M(O("Δ"), I("x"), O("="), I("x"), PAR(S(I("I"), N(2))), O("−"), I("x"), PAR(S(I("I"), N(1)))), simboli: [["x(I<sub>1</sub>), x(I<sub>2</sub>)", "indicazioni con lo stesso misurando e due valori diversi della grandezza d'influenza"]], spiega: "È di quanto cambia l'indicazione quando cambia solo una grandezza d'influenza (per esempio la temperatura), con tutto il resto uguale." },
    "tempo-di-risposta-al-gradino": { f: M(ABS(W(I("y"), PAR(I("t")), O("−"), S(I("y"), O("∞")))), O("≤"), I("ε"), T("  per ogni "), I("t"), O("≥"), S(I("t"), T("r"))), simboli: [["t<sub>r</sub>", "tempo di risposta"], ["y<sub>∞</sub>", "indicazione finale stabile"], ["ε", "scostamento ammesso"]], spiega: "Se la grandezza cambia di colpo, è il tempo che serve all'indicazione per arrivare e restare vicino al nuovo valore." },
    "azzeramento-di-un-sistema-di-misura": { f: M(S(I("x"), T("ind")), ABS(W(I("Y"), O("="), N(0))), O("="), N(0)), simboli: [["x<sub>ind</sub>", "indicazione quando il misurando vale zero"]], spiega: "Azzerare vuol dire regolare lo strumento perché indichi zero quando la grandezza misurata vale zero." },
    "regolazione-di-un-sistema-di-misura": { f: M(ABS(S(I("E"), T("dopo"))), O("<"), ABS(S(I("E"), T("prima")))), simboli: [["E", "errore dello strumento prima e dopo la regolazione"]], spiega: "Regolare vuol dire intervenire sullo strumento perché le sue indicazioni si avvicinino ai valori giusti. Non va confusa con la taratura, che misura l'errore senza toccare lo strumento." },
    "divisione-di-verifica": { f: M(I("n"), O("="), F(T("Max"), I("e"))), simboli: [["n", "numero di divisioni di verifica"], ["Max", "portata massima"], ["e", "divisione di verifica"]] },
    "numero-di-divisioni-di-verifica": { f: M(I("n"), O("="), F(T("Max"), I("e"))), simboli: [["n", "numero di divisioni di verifica"], ["Max", "portata massima"], ["e", "divisione di verifica"]], spiega: "Dice in quanti passi di verifica è divisa la portata della bilancia: insieme a e decide la classe." },
    "intervallo-di-misura": { f: M(O("["), T("Min"), O(","), T("Max"), O("]")), simboli: [["Min", "valore più piccolo misurabile entro gli errori ammessi"], ["Max", "valore più grande misurabile entro gli errori ammessi"]], spiega: "È l'insieme dei valori che lo strumento misura rispettando i suoi limiti di errore." },
    "intervallo-di-indicazione": { f: M(O("["), S(I("x"), T("min")), O(","), S(I("x"), T("max")), O("]")), simboli: [["x<sub>min</sub>, x<sub>max</sub>", "indicazione minima e massima possibili"]], spiega: "Sono tutti i valori che lo strumento può mostrare, dal più piccolo al più grande." },
    "intervallo-nominale-di-indicazione": { alias: "intervallo-di-indicazione" },
    "ampiezza-dell-intervallo-nominale-di-indicazione": { f: M(I("A"), O("="), ABS(W(S(I("x"), T("max")), O("−"), S(I("x"), T("min"))))), simboli: [["A", "ampiezza (per esempio da −10 V a +10 V: 20 V)"]], fonte: "dalla definizione VIM 4.5 e suo esempio", spiega: "È la differenza tra il valore più alto e il più basso che lo strumento può indicare." },
    "valore-di-una-grandezza": { f: M(I("Q"), O("="), O("{"), I("Q"), O("}"), O("·"), O("["), I("Q"), O("]")), simboli: [["Q", "grandezza"], ["{Q}", "valore numerico"], ["[Q]", "unità di misura"]], fonte: "ISO 80000-1" },
    "valore-numerico-di-una-grandezza": { f: M(O("{"), I("Q"), O("}"), O("="), F(I("Q"), W(O("["), I("Q"), O("]")))), simboli: [["{Q}", "valore numerico"], ["[Q]", "unità scelta"]], fonte: "ISO 80000-1", spiega: "È il numero che si ottiene dividendo la grandezza per l'unità: 2,5 kg ha valore numerico 2,5 in chilogrammi e 2500 in grammi." },
    "unita-di-misura": { f: M(I("Q"), O("="), O("{"), I("Q"), O("}"), O("·"), O("["), I("Q"), O("]"), O(","), T("   es. "), I("m"), O("="), N("2,5"), T(" "), R("kg")), simboli: [["[Q]", "unità di misura"]], spiega: "L'unità è la grandezza di riferimento con cui si confrontano le altre della stessa specie." },
    "equazione-tra-grandezze": { f: M(I("v"), O("="), F(I("l"), I("t"))), simboli: [["v", "velocità"], ["l", "lunghezza percorsa"], ["t", "tempo"]], spiega: "È una relazione tra grandezze che vale qualunque unità si usi." },
    "equazione-tra-unita": { f: M(O("["), I("v"), O("]"), O("="), F(W(O("["), I("l"), O("]")), W(O("["), I("t"), O("]"))), O(","), T("   "), N(1), T(" "), R("m/s"), O("="), F(W(N(1), T(" "), R("m")), W(N(1), T(" "), R("s")))), simboli: [["[ ]", "unità della grandezza"]], spiega: "È una relazione tra unità di misura, ricavata dall'equazione tra grandezze." },
    "equazione-tra-valori-numerici": { f: M(S(O("{") + I("v") + O("}"), R("km/h")), O("="), N("3,6"), O("·"), S(O("{") + I("v") + O("}"), R("m/s"))), simboli: [["{v}", "valore numerico della velocità nelle due unità"]], spiega: "È una relazione tra i soli numeri: vale solo per le unità indicate." },
    "fattore-di-conversione-tra-unita": { f: M(N(1), T(" "), R("km/h"), O("="), F(N(1), N("3,6")), T(" "), R("m/s")), simboli: [["1/3,6", "fattore di conversione da km/h a m/s"]], spiega: "È il numero che serve per passare da un'unità a un'altra della stessa grandezza." },
    "dimensione-di-una-grandezza": { f: M(R("dim"), T(" "), I("Q"), O("="), P(R("L"), I("α")), P(R("M"), I("β")), P(R("T"), I("γ")), P(R("I"), I("δ")), P(R("Θ"), I("ε")), P(R("N"), I("ζ")), P(R("J"), I("η"))), simboli: [["L, M, T, I, Θ, N, J", "dimensioni di lunghezza, massa, tempo, corrente elettrica, temperatura, quantità di sostanza, intensità luminosa"], ["α … η", "esponenti (numeri interi o frazioni)"]], fonte: "ISO 80000-1; Brochure SI (BIPM), 9ª ed., §2.3.3", spiega: "Dice di quali grandezze di base è fatta una grandezza: per esempio la velocità ha dimensione L·T<sup>−1</sup>." },
    "grandezza-adimensionale": { f: M(R("dim"), T(" "), I("Q"), O("="), N(1)), simboli: [["dim Q = 1", "tutti gli esponenti delle dimensioni sono zero"]], fonte: "ISO 80000-1", spiega: "È una grandezza senza dimensione, come un rapporto tra due lunghezze o un numero di oggetti." },
    "grandezza-derivata": { f: M(I("v"), O("="), F(I("l"), I("t")), O(","), T("   "), R("dim"), T(" "), I("v"), O("="), R("L"), O("·"), P(R("T"), W(O("−"), N(1)))), simboli: [["v", "velocità, ricavata da lunghezza l e tempo t"]], spiega: "È una grandezza che si ottiene da quelle di base con una formula (velocità, forza, pressione…)." },
    "unita-derivata": { f: M(N(1), T(" "), R("N"), O("="), N(1), T(" "), R("kg"), O("·"), R("m"), O("·"), P(R("s"), W(O("−"), N(2)))), simboli: [["N", "newton, unità di forza"]], fonte: "Brochure SI (BIPM), 9ª ed., tab. 4", spiega: "È un'unità ottenuta combinando le unità di base, come il newton per la forza." },
    "unita-derivata-coerente": { f: M(N(1), T(" "), R("Pa"), O("="), N(1), T(" "), F(R("N"), P(R("m"), N(2)))), simboli: [["Pa", "pascal, unità di pressione"]], fonte: "Brochure SI (BIPM), 9ª ed., §2.3.4", spiega: "È coerente perché nella formula non compare nessun numero diverso da 1." },
    "multiplo-di-un-unita": { f: M(N(1), T(" "), R("km"), O("="), P(N(10), N(3)), T(" "), R("m")), simboli: [["k", "prefisso chilo = 10<sup>3</sup>"]], fonte: "Brochure SI (BIPM), 9ª ed., tab. 7", spiega: "È un'unità più grande ottenuta moltiplicando per una potenza di dieci." },
    "sottomultiplo-di-un-unita": { f: M(N(1), T(" "), R("mg"), O("="), P(N(10), W(O("−"), N(3))), T(" "), R("g")), simboli: [["m", "prefisso milli = 10<sup>−3</sup>"]], fonte: "Brochure SI (BIPM), 9ª ed., tab. 7", spiega: "È un'unità più piccola ottenuta dividendo per una potenza di dieci." },
    "strumento-per-pesare": { f: M(I("m"), O("="), F(I("F"), I("g"))), simboli: [["m", "massa"], ["F", "forza peso sul piatto"], ["g", "accelerazione di gravità del luogo"]] },
    "strumento-per-pesare-a-funzionamento-non-automatico": { alias: "strumento-per-pesare" },
    "strumento-di-misura": { f: M(S(I("x"), T("ind")), O("="), I("f"), PAR(I("Y"))), simboli: [["Y", "grandezza misurata"], ["x<sub>ind</sub>", "indicazione"]], spiega: "Uno strumento trasforma la grandezza da misurare in un'indicazione leggibile." },
    "trasduttore-di-misura": { f: M(I("y"), O("="), I("f"), PAR(I("x"))), simboli: [["x", "grandezza d'ingresso (per esempio la forza)"], ["y", "grandezza d'uscita (per esempio una tensione elettrica)"]], spiega: "Trasforma una grandezza in un'altra legata alla prima da una legge nota, come la cella di carico che trasforma la forza in segnale elettrico." },
    "preimballaggio": { f: M(I("δ"), O("="), S(I("Q"), T("eff")), O("−"), S(I("Q"), T("n"))), simboli: [["Q<sub>eff</sub>", "quantità effettiva nella confezione"], ["Q<sub>n</sub>", "quantità nominale scritta sull'etichetta"], ["δ", "scarto"]] },
    "campione-di-misura": { f: M(S(I("x"), T("c")), O("±"), S(I("U"), T("c"))), simboli: [["x<sub>c</sub>", "valore del campione"], ["U<sub>c</sub>", "incertezza del campione"]] },
    "riferibilita-metrologica": { f: M(SP(I("u"), T("str"), N(2)), O("="), SP(I("u"), T("camp"), N(2)), O("+"), SP(I("u"), T("conf"), N(2)), O("+"), O("…")), simboli: [["u<sub>str</sub>", "incertezza dello strumento"], ["u<sub>camp</sub>", "incertezza del campione usato"], ["u<sub>conf</sub>", "incertezza del confronto"]] },
    "catena-di-riferibilita-metrologica": { alias: "riferibilita-metrologica" },
    "gerarchia-di-taratura": { alias: "riferibilita-metrologica" },
    "riferibilita-metrologica-a-un-unita-di-misura": { alias: "riferibilita-metrologica" },
    "verification-scale-interval-e": { alias: "divisione-di-verifica" }
  };
  /* la stessa scheda illustrata per i campioni dei vari livelli */
  ["campione-di-lavoro", "campione-di-riferimento", "campione-internazionale", "campione-nazionale", "campione-primario", "campione-secondario", "campione-viaggiatore"].forEach(function (k) { if (!D[k]) D[k] = { alias: "campione-di-misura" }; if (!FORMULE[k]) FORMULE[k] = { alias: "campione-di-misura" }; });
  ["catena-di-riferibilita-metrologica", "gerarchia-di-taratura"].forEach(function (k) { if (!D[k]) D[k] = { alias: "riferibilita-metrologica" }; });
  if (!D["verificazione-di-uno-strumento-di-misura"]) D["verificazione-di-uno-strumento-di-misura"] = { alias: "errore-massimo-tollerato" };
  if (!D["classe-di-accuratezza"]) D["classe-di-accuratezza"] = { alias: "errore-massimo-tollerato" };
  if (!D["giustezza-di-misura"]) D["giustezza-di-misura"] = { alias: "errore-sistematico-di-misura" };
  if (!D["errore-sistematico-stimato"]) D["errore-sistematico-stimato"] = { alias: "errore-sistematico-di-misura" };
  if (!D["errore-sistematico-strumentale"]) D["errore-sistematico-strumentale"] = { alias: "errore-sistematico-di-misura" };
  if (!D["numero-di-divisioni-di-verifica"]) D["numero-di-divisioni-di-verifica"] = { alias: "divisione-di-verifica" };
  if (!D["fattore-d-influenza"]) D["fattore-d-influenza"] = { alias: "grandezza-d-influenza" };
  if (!D["variazione-dovuta-a-una-grandezza-d-influenza"]) D["variazione-dovuta-a-una-grandezza-d-influenza"] = { alias: "grandezza-d-influenza" };
  if (!D["valutazione-di-tipo-a-dell-incertezza"]) D["valutazione-di-tipo-a-dell-incertezza"] = { alias: "incertezza-tipo" };
  if (!D["fattore-di-copertura"]) D["fattore-di-copertura"] = { alias: "incertezza-estesa" };
  if (!D["intervallo-di-copertura"]) D["intervallo-di-copertura"] = { alias: "incertezza-di-misura" };
  if (!D["risultato-di-misura"]) D["risultato-di-misura"] = { alias: "incertezza-di-misura" };
  if (!D["valore-misurato"]) D["valore-misurato"] = { alias: "ripetibilita-di-misura" };
  if (!D["bilancio-dell-incertezza"]) D["bilancio-dell-incertezza"] = { alias: "incertezza-tipo-composta" };
  if (!D["stabilita-di-uno-strumento-di-misura"]) D["stabilita-di-uno-strumento-di-misura"] = { alias: "deriva-strumentale" };
  if (!D["valore-numerico-di-una-grandezza"]) D["valore-numerico-di-una-grandezza"] = { alias: "valore-di-una-grandezza" };
  if (!D["unita-di-misura"]) D["unita-di-misura"] = { alias: "valore-di-una-grandezza" };
  if (!D["strumento-di-misura"]) D["strumento-di-misura"] = { alias: "strumento-per-pesare" };
  if (!D["errore-intrinseco"]) D["errore-intrinseco"] = { alias: "errore-di-misura" };
  if (!D["errore-intrinseco-iniziale"]) D["errore-intrinseco-iniziale"] = { alias: "errore-di-misura" };
  if (!D["errore-di-misura-al-valore-di-riferimento"]) D["errore-di-misura-al-valore-di-riferimento"] = { alias: "errore-di-misura" };

  function segui(tab, id) { var d = tab[id], giri = 0; while (d && d.alias && giri++ < 4) d = tab[d.alias]; return d || null; }
  function prendi(id) {
    var dis = segui(D, id), fo = FORMULE[id] && !FORMULE[id].alias ? FORMULE[id] : segui(FORMULE, id);
    if (!dis && !fo) return null;
    return { svg: dis && dis.svg, spiega: (FORMULE[id] && FORMULE[id].spiega) || (D[id] && D[id].spiega) || (fo && fo.spiega) || (dis && dis.spiega) || "", fo: fo };
  }
  var stileMesso = false;
  function stile() {
    if (stileMesso) return; stileMesso = true;
    var s = document.createElement("style");
    s.textContent = ".disegno{background:#fff;border:1px solid #d5dee8;border-radius:10px;padding:10px;margin:6px 0}" +
      ".disegno-svg{width:100%;max-width:560px;height:auto;display:block;margin:0 auto}" +
      ".disegno .formula{text-align:center;margin:10px 0 6px;padding:10px 6px;background:#f4f7fb;border-radius:6px;overflow-x:auto}" +
      ".disegno math{font-family:'STIX Two Math','Cambria Math','Latin Modern Math',math;font-size:1.35em}" +
      ".disegno table.simboli{border-collapse:collapse;margin:4px auto 8px;font-size:.92em}.disegno table.simboli td{padding:2px 8px;border-bottom:1px solid #e3e9f0;vertical-align:top}" +
      ".disegno td.simb{font-family:'STIX Two Math','Cambria Math','Times New Roman',serif;font-style:italic;white-space:nowrap;text-align:right}" +
      ".disegno .nota{font-size:.85em;color:#55657a;margin-top:6px}" +
      "@media (prefers-reduced-motion: reduce){.disegno-svg *{animation:none!important}}";
    document.head.appendChild(s);
  }
  window.disegnoScheda = function (s) {
    var d = s && prendi(s.id);
    if (!d) return "";
    stile();
    var fo = d.fo, h = '<section class="sez"><h3>Illustrazione: ' + (d.svg ? 'disegno animato e formula' : 'formula') + '</h3><div class="disegno">' + (d.svg || '');
    if (fo && fo.f) {
      h += '<div class="formula">' + fo.f + '</div>';
      if (fo.simboli && fo.simboli.length) h += '<table class="simboli"><tbody>' + fo.simboli.map(function (r) { return '<tr><td class="simb">' + r[0] + '</td><td>' + r[1] + '</td></tr>'; }).join('') + '</tbody></table>';
      if (fo.fonte) h += '<div class="nota">Riferimento della formula: ' + fo.fonte + '.</div>';
    }
    h += '<div>' + d.spiega + '</div>' +
      '<div class="nota">' + (d.svg ? 'Illustrazione della redazione, con valori di esempio' : 'Formula della redazione') + ': spiega il concetto, non sostituisce la definizione ufficiale riportata qui sotto.</div></div></section>';
    return h;
  };
  window.disegniDisponibili = function () { var k = {}; Object.keys(D).concat(Object.keys(FORMULE)).forEach(function (x) { k[x] = 1; }); return Object.keys(k); };
  /* con "meno movimento" si fermano anche le animazioni SVG native */
  if (window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches) {
    document.addEventListener("DOMContentLoaded", function () {
      new MutationObserver(function () { Array.prototype.forEach.call(document.querySelectorAll(".disegno-svg"), function (e) { if (e.pauseAnimations) e.pauseAnimations(); }); })
        .observe(document.body, { childList: true, subtree: true });
    });
  }
})();
