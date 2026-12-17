"""Regola 34: le spiegazioni della redazione (significato, scopo, importanza, termine tradotto) usano solo
termini definiti nel vocabolario, nel senso della loro definizione.

Il file dati/lessico_redazione.json elenca le parole da non usare e il termine del vocabolario che le sostituisce
(con il riferimento VIM/VIML). Questo programma:
  --controlla   elenca le schede che usano ancora parole da evitare (esce con 1 se ce ne sono)
  --correggi    le sostituisce nei soli testi della redazione e lo annota nello storico della scheda
Non tocca mai le definizioni ufficiali né le traduzioni delle fonti (regola 10 e 31).
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from comune import DATI, adesso  # noqa: E402

LESSICO = DATI / "lessico_redazione.json"
CAMPI = ("termine_tradotto", "significato_semplice", "scopo", "importanza")


def carica_lessico() -> dict:
    return json.loads(LESSICO.read_text(encoding="utf-8"))


def _schema(parola: str) -> re.Pattern:
    return re.compile(r"(?<![\w’'])" + re.escape(parola) + r"(?![\w])", re.I)


def _stessa_maiuscola(originale: str, nuovo: str) -> str:
    return nuovo[0].upper() + nuovo[1:] if originale[:1].isupper() else nuovo


def correggi_testo(testo: str, lessico: dict) -> tuple[str, list[str]]:
    """Applica le sostituzioni (le più lunghe prima) e dice quali ha fatto."""
    fatte = []
    for voce in sorted(lessico["sostituzioni"], key=lambda v: -len(v["evita"])):
        sch = _schema(voce["evita"])
        if sch.search(testo):
            testo = sch.sub(lambda m: _stessa_maiuscola(m.group(0), voce["usa"]), testo)
            fatte.append(f"{voce['evita']} → {voce['usa']}")
    return testo, fatte


def _testi_redazione(scheda: dict):
    for campo in CAMPI:
        v = scheda.get(campo)
        if isinstance(v, dict) and v.get("testo") and str(v.get("autore", "")).startswith("redazione"):
            yield campo, v


def controlla(cartella: Path, lessico: dict) -> list[tuple[str, str, str]]:
    problemi = []
    for p in sorted(cartella.glob("*.json")):
        s = json.loads(p.read_text(encoding="utf-8"))
        for campo, v in _testi_redazione(s):
            for voce in lessico["sostituzioni"]:
                if _schema(voce["evita"]).search(v["testo"]):
                    problemi.append((p.stem, campo, voce["evita"]))
        es = s.get("esempi")
        if isinstance(es, dict):  # esempi della redazione: stesse parole del vocabolario (regola 34)
            for testo in es.get("voci") or []:
                for voce in lessico["sostituzioni"]:
                    if _schema(voce["evita"]).search(testo):
                        problemi.append((p.stem, "esempi", voce["evita"]))
    return problemi


def correggi(cartella: Path, lessico: dict) -> int:
    n = 0
    for p in sorted(cartella.glob("*.json")):
        s = json.loads(p.read_text(encoding="utf-8"))
        note = []
        for campo, v in _testi_redazione(s):
            nuovo, fatte = correggi_testo(v["testo"], lessico)
            if fatte:
                v["testo"] = nuovo
                note.extend(fatte)
        if note:
            s.setdefault("storico", []).append({"quando": adesso(), "cosa": "regola 34, lessico del vocabolario: " + "; ".join(sorted(set(note)))})
            p.write_text(json.dumps(s, ensure_ascii=False, indent=2), encoding="utf-8")
            n += 1
    return n


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--controlla", action="store_true")
    ap.add_argument("--correggi", action="store_true")
    ap.add_argument("--cartella", default=str(DATI / "termini"))
    a = ap.parse_args()
    lessico = carica_lessico()
    cartella = Path(a.cartella)
    if a.correggi:
        print(f"{correggi(cartella, lessico)} schede corrette")
    problemi = controlla(cartella, lessico)
    for scheda, campo, parola in problemi:
        print(f"!!   {scheda} [{campo}]: usa «{parola}»")
    print(f"{len(problemi)} testi della redazione con parole da evitare")
    return 1 if (a.controlla and problemi) else 0


if __name__ == "__main__":
    raise SystemExit(main())
