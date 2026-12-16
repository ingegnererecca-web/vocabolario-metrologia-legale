"""Trova le incongruenze tra le definizioni ufficiali dello stesso termine (regola 21).

Uso:  python strumenti/incongruenze.py

Per ogni scheda con almeno due definizioni confronta i testi (in italiano: testo
ufficiale o traduzione) e segnala:
  - "diversa":   le due definizioni condividono poche parole (sotto il 40 %);
  - "parziale":  condividono una parte (40-85 %): stesso concetto, condizioni diverse;
  - "uguale":    testi praticamente identici (sopre l'85 %).
Riporta anche le parole che compaiono solo in una delle due.
Il risultato va in dati/incongruenze.json e nella scheda (campo 'incongruenze_rilevate').
Il programma SEGNALA; la spiegazione in parole semplici la scrive una persona
nel campo 'differenze_tra_fonti' (regola 12).
"""
from __future__ import annotations

import re
import sys
from difflib import SequenceMatcher
from itertools import combinations

from comune import DATI, TERMINI, adesso, carica_fonti, leggi_json, scrivi_json, senza_accenti

VUOTE = set("""a ad al alla alle allo ai agli con da dal dalla dalle dallo dai dagli de del della delle dello dei degli di e ed
il la le lo i gli un una uno in nel nella nelle nello nei negli o od per su sul sulla sulle sullo sui sugli che chi cui
non si se è sono come più anche ogni tra fra the of a an and or to in on for by with is are be as at that this which
le les la de des du un une et ou à au aux en pour par sur est sont que qui""".split())


def parole(testo: str) -> list[str]:
    return [p for p in re.findall(r"[a-zàèéìòù0-9]+", senza_accenti(testo)) if p not in VUOTE and len(p) > 2]


def testo_italiano(d: dict) -> str | None:
    if d.get("testo_ufficiale_italiano"):
        return d.get("testo_verbatim")
    t = d.get("traduzione_italiana") or {}
    return t.get("testo")


RIMANDO = re.compile(r"(quale|come) definit[oa] (al|all'|nell'|dall')|di cui all'articolo|ai sensi dell'articolo|as defined in|au sens de l'article", re.I)


def confronta(a: str, b: str) -> dict:
    if RIMANDO.search(a) or RIMANDO.search(b):
        # Una delle due non definisce: rimanda alla definizione dell'altra fonte. Non è un'incongruenza.
        return {"somiglianza": None, "esito": "rimando", "solo_nella_prima": [], "solo_nella_seconda": []}
    pa, pb = parole(a), parole(b)
    sa, sb = set(pa), set(pb)
    comuni = len(sa & sb)
    jaccard = comuni / len(sa | sb) if (sa | sb) else 1.0
    sequenza = SequenceMatcher(None, pa, pb).ratio()
    somiglianza = round((jaccard + sequenza) / 2, 3)
    esito = "uguale" if somiglianza > 0.85 else "parziale" if somiglianza >= 0.40 else "diversa"
    return {"somiglianza": somiglianza, "esito": esito,
            "solo_nella_prima": sorted(sa - sb)[:25], "solo_nella_seconda": sorted(sb - sa)[:25]}


def main() -> int:
    fonti = carica_fonti()
    rapporto = {"quando": adesso(), "termini_con_piu_fonti": 0, "confronti": [], "non_confrontabili": []}
    for percorso in sorted(TERMINI.glob("*.json")):
        s = leggi_json(percorso)
        defs = s.get("definizioni", [])
        if len(defs) < 2:
            continue
        rapporto["termini_con_piu_fonti"] += 1
        trovate = []
        for d1, d2 in combinations(defs, 2):
            t1, t2 = testo_italiano(d1), testo_italiano(d2)
            etichetta = f"{s['id']}: {d1['fonte_id']} ({d1['riferimento']}) <-> {d2['fonte_id']} ({d2['riferimento']})"
            if not t1 or not t2:
                rapporto["non_confrontabili"].append(etichetta + " – manca il testo o la traduzione")
                continue
            c = confronta(t1, t2)
            c.update(termine=s["id"], fonte_1=d1["fonte_id"], riferimento_1=d1["riferimento"],
                     fonte_2=d2["fonte_id"], riferimento_2=d2["riferimento"],
                     categoria_1=fonti.get(d1["fonte_id"], {}).get("categoria"),
                     categoria_2=fonti.get(d2["fonte_id"], {}).get("categoria"),
                     verificate=d1.get("stato") == "verificato" and d2.get("stato") == "verificato")
            rapporto["confronti"].append(c)
            trovate.append(c)
        s["incongruenze_rilevate"] = {"quando": adesso(), "confronti": trovate} if trovate else None
        if trovate and any(c["esito"] != "uguale" for c in trovate) and not (s.get("differenze_tra_fonti") or {}).get("testo"):
            s.setdefault("storico", []).append({"quando": adesso(), "cosa": "incongruenza tra fonti rilevata: scrivere 'differenze_tra_fonti' (regola 12)"})
        scrivi_json(percorso, s)
    scrivi_json(DATI / "incongruenze.json", rapporto)
    diverse = [c for c in rapporto["confronti"] if c["esito"] == "diversa"]
    parziali = [c for c in rapporto["confronti"] if c["esito"] == "parziale"]
    print(f"Termini con più fonti: {rapporto['termini_con_piu_fonti']}  Confronti: {len(rapporto['confronti'])}  "
          f"Diverse: {len(diverse)}  Parziali: {len(parziali)}  Non confrontabili: {len(rapporto['non_confrontabili'])}")
    for c in diverse + parziali:
        print(f"  [{c['esito']} {c['somiglianza']}] {c['termine']}: {c['fonte_1']} vs {c['fonte_2']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
