/*
 * Ricerca che capisce l'intenzione di chi cerca.
 * Tutto dentro la pagina: nessun servizio esterno, nessuna libreria.
 *
 * 1) Ricerca per significato: confronta le radici delle parole scritte con quelle del nome del termine,
 *    della spiegazione semplice, dello scopo, dell'importanza e delle definizioni (anche tradotte).
 * 2) Modi di dire comuni: "contatore della luce" porta a "contatore di energia elettrica"... (tabella MODI_DI_DIRE).
 * 3) Errori di battitura: "verificazone" porta a "verificazione".
 * 4) Regola di Maurizio (17/12/2026): se la ricerca è dubbia, la pagina PRIMA chiede "Cercava …?"
 *    e solo dopo la conferma avvia la ricerca. Se la richiesta è chiara, cerca subito.
 *    Chiara = tutte le parole scritte si trovano nel nome di almeno un termine.
 * 5) Sotto la scheda aperta: "Forse cercava anche…" con i termini di significato più vicino.
 *
 * Questo file non scrive nulla nel vocabolario: è solo un aiuto alla ricerca.
 */
(function () {
  "use strict";

  // ---- Modi di dire comuni → parole tecniche da cercare --------------------------------
  // Chiave: frase o parola di tutti i giorni (senza accenti, minuscole). Valore: [parole tecniche, spiegazione breve].
  var MODI_DI_DIRE = [
    [["contatore della luce", "contatore luce", "contatore enel", "contatore di casa", "misuratore della luce", "contatore elettrico"], "contatore elettrico energia attiva contatore di energia elettrica", "il contatore della luce misura l'energia elettrica"],
    [["luce", "corrente elettrica", "elettricita", "bolletta della luce", "kilowattora", "kwh"], "energia elettrica attiva contatore elettrico", "la luce di casa si paga come energia elettrica"],
    [["contatore del gas", "contatore gas", "bolletta del gas", "metano"], "misuratore di gas contatore gas", "il contatore del gas misura il volume di gas"],
    [["contatore dell acqua", "contatore acqua", "bolletta dell acqua", "acquedotto"], "contatore acqua misuratore di acqua", "il contatore dell'acqua misura il volume d'acqua"],
    [["bilancia", "pesa", "basculla", "stadera", "bilancia del negozio", "bilancia del mercato", "bilancia del salumiere", "bilancia del fruttivendolo", "bilancia pesapersone"], "strumento per pesare pesatura bilancia", "la bilancia è uno strumento per pesare"],
    [["pesare", "peso", "pesata"], "pesatura strumento per pesare massa", "pesare vuol dire misurare la massa"],
    [["controllo della bilancia", "controllo periodico", "revisione", "revisione periodica", "collaudo periodico", "controllo ogni anno", "scadenza del controllo", "bollino della bilancia", "controllo dello strumento", "controllo del contatore"], "verificazione periodica verificazione", "il controllo a scadenza fissa si chiama verificazione periodica"],
    [["prima verifica", "controllo iniziale", "collaudo", "strumento nuovo", "controllo di fabbrica"], "verificazione prima", "il primo controllo di uno strumento nuovo si chiama verificazione prima"],
    [["riparazione", "dopo la riparazione", "strumento riparato", "rottura dei sigilli", "sigillo rotto"], "verificazione successiva riparazione sigillo", "dopo una riparazione serve una nuova verificazione"],
    [["controllo", "controlli", "verifica", "verifiche", "ispezione"], "verificazione controllo metrologico legale vigilanza", "nel linguaggio tecnico il controllo di uno strumento si chiama verificazione"],
    [["piombino", "piombini", "bollino", "bollini", "sigillo", "sigilli", "piombatura"], "sigillo sigillatura marchio di verificazione", "il piombino è un sigillo che impedisce di manomettere lo strumento"],
    [["omologazione", "omologato", "modello approvato", "certificato del modello"], "approvazione del tipo esame ue del tipo certificato di esame del tipo", "l'omologazione di un modello si chiama approvazione del tipo"],
    [["marchio ce", "bollino ce", "simbolo ce"], "marcatura ce", "il simbolo CE si chiama marcatura CE"],
    [["bollino verde", "lettera m", "marchio m", "m verde", "bollino metrologico"], "marcatura metrologica supplementare marcatura m", "la M su sfondo verde si chiama marcatura metrologica supplementare"],
    [["confezione", "confezioni", "pacco", "pacchi", "prodotto confezionato", "prodotti confezionati", "peso netto", "peso scritto sulla confezione", "e stimata", "segno e"], "preimballaggio preconfezionato quantita nominale", "un prodotto già confezionato si chiama preimballaggio"],
    [["pompa di benzina", "pompa benzina", "colonnina", "distributore di benzina", "benzinaio", "rifornimento", "distributore di carburante", "pompa del gasolio"], "distributore di carburante rifornimento carburante liquido", "la pompa di benzina è un distributore di carburante"],
    [["taxi", "tassametro del taxi", "corsa in taxi"], "tassametro", "lo strumento che calcola il prezzo del taxi è il tassametro"],
    [["autovelox", "velox", "tutor", "multa per velocita", "controllo della velocita"], "strumenti di misurazione per i controlli della velocita velocita", "l'autovelox è uno strumento per il controllo della velocità"],
    [["etilometro", "palloncino", "alcol test", "alcoltest", "test alcolemico"], "analizzatore di alcool probatorio alcol", "l'etilometro è un analizzatore dell'alcol nel respiro"],
    [["tolleranza", "tolleranze", "errore consentito", "errore permesso", "margine di errore", "scarto ammesso", "sbaglio permesso"], "errore massimo ammissibile errore massimo tollerato emt", "l'errore che la legge permette si chiama errore massimo ammissibile"],
    [["sbaglio", "sbagli", "sbaglia", "sbagliano", "sbagliare", "sbagliato", "misura sbagliata", "quanto sbaglia", "differenza dalla misura vera"], "errore di misura errore", "lo sbaglio di una misura si chiama errore di misura"],
    [["precisione", "preciso", "esattezza", "esatto"], "accuratezza classe di accuratezza precisione", "nel linguaggio tecnico la precisione si chiama accuratezza"],
    [["dubbio della misura", "quanto mi posso fidare", "margine di incertezza", "piu o meno"], "incertezza di misura incertezza", "il dubbio che resta su una misura si chiama incertezza di misura"],
    [["calibrazione", "calibrare", "tarare", "messa a punto"], "taratura calibrazione regolazione", "calibrare uno strumento si dice taratura"],
    [["aggiustare", "regolare lo strumento", "mettere a posto"], "regolazione aggiustamento", "rimettere a posto uno strumento si chiama regolazione"],
    [["tara", "togliere il peso del contenitore", "peso della vaschetta", "peso del contenitore"], "dispositivo di tara tara", "il peso del contenitore si toglie con la tara"],
    [["azzerare", "mettere a zero", "zero della bilancia"], "dispositivo di azzeramento azzeramento zero", "rimettere a zero si chiama azzeramento"],
    [["costruttore", "produttore", "ditta che costruisce", "chi costruisce"], "fabbricante", "chi costruisce lo strumento si chiama fabbricante"],
    [["chi controlla", "ispettore", "ispettori", "camera di commercio", "ufficio metrico", "polizia metrica", "guardia di finanza"], "vigilanza del mercato autorita di vigilanza del mercato sorveglianza metrologica ispettore", "chi controlla gli strumenti fa vigilanza del mercato"],
    [["negoziante", "commerciante", "chi usa lo strumento", "proprietario dello strumento"], "titolare dello strumento utente", "chi usa lo strumento per lavoro ne è il titolare"],
    [["laboratorio", "chi fa i controlli", "ditta che controlla", "organismo che controlla"], "organismo organismo notificato laboratorio", "chi esegue i controlli è un organismo"],
    [["unita di misura", "chilogrammo", "metro", "litro", "secondo"], "unita di misura sistema internazionale campione", "le unità di misura sono stabilite per legge"],
    [["pesi campione", "pesi di prova", "pesi di controllo", "masse campione"], "campione peso massa campione", "i pesi usati per controllare le bilance sono campioni"],
    [["catena dei controlli", "risalire al campione", "riferimento nazionale"], "riferibilita metrologica catena di riferibilita", "risalire fino al campione nazionale si chiama riferibilità"],
    [["programma", "software dello strumento", "programma dello strumento"], "software identificazione del software software legalmente rilevante", "il programma interno dello strumento è il software"],
    [["scontrino", "stampa del peso", "stampante"], "dispositivo di stampa", "lo scontrino lo fa il dispositivo di stampa"],
    [["display", "schermo", "quello che si legge", "numero mostrato"], "indicazione dispositivo indicatore", "il numero che si legge sullo strumento si chiama indicazione"],
    [["portata", "peso massimo", "quanto pesa al massimo"], "portata massima capacita massima max", "il peso massimo che uno strumento può misurare si chiama portata massima"],
    [["peso minimo", "quanto pesa al minimo"], "portata minima min", "il peso più piccolo misurabile con fiducia si chiama portata minima"],
    [["divisione", "scatto", "salto del numero", "risoluzione"], "divisione di verifica divisione della scala intervallo di scala", "il salto tra due numeri del display si chiama divisione"],
    [["rete elettrica", "tensione di rete", "disturbi elettrici"], "disturbo grandezza d influenza", "le cose esterne che disturbano la misura sono grandezze d'influenza"],
    [["temperatura", "caldo", "freddo", "umidita"], "grandezza d influenza condizioni nominali di funzionamento", "caldo, freddo e umidità sono grandezze d'influenza"],
    [["mettere in vendita", "vendere lo strumento", "mettere in commercio"], "immissione sul mercato messa a disposizione sul mercato", "mettere in vendita uno strumento si dice immissione sul mercato"],
    [["dichiarazione del costruttore", "certificato del costruttore"], "dichiarazione ue di conformita dichiarazione di conformita", "la dichiarazione del costruttore è la dichiarazione di conformità"],
    [["multa", "sanzione", "sanzioni"], "sanzione vigilanza del mercato", "le sanzioni nascono dalla vigilanza sul mercato"]
  ];

  var STOP = {};
  ("il lo la i gli le un uno una di a da in con su per tra fra e o ed od del dello della dei degli delle al allo alla ai agli alle dal dallo dalla dai dagli dalle nel nello nella nei negli nelle sul sullo sulla sui sugli sulle col coi che chi cui non piu come cosa quale quali quando dove perche se si mi ti ci vi ne sono e era essere ha hanno ho avere suo sua suoi sue mio mia questo questa questi queste quello quella quelli quelle ogni tutto tutti tutte anche molto poco cerco cercare cercavo vorrei voglio sapere significa significato vuol dire termine parola " +
   "the of and or to in on for by with a an is are be as at from that this which any its it into not other per").split(" ").forEach(function (w) { if (w) STOP[w] = 1; });

  function piano(s) { return String(s || "").normalize("NFD").replace(/[\u0300-\u036f]/g, "").toLowerCase(); }
  function parole(s) { return piano(s).replace(/[^a-z0-9]+/g, " ").trim().split(" ").filter(function (w) { return w && !STOP[w]; }); }

  // Radice italiana semplice (toglie le desinenze più comuni). "verificazione", "verifica", "verificare" → "verific".
  var SUFFISSI = ["azioni", "azione", "amenti", "amento", "imenti", "imento", "atrici", "atrice", "atori", "atore", "ature", "atura", "mente", "abile", "abili", "ibile", "ibili", "zioni", "zione", "ivita", "ivo", "iva", "ivi", "ive", "are", "ere", "ire", "ato", "ata", "ati", "ate", "uto", "uta", "uti", "ute", "ita", "ing", "ion", "ed", "es", "i", "e", "a", "o", "s"];
  // Forma comune di singolare e plurale: "dato"/"dati" → "dat", "misura"/"misure" → "misur", "bilancia"/"bilance" → "bilanc"
  function forma(w) {
    w = piano(w);
    if (w.length < 4 || !/^[a-z]+$/.test(w)) return w;
    w = w.replace(/[aeiou]$/, "");
    if (/[cg]h$/.test(w)) w = w.slice(0, -1);
    else if (/[cg]i$/.test(w)) w = w.slice(0, -1);
    return w;
  }
  function forme(testo) { return " " + piano(testo).replace(/[^a-z0-9]+/g, " ").trim().split(" ").map(forma).join(" ") + " "; }
  // Tutti i nomi di una scheda: termine, traduzione, altre lingue, sigle e varianti (alias) registrate nella scheda
  function nomiDellaScheda(s, nomeTermine) {
    var nomi = [nomeTermine ? nomeTermine(s) : (s.termine || (s.termine_tradotto || {}).testo || s.id)];
    if (s.termine_tradotto && s.termine_tradotto.testo) nomi.push(s.termine_tradotto.testo);
    Object.keys(s.termini_altre_lingue || {}).forEach(function (l) { nomi.push(s.termini_altre_lingue[l]); });
    var al = s.alias_altre_lingue || {};
    Object.keys(al).forEach(function (l) { (Array.isArray(al[l]) ? al[l] : [al[l]]).forEach(function (x) { if (x) nomi.push(x); }); });
    (s.alias || []).forEach(function (x) { nomi.push(x); });
    (s.sigle || []).forEach(function (x) { nomi.push(x); });
    return nomi;
  }
  function radice(w) {
    if (w.length <= 4) return w.length === 4 ? forma(w) : w;
    for (var i = 0; i < SUFFISSI.length; i++) {
      var x = SUFFISSI[i];
      if (w.length - x.length >= 4 && w.slice(-x.length) === x) return w.slice(0, -x.length);
    }
    return w;
  }
  function radici(s) { return parole(s).map(radice); }

  // Distanza tra due parole (errori di battitura), fermandosi presto se supera il massimo.
  function distanza(a, b, max) {
    if (Math.abs(a.length - b.length) > max) return max + 1;
    var prec = [], i, j;
    for (j = 0; j <= b.length; j++) prec[j] = j;
    for (i = 1; i <= a.length; i++) {
      var cur = [i], minimo = i;
      for (j = 1; j <= b.length; j++) {
        cur[j] = Math.min(prec[j] + 1, cur[j - 1] + 1, prec[j - 1] + (a[i - 1] === b[j - 1] ? 0 : 1));
        if (cur[j] < minimo) minimo = cur[j];
      }
      if (minimo > max) return max + 1;
      prec = cur;
    }
    return prec[b.length];
  }

  function prepara(V, opz) {
    opz = opz || {};
    var nomeTermine = opz.nome || function (s) { return s.termine || (s.termine_tradotto || {}).testo || s.id; };
    var schede = V.schede || [];

    // Documenti: per ogni scheda le radici con un peso secondo il campo da cui vengono
    var docs = [], df = {}, vocab = {}, nomiPiani = [], nomiForme = [];
    schede.forEach(function (s, k) {
      var pesi = {};
      function aggiungi(testo, peso) {
        radici(testo).forEach(function (r) { if (r.length > 1) pesi[r] = Math.max(pesi[r] || 0, peso); });
      }
      var nomi = nomiDellaScheda(s, nomeTermine);
      nomiPiani[k] = piano(nomi.join(" | "));
      nomiForme[k] = forme(nomi.join(" | "));
      aggiungi(nomi.join(" "), 3);
      (s.ambiti || []).forEach(function (a) { aggiungi(a, 0.6); });
      aggiungi((s.significato_semplice || {}).testo, 1.6);
      aggiungi((s.scopo || {}).testo, 1.2);
      aggiungi((s.importanza || {}).testo, 1.0);
      (s.definizioni || []).forEach(function (d) {
        if (d.traduzione_italiana && d.traduzione_italiana.testo) aggiungi(d.traduzione_italiana.testo, 1.0);
        else if (d.lingua === "it" || !d.lingua) aggiungi(d.testo_verbatim, 1.0);
        else aggiungi(d.testo_verbatim, 0.5);
      });
      var qualita = 1 + (s.termine ? 0.25 : 0) + ((s.significato_semplice || {}).testo ? 0.25 : 0);
      if (nomeTermine(s).length > 70) qualita *= 0.6;
      docs.push({ s: s, pesi: pesi, qualita: qualita, n: Object.keys(pesi).length });
      Object.keys(pesi).forEach(function (r) { df[r] = (df[r] || 0) + 1; vocab[r] = 1; });
    });
    var N = docs.length || 1;
    var idf = function (r) { return Math.log(1 + N / (df[r] || 0.5)); };
    var listaVocab = Object.keys(vocab).filter(function (r) { return r.length >= 4 && /^[a-z]+$/.test(r); });
    var perId = {}; docs.forEach(function (d, k) { perId[d.s.id] = k; });

    // Modi di dire: quali entrano nella frase scritta
    function modiTrovati(q) {
      var p = " " + piano(q).replace(/[^a-z0-9]+/g, " ").trim() + " ";
      var trovati = [];
      MODI_DI_DIRE.forEach(function (m) {
        var hits = m[0].filter(function (f) { return p.indexOf(" " + f + " ") >= 0; })
          .sort(function (a, b) { return b.length - a.length; });
        if (hits.length) trovati.push({ frase: hits[0], tutte: hits, tecnico: m[1], perche: m[2] });
      });
      // tiene le frasi più lunghe: "contatore della luce" vince su "luce", "peso netto" vince su "peso"
      return trovati.filter(function (t) {
        return !trovati.some(function (u) { return u !== t && u.tutte.some(function (f) {
          return f.length > t.frase.length && (" " + f + " ").indexOf(" " + t.frase + " ") >= 0; }); });
      });
    }

    // Correzione degli errori di battitura su una radice sconosciuta
    var cacheCorr = {};
    function correggi(r) {
      if (vocab[r] || r.length < 5) return null;
      if (cacheCorr.hasOwnProperty(r)) return cacheCorr[r];
      var max = r.length >= 8 ? 2 : 1, meglio = null, dMeglio = max + 1, dfMeglio = 0;
      for (var i = 0; i < listaVocab.length; i++) {
        var v = listaVocab[i];
        var d = distanza(r, v, max);
        if (d < dMeglio || (d === dMeglio && d <= max && (df[v] || 0) > dfMeglio)) { meglio = v; dMeglio = d; dfMeglio = df[v] || 0; }
      }
      cacheCorr[r] = dMeglio <= max ? meglio : null;
      return cacheCorr[r];
    }

    // La richiesta è chiara se tutte le parole scritte stanno nel nome di almeno un termine trovato
    function chiara(q, trovatiEsatti) {
      var pp = parole(q);
      if (!pp.length) return true;
      if (pp.join("").length < 3) return true;           // una o due lettere: si sta ancora scrivendo
      return (trovatiEsatti || []).some(function (s) {
        var k = perId[s.id]; var nomi = k == null ? piano(nomeTermine(s)) : nomiPiani[k], nf = k == null ? forme(nomeTermine(s)) : nomiForme[k];
        // singolare e plurale contano uguale: "dato di misura" è chiaro se esiste "dati di misura"
        return pp.every(function (w) { return nomi.indexOf(w) >= 0 || nf.indexOf(" " + forma(w) + " ") >= 0; });
      });
    }

    // Termini con il significato più vicino alla frase scritta
    function proposte(q, filtro, quante, senzaModi) {
      quante = quante || 5;
      var richiesta = {}, spiegazioni = [], corretti = [];
      var modi = senzaModi ? [] : modiTrovati(q);
      var resto = " " + piano(q).replace(/[^a-z0-9]+/g, " ") + " ";
      modi.forEach(function (m) {
        radici(m.tecnico).forEach(function (r) { richiesta[r] = Math.max(richiesta[r] || 0, 1.4); });
        spiegazioni.push(m.perche);
        m.tutte.forEach(function (f) { resto = resto.replace(" " + f + " ", " "); });
      });
      radici(resto).forEach(function (r) {
        if (vocab[r]) { richiesta[r] = Math.max(richiesta[r] || 0, 1); return; }
        var c = correggi(r);
        if (c) { richiesta[c] = Math.max(richiesta[c] || 0, 0.9); corretti.push(c); }
      });
      var chiavi = Object.keys(richiesta);
      if (!chiavi.length) return { lista: [], spiegazioni: spiegazioni, corretti: corretti };
      var totale = chiavi.reduce(function (t, r) { return t + richiesta[r] * idf(r); }, 0);
      var lista = [];
      docs.forEach(function (d) {
        if (filtro && !filtro(d.s)) return;
        var punti = 0, presi = 0, nelNome = 0;
        chiavi.forEach(function (r) {
          var p = d.pesi[r];
          if (p) { punti += p * richiesta[r] * idf(r); presi += richiesta[r] * idf(r); if (p >= 3) nelNome++; }
        });
        if (!punti) return;
        var copertura = presi / totale;                    // quanta parte della richiesta è spiegata da questa scheda
        var voto = punti * copertura * copertura * d.qualita / Math.sqrt(1 + d.n / 40);
        if (nelNome && nelNome === chiavi.filter(function (r) { return d.pesi[r]; }).length) voto *= 1.3;
        lista.push({ s: d.s, voto: voto, copertura: copertura });
      });
      lista.sort(function (a, b) { return b.voto - a.voto; });
      // nomi uguali (stesso termine da fonti diverse): ne resta uno
      var visti = {}, uniche = [];
      lista.forEach(function (x) { var n = piano(nomeTermine(x.s)); if (!visti[n]) { visti[n] = 1; uniche.push(x); } });
      var migliore = uniche.length ? uniche[0].voto : 0;
      uniche = uniche.filter(function (x) { return x.voto >= migliore * 0.25; });
      var scelte = uniche.slice(0, quante);
      // più modi di dire nella stessa frase ("quanto sbaglia la bilancia"): tra le proposte c'è il migliore di ciascuno
      if (modi.length > 1) modi.forEach(function (m, i) {
        var solo = proposte(m.tecnico, filtro, 1, true).lista[0];
        if (solo && !scelte.some(function (x) { return piano(nomeTermine(x.s)) === piano(nomeTermine(solo.s)); })) {
          scelte.splice(Math.min(i + 1, scelte.length), 0, solo);
          if (uniche.indexOf(solo) < 0) uniche.push(solo);
        }
      });
      return { lista: scelte.slice(0, quante), tutte: uniche, spiegazioni: spiegazioni, corretti: corretti };
    }

    // Termini vicini a una scheda: stessi pesi del suo nome e della sua spiegazione
    function collegati(id, quante) {
      var k = perId[id]; if (k == null) return [];
      var d0 = docs[k], s0 = d0.s;
      var testo = [nomeTermine(s0), (s0.significato_semplice || {}).testo || "", (s0.termine_tradotto || {}).testo || ""].join(" ");
      var r = proposte(testo, function (s) { return s.id !== id; }, (quante || 6) + 4, true);
      var nome0 = piano(nomeTermine(s0));
      var dichiarati = (s0.termini_collegati || []);
      return r.lista.filter(function (x) { return piano(nomeTermine(x.s)) !== nome0 && dichiarati.indexOf(x.s.id) < 0; }).slice(0, quante || 6);
    }

    return { forma: forma, forme: forme, nomiDellaScheda: nomiDellaScheda, chiara: chiara, proposte: proposte, collegati: collegati, modiTrovati: modiTrovati, radice: radice, piano: piano };
  }

  // ---- Interfaccia: riquadro "Cercava …?" e "Forse cercava anche…" ----------------------
  var STILE = [
    ".capisci{border:2px solid #f0b429;background:#fffbea;border-radius:10px;padding:12px 14px;margin:0 0 14px}",
    ".capisci .dom{font-size:1.1rem;font-weight:600;margin-bottom:6px}",
    ".capisci .perche{color:#555;font-size:.92rem;margin:4px 0 8px}",
    ".capisci .scelte{display:flex;flex-wrap:wrap;gap:8px}",
    ".capisci button{font-size:1rem;padding:9px 14px;border-radius:8px;border:1px solid #c9a227;background:#fff;cursor:pointer;text-align:left}",
    ".capisci button.si{background:#1f6feb;color:#fff;border-color:#1f6feb;font-weight:600}",
    ".capisci button.parole{border-style:dashed;color:#555}",
    ".capisci button:hover{filter:brightness(.96)}",
    ".capisci .orig{color:#666;font-style:italic;font-weight:400}",
    ".capito{background:#eef6ff;border:1px solid #b6d4fe;border-radius:8px;padding:8px 12px;margin:0 0 12px;font-size:.95rem}",
    ".capito button{margin-left:8px;border:0;background:none;color:#1f6feb;text-decoration:underline;cursor:pointer;font-size:.95rem}",
    ".forse a{display:inline-block;margin:3px 6px 3px 0;padding:4px 10px;border:1px solid #d0d7de;border-radius:14px;text-decoration:none}",
    ".forse .piccolo{color:#666;font-size:.88rem}"
  ].join("\n");

  function esc(s) { return String(s == null ? "" : s).replace(/[&<>"']/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]; }); }

  function interfaccia(motore, opz) {
    // opz: { nome(s), nomeOriginale(s), mostraLista(lista, etichetta, idDaAprire), cercaParole() , dopo: elemento }
    var st = document.createElement("style"); st.textContent = STILE; document.head.appendChild(st);
    var box = document.createElement("div"); box.className = "capisci"; box.id = "capisci"; box.hidden = true;
    var nota = document.createElement("div"); nota.className = "capito"; nota.id = "capito"; nota.hidden = true;
    var dopo = opz.dopo; dopo.parentNode.insertBefore(box, dopo.nextSibling); box.parentNode.insertBefore(nota, box.nextSibling);
    var paroleConfermate = null;   // frase per cui chi cerca ha detto "cerco le mie parole"

    function nascondi() { box.hidden = true; box.innerHTML = ""; }
    function nomeVisto(s) {
      var n = opz.nome(s), o = opz.nomeOriginale ? opz.nomeOriginale(s) : "";
      return esc(n) + (o && o !== n && o !== s.id ? ' <span class="orig">(' + esc(o) + ')</span>' : "");
    }

    // Restituisce true se la pagina deve aspettare la conferma (ricerca dubbia), false se può cercare subito
    function decidi(q, trovatiEsatti, filtro) {
      nota.hidden = true;
      var qq = String(q || "").trim();
      if (!qq || qq === paroleConfermate || motore.chiara(qq, trovatiEsatti)) { nascondi(); return false; }
      var r = motore.proposte(qq, filtro, 4);
      if (!r.lista.length) { nascondi(); return false; }   // nessuna idea migliore: si cerca come scritto
      var primo = r.lista[0];
      var h = '<div class="dom">🤔 Cercava <b>' + nomeVisto(primo.s) + '</b>?</div>';
      var perche = r.spiegazioni.slice(0, 2);
      if (r.corretti.length) perche.push("forse c'è un errore di battitura");
      if (!perche.length) perche.push("le parole scritte non sono nel nome di nessun termine, ma il significato è vicino");
      h += '<div class="perche">Perché: ' + esc(perche.join("; ")) + '. La ricerca parte solo dopo la sua conferma.</div>';
      h += '<div class="scelte"><button type="button" class="si" data-id="' + esc(primo.s.id) + '">✔ Sì, cerco questo</button>';
      r.lista.slice(1).forEach(function (x) {
        h += '<button type="button" data-id="' + esc(x.s.id) + '">Oppure: ' + nomeVisto(x.s) + '</button>';
      });
      h += '<button type="button" class="parole">✖ No, cerco le parole così come le ho scritte</button></div>';
      box.innerHTML = h; box.hidden = false;
      box.onclick = function (ev) {
        var b = ev.target.closest && ev.target.closest("button"); if (!b) return;
        if (b.classList.contains("parole")) { paroleConfermate = qq; nascondi(); opz.cercaParole(); return; }
        var id = b.getAttribute("data-id");
        var scelta = r.tutte.filter(function (x) { return x.s.id === id; })[0] || primo;
        var lista = [scelta.s];
        motore.collegati(id, 8).forEach(function (x) { if (lista.indexOf(x.s) < 0 && (!filtro || filtro(x.s))) lista.push(x.s); });
        r.tutte.forEach(function (x) { if (lista.indexOf(x.s) < 0) lista.push(x.s); });
        nascondi();
        nota.innerHTML = 'Ricerca confermata: <b>' + esc(opz.nome(scelta.s)) + '</b> (aveva scritto: «' + esc(qq) + '»). Sotto, prima il termine scelto e poi quelli di significato vicino.' +
          '<button type="button" id="capitoParole">Cerca invece le mie parole</button>';
        nota.hidden = false;
        document.getElementById("capitoParole").onclick = function () { paroleConfermate = qq; nota.hidden = true; opz.cercaParole(); };
        opz.mostraLista(lista, opz.nome(scelta.s), scelta.s.id);
      };
      return true;
    }

    // "Forse cercava anche…" in fondo alla scheda aperta (non tocca il resto della scheda)
    var scheda = opz.scheda;
    if (scheda && window.MutationObserver) {
      new MutationObserver(function () {
        var m = location.hash.match(/^#termine\/(.+)$/); if (!m) return;
        if (scheda.querySelector(".forse")) return;
        var id = decodeURIComponent(m[1]);
        var vicini = motore.collegati(id, 6); if (!vicini.length) return;
        var sez = document.createElement("section"); sez.className = "sez forse";
        sez.innerHTML = '<h3>Forse cercava anche…</h3><div>' + vicini.map(function (x) {
          return '<a href="#termine/' + encodeURIComponent(x.s.id) + '">' + esc(opz.nome(x.s)) + '</a>';
        }).join("") + '</div><div class="piccolo">Termini con significato vicino, scelti dalla ricerca della pagina. Non fanno parte della definizione.</div>';
        scheda.appendChild(sez);
      }).observe(scheda, { childList: true });
    }

    return { decidi: decidi, nascondi: function () { nascondi(); nota.hidden = true; }, dimentica: function () { paroleConfermate = null; } };
  }

  // ---- Filtro per strumento di misura (17/12/2026, Maurizio) ------------------------------
  // Lo strumento si ricava SOLO dalla fonte della definizione (titolo del documento, numero della guida WELMEC),
  // mai dal testo o da una supposizione. Le fonti che valgono per tutti gli strumenti (VIM, VIML, GUM, leggi quadro,
  // OIML D, NIST HB 44 e HB 130...) vanno in "Fonti generali (tutti gli strumenti)".
  var GENERALE = "Fonti generali (tutti gli strumenti)";
  var STRUMENTI = [
    ["Bilance e strumenti per pesare", /weigh|load cell|nawi|strumenti per pesare|catchweigh|gravimetric filling|non-automatic weighing|2014\/31|2009\/23|welmec guide 2\./],
    ["Pesi e masse campione", /weights of classes/],
    ["Contatori di energia elettrica", /electrical energy meter|welmec guide 11\./],
    ["Contatori del gas e sistemi per gas combustibile", /gas meters|gaseous fuel/],
    ["Contatori dell'acqua", /water meters/],
    ["Contatori di calore", /heat meters/],
    ["Carburanti e liquidi: distributori, serbatoi, cisterne", /liquids other than water|storage tanks|tankers|ships' tanks|level gaug|capacity measures|vessels for commercial|mass of liquids|welmec guide 10\./],
    ["Tassametri e tachigrafi", /taximeter|speedometer|chronotachograph/],
    ["Misuratori di velocità del traffico", /traffic speed|velocit/],
    ["Etilometri e misura dell'alcol", /breath analys|tenore alcolico/],
    ["Preimballaggi e prodotti confezionati", /prepackage|preconfezionat|imballaggi|welmec guide 6\./],
    ["Misure di lunghezza e dimensioni", /measures of length|line measures|multi-dimensional/],
    ["Cereali: umidità, proteine, massa ettolitrica", /cereal/],
    ["Strumenti medici", /sphygmomanometer|tonometer|medical laborator|focimeter|ergometer/],
    ["Ambiente e analisi chimiche", /chromatograph|spectromet|pollut|emissions|dosimetry|conductivity|refractometer/],
    ["Temperatura e radiazione termica", /radiation thermometer|blackbody|thermographic/],
    ["Pressione e forza", /pressure balance|force measuring|material testing/],
    ["Vetreria di misura (pipette, burette)", /pipette|burette/]
  ];
  var cacheStrumento = {};
  function strumentoDellaFonte(id, fonte) {
    if (cacheStrumento.hasOwnProperty(id)) return cacheStrumento[id];
    var f = fonte || {};
    var t = piano([f.titolo, f.id || id].join(" ")).replace(/welmec-guida-(\d+)-/, "welmec guide $1.");
    if (/^welmec/.test(id) && !/welmec guide \d/.test(t)) t += " welmec guide " + id.replace(/^welmec-guida-(\d+)-.*/, "$1") + ".";
    var trovato = GENERALE;
    if (!/weights and measures|weighing and measuring/.test(t)) for (var i = 0; i < STRUMENTI.length; i++) if (STRUMENTI[i][1].test(t)) { trovato = STRUMENTI[i][0]; break; }
    cacheStrumento[id] = trovato;
    return trovato;
  }
  function strumentiDellaScheda(s, fonti) {
    var out = [];
    (s.definizioni || []).forEach(function (d) { var x = strumentoDellaFonte(d.fonte_id, (fonti || {})[d.fonte_id]); if (out.indexOf(x) < 0) out.push(x); });
    return out;
  }
  function elencoStrumenti() { return STRUMENTI.map(function (x) { return x[0]; }).concat([GENERALE]); }

  var esporta = { forma: forma, forme: forme, nomiDellaScheda: nomiDellaScheda, prepara: prepara, interfaccia: interfaccia, MODI_DI_DIRE: MODI_DI_DIRE,
    strumentoDellaFonte: strumentoDellaFonte, strumentiDellaScheda: strumentiDellaScheda, elencoStrumenti: elencoStrumenti, GENERALE: GENERALE };
  if (typeof module !== "undefined" && module.exports) module.exports = esporta;
  if (typeof window !== "undefined") window.RicercaSignificato = esporta;
})();
