"""Funzioni comuni del Vocabolario mondiale di metrologia legale.

Regola d'oro (REGOLE.md, regole 4, 8 e 10): il testo verbatim si prende solo
copiandolo dal documento scaricato. Qui si normalizzano SOLO gli spazi e i
caratteri tipografici dei PDF (legature, a capo, sillabazione) per poter
CONFRONTARE i testi. Il testo salvato nelle schede non viene mai modificato.
"""
from __future__ import annotations

import hashlib
import json
import re
import unicodedata
from datetime import date, datetime, timezone
from pathlib import Path

RADICE = Path(__file__).resolve().parent.parent
DATI = RADICE / "dati"
TERMINI = DATI / "termini"
CANDIDATI = DATI / "candidati"
CACHE = DATI / "cache"
FONTI_FILE = DATI / "fonti.json"
REGISTRO_SCARICAMENTI = CACHE / "registro_scaricamenti.json"
SITO = RADICE / "sito"

STATO_VERIFICATO = "verificato"
STATO_DA_VERIFICARE = "da verificare"


def oggi() -> str:
    return date.today().isoformat()


def adesso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def leggi_json(percorso: Path, default=None):
    if not percorso.exists():
        return default
    return json.loads(percorso.read_text(encoding="utf-8"))


def scrivi_json(percorso: Path, dati) -> None:
    percorso.parent.mkdir(parents=True, exist_ok=True)
    percorso.write_text(json.dumps(dati, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def impronta(contenuto: bytes) -> str:
    return hashlib.sha256(contenuto).hexdigest()


def carica_fonti() -> dict[str, dict]:
    """Registro a mano (dati/fonti.json) più fonti scoperte dal programma (dati/fonti_scoperte.json)."""
    fonti = {f["id"]: f for f in leggi_json(FONTI_FILE, {"fonti": []})["fonti"]}
    for f in leggi_json(DATI / "fonti_scoperte.json", {"fonti": []})["fonti"]:
        fonti.setdefault(f["id"], f)
    return fonti


def file_cache(id_fonte: str, formato: str) -> Path:
    return CACHE / f"{id_fonte}.{formato}"


def file_testo(id_fonte: str) -> Path:
    return CACHE / f"{id_fonte}.txt"


_TRATTINI = "­"  # trattino morbido dei PDF


def rimetti_segni(t: str) -> str:
    """Segni che un singolo documento scrive con caratteri che nessun altro programma sa mostrare."""
    t = t.replace("\uf7c6", "ȳ")  # OIML R 59-1: y con la linea sopra (media), scritta con un carattere privato del font
    return re.sub(r"(\(OIML V 2-200, \d\.)𝑞𝑞\ufffd(\d+\))", r"\1\2", t)  # OIML R 126-1: pezzo della formula della riga sopra


def normalizza_per_confronto(testo: str) -> str:
    """Rende confrontabili due testi senza cambiarne le parole.

    - NFKC: trasforma le legature tipografiche (ﬁ -> fi) e gli spazi speciali;
    - toglie il trattino morbido e la sillabazione a fine riga ("misu-\\nra" -> "misura");
    - riduce ogni sequenza di spazi e a capo a un solo spazio.
    Lettere, numeri, punteggiatura e virgolette restano identici.
    """
    t = unicodedata.normalize("NFKC", rimetti_segni(testo))
    t = t.replace(_TRATTINI, "")
    t = re.sub(r"\[\[PAGINA \d+\]\]|\[\[COLONNA DESTRA\]\]|\[\[VOCE\]\]", " ", t)  # segni di pagina e colonna del lettore, non parole del documento
    t = re.sub(r"(\w)-\s*\n\s*(\w)", r"\1\2", t)
    t = re.sub(r"([a-zà-ÿ])- ([a-zà-ÿ])", r"\1\2", t)  # sillaba spezzata già portata su una riga ("de- finito")
    t = re.sub(r"\s+", " ", t)
    return t.strip()


def solo_lettere_e_segni(testo_normalizzato: str) -> str:
    """Secondo confronto: via gli spazi, i trattini di fine riga e i numeri di capoverso a quattro livelli («2.6.1.1»,
    OIML D 2). Così «(Q2)» scritto nel documento con il 2 in basso, su un'altra riga, si riconosce. Le parole restano le stesse."""
    return re.sub(r"\s+|-", "", re.sub(r"(?<![\d.])\d+(?:\.\d+){3}(?![\d.])", "", testo_normalizzato))


def senza_accenti(testo: str) -> str:
    t = unicodedata.normalize("NFKD", testo)
    return "".join(c for c in t if not unicodedata.combining(c)).lower()


def slug(testo: str) -> str:
    s = senza_accenti(testo)
    s = re.sub(r"[^a-z0-9]+", "-", s).strip("-")
    return s[:80] or "termine"
