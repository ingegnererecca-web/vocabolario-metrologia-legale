# Regole del Vocabolario mondiale di metrologia legale

Autore del progetto: Ing. Maurizio Recca.
Queste regole valgono per chi scrive le schede: persone e programmi automatici.
Lo scopo è uno solo: un vocabolario di cui ci si possa fidare sempre, riga per riga.

---

## Parte 1. Che cosa entra nel vocabolario

**Regola 1. Entra solo un termine che ha una definizione scritta da una fonte.**
Una fonte è un testo ufficiale: una legge, un regolamento, una norma tecnica, un vocabolario internazionale, una guida di un ente metrologico.
Un termine usato ma mai definito non entra.

**Regola 2. Nessuna fonte è esclusa.**
Si cercano tutte le fonti del mondo, in ogni lingua. Esempi:
- organismi internazionali: OIML (vocabolario VIML, documenti D, raccomandazioni R), BIPM e JCGM (vocabolario VIM, guida GUM), ILAC, IAF, ISO, IEC;
- Europa: direttive e regolamenti UE (per esempio MID 2014/32/UE e NAWI 2014/31/UE), guide WELMEC, EURAMET, CEN e CENELEC;
- Italia: leggi, decreti, regolamenti, circolari del Ministero, norme UNI e CEI, Accredia;
- altri Paesi: leggi e vocabolari degli enti nazionali (PTB, NIST, METAS, LNE, NPL e tutti gli altri).

**Regola 3. Si usa solo il testo in vigore.**
Bozze, consultazioni e testi abrogati non valgono come definizione in vigore.
Possono comparire solo con un'etichetta chiara: "bozza", "abrogato" o "storico", con la data.

---

## Parte 2. Come è fatta ogni scheda

Ogni termine ha una scheda. Le parti della scheda sono sempre separate e non si mescolano mai.

| Parte | Che cosa contiene | Chi la scrive |
|---|---|---|
| a) Termine | il termine in italiano, e i nomi nelle altre lingue | dalla fonte |
| a1) Definizione ufficiale | il testo della fonte, parola per parola (verbatim) | copiato dalla fonte, mai scritto a mano |
| b) Significato semplice | che cosa vuol dire, in italiano semplice | redazione (persona), dichiarato come spiegazione |
| b1) Fonte straniera | testo originale verbatim + traduzione italiana dichiarata "traduzione" | originale copiato; traduzione dichiarata |
| c) Scopo | a che cosa serve il termine nella pratica | redazione, dichiarato come spiegazione |
| d) Fonte esatta | ente, documento, edizione, articolo o paragrafo, pagina, collegamento | dalla fonte |

**Regola 4. La definizione ufficiale è sacra.**
Non si cambia nemmeno una virgola. Non si riassume. Non si corregge un errore di battitura della fonte.
Se la fonte ha un errore evidente, lo si segnala in una nota a parte, e il testo resta com'è.

**Regola 5. Il significato semplice e lo scopo sono sempre in più, mai al posto della definizione.**
Sono scritti in parole di tutti i giorni, con un esempio pratico quando aiuta.
Sono sempre segnati come "spiegazione della redazione", così nessuno li scambia per testo di legge.

**Regola 6. Le traduzioni si dichiarano sempre.**
- Se esiste un testo ufficiale in italiano (per esempio una direttiva UE pubblicata in italiano), si usa quello e si scrive "testo ufficiale italiano".
- Se il testo italiano ufficiale non esiste, si scrive la traduzione con l'etichetta "traduzione di servizio, non ufficiale", con chi l'ha fatta e la data.
- Il testo originale e la sua fonte sono sempre riportati accanto alla traduzione.

**Regola 7. La fonte deve permettere a chiunque di ritrovare il testo in un minuto.**
Si scrivono: ente, titolo del documento, numero, edizione o data, articolo o paragrafo, pagina, collegamento.
Il collegamento porta al documento ufficiale dell'ente (per l'Italia Normattiva o Gazzetta Ufficiale; per l'UE EUR-Lex), non a copie su siti privati, salvo che l'originale non sia in rete: allora lo si dice.

