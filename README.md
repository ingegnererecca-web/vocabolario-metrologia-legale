# Vocabolario mondiale di metrologia legale

Progetto dell'Ing. Maurizio Recca. Separato da «Controllo bolletta».
Le regole del vocabolario sono in [REGOLE.md](REGOLE.md): valgono per tutti.

## Che cosa c'è

| Cartella / file | A che cosa serve |
|---|---|
| `REGOLE.md` | le 18 regole del vocabolario |
| `dati/fonti.json` | il registro delle fonti (ente, titolo, edizione, indirizzo, diritti) |
| `dati/termini/*.json` | una scheda per termine: definizioni verbatim + significato semplice + scopo |
| `dati/candidati/*.json` | definizioni trovate dal programma, in attesa di entrare nelle schede |
| `dati/cache/` | i documenti scaricati, il testo estratto, le impronte SHA-256 (non si pubblica) |
| `strumenti/scarica_fonti.py` | scarica ogni fonte e ne calcola l'impronta |
| `strumenti/estrai.py` | trova le definizioni nei testi scaricati e le propone |
| `strumenti/verifica.py` | controlla che ogni definizione sia identica al documento scaricato |
| `strumenti/incongruenze.py` | confronta le definizioni dello stesso termine e segnala le differenze |
| `strumenti/costruisci_sito.py` | prepara i dati della pagina web |
| `sito/index.html` | la pagina web con il motore di ricerca (da pubblicare su recca.info) |
| `.github/workflows/aggiorna.yml` | il lavoro automatico settimanale su GitHub |
| `test/` | prove automatiche del codice |

## Come si usa

```bash
pip install -r requirements.txt
python strumenti/scarica_fonti.py        # 1. scarica le fonti
python strumenti/estrai.py               # 2. trova le definizioni
python strumenti/estrai.py --unisci      # 3. le mette nelle schede
python strumenti/verifica.py             # 4. controlla tutto
python strumenti/incongruenze.py         # 4b. confronta le fonti dello stesso termine
python strumenti/costruisci_sito.py      # 5. aggiorna la pagina web
```

Poi si apre `sito/index.html` nel browser (serve un piccolo server locale per alcuni browser:
`python -m http.server -d sito 8000` e poi http://localhost:8000).

## Ciclo di una scheda

1. Il programma scarica la fonte e trova la definizione: nasce un **candidato**.
2. Il candidato entra nella scheda come definizione **"da verificare"**.
3. `verifica.py` ritrova il testo identico nel documento: la definizione diventa **"verificato"**.
4. Una persona scrive il significato semplice e lo scopo, e mette il proprio nome in `approvata_da`.
5. `costruisci_sito.py --solo-approvate` pubblica solo le schede approvate.

## Struttura di una scheda (dati/termini/esempio.json)

```json
{
  "id": "errore-massimo-tollerato",
  "termine": "errore massimo tollerato",
  "termini_altre_lingue": {"en": "maximum permissible error", "fr": "erreur maximale tolérée"},
  "sigle": ["EMT", "MPE"],
  "ambiti": ["Errori e tolleranze", "Verificazione degli strumenti"],
  "definizioni": [
    {
      "fonte_id": "oiml-v1-2022",
      "riferimento": "voce 0.05",
      "pagina": 10,
      "lingua": "en",
      "testo_verbatim": null,
      "testo_ufficiale_italiano": false,
      "traduzione_italiana": {"testo": null, "etichetta": "traduzione di servizio, non ufficiale", "autore": null, "data": null},
      "stato": "da verificare",
      "verifica": null
    }
  ],
  "significato_semplice": {"testo": "...", "etichetta": "spiegazione della redazione", "autore": "redazione", "data": "2026-12-16"},
  "scopo": {"testo": "...", "etichetta": "spiegazione della redazione", "autore": "redazione", "data": "2026-12-16"},
  "differenze_tra_fonti": null,
  "termini_collegati": [],
  "approvata_da": null,
  "storico": []
}
```

`testo_verbatim` resta `null` finché il programma non lo copia dal documento scaricato: nessuno lo scrive a mano.
