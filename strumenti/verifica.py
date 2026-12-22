"""Controlla ogni scheda secondo le regole 4, 6, 8, 9 e 10.

Uso:  python strumenti/verifica.py

Una definizione diventa 'verificato' solo se:
  1. la sua fonte è stata scaricata oggi (o nell'ultimo giro) con esito HTTP 200;
  2. il suo testo verbatim si trova, identico, nel testo del documento scaricato
     (si ignorano solo gli spazi, gli a capo con il loro trattino, i numeri di capoverso e le legature dei PDF);
  3. la scheda è scritta in modo corretto (parti separate, traduzioni dichiarate).
Altrimenti torna 'da verificare', con il motivo scritto nella scheda.
Scrive il rapporto in dati/rapporto_verifica.json.
"""
from __future__ import annotations

import sys

from comune import (DATI, REGISTRO_SCARICAMENTI, STATO_DA_VERIFICARE, STATO_VERIFICATO, TERMINI,
                    adesso, carica_fonti, file_testo, leggi_json, normalizza_per_confronto, scrivi_json,
                    solo_lettere_e_segni)

ETICHETTA_REDAZIONE = "spiegazione della redazione"
ETICHETTA_TRADUZIONE = "traduzione di servizio, non ufficiale"


def etichetta_di_traduzione_valida(etichetta) -> bool:
    """Regola 6: l'etichetta deve dichiarare che è una traduzione e che non è ufficiale.
    Vanno bene "traduzione di servizio, non ufficiale", "traduzione automatica di servizio, non ufficiale"
    e "traduzione della redazione, non ufficiale"."""
    e = (etichetta or "").lower()
    return "traduzione" in e and "non ufficiale" in e


def errori_struttura(scheda: dict, fonti: dict) -> list[str]:
    e = []
    for campo in ("id", "definizioni", "significato_semplice", "scopo", "storico"):
        if campo not in scheda:
            e.append(f"manca il campo '{campo}'")
    if not scheda.get("termine") and not scheda.get("termini_altre_lingue"):
        e.append("manca il termine")
    for parte in ("significato_semplice", "scopo"):
        p = scheda.get(parte) or {}
        if p.get("testo") and p.get("etichetta") != ETICHETTA_REDAZIONE:
            e.append(f"'{parte}' deve avere l'etichetta '{ETICHETTA_REDAZIONE}' (regola 5)")
    for i, d in enumerate(scheda.get("definizioni", []), start=1):
        if d.get("fonte_id") not in fonti:
            e.append(f"definizione {i}: fonte '{d.get('fonte_id')}' assente dal registro")
        if not d.get("riferimento"):
            e.append(f"definizione {i}: manca articolo/paragrafo (regola 7)")
        if not d.get("testo_ufficiale_italiano"):
            t = d.get("traduzione_italiana") or {}
            if t.get("testo") and not etichetta_di_traduzione_valida(t.get("etichetta")):
                e.append(f"definizione {i}: la traduzione deve dire '{ETICHETTA_TRADUZIONE}' (regola 6)")
    return e


def main() -> int:
    fonti = carica_fonti()
    registro = leggi_json(REGISTRO_SCARICAMENTI, {})
    testi_norm: dict[str, str] = {}
    testi_compatti: dict[str, str] = {}
    rapporto = {"quando": adesso(), "schede": 0, "definizioni": 0, "verificate": 0,
                "da_verificare": 0, "errori_struttura": {}, "motivi": {}}

    for percorso in sorted(TERMINI.glob("*.json")):
        scheda = leggi_json(percorso)
        rapporto["schede"] += 1
        err = errori_struttura(scheda, fonti)
        if err:
            rapporto["errori_struttura"][percorso.name] = err
        for d in scheda.get("definizioni", []):
            rapporto["definizioni"] += 1
            idf = d.get("fonte_id")
            esito = registro.get(idf, {})
            motivo = None
            if not esito.get("ok"):
                motivo = f"fonte non scaricata ({esito.get('errore', 'mai scaricata')})"
            else:
                if idf not in testi_norm:
                    f = file_testo(idf)
                    testi_norm[idf] = normalizza_per_confronto(f.read_text(encoding="utf-8")) if f.exists() else ""
                cercato = normalizza_per_confronto(d.get("testo_verbatim") or "")
                if not cercato:
                    motivo = "testo verbatim ancora da copiare dal documento"
                elif cercato not in testi_norm[idf] and solo_lettere_e_segni(cercato) not in testi_compatti.setdefault(
                        idf, solo_lettere_e_segni(testi_norm[idf])):
                    motivo = "testo non trovato identico nel documento"
            if motivo or err:
                d["stato"] = STATO_DA_VERIFICARE
                d["verifica"] = {"quando": adesso(), "esito": "non superata", "motivo": motivo or "; ".join(err)}
                rapporto["da_verificare"] += 1
                rapporto["motivi"].setdefault(motivo or "struttura", []).append(percorso.stem)
            else:
                d["stato"] = STATO_VERIFICATO
                d["verifica"] = {"quando": adesso(), "esito": "superata", "url": esito.get("url_finale") or esito.get("url"),
                                 "sha256_documento": esito.get("sha256")}
                rapporto["verificate"] += 1
        scrivi_json(percorso, scheda)

    scrivi_json(DATI / "rapporto_verifica.json", rapporto)
    print(f"Schede: {rapporto['schede']}  Definizioni: {rapporto['definizioni']}  "
          f"Verificate: {rapporto['verificate']}  Da verificare: {rapporto['da_verificare']}")
    for nome, err in rapporto["errori_struttura"].items():
        print(f"ERRORE {nome}: " + "; ".join(err))
    return 1 if rapporto["errori_struttura"] else 0


if __name__ == "__main__":
    sys.exit(main())