---

## Parte 3. Come si verifica

**Regola 8. "Verificato" vuol dire tre cose insieme.**
1. il documento è stato scaricato davvero dall'indirizzo indicato;
2. il programma ha trovato nel documento il testo della definizione, identico;
3. il collegamento funziona il giorno del controllo (la data è scritta nella scheda).

Se manca anche una sola delle tre cose, la scheda resta **"da verificare"** e la pagina web lo mostra in modo evidente.

**Regola 9. Il controllo è automatico e si ripete.**
Ogni settimana il programma riscarica le fonti e ricontrolla ogni definizione.
Se una fonte cambia o sparisce, la scheda torna "da verificare" e viene segnalata.
Ogni documento scaricato ha la sua "impronta" (codice SHA-256): se l'impronta cambia, il documento è cambiato.

**Regola 10. Mai inventare.**
Né persone né programmi possono scrivere a memoria una definizione, un numero di articolo o un collegamento.
Un'intelligenza artificiale che legge una pagina può riassumere senza dirlo: per questo il testo verbatim si prende solo con la copia diretta del programma, mai da un riassunto.

---

## Parte 4. Più fonti per lo stesso termine

**Regola 11. Tutte le fonti affiancate.**
Se più fonti definiscono lo stesso termine, si riportano tutte, una sotto l'altra, in quest'ordine:
1. legge italiana in vigore;
2. diritto dell'Unione europea;
3. OIML;
4. BIPM/JCGM (VIM);
5. norme tecniche (ISO, IEC, EN, UNI, CEI);
6. guide (WELMEC, EURAMET, altre);
7. fonti di altri Paesi.

L'ordine aiuta a capire quale testo vale per legge in Italia. Non vuol dire che le altre fonti siano sbagliate.

**Regola 12. Le differenze si spiegano.**
Se le definizioni non dicono la stessa cosa, una nota breve spiega la differenza in parole semplici.
Esempio di nota: "Per la fonte A il termine vale solo per gli strumenti nuovi; per la fonte B anche per quelli già in uso."

---

## Parte 5. Diritti sui testi

**Regola 13. Si controlla se il testo si può pubblicare.**
- Leggi e atti ufficiali italiani e dell'UE si possono riprodurre liberamente.
- Norme e documenti di enti privati o internazionali (ISO, IEC, UNI, CEI, e in parte OIML e JCGM) hanno diritti d'autore.
  Per questi si pubblica la definizione come breve citazione, sempre con fonte, oppure si chiede il permesso all'ente.
  Ogni fonte nell'archivio ha il campo "diritti", che dice che cosa si può fare.
- Se il diritto di pubblicare non è chiaro, la scheda mostra il riferimento esatto e il collegamento, senza il testo, finché non è chiarito.

---

## Parte 6. Il motore di ricerca

**Regola 14. Si deve trovare un termine in ogni modo ragionevole.**
Si cerca per: termine italiano, termine in altre lingue, sigla (per esempio MPE, EMT), parola dentro la definizione, fonte, lingua, stato (verificato o da verificare).
La ricerca ignora maiuscole e accenti.

**Regola 15. Ogni scheda ha un indirizzo suo,** che si può copiare e mandare a un collega.

---

## Parte 7. Linguaggio

**Regola 16. Italiano semplice.**
Frasi brevi. Una parola tecnica si usa solo se serve, e la prima volta si spiega.
Il significato semplice deve essere comprensibile da chi non è del mestiere.

---

## Parte 8. Storico e trasparenza

**Regola 17. Ogni modifica lascia traccia.**
Ogni scheda ha la data dell'ultimo controllo e l'elenco delle modifiche.
Il lavoro sta su GitHub: ogni cambiamento si può vedere e, se serve, annullare.

**Regola 18. Una persona approva prima della pubblicazione.**
Il programma propone le nuove schede e i cambiamenti. L'Ing. Recca, o chi lui indica, li approva prima che vadano su recca.info.

