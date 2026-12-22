"""Prepara i file leggeri che la pagina scarica davvero (22/12/2026).

Prima la pagina scaricava vocabolario.js (27 MB) e, subito dopo, vocabolario.json dal ramo dei dati (36 MB),
e mostrava i termini solo alla fine. Qui, a giro finito, da sito/vocabolario.json (completo, resta sul ramo
per i controlli) nascono:
  sito/vocabolario.js   solo ciò che la pagina mostra: nessun testo ufficiale, traduzione o fonte viene tolto;
                        si tolgono i campi interni e l'estratto in testo dove c'è già il ritaglio del documento;
  sito/confronti.js     il confronto parola per parola tra le fonti, scaricato solo quando si apre quel pannello;
  sito/versione.json    la data dei dati: con questa la pagina capisce se esiste una versione più nuova.

Uso:  python strumenti/alleggerisci.py
"""
from __future__ import annotations

import json
import sys

from comune import SITO, leggi_json

CAMPI_FONTE = ("ente", "titolo", "edizione", "categoria", "lingua_originale", "testo_ufficiale_italiano", "url", "formato", "in_vigore")
CAMPI_SCHEDA_TOLTI = ("storico", "approvata_da", "incongruenze_rilevate")
CAMPI_DEFINIZIONE_TOLTI = ("estratto_automaticamente", "da_controllare_a_vista", "verifica", "citazione", "estratto_fonte")
NOVITA_IN_PAGINA = 10


def _senza_vuoti(d: dict) -> dict:
    return {k: v for k, v in d.items() if v not in (None, "", [], {})}


def _definizione(d: dict, fonti: dict) -> dict:
    x = _senza_vuoti({k: v for k, v in d.items() if k not in CAMPI_DEFINIZIONE_TOLTI})
    x["testo_verbatim"] = d.get("testo_verbatim")
    if d.get("citazione"):
        fonti[d["fonte_id"]]["citazione"] = d["citazione"]  # uguale per tutte le definizioni della fonte: si scrive una volta
    if d.get("estratto_fonte") and not (d.get("ritaglio") or {}).get("img"):
        x["estratto_fonte"] = {k: d["estratto_fonte"].get(k) for k in ("prima", "definizione", "dopo")}
        x["impronta"] = ((d.get("verifica") or {}).get("sha256_documento") or "")[:12]
    if d.get("giudizio_rete"):
        x["giudizio_rete"] = {k: d["giudizio_rete"].get(k) for k in ("fiducia", "dubbio")}
    if d.get("fonti_identiche"):
        x["fonti_identiche"] = [_senza_vuoti({k: f.get(k) for k in ("fonte_id", "riferimento", "pagina", "stato")}) for f in d["fonti_identiche"]]
    return x


def alleggerisci(v: dict) -> tuple[dict, dict]:
    fonti = {k: _senza_vuoti({c: f.get(c) for c in CAMPI_FONTE}) for k, f in v["fonti"].items()}
    confronti, schede = {}, []
    for s in v["schede"]:
        x = {k: y for k, y in s.items() if k not in CAMPI_SCHEDA_TOLTI and y not in (None, "", [], {})}
        x["termine"] = s.get("termine")
        x["definizioni"] = [_definizione(d, fonti) for d in s.get("definizioni", [])]
        inc = (s.get("incongruenze_rilevate") or {}).get("confronti") or []
        if inc:
            confronti[s["id"]] = [_senza_vuoti(c) for c in inc]
            x["confronti"] = {"quanti": len(inc), "diversi": sum(c.get("esito") != "uguale" for c in inc)}
        schede.append(x)
    leggero = {**{k: y for k, y in v.items() if k not in ("fonti", "schede", "novita")},
               "fonti": fonti, "schede": schede, "novita": (v.get("novita") or [])[:NOVITA_IN_PAGINA]}
    return leggero, confronti


def _compatto(dato) -> str:
    return json.dumps(dato, ensure_ascii=False, separators=(",", ":"))


def main() -> int:
    v = leggi_json(SITO / "vocabolario.json")
    if not v:
        print("vocabolario.json mancante: niente da alleggerire")
        return 1
    leggero, confronti = alleggerisci(v)
    (SITO / "vocabolario.js").write_text("window.VOCABOLARIO = " + _compatto(leggero) + ";\n", encoding="utf-8")
    (SITO / "confronti.js").write_text("window.CONFRONTI = " + _compatto({"generato_il": v.get("generato_il"), "schede": confronti}) + ";\n", encoding="utf-8")
    (SITO / "versione.json").write_text(_compatto({"generato_il": v.get("generato_il")}) + "\n", encoding="utf-8")
    for nome in ("vocabolario.json", "vocabolario.js", "confronti.js"):
        print(f"{nome}: {(SITO / nome).stat().st_size / 1e6:.1f} MB")
    return 0


if __name__ == "__main__":
    sys.exit(main())
