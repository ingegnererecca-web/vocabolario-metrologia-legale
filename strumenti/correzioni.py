"""Le correzioni delle persone: dai pulsanti Giusta/Sbagliata della pagina alla rete.

Come funziona:
  - Nella pagina, sotto ogni definizione (e sotto ogni proposta della rete) ci sono i pulsanti
    "Giusta" e "Sbagliata". La pagina manda la correzione al ricevitore del sito
    (www.recca.info/vocabolario/correzione.php), senza aprire GitHub.
  - Ogni 10 minuti il flusso di lavoro .github/workflows/impara.yml chiama:
        python strumenti/correzioni.py --dal-sito URL
    che copia le correzioni nuove in dati/correzioni.jsonl e, se ce ne sono, fa partire la lezione della rete.
  - Restano valide anche le segnalazioni GitHub (correzioni.yml), che chiamano:
        python strumenti/correzioni.py --da-segnalazione titolo.txt corpo.txt autore
    che aggiunge una riga a dati/correzioni.jsonl (una correzione per riga, mai cancellate).
  - Al giro successivo la rete impara dalle correzioni (peso 8) e:
        python strumenti/correzioni.py --applica
    toglie dalle schede le definizioni segnate "sbagliata" e segna quelle "giusta" come confermate.

Titolo della segnalazione (lo compila la pagina):
    correzione | giusta|sbagliata | <id scheda o "proposta"> | <id fonte> | <riferimento>
Il corpo contiene il termine e il testo tra i marcatori [TERMINE] ... [/TERMINE] e [TESTO] ... [/TESTO].
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import urllib.request
from pathlib import Path

from comune import DATI, TERMINI, adesso, leggi_json, scrivi_json

CORREZIONI = DATI / "correzioni.jsonl"
SEGNALIBRO_SITO = DATI / "correzioni_sito.json"   # fino a quale riga del registro del sito si è già letto


def leggi_tutte() -> list[dict]:
    if not CORREZIONI.exists():
        return []
    out = []
    for r in CORREZIONI.read_text(encoding="utf-8").splitlines():
        r = r.strip()
        if r:
            try:
                out.append(json.loads(r))
            except json.JSONDecodeError:
                pass
    return out


def _tra(corpo: str, marcatore: str) -> str | None:
    m = re.search(rf"\[{marcatore}\](.*?)\[/{marcatore}\]", corpo, re.S)
    return re.sub(r"\s+", " ", m.group(1)).strip() if m else None


def da_segnalazione(titolo: str, corpo: str, autore: str, numero: int | None = None) -> dict | None:
    """Trasforma una segnalazione GitHub in una correzione. Restituisce None se il titolo non è una correzione."""
    parti = [p.strip() for p in titolo.split("|")]
    if len(parti) < 5 or parti[0].lower() != "correzione" or parti[1].lower() not in ("giusta", "sbagliata"):
        return None
    termine, testo = _tra(corpo, "TERMINE"), _tra(corpo, "TESTO")
    if not testo:
        return None
    nota = _tra(corpo, "NOTA")
    return {
        "quando": adesso(), "autore": autore, "segnalazione": numero,
        "esito": parti[1].lower(), "scheda": None if parti[2].lower() == "proposta" else parti[2],
        "fonte_id": parti[3], "riferimento": parti[4],
        "termine": termine, "testo": testo, "nota": nota or None,
    }


def registra(c: dict) -> bool:
    """Aggiunge la correzione se non c'è già una identica (stessa fonte, riferimento, esito, testo)."""
    for g in leggi_tutte():
        if (g.get("fonte_id"), g.get("riferimento"), g.get("esito"), g.get("testo")) == (c["fonte_id"], c["riferimento"], c["esito"], c["testo"]):
            return False
    CORREZIONI.parent.mkdir(parents=True, exist_ok=True)
    with CORREZIONI.open("a", encoding="utf-8") as f:
        f.write(json.dumps(c, ensure_ascii=False) + "\n")
    return True


def _valida_dal_sito(r: dict) -> dict | None:
    """Accetta solo correzioni ben formate dal registro del sito (stessa forma di quelle delle segnalazioni)."""
    if not isinstance(r, dict) or r.get("esito") not in ("giusta", "sbagliata"):
        return None
    fonte = str(r.get("fonte_id") or "")
    testo = re.sub(r"\s+", " ", str(r.get("testo") or "")).strip()
    if not re.fullmatch(r"[A-Za-z0-9._-]{1,120}", fonte) or not testo:
        return None
    scheda = r.get("scheda") or None
    if scheda is not None and not re.fullmatch(r"[A-Za-z0-9._-]{1,200}", str(scheda)):
        return None
    return {
        "quando": str(r.get("quando") or adesso()), "autore": str(r.get("autore") or "pagina")[:80],
        "segnalazione": None, "id_sito": str(r.get("id") or "")[:32] or None,
        "esito": r["esito"], "scheda": scheda, "fonte_id": fonte,
        "riferimento": re.sub(r"\s+", " ", str(r.get("riferimento") or "")).strip()[:200],
        "termine": re.sub(r"\s+", " ", str(r.get("termine") or "")).strip()[:400] or None,
        "testo": testo[:8000], "nota": None,
    }