**Regola 19. Ogni termine ha uno o più ambiti di applicazione.**
L'ambito dice in quale campo della metrologia legale il termine si usa (per esempio: principi generali; controlli e vigilanza; immissione sul mercato e conformità; verificazione degli strumenti; errori e tolleranze; contatori di energia; strumenti per pesare; preimballaggi).
Nel motore di ricerca l'ambito è un filtro: si sceglie l'ambito e si vedono solo i termini di quel campo.
L'elenco degli ambiti cresce con il vocabolario; un ambito nuovo si aggiunge solo quando ha almeno un termine.

**Regola 20. Ogni definizione ha, a un clic, l'estratto della fonte originale.**
Accanto alla definizione c'è il pulsante "Mostra l'estratto della fonte originale".
Si apre il pezzo del documento ufficiale (circa 700 caratteri prima e dopo), copiato dal file scaricato, con la definizione evidenziata, la pagina, il collegamento e l'impronta del documento.
Così chi legge vede con i propri occhi il contesto in cui l'ente ha scritto la definizione, senza doversi fidare.
L'estratto è copiato dal programma, mai scritto a mano.

**Regola 21. Le incongruenze tra fonti ufficiali si cercano e si mostrano.**
Quando lo stesso termine ha più definizioni ufficiali, il programma le confronta e dice se sono uguali, in parte diverse o diverse, elencando le parole che compaiono solo in una.
Il risultato compare nella scheda, nella sezione "Incongruenze tra le fonti", e in un elenco generale (dati/incongruenze.json).
Il programma segnala; una persona spiega la differenza in parole semplici (regola 12).
Un'incongruenza non è un errore del vocabolario: è un fatto da far vedere, perché in una contestazione conta quale fonte si applica.

**Regola 22. Dalla pagina si collabora con GitHub.**
Ogni scheda ha i pulsanti: segnala un errore, proponi un'altra fonte, modifica la scheda, vedi il file, storia delle modifiche. In testa alla pagina: proponi un termine nuovo.
Ogni segnalazione diventa una "issue" su GitHub e ogni modifica una proposta da approvare (regola 18). Nulla cambia nel vocabolario senza passare da lì.

**Regola 23. Il programma cerca da solo nuove fonti.**
A ogni giro legge i cataloghi degli enti (Raccomandazioni e Documenti OIML, guide WELMEC, e via via altri) e registra ogni pubblicazione trovata con titolo e indirizzo letti nel catalogo.
Ogni fonte scoperta viene scaricata, controllata e letta come le altre. Quelle per cui non c'è ancora un modo di lettura restano registrate con il collegamento verificato, in attesa.
Una persona può sempre escludere una fonte scoperta, scrivendone il motivo nel registro.

**Regola 24. La rete neurale (dal 16/12/2026).**
- La rete (strumenti/rete.py) impara da due cose: le definizioni trovate dai lettori a regole e le correzioni delle persone (pulsanti Giusta/Sbagliata nella pagina, raccolte in dati/correzioni.jsonl). Una correzione di una persona vale otto volte un esempio automatico e ha sempre l'ultima parola.
- La rete NON scrive mai una definizione (regola 10 resta intera): dice solo quali pezzi di documento, copiati tali e quali, sono definizioni. Dà un voto da 0 a 100 % a ogni definizione (la pagina mostra "la rete dubita" sotto il 50 %) e propone i pezzi sfuggiti ai lettori a regole (pagina "Proposte della rete neurale").
- Una proposta entra nel vocabolario solo dopo che una persona la segna "Giusta"; una definizione segnata "Sbagliata" viene tolta al giro successivo. Le correzioni non si cancellano mai: vince la più recente sulla stessa definizione.
- Ogni giro settimanale riaddestra la rete e salva in dati/rete/rete.json come è andata la lezione (esempi, accuratezza sulla prova).

