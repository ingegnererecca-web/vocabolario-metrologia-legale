"""Controllo di copertura: nessun termine definito deve mancare (richiesta di Maurizio del 17/12/2026, ore 20:49).

Per ogni fonte scaricata confronta quello che legge il lettore registrato con quello che troverebbe una
lettura "larga" (tutti i lettori e tutti gli stili, applicati allo stesso testo). Ogni termine che la lettura
larga trova e il lettore registrato no viene segnalato in dati/rapporto_copertura.json, con il numero di
voci e qualche esempio, così si vede subito dove il programma ha un buco. Il controllo non aggiunge nulla da
solo al vocabolario: le voci "in più" vanno guardate e poi il lettore della fonte si corregge.

Uso:  python strumenti/copertura.py            scrive il rapporto e stampa le fonti con buchi
      python strumenti/copertura.py --soglia 3  segnala solo le fonti con almeno 3 termini in più
"""
from __future__ import annotations

import argparse
import re
import sys

from comune import DATI, adesso, carica_fonti, file_testo, scrivi_json
from estrai import (ESTRATTORI, _STILI, _STILI_SU_RICHIESTA, _TITOLI_DEFINIZIONI, _frammento_di_frase, definizione_chiara,
                    definizioni_generiche, ritaglia, sembra_un_termine)

RAPPORTO = DATI / "rapporto_copertura.json"
_TERMINOLOGIA = re.compile(r"(?im)^\s*(?:\d{1,2}\s+)?(?:Terminology|Terms and definitions|Definitions|Begriffsbestimmungen|Definizioni|D[ée]finitions)\s*$")


def _norma(termine: str) -> str:
    return re.sub(r"[^a-z0-9àèéìòù]+", " ", (termine or "").lower()).strip()


def lettura_larga(testo: str, fonte: dict) -> dict[str, dict]:
    """Tutto quello che un lettore qualsiasi troverebbe nel testo, per termine normalizzato."""
    trovate: dict[str, dict] = {}

    def aggiungi(voci, nome):
        for v in voci:
            termine = v.get("termine") or ""
            # la lettura larga è volutamente rumorosa: si tengono solo le voci con un termine vero e una definizione chiara
            if not definizione_chiara(v) or not sembra_un_termine(termine) or _frammento_di_frase(termine) or len(termine.split()) > 6:
                continue
            if re.search(r"\d\.\d", termine) or termine[:1].isdigit():
                continue  # "9.4.5 Immunity…", "1.2 The SI units are": numeri di paragrafo, non termini
            k = _norma(v.get("termine"))
            if k and k not in trovate:
                trovate[k] = {"termine": v.get("termine"), "lettore": nome, "riferimento": v.get("riferimento"),
                              "testo": (v.get("testo_verbatim") or "")[:160]}

    for nome, lettore in ESTRATTORI.items():
        if nome in ("definizioni_generiche",):
            continue
        try:
            aggiungi(lettore(testo, fonte), nome)
        except Exception:  # un lettore che si rompe su un testo non suo non deve fermare il controllo
            pass
    for stile in list(_STILI) + list(_STILI_SU_RICHIESTA):
        try:
            aggiungi(definizioni_generiche(testo, {**fonte, "stile": stile, "sezione_intera": False}), f"generiche/{stile}")
        except Exception:
            pass
    return trovate


def controlla_fonte(id_fonte: str, fonte: dict) -> dict | None:
    f = file_testo(id_fonte)
    if not f.exists():
        return None
    testo = f.read_text(encoding="utf-8")
    esito = {"fonte": id_fonte, "titolo": fonte.get("titolo"), "estrattore": fonte.get("estrattore"), "avvisi": []}
    rit = fonte.get("ritaglio")
    if rit:
        tagliato = ritaglia(testo, rit)
        if tagliato is None:
            esito["avvisi"].append("ritaglio dell'atto non riuscito: nessuna estrazione")
        else:
            testo = tagliato
    lettore = ESTRATTORI.get(fonte.get("estrattore") or "")
    estratte = [v for v in lettore(testo, fonte)] if lettore else []
    estratte = [v for v in estratte if definizione_chiara(v)]
    chiavi = {_norma(v.get("termine")) for v in estratte}
    larga = lettura_larga(testo, fonte)
    # un termine già letto in forma più lunga ("maximum permissible error (of a measuring instrument)") non è un buco
    in_piu = [v for k, v in larga.items() if k not in chiavi and not any(k in c or c in k for c in chiavi if len(k) > 5 and len(c) > 5)]
    esito.update(estratte=len(estratte), possibili_in_piu=len(in_piu),
                 esempi_in_piu=[{"termine": v["termine"], "lettore": v["lettore"], "riferimento": v["riferimento"], "testo": v["testo"]} for v in in_piu[:12]])
    if not lettore:
        esito["avvisi"].append("nessun lettore indicato per questa fonte")
    if not estratte and (_TERMINOLOGIA.search(testo) or _TITOLI_DEFINIZIONI.search(testo)):
        esito["avvisi"].append("il documento ha un capitolo di definizioni ma il lettore non ha letto nulla")
    return esito


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--soglia", type=int, default=1)
    ap.add_argument("--solo", nargs="*", help="controlla solo queste fonti")
    a = ap.parse_args()
    esiti = []
    for id_fonte, fonte in carica_fonti().items():
        if a.solo and id_fonte not in a.solo:
            continue
        e = controlla_fonte(id_fonte, fonte)
        if e:
            esiti.append(e)
    esiti.sort(key=lambda e: (-e["possibili_in_piu"], e["fonte"]))
    con_buchi = [e for e in esiti if e["possibili_in_piu"] >= a.soglia or e["avvisi"]]
    scrivi_json(RAPPORTO, {"controllato_il": adesso(), "fonti_controllate": len(esiti), "fonti_con_segnalazioni": len(con_buchi), "fonti": esiti})
    print(f"Copertura: {len(esiti)} fonti controllate, {len(con_buchi)} con segnalazioni")
    for e in con_buchi:
        print(f"{e['possibili_in_piu']:4d} in più / {e['estratte']:4d} lette  {e['fonte']}  {'; '.join(e['avvisi'])}")
        for x in e["esempi_in_piu"][:4]:
            print(f"        + {x['termine']!r} [{x['lettore']}] {x['testo'][:80]!r}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