def registra_dal_sito(righe: list[dict]) -> int:
    """Registra le correzioni lette dal sito, nell'ordine in cui sono arrivate (vale l'ultima parola).
    Salta solo quelle già registrate (stesso id del sito) e quelle mal formate."""
    gia = {g.get("id_sito") for g in leggi_tutte() if g.get("id_sito")}
    nuove = 0
    CORREZIONI.parent.mkdir(parents=True, exist_ok=True)
    with CORREZIONI.open("a", encoding="utf-8") as f:
        for r in righe:
            c = _valida_dal_sito(r)
            if not c or not c["id_sito"] or c["id_sito"] in gia:
                continue
            f.write(json.dumps(c, ensure_ascii=False) + "\n")
            if c["id_sito"]:
                gia.add(c["id_sito"])
            nuove += 1
    return nuove


def dal_sito(url: str) -> int:
    """Legge dal ricevitore del sito le correzioni dopo l'ultima già letta. Restituisce quante sono nuove."""
    segno = leggi_json(SEGNALIBRO_SITO) if SEGNALIBRO_SITO.exists() else {}
    dopo = int((segno or {}).get("letti", 0))
    def leggi(da: int) -> dict:
        req = urllib.request.Request(f"{url}?dopo={da}", headers={"User-Agent": "vocabolario-metrologia-legale/1.0 (lavoro automatico)", "Accept": "application/json"})
        with urllib.request.urlopen(req, timeout=60) as r:
            return json.loads(r.read().decode("utf-8"))
    j = leggi(dopo)
    if int(j.get("totale", 0)) < dopo:      # registro del sito ricominciato da capo: si rilegge tutto (gli id evitano i doppioni)
        dopo = 0
        j = leggi(0)
    nuove = registra_dal_sito(j.get("correzioni") or [])
    scrivi_json(SEGNALIBRO_SITO, {"letti": int(j.get("totale", 0)), "ultimo_controllo": adesso(), "url": url})
    return nuove


def applica() -> dict:
    """Ultima parola delle persone sulle schede: 'sbagliata' toglie la definizione, 'giusta' la conferma."""
    ultime: dict[tuple[str, str], dict] = {}
    for c in leggi_tutte():
        ultime[(c.get("fonte_id"), c.get("riferimento"))] = c   # vince la correzione più recente
    tolte = confermate = 0
    for percorso in sorted(TERMINI.glob("*.json")):
        s = leggi_json(percorso)
        nuove = []
        cambiata = False
        for d in s.get("definizioni", []):
            c = ultime.get((d.get("fonte_id"), d.get("riferimento")))
            if c and c["esito"] == "sbagliata":
                tolte += 1
                cambiata = True
                s.setdefault("storico", []).append({"quando": adesso(), "cosa": f"definizione da {d.get('fonte_id')} ({d.get('riferimento')}) tolta: segnata sbagliata da {c.get('autore')}"})
                continue
            if c and c["esito"] == "giusta" and not d.get("confermata_da"):
                d["confermata_da"] = {"autore": c.get("autore"), "quando": c.get("quando")}
                confermate += 1
                cambiata = True
            nuove.append(d)
        if cambiata:
            s["definizioni"] = nuove
            scrivi_json(percorso, s)
    return {"tolte": tolte, "confermate": confermate, "correzioni": len(ultime)}


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--da-segnalazione", nargs=3, metavar=("FILE_TITOLO", "FILE_CORPO", "AUTORE"))
    p.add_argument("--numero", type=int, default=None)
    p.add_argument("--applica", action="store_true")
    p.add_argument("--dal-sito", metavar="URL", help="legge le correzioni dal ricevitore del sito (correzione.php)")
    a = p.parse_args()
    if a.dal_sito:
        print(f"NUOVE={dal_sito(a.dal_sito)}")
    if a.da_segnalazione:
        titolo = Path(a.da_segnalazione[0]).read_text(encoding="utf-8").strip()
        corpo = Path(a.da_segnalazione[1]).read_text(encoding="utf-8")
        c = da_segnalazione(titolo, corpo, a.da_segnalazione[2], a.numero)
        if not c:
            print("NON_CORREZIONE")
            return 0
        print("REGISTRATA" if registra(c) else "GIA_PRESENTE")
    if a.applica:
        print(applica())
    return 0


if __name__ == "__main__":
    sys.exit(main())