**Aggiornamento alla regola 13 (16/12/2026, su richiesta di Maurizio).** Le definizioni delle fonti non libere (OIML, JCGM, WELMEC) si mostrano come breve citazione a scopo di documentazione e studio, con la fonte sempre indicata e il collegamento al documento integrale (art. 70 della legge 22 aprile 1941, n. 633; direttiva 2001/29/CE, art. 5, par. 3, lett. d). La pagina lo scrive accanto a ogni testo. Se un ente chiede di togliere i suoi testi, si scrive "vietato" nel campo diritti della fonte e il programma li nasconde al giro successivo.

**Regola 25. Ogni fonte citata è archiviata come prova (16/12/2026, richiesta di Maurizio).**
Il documento originale scaricato (PDF o pagina) si conserva tale e quale in una release del repository GitHub, con la sua impronta SHA-256 e la data dello scaricamento (dati/archivio.json). Da ogni definizione la pagina rimanda al file archiviato ("Prova archiviata"). Se la fonte cambia, si archivia la versione nuova e si ricorda la precedente: nessuna prova viene cancellata.

**Regola 26. Testi identici in più fonti.** Quando più fonti riportano la stessa definizione parola per parola (per esempio OIML R 51 e R 107), la scheda la mostra una volta e sotto elenca tutte le altre fonti identiche, ciascuna con riferimento, collegamento e prova: nessuna fonte sparisce, ma la scheda non ha doppioni.

## Regola 27 - Le spiegazioni dicono da quali fonti nascono (16/12/2026, richiesta di Maurizio: "cita sempre le fonti da dove li hai prese")
Significato semplice, scopo e importanza sono testi della redazione. Sotto ognuno la pagina elenca le definizioni ufficiali
della scheda da cui il testo è stato ricavato (fonte e riferimento, con collegamento). Se una scheda non ha ancora
definizioni ufficiali collegate, la pagina lo dice e la spiegazione resta "da confermare".

## Regola 28 - Ogni fonte scaricata finisce nell'archivio delle prove (16/12/2026, "ogni fonte deve essere archiviata")
Il passo di archiviazione (regola 25) carica nella release GitHub ogni documento scaricato dal programma, anche quelli
da cui non si è ancora estratta nessuna definizione (per esempio leggi senza articolo di definizioni): la prova serve lo stesso.
Il lettore generale `definizioni_generiche` legge le leggi in inglese ("term" means), tedesco, olandese, svizzero, spagnolo e francese
(elenchi "1. termine: definizione") e i manuali NIST ("1.1. Term. – definition").

## Regola 29 - Pagina Novità (16/12/2026)
A ogni giro `strumenti/novita.py` confronta il vocabolario nuovo con quello del giro precedente (copia del ramo) e scrive in
`dati/novita.json` (ultimi 30 giri): schede entrate/uscite, definizioni nuove/tolte, fonti lette per la prima volta,
spiegazioni aggiunte. La pagina le mostra nella vista "Novità". Così chi consulta vede che cosa è cambiato e quando.

## Regola 30 - Fonti caricate a mano (17/12/2026)
Se un sito ufficiale rifiuta i programmi, una persona può mettere la copia ufficiale in `dati/fonti_caricate/<id>.pdf`.
Il programma la legge, la archivia e la verifica come le altre, ma il registro dice che è stata fornita a mano e il
controllo del contenuto resta obbligatorio. La definizione resta copiata dal programma, mai scritta a mano (regola 10).

## Regola 31 (17/12/2026, Maurizio): entrano solo termini definiti con chiarezza
Un termine entra nel vocabolario solo se una fonte lo definisce in modo esplicito, in una sezione di definizioni o terminologia,
con la forma «termine = che cosa è». Non entrano: titoli di paragrafo, paragrafi di requisiti («shall», «must»), paragrafi
descrittivi o facoltativi («an instrument may be equipped with…»), proposte della rete neurale non confermate da una persona.
La traduzione rende soltanto ciò che la fonte dice. Nulla del testo ufficiale viene scelto, completato o riassunto di nostra iniziativa.
Significato semplice, scopo, importanza e disegni restano, come blocchi separati e dichiarati «spiegazione della redazione» (decisione di Maurizio, 17/12/2026).

