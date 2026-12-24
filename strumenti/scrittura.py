"""Regola 42: i testi della redazione (significato, scopo, importanza, esempi) sono scritti in italiano semplice e chiaro.

Segnala, senza correggere e senza fermare il giro:
  - frasi troppo lunghe (più di LIMITE_PAROLE parole);
  - abbreviazioni vaghe («ecc.», «e/o»);
  - virgolette diverse da quelle basse («»);
  - lineette al posto della virgola o dei due punti.
Non legge le definizioni ufficiali né le traduzioni: quelle non si toccano (regola 4).

Uso: python strumenti/scrittura.py [--controlla]   (con --controlla esce con 1 se trova qualcosa)
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from comune import DATI  # noqa: E402

LIMITE_PAROLE = 28
CAMPI = ("significato_semplice", "scopo", "importanza")
_FINE_FRASE = re.compile(r"(?<=[.!?:;])\s+")
_DIFETTI = (
    ("abbreviazione vaga", re.compile(r"\becc\b|\be/o\b", re.I)),
    ("virgolette da cambiare in «»", re.compile(r"[\"“”]")),
    ("lineetta", re.compile(r"—|\s–\s")),
)


def difetti(testo: str) -> list[str]:
    """Elenca i difetti di scrittura di un testo della redazione."""
    trovati = [nome for nome, schema in _DIFETTI if schema.search(testo)]
    lunga = max((len(f.split()) for f in _FINE_FRASE.split(testo)), default=0)
    if lunga > LIMITE_PAROLE:
        trovati.append(f"frase di {lunga} parole")
    return trovati


def spiegazioni(scheda: dict):
    for campo in CAMPI:
        v = scheda.get(campo)
        if isinstance(v, dict) and v.get("testo"):
            yield campo, v["testo"]
    esempi = scheda.get("esempi")
    if isinstance(esempi, dict):
        for testo in esempi.get("voci") or []:
            yield "esempi", testo


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--controlla", action="store_true")
    ap.add_argument("--cartella", default=str(DATI / "termini"))
    a = ap.parse_args()
    n = 0
    for p in sorted(Path(a.cartella).glob("*.json")):
        for campo, testo in spiegazioni(json.loads(p.read_text(encoding="utf-8"))):
            for d in difetti(testo):
                print(f"!!   {p.stem} [{campo}]: {d}")
                n += 1
    print(f"{n} difetti di scrittura nei testi della redazione")
    return 1 if (a.controlla and n) else 0


if __name__ == "__main__":
    raise SystemExit(main())
