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
import sys

from comune import DATI, FONTI_FILE, SITO, TERMINI, adesso, carica_fonti, leggi_json, scrivi_json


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


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--solo-approvate", action="store_true")
    a = p.parse_args()

    registro = leggi_json(FONTI_FILE)
    fonti = carica_fonti()
    ordine = {c: i for i, c in enumerate(registro.get("ordine_precedenza", []))}

    schede = []
    for percorso in sorted(TERMINI.glob("*.json")):
        s = leggi_json(percorso)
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
        s = dict(s, definizioni=definizioni)
        s.pop("storico", None)
        schede.append(s)

    rete = leggi_json(DATI / "rete" / "rete.json", {})
    proposte = leggi_json(DATI / "rete" / "proposte.json", {"proposte": []})
    proposte["proposte"] = [p for p in proposte.get("proposte", []) if testo_pubblicabile(fonti.get(p.get("fonte_id"), {}))][:200]
    uscita = {"generato_il": adesso(), "fonti": fonti, "schede": schede, "rete": rete, "proposte": proposte}
    scrivi_json(SITO / "vocabolario.json", uscita)
    (SITO / "vocabolario.js").write_text(
        "window.VOCABOLARIO = " + json.dumps(uscita, ensure_ascii=False) + ";\n", encoding="utf-8")
    print(f"Pagina aggiornata: {len(schede)} schede, {len(fonti)} fonti")
    return 0


if __name__ == "__main__":
    sys.exit(main())