## Regola 32 - Ricerca che capisce l'intenzione (17/12/2026, Maurizio: "prima di avviare la ricerca fai una conferma di ciò che cerchi con il suggerimento e poi avvii la ricerca. vale per il dubbio sulla ricerca")
- Codice in sito/ricerca.js, tutto dentro la pagina, nessun servizio esterno. Accanto alla ricerca esatta di sempre.
- Ricerca chiara (tutte le parole scritte stanno nel nome di almeno un termine): si cerca subito.
- Ricerca dubbia (parole comuni, frasi, errori di battitura): la pagina chiede prima "Cercava …?" con il termine proposto e fino a tre alternative; la ricerca parte solo dopo la conferma. C'è sempre il tasto "No, cerco le parole così come le ho scritte".
- Modi di dire comuni (tabella MODI_DI_DIRE in sito/ricerca.js): "contatore della luce", "piombino", "omologazione"... portano alle parole tecniche.
- Sotto la scheda: "Forse cercava anche…", termini di significato vicino. È solo un aiuto alla ricerca: non cambia e non aggiunge nulla al testo ufficiale né alle spiegazioni.

## Regola 33 - Filtro per strumento di misura (17/12/2026, Maurizio: "inserisci nel vocabolario anche un filtro dei termini in base allo strumento di misura"; "se un termine generale si applica ad uno strumento di misura, che fai?")
- Lo strumento si ricava SOLO dalla fonte della definizione (titolo del documento, numero della guida WELMEC), mai da una supposizione. Tabella STRUMENTI in sito/ricerca.js.
- Fonti che valgono per tutti gli strumenti (VIM, VIML, GUM, OIML D, MID e leggi quadro, NIST HB 44 e HB 130, leggi nazionali generali): "Fonti generali (tutti gli strumenti)".
- Scelto uno strumento, l'elenco mostra prima i termini specifici di quello strumento, poi i termini generali che valgono anche per lui, segnati "generale". Una casella permette di nasconderli.
- Se un termine ha sia una definizione generale sia una specifica, la scheda le mostra tutte, ciascuna con la sua fonte.

## Regola 34 - Le spiegazioni usano solo i termini del vocabolario (17/12/2026, Maurizio: "tutto deve essere OBBLIGATORIAMENTE derivato da termini definiti dal vocabolario")
- Significato semplice, scopo, importanza e termine tradotto della redazione usano, per le parole tecniche, solo termini che hanno una scheda con definizione ufficiale, e nel senso di quella definizione.
- Esempi: «taratura» (VIM 2.39 calibration) e non «calibrazione»; «regolazione» (VIM 3.11 adjustment) e non «aggiustamento»; «riferibilità metrologica» (VIM 2.41) e non «tracciabilità»; «errore massimo tollerato» (VIM 4.26) e non «errore massimo ammesso»; «accuratezza» (VIM 2.13) quando si intende vicino al valore vero: la «precisione» (VIM 2.15) è solo l'accordo tra misure ripetute; «verificazione» (VIML 2.09) per il controllo legale; «approvazione del tipo» (VIML 2.05) e non «omologazione».
- La tabella delle parole da evitare e del termine del vocabolario che le sostituisce è `dati/lessico_redazione.json` (con il riferimento che definisce il termine). `strumenti/lessico.py --controlla` segnala le schede che non la rispettano (test automatico in `test/test_lessico.py`); `--correggi` le corregge solo nei testi della redazione e lo scrive nello storico della scheda. Le definizioni ufficiali e le traduzioni delle fonti non vengono mai toccate (regole 10 e 31).
- Chi scrive una spiegazione nuova controlla prima che ogni parola tecnica abbia la sua scheda; se non c'è, usa parole comuni e la spiega, oppure si aggiunge prima il termine con la sua fonte.

