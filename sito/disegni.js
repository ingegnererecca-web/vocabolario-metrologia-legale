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
    return '<g><g class="sb" data-xy="' + x + ',' + y + '">' +
      '<rect x="' + (x - 70) + '" y="' + (y + 18) + '" width="140" height="44" rx="6" fill="#dfe6ee" stroke="' + C.linea + '"/>' +
      '<rect x="' + (x - 80) + '" y="' + (y + 8) + '" width="160" height="10" rx="3" fill="#c9d3de" stroke="' + C.linea + '"/>' +
      '<rect x="' + (x - 46) + '" y="' + (y + 28) + '" width="92" height="24" rx="3" fill="#102030"/></g>' +
      (displayHtml || '') + '</g>';
  }
  function peso(x, y, etichetta, cade) {
    var g = '<g>' + (cade ? '<animateTransform attributeName="transform" type="translate" values="0,-70;0,0;0,0;0,-70" keyTimes="0;0.2;0.85;1" dur="6s" repeatCount="indefinite"/>' : '') +
      '<g class="sp" data-xy="' + x + ',' + y + '" data-l="' + etichetta + '"><path d="M' + (x - 22) + ' ' + y + ' L' + (x + 22) + ' ' + y + ' L' + (x + 16) + ' ' + (y - 30) + ' L' + (x - 16) + ' ' + (y - 30) + ' Z" fill="#8a96a3" stroke="' + C.linea + '"/>' +
      '<rect x="' + (x - 6) + '" y="' + (y - 38) + '" width="12" height="8" rx="2" fill="#8a96a3" stroke="' + C.linea + '"/>' +
      t(x, y - 10, etichetta, { a: "middle", f: 10, c: "#fff", b: true }) + '</g></g>';
    return g;
  }
  function bersaglio(cx, cy, colpi, colore, centro) {
    var h = [44, 30, 16].map(function (r) { return '<circle cx="' + cx + '" cy="' + cy + '" r="' + r + '" fill="none" stroke="' + C.tenue + '"/>'; }).join('') +
      '<circle cx="' + cx + '" cy="' + cy + '" r="3.5" fill="' + (centro || "#1f4fd1") + '" stroke="#fff"/>';
    colpi.forEach(function (p, i) {
      h += '<circle cx="' + (cx + p[0]) + '" cy="' + (cy + p[1]) + '" r="4" fill="#f2d21b" stroke="#6b5a00" stroke-width="0.8" opacity="0">' +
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
      t(20, 28, "si appoggia l'oggetto → si confronta → si legge", { f: 12 }) + t(268, 150, "y ± U", { f: 13, b: true }) + t(268, 168, "U = 0,001 kg", { f: 11 }), "Una bilancia misura la massa di un peso"),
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
    svg: svg(bersaglio(110, 100, [[6, -4], [-5, 7], [9, 3], [-2, -8], [4, 9], [-8, -1]], null, C.no) + t(110, 170, "centro mai visto esattamente", { a: "middle", f: 10 }) +
      gauss(265, 150, 150, 80) + '<line x1="265" y1="150" x2="265" y2="62" stroke="' + C.no + '" stroke-dasharray="4 3"/>' + t(265, 56, "valore vero (ignoto)", { a: "middle", f: 11, c: C.no }) +
      t(265, 170, "misure distribuite attorno", { a: "middle", f: 10 }), "Il valore vero è il centro ideale, mai conosciuto esattamente"),
    formula: "<i>x</i><sub>misurato</sub> = <i>x</i><sub>vero</sub> + <i>E</i> &nbsp; (con <i>E</i> errore, sconosciuto)",
    spiega: "Ogni misura si avvicina al valore vero ma non lo raggiunge mai con certezza: per questo si usa un valore di riferimento (campione) e si dichiara l'incertezza."
  };
  D["errore-di-misura"] = {
    svg: svg(peso(140, 112, "1 kg", true) + bilancia(140, 112, disp(140, 157, ["0,000 kg", "0,000 kg", "1,002 kg", "1,002 kg", "1,002 kg"], 6)) +
      t(226, 62, "valore di riferimento:", { f: 11 }) + t(226, 76, "1,000 kg", { f: 11, b: true }) + t(226, 94, "indicazione: 1,002 kg", { f: 11 }) +
      t(226, 118, "errore = +0,002 kg", { f: 13, b: true, c: C.no }) + t(226, 138, "(la bilancia indica", { f: 11 }) + t(226, 152, " 2 grammi in più)", { f: 11 }) +
      t(20, 28, "Si pesa un peso campione di valore noto", { f: 11 }), "Errore di misura su una bilancia"),
    formula: "<i>E</i> = <i>x</i><sub>misurato</sub> − <i>x</i><sub>riferimento</sub>",
    spiega: "L'errore è la differenza tra ciò che lo strumento indica e il valore di riferimento (per esempio un peso campione). Positivo: lo strumento segna in più; negativo: segna in meno."
  };
  D["errore-di-indicazione"] = { alias: "errore-di-misura" };
  D["errore-sistematico-di-misura"] = {
    svg: svg(bersaglio(100, 100, [[20, -14], [24, -10], [18, -18], [23, -15], [21, -11], [26, -16]]) + '<circle cx="122" cy="86" r="4" fill="#d9241b" stroke="#fff"/>' +
      freccia(100, 100, 118, 88, C.no) + t(200, 70, "valori misurati spostati", { f: 12 }) + t(200, 88, "dalla stessa parte:", { f: 12 }) + t(200, 112, "errore sistematico", { f: 13, b: true, c: C.no }) +
      t(200, 132, "la taratura lo stima", { f: 11 }), "Errore sistematico: misure spostate sempre nello stesso verso"),
    formula: "<i>E</i><sub>sist</sub> ≈ <i>x̄</i> − <i>x</i><sub>riferimento</sub> &nbsp; (<i>x̄</i> = media di molte misure)",
    spiega: "È la parte dell'errore di misura che, nelle misurazioni ripetute, resta costante o varia in modo prevedibile. Facendo la media non sparisce: si stima con la taratura (confronto con un campione di misura) e si riduce con la regolazione."
  };
  D["errore-casuale-di-misura"] = {
    svg: svg(bersaglio(100, 100, [[8, -12], [-14, 5], [11, 13], [-6, -16], [15, 2], [-10, 12]]) + t(200, 70, "i valori misurati si sparpagliano", { f: 12 }) + t(200, 88, "a caso attorno alla media:", { f: 12 }) +
      t(200, 112, "errore casuale", { f: 13, b: true, c: C.acc }) + '<circle cx="100.7" cy="100.7" r="4" fill="#d9241b" stroke="#fff"/><circle cx="100" cy="100" r="2" fill="#1f4fd1"/>'  + t(200, 132, "si riduce facendo la media", { f: 11 }) + t(200, 148, "di più valori misurati", { f: 11 }), "Errore casuale: misure sparse a caso"),
    formula: "<i>E</i><sub>cas, i</sub> = <i>x</i><sub>i</sub> − <i>x̄</i>",
    spiega: "È la parte dell'errore che cambia in modo imprevedibile da una misura all'altra (vibrazioni, correnti d'aria, rumore elettrico). Non si corregge, ma si stima e si riduce ripetendo le misure."
  };
  D["incertezza-di-misura"] = {
    svg: svg(gauss(180, 160, 260, 110) +
      '<rect x="130" y="50" width="100" height="110" fill="' + C.acc + '" opacity="0.15"><animate attributeName="width" values="0;100;100" dur="4s" repeatCount="indefinite"/><animate attributeName="x" values="180;130;130" dur="4s" repeatCount="indefinite"/></rect>' +
      '<line x1="180" y1="50" x2="180" y2="160" stroke="' + C.linea + '" stroke-dasharray="4 3"/>' + t(180, 178, "y = 1,002 kg", { a: "middle", f: 12, b: true }) +
      t(130, 192, "y − U", { a: "middle", f: 11 }) + t(230, 192, "y + U", { a: "middle", f: 11 }) + t(180, 38, "intervallo in cui si trova, con alta probabilità, il valore", { a: "middle", f: 11 }), "Incertezza: fascia attorno al valore misurato"),
    formula: "<i>m</i> = (1,002 ± 0,001) kg &nbsp;→&nbsp; <i>x</i> − <i>U</i> ≤ valore ≤ <i>x</i> + <i>U</i>",
    spiega: "Nessuna misura è perfetta: l'incertezza dice quanto ci si può fidare del numero letto. Una misura senza incertezza non permette di decidere se uno strumento o un prodotto è a norma."
  };
  D["incertezza-tipo"] = {
    svg: svg(gauss(180, 160, 260, 110) + '<line x1="180" y1="104" x2="180" y2="160" stroke="' + C.linea + '" stroke-dasharray="4 3"/>' + t(186, 152, "x̄", { f: 12, b: true }) + '<line x1="139" y1="160" x2="139" y2="93" stroke="' + C.acc + '" stroke-width="2"/><line x1="221" y1="160" x2="221" y2="93" stroke="' + C.acc + '" stroke-width="2"/>' +
      freccia(180, 100, 221, 100, C.acc) + freccia(180, 100, 139, 100, C.acc) + t(180, 92, "± u", { a: "middle", f: 13, b: true, c: C.acc }) +
      sequenza(180, 40, ["letture: 1,001 · 1,003 · 1,002 · 1,002 · 1,001 kg", "media x̄ = 1,0018 kg", "scarto tipo s = 0,0008 kg", "u = s / √n = 0,0004 kg"], 8, { a: "middle", f: 12 }), "Incertezza tipo come scarto tipo"),
    formula: "<i>s</i> = √[ Σ(<i>x</i><sub>i</sub> − <i>x̄</i>)² / (<i>n</i> − 1) ] &nbsp;&nbsp; <i>u</i>(<i>x̄</i>) = <i>s</i> / √<i>n</i>",
    spiega: "L'incertezza tipo è l'incertezza espressa come scarto tipo: dice di quanto, in media, le misure si allontanano dal loro valore medio. La formula è quella della valutazione \"di tipo A\" della guida JCGM 100:2008 (GUM), §4.2."
  };
  D["incertezza-tipo-composta"] = {
    svg: svg(t(30, 50, "u(indicazione)", { f: 12 }) + t(30, 90, "u(taratura)", { f: 12 }) + t(30, 130, "u(temperatura)", { f: 12 }) +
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
      '<rect x="40" y="48" width="280" height="22" fill="' + C.no + '" opacity="0.13"/><rect x="40" y="130" width="280" height="22" fill="' + C.no + '" opacity="0.13"/>' +
      t(180, 63, "oltre l'EMT: NON LEGALE", { a: "middle", f: 10, b: true, c: C.no }) + t(180, 145, "oltre l'EMT: NON LEGALE", { a: "middle", f: 10, b: true, c: C.no }) +
      '<line x1="40" y1="70" x2="320" y2="70" stroke="' + C.ok + '" stroke-width="2"/><line x1="40" y1="130" x2="320" y2="130" stroke="' + C.ok + '" stroke-width="2"/>' +
      '<line x1="40" y1="100" x2="320" y2="100" stroke="' + C.linea + '" stroke-dasharray="4 3"/>' +
      t(324, 74, "+EMT", { f: 11, c: C.ok }) + t(324, 134, "−EMT", { f: 11, c: C.ok }) + t(324, 104, "0", { f: 11 }) +
      '<circle cx="80" cy="100" r="6" fill="' + C.ok + '"><animate attributeName="cy" values="100;84;112;92;150;150;100" keyTimes="0;0.15;0.3;0.45;0.6;0.85;1" dur="7s" repeatCount="indefinite"/>' +
      '<animate attributeName="fill" values="' + [C.ok, C.ok, C.ok, C.ok, C.no, C.no, C.ok].join(';') + '" keyTimes="0;0.15;0.3;0.45;0.6;0.85;1" dur="7s" repeatCount="indefinite" calcMode="discrete"/></circle>' +
      '<circle cx="45" cy="156" r="4.5" fill="' + C.ok + '"/>' + t(54, 160, "= errore trovato in verificazione", { f: 11 }) + t(40, 40, "dentro: errore ammesso · fuori: non ammesso", { f: 12, b: true }) +
      t(40, 178, "l'ampiezza della fascia la fissa la legge o la norma", { f: 11 }), "Errore massimo tollerato: fascia di accettazione"),
    formula: "| <i>E</i> | ≤ EMT",
    spiega: "È il limite di errore che la legge o la norma consente a uno strumento. In verifica si confronta l'errore trovato con questo limite: se lo supera, lo strumento non può essere usato per scopi legali (commercio, tariffe). Per i contatori della direttiva MID non basta stare dentro il limite: gli errori non devono nemmeno favorire sistematicamente una parte (caso C dello schema a bersaglio)."
  };
  D["taratura"] = {
    svg: svg(peso(90, 112, "1 kg", true) + bilancia(90, 112, disp(90, 157, ["0,000", "0,000", "1,002", "1,002", "1,002"], 6)) +
      t(176, 40, "campione: 1,000 0 kg ± 0,000 1 kg", { f: 10 }) +
      '<rect x="176" y="56" width="160" height="96" fill="#fff" stroke="' + C.linea + '"/>' + t(256, 74, "RISULTATO DELLA TARATURA", { a: "middle", f: 9, b: true }) +
      t(184, 96, "indicazione: 1,002 kg", { f: 10 }) + t(184, 114, "errore di misura: +0,002 kg", { f: 10, c: C.acc, b: true }) + t(184, 132, "incertezza U: 0,0005 kg (k=2)", { f: 10 }) +
      t(20, 192, "la taratura confronta con il campione di misura: errore e incertezza", { f: 10 }), "Taratura di una bilancia con un peso campione"),
    formula: "<i>C</i> = <i>x</i><sub>riferimento</sub> − <i>x</i><sub>indicato</sub> = −<i>E</i> &nbsp;&nbsp; <i>x</i><sub>corretto</sub> = <i>x</i><sub>indicato</sub> + <i>C</i>",
    spiega: "Tarare non vuol dire \"aggiustare\": vuol dire confrontare lo strumento con un campione di misura e scrivere il suo errore di misura e con quale incertezza di misura. Così le misure diventano riferibili alle unità SI."
  };
  D["ripetibilita-di-misura"] = {
    svg: svg(peso(110, 112, "1 kg", true) + bilancia(110, 112, disp(110, 157, ["1,001 kg", "1,002 kg", "1,002 kg", "1,003 kg", "1,001 kg", "1,002 kg"], 6)) +
      t(200, 52, "stesso operatore", { f: 11 }) + t(200, 68, "stessa bilancia", { f: 11 }) + t(200, 84, "stesso campione", { f: 11 }) + t(200, 100, "stesso luogo, subito", { f: 11 }) +
      t(200, 126, "→ indicazioni", { f: 12, b: true, c: C.ok }) + t(200, 142, "   quasi uguali", { f: 12, b: true, c: C.ok }), "Ripetibilità: stesse condizioni, letture vicine"),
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
      t(200, 60, "valore usato dalla legge", { f: 11 }) + t(200, 76, "per classificare la bilancia", { f: 11 }) + t(200, 92, "e fissare gli errori", { f: 11 }) + t(200, 108, "massimi tollerati", { f: 11 }), "Divisione di verifica e"),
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
      t(20, 28, "quantità nominale scritta  ↔  quantità effettiva pesata", { f: 11 }) +
      t(272, 150, "E", { f: 13, b: true, c: C.no }) + t(281, 154, "ind", { f: 8, b: true, c: C.no }) + t(298, 150, "= −1,3 g", { f: 13, b: true, c: C.no }), "Preimballaggio controllato con una bilancia"),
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
      t(180, 80, "valore noto: 1,000 0 kg", { f: 12, b: true }) + t(180, 100, "incertezza U<tspan baseline-shift=\"sub\" font-size=\"8\">c</tspan>: ± 0,000 1 kg", { f: 11, b: true }) + t(180, 128, "serve da riferimento", { f: 11 }) + t(180, 144, "per tarare gli strumenti", { f: 11 }), "Campione di misura: peso di valore noto"),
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
    "verificazione-di-uno-strumento-di-misura": { "errore trovato con i campioni": "verde", "errore massimo tollerato": "fascia" },
    "valore-vero": { f: M(xm, O("="), S(I("x"), T("vero")), O("+"), I("E")), simboli: [["x<sub>mis</sub>", "valore indicato dallo strumento"], ["x<sub>vero</sub>", "valore vero, mai conosciuto esattamente"], ["E", "errore di misura, sconosciuto"]] },
    "errore-di-misura": { f: M(I("E"), O("="), xm, O("−"), xr), simboli: [["E", "errore di misura"], ["x<sub>mis</sub>", "valore misurato"], ["x<sub>rif</sub>", "valore di riferimento (campione)"]], fonte: "dalla definizione VIM 2.16" },
    "errore-di-indicazione": { f: M(I("E"), O("="), S(I("x"), T("ind")), O("−"), xr), simboli: [["x<sub>ind</sub>", "indicazione dello strumento"], ["x<sub>rif</sub>", "valore di riferimento"]] },
    "errore-di-misura-al-valore-di-riferimento": { f: M(S(I("E"), T("rif")), O("="), xm, O("−"), xr), simboli: [["E<sub>rif</sub>", "errore nel punto di misura stabilito"], ["x<sub>rif</sub>", "valore di riferimento scelto"]], spiega: "È l'errore dello strumento valutato in un punto preciso, stabilito prima (per esempio a metà della portata)." },
    "errore-intrinseco": { f: M(S(I("E"), T("int")), O("="), S(I("x"), T("ind")), O("−"), xr, T("  (condizioni di riferimento)")), simboli: [["E<sub>int</sub>", "errore intrinseco"], ["x<sub>ind</sub>", "indicazione"], ["x<sub>rif</sub>", "valore di riferimento"]], spiega: "È l'errore dello strumento misurato nelle condizioni di riferimento, cioè senza disturbi di temperatura, umidità o altro." },
    "errore-intrinseco-iniziale": { f: M(S(I("E"), T("int,0")), O("="), S(I("x"), T("ind")), O("−"), xr, T("  (prima delle prove)")), simboli: [["E<sub>int,0</sub>", "errore intrinseco misurato all'inizio delle prove"]], spiega: "È l'errore intrinseco misurato una sola volta, prima delle prove di funzionamento e di durata: serve da punto di partenza per i confronti." },
    "errore-di-durabilita": { f: M(S(I("E"), T("dur")), O("="), S(I("E"), T("int,fine")), O("−"), S(I("E"), T("int,0"))), simboli: [["E<sub>dur</sub>", "errore di durabilità"], ["E<sub>int,fine</sub>", "errore intrinseco dopo il periodo di uso o di prova"], ["E<sub>int,0</sub>", "errore intrinseco iniziale"]], spiega: "Dice quanto è cambiato l'errore dello strumento dopo un lungo periodo di uso (o una prova che lo simula)." },
    "errore-di-durabilita-significativo": { f: M(ABS(S(I("E"), T("dur"))), O(">"), S(I("E"), T("lim"))), simboli: [["E<sub>dur</sub>", "errore di durabilità"], ["E<sub>lim</sub>", "valore limite fissato dalla norma"]], spiega: "L'errore di durabilità diventa significativo quando supera il limite fissato dalla norma per quello strumento." },
    "errore-sistematico-di-misura": { f: M(S(I("E"), T("sist")), O("≈"), xb, O("−"), xr), simboli: [["E<sub>sist</sub>", "errore sistematico"], ["x̄", "media di molti valori misurati"], ["x<sub>rif</sub>", "valore di riferimento"]] },
    "errore-sistematico-stimato": { f: M(S('<mover accent="true">' + I("E") + O("^") + '</mover>', T("sist")), O("="), xb, O("−"), xr), simboli: [["Ê<sub>sist</sub>", "errore sistematico stimato"], ["x̄", "media dei valori misurati"], ["x<sub>rif</sub>", "valore di riferimento"]], spiega: "L'errore sistematico non si conosce esattamente: se ne fa una stima con la media di molti valori misurati di un campione di misura." },
    "errore-sistematico-strumentale": { f: M(S(I("E"), T("sist,str")), O("="), S(xb, T("ind")), O("−"), xr), simboli: [["x̄<sub>ind</sub>", "media delle indicazioni dello strumento"], ["x<sub>rif</sub>", "valore di riferimento"]], spiega: "È la parte sistematica dell'errore dovuta allo strumento stesso." },
    "giustezza-di-misura": { f: M(S('<mover accent="true">' + I("E") + O("^") + '</mover>', T("sist")), O("="), xb, O("−"), xr), simboli: [["Ê<sub>sist</sub>", "errore sistematico stimato: più è piccolo, più la giustezza è alta"], ["x̄", "media di un numero molto grande di valori misurati"], ["x<sub>rif</sub>", "valore di riferimento"]], spiega: "La giustezza (measurement trueness, VIM 2.14) dice quanto la media di un numero infinito di valori misurati ripetuti si avvicina al valore di riferimento. Non è un numero: si esprime con l'errore sistematico stimato." },
    "errore-casuale-di-misura": { f: M(S(I("E"), T("cas,i")), O("="), xi, O("−"), xb), simboli: [["x<sub>i</sub>", "singolo valore misurato"], ["x̄", "media dei valori misurati"]] },
    "errore-di-zero": { f: M(S(I("E"), N(0)), O("="), S(I("x"), T("ind")), ABS(W(S(I("x"), T("rif")), O("="), N(0)))), simboli: [["E<sub>0</sub>", "errore di zero"], ["x<sub>ind</sub>", "indicazione con misurando nullo"]] },
    "errore-massimo-tollerato": { f: M(ABS(I("E")), O("≤"), T("EMT")), simboli: [["E", "errore trovato in verifica", "verde"], ["EMT", "errore massimo tollerato fissato dalla legge o dalla norma", "fascia"]] },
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
    "modello-di-misura": { f: M(I("Y"), O("="), I("f"), PAR(W(S(I("X"), N(1)), O(","), S(I("X"), N(2)), O(","), O("…"), O(","), S(I("X"), I("N"))))), simboli: [["Y", "grandezza d'uscita (misurando)"], ["X<sub>1</sub> … X<sub>N</sub>", "grandezze d'ingresso (indicazioni, temperature, valori dei campioni di misura…)"], ["f", "relazione matematica che le lega"]], fonte: "JCGM 100:2008 (GUM), §4.1.1, eq. (1)", spiega: "È la formula che dice come il risultato dipende da tutte le grandezze che entrano nella misura." },
    "grandezza-d-ingresso-in-un-modello-di-misura": { f: M(I("Y"), O("="), I("f"), PAR(W(S(I("X"), N(1)), O(","), O("…"), O(","), S(I("X"), I("N"))))), simboli: [["X<sub>i</sub>", "grandezze d'ingresso"]], fonte: "JCGM 100:2008 (GUM), §4.1.1, eq. (1)", spiega: "Sono le grandezze che servono per calcolare il risultato: indicazioni, temperatura, valori dei campioni di misura." },
    "grandezza-d-uscita-in-un-modello-di-misura": { f: M(I("Y"), O("="), I("f"), PAR(W(S(I("X"), N(1)), O(","), O("…"), O(","), S(I("X"), I("N"))))), simboli: [["Y", "grandezza d'uscita: il misurando calcolato"]], fonte: "JCGM 100:2008 (GUM), §4.1.1, eq. (1)", spiega: "È la grandezza che si ottiene alla fine, calcolata dal modello di misura a partire dalle grandezze d'ingresso." },
    "taratura": { f: M(S('<mover accent="true">' + I("E") + O("^") + '</mover>', T("sist")), O("="), S(xb, T("ind")), O("−"), xr, O(","), T("   "), S(I("x"), T("corr")), O("="), S(I("x"), T("ind")), O("−"), S('<mover accent="true">' + I("E") + O("^") + '</mover>', T("sist"))), simboli: [["Ê<sub>sist</sub>", "errore sistematico stimato con la taratura", "erroreblu"], ["x̄<sub>ind</sub>", "media delle indicazioni dello strumento di misura"], ["x<sub>rif</sub>", "valore di riferimento del campione di misura"], ["x<sub>corr</sub>", "risultato corretto (JCGM 100:2008, B.2.13)"]] },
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
    "grandezza-d-influenza": { f: M(S(I("x"), T("ind")), O("="), I("f"), PAR(W(I("Y"), O(","), I("T"), O(","), I("φ"), O(","), O("…")))), simboli: [["x<sub>ind</sub>", "indicazione"], ["Y", "misurando"], ["T", "temperatura"], ["φ", "umidità relativa"]] },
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
    "preimballaggio": { f: M(S(I("E"), T("ind")), O("="), S(I("Q"), T("eff")), O("−"), S(I("Q"), T("n"))), simboli: [["E<sub>ind</sub>", "errore di preimballaggio individuale"], ["Q<sub>eff</sub>", "quantità effettiva nel preimballaggio"], ["Q<sub>n</sub>", "quantità nominale"]] },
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

  /* ---------- Seconda serie: strumenti, catene di misura e controlli legali ---------- */
  function scatola(x, y, w, h, testo, col) {
    return '<rect x="' + x + '" y="' + y + '" width="' + w + '" height="' + h + '" rx="6" fill="#fff" stroke="' + (col || C.linea) + '" stroke-width="1.5"/>' +
      t(x + w / 2, y + h / 2 + 4, testo, { a: "middle", f: 11 });
  }
  function puntino(path, dur, col) {
    return '<circle r="5" fill="' + (col || C.acc) + '"><animateMotion path="' + path + '" dur="' + dur + 's" repeatCount="indefinite"/></circle>';
  }
  function etichettaMarchio(x, y, testo, col) {
    return '<rect x="' + (x - 22) + '" y="' + (y - 14) + '" width="44" height="28" rx="4" fill="' + (col || C.ok) + '"/>' + t(x, y + 4, testo, { a: "middle", f: 11, b: true, c: "#fff" });
  }
  function quadrante(cx, cy, r, valori) { /* strumento a lancetta */
    var h = '<path d="M' + (cx - r) + ' ' + cy + ' A' + r + ' ' + r + ' 0 0 1 ' + (cx + r) + ' ' + cy + '" fill="#fff" stroke="' + C.linea + '" stroke-width="1.5"/>';
    for (var i = 0; i <= 10; i++) {
      var a = Math.PI * (1 - i / 10), l = i % 5 === 0 ? 12 : 7;
      h += '<line x1="' + (cx + r * Math.cos(a)).toFixed(1) + '" y1="' + (cy - r * Math.sin(a)).toFixed(1) + '" x2="' + (cx + (r - l) * Math.cos(a)).toFixed(1) + '" y2="' + (cy - (r - l) * Math.sin(a)).toFixed(1) + '" stroke="' + C.linea + '"/>';
    }
    h += '<line x1="' + cx + '" y1="' + cy + '" x2="' + cx + '" y2="' + (cy - r + 14) + '" stroke="' + C.no + '" stroke-width="2.5"><animateTransform attributeName="transform" type="rotate" values="' + valori.map(function (v) { return v + ' ' + cx + ' ' + cy; }).join(';') + '" dur="6s" repeatCount="indefinite"/></line><circle cx="' + cx + '" cy="' + cy + '" r="4" fill="' + C.linea + '"/>';
    return h;
  }

  D["sensore"] = {
    svg: svg('<rect x="60" y="120" width="40" height="30" fill="#c9d3de" stroke="' + C.linea + '"/>' +
      '<path d="M100 120 L260 120 L260 136 L100 136 Z" fill="#dfe6ee" stroke="' + C.linea + '"><animate attributeName="d" values="M100 120 L260 120 L260 136 L100 136 Z;M100 120 L260 128 L260 144 L100 136 Z;M100 120 L260 120 L260 136 L100 136 Z" dur="4s" repeatCount="indefinite"/></path>' +
      '<rect x="160" y="114" width="40" height="6" fill="' + C.giallo + '"/>' + t(180, 108, "elemento che si allunga", { a: "middle", f: 10 }) +
      freccia(245, 60, 245, 112, C.acc) + t(250, 70, "forza F", { f: 11, c: C.acc }) +
      t(30, 40, "cella di carico: la forza piega la trave,", { f: 11 }) + t(30, 56, "un elemento si allunga e cambia il segnale", { f: 11 }) +
      t(180, 178, "il sensore è la parte che \"sente\" la grandezza", { a: "middle", f: 11 }), "Sensore: cella di carico con estensimetro"),
    spiega: "Il sensore è l'elemento che entra in contatto con la grandezza da misurare e ne viene modificato: nella bilancia è la cella di carico, che si deforma sotto il peso."
  };
  D["trasduttore-di-misura"] = {
    svg: svg(t(40, 90, "forza F", { f: 12, b: true }) + freccia(95, 86, 135, 86) + scatola(140, 60, 90, 52, "trasduttore") + freccia(232, 86, 272, 86) + t(278, 90, "tensione V", { f: 12, b: true }) +
      '<polyline points="40,150 80,150 80,130 130,130 130,150 170,150" fill="none" stroke="' + C.acc + '" stroke-width="2"/>' +
      '<polyline points="200,150 240,150 240,130 290,130 290,150 330,150" fill="none" stroke="' + C.ok + '" stroke-width="2"/>' +
      puntino("M40,150 L80,150 L80,130 L130,130 L130,150 L170,150", 4) + puntino("M200,150 L240,150 L240,130 L290,130 L290,150 L330,150", 4, C.ok) +
      t(180, 182, "l'uscita segue l'ingresso secondo una legge nota", { a: "middle", f: 11 }), "Trasduttore: trasforma una grandezza in un'altra"),
    spiega: "Il trasduttore trasforma una grandezza in un'altra più comoda da misurare (per esempio una forza in una tensione elettrica), seguendo una legge nota."
  };
  D["catena-di-misura"] = {
    svg: svg(scatola(14, 76, 70, 40, "sensore") + freccia(86, 96, 100, 96) + scatola(102, 76, 76, 40, "amplificatore") + freccia(180, 96, 194, 96) + scatola(196, 76, 70, 40, "convertitore") + freccia(268, 96, 282, 96) +
      '<rect x="284" y="78" width="64" height="36" rx="4" fill="#102030"/>' + t(316, 101, "1,000", { a: "middle", f: 13, b: true, c: "#5cf28a" }) +
      puntino("M20,135 L340,135", 3) + '<line x1="20" y1="135" x2="340" y2="135" stroke="' + C.tenue + '" stroke-dasharray="4 4"/>' +
      t(180, 50, "il segnale passa da un elemento all'altro", { a: "middle", f: 12 }) + t(180, 170, "ogni anello aggiunge il suo errore e la sua incertezza", { a: "middle", f: 11 }), "Catena di misura dal sensore al display"),
    spiega: "È la successione di elementi che porta il segnale dal sensore fino all'indicazione: ogni elemento può aggiungere errori."
  };
  FORMULE["catena-di-misura"] = { f: M(I("y"), O("="), S(I("f"), N(4)), PAR(W(S(I("f"), N(3)), PAR(W(S(I("f"), N(2)), PAR(W(S(I("f"), N(1)), PAR(I("x")))))))), O(","), T("   "), I("S"), O("="), S(I("S"), N(1)), O("·"), S(I("S"), N(2)), O("·"), S(I("S"), N(3)), O("·"), S(I("S"), N(4))), simboli: [["f<sub>1</sub>…f<sub>4</sub>", "risposta di ciascun elemento"], ["S", "sensibilità complessiva (elementi lineari in serie)"], ["S<sub>i</sub>", "sensibilità di ciascun elemento"]] };
  D["sistema-di-misura"] = { alias: "catena-di-misura" };
  D["modulo"] = { alias: "catena-di-misura" };
  D["indicazione"] = {
    svg: svg(quadrante(110, 140, 80, [-70, 20, 35, 35, -70]) + t(110, 165, "indicazione analogica", { a: "middle", f: 11 }) +
      '<rect x="220" y="90" width="110" height="40" rx="4" fill="#102030"/>' + disp(275, 117, ["0,00", "2,37", "2,37", "2,37"], 6) + t(275, 150, "indicazione digitale", { a: "middle", f: 11 }) +
      t(180, 30, "ciò che lo strumento mostra: posizione della lancetta o cifre", { a: "middle", f: 11 }), "Indicazione analogica e digitale"),
    spiega: "L'indicazione è ciò che lo strumento fornisce: la posizione di una lancetta, le cifre di un display, un segnale. Diventa un valore misurato solo dopo aver tenuto conto dei risultati della taratura e dell'incertezza di misura."
  };
  ["indicazione-primaria", "dispositivo-indicatore", "strumento-di-misura-indicatore", "strumento-di-misura-visualizzatore"].forEach(function (k) { D[k] = { alias: "indicazione" }; });
  D["divisione-della-scala"] = {
    svg: svg('<line x1="40" y1="110" x2="320" y2="110" stroke="' + C.linea + '" stroke-width="2"/>' +
      [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10].map(function (i) { var x = 40 + i * 28; return '<line x1="' + x + '" y1="' + (i % 5 ? 98 : 90) + '" x2="' + x + '" y2="110" stroke="' + C.linea + '"/>' + (i % 5 ? '' : t(x, 128, String(i * 10) + " g", { a: "middle", f: 10 })); }).join('') +
      '<rect x="96" y="80" width="28" height="34" fill="' + C.acc + '" opacity="0.25"><animate attributeName="x" values="40;292;40" dur="8s" repeatCount="indefinite"/></rect>' +
      t(180, 60, "divisione = spazio tra due tacche vicine", { a: "middle", f: 12 }) + t(180, 160, "valore di una divisione: 10 g", { a: "middle", f: 12, b: true, c: C.acc }), "Divisione della scala"),
    spiega: "È lo spazio tra due tacche vicine di una scala. Il suo valore (qui 10 g) dice di quanto cambia la lettura passando da una tacca alla successiva."
  };
  FORMULE["divisione-della-scala"] = { f: M(I("d"), O("="), S(I("x"), W(I("k"), O("+"), N(1))), O("−"), S(I("x"), I("k"))), simboli: [["d", "valore della divisione"], ["x<sub>k</sub>, x<sub>k+1</sub>", "valori di due tacche consecutive"]] };
  D["scala-di-uno-strumento-di-misura-visualizzatore"] = { alias: "divisione-della-scala" };
  D["intervallo-di-misura"] = {
    svg: svg('<rect x="40" y="96" width="280" height="20" fill="#e3e9f0" stroke="' + C.linea + '"/>' + '<rect x="80" y="96" width="210" height="20" fill="' + C.ok + '" opacity="0.35"/>' +
      t(80, 140, "Min", { a: "middle", f: 12, b: true }) + t(290, 140, "Max", { a: "middle", f: 12, b: true }) +
      '<polygon points="0,0 -7,-12 7,-12" fill="' + C.no + '" transform="translate(60,94)"><animateTransform attributeName="transform" type="translate" values="60,94;180,94;305,94;60,94" dur="7s" repeatCount="indefinite"/></polygon>' +
      t(180, 60, "dentro Min … Max lo strumento rispetta gli errori ammessi", { a: "middle", f: 11 }) + t(180, 170, "fuori dall'intervallo la misura non è garantita", { a: "middle", f: 11, c: C.no }), "Intervallo di misura tra Min e Max"),
    spiega: "È l'insieme dei valori che lo strumento misura rispettando i suoi limiti di errore. Una bilancia con Max 15 kg non garantisce nulla se si pesano 20 kg."
  };
  D["intervallo-di-indicazione"] = { alias: "intervallo-di-misura" };
  D["intervallo-nominale-di-indicazione"] = { alias: "intervallo-di-misura" };
  D["ampiezza-dell-intervallo-nominale-di-indicazione"] = { alias: "intervallo-di-misura" };
  D["soglia-di-discriminazione"] = {
    svg: svg('<line x1="40" y1="160" x2="320" y2="160" stroke="' + C.linea + '"/><line x1="40" y1="160" x2="40" y2="40" stroke="' + C.linea + '"/>' +
      '<line x1="40" y1="150" x2="320" y2="70" stroke="' + C.tenue + '" stroke-dasharray="4 3"/>' + t(232, 62, "grandezza reale", { f: 10 }) +
      '<polyline points="40,150 110,150 110,127 180,127 180,104 250,104 250,81 320,81" fill="none" stroke="' + C.acc + '" stroke-width="2.5"/>' + t(255, 120, "indicazione", { f: 10, c: C.acc }) +
      freccia(110, 172, 180, 172, C.no) + t(145, 190, "Δx minima", { a: "middle", f: 11, c: C.no }) + puntino("M40,150 L110,150 L110,127 L180,127 L180,104 L250,104 L250,81 L320,81", 6),
      "Soglia di discriminazione"),
    spiega: "Se la grandezza cambia di pochissimo, l'indicazione può restare ferma. La soglia è la variazione più piccola che fa muovere l'indicazione in modo percepibile."
  };
  D["banda-morta"] = {
    svg: svg('<line x1="40" y1="160" x2="320" y2="160" stroke="' + C.linea + '"/><line x1="40" y1="160" x2="40" y2="40" stroke="' + C.linea + '"/>' +
      '<polyline points="60,150 200,70 240,70 100,150 60,150" fill="' + C.acc + '" fill-opacity="0.08" stroke="' + C.acc + '" stroke-width="2"/>' +
      '<rect x="200" y="62" width="40" height="16" fill="' + C.no + '" opacity="0.25"/>' + t(220, 54, "banda morta", { a: "middle", f: 11, c: C.no }) +
      puntino("M60,150 L200,70 L240,70 L100,150 L60,150", 8) + t(316, 176, "grandezza (sale, poi scende)", { a: "end", f: 10 }) + t(46, 36, "indicazione", { f: 10 }), "Banda morta"),
    spiega: "Quando la grandezza cambia verso (prima sale, poi scende), l'indicazione resta ferma per un tratto: quel tratto è la banda morta, dovuta ad attriti o giochi meccanici."
  };
  D["tempo-di-risposta-al-gradino"] = {
    svg: svg('<line x1="40" y1="160" x2="330" y2="160" stroke="' + C.linea + '"/><line x1="40" y1="160" x2="40" y2="40" stroke="' + C.linea + '"/>' +
      '<polyline points="40,150 70,150 70,70 330,70" fill="none" stroke="' + C.tenue + '" stroke-width="2" stroke-dasharray="5 3"/>' +
      '<rect x="70" y="62" width="260" height="16" fill="' + C.ok + '" opacity="0.15"/>' +
      (function () { var p = []; for (var i = 0; i <= 26; i++) { var tt = i * 10; p.push((70 + tt).toFixed(0) + ',' + (150 - 80 * (1 - Math.exp(-tt / 45))).toFixed(1)); } return '<polyline points="40,150 ' + p.join(' ') + '" fill="none" stroke="' + C.acc + '" stroke-width="2.5" stroke-dasharray="400" stroke-dashoffset="400"><animate attributeName="stroke-dashoffset" values="400;0;0" keyTimes="0;0.6;1" dur="6s" repeatCount="indefinite"/></polyline>'; })() +
      '<line x1="215" y1="58" x2="215" y2="160" stroke="' + C.no + '" stroke-dasharray="3 3"/>' + t(215, 176, "t<tspan baseline-shift=\"sub\" font-size=\"9\">r</tspan>", { a: "middle", f: 12, c: C.no, b: true }) +
      t(74, 178, "salto", { f: 10 }) + t(250, 56, "fascia ± ε", { f: 10, c: C.ok }) + t(46, 36, "indicazione", { f: 10 }), "Tempo di risposta al gradino"),
    spiega: "Quando la grandezza cambia di colpo, l'indicazione non salta subito al nuovo valore: lo raggiunge dopo un certo tempo. Il tempo di risposta è quanto serve perché entri, e resti, nella fascia ammessa."
  };
  D["condizione-nominale-di-funzionamento"] = {
    svg: svg('<rect x="40" y="60" width="280" height="30" fill="' + C.no + '" opacity="0.15"/>' + '<rect x="80" y="60" width="200" height="30" fill="' + C.giallo + '" opacity="0.25"/>' + '<rect x="150" y="60" width="60" height="30" fill="' + C.ok + '" opacity="0.4"/>' +
      t(180, 34, "temperatura (esempio di grandezza d'influenza)", { a: "middle", f: 11 }) +
      t(180, 110, "di riferimento", { a: "middle", f: 10, b: true, c: C.ok }) + t(115, 110, "nominali", { a: "middle", f: 10, b: true, c: "#9a6b00" }) + t(245, 110, "nominali", { a: "middle", f: 10, b: true, c: "#9a6b00" }) + t(58, 110, "limite", { a: "middle", f: 10, b: true, c: C.no }) + t(302, 110, "limite", { a: "middle", f: 10, b: true, c: C.no }) +
      '<polygon points="0,0 -7,-12 7,-12" fill="' + C.linea + '"><animateTransform attributeName="transform" type="translate" values="180,58;100,58;55,58;260,58;180,58" dur="8s" repeatCount="indefinite"/></polygon>' +
      t(30, 140, "riferimento: si misurano gli errori di base", { f: 10 }) + t(30, 156, "nominali: lo strumento deve restare negli errori ammessi", { f: 10 }) + t(30, 172, "limite: non deve guastarsi, ma può sbagliare di più", { f: 10 }), "Condizioni di riferimento, nominali e limite"),
    spiega: "Le norme dicono in quali condizioni (temperatura, umidità, tensione…) lo strumento deve funzionare: in quelle di riferimento si provano gli errori di base, in quelle nominali deve restare a norma, in quelle limite non deve rovinarsi."
  };
  D["condizione-di-riferimento-di-funzionamento"] = { alias: "condizione-nominale-di-funzionamento" };
  D["condizione-limite-di-funzionamento"] = { alias: "condizione-nominale-di-funzionamento" };
  D["condizione-di-regime-stazionario"] = { alias: "tempo-di-risposta-al-gradino" };
  D["misura-materializzata"] = {
    svg: svg([[60, 150, "1 kg"], [120, 150, "500 g"], [175, 150, "200 g"], [222, 150, "100 g"]].map(function (p, i) { var s = 1 - i * 0.15; return '<g transform="translate(' + p[0] + ',' + p[1] + ') scale(' + s + ')">' + peso(0, 0, "", false) + '</g>' + t(p[0], 168, p[2], { a: "middle", f: 10 }); }).join('') +
      '<rect x="260" y="100" width="80" height="14" fill="' + C.giallo + '" stroke="' + C.linea + '"/>' + [0, 1, 2, 3, 4, 5, 6, 7, 8].map(function (i) { return '<line x1="' + (262 + i * 9.5) + '" y1="100" x2="' + (262 + i * 9.5) + '" y2="' + (i % 2 ? 105 : 109) + '" stroke="' + C.linea + '"/>'; }).join('') + t(300, 132, "metro", { a: "middle", f: 10 }) +
      t(180, 46, "riproducono un valore fisso della grandezza,", { a: "middle", f: 12 }) + t(180, 64, "senza parti in movimento né display", { a: "middle", f: 12 }), "Misure materializzate: pesi e metro"),
    spiega: "Una misura materializzata è un oggetto che, da solo, rappresenta uno o più valori di una grandezza: un peso, un metro, un recipiente graduato."
  };
  D["materiale-di-riferimento"] = {
    svg: svg('<rect x="80" y="70" width="40" height="90" rx="6" fill="#e8f0fb" stroke="' + C.linea + '"/><rect x="80" y="110" width="40" height="50" rx="4" fill="' + C.acc + '" opacity="0.4"><animate attributeName="opacity" values="0.3;0.6;0.3" dur="3s" repeatCount="indefinite"/></rect><rect x="86" y="58" width="28" height="14" fill="' + C.linea + '"/>' +
      '<rect x="160" y="60" width="160" height="100" fill="#fff" stroke="' + C.linea + '"/>' + t(240, 80, "CERTIFICATO", { a: "middle", f: 10, b: true }) + t(170, 102, "proprietà: valore", { f: 10 }) + t(170, 120, "incertezza: ± U", { f: 10 }) + t(170, 138, "riferibilità: SI", { f: 10 }) +
      t(180, 40, "sostanza omogenea e stabile, con valore noto", { a: "middle", f: 11 }), "Materiale di riferimento con certificato"),
    spiega: "È una sostanza preparata apposta, omogenea e stabile, con una proprietà nota (per esempio una concentrazione): serve a tarare strumenti di analisi o a controllare un metodo."
  };
  D["materiale-di-riferimento-certificato"] = { alias: "materiale-di-riferimento" };
  D["azzeramento-di-un-sistema-di-misura"] = {
    svg: svg(bilancia(130, 100, disp(130, 145, ["0,003 kg", "0,003 kg", "0,000 kg", "0,000 kg"], 6)) +
      '<circle cx="250" cy="130" r="18" fill="#dfe6ee" stroke="' + C.linea + '"><animate attributeName="r" values="18;18;15;18;18" keyTimes="0;0.45;0.5;0.55;1" dur="6s" repeatCount="indefinite"/></circle>' + t(250, 134, "→0←", { a: "middle", f: 10, b: true }) +
      t(130, 70, "piatto vuoto", { a: "middle", f: 12 }) + t(250, 90, "tasto di zero", { a: "middle", f: 11 }), "Azzeramento"),
    spiega: "Con il piatto vuoto la bilancia deve indicare zero: l'azzeramento riporta l'indicazione a zero quando la grandezza misurata è nulla."
  };
  D["regolazione-di-un-sistema-di-misura"] = {
    svg: svg(peso(95, 112, "1 kg", false) + bilancia(95, 112, disp(95, 157, ["1,004 kg", "1,003 kg", "1,001 kg", "1,000 kg", "1,000 kg"], 6)) +
      '<g><animateTransform attributeName="transform" type="rotate" values="0 270 110;25 270 110;0 270 110" dur="2s" repeatCount="indefinite"/><rect x="266" y="60" width="8" height="40" fill="' + C.giallo + '" stroke="' + C.linea + '"/><rect x="268" y="100" width="4" height="22" fill="#8a96a3"/></g>' +
      t(270, 150, "si regola lo strumento", { a: "middle", f: 11 }) + t(270, 166, "finché segna giusto", { a: "middle", f: 11 }), "Regolazione di uno strumento"),
    spiega: "Regolare vuol dire intervenire sullo strumento (una vite, un parametro) perché segni il valore giusto. È diversa dalla taratura, che misura l'errore senza toccare nulla."
  };
  D["disturbo"] = {
    svg: svg(bilancia(200, 100, disp(200, 145, ["1,000 kg", "1,000 kg", "1,037 kg", "0,982 kg", "1,000 kg"], 5)) +
      [0, 1, 2].map(function (i) { return '<path d="M' + (40 + i * 14) + ' 70 q10 -15 20 0 t20 0 t20 0" fill="none" stroke="' + C.no + '" stroke-width="2"><animate attributeName="opacity" values="0;1;0" begin="' + i * 0.4 + 's" dur="1.6s" repeatCount="indefinite"/></path>'; }).join('') +
      t(70, 100, "campo elettromagnetico,", { a: "middle", f: 10 }) + t(70, 114, "scariche, vibrazioni", { a: "middle", f: 10 }) + t(180, 30, "il disturbo agisce dall'esterno e altera l'indicazione", { a: "middle", f: 11 }), "Disturbo elettromagnetico su una bilancia"),
    spiega: "Un disturbo è un'azione esterna, non voluta, che può alterare il funzionamento dello strumento: per esempio un telefono vicino, una scarica elettrostatica, un calo di tensione. Le norme provano gli strumenti contro questi disturbi."
  };
  FORMULE["disturbo"] = { f: M(ABS(W(S(I("x"), T("con disturbo")), O("−"), S(I("x"), T("senza")))), O("≤"), T("limite di guasto")), simboli: [["x", "indicazioni con e senza disturbo, stesso misurando"]] };
  D["guasto"] = {
    svg: svg('<line x1="40" y1="150" x2="320" y2="150" stroke="' + C.linea + '"/><line x1="40" y1="70" x2="320" y2="70" stroke="' + C.no + '" stroke-dasharray="5 3"/>' + t(322, 74, "limite", { f: 10, c: C.no }) +
      '<polyline points="40,140 120,138 160,139 170,100 175,60 180,138 320,137" fill="none" stroke="' + C.acc + '" stroke-width="2"/>' +
      '<circle cx="175" cy="60" r="8" fill="none" stroke="' + C.no + '" stroke-width="2"><animate attributeName="r" values="6;12;6" dur="1.5s" repeatCount="indefinite"/></circle>' +
      t(180, 40, "differenza tra errore e errore intrinseco", { a: "middle", f: 11 }) + t(180, 176, "se supera il limite: guasto significativo", { a: "middle", f: 11, c: C.no }), "Guasto e guasto significativo"),
    spiega: "Il guasto è la differenza tra l'errore dello strumento e il suo errore di base. Se supera il limite fissato dalla norma è un guasto significativo: lo strumento deve accorgersene o bloccarsi."
  };
  FORMULE["guasto"] = { f: M(I("G"), O("="), I("E"), O("−"), S(I("E"), T("int"))), simboli: [["G", "guasto"], ["E", "errore dello strumento"], ["E<sub>int</sub>", "errore intrinseco"]], fonte: "dalla definizione OIML V 1 / OIML D 11" };
  FORMULE["guasto-significativo"] = { f: M(ABS(W(I("E"), O("−"), S(I("E"), T("int")))), O(">"), S(I("G"), T("lim"))), simboli: [["G<sub>lim</sub>", "limite di guasto fissato dalla norma"]] };
  FORMULE["limite-di-guasto"] = { alias: "guasto-significativo" };
  D["guasto-significativo"] = { alias: "guasto" }; D["limite-di-guasto"] = { alias: "guasto" };
  D["durabilita"] = {
    svg: svg('<rect x="40" y="70" width="280" height="60" fill="' + C.ok + '" opacity="0.15"/><line x1="40" y1="100" x2="320" y2="100" stroke="' + C.linea + '" stroke-dasharray="4 3"/>' +
      '<polyline points="40,100 80,98 120,101 160,97 200,99 240,95 280,96 320,94" fill="none" stroke="' + C.acc + '" stroke-width="2" stroke-dasharray="300" stroke-dashoffset="300"><animate attributeName="stroke-dashoffset" values="300;0;0" keyTimes="0;0.7;1" dur="6s" repeatCount="indefinite"/></polyline>' +
      t(320, 150, "anni di uso →", { a: "end", f: 10 }) + t(40, 60, "fascia degli errori ammessi", { f: 10, c: C.ok }) + t(180, 176, "uno strumento durevole resta nella fascia nel tempo", { a: "middle", f: 11 }), "Durabilità: l'errore resta nei limiti nel tempo"),
    spiega: "Uno strumento è durevole se mantiene le sue caratteristiche metrologiche per tutto il periodo d'uso previsto."
  };
  ["prova-di-durabilita", "errore-di-durabilita", "errore-di-durabilita-significativo"].forEach(function (k) { D[k] = { alias: "durabilita" }; });
  D["sigillatura"] = {
    svg: svg('<rect x="60" y="60" width="160" height="90" rx="6" fill="#dfe6ee" stroke="' + C.linea + '"/>' + '<circle cx="110" cy="105" r="10" fill="#c9d3de" stroke="' + C.linea + '"/><line x1="102" y1="105" x2="118" y2="105" stroke="' + C.linea + '" stroke-width="2"/>' +
      '<path d="M110 105 C150 80 170 130 200 105" fill="none" stroke="#777" stroke-width="1.5"/>' + '<circle cx="205" cy="105" r="12" fill="#9aa3ad" stroke="' + C.linea + '"/>' + t(205, 109, "✓", { a: "middle", f: 12, b: true, c: "#fff" }) +
      t(232, 90, "la vite di regolazione", { f: 10 }) + t(232, 106, "è bloccata da un sigillo:", { f: 10 }) + t(232, 122, "se si rompe, si vede", { f: 10, c: C.no, b: true }) +
      '<circle cx="205" cy="105" r="18" fill="none" stroke="' + C.giallo + '" stroke-width="2"><animate attributeName="opacity" values="0;1;0" dur="2s" repeatCount="indefinite"/></circle>', "Sigillatura della vite di regolazione"),
    spiega: "Il sigillo impedisce di aprire o regolare lo strumento senza lasciare traccia. Se il sigillo è rotto, lo strumento non può più essere usato per scopi legali finché non viene verificato di nuovo."
  };
  ["sigilli", "marchio-di-sigillatura", "protezione-da-accessi-non-autorizzati"].forEach(function (k) { D[k] = { alias: "sigillatura" }; });
  D["marchio-di-verificazione"] = {
    svg: svg(bilancia(130, 100, disp(130, 145, ["0,000 kg"], 4)) +
      '<g opacity="0"><animate attributeName="opacity" values="0;0;1;1" keyTimes="0;0.4;0.5;1" dur="6s" repeatCount="indefinite"/>' + etichettaMarchio(270, 130, "✓ anno") + '</g>' +
      t(270, 100, "verifica superata:", { a: "middle", f: 11 }) + t(270, 164, "marchio con l'anno", { a: "middle", f: 11 }) + t(180, 40, "il marchio dice a chiunque che lo strumento è stato controllato", { a: "middle", f: 11 }), "Marchio di verificazione"),
    spiega: "È il segno messo sullo strumento quando supera la verificazione: chi compra può vedere che lo strumento è stato controllato e quando."
  };
  ["marcatura", "contrassegno", "marcatura-metrologica-supplementare", "marcatura-ce", "certificato-di-verificazione", "annullamento-del-marchio-di-verificazione"].forEach(function (k) { D[k] = { alias: "marchio-di-verificazione" }; });
  D["marchio-di-rifiuto"] = {
    svg: svg(bilancia(130, 100, disp(130, 145, ["1,012 kg"], 4)) + etichettaMarchio(275, 130, "✗", C.no) +
      t(275, 100, "errore fuori dai limiti:", { a: "middle", f: 11 }) + t(275, 164, "marchio di rifiuto", { a: "middle", f: 11, c: C.no, b: true }) + t(180, 40, "lo strumento non può essere usato finché non è riparato e riverificato", { a: "middle", f: 10 }), "Marchio di rifiuto"),
    spiega: "Se lo strumento non supera la verificazione, riceve un segno di rifiuto: non può essere usato per scopi legali finché non viene riparato e verificato di nuovo."
  };
  ["rifiuto-di-uno-strumento-di-misura", "avviso-di-rifiuto"].forEach(function (k) { D[k] = { alias: "marchio-di-rifiuto" }; });
  D["verificazione-periodica"] = {
    svg: svg('<circle cx="180" cy="105" r="62" fill="none" stroke="' + C.tenue + '" stroke-width="10"/>' +
      '<circle cx="180" cy="105" r="62" fill="none" stroke="' + C.acc + '" stroke-width="10" stroke-dasharray="390" stroke-dashoffset="390" transform="rotate(-90 180 105)"><animate attributeName="stroke-dashoffset" values="390;0" dur="6s" repeatCount="indefinite"/></circle>' +
      t(180, 100, "uso", { a: "middle", f: 13, b: true }) + t(180, 118, "nel tempo", { a: "middle", f: 11 }) + etichettaMarchio(180, 35, "verifica") +
      t(300, 100, "a scadenza", { a: "middle", f: 10 }) + t(300, 114, "fissata", { a: "middle", f: 10 }) + t(300, 128, "dalla legge", { a: "middle", f: 10 }) + t(62, 100, "si ricontrolla", { a: "middle", f: 10 }) + t(62, 114, "con i campioni", { a: "middle", f: 10 }), "Verificazione periodica: controllo ciclico"),
    spiega: "Lo strumento già in uso viene ricontrollato a intervalli fissati dalla legge, per scoprire derive o guasti comparsi nel tempo."
  };
  ["verificazione-periodica-obbligatoria", "verificazione-successiva", "controllo-casuale-o-a-richiesta"].forEach(function (k) { D[k] = { alias: "verificazione-periodica" }; });
  D["verificazione-prima"] = {
    svg: svg(scatola(10, 80, 70, 40, "fabbrica") + freccia(82, 100, 102, 100) + scatola(104, 80, 140, 40, "prova con i campioni") + freccia(246, 100, 276, 100) + etichettaMarchio(310, 100, "✓") +
      puntino("M20,140 L340,140", 4) + t(180, 50, "prima della vendita o della messa in servizio", { a: "middle", f: 11 }) + t(180, 170, "ogni singolo strumento nuovo viene controllato", { a: "middle", f: 11 }), "Verificazione prima"),
    spiega: "È il primo controllo legale di uno strumento nuovo (o riparato), fatto prima che venga venduto o usato: si accerta che sia conforme al tipo approvato e che i suoi errori siano nei limiti."
  };
  ["verificazione-prima-con-il-sistema-qualita-del-fabbricante", "verificazione-per-campionamento", "ispezione-per-campionamento"].forEach(function (k) { D[k] = { alias: "verificazione-prima" }; });
  D["approvazione-del-tipo"] = {
    svg: svg(peso(50, 110, "tipo", false) + freccia(80, 96, 110, 96) + scatola(112, 74, 90, 44, "prove complete") + freccia(204, 96, 230, 96) +
      '<rect x="232" y="66" width="44" height="58" fill="#fff" stroke="' + C.linea + '"/>' + t(254, 90, "CERT.", { a: "middle", f: 9, b: true }) + t(254, 104, "tipo", { a: "middle", f: 9 }) +
      [0, 1, 2].map(function (i) { return '<g opacity="0"><animate attributeName="opacity" values="0;0;1;1" keyTimes="0;' + (0.4 + i * 0.12).toFixed(2) + ';' + (0.45 + i * 0.12).toFixed(2) + ';1" dur="6s" repeatCount="indefinite"/>' + '<rect x="' + (290 + i * 20) + '" y="' + (80 + i * 6) + '" width="16" height="24" fill="#8a96a3" stroke="' + C.linea + '"/></g>'; }).join('') +
      t(180, 40, "si prova a fondo un esemplare del modello…", { a: "middle", f: 11 }) + t(180, 160, "…poi si producono copie uguali al tipo approvato", { a: "middle", f: 11 }), "Approvazione del tipo"),
    spiega: "Prima di produrre in serie, un esemplare del modello viene provato a fondo da un organismo autorizzato. Se supera le prove si rilascia il certificato: tutte le copie dovranno essere uguali a quel tipo."
  };
  ["valutazione-del-tipo", "certificato-di-approvazione-del-tipo", "tipo-approvato", "esemplare-di-un-tipo-approvato", "marchio-di-approvazione-del-tipo", "approvazione-del-tipo-con-effetto-limitato", "riconoscimento-dell-approvazione-del-tipo", "revoca-dell-approvazione-del-tipo", "tipo-di-uno-strumento-di-misura-o-modulo", "programma-di-prova"].forEach(function (k) { D[k] = { alias: "approvazione-del-tipo" }; });
  D["vigilanza-del-mercato"] = {
    svg: svg(bilancia(110, 100, disp(110, 145, ["0,000 kg"], 4)) +
      '<g><animateTransform attributeName="transform" type="translate" values="0,0;-60,10;0,0" dur="5s" repeatCount="indefinite"/><circle cx="240" cy="90" r="26" fill="#e8f0fb" fill-opacity="0.6" stroke="' + C.linea + '" stroke-width="3"/><line x1="258" y1="108" x2="285" y2="135" stroke="' + C.linea + '" stroke-width="6"/></g>' +
      t(180, 30, "l'autorità controlla i prodotti già in commercio", { a: "middle", f: 11 }) + t(180, 180, "e fa ritirare o correggere quelli non conformi", { a: "middle", f: 11 }), "Vigilanza del mercato"),
    spiega: "Le autorità pubbliche controllano che gli strumenti già messi in vendita o in uso rispettino le regole, e possono imporre ritiri o richiami."
  };
  ["autorita-di-vigilanza-del-mercato", "sorveglianza-metrologica", "vigilanza-sugli-strumenti", "controllo-metrologico-legale", "controlli-metrologici-legali", "controllo-legale-degli-strumenti-di-misura", "misura-correttiva", "ritiro", "richiamo"].forEach(function (k) { D[k] = { alias: "vigilanza-del-mercato" }; });
  D["valutazione-della-conformita"] = {
    svg: svg('<rect x="40" y="60" width="120" height="100" fill="#fff" stroke="' + C.linea + '"/>' + t(100, 78, "REQUISITI", { a: "middle", f: 10, b: true }) +
      ["errori ammessi", "marcature", "protezione", "documenti"].map(function (r, i) { return t(52, 98 + i * 16, r, { f: 10 }) + '<g opacity="0">' + t(148, 98 + i * 16, "✓", { a: "middle", f: 12, b: true, c: C.ok }) + '<animate attributeName="opacity" values="0;0;1;1" keyTimes="0;' + (0.15 + i * 0.15).toFixed(2) + ';' + (0.2 + i * 0.15).toFixed(2) + ';1" dur="6s" repeatCount="indefinite"/></g>'; }).join('') +
      peso(260, 140, "", false) + t(260, 160, "prodotto", { a: "middle", f: 11 }) + freccia(170, 110, 225, 110) + t(180, 40, "si dimostra che il prodotto rispetta ogni requisito", { a: "middle", f: 11 }), "Valutazione della conformità"),
    spiega: "È il procedimento con cui si dimostra che uno strumento rispetta tutti i requisiti di legge prima di essere messo in commercio."
  };
  ["organismo-di-valutazione-della-conformita", "organismo-notificato", "documento-normativo", "norma-armonizzata", "specifica-tecnica", "specificazione-tecnica", "non-conformita"].forEach(function (k) { D[k] = { alias: "valutazione-della-conformita" }; });
  D["accreditamento"] = {
    svg: svg(scatola(95, 30, 210, 34, "ente nazionale di accreditamento") + freccia(200, 66, 200, 92, C.acc) + scatola(95, 94, 210, 34, "laboratorio / organismo") + freccia(200, 130, 200, 152, C.acc) + scatola(95, 154, 210, 30, "certificati riconosciuti") +
      '<rect x="95" y="94" width="210" height="34" rx="6" fill="none" stroke="' + C.ok + '" stroke-width="3"><animate attributeName="opacity" values="0;1;0" dur="3s" repeatCount="indefinite"/></rect>' +
      t(30, 110, "competenza", { f: 10 }) + t(30, 124, "verificata", { f: 10 }), "Accreditamento"),
    spiega: "L'ente nazionale di accreditamento attesta che un laboratorio o un organismo è competente e imparziale: così i suoi certificati sono accettati ovunque."
  };
  ["organismo-nazionale-di-accreditamento", "valutazione-inter-pares"].forEach(function (k) { D[k] = { alias: "accreditamento" }; });
  D["registro-degli-eventi"] = {
    svg: svg('<rect x="60" y="40" width="240" height="130" fill="#fff" stroke="' + C.linea + '"/>' + t(180, 58, "REGISTRO DEGLI EVENTI", { a: "middle", f: 10, b: true }) +
      ["n. 001  modifica parametro  12/03", "n. 002  aggiornamento software  05/06", "n. 003  modifica taratura  21/09"].map(function (r, i) { return '<g opacity="0">' + t(72, 84 + i * 22, r, { f: 11 }) + '<animate attributeName="opacity" values="0;0;1;1" keyTimes="0;' + (0.2 + i * 0.25).toFixed(2) + ';' + (0.25 + i * 0.25).toFixed(2) + ';1" dur="7s" repeatCount="indefinite"/></g>'; }).join('') +
      t(180, 160, "ogni intervento resta scritto e non si cancella", { a: "middle", f: 10, c: C.no }), "Registro degli eventi"),
    spiega: "Lo strumento registra da solo ogni intervento sui parametri legalmente rilevanti, con numero e data: così si vede se qualcuno lo ha modificato."
  };
  ["evento", "dispositivo-di-memorizzazione", "libretto-metrologico"].forEach(function (k) { D[k] = { alias: "registro-degli-eventi" }; });
  D["protezione-del-software"] = {
    svg: svg('<rect x="50" y="60" width="130" height="90" rx="6" fill="#102030"/>' + t(115, 90, "software", { a: "middle", f: 11, c: "#5cf28a" }) + t(115, 108, "legale", { a: "middle", f: 11, c: "#5cf28a" }) +
      '<rect x="150" y="100" width="40" height="34" rx="4" fill="' + C.giallo + '" stroke="' + C.linea + '"/><path d="M158 100 v-10 a12 12 0 0 1 24 0 v10" fill="none" stroke="' + C.linea + '" stroke-width="4"/>' +
      t(210, 80, "versione: 1.04", { f: 11 }) + t(210, 98, "impronta: 7A3F…", { f: 11 }) + t(210, 126, "se il codice cambia,", { f: 11 }) + t(210, 142, "l'impronta non coincide", { f: 11, c: C.no }) +
      '<rect x="205" y="85" width="110" height="18" fill="' + C.ok + '" opacity="0.2"><animate attributeName="opacity" values="0;0.3;0" dur="2.5s" repeatCount="indefinite"/></rect>', "Protezione e identificazione del software"),
    spiega: "La parte di software che calcola le misure deve essere protetta da modifiche e riconoscibile (nome, versione, impronta): così il verificatore controlla che sia proprio quella approvata."
  };
  ["identificazione-del-software", "separazione-del-software", "interfaccia-software", "parametro-legalmente-rilevante", "legalmente-rilevante", "metrologicamente-rilevante"].forEach(function (k) { D[k] = { alias: "protezione-del-software" }; });
  D["sistema-internazionale-di-unita"] = {
    svg: svg([["s", "tempo"], ["m", "lunghezza"], ["kg", "massa"], ["A", "corrente"], ["K", "temperatura"], ["mol", "sostanza"], ["cd", "luce"]].map(function (u, i) {
      var a = -Math.PI / 2 + i * 2 * Math.PI / 7, x = 180 + 64 * Math.cos(a), y = 92 + 62 * Math.sin(a);
      return '<circle cx="' + x.toFixed(1) + '" cy="' + y.toFixed(1) + '" r="20" fill="#fff" stroke="' + C.acc + '" stroke-width="2"><animate attributeName="fill" values="#fff;#d8e8fb;#fff" begin="' + i * 0.6 + 's" dur="4.2s" repeatCount="indefinite"/></circle>' +
        t(x, y + 4, u[0], { a: "middle", f: 13, b: true }) + t(x, y + 32, u[1], { a: "middle", f: 9 });
    }).join('') + t(180, 99, "SI", { a: "middle", f: 20, b: true, c: C.acc }), "Le sette unità di base del Sistema Internazionale"),
    spiega: "Il Sistema Internazionale si fonda su sette unità di base (secondo, metro, chilogrammo, ampere, kelvin, mole, candela), definite dal 2019 fissando il valore di costanti della natura. Tutte le altre unità si ottengono da queste."
  };
  FORMULE["sistema-internazionale-di-unita"] = { f: M(I("h"), O("="), N("6,626 070 15"), O("×"), P(N(10), W(O("−"), N(34))), T(" "), R("J s")), simboli: [["h", "costante di Planck, valore esatto per definizione: da essa discende il chilogrammo"]], fonte: "Brochure SI (BIPM), 9ª ed., §2.2, tab. 1" };
  ["unita-di-base", "sistema-di-unita", "sistema-coerente-di-unita", "unita-di-misura-legali", "grandezza-di-base", "sistema-internazionale-di-grandezze", "sistema-di-grandezze"].forEach(function (k) { D[k] = { alias: "sistema-internazionale-di-unita" }; });
  D["metrologia-legale"] = {
    svg: svg(bilancia(100, 100, disp(100, 145, ["1,000 kg"], 4)) + etichettaMarchio(100, 80, "✓") +
      '<rect x="210" y="60" width="54" height="70" fill="' + C.acc + '" stroke="' + C.linea + '"/><rect x="216" y="66" width="42" height="58" fill="none" stroke="#fff"/>' + t(237, 100, "LEGGE", { a: "middle", f: 9, b: true, c: "#fff" }) +
      freccia(205, 96, 175, 96, C.acc) + t(290, 90, "regole,", { f: 10 }) + t(290, 104, "controlli,", { f: 10 }) + t(290, 118, "marchi", { f: 10 }) +
      t(180, 36, "misure giuste dove c'è un interesse pubblico", { a: "middle", f: 11 }) + t(180, 182, "commercio, salute, sicurezza, ambiente, tasse", { a: "middle", f: 11 }), "Metrologia legale"),
    spiega: "La metrologia legale è la parte della scienza delle misure regolata dalla legge: garantisce misure affidabili quando sono in gioco soldi, salute, sicurezza o ambiente."
  };
  ["legge-sulla-metrologia", "regolamento-di-metrologia-legale", "funzione-di-misura-legale", "strumento-di-misura-soggetto-a-controllo-legale", "strumento-di-misura-ammissibile-alla-verificazione", "autorita-metrologica", "raccomandazione-oiml"].forEach(function (k) { D[k] = { alias: "metrologia-legale" }; });

  /* ---------- Terza serie: operatori economici, mercato, rischio, grandezze e procedure ---------- */
  D["operatore-economico"] = {
    svg: svg([["fabbricante", 14], ["importatore", 102], ["distributore", 190], ["utilizzatore", 278]].map(function (r, i) { return scatola(r[1], 84, 72, 34, r[0]) + (i < 3 ? freccia(r[1] + 74, 101, r[1] + 86, 101) : ''); }).join('') +
      '<rect x="0" y="0" width="16" height="12" fill="#e9c98f" stroke="' + C.linea + '"><animateMotion path="M40,66 L128,66 L216,66 L304,66" dur="6s" repeatCount="indefinite"/></rect>' +
      t(140, 140, "mandatario: agisce per conto del fabbricante", { a: "middle", f: 10 }) + '<line x1="50" y1="120" x2="50" y2="136" stroke="' + C.tenue + '" stroke-dasharray="3 2"/>' +
      t(180, 36, "chi fabbrica, importa o vende lo strumento", { a: "middle", f: 11 }) + t(180, 172, "ognuno ha obblighi precisi verso chi compra", { a: "middle", f: 11, b: true }), "La catena degli operatori economici"),
    spiega: "Sono le persone o imprese che fanno arrivare lo strumento a chi lo usa: fabbricante, suo mandatario, importatore, distributore. La legge dà a ciascuno obblighi precisi."
  };
  ["operatori-economici", "fabbricante", "importatore", "distributore", "mandatario", "rappresentante-autorizzato", "fornitore-di-servizi-di-logistica", "utilizzatore-finale", "titolare-dello-strumento", "prestatore-di-servizi-della-societa-dell-informazione", "interfaccia-online"].forEach(function (k) { D[k] = { alias: "operatore-economico" }; });
  D["immissione-sul-mercato"] = {
    svg: svg('<line x1="30" y1="110" x2="330" y2="110" stroke="' + C.linea + '" stroke-width="2"/>' +
      [[62, "immissione", "prima volta nell'UE"], [180, "messa a disposizione", "vendite successive"], [298, "messa in servizio", "primo uso"]].map(function (p, i) {
        return '<circle cx="' + p[0] + '" cy="110" r="9" fill="' + C.acc + '"><animate attributeName="r" values="7;11;7" begin="' + i + 's" dur="3s" repeatCount="indefinite"/></circle>' + t(p[0], 90, p[1], { a: "middle", f: 10, b: true }) + t(p[0], 136, p[2], { a: "middle", f: 9 });
      }).join('') + '<rect x="0" y="0" width="16" height="12" fill="#e9c98f" stroke="' + C.linea + '"><animateMotion path="M54,62 L172,62 L290,62" dur="6s" repeatCount="indefinite"/></rect>' +
      t(180, 36, "le tappe della vita commerciale dello strumento", { a: "middle", f: 11 }) + t(180, 172, "da quel momento valgono gli obblighi di legge", { a: "middle", f: 10 }), "Immissione sul mercato, messa a disposizione, messa in servizio"),
    spiega: "Immettere sul mercato vuol dire rendere disponibile per la prima volta uno strumento nell'Unione europea; ogni passaggio successivo è una messa a disposizione; la messa in servizio è il primo utilizzo."
  };
  ["messa-a-disposizione-sul-mercato", "messa-in-servizio", "immissione-in-libera-pratica", "prodotti-che-entrano-nel-mercato-dell-unione", "autorita-doganali"].forEach(function (k) { D[k] = { alias: "immissione-sul-mercato" }; });
  D["normativa-europea"] = {
    svg: svg('<polygon points="180,30 300,160 60,160" fill="none" stroke="' + C.linea + '" stroke-width="1.5"/>' +
      '<line x1="117" y1="98" x2="243" y2="98" stroke="' + C.linea + '"/>' + '<line x1="90" y1="128" x2="270" y2="128" stroke="' + C.linea + '"/>' +
      t(180, 86, "norme UE", { a: "middle", f: 10, b: true }) + t(180, 118, "leggi nazionali", { a: "middle", f: 10, b: true }) + t(180, 150, "decreti, norme tecniche, guide", { a: "middle", f: 10 }) +
      '<rect x="60" y="30" width="240" height="130" fill="' + C.acc + '" opacity="0"><animate attributeName="opacity" values="0;0.08;0" dur="3s" repeatCount="indefinite"/></rect>' +
      t(180, 182, "le regole più in alto valgono sopra quelle più in basso", { a: "middle", f: 10 }), "Gerarchia delle regole"),
    spiega: "Gli strumenti di misura sono regolati a più livelli: norme europee comuni a tutti gli Stati, leggi nazionali che le applicano, decreti e norme tecniche per i dettagli."
  };
  ["normativa-comunitaria-di-armonizzazione", "normativa-di-armonizzazione-dell-unione", "normativa-nazionale", "organismo-nazionale-responsabile", "unioncamere", "autorita-interpellata", "autorita-richiedente", "categoria-di-strumenti"].forEach(function (k) { D[k] = { alias: "normativa-europea" }; });
  D["riconoscimento-della-verificazione"] = { alias: "marchio-di-verificazione" };
  D["riqualificazione-di-uno-strumento-di-misura"] = { alias: "verificazione-prima" };
  D["misura-volontaria"] = { alias: "vigilanza-del-mercato" };
  D["scia"] = { alias: "accreditamento" }; D["organismo"] = { alias: "accreditamento" };
  D["rischio"] = {
    svg: svg('<line x1="50" y1="160" x2="300" y2="160" stroke="' + C.linea + '"/><line x1="50" y1="160" x2="50" y2="40" stroke="' + C.linea + '"/>' +
      '<rect x="50" y="40" width="250" height="120" fill="url(#gr)"/>' + '<defs><linearGradient id="gr" x1="0" y1="1" x2="1" y2="0"><stop offset="0" stop-color="' + C.ok + '" stop-opacity="0.25"/><stop offset="0.5" stop-color="' + C.giallo + '" stop-opacity="0.3"/><stop offset="1" stop-color="' + C.no + '" stop-opacity="0.35"/></linearGradient></defs>' +
      '<circle r="7" fill="' + C.linea + '"><animateMotion path="M80,140 L170,100 L270,60 L80,140" dur="7s" repeatCount="indefinite"/></circle>' +
      t(300, 178, "gravità del danno →", { a: "end", f: 10 }) + t(56, 36, "probabilità ↑", { f: 10 }) + t(275, 56, "grave", { a: "middle", f: 11, b: true, c: C.no }) + t(85, 152, "basso", { a: "middle", f: 10, c: C.ok }), "Rischio: probabilità per gravità"),
    spiega: "Il rischio unisce due cose: quanto è probabile che un danno accada e quanto sarebbe grave. Un prodotto presenta un rischio grave quando la combinazione richiede un intervento rapido delle autorità."
  };
  FORMULE["rischio"] = { f: M(I("R"), O("="), I("P"), O("×"), I("G")), simboli: [["R", "livello di rischio"], ["P", "probabilità che il danno si verifichi"], ["G", "gravità del danno"]], spiega: "Il rischio unisce due cose: quanto è probabile che un danno accada e quanto sarebbe grave." };
  ["prodotto-che-presenta-un-rischio", "prodotto-che-presenta-un-rischio-grave"].forEach(function (k) { D[k] = { alias: "rischio" }; FORMULE[k] = { alias: "rischio" }; });
  D["curva-di-taratura"] = {
    svg: svg('<line x1="50" y1="160" x2="320" y2="160" stroke="' + C.linea + '"/><line x1="50" y1="160" x2="50" y2="40" stroke="' + C.linea + '"/>' +
      '<path d="M50 160 Q 180 100 310 50" fill="none" stroke="' + C.acc + '" stroke-width="2"/>' + '<path d="M50 150 Q 180 90 310 40 L310 60 Q 180 110 50 170 Z" fill="' + C.acc + '" opacity="0.12"/>' +
      [[90, 141], [140, 120], [190, 99], [240, 79], [290, 58]].map(function (p, i) { return '<g opacity="0">' + '<circle cx="' + p[0] + '" cy="' + p[1] + '" r="5" fill="' + C.no + '"/><animate attributeName="opacity" values="0;0;1;1" keyTimes="0;' + (0.1 + i * 0.15).toFixed(2) + ';' + (0.15 + i * 0.15).toFixed(2) + ';1" dur="7s" repeatCount="indefinite"/></g>'; }).join('') +
      t(316, 176, "valore del campione x", { a: "end", f: 10 }) + t(56, 36, "indicazione y", { f: 10 }) + t(200, 140, "punti misurati con i campioni", { f: 10, c: C.no }), "Curva di taratura"),
    spiega: "Si misurano più campioni di valore noto e si traccia la curva che lega indicazione e valore: con essa ogni lettura futura si converte nel valore corretto."
  };
  D["diagramma-di-taratura"] = { alias: "curva-di-taratura" };
  D["compatibilita-metrologica"] = {
    svg: svg('<line x1="30" y1="150" x2="330" y2="150" stroke="' + C.linea + '"/>' +
      '<rect x="90" y="70" width="120" height="20" fill="' + C.acc + '" opacity="0.3"/><line x1="150" y1="64" x2="150" y2="96" stroke="' + C.acc + '" stroke-width="2"/>' + t(150, 60, "laboratorio A: y₁ ± u₁", { a: "middle", f: 10, c: C.acc }) +
      '<rect x="170" y="110" width="110" height="20" fill="' + C.ok + '" opacity="0.3"><animate attributeName="x" values="170;250;170" dur="6s" repeatCount="indefinite"/></rect>' +
      t(225, 146, "laboratorio B: y₂ ± u₂", { a: "middle", f: 10, c: C.ok }) +
      t(180, 30, "le fasce si sovrappongono: risultati compatibili", { a: "middle", f: 11 }) + t(180, 178, "se si separano troppo, almeno uno dei due sbaglia", { a: "middle", f: 10, c: C.no }), "Compatibilità tra due risultati"),
    spiega: "Due laboratori misurano la stessa cosa: i risultati sono compatibili se la loro differenza è piccola rispetto alle incertezze."
  };
  D["confrontabilita-metrologica"] = { alias: "riferibilita-metrologica" };
  D["equazione-tra-grandezze"] = {
    svg: svg('<line x1="30" y1="140" x2="330" y2="140" stroke="' + C.linea + '"/>' +
      '<g><animateTransform attributeName="transform" type="translate" values="0,0;230,0;230,0" keyTimes="0;0.8;1" dur="5s" repeatCount="indefinite"/><rect x="40" y="112" width="50" height="20" rx="5" fill="' + C.acc + '"/><circle cx="52" cy="136" r="6" fill="' + C.linea + '"/><circle cx="80" cy="136" r="6" fill="' + C.linea + '"/></g>' +
      freccia(65, 160, 295, 160, C.ok) + t(180, 176, "lunghezza l = 100 m", { a: "middle", f: 11, c: C.ok }) +
      '<circle cx="300" cy="60" r="22" fill="#fff" stroke="' + C.linea + '"/><line x1="300" y1="60" x2="300" y2="44" stroke="' + C.no + '" stroke-width="2"><animateTransform attributeName="transform" type="rotate" values="0 300 60;360 300 60" dur="5s" repeatCount="indefinite"/></line>' + t(300, 96, "t = 5 s", { a: "middle", f: 11 }) +
      t(30, 50, "v = l / t = 100 m / 5 s = 20 m/s", { f: 13, b: true }) + t(30, 72, "= 72 km/h", { f: 12 }), "Equazione tra grandezze: velocità"),
    spiega: "Le grandezze sono legate da equazioni: la velocità è la lunghezza percorsa divisa per il tempo. Cambiando unità, il numero cambia ma la grandezza resta la stessa."
  };
  ["equazione-tra-unita", "equazione-tra-valori-numerici", "fattore-di-conversione-tra-unita", "grandezza-derivata", "unita-derivata", "unita-derivata-coerente", "dimensione-di-una-grandezza", "calcolo-con-le-grandezze", "grandezza-adimensionale"].forEach(function (k) { D[k] = { alias: "equazione-tra-grandezze" }; });
  ["grandezza", "unita-di-misura-fuori-sistema"].forEach(function (k) { D[k] = { alias: "valore-di-una-grandezza" }; });
  D["multiplo-di-un-unita"] = {
    svg: svg([["1 km", "= 10³ m", 40], ["1 m", "unità", 100], ["1 mm", "= 10⁻³ m", 160]].map(function (r, i) {
      return '<rect x="40" y="' + (r[2] + 4) + '" width="' + [260, 130, 30][i] + '" height="14" fill="' + [C.acc, C.ok, C.giallo][i] + '" opacity="0.5"><animate attributeName="width" values="0;' + [260, 130, 30][i] + ';' + [260, 130, 30][i] + '" dur="4s" begin="' + i * 0.5 + 's" repeatCount="indefinite"/></rect>' +
        t(40, r[2], r[0] + "  " + r[1], { f: 12, b: true });
    }).join('') + t(320, 120, "prefissi SI:", { a: "end", f: 10 }) + t(320, 134, "potenze di dieci", { a: "end", f: 10 }), "Multipli e sottomultipli"),
    spiega: "Multipli e sottomultipli si ottengono moltiplicando o dividendo l'unità per una potenza di dieci, indicata dal prefisso (chilo, milli…). Il disegno non è in scala."
  };
  D["sottomultiplo-di-un-unita"] = { alias: "multiplo-di-un-unita" };
  ["modello-di-misura", "grandezza-d-ingresso-in-un-modello-di-misura", "grandezza-d-uscita-in-un-modello-di-misura", "incertezza-strumentale"].forEach(function (k) { D[k] = { alias: "incertezza-tipo-composta" }; });
  ["valutazione-di-tipo-b-dell-incertezza", "incertezza-tipo-relativa", "incertezza-obiettivo", "probabilita-di-copertura", "incertezza-definizionale", "incertezza-di-misura-allo-zero"].forEach(function (k) { D[k] = { alias: "incertezza-di-misura" }; });
  D["procedura-di-misura"] = {
    svg: svg(["1. controllare le condizioni (temperatura)", "2. azzerare lo strumento", "3. appoggiare l'oggetto al centro", "4. attendere la stabilità e leggere", "5. scrivere valore, incertezza, unità"].map(function (r, i) {
      return '<g opacity="0">' + t(40, 50 + i * 26, r, { f: 12 }) + '<animate attributeName="opacity" values="0;0;1;1" keyTimes="0;' + (i * 0.15).toFixed(2) + ';' + (i * 0.15 + 0.05).toFixed(2) + ';1" dur="7s" repeatCount="indefinite"/></g>';
    }).join('') + t(180, 28, "PROCEDURA SCRITTA (esempio per una pesata)", { a: "middle", f: 10, b: true }), "Procedura di misura"),
    spiega: "La procedura descrive passo per passo come fare la misura, in modo che chiunque la segua ottenga risultati confrontabili."
  };
  ["procedura-di-misura-di-riferimento", "procedura-di-misura-primaria-di-riferimento", "metodo-di-misura"].forEach(function (k) { D[k] = { alias: "procedura-di-misura" }; });
  D["principio-di-misura"] = { alias: "strumento-per-pesare" };
  D["funzione-di-misura"] = { alias: "strumento-per-pesare" };
  ["calibratore", "campione-intrinseco", "conservazione-di-un-campione", "dispositivo-di-trasferimento", "valore-convenzionale", "valore-di-riferimento"].forEach(function (k) { D[k] = { alias: "campione-di-misura" }; });
  ["dati-di-riferimento", "dati-di-riferimento-normalizzati", "commutabilita-di-un-materiale-di-riferimento"].forEach(function (k) { D[k] = { alias: "materiale-di-riferimento" }; });
  D["valore-nominale"] = { alias: "misura-materializzata" };
  ["precisione-intermedia", "condizione-di-precisione-intermedia"].forEach(function (k) { D[k] = { alias: "riproducibilita-di-misura" }; });
  D["selettivita-di-un-sistema-di-misura"] = { alias: "sensore" }; D["rivelatore"] = { alias: "sensore" };
  D["scala-ordinale"] = {
    svg: svg([1, 2, 3, 4, 5, 6, 7, 8, 9, 10].map(function (n, i) { var h = 10 + i * 9; return '<rect x="' + (30 + i * 30) + '" y="' + (160 - h) + '" width="22" height="' + h + '" fill="' + C.acc + '" opacity="' + (0.25 + i * 0.07).toFixed(2) + '"/>' + t(41 + i * 30, 176, String(n), { a: "middle", f: 11 }); }).join('') +
      '<polygon points="0,0 -7,-12 7,-12" fill="' + C.no + '"><animateTransform attributeName="transform" type="translate" values="41,62;131,62;311,62;41,62" dur="7s" repeatCount="indefinite"/></polygon>' +
      t(180, 24, "esempio: durezza di Mohs, dal talco (1) al diamante (10)", { a: "middle", f: 11 }) + t(180, 42, "conta l'ordine, non la distanza tra i gradini", { a: "middle", f: 10, c: C.no }), "Scala ordinale"),
    spiega: "In una scala ordinale i valori si possono solo mettere in ordine (più duro, meno duro), ma le differenze tra i gradini non hanno un significato numerico: 10 non è \"il doppio\" di 5."
  };
  ["grandezza-ordinale", "scala-di-riferimento-convenzionale", "scala-di-valori-di-una-grandezza"].forEach(function (k) { D[k] = { alias: "scala-ordinale" }; });
  ["dispositivo-ausiliario", "dispositivo-di-controllo-interno", "terminale", "interfaccia-utente", "sottounita", "famiglia-di-moduli", "famiglia-di-strumenti-di-misura", "strumento-di-misura-associato"].forEach(function (k) { D[k] = { alias: "catena-di-misura" }; });
  ["strumento-di-controllo", "apparecchiatura-di-verificazione", "apparecchiatura-in-prova", "esame-preliminare"].forEach(function (k) { D[k] = { alias: "verificazione-prima" }; });
  D["prova-di-funzionamento"] = { alias: "condizione-nominale-di-funzionamento" };
  ["parametro-specifico-del-dispositivo", "parametro-specifico-del-tipo"].forEach(function (k) { D[k] = { alias: "protezione-del-software" }; });
  D["indicazione-del-bianco"] = { alias: "errore-di-zero" };
  ["verifica-vim", "validazione"].forEach(function (k) { D[k] = { alias: "valutazione-della-conformita" }; });
  D["metrologia"] = { alias: "misurazione" };

  /* ---------- Quarta serie: alcol, velocità, semafori; schede svizzere e straniere collegate ---------- */
  D["tenore-alcolico"] = {
    svg: svg('<path d="M110 50 L120 160 L180 160 L190 50 Z" fill="none" stroke="' + C.linea + '" stroke-width="2"/>' +
      '<path d="M114 90 L120 160 L180 160 L186 90 Z" fill="' + C.acc + '" opacity="0.15"/>' +
      (function () { var h = '', pts = [[125,100],[140,110],[160,98],[175,108],[130,125],[150,130],[168,122],[178,140],[128,148],[145,150],[162,145],[138,138],[155,115],[170,152]]; pts.forEach(function (p, i) { h += '<circle cx="' + p[0] + '" cy="' + p[1] + '" r="3.2" fill="' + (i % 3 === 0 ? C.giallo : C.acc) + '"><animate attributeName="cy" values="' + p[1] + ';' + (p[1] - 3) + ';' + p[1] + '" dur="' + (2 + i % 3) + 's" repeatCount="indefinite"/></circle>'; }); return h; })() +
      '<circle cx="60" cy="120" r="4" fill="' + C.giallo + '"/>' + t(68, 124, "alcol", { f: 10 }) + '<circle cx="60" cy="138" r="4" fill="' + C.acc + '"/>' + t(68, 142, "acqua", { f: 10 }) + t(150, 176, "miscela omogenea", { a: "middle", f: 10 }) +
      t(210, 80, "% vol: volume di alcol puro", { f: 11 }) + t(210, 96, "diviso volume totale", { f: 11 }) + t(210, 124, "% mass: massa di alcol puro", { f: 11 }) + t(210, 140, "diviso massa totale", { f: 11 }) +
      t(180, 194, "a temperatura di riferimento (il volume cambia col calore)", { a: "middle", f: 10 }), "Tenore alcolico di una miscela"),
    spiega: "Dice quanto alcol c'è in una bevanda o in una miscela di acqua e alcol: in percento del volume (% vol) o della massa (% mass). Il volume dipende dalla temperatura, perciò si riferisce a condizioni fissate."
  };
  FORMULE["tenore-alcolico"] = { f: M(I("φ"), O("="), F(S(I("V"), T("alcol")), S(I("V"), T("tot"))), O("·"), N(100), T(" % vol"), O(","), T("    "), I("w"), O("="), F(S(I("m"), T("alcol")), S(I("m"), T("tot"))), O("·"), N(100), T(" % mass")), simboli: [["φ", "tenore in percento del volume"], ["V<sub>alcol</sub>, V<sub>tot</sub>", "volume di alcol puro e volume totale della miscela"], ["w", "tenore in percento della massa"], ["m<sub>alcol</sub>, m<sub>tot</sub>", "massa di alcol puro e massa totale"]] };
  ["alcol", "quantita-di-alcol", "percento-del-volume-vol", "percento-della-massa-mass"].forEach(function (k) { D[k] = { alias: "tenore-alcolico" }; FORMULE[k] = { alias: "tenore-alcolico" }; });
  D["strumenti-di-misurazione-per-i-controlli-della-velocita"] = {
    svg: svg('<line x1="20" y1="140" x2="340" y2="140" stroke="' + C.linea + '" stroke-width="2"/>' +
      '<line x1="120" y1="120" x2="120" y2="150" stroke="' + C.no + '" stroke-width="3"/><line x1="240" y1="120" x2="240" y2="150" stroke="' + C.no + '" stroke-width="3"/>' +
      t(120, 168, "sensore 1", { a: "middle", f: 10 }) + t(240, 168, "sensore 2", { a: "middle", f: 10 }) + freccia(125, 186, 235, 186, C.ok) + t(180, 182, "d", { a: "middle", f: 11, c: C.ok, b: true }) +
      '<g><animateTransform attributeName="transform" type="translate" values="-60,0;380,0" dur="4s" repeatCount="indefinite"/><rect x="0" y="112" width="50" height="20" rx="5" fill="' + C.acc + '"/><circle cx="12" cy="136" r="6" fill="' + C.linea + '"/><circle cx="40" cy="136" r="6" fill="' + C.linea + '"/></g>' +
      '<rect x="230" y="40" width="110" height="34" rx="4" fill="#102030"/>' + t(285, 63, "72 km/h", { a: "middle", f: 14, b: true, c: "#5cf28a" }) +
      t(20, 50, "si misura il tempo Δt", { f: 11 }) + t(20, 66, "tra i due sensori", { f: 11 }), "Misura della velocità di un veicolo"),
    spiega: "Gli strumenti per il controllo della velocità misurano il tempo che un veicolo impiega a percorrere una distanza nota (o usano l'effetto Doppler di un'onda riflessa) e ne ricavano la velocità."
  };
  FORMULE["strumenti-di-misurazione-per-i-controlli-della-velocita"] = { f: M(I("v"), O("="), F(I("d"), W(O("Δ"), I("t")))), simboli: [["v", "velocità del veicolo"], ["d", "distanza nota tra i due punti di rilevamento"], ["Δt", "tempo misurato per percorrerla"]] };
  D["strumenti-di-misurazione-per-l-esame-ufficiale-degli-indicatori-di-velocita"] = { alias: "strumenti-di-misurazione-per-i-controlli-della-velocita" };
  FORMULE["strumenti-di-misurazione-per-l-esame-ufficiale-degli-indicatori-di-velocita"] = { alias: "strumenti-di-misurazione-per-i-controlli-della-velocita" };
  D["strumenti-di-misurazione-per-la-sorveglianza-della-fase-rossa-ai-semafori"] = {
    svg: svg('<rect x="60" y="30" width="40" height="110" rx="8" fill="#2a2f36"/>' +
      '<circle cx="80" cy="52" r="12" fill="' + C.no + '"><animate attributeName="opacity" values="0.25;0.25;1;1" keyTimes="0;0.3;0.31;1" dur="6s" repeatCount="indefinite"/></circle><circle cx="80" cy="85" r="12" fill="' + C.giallo + '" opacity="0.25"/><circle cx="80" cy="118" r="12" fill="' + C.ok + '"><animate attributeName="opacity" values="1;1;0.25;0.25" keyTimes="0;0.3;0.31;1" dur="6s" repeatCount="indefinite"/></circle>' +
      '<line x1="120" y1="160" x2="340" y2="160" stroke="' + C.linea + '" stroke-width="2"/><line x1="200" y1="150" x2="200" y2="170" stroke="#fff" stroke-width="4"/>' + t(200, 186, "linea di arresto", { a: "middle", f: 10 }) +
      '<g><animateTransform attributeName="transform" type="translate" values="0,0;220,0" dur="6s" repeatCount="indefinite"/><rect x="110" y="132" width="50" height="20" rx="5" fill="' + C.acc + '"/></g>' +
      t(200, 50, "si registra quanto tempo", { f: 10 }) + t(200, 66, "dopo l'accensione del rosso", { f: 10 }) + t(200, 82, "il veicolo passa la linea", { f: 10 }), "Sorveglianza della fase rossa al semaforo"),
    spiega: "Questi strumenti registrano se un veicolo supera la linea di arresto con il rosso, misurando quanto tempo è passato dall'accensione del rosso: il tempo deve essere misurato con precisione nota."
  };
  FORMULE["strumenti-di-misurazione-per-la-sorveglianza-della-fase-rossa-ai-semafori"] = { f: M(S(I("t"), T("rosso")), O("="), S(I("t"), T("passaggio")), O("−"), S(I("t"), T("accensione rosso"))), simboli: [["t<sub>rosso</sub>", "tempo trascorso dall'accensione del rosso al passaggio sulla linea"]] };
  D["errori-massimi-tollerati"] = { alias: "errore-massimo-tollerato" }; FORMULE["errori-massimi-tollerati"] = { alias: "errore-massimo-tollerato" };
  ["contenuto-effettivo", "imballaggio-multiplo", "imballaggio-preconfezionato", "quantita-netta", "quantita-nominale", "merce-misurabile", "vendita-di-merce-sfusa", "peso-sgocciolato"].forEach(function (k) { D[k] = { alias: "preimballaggio" }; });
  ["contenuto-effettivo", "quantita-netta", "quantita-nominale"].forEach(function (k) { FORMULE[k] = { alias: "preimballaggio" }; });
  D["metodo-di-misurazione"] = { alias: "procedura-di-misura" };
  ["strumento-di-misurazione", "strumento-di-misurazione-elettronico", "strumento-di-misurazione-non-elettronico"].forEach(function (k) { D[k] = { alias: "strumento-di-misura" }; FORMULE[k] = { alias: "strumento-di-misura" }; });
  D["tipo"] = { alias: "approvazione-del-tipo" }; D["ammissione"] = { alias: "approvazione-del-tipo" };
  D["utilizzatore"] = { alias: "operatore-economico" }; D["commercializzazione"] = { alias: "immissione-sul-mercato" };
  D["verificazione"] = { alias: "verificazione-di-uno-strumento-di-misura" }; FORMULE["verificazione"] = { alias: "verificazione-di-uno-strumento-di-misura" };
  /* schede da fonti straniere collegate al termine italiano con lo stesso significato (corrispondenza esatta del termine) */
  var STRANIERI = {"accuracy-class-vim-4-25":"classe-di-accuratezza","audit-trail-oiml-d-31-3-1-1":"registro-degli-eventi","audit-trail-oiml-d-31-3-1-2":"registro-degli-eventi","calibration-oiml-v-2-200-2-39-2":"taratura","calibration-oiml-v2-200-2012-2-39-2":"taratura","calibration-vim-2-39":"taratura","control-instrument-viml-5-08-2":"strumento-di-controllo","device-specific-parameter-viml-4-12-2":"parametro-specifico-del-dispositivo","disturbance-oiml-d-11-3-13-2":"disturbo","disturbance-oiml-v-1-5-19-1":"disturbo","durability-oiml-d-11-3-17":"durabilita","error-of-indication-adapted-from-vim-1993-3-10":"errore-di-indicazione","error-of-indication-vim-1993-5-20-1":"errore-di-indicazione","fault-limit-oiml-v-1-5-12-1":"limite-di-guasto","fault-limit-viml-5-13-2":"limite-di-guasto","fault-oiml-d-11-2013-3-9":"guasto","fault-oiml-d-11-3-10":"guasto","fault-oiml-d-11-3-9":"guasto","fault-oiml-v-1-5-12-1":"guasto","fault-viml-5-12-2":"guasto","influence-factor-viml-5-18-2":"fattore-d-influenza","influence-quantity-vim-1993-2-7-1":"grandezza-d-influenza","influence-quantity-vim-2-52":"grandezza-d-influenza","initial-intrinsic-error-viml-5-11-2":"errore-intrinseco-iniziale","initial-verification-oiml-v-1-2-12-1":"verificazione-prima","instrumental-drift-vim-4-21":"deriva-strumentale","intrinsic-error-oiml-d-11-2013-3-7":"errore-intrinseco","intrinsic-error-oiml-d-11-3-7":"errore-intrinseco","intrinsic-error-oiml-d-11-3-8":"errore-intrinseco","intrinsic-error-vim-1993-5-24-1":"errore-intrinseco","intrinsic-error-vim-1993-5-4":"errore-intrinseco","intrinsic-error-viml-0-06-2":"errore-intrinseco","legally-relevant-oiml-d-31-2008-3-1-29":"legalmente-rilevante","legally-relevant-oiml-d-31-3-1-25":"legalmente-rilevante","legally-relevant-oiml-d-31-3-1-29":"legalmente-rilevante","legally-relevant-oiml-v-1-4-08-1":"legalmente-rilevante","legally-relevant-parameter-oiml-d-31-3-1-26":"parametro-legalmente-rilevante","mandatory-periodic-verification-oiml-v-1-2-14-1":"verificazione-periodica-obbligatoria","maximum-permissible-measurement-error-oiml-v2-200-2012-0-05-2":"errore-massimo-tollerato","measurand-vim-2-3":"misurando","measurement-error-oiml-v-2-200-2-16-2":"errore-di-misura","measurement-error-vim-2-16-1":"errore-di-misura","measurement-precision-oiml-v-2-200-2-qq-15-2":"precisione-di-misura","measurement-precision-vim-2-15":"precisione-di-misura","measurement-repeatability-oiml-v-2-200-2-21-2":"ripetibilita-di-misura","measurement-reproducibility-oiml-v-2-200-2-25-2":"riproducibilita-di-misura","measuring-transducer-vim-3-7":"trasduttore-di-misura","performance-test-oiml-d-11-3-20-3":"prova-di-funzionamento","resolution-of-a-displaying-device-vim-4-15":"risoluzione-di-un-dispositivo-visualizzatore","sealing-oiml-v-1-2-20-1":"sigillatura","sensor-vim-3-8":"sensore","significant-fault-oiml-v-1-5-14-1":"guasto-significativo","significant-fault-viml-5-14-2":"guasto-significativo","significant-fault-viml-5-14":"guasto-significativo","software-identification-oiml-d-31-3-1-48-5":"identificazione-del-software","software-identification-viml-6-01-2":"identificazione-del-software","software-separation-viml-6-02-2":"separazione-del-software","subsequent-verification-oiml-v-1-2-13-1":"verificazione-successiva","test-program-oiml-d-11-3-20-2":"programma-di-prova","type-approval-viml-2-05":"approvazione-del-tipo","type-pattern-evaluation-viml-2-04":"valutazione-del-tipo","type-specific-parameter-viml-4-11-2":"parametro-specifico-del-tipo","user-interface-oiml-d-31-3-1-60-5":"interfaccia-utente","verification-of-a-measuring-instrument-viml-2-09":"verificazione-di-uno-strumento-di-misura","verification-oiml-v2-200-2012-2-44-2":"verifica-vim","zero-adjustment-of-a-measuring-system-vim-3-11":"azzeramento-di-un-sistema-di-misura","accreditation-iso-iec-17000-2004-5-6-1-1":"accreditamento","accuracy-measurement-accuracy-vim-2-13":"accuratezza-di-misura","agentes-economicos":"operatori-economici","calibracion":"taratura","certified-reference-material-crm-vim-5-14":"materiale-di-riferimento-certificato","comercializacion":"messa-a-disposizione-sul-mercato","computer-terminal":"terminale","error-of-measurement":"errore-di-misura","importador":"importatore","instrumento-de-medida":"strumento-di-misura","interfaz-de-usuario":"interfaccia-utente","marcado-ce":"marcatura-ce","material-de-referencia":"materiale-di-riferimento","maximum-permissible-errors":"errori-massimi-tollerati","measurement-repeatability-repeatability-vim-2-21":"ripetibilita-di-misura","measurement-reproducibility-reproducibility-vim-2-25":"riproducibilita-di-misura","measurement-transducer":"trasduttore-di-misura","medida-materializada":"misura-materializzata","method-of-measurement":"metodo-di-misura","net-quantity":"quantita-netta","nominal-quantity":"quantita-nominale","organismo-notificado":"organismo-notificato","parametro-legalmente-relevante":"parametro-legalmente-rilevante","perturbacion":"disturbo","place-on-the-market":"immissione-sul-mercato","principle-of-measurement":"principio-di-misura","proteccion-del-software":"protezione-del-software","reference-quantity-value-reference-value-vim-5-18":"valore-di-riferimento","representante-autorizado":"rappresentante-autorizzato","type-evaluation":"valutazione-del-tipo","type":"tipo","uncertainty-of-measurement":"incertezza-di-misura","unit-of-measurement":"unita-di-misura","validacion":"validazione","verify":"verifica-vim","patron-de-medida":"campione-di-misura","puesta-en-servicio":"messa-in-servizio"};

  /* ---------- Schema a bersaglio (da uno schema dell'Ing. Maurizio Recca), animato ----------
     Asse verticale = segno dell'errore (su: lo strumento segna più del vero; giù: segna meno).
     Distanza dal centro = ampiezza dell'errore. Cerchio blu = errore massimo tollerato (EMT) di esempio.
     Scala: raggio 46 = 0,020 kWh (5 % di 0,400 kWh), quindi 1 % = 9,2 unità. */
  function bersaglioRecca() {
    var U = [[0.3, -0.5], [-0.8, 0.2], [0.6, 0.7], [-0.2, -1.0], [1.0, 0.1], [-0.6, -0.6], [0.1, 0.9], [-1.1, 0.5], [0.2, -0.8], [-0.3, 0.3]];
    var casi = [
      { l: "A", cx: 90, sp: 6, sh: [0, 0], righe: ["media valori misurati: 0,400 kWh", "errore sistematico ≈ 0", "s ≈ 0,002 kWh (dev. standard sper.)", "errori tutti entro l'EMT"], esito: ["giustezza alta", "precisione alta", "ACCURATEZZA ALTA"], col: C.ok },
      { l: "B", cx: 270, sp: 20, sh: [0, 0], righe: ["media valori misurati: 0,400 kWh", "errore sistematico ≈ 0", "s ≈ 0,006 kWh (dev. standard sper.)", "errori entro l'EMT"], esito: ["giustezza alta", "precisione bassa", "ACCURATEZZA BASSA"], col: C.giallo },
      { l: "C", cx: 450, sp: 6, sh: [0, -28], righe: ["media valori misurati: 0,412 kWh", "errore sistematico ≈ +0,012 kWh", "s ≈ 0,002 kWh (dev. standard sper.)", "entro l'EMT, ma sempre positivi"], esito: ["giustezza bassa", "precisione alta", "ACCURATEZZA BASSA"], col: C.giallo },
      { l: "D", cx: 630, sp: 20, sh: [0, -28], righe: ["media valori misurati: 0,412 kWh", "errore sistematico ≈ +0,012 kWh", "s ≈ 0,006 kWh (dev. standard sper.)", "un errore oltre l'EMT"], esito: ["giustezza bassa", "precisione bassa", "ACCURATEZZA BASSA"], col: C.no }
    ];
    var cy = 200, DUR = 18, h = '';
    function kt(a) { return a.map(function (x) { return x.toFixed(3); }).join(';'); }
    h += '<rect x="0" y="0" width="720" height="500" rx="12" fill="' + C.fondo + '"/>';
    h += t(360, 13, "valore di riferimento (campione di misura): 0,400 kWh di energia attiva", { a: "middle", f: 11, b: true }) + t(360, 25, "cerchio blu: errore massimo tollerato (EMT), esempio ± 0,020 kWh", { a: "middle", f: 10 }) +
      t(360, 39, "+ (metà alta): errori a favore di chi vende  ·  − (metà bassa): errori a favore del cittadino", { a: "middle", f: 10.5, b: true, c: "#8a1040" });
    h += '<path d="M14 66 q0 -10 10 -10 h322 q10 0 10 10" fill="none" stroke="' + C.linea + '"/>' + '<a href="#termine/giustezza-di-misura">' + t(180, 52, "errore sistematico ≈ 0: GIUSTEZZA ALTA", { a: "middle", f: 11, b: true, c: C.acc }) + '</a>';
    h += '<path d="M374 66 q0 -10 10 -10 h322 q10 0 10 10" fill="none" stroke="' + C.linea + '"/>' + '<a href="#termine/giustezza-di-misura"><g><animate attributeName="opacity" values="1;1;0;0;1" keyTimes="0;0.66;0.67;0.96;1" dur="' + DUR + 's" repeatCount="indefinite" calcMode="discrete"/>' + t(540, 52, "errore sistematico grande: GIUSTEZZA BASSA", { a: "middle", f: 11, b: true, c: C.no }) + '</g>' +
      '<g opacity="0"><animate attributeName="opacity" values="0;0;1;1;0" keyTimes="0;0.66;0.67;0.96;1" dur="' + DUR + 's" repeatCount="indefinite" calcMode="discrete"/>' + t(540, 52, "dopo la regolazione: GIUSTEZZA ALTA", { a: "middle", f: 11, b: true, c: C.acc }) + '</g></a>';
    casi.forEach(function (c, i) {
      var piccola = c.sp < 10;
      h += t(c.cx, 74, piccola ? "errore casuale piccolo" : "errore casuale grande", { a: "middle", f: 10, b: true }) + t(c.cx, 86, piccola ? "precisione alta" : "precisione bassa", { a: "middle", f: 10 });
      h += t(c.cx, 98, piccola ? "contributo all'incertezza piccolo" : "contributo all'incertezza grande", { a: "middle", f: 10 });
      h += '<rect x="' + (c.cx - 80) + '" y="' + (cy - 82) + '" width="160" height="164" fill="#fff" stroke="' + C.linea + '"/>' + t(c.cx - 72, cy - 66, c.l, { f: 15, b: true, c: i < 2 ? C.linea : C.no });
      h += '<circle cx="' + c.cx + '" cy="' + cy + '" r="70" fill="#f3b6b6" stroke="' + C.linea + '"/>';
      h += '<circle cx="' + c.cx + '" cy="' + cy + '" r="58" fill="#f6c9c9" stroke="#888"/>';
      h += '<circle cx="' + c.cx + '" cy="' + cy + '" r="46" fill="#d7ecd5" stroke="#1f4fd1" stroke-width="2.5"/>';
      [12, 24, 36].forEach(function (r) { h += '<circle cx="' + c.cx + '" cy="' + cy + '" r="' + r + '" fill="none" stroke="#6b7a6a"/>'; });
      h += t(c.cx, cy + 79, "zona rossa: oltre l'EMT, NON LEGALE", { a: "middle", f: 8, b: true, c: C.no });
      h += t(c.cx - 74, cy - 8, "+", { f: 20, b: true, c: "#8a1040" }) + t(c.cx - 73, cy + 24, "−", { f: 20, b: true, c: "#8a1040" });
      h += '<line x1="' + (c.cx - 76) + '" y1="' + cy + '" x2="' + (c.cx + 76) + '" y2="' + cy + '" stroke="#333"/><line x1="' + c.cx + '" y1="' + (cy - 76) + '" x2="' + c.cx + '" y2="' + (cy + 76) + '" stroke="#333"/>';
      /* nuvola di misure: le C e D vengono regolate (riportate al centro) a metà ciclo */
      var g = '<g>';
      if (c.sh[0] || c.sh[1]) g = '<g><animateTransform attributeName="transform" type="translate" values="0,0;0,0;' + (-c.sh[0]) + ',' + (-c.sh[1]) + ';' + (-c.sh[0]) + ',' + (-c.sh[1]) + ';0,0" keyTimes="' + kt([0, 0.58, 0.7, 0.96, 1]) + '" dur="' + DUR + 's" repeatCount="indefinite"/>';
      h += g;
      U.forEach(function (u, k) {
        var x = c.cx + c.sh[0] + u[0] * c.sp, y = cy + c.sh[1] + u[1] * c.sp, a = 0.02 + k * 0.022;
        h += '<circle cx="' + x.toFixed(1) + '" cy="' + y.toFixed(1) + '" r="4" fill="#f2d21b" stroke="#6b5a00" stroke-width="0.8" opacity="0"><animate attributeName="opacity" values="0;0;1;1;0" keyTimes="' + kt([0, a, a + 0.01, 0.97, 1]) + '" dur="' + DUR + 's" repeatCount="indefinite"/></circle>';
      });
      var mx = c.cx + c.sh[0] - 0.08 * c.sp, my = cy + c.sh[1] - 0.02 * c.sp;
      h += '<circle cx="' + mx.toFixed(1) + '" cy="' + my.toFixed(1) + '" r="5" fill="#d9241b" stroke="#fff" opacity="0"><animate attributeName="opacity" values="0;0;1;1;0" keyTimes="' + kt([0, 0.26, 0.28, 0.97, 1]) + '" dur="' + DUR + 's" repeatCount="indefinite"/></circle>';
      h += '</g>';
      h += '<circle cx="' + c.cx + '" cy="' + cy + '" r="4.5" fill="#1f4fd1" stroke="#fff"/>';
      if (c.sh[0] || c.sh[1]) { /* taratura: si misura lo scostamento tra campione e media */
        h += '<g opacity="0"><animate attributeName="opacity" values="0;0;1;1;0;0" keyTimes="' + kt([0, 0.42, 0.44, 0.56, 0.58, 1]) + '" dur="' + DUR + 's" repeatCount="indefinite"/>' +
          freccia(c.cx, cy, c.cx + c.sh[0] - 3, cy + c.sh[1] + 3, "#1f4fd1") + '</g>';
      }
      if (i === 2) h += '<rect x="' + (c.cx - 84) + '" y="' + (cy - 86) + '" width="168" height="172" rx="4" fill="none" stroke="' + C.no + '" stroke-width="5" opacity="0"><animate attributeName="opacity" values="0;0;1;0.2;1;0.2;1;0;0" keyTimes="' + kt([0, 0.34, 0.345, 0.36, 0.375, 0.39, 0.405, 0.42, 1]) + '" dur="' + DUR + 's" repeatCount="indefinite"/></rect>';
      if (i === 2) { /* MID: entro l'EMT ma sempre dalla stessa parte */
        h += '<g opacity="0"><animate attributeName="opacity" values="0;0;1;1;0;0" keyTimes="' + kt([0, 0.04, 0.05, 0.65, 0.66, 1]) + '" dur="' + DUR + 's" repeatCount="indefinite"/>' +
          '<rect x="' + (c.cx - 79) + '" y="' + (cy - 81) + '" width="158" height="81" fill="#f59e0b" fill-opacity="0.22" stroke="#d97706" stroke-dasharray="5 3"/>' +
          t(c.cx + 76, cy - 69, "NON LEGALE", { a: "end", f: 11, b: true, c: C.no }) + t(c.cx + 76, cy - 59, "errori sempre +", { a: "end", f: 8.5, b: true, c: "#b45309" }) + t(c.cx + 76, cy - 4, "MID, all. V, MI-003, p. 3", { a: "end", f: 7.5, b: true, c: "#b45309" }) +
          t(c.cx, 110, "NON LEGALE (errori sempre +)", { a: "middle", f: 10, b: true, c: C.no }) + '</g>';
      }
      if (i === 3) h += '<g opacity="0"><animate attributeName="opacity" values="0;0;1;1;0;0" keyTimes="' + kt([0, 0.04, 0.05, 0.65, 0.66, 1]) + '" dur="' + DUR + 's" repeatCount="indefinite"/>' +
        t(c.cx, 110, "NON LEGALE (errore oltre l'EMT)", { a: "middle", f: 10, b: true, c: C.no }) + '</g>';
      var ty = cy + 98;
      function blocco(righe, esito, col) {
        var b = '';
        righe.forEach(function (r, k) { b += t(c.cx, ty + k * 14, r, { a: "middle", f: 9.5 }); });
        b += t(c.cx, ty + 62, esito[0] + " + " + esito[1], { a: "middle", f: 10, b: true });
        return b + t(c.cx, ty + 77, esito[2], { a: "middle", f: 11, b: true, c: col });
      }
      if (c.sh[0] || c.sh[1]) { /* dopo la regolazione i numeri cambiano */
        var dopo = piccola ? [["dopo la regolazione:", "media valori misurati: 0,400 kWh", "errore sistematico ≈ 0", "errori tutti entro l'EMT"], ["giustezza alta", "precisione alta", "ACCURATEZZA ALTA"], C.ok]
          : [["dopo la regolazione:", "media valori misurati: 0,400 kWh", "errore sistematico ≈ 0", "errori entro l'EMT"], ["giustezza alta", "precisione bassa", "ACCURATEZZA BASSA"], C.giallo];
        h += '<g><animate attributeName="opacity" values="1;1;0;0;1" keyTimes="' + kt([0, 0.66, 0.67, 0.96, 1]) + '" dur="' + DUR + 's" repeatCount="indefinite" calcMode="discrete"/>' + blocco(c.righe, c.esito, c.col) + '</g>';
        h += '<g opacity="0"><animate attributeName="opacity" values="0;0;1;1;0" keyTimes="' + kt([0, 0.66, 0.67, 0.96, 1]) + '" dur="' + DUR + 's" repeatCount="indefinite" calcMode="discrete"/>' + blocco(dopo[0], dopo[1], dopo[2]) + '</g>';
      } else h += blocco(c.righe, c.esito, c.col);
    });
    /* asse verticale: segno dell'errore */
    /* riquadro principale: errori nella norma ma non legali */
    h += '<rect x="16" y="380" width="688" height="66" rx="8" fill="#fff1f0" stroke="' + C.no + '" stroke-width="2.5"><animate attributeName="stroke-width" values="2.5;2.5;6;2.5;6;2.5;2.5" keyTimes="' + kt([0, 0.34, 0.36, 0.38, 0.40, 0.42, 1]) + '" dur="' + DUR + 's" repeatCount="indefinite"/></rect>' +
      t(360, 397, "ERRORI NELLA NORMA, MA NON LEGALI", { a: "middle", f: 16, b: true, c: C.no }) +
      t(360, 412, "Caso C: tutti gli errori stanno entro l'errore massimo tollerato (nella norma), ma sono sempre + : sempre a favore di chi vende.", { a: "middle", f: 10.5, b: true }) +
      t(360, 427, "«Il contatore non deve sfruttare gli errori massimi tollerati o favorire sistematicamente una parte.»", { a: "middle", f: 10.5, extra: ' font-style="italic"' }) +
      t(360, 440, "Direttiva 2014/32/UE (MID), allegato V, MI-003, punto 3: testo italiano ufficiale, parola per parola", { a: "middle", f: 9, c: "#555" });
    /* didascalie che cambiano con le fasi */
    var fasi = [
      [0, 0.26, "1) Ogni punto giallo è un valore misurato in condizioni di ripetibilità | il punto blu è il valore di riferimento del campione di misura"],
      [0.26, 0.34, "2) Punto rosso = media dei valori misurati: distanza dal blu = errore sistematico | sparpagliamento dei gialli = errore casuale"],
      [0.34, 0.42, "ERRORI NELLA NORMA, MA NON LEGALI: in C ogni errore è entro l'EMT | ma tutti sono + (a favore di chi vende): il contatore favorisce sistematicamente una parte"],
      [0.42, 0.58, "3) TARATURA: confronto con il campione di misura: si stima l'errore sistematico (freccia) con la sua incertezza | lo strumento di misura non viene toccato"],
      [0.58, 0.96, "4) REGOLAZIONE: operazioni sullo strumento di misura, la media torna sul valore di riferimento | C diventa come A; D come B: l'errore casuale resta"],
      [0.96, 1, " "]
    ];
    fasi.forEach(function (f) {
      var pz = f[2].split(" | ");
      h += '<text x="360" y="465" text-anchor="middle" font-family="Segoe UI,Arial,sans-serif" font-size="12" font-weight="bold" fill="' + C.linea + '" opacity="0">' + pz[0] + (pz[1] ? '<tspan x="360" dy="15">' + pz[1] + '</tspan>' : '') +
        '<animate attributeName="opacity" values="0;1;1;0" keyTimes="' + kt([0, Math.max(f[0], 0.0001), f[1], Math.min(f[1] + 0.0001, 1)].map(function (x, i) { return i === 0 ? 0 : x; })) + '" dur="' + DUR + 's" repeatCount="indefinite" calcMode="discrete"/></text>';
    });
    h += '<circle cx="60" cy="490" r="4" fill="#f2d21b" stroke="#6b5a00"/>' + t(68, 494, "valore misurato", { f: 10 }) +
      '<circle cx="160" cy="490" r="4" fill="#1f4fd1"/>' + t(168, 494, "valore di riferimento", { f: 10 }) +
      '<circle cx="285" cy="490" r="4" fill="#d9241b"/>' + t(293, 494, "media dei valori misurati", { f: 10 }) +
      '<rect x="430" y="485" width="10" height="10" fill="#d7ecd5" stroke="#1f4fd1"/>' + t(444, 494, "entro EMT", { f: 10 }) +
      '<rect x="515" y="485" width="10" height="10" fill="#f3b6b6"/>' + t(529, 494, "oltre EMT: NON LEGALE", { f: 10, b: true, c: C.no });
    /* sovrapposizioni: un termine toccato nell'elenco accende la sua parte del disegno */
    var MG = "#c2185b", X = [90, 270, 450, 630], Y = 200;
    function bx(x, y, w, hh) { return '<rect x="' + x + '" y="' + y + '" width="' + w + '" height="' + hh + '" rx="4" fill="' + MG + '" fill-opacity="0.10" stroke="' + MG + '" stroke-width="2.2" stroke-dasharray="6 3"/>'; }
    function an(x, y, r) { return '<circle cx="' + x + '" cy="' + y + '" r="' + r + '" fill="none" stroke="' + MG + '" stroke-width="3"/>'; }
    function et(x, y, testo) { var w = testo.length * 5.6 + 12; return '<rect x="' + (x - w / 2) + '" y="' + (y - 11) + '" width="' + w + '" height="15" rx="7" fill="' + MG + '"/>' + t(x, y, testo, { a: "middle", f: 9.5, b: true, c: "#fff" }); }
    function righe(k, quali) { return quali.map(function (i) { return bx(X[i] - 88, 298 + k * 14 - 10, 176, 13); }).join(''); }
    function nuvole(quali) { return quali.map(function (i) { var c = casi[i]; return an(X[i], Y + c.sh[1], c.sp * 1.25 + 8); }).join(''); }
    var OV = {
      "valore-misurato": nuvole([0, 1, 2, 3]) + et(360, 41, "ogni punto giallo è un valore misurato"),
      "valore-di-riferimento": X.map(function (x) { return an(x, Y, 9); }).join('') + bx(150, 2, 420, 15),
      "valore-vero": X.map(function (x) { return an(x, Y, 9); }).join('') + et(360, 41, "il valore vero non si conosce: ne fa le veci il punto blu"),
      "misurando": bx(150, 2, 420, 15) + et(360, 41, "misurando: l'energia attiva che si vuole misurare"),
      "energia-attiva": bx(150, 2, 420, 15) + et(360, 41, "la grandezza misurata è l'energia attiva, in kWh"),
      "campione-di-misura": bx(150, 2, 420, 15) + X.map(function (x) { return an(x, Y, 9); }).join('') + et(360, 41, "il campione di misura dà il valore di riferimento"),
      "strumento-di-misura": bx(40, 448, 640, 34) + et(360, 438, "lo strumento di misura: qui il contatore sotto prova"),
      "errore-di-misura": freccia(608, Y, 608, Y - 44, MG) + an(626, Y - 48, 7) + et(630, 41, "errore di un valore misurato"),
      "errore-sistematico-di-misura": freccia(X[2] - 14, Y, X[2] - 14, Y - 28, MG) + freccia(X[3] - 14, Y, X[3] - 14, Y - 28, MG) + bx(376, 42, 328, 14) + righe(1, [2, 3]),
      "errore-sistematico-stimato": righe(1, [0, 1, 2, 3]) + et(360, 41, "stima: media dei valori misurati − valore di riferimento"),
      "errore-casuale-di-misura": nuvole([1, 3]) + bx(186, 66, 168, 13) + bx(546, 66, 168, 13),
      "experimental-standard-deviation": righe(2, [0, 1, 2, 3]) + et(360, 41, "s: quanto i punti gialli sono sparpagliati"),
      "ripetibilita-di-misura": righe(2, [0, 1, 2, 3]) + bx(40, 448, 640, 34) + et(360, 41, "stesso strumento, stesso operatore, stesso luogo, poco tempo"),
      "precisione-di-misura": X.map(function (x) { return bx(x - 88, 79, 176, 12); }).join('') + nuvole([0, 1, 2, 3]),
      "giustezza-di-misura": bx(16, 42, 328, 14) + bx(376, 42, 328, 14) + X.map(function (x) { return bx(x - 88, 363, 176, 14); }).join(''),
      "accuratezza-di-misura": X.map(function (x) { return bx(x - 88, 365, 176, 15); }).join(''),
      "incertezza-di-misura": X.map(function (x) { return bx(x - 88, 91, 176, 12); }).join('') + et(360, 41, "il cerchio blu NON è l'incertezza"),
      "valutazione-di-tipo-a-dell-incertezza": righe(2, [0, 1, 2, 3]) + X.map(function (x) { return bx(x - 88, 91, 176, 12); }).join(''),
      "errore-massimo-tollerato": X.map(function (x) { return an(x, Y, 46); }).join('') + bx(150, 16, 420, 12) + righe(3, [0, 1, 2, 3]),
      "taratura": freccia(X[2] + 14, Y, X[2] + 14, Y - 28, "#1f4fd1") + freccia(X[3] + 14, Y, X[3] + 14, Y - 28, "#1f4fd1") + et(540, 41, "taratura: confronto con il campione, nulla si tocca"),
      "regolazione-di-un-sistema-di-misura": freccia(X[2] + 22, Y - 28, X[2] + 22, Y - 2, MG) + freccia(X[3] + 22, Y - 28, X[3] + 22, Y - 2, MG) + et(540, 41, "regolazione: si interviene sullo strumento di misura")
    };
    Object.keys(OV).forEach(function (k) { h += '<g class="ov ov-' + k + '">' + OV[k] + '</g>'; });
    return '<svg ' + NS + ' viewBox="0 0 720 500" role="img" aria-label="Schema a bersaglio: giustezza, precisione, accuratezza, taratura e regolazione" class="disegno-svg largo">' + h + '</svg>';
  }
  var TB = [["valore-misurato", "valore misurato"], ["valore-di-riferimento", "valore di riferimento"], ["valore-vero", "valore vero"], ["misurando", "misurando"],
    ["energia-attiva", "energia attiva", "active-energy"], ["campione-di-misura", "campione di misura"], ["strumento-di-misura", "strumento di misura"],
    ["errore-di-misura", "errore di misura"], ["errore-sistematico-di-misura", "errore sistematico"], ["errore-sistematico-stimato", "errore sistematico stimato"],
    ["errore-casuale-di-misura", "errore casuale"], ["experimental-standard-deviation", "deviazione standard sperimentale"], ["ripetibilita-di-misura", "ripetibilità di misura"],
    ["precisione-di-misura", "precisione"], ["giustezza-di-misura", "giustezza (measurement trueness)"], ["accuratezza-di-misura", "accuratezza"],
    ["incertezza-di-misura", "incertezza di misura"], ["valutazione-di-tipo-a-dell-incertezza", "valutazione di tipo A dell'incertezza"],
    ["errore-massimo-tollerato", "errore massimo tollerato"], ["taratura", "taratura"], ["regolazione-di-un-sistema-di-misura", "regolazione"]];
  function elencoTermini() {
    var h = '<div class="tb-lista"><div class="tb-tit">Tocca un termine: si accende la sua parte del disegno (tocca di nuovo per spegnere). Il collegamento → apre la sua scheda.</div>';
    TB.forEach(function (x) {
      h += '<span class="tb-v"><button type="button" class="tb" onclick="window.__evB(this,\'' + x[0] + '\')">' + x[1] + '</button><a class="tb-a" href="#termine/' + (x[2] || x[0]) + '" title="apri la scheda">→</a></span>';
    });
    return h + '</div>';
  }
  window.__evB = function (b, k) {
    var c = b.closest('.bersaglio'); if (!c) return;
    var on = c.getAttribute('data-ev') === k;
    c.setAttribute('data-ev', on ? '' : k);
    Array.prototype.forEach.call(c.querySelectorAll('.tb'), function (x) { x.classList.toggle('on', !on && x === b); });
  };
  var MID_FRASE = '<div class="spiega-b"><b>Caso C, zona arancione: NON LEGALE.</b> Tutti gli errori stanno entro l\'errore massimo tollerato, ma sono sempre dalla stessa parte. Requisito della direttiva, parola per parola:</div><blockquote class="cit">«Il contatore non deve sfruttare gli errori massimi tollerati o favorire sistematicamente una parte.»</blockquote>' +
    '<div class="nota">Direttiva 2014/32/UE (MID), allegato V (MI-003, contatori di energia elettrica attiva), punto 3 «Errori massimi tollerati», testo italiano della Gazzetta ufficiale dell\'Unione europea L 96 del 29.3.2014: <a href="https://eur-lex.europa.eu/eli/dir/2014/32/oj" target="_blank" rel="noopener">EUR-Lex</a> · <a href="https://github.com/ingegnererecca-web/vocabolario-metrologia-legale/releases/download/archivio-20261216-2358/ue-2014-32.html" target="_blank" rel="noopener">copia archiviata</a>. La stessa frase compare nell\'allegato sui contatori del gas (MI-002). Per i contatori dell\'acqua (MI-001) il testo è «Il contatore non deve sfruttare l’errore massimo tollerato o favorire sistematicamente una delle parti.»; per i contatori di energia termica (MI-004) è «Il contatore di energia termica completo non deve sfruttare gli errori massimi tollerati o favorire sistematicamente una parte.»</div>';
  var BERS = {
    "accuratezza-di-misura": "L'accuratezza è la vicinanza tra un valore misurato e il valore vero del misurando. Il valore vero non si può conoscere: nello schema ne fa le veci il valore di riferimento del campione di misura (punto blu). Servono insieme <b>errore casuale piccolo</b> (precisione alta) ed <b>errore sistematico piccolo</b> (giustezza alta). Solo il caso A ha accuratezza alta. Nel caso B la giustezza è alta, ma i singoli valori misurati sono lontani dal centro: l'accuratezza è bassa.",
    "precisione-di-misura": "La precisione riguarda solo quanto i valori misurati (punti gialli) sono vicini <b>tra loro</b>, non quanto sono vicini al valore di riferimento. Dipende dalle condizioni in cui si ripete la misurazione: qui condizioni di ripetibilità (stesso strumento, stesso operatore, stesso luogo, poco tempo). Precisione alta in A e C, bassa in B e D. C ha precisione alta ma errore sistematico grande: la precisione da sola non basta.",
    "incertezza-di-misura": "L'incertezza di misura è un parametro non negativo che caratterizza la dispersione dei valori attribuiti al misurando. Non è un errore e non è un cerchio che contiene di sicuro il valore vero: si dichiara con un livello di fiducia. La dispersione dei punti gialli (deviazione standard sperimentale s) è solo uno dei suoi contributi (valutazione di tipo A della guida JCGM 100:2008): piccolo in A e C, grande in B e D. L'incertezza si valuta dopo aver corretto gli errori sistematici conosciuti, come chiede la stessa guida: per C e D l'errore sistematico va prima stimato con la taratura e corretto, e l'incertezza della taratura si aggiunge. Il cerchio blu NON è l'incertezza: è l'errore massimo tollerato.",
    "errore-di-misura": "Ogni punto giallo ha il suo errore di misura: valore misurato meno valore di riferimento, cioè lo spostamento in verticale dal punto blu, con il segno (sopra = positivo, sotto = negativo). Senza un valore di riferimento l'errore non si può conoscere.",
    "errore-sistematico-di-misura": "L'errore sistematico è la componente dell'errore di misura che, nelle misure ripetute, resta costante o varia in modo prevedibile: lo stima lo spostamento del punto rosso (media dei valori misurati) dal punto blu (valore di riferimento). In C e D vale circa +0,012 kWh: errori sempre positivi. Nel caso C tutti gli errori stanno dentro l'errore massimo tollerato, ma sono sempre dalla stessa parte (zona arancione): il contatore indica sempre un po' più energia di quella che è davvero passata, e chi paga in base all'indicazione paga sempre di più: l'errore è a favore di chi vende. Un contatore così è NON LEGALE, anche se ogni singolo errore è entro il limite: viola il requisito della direttiva MID riportato qui sotto. La regolazione lo riduce.",
    "errore-casuale-di-misura": "L'errore casuale è la componente dell'errore di misura che varia in modo imprevedibile nelle misure ripetute: è lo sparpagliamento dei punti gialli attorno al punto rosso, misurato dalla deviazione standard sperimentale s. Piccolo in A e C, grande in B e D. La regolazione non lo toglie: D diventa come B, non come A.",
    "taratura": "La taratura stabilisce la relazione tra le indicazioni dello strumento di misura e i valori dati dal campione di misura, ciascuno con la sua incertezza (freccia blu, fase 3), senza toccare lo strumento. Uno strumento come C si può tarare benissimo: dopo la taratura si conosce una stima del suo errore sistematico, circa +0,012 kWh, con la sua incertezza.",
    "regolazione-di-un-sistema-di-misura": "La regolazione è l'insieme di operazioni sullo strumento di misura perché dia le indicazioni prescritte (fase 4): la media dei valori misurati torna sul valore di riferimento. Riduce l'errore sistematico (C diventa come A) ma non l'errore casuale (D diventa come B). Nello schema originale questa operazione è chiamata \"calibrazione\".",
    "errore-massimo-tollerato": "Il cerchio blu è l'errore massimo tollerato (qui un esempio di ± 0,020 kWh, non il limite di legge di un contatore di energia elettrica attiva): dentro, zona verde, l'errore di misura è ammesso; fuori, zona rossa, no. In D un errore esce: NON LEGALE. C resta dentro, ma con errori sempre positivi, cioè sempre dalla stessa parte (zona arancione): stare entro l'errore massimo tollerato non basta, perché la direttiva MID chiede anche di non favorire sistematicamente una parte (testo qui sotto). Un contatore come C è NON LEGALE."
  };

  /* Regola di Maurizio (17/12): ogni parola tecnica dei disegni deve essere un termine con scheda nel vocabolario.
     Sostituzioni applicate a tutto il testo visibile delle illustrazioni (non agli attributi). */
  var TERMINI = [
    [/scarto tipo sperimentale/g, "deviazione standard sperimentale"], [/[Ss]carto tipo/g, function (m) { return (m[0] === "S" ? "D" : "d") + "eviazione standard sperimentale"; }],
    [/esattezza/g, "giustezza"], [/errori ammessi/g, "errori massimi tollerati"], [/errori di base/g, "errore intrinseco"], [/errore di base/g, "errore intrinseco"],
    [/precisione nota/g, "incertezza di misura nota"], [/valore corretto/g, "risultato corretto"],
    [/pesi campione/g, "campioni di misura"], [/peso campione/g, "campione di misura"], [/masse campione/g, "campioni di misura"],
    [/\bletture\b/g, "indicazioni"], [/\bLetture\b/g, "Indicazioni"], [/\blettura\b/g, "indicazione"], [/\bletto:/g, "indicazione:"], [/il numero letto/g, "l\u2019indicazione"], [/del numero letto/g, "dell\u2019indicazione"],
    [/\bmisure materializzate\b/g, "\u0001MM"], [/\bmisura materializzata\b/g, "\u0001mm"],
    [/\bmisure\b/g, "misurazioni"], [/\b(una|la|ogni|della|alla|nella|stessa|singola|Una|Nessuna|La|Ogni) misura\b/g, "$1 misurazione"],
    [/\u0001MM/g, "misure materializzate"], [/\u0001mm/g, "misura materializzata"],
    [/certificati di taratura/g, "risultati di taratura"], [/scostamento ammesso/g, "differenza ammessa"],
    [/\bverifica superata/g, "verificazione superata"], [/In verifica\b/g, "In verificazione"], [/in verifica\b/g, "in verificazione"], [/verifiche periodiche/g, "verificazioni periodiche"],
    [/^riferimento: /g, "valore di riferimento: "]
  ];
  function conTermini(html) {
    return html.replace(/>([^<]+)</g, function (m, testo) {
      var x = testo; TERMINI.forEach(function (r) { x = x.replace(r[0], r[1]); }); return ">" + x + "<";
    });
  }
  function segui(tab, id) { var d = tab[id], giri = 0; while (d && d.alias && giri++ < 4) d = tab[d.alias]; return d || null; }
  function prendi(id) {
    if (!D[id] && !FORMULE[id] && STRANIERI[id]) { var r = prendi(STRANIERI[id]); if (r) r.collegato = STRANIERI[id]; return r; }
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
      ".disegno-svg.largo{max-width:760px}.bersaglio{margin-bottom:14px;padding-bottom:10px;border-bottom:1px dashed #c9d3de}.spiega-b{margin:6px 0}.disegno blockquote.cit{margin:8px 0;padding:6px 10px;border-left:4px solid #1f4fd1;background:#f4f7fb;font-style:italic}" +
      ".bersaglio .ov{display:none}" + TB.map(function (x) { return '.bersaglio[data-ev="' + x[0] + '"] .ov-' + x[0] + '{display:inline}'; }).join('') +
      ".tb-lista{margin:8px 0;line-height:1.7}.tb-tit{font-size:.88em;color:#55657a;margin-bottom:2px}.tb-v{display:inline-block;margin:0 6px 4px 0;white-space:nowrap}" +
      ".tb{font:inherit;font-size:.85em;padding:2px 8px;border:1px solid #c2185b;border-radius:14px;background:#fff;color:#8a1040;cursor:pointer}.tb.on{background:#c2185b;color:#fff}" +
      ".tb-a{margin-left:3px;text-decoration:none;color:#1f4fd1;font-weight:bold}" +
      ".disegno td.mkc{padding:2px 0 2px 4px;width:20px}.disegno svg.mk{vertical-align:middle}" +
      "@media (prefers-reduced-motion: reduce){.disegno-svg *{animation:none!important}}";
    document.head.appendChild(s);
  }
  /* pallini davanti ai simboli: stesso colore e forma dell'elemento del disegno a cui il simbolo si riferisce */
  var MK = {
    giallo: '<circle cx="9" cy="8" r="4.5" fill="#f2d21b" stroke="#6b5a00"/>',
    blu: '<circle cx="9" cy="8" r="4.5" fill="#1f4fd1" stroke="#fff"/>',
    rosso: '<circle cx="9" cy="8" r="4.5" fill="#d9241b" stroke="#fff"/>',
    freccia: '<line x1="2" y1="12" x2="13" y2="5" stroke="#c0392b" stroke-width="1.8"/><path d="M16 3 L10 4 L13 8 Z" fill="#c0392b"/>',
    nuvola: '<circle cx="5" cy="6" r="3" fill="#f2d21b" stroke="#6b5a00" stroke-width=".7"/><circle cx="12" cy="5" r="3" fill="#f2d21b" stroke="#6b5a00" stroke-width=".7"/><circle cx="9" cy="12" r="3" fill="#f2d21b" stroke="#6b5a00" stroke-width=".7"/>',
    cerchio: '<circle cx="9" cy="8" r="6" fill="#d7ecd5" stroke="#1f4fd1" stroke-width="2"/>',
    display: '<rect x="1" y="2" width="16" height="12" rx="2" fill="#102030"/><text x="9" y="11.5" font-size="8" font-family="Arial" text-anchor="middle" fill="#3ee07a">8,8</text>',
    peso: '<path d="M3 14 L15 14 L12.5 5 L5.5 5 Z" fill="#8a96a3" stroke="#1f3a5f"/><rect x="7" y="2.5" width="4" height="2.5" fill="#8a96a3" stroke="#1f3a5f" stroke-width=".7"/>',
    curva: '<path d="M1 14 Q5 14 7 7 Q9 1 11 7 Q13 14 17 14" fill="none" stroke="#0b6bcb" stroke-width="1.8"/>',
    tratteggio: '<line x1="9" y1="1" x2="9" y2="15" stroke="#1f3a5f" stroke-width="1.6" stroke-dasharray="3 2"/>',
    frecciablu: '<line x1="3" y1="8" x2="15" y2="8" stroke="#0b6bcb" stroke-width="1.6"/><path d="M1 8 L5 5 L5 11 Z M17 8 L13 5 L13 11 Z" fill="#0b6bcb"/>',
    bandau: '<rect x="5" y="2" width="8" height="12" fill="#0b6bcb" fill-opacity=".3"/>',
    bandaU: '<rect x="1" y="2" width="16" height="12" fill="#1b8a4b" fill-opacity=".3"/><rect x="5" y="2" width="8" height="12" fill="#0b6bcb" fill-opacity=".2"/>',
    scatola: '<rect x="3" y="2" width="12" height="12" rx="1.5" fill="#e8c88a" stroke="#1f3a5f"/>',
    anellorosso: '<circle cx="9" cy="8" r="6" fill="none" stroke="#c0392b" stroke-width="2"/>',
    lineablu: '<path d="M1 11 L6 10 L11 11 L17 9" fill="none" stroke="#0b6bcb" stroke-width="2"/>',
    linearossa: '<path d="M1 12 L17 5" fill="none" stroke="#c0392b" stroke-width="2"/>',
    limiterosso: '<line x1="1" y1="8" x2="17" y2="8" stroke="#c0392b" stroke-width="1.8" stroke-dasharray="3 2"/>',
    termometro: '<rect x="7" y="1" width="4" height="10" rx="2" fill="#fff" stroke="#1f3a5f"/><rect x="8" y="5" width="2" height="6" fill="#c0392b"/><circle cx="9" cy="12.5" r="3" fill="#c0392b"/>',
    frecciaverde: '<line x1="1" y1="8" x2="13" y2="8" stroke="#1b8a4b" stroke-width="2"/><path d="M17 8 L12 4.5 L12 11.5 Z" fill="#1b8a4b"/>',
    orologio: '<circle cx="9" cy="8" r="6.5" fill="#fff" stroke="#1f3a5f"/><line x1="9" y1="8" x2="12" y2="5" stroke="#c0392b" stroke-width="1.5"/>',
    barre: '<rect x="1" y="3" width="9" height="5" fill="#0b6bcb" fill-opacity=".35"/><rect x="8" y="9" width="9" height="5" fill="#1b8a4b" fill-opacity=".35"/>',
    puntorosso: '<circle cx="9" cy="8" r="4" fill="#c0392b"/>',
    bicchiere: '<path d="M3 2 L15 2 L13 15 L5 15 Z" fill="#dbe9f7" stroke="#1f3a5f"/><circle cx="7" cy="9" r="1.6" fill="#e0a100"/><circle cx="11" cy="11" r="1.6" fill="#0b6bcb"/><circle cx="10" cy="6.5" r="1.6" fill="#0b6bcb"/>',
    assey: '<line x1="4" y1="15" x2="4" y2="3" stroke="#1f3a5f" stroke-width="1.6"/><path d="M4 0.5 L1 5 L7 5 Z" fill="#1f3a5f"/>',
    assex: '<line x1="1" y1="12" x2="14" y2="12" stroke="#1f3a5f" stroke-width="1.6"/><path d="M17.5 12 L13 9 L13 15 Z" fill="#1f3a5f"/>',
    puntoscuro: '<circle cx="9" cy="8" r="5" fill="#1f3a5f"/>',
    barraverde: '<rect x="1" y="4" width="16" height="8" fill="#9fd3b5" stroke="#1f3a5f" stroke-width=".8"/>',
    bandarossa: '<rect x="1" y="4" width="16" height="8" fill="#c0392b" fill-opacity=".3"/>',
    frecciagiu: '<line x1="9" y1="1" x2="9" y2="11" stroke="#0b6bcb" stroke-width="2"/><path d="M9 15.5 L5.5 10 L12.5 10 Z" fill="#0b6bcb"/>',
    tacche: '<line x1="5" y1="2" x2="5" y2="14" stroke="#c0392b" stroke-width="2"/><line x1="13" y1="2" x2="13" y2="14" stroke="#c0392b" stroke-width="2"/>',
    ondablu: '<path d="M1 12 H5 V5 H12 V12 H17" fill="none" stroke="#0b6bcb" stroke-width="1.8"/>',
    ondaverde: '<path d="M1 12 H5 V5 H12 V12 H17" fill="none" stroke="#1b8a4b" stroke-width="1.8"/>',
    gradinoblu: '<path d="M1 13 H6 V8 H11 V3 H17" fill="none" stroke="#0b6bcb" stroke-width="1.8"/>',
    frecciarossa: '<line x1="2" y1="8" x2="14" y2="8" stroke="#c0392b" stroke-width="1.8"/><path d="M17.5 8 L13 5 L13 11 Z" fill="#c0392b"/>',
    tickrosso: '<line x1="9" y1="1" x2="9" y2="15" stroke="#c0392b" stroke-width="1.6" stroke-dasharray="3 2"/>',
    frecciagiuverde: '<line x1="9" y1="1" x2="9" y2="11" stroke="#1b8a4b" stroke-width="2"/><path d="M9 15.5 L5.5 10 L12.5 10 Z" fill="#1b8a4b"/>',
    tacchescure: '<line x1="1" y1="12" x2="17" y2="12" stroke="#1f3a5f" stroke-width="1.5"/><line x1="5" y1="6" x2="5" y2="12" stroke="#1f3a5f" stroke-width="1.5"/><line x1="13" y1="6" x2="13" y2="12" stroke="#1f3a5f" stroke-width="1.5"/>',
    blocco: '<rect x="1.5" y="3" width="15" height="10" rx="2.5" fill="#fff" stroke="#1f3a5f" stroke-width="1.3"/>',
    verde: '<circle cx="9" cy="8" r="5" fill="#1b8a4b"/>',
    fascia: '<rect x="1" y="3" width="16" height="10" fill="#1b8a4b" fill-opacity=".18"/><line x1="1" y1="3" x2="17" y2="3" stroke="#1b8a4b" stroke-width="1.6"/><line x1="1" y1="13" x2="17" y2="13" stroke="#1b8a4b" stroke-width="1.6"/>',
    erroreblu: '<rect x="1" y="3" width="16" height="10" rx="2" fill="#fff" stroke="#0b6bcb"/><text x="9" y="11.5" font-size="8.5" font-weight="bold" font-family="Arial" text-anchor="middle" fill="#0b6bcb">E</text>',
    errore: '<rect x="1" y="3" width="16" height="10" rx="2" fill="#fff" stroke="#c0392b"/><text x="9" y="11.5" font-size="8.5" font-weight="bold" font-family="Arial" text-anchor="middle" fill="#c0392b">E</text>'
  };
  var MKO = {
    "incertezza tipo della media": "",
    "incertezza estesa": "", "incertezza tipo composta": "bandau",
    "valore del campione": "peso", "quantità nominale": "scatola", "grandezza misurata (misurando)": "peso"
  };
  var MKO_ID = {
    "guasto": { "guasto": "anellorosso", "errore dello strumento": "lineablu", "errore intrinseco": "lineablu" },
    "guasto-significativo": { "limite di guasto fissato dalla norma": "limiterosso" }, "limite-di-guasto": { "limite di guasto fissato dalla norma": "limiterosso" },
    "deriva-strumentale": { "deriva": "linearossa", "variazione dell'indicazione con lo stesso misurando": "assey", "intervallo di tempo": "assex" },
    "curva-di-taratura": { "funzione inversa: dalla lettura al valore": "lineablu", "valore della grandezza (dal campione)": "assex", "indicazione dello strumento": "assey" },
    "diagramma-di-taratura": { "incertezza": "bandau", "indicazione": "assey" },
    "divisione-di-verifica": { "divisione di verifica": "display" }, "numero-di-divisioni-di-verifica": { "divisione di verifica": "display" },
    "classe-di-accuratezza": { "errore dello strumento": "verde", "errore massimo tollerato previsto per quella classe": "fascia" },
    "compatibilita-metrologica": { "loro incertezze tipo (risultati indipendenti)": "barre" },
    "grandezza-d-influenza": { "temperatura": "termometro" }, "fattore-d-influenza": { "temperatura": "termometro" },
    "equazione-tra-grandezze": { "velocità": "tag:v:#1f3a5f", "lunghezza percorsa": "frecciaverde", "tempo": "orologio" },
    "alcol": { "volume di alcol puro e volume totale della miscela": "bicchiere", "massa di alcol puro e massa totale": "bicchiere" }, "percento-del-volume-vol": { "volume di alcol puro e volume totale della miscela": "bicchiere", "massa di alcol puro e massa totale": "bicchiere" }, "percento-della-massa-mass": { "volume di alcol puro e volume totale della miscela": "bicchiere", "massa di alcol puro e massa totale": "bicchiere" }, "quantita-di-alcol": { "volume di alcol puro e volume totale della miscela": "bicchiere", "massa di alcol puro e massa totale": "bicchiere" }, "tenore-alcolico": { "volume di alcol puro e volume totale della miscela": "bicchiere", "massa di alcol puro e massa totale": "bicchiere" },
    "rischio": { "livello di rischio": "puntoscuro", "probabilità che il danno si verifichi": "assey", "gravità del danno": "assex" },
    "intervallo-di-misura": { "valore più piccolo misurabile entro gli errori ammessi": "barraverde", "valore più grande misurabile entro gli errori ammessi": "barraverde" },
    "intervallo-di-indicazione": { "indicazione minima e massima possibili": "barraverde" }, "intervallo-nominale-di-indicazione": { "indicazione minima e massima possibili": "barraverde" },
    "errore-di-durabilita": { "errore di durabilità": "lineablu", "errore intrinseco dopo il periodo di uso o di prova": "lineablu", "errore intrinseco iniziale": "lineablu" },
    "errore-di-durabilita-significativo": { "errore di durabilità": "lineablu", "valore limite fissato dalla norma": "fascia" },
    "banda-morta": { "intervallo in cui l'indicazione non si muove quando la grandezza cambia verso": "bandarossa" },
    "strumento-di-misura": { "grandezza misurata": "peso" },
    "strumento-per-pesare": { "massa": "peso", "forza peso sul piatto": "frecciagiu" },
    "strumenti-di-misurazione-per-i-controlli-della-velocita": { "velocità del veicolo": "display", "distanza nota tra i due punti di rilevamento": "frecciaverde", "tempo misurato per percorrerla": "tacche" },
    "strumenti-di-misurazione-per-la-sorveglianza-della-fase-rossa-ai-semafori": { "tempo trascorso dall'accensione del rosso al passaggio sulla linea": "puntorosso" },
    "trasduttore-di-misura": { "grandezza d'ingresso (per esempio la forza)": "ondablu", "grandezza d'uscita (per esempio una tensione elettrica)": "ondaverde" },
    "sensibilita-di-un-sistema-di-misura": { "sensibilità": "lineablu", "variazione dell'indicazione": "tag:Δy:#c0392b", "variazione della grandezza misurata": "tag:Δx:#c0392b" },
    "soglia-di-discriminazione": { "piccola variazione della grandezza misurata": "frecciarossa", "variazione dell'indicazione": "gradinoblu" },
    "selettivita-di-un-sistema-di-misura": { "grandezza che si vuole misurare": "frecciagiu" },
    "stabilita-di-uno-strumento-di-misura": { "indicazione allo stesso misurando nel tempo": "linearossa" },
    "tempo-di-risposta-al-gradino": { "tempo di risposta": "tickrosso", "indicazione finale stabile": "tratteggio", "scostamento ammesso": "fascia" },
    "risoluzione": { "risoluzione: il più piccolo passo leggibile": "tag:d:#0b6bcb" }, "risoluzione-di-un-dispositivo-visualizzatore": { "risoluzione: il più piccolo passo leggibile": "tag:d:#0b6bcb" },
    "campione-di-misura": { "incertezza del campione": "tag:Uc:#1f3a5f" },
    "misurazione": { "incertezza estesa": "tag:U:#1f3a5f", "grandezza misurata (misurando)": "peso" },
    "valore-di-una-grandezza": { "grandezza": "tag:m:#1f3a5f", "valore numerico": "frecciagiu", "unità di misura": "frecciagiuverde" },
    "unita-di-misura": { "unità di misura": "frecciagiuverde" }, "valore-numerico-di-una-grandezza": { "valore numerico": "frecciagiu", "unità scelta": "frecciagiuverde" },
    "sottomultiplo-di-un-unita": { "prefisso milli = 10<sup>−3</sup>": "tag:mm:#1f3a5f" },
    "multiplo-di-un-unita": { "prefisso chilo = 10<sup>3</sup>": "tag:km:#1f3a5f" },
    "catena-di-misura": { "risposta di ciascun elemento": "blocco", "sensibilità di ciascun elemento": "blocco" },
    "divisione-della-scala": { "valore della divisione": "tag:d:#0b6bcb", "valori di due tacche consecutive": "tacchescure" },
    "valore-vero": { "valore indicato dallo strumento": "giallo", "valore vero, mai conosciuto esattamente": "puntorosso" },
    "incertezza-tipo": { "scarto tipo sperimentale delle letture": "frecciablu", "singola lettura": "curva", "media": "tratteggio" },
    "incertezza-estesa": { "incertezza estesa": "bandaU", "fattore di copertura (di solito 2, circa 95 %)": "tag:k:#1f3a5f" }, "fattore-di-copertura": { "incertezza estesa": "bandaU", "fattore di copertura": "tag:k:#1f3a5f" },
    "intervallo-di-copertura": { "valore misurato": "tratteggio", "incertezza estesa": "bandau" }, "incertezza-di-misura": { "valore misurato": "tratteggio", "incertezza estesa": "bandau" },
    "risultato-di-misura": { "valore misurato attribuito": "tratteggio", "incertezza estesa": "bandau" },
    "probabilita-di-copertura": { "intervallo di copertura": "bandau" }, "incertezza-obiettivo": { "incertezza ottenuta": "bandau" }
  };
  function icona(k) {
    if (k && k.indexOf('tag:') === 0) { var q = k.split(':'); return '<svg ' + NS + ' viewBox="0 0 18 16" width="18" height="16" class="mk" aria-hidden="true"><rect x="0.5" y="2" width="17" height="12" rx="2" fill="#fff" stroke="' + q[2] + '"/><text x="9" y="11.5" font-size="8.5" font-weight="bold" font-family="Arial" text-anchor="middle" fill="' + q[2] + '">' + q[1] + '</text></svg>'; }
    return MK[k] ? '<svg ' + NS + ' viewBox="0 0 18 16" width="18" height="16" class="mk" aria-hidden="true">' + MK[k] + '</svg>' : ''; }
  /* sceglie il pallino dal significato del simbolo e solo se quell'elemento c'è davvero nel disegno */
  function pallino(sig, dis, conBersaglio) {
    if (/^numero/.test(sig)) return '';
    var m = sig.toLowerCase(), ins = dis.indexOf('fill="#102030"') >= 0, tgt = (conBersaglio && !ins) || dis.indexOf('r="44"') >= 0, pe = dis.indexOf('fill="#8a96a3"') >= 0;
    if (tgt) {
      if (/errore sistematico/.test(m)) return dis.indexOf('stroke="#c0392b" stroke-width="1.6"') >= 0 || conBersaglio ? 'freccia' : '';
      if (/errore massimo tollerato/.test(m)) return conBersaglio ? 'cerchio' : '';
      if (/deviazione standard|scarto tipo|dispersion/.test(m)) return 'nuvola';
      if (/media/.test(m)) return dis.indexOf('fill="#d9241b"') >= 0 || conBersaglio ? 'rosso' : '';
      if (/riferimento|campione/.test(m)) return 'blu';
      if (/singol|valore misurato|valori misurati|indicazion|lettur/.test(m)) return 'giallo';
      return '';
    }
    if (ins) {
      if (/^errore(?! massimo)/.test(m) && dis.indexOf('fill="' + C.no + '"') >= 0) return 'errore';
      if (/riferimento|campione/.test(m)) return pe ? 'peso' : '';
      if (/indicazion|valore misurato|singol|lettur|effettiva/.test(m)) return 'display';
    }
    return '';
  }
  /* ===== Esempio adatto allo strumento scelto =====
   * I disegni generali usano una bilancia. Se nel filtro è scelto un contatore (o un distributore di carburante),
   * la bilancia diventa quello strumento e il peso diventa il campione di misura collegato in serie:
   * nella taratura e nella verificazione di un contatore la stessa energia (o lo stesso volume) passa
   * prima nel campione di misura e poi nel contatore, e si confrontano le due indicazioni. */
  var PROFILI = {
    "Contatori di energia elettrica": { nome: "contatore", nomeLungo: "contatore di energia elettrica attiva", u: "kWh", us: "Wh", nomeUs: "wattora",
      stessa: "la stessa energia", flusso: "passa l'energia", vuoto: "nessuna energia in transito", grandezza: "l'energia attiva E",
      questo: "in QUESTO punto, nel periodo scelto", sim: "E", collega: "nello stesso circuito (in serie)", led: true,
      sente: ["il contatore sente tensione u e corrente i", "e ne somma il prodotto nel tempo"], legge: "E = ∫ u · i dt",
      sensore: ["sensore di corrente: la corrente i del filo", "crea un segnale proporzionale"], sensoreSpiega: "Il sensore è l'elemento che entra in contatto con la grandezza da misurare: nel contatore di energia elettrica sono i sensori di corrente e di tensione, che trasformano corrente e tensione in segnali misurabili.",
      catena: ["SI: definizione di ampere, volt, secondo", "campione nazionale (INRiM)", "laboratorio accreditato", "campione di misura del verificatore", "contatore dell'utente"] },
    "Contatori di calore": { nome: "contatore", nomeLungo: "contatore di energia termica", u: "kWh", us: "Wh", nomeUs: "wattora",
      stessa: "la stessa energia termica", flusso: "passa il liquido caldo", vuoto: "nessun flusso di liquido", grandezza: "l'energia termica Q",
      questo: "in QUESTO punto, nel periodo scelto", sim: "Q", collega: "sulla stessa tubazione (in serie)",
      sente: ["il contatore misura il volume di liquido", "e la differenza di temperatura"], legge: "Q = ∫ k · Δθ dV",
      sensore: ["sensori: due sonde di temperatura", "e un sensore di flusso"], sensoreSpiega: "Il sensore è l'elemento che entra in contatto con la grandezza da misurare: nel contatore di calore sono le due sonde di temperatura (mandata e ritorno) e il sensore di flusso.",
      catena: ["SI: definizione di kelvin, metro, secondo", "campione nazionale (INRiM)", "laboratorio accreditato", "campione di misura del verificatore", "contatore dell'utente"] },
    "Contatori del gas e sistemi per gas combustibile": { nome: "contatore", nomeLungo: "contatore del gas", u: "m³", us: "dm³", nomeUs: "decimetri cubi",
      stessa: "lo stesso volume", flusso: "passa il gas", vuoto: "nessun flusso di gas", grandezza: "il volume di gas V",
      questo: "in QUESTO punto, nel periodo scelto", sim: "V", collega: "sulla stessa tubazione (in serie)",
      sente: ["il gas riempie e svuota camere", "di volume noto: il contatore le conta"], legge: "V = n · V₀",
      sensore: ["sensore: le camere di misura", "(o il sensore di flusso) a contatto col gas"], sensoreSpiega: "Il sensore è l'elemento che entra in contatto con la grandezza da misurare: nel contatore del gas sono le camere di misura (o il sensore di flusso) attraversate dal gas.",
      catena: ["SI: definizione del metro", "campione nazionale (INRiM)", "laboratorio accreditato", "campione di misura del verificatore", "contatore dell'utente"] },
    "Contatori dell'acqua": { nome: "contatore", nomeLungo: "contatore dell'acqua", u: "m³", us: "dm³", nomeUs: "decimetri cubi",
      stessa: "lo stesso volume", flusso: "passa l'acqua", vuoto: "nessun flusso d'acqua", grandezza: "il volume d'acqua V",
      questo: "in QUESTO punto, nel periodo scelto", sim: "V", collega: "sulla stessa tubazione (in serie)",
      sente: ["l'acqua fa girare una turbina", "(o attraversa un sensore di flusso)"], legge: "V = n · V₀",
      sensore: ["sensore: la turbina (o il sensore", "di flusso) a contatto con l'acqua"], sensoreSpiega: "Il sensore è l'elemento che entra in contatto con la grandezza da misurare: nel contatore dell'acqua è la turbina (o il sensore di flusso) attraversata dall'acqua.",
      catena: ["SI: definizione del metro", "campione nazionale (INRiM)", "laboratorio accreditato", "campione di misura del verificatore", "contatore dell'utente"] },
    "Carburanti e liquidi: distributori, serbatoi, cisterne": { nome: "distributore", nomeLungo: "distributore di carburante", u: "L", us: "mL", nomeUs: "millilitri",
      stessa: "lo stesso volume", flusso: "passa il carburante", vuoto: "nessun flusso di carburante", grandezza: "il volume di carburante V",
      questo: "erogato QUI, in questo rifornimento", sim: "V", collega: "nello stesso recipiente tarato",
      sente: ["il carburante muove i pistoni", "del misuratore: il distributore li conta"], legge: "V = n · V₀",
      sensore: ["sensore: il misuratore a pistoni", "attraversato dal carburante"], sensoreSpiega: "Il sensore è l'elemento che entra in contatto con la grandezza da misurare: nel distributore è il misuratore attraversato dal carburante.",
      catena: ["SI: definizione del metro", "campione nazionale (INRiM)", "laboratorio accreditato", "recipiente tarato del verificatore", "distributore della stazione"] }
  };
  var SOLO_PESATA = { "sistema-internazionale-di-unita": 1, "misura-materializzata": 1, "strumento-per-pesare": 1, "divisione-di-verifica": 1, "numero-di-divisioni-di-verifica": 1, "preimballaggio": 1 };
  var BILANCIA_OK = { "Bilance e strumenti per pesare": 1, "Pesi e masse campione": 1, "Preimballaggi e prodotti confezionati": 1, "Fonti generali (tutti gli strumenti)": 1 };
  function strumentoProfilo(P, x, y) {
    var h = '<rect x="' + (x - 64) + '" y="' + (y - 4) + '" width="128" height="68" rx="8" fill="#e8edf2" stroke="' + C.linea + '"/>' +
      t(x - 56, y + 12, P.nome, { f: 9, b: true }) + t(x + 56, y + 23, P.u, { a: "end", f: 9, b: true }) +
      '<rect x="' + (x - 46) + '" y="' + (y + 28) + '" width="92" height="24" rx="3" fill="#102030"/>' +
      '<rect x="' + (x - 34) + '" y="' + (y + 64) + '" width="10" height="7" fill="#9aa3ad" stroke="' + C.linea + '"/><rect x="' + (x + 24) + '" y="' + (y + 64) + '" width="10" height="7" fill="#9aa3ad" stroke="' + C.linea + '"/>';
    if (P.led) h += '<circle cx="' + (x + 52) + '" cy="' + (y + 8) + '" r="3.5" fill="#c0392b"><animate attributeName="opacity" values="1;0.15;1" dur="0.8s" repeatCount="indefinite"/></circle>';
    return h;
  }
  function campioneProfilo(P, x, y, l) {
    var ign = !/\d/.test(l), w = 96;
    return '<rect x="' + (x - w / 2) + '" y="' + (y - 42) + '" width="' + w + '" height="26" rx="5" fill="' + (ign ? "#fff" : "#6b7a8a") + '" stroke="' + C.linea + '"/>' +
      t(x, y - 25, ign ? "misurando" : "campione di misura", { a: "middle", f: 9.5, b: true, c: ign ? C.linea : "#fff" }) +
      '<line x1="' + x + '" y1="' + (y - 16) + '" x2="' + x + '" y2="' + (y - 4) + '" stroke="' + C.acc + '" stroke-width="3"/>' +
      '<circle cx="' + x + '" cy="' + (y - 16) + '" r="2.5" fill="' + C.acc + '"><animate attributeName="cy" values="' + (y - 16) + ';' + (y - 5) + '" dur="0.9s" repeatCount="indefinite"/></circle>';
  }
  function testiProfilo(P) {
    return [
      [/Si pesa un campione di misura di valore noto/g, "Campione di misura e " + P.nome + ": " + P.stessa],
      [/si appoggia l'oggetto → si confronta → si legge/g, P.flusso + " → si confronta → si legge"],
      [/con lo stesso peso/g, "con " + P.stessa], [/stesso peso, /g, P.stessa + ", "],
      [/piatto vuoto/g, P.vuoto], [/senza nulla sopra/g, "senza " + P.vuoto.replace(/^nessuna? /, "")], [/tasto di zero/g, "azzeramento"], [/Con il piatto vuoto la bilancia/g, "Con " + P.vuoto + " il " + P.nome],
      [/la bilancia, tarata con/g, "il " + P.nome + ", tarato con"], [/la bilancia può mostrare i grammi/g, "il " + P.nome + " può mostrare i " + P.nomeUs],
      [/stessa bilancia/g, "stesso " + P.nome], [/della bilancia/g, "del " + P.nome], [/alla bilancia/g, "al " + P.nome], [/sulla bilancia/g, "sul " + P.nome],
      [/[Ll]a bilancia/g, function (m) { return (m[0] === "L" ? "Il " : "il ") + P.nome; }], [/[Uu]na bilancia/g, function (m) { return (m[0] === "U" ? "Un " : "un ") + P.nome; }],
      [/bilancia/g, P.nome], [/pesate/g, "misurazioni"], [/pesata/g, "misurazione"], [/grammi/g, P.nomeUs],
      [/(\d) kg\b/g, "$1 " + P.u], [/(\d) g\b/g, "$1 " + P.us], [/\bkg\b/g, P.u], [/peso campione/g, "campione di misura"], [/la massa di un peso/g, P.grandezza]
    ];
  }
  function sostituisciTesti(html, lista) {
    return html.replace(/(>|aria-label=")([^<>"]*)/g, function (m, a, testo) {
      lista.forEach(function (r) { testo = testo.replace(r[0], r[1]); });
      return a + testo;
    });
  }
  /* disegni con testi propri dello strumento: si riscrivono interi */
  function svgProfilo(id, P) {
    if (id === "procedura-di-misura") return svg(["1. controllare le condizioni di riferimento", "2. collegare campione di misura e " + P.nome, "   " + P.collega, "3. far passare " + P.stessa + " in entrambi", "4. confrontare le indicazioni", "5. scrivere valore, incertezza, unità"].map(function (r, i) {
        return '<g opacity="0">' + t(34, 50 + i * 24, r, { f: 12 }) + '<animate attributeName="opacity" values="0;0;1;1" keyTimes="0;' + (i * 0.13).toFixed(2) + ';' + (i * 0.13 + 0.05).toFixed(2) + ';1" dur="7s" repeatCount="indefinite"/></g>';
      }).join('') + t(180, 28, "PROCEDURA SCRITTA (esempio: " + P.nome + ")", { a: "middle", f: 10, b: true }), "Procedura di misura");
    if (id === "sensore") return svg('<line x1="30" y1="110" x2="330" y2="110" stroke="' + C.acc + '" stroke-width="6"/>' +
        '<circle cx="180" cy="110" r="4" fill="#fff"><animate attributeName="cx" values="30;330" dur="2.5s" repeatCount="indefinite"/></circle>' +
        '<rect x="150" y="88" width="60" height="44" rx="8" fill="none" stroke="' + C.giallo + '" stroke-width="5"/>' + t(180, 150, "sensore", { a: "middle", f: 11, b: true, c: C.giallo }) +
        t(30, 40, P.sensore[0], { f: 11 }) + t(30, 56, P.sensore[1], { f: 11 }) + t(30, 104, P.flusso, { f: 10, c: C.acc }) +
        t(180, 178, "il sensore è la parte che \"sente\" la grandezza", { a: "middle", f: 11 }), "Sensore del " + P.nome);
    if (id === "riferibilita-metrologica") return svg(P.catena.map(function (r, i) {
        var y = 30 + i * 36;
        return '<rect x="40" y="' + (y - 16) + '" width="220" height="24" rx="5" fill="#fff" stroke="' + C.linea + '"><animate attributeName="stroke" values="' + C.linea + ';' + C.acc + ';' + C.linea + '" begin="' + i + 's" dur="5s" repeatCount="indefinite"/></rect>' +
          t(150, y, r, { a: "middle", f: 10.5 }) + (i < 4 ? freccia(150, y + 8, 150, y + 19, C.acc) : '');
      }).join('') + t(270, 60, "ogni anello è", { f: 10 }) + t(270, 74, "una taratura con", { f: 10 }) + t(270, 88, "la sua incertezza", { f: 10 }), "Catena di riferibilità");
    if (id === "valore-di-una-grandezza") return svg(t(180, 70, P.sim + " = 2,5 " + P.u, { a: "middle", f: 30, b: true }) +
        freccia(150, 84, 150, 108, C.acc) + freccia(205, 84, 205, 108, C.ok) + t(150, 124, "numero {" + P.sim + "}", { a: "middle", f: 11, c: C.acc }) + t(210, 124, "unità [" + P.sim + "]", { a: "middle", f: 11, c: C.ok }) +
        t(180, 160, "senza l'unità il numero non dice nulla", { a: "middle", f: 11 }), "Valore di una grandezza");
    if (id === "misurando") return svg(campioneProfilo(P, 90, 112, "?") + strumentoProfilo(P, 90, 112) + disp(90, 157, ["? " + P.u], 6) +
        t(170, 60, "misurando:", { f: 12, b: true, c: C.acc }) + t(170, 78, P.grandezza, { f: 12, b: true, c: C.acc }) + t(170, 96, P.questo, { f: 10 }) +
        t(170, 130, "non il " + P.nome + ", non il numero", { f: 10 }) + t(170, 145, "indicato: la grandezza", { f: 10 }) + t(170, 160, "che si vuole conoscere", { f: 10 }) +
        '<rect x="38" y="62" width="104" height="36" rx="8" fill="none" stroke="' + C.giallo + '" stroke-width="2" stroke-dasharray="6 4"><animate attributeName="opacity" values="1;0.3;1" dur="2.5s" repeatCount="indefinite"/></rect>', "Il misurando è la grandezza che si vuole misurare");
    if (id === "strumento-di-misura") return svg(campioneProfilo(P, 140, 112, "?") + strumentoProfilo(P, 140, 112) + disp(140, 157, ["0,000 " + P.u, "1,000 " + P.u, "2,000 " + P.u], 6) +
        t(225, 80, P.legge, { f: 13, b: true, c: C.acc }) + t(20, 24, P.sente[0], { f: 11 }) + t(20, 40, P.sente[1], { f: 11 }), "Strumento di misura: " + P.nome);
    return null;
  }
  var SPIEGA_PROFILO = {
    "sensore": function (P) { return P.sensoreSpiega; },
    "valore-di-una-grandezza": function (P) { return "Il valore di una grandezza è un numero moltiplicato per un'unità di misura: 2,5 " + P.u + " = 2500 " + P.us + " è lo stesso valore scritto con unità diverse."; },
    "strumento-di-misura": function (P) { return "Uno strumento trasforma la grandezza da misurare in un'indicazione leggibile: il " + P.nome + " trasforma " + P.grandezza + " nel numero del display."; }
  };
  function adattaAlloStrumento(html, s, str) {
    if (!str || BILANCIA_OK[str]) return html;
    var P = PROFILI[str], d = prendi(s.id), id = (d && d.collegato) || s.id;
    var idAlias = id, giri = 0; while (D[idAlias] && D[idAlias].alias && giri++ < 4) idAlias = D[idAlias].alias;
    var conBilancia = html.indexOf('class="sb"') >= 0 || html.indexOf('class="sp"') >= 0;
    if (idAlias === "strumento-per-pesare" && !SOLO_PESATA[s.id] && !/pesare/.test(s.id)) idAlias = "strumento-di-misura";
    var chiave = [s.id, d && d.collegato, idAlias].filter(function (k) { return k && (svgProfilo(k, P || PROFILI["Contatori di energia elettrica"]) || SPIEGA_PROFILO[k]); })[0] || idAlias;
    var nuovo = P && svgProfilo(chiave, P);
    if (!P) return conBilancia ? html.replace('<div class="disegno">', '<div class="disegno"><div class="nota"><b>Esempio con una bilancia</b>: il concetto vale allo stesso modo per lo strumento scelto (' + str + ').</div>') : html;
    if (!nuovo && (SOLO_PESATA[idAlias] || SOLO_PESATA[s.id] || /pesare/.test(s.id))) return html;
    var parole = /\bkg\b|bilancia|pesat|\d g\b|\bpeso\b/.test(html.replace(/<div class="bersaglio"[\s\S]*?<\/div><\/div>/, ''));
    if (!conBilancia && !nuovo && !parole) return html;
    if (nuovo) html = html.replace(/<svg [^>]*class="disegno-svg"[\s\S]*?<\/svg>(?![\s\S]*class="disegno-svg")/, nuovo);
    html = html.replace(/<animateTransform[^>]*\/>(<g class="sp")/g, '$1')
      .replace(/<g class="sp" data-xy="(\d+),(\d+)" data-l="([^"]*)">[\s\S]*?<\/g>/g, function (m, x, y, l) { return '<g>' + campioneProfilo(P, +x, +y, l) + '</g>'; })
      .replace(/<g class="sb" data-xy="(\d+),(\d+)">[\s\S]*?<\/g>/g, function (m, x, y) { return '<g>' + strumentoProfilo(P, +x, +y) + '</g>'; });
    if (SPIEGA_PROFILO[chiave] && d && d.spiega) html = html.split(conTermini(d.spiega)).join(SPIEGA_PROFILO[chiave](P));
    html = sostituisciTesti(html, testiProfilo(P).concat([[/misurando: la massa m/g, "misurando: " + P.grandezza], [/di QUESTO oggetto, a 20 °C/g, P.questo]]));
    return html.replace('<div class="disegno">', '<div class="disegno"><div class="nota">Esempio con: <b>' + P.nomeLungo + '</b> (strumento scelto nel filtro).</div>');
  }
  function disegnoGrezzo(s) {
    var d = s && prendi(s.id);
    if (!d) return "";
    stile();
    var fo = d.fo, h = '<section class="sez"><h3>Illustrazione: ' + (d.svg ? 'disegno animato e formula' : 'formula') + '</h3><div class="disegno">';
    var idB = BERS[s.id] ? s.id : (d.collegato && BERS[d.collegato] ? d.collegato : null);
    if (idB) h += '<div class="bersaglio" data-ev="">' + bersaglioRecca() + elencoTermini() + '<div class="spiega-b">' + BERS[idB] + '</div>' +
      MID_FRASE +
      '<div class="nota">Disegno animato da uno schema dell\'Ing. Maurizio Recca; valori di esempio, coerenti con il disegno. Analogia: la grandezza misurata ha una sola dimensione; nel bersaglio conta solo lo spostamento in verticale (+ in alto, − in basso), quello orizzontale serve solo a non sovrapporre i punti. Nomi e significati seguono le definizioni ufficiali riportate qui sotto (VIM 2.13–2.26, 2.39, 3.11, 4.26).</div></div>';
    h += (d.svg || '');
    if (fo && fo.f) {
      h += '<div class="formula">' + fo.f + '</div>';
      if (fo.simboli && fo.simboli.length) h += '<table class="simboli"><tbody>' + fo.simboli.map(function (r) { var ido = MKO_ID[s.id] || MKO_ID[d.collegato] || MKO_ID[Object.keys(MKO_ID).filter(function (q) { return FORMULE[q] === fo; })[0]] || {}, k = r.length > 2 ? r[2] : (r[1] in ido ? ido[r[1]] : (r[1] in MKO ? MKO[r[1]] : pallino(r[1], d.svg || '', !!idB))); return '<tr><td class="mkc">' + icona(k) + '</td><td class="simb">' + r[0] + '</td><td>' + r[1] + '</td></tr>'; }).join('') + '</tbody></table>';
      if (fo.fonte) h += '<div class="nota">Riferimento della formula: ' + fo.fonte + '.</div>';
    }
    if (d.collegato) h += '<div class="nota">Illustrazione del termine italiano con lo stesso significato: <a href="#termine/' + d.collegato + '">' + d.collegato.replace(/-/g, ' ') + '</a>.</div>';
    h += '<div>' + d.spiega + '</div>' +
      '<div class="nota">' + (d.svg ? 'Illustrazione della redazione, con valori di esempio' : 'Formula della redazione') + ': spiega il concetto, non sostituisce la definizione ufficiale riportata qui sotto.</div></div></section>';
    return h;
  }
  window.disegnoScheda = function (s, strumento) { var h = disegnoGrezzo(s); if (h) h = conTermini(h); if (h && strumento) h = adattaAlloStrumento(h, s, strumento); return h; };

  window.disegniDisponibili = function () { var k = {}; Object.keys(D).concat(Object.keys(FORMULE)).forEach(function (x) { k[x] = 1; }); return Object.keys(k); };
  /* con "meno movimento" si fermano anche le animazioni SVG native */
  if (window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches) {
    document.addEventListener("DOMContentLoaded", function () {
      new MutationObserver(function () { Array.prototype.forEach.call(document.querySelectorAll(".disegno-svg"), function (e) { if (e.pauseAnimations) e.pauseAnimations(); }); })
        .observe(document.body, { childList: true, subtree: true });
    });
  }
})();
