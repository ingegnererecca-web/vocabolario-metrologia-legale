"""Prepara i dati per la pagina web (sito/vocabolario.js e sito/vocabolario.json).

Uso:  python strumenti/costruisci_sito.py [--solo-approvate]

- Ordina le definizioni di ogni termine secondo la precedenza delle fonti (regola 11).
- Rispetta i diritti (regola 13): se il campo 'diritti' della fonte non inizia con
  'libero' o 'permesso', la pagina mostra riferimento e collegamento ma non il testo.
- Con --solo-approvate pubblica solo le schede approvate da una persona (regola 18).
"""
from __future__ import annotations

import argparse
import json
import re
import sys

from comune import DATI, FONTI_FILE, SITO, TERMINI, adesso, carica_fonti, leggi_json, scrivi_json


_NOMI_PROPRI = {"Unioncamere", "Scia", "MeV", "OIML", "SI", "CE", "UE", "WELMEC"}


def testo_pubblicabile(fonte: dict) -> bool:
    """Si pubblica il testo salvo divieto espresso. Per le fonti non libere (OIML, JCGM, WELMEC) la
    definizione è una breve citazione a scopo di documentazione e studio, con la fonte indicata
    (art. 70 della legge 22 aprile 1941, n. 633): la pagina lo dice accanto al testo."""
    return not str(fonte.get("diritti", "")).lower().startswith(("vietato", "riservato", "non pubblicare"))


def avviso_citazione(fonte: dict) -> str | None:
    d = str(fonte.get("diritti", "")).lower()
    if d.startswith(("libero", "permesso")):
        return None
    return (f"Breve citazione a scopo di documentazione e studio, con indicazione della fonte (art. 70 legge 633/1941). "
            f"Il testo appartiene a {fonte.get('ente', 'l\'ente che lo ha pubblicato')}: per l'uso integrale si consulti il documento originale al collegamento.")


def _chiave_testo(testo: str) -> str:
    return re.sub(r"[^a-z0-9àèéìòù]+", "", (testo or "").lower())


def raggruppa_identiche(definizioni: list[dict]) -> list[dict]:
    """Più fonti con lo stesso testo parola per parola (per esempio OIML R 51 e R 107, che si copiano
    le definizioni a vicenda) si mostrano una volta sola, con l'elenco delle altre fonti identiche:
    ogni fonte resta citata e verificabile, ma la scheda non sembra avere doppioni."""
    viste: dict[str, dict] = {}
    uscita = []
    for d in definizioni:
        k = _chiave_testo(d.get("testo_verbatim"))
        if k and len(k) > 20 and k in viste:
            viste[k].setdefault("fonti_identiche", []).append({
                "fonte_id": d.get("fonte_id"), "riferimento": d.get("riferimento"), "pagina": d.get("pagina"),
                "stato": d.get("stato"), "verifica": d.get("verifica"), "estratto_fonte": d.get("estratto_fonte")})
            continue
        if k:
            viste[k] = d
        uscita.append(d)
    return uscita


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--solo-approvate", action="store_true")
    a = p.parse_args()

    registro = leggi_json(FONTI_FILE)
    fonti = carica_fonti()
    ordine = {c: i for i, c in enumerate(registro.get("ordine_precedenza", []))}

    # Controllo di qualità: le voci che non sono termini (titoli di paragrafo, tabelle di simboli…) non si pubblicano.
    non_termini = {x["id"] for x in leggi_json(DATI / "qualita_non_termini.json", {}).get("non_termini", [])}
    schede = []
    for percorso in sorted(TERMINI.glob("*.json")):
        s = leggi_json(percorso)
        if s.get("id") in non_termini:
            continue
        if a.solo_approvate and not s.get("approvata_da"):
            continue
        definizioni = []
        for d in s.get("definizioni", []):
            f = fonti.get(d.get("fonte_id"), {})
            d = dict(d)
            if testo_pubblicabile(f) and avviso_citazione(f):
                d["citazione"] = avviso_citazione(f)
            if not testo_pubblicabile(f):
                d["testo_verbatim"] = None
                d["testo_nascosto_motivo"] = "Testo protetto da diritto d'autore: consultare la fonte al collegamento indicato."
                if d.get("traduzione_italiana"):  # anche la traduzione deriva dal testo protetto
                    d["traduzione_italiana"] = dict(d["traduzione_italiana"], testo=None)
            definizioni.append(d)
        definizioni.sort(key=lambda d: ordine.get(fonti.get(d.get("fonte_id"), {}).get("categoria"), 99))
        definizioni = raggruppa_identiche(definizioni)
        if not definizioni:
            # Regola 1: entra solo un termine con una definizione di una fonte. Una scheda rimasta senza
            # definizioni (voce non più letta, nome cambiato) non si pubblica; il file resta e si riaggancia.
            continue
        s = dict(s, definizioni=definizioni)
        tt = s.get("termine_tradotto") or {}
        if re.match(r"^[A-ZÀ-Ý][a-zà-ÿ]", tt.get("testo") or "") and tt["testo"].split()[0] not in _NOMI_PROPRI:
            # nome italiano tradotto: iniziale minuscola come nei vocabolari («Contatore del gas» -> «contatore del gas»);
            # il nome originale della fonte resta com'è in termini_altre_lingue
            s["termine_tradotto"] = dict(tt, testo=tt["testo"][0].lower() + tt["testo"][1:])
        s.pop("storico", None)
        schede.append(s)

    rete = leggi_json(DATI / "rete" / "rete.json", {})
    proposte = leggi_json(DATI / "rete" / "proposte.json", {"proposte": []})
    proposte["proposte"] = [p for p in proposte.get("proposte", []) if testo_pubblicabile(fonti.get(p.get("fonte_id"), {}))][:200]
    archivio = leggi_json(DATI / "archivio.json", {})
    uscita = {"generato_il": adesso(), "fonti": fonti, "schede": schede, "rete": rete, "proposte": proposte,
              "archivio": {k: {x: v.get(x) for x in ("sha256", "quando", "url_prova", "formato", "byte", "caricato")} for k, v in archivio.items() if v.get("caricato")}}
    scrivi_json(SITO / "vocabolario.json", uscita)
    (SITO / "vocabolario.js").write_text(
        "window.VOCABOLARIO = " + json.dumps(uscita, ensure_ascii=False) + ";\n", encoding="utf-8")
    print(f"Pagina aggiornata: {len(schede)} schede, {len(fonti)} fonti")
    return 0


if __name__ == "__main__":
    sys.exit(main())