## Aggiornamento 17/12/2026 sera – Giusta/Sbagliata senza GitHub
I pulsanti Giusta/Sbagliata non aprono più GitHub: la pagina manda la correzione al ricevitore del sito
(www.recca.info/vocabolario/correzione.php, registro in una cartella protetta accanto a vocabolario/, nessun dato
personale). Ogni 10 minuti il flusso impara.yml copia le correzioni nuove in dati/correzioni.jsonl e fa partire il
giro che riaddestra la rete riusando i documenti già scaricati. Le segnalazioni GitHub (correzioni.yml) restano valide.
Sotto la ricerca, dopo "N termini trovati su N", resta un solo collegamento: "Considerazioni della RETE NEURALE" (apre la vista #rete). I collegamenti a GitHub, Novità e ⚙ GitHub sono tolti dalla pagina (richiesta di Maurizio, 17/12 20:59).
- 17/12/2026 sera (Maurizio: "ancora non c'è dato di misura, perché?"): singolare e plurale contano uguale ("dato" trova "dati", "bilance" trova "bilancia"); le varianti registrate nella scheda (alias_altre_lingue, alias) valgono come nome del termine; il termine con il nome uguale a quanto scritto va in cima all'elenco.

## Regola 41 - Verificatore indipendente (22/12/2026, Maurizio: "ottimizza il vocabolario con un verificatore indipendente. se ci sono errori correggi")
Parte SOLO a richiesta, mai da solo a ogni aggiornamento né il lunedì (22/12/2026, Maurizio: "non voglio"): nel flusso «Aggiorna e
verifica il vocabolario» si accende la voce verificatore. strumenti/verificatore_indipendente.py ricontrolla tutto il vocabolario senza usare il codice che lo costruisce: legge
le prove archiviate con un altro programma (pdftotext), ricalcola l'impronta di ogni prova e cerca ogni definizione nel documento.
- Esiti: identica; stesse lettere (cambiano solo gli spazi); altro ordine (stesse parole, impaginazione a colonne); parole diverse.
- Errori gravi (vanno guardati prima di pubblicare): impronta sbagliata, parole diverse, parole vietate nella pagina.
- Segnala inoltre: simboli illeggibili, intestazioni di pagina, parole incollate, titoli in coda, traduzioni o spiegazioni mancanti.
- Il rapporto è dati/rapporto_verificatore.json. Un errore si corregge nel lettore, mai a mano nel testo ufficiale.
- La pagina si apre con un file leggero (strumenti/alleggerisci.py): i confronti tra fonti stanno in sito/confronti.js e si caricano solo
  quando si apre una scheda; sito/versione.json dice alla pagina quale versione dei dati usare.
- Campi nuovi di dati/fonti.json: numeri_di_riga (toglie i numeri di riga del margine), tieni_omonimi (stesso termine definito in due
  articoli), estrattore glossario_titoli con inizio, fine, altri_inizi, fine_voce (glossari senza numeri, WELMEC 10.4).
- Se cambia il lettore si aumenta _VERSIONE_LETTURA in scarica_fonti.py, e per le definizioni cambiate si aggiorna la traduzione.

## Regola 42 - Scrittura semplice e chiara (24/12/2026, Maurizio: "applica al vocabolario la skill del professore ma non cambiare la definizione dei termini")
Vale solo per i testi della redazione: significato, scopo, importanza, esempi. Definizioni ufficiali, nomi dei termini, traduzioni e fonti non si toccano.
- Una sola idea per frase; frasi di 20-25 parole, mai oltre 28.
- Niente «ecc.» e «e/o», niente lineette, niente parole di enfasi. Le virgolette sono quelle basse («»).
- Una sigla si spiega la prima volta che compare nella scheda.
- La stessa cosa si chiama sempre con la stessa parola. Il controllo legale dello strumento è la «verificazione»; restano come sono i nomi
  delle schede (per esempio «divisione di verifica») e il verbo «verificare».
- Controllo: `python strumenti/scrittura.py --controlla`. Segnala soltanto, non ferma l'aggiornamento.
