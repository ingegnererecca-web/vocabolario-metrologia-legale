"""Verificatore indipendente del vocabolario (regola 41).

Non usa NESSUN altro modulo di questo repository e non usa la stessa libreria per leggere i PDF:
  - il vocabolario legge i PDF con pdfplumber e le pagine web con BeautifulSoup;
  - questo programma li rilegge con Poppler (comando pdftotext, tre modi di lettura) e con il lettore
    di pagine web della libreria di base di Python.
Se due programmi diversi leggono la stessa frase nello stesso documento archiviato, la frase c'è davvero.

Controlla, per ogni scheda pubblicata:
  1. prova        la copia archiviata della fonte ha l'impronta SHA-256 scritta nell'archivio
  2. parole       la definizione è nella prova parola per parola
  3. pulizia      niente simboli illeggibili, parole incollate, intestazioni di pagina, titoli o voci seguenti in coda
  4. italiano     ogni testo e ogni nome straniero ha la traduzione con l'etichetta "non ufficiale"
  5. spiegazioni  significato, scopo, importanza, esempi, sempre con la loro etichetta
  6. fonte        ogni definizione ha riferimento, collegamento alla fonte e collegamento alla prova
  7. pagina       nessun riferimento a Claude né a GitHub nei testi visibili (capitolo 6 delle istruzioni)

Uso: python strumenti/verificatore_indipendente.py [--vocabolario F] [--archivio F] [--prove CARTELLA] [--rapporto F]
Esce con 1 se una prova ha l'impronta sbagliata, una definizione non è nella prova o la pagina ha parole vietate.
"""
from __future__ import annotations

import argparse
import collections
import datetime
import hashlib
import html.parser
import json
import pathlib
import re
import subprocess
import sys
import unicodedata
from concurrent.futures import ThreadPoolExecutor

RADICE = pathlib.Path(__file__).resolve().parent.parent
BLOCCANTI = ("impronta_sbagliata", "parole_diverse", "parole_vietate")


# ---------- lettura delle prove ----------
class _SoloTesto(html.parser.HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.pezzi, self.salta = [], 0

    def handle_starttag(self, tag, attrs):
        if tag in ("script", "style"):
            self.salta += 1

    def handle_endtag(self, tag):
        if tag in ("script", "style") and self.salta:
            self.salta -= 1

    def handle_data(self, dati):
        if not self.salta:
            self.pezzi.append(dati)


def testo_html(dati: bytes) -> str:
    m = re.search(rb"charset=[\"']?([\w-]+)", dati[:4000])
    for codifica in ([m[1].decode("ascii", "ignore")] if m else []) + ["utf-8", "cp1252"]:
        try:
            testo = dati.decode(codifica)
            break
        except (UnicodeDecodeError, LookupError):
            continue
    else:
        testo = dati.decode("utf-8", "replace")
    lettore = _SoloTesto()
    lettore.feed(testo)
    return "".join(lettore.pezzi)


def letture(file: pathlib.Path) -> list[str]:
    """Il testo della prova: tre letture per un PDF (l'ordine delle colonne cambia), una per una pagina web."""
    if file.suffix != ".pdf":
        return [testo_html(file.read_bytes())]
    testi = []
    for modo in ([], ["-raw"], ["-layout"]):
        esito = subprocess.run(["pdftotext", *modo, "-enc", "UTF-8", str(file), "-"], capture_output=True, timeout=300)
        testi.append(esito.stdout.decode("utf-8", "replace"))
    return testi


# ---------- confronto ----------
def segni(testo: str) -> str:
    """Stesse parole e stessa punteggiatura: si ignorano solo spazi, a capo, trattini e forma delle virgolette."""
    t = unicodedata.normalize("NFKC", testo).replace("\u00ad", "")
    t = re.sub(r"[‐‑‒–—−-]", "", t)
    t = re.sub(r"[“”„«»\"″]", '"', t)
    t = re.sub(r"[‘’`´′]", "'", t)
    return re.sub(r"\s+", "", t)


def lettere(testo: str) -> str:
    return re.sub(r"[\W_]+", "", segni(testo)).lower()


def confronta(definizione: str, prova_segni: list[str], prova_lettere: list[str]) -> str:
    """identica | stesse_lettere | altro_ordine (ogni pezzo c'è, ma l'altro lettore mette in mezzo una riga,
    una nota o una formula) | parole_diverse"""
    s = segni(definizione)
    if s and any(s in p for p in prova_segni):
        return "identica"
    l = lettere(definizione)
    if l and any(l in p for p in prova_lettere):
        return "stesse_lettere"
    parole = [lettere(p) for p in definizione.split()]
    parole = [p for p in parole if p]
    if len(parole) < 4:
        return "parole_diverse"
    pezzi = ["".join(parole[i:i + 4]) for i in range(0, len(parole) - 3)]
    trovati = max(sum(p in testo for p in pezzi) for testo in prova_lettere) if prova_lettere else 0
    return "altro_ordine" if trovati >= 0.7 * len(pezzi) else "parole_diverse"


# ---------- pulizia del testo ----------
_PULIZIA = {
    "simboli_illeggibili": re.compile(r"\(cid:\d+\)|[\ue000-\uf8ff\ufffd]"),
    "intestazione_di_pagina": re.compile(
        r"OIML ?[RDGVB] ?\d+(?:-\d+)? ?: ?\d{4} ?\([EF]\)|GAZZETTA UFFICIALE DELLA|Serie generale ?- ?n|All rights reserved"
        r"|available free of charge from|BOLET[IÍ]N OFICIAL|Official Journal of the European Union \d|JORF n°", re.I),
    "titolo_in_coda": re.compile(
        r"[.;:] (?:(?:CAPO|CAPITOLO|TITOLO|SEZIONE|CHAPTER|CAP[IÍ]TULO|SECCI[OÓ]N|ANNEX|ALLEGATO) [IVXA-Z\d]+\b[^.;]{0,90}"
        r"|[A-ZÀ-Ü]{4,}(?: [A-ZÀ-Ü]{2,}){2,}[ .]*)$"),
}
_VOCE_NUMERATA = re.compile(r"voce ([A-Z]\.?)?(\d+(?:\.\d+)+)$")


def voce_seguente(definizione: str, riferimento: str) -> bool:
    """La definizione della voce 3.4 contiene «. 3.5 Titolo»: si è portata dietro la voce seguente."""
    m = _VOCE_NUMERATA.search(riferimento or "")
    if not m:
        return False
    parti = m[2].split(".")
    seguente = (m[1] or "") + ".".join(parti[:-1] + [str(int(parti[-1]) + 1)])
    return bool(re.search(r"[.;:)] " + re.escape(seguente) + r"\.? [A-Za-z(]", definizione[20:]))


def parole_incollate(definizione: str, prove: list[str], note: set[str]) -> list[str]:
    """Parole del vocabolario che l'altro lettore legge staccate («ofthe» = «of the»)."""
    trovate = []
    for parola in set(re.findall(r"[^\W\d_]{4,}", unicodedata.normalize("NFKC", definizione))):
        if parola in note:
            continue
        for i in range(1, len(parola)):
            a, b = parola[:i], parola[i:]
            if a in note and b in note and any(re.search(rf"\b{a}\s+{b}\b", p) for p in prove):
                # una parola spezzata a fine riga («metro-» a capo «logy») non è un difetto
                if not any(re.search(rf"\b{a}[-‐\u00ad]\s*{b}\b", p) for p in prove):
                    trovate.append(f"{a}|{b}")
                break
    return trovate


# ---------- schede ----------
def _con_testo(campo) -> bool:
    if isinstance(campo, dict):
        return bool(campo.get("testo") or campo.get("voci"))
    return False


def controlla_scheda(scheda: dict, fonti: dict, archivio: dict) -> list[tuple[str, str]]:
    problemi = []
    for campo in ("significato_semplice", "scopo", "importanza", "esempi"):
        valore = scheda.get(campo)
        if not _con_testo(valore):
            problemi.append(("spiegazione_mancante", campo))
        elif "redazione" not in (valore.get("etichetta") or ""):
            problemi.append(("etichetta_mancante", campo))
    if not scheda.get("termine"):
        nome = scheda.get("termine_tradotto") or {}
        if not nome.get("testo"):
            problemi.append(("nome_italiano_mancante", ""))
        elif "non ufficiale" not in (nome.get("etichetta") or ""):
            problemi.append(("etichetta_mancante", "nome italiano"))
    if not scheda.get("definizioni"):
        problemi.append(("senza_definizione", ""))
    for d in scheda.get("definizioni") or []:
        dove = f"{d.get('fonte_id')} · {d.get('riferimento')}"
        if d.get("lingua") != "it":
            tr = d.get("traduzione_italiana") or {}
            if not tr.get("testo"):
                problemi.append(("traduzione_mancante", dove))
            elif not d.get("testo_ufficiale_italiano") and not re.search("non ufficiale|testo ufficiale", tr.get("etichetta") or ""):
                problemi.append(("etichetta_mancante", dove))
        fonte = fonti.get(d.get("fonte_id")) or {}
        if not d.get("riferimento") or not re.match(r"https?://", str(fonte.get("url") or "")):
            problemi.append(("fonte_senza_collegamento", dove))
        if not (archivio.get(d.get("fonte_id")) or {}).get("url_prova"):
            problemi.append(("prova_mancante", dove))
    return problemi


_VIETATE = re.compile(r"\b(claude|anthropic|github)\b", re.I)


def parole_vietate_pagina(pagina: str) -> list[str]:
    """Parole vietate nei testi che la pagina mostra. Gli indirizzi tecnici dei file (https://…) non si leggono."""
    senza_indirizzi = re.sub(r"https?://[^\s\"'<>)]+", "", pagina)
    senza_commenti = re.sub(r"<!--.*?-->|/\*.*?\*/|^\s*//.*$", "", senza_indirizzi, flags=re.S | re.M)
    senza_codice = re.sub(r"github\\?\.io", "", senza_commenti)
    return sorted({m[0].lower() for m in _VIETATE.finditer(senza_codice)})


# ---------- tutto insieme ----------
def verifica(vocabolario: dict, archivio: dict, prove: pathlib.Path, pagina: str = "") -> dict:
    per_fonte = collections.defaultdict(list)
    problemi = []
    for scheda in vocabolario["schede"]:
        problemi += [dict(tipo=t, scheda=scheda["id"], dove=d) for t, d in controlla_scheda(scheda, vocabolario["fonti"], archivio)]
        for d in scheda.get("definizioni") or []:
            per_fonte[d["fonte_id"]].append((scheda["id"], d))

    def una_fonte(id_fonte):
        trovati, esiti = [], collections.Counter()
        voce = archivio.get(id_fonte) or {}
        file = prove / f"{id_fonte}.{voce.get('formato') or 'pdf'}"
        if not file.exists():
            esiti["prova_non_disponibile"] = len(per_fonte[id_fonte])
            return trovati, esiti
        if voce.get("sha256") and hashlib.sha256(file.read_bytes()).hexdigest() != voce["sha256"]:
            trovati.append(dict(tipo="impronta_sbagliata", scheda="", dove=id_fonte))
        testi = letture(file)
        ps, pl = [segni(t) for t in testi], [lettere(t) for t in testi]
        note = {p for t in testi for p in re.findall(r"[^\W\d_]+", unicodedata.normalize("NFKC", t))}
        for id_scheda, d in per_fonte[id_fonte]:
            testo, dove = d.get("testo_verbatim") or "", f"{id_fonte} · {d.get('riferimento')}"
            esito = confronta(testo, ps, pl)
            esiti[esito] += 1
            aggiungi = lambda tipo, che="": trovati.append(dict(tipo=tipo, scheda=id_scheda, dove=dove, **({"che": che} if che else {})))
            if esito in ("parole_diverse", "altro_ordine"):
                aggiungi(esito, testo[:160])
            for tipo, forma in _PULIZIA.items():
                m = forma.search(testo)
                if m:
                    aggiungi(tipo, testo[max(0, m.start() - 30):m.end() + 30])
            if voce_seguente(testo, d.get("riferimento")):
                aggiungi("voce_seguente_in_coda", testo[-160:])
            incollate = parole_incollate(testo, testi, note) if esito != "identica" or re.search(r"[a-z]{18}", testo) else []
            if incollate:
                aggiungi("parole_incollate", ", ".join(incollate))
        return trovati, esiti

    esiti = collections.Counter()
    with ThreadPoolExecutor(4) as squadra:
        for trovati, parziali in squadra.map(una_fonte, sorted(per_fonte)):
            problemi += trovati
            esiti += parziali
    for parola in parole_vietate_pagina(pagina):
        problemi.append(dict(tipo="parole_vietate", scheda="", dove=f"pagina: {parola}"))
    for scheda in vocabolario["schede"]:
        redazione = json.dumps([scheda.get(c) for c in ("significato_semplice", "scopo", "importanza", "esempi", "termine_tradotto")], ensure_ascii=False)
        if _VIETATE.search(redazione):
            problemi.append(dict(tipo="parole_vietate", scheda=scheda["id"], dove="testi della redazione"))
    conta = collections.Counter(p["tipo"] for p in problemi)
    return {
        "generato_il": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
        "metodo": "seconda lettura delle prove archiviate con Poppler pdftotext e con il lettore HTML di Python, senza usare i moduli del vocabolario",
        "schede": len(vocabolario["schede"]),
        "definizioni": sum(len(x) for x in per_fonte.values()),
        "fonti": len(per_fonte),
        "confronto_parola_per_parola": dict(esiti),
        "problemi_per_tipo": dict(conta),
        "problemi": sorted(problemi, key=lambda p: (p["tipo"], p["dove"], p["scheda"])),
    }


def main(argomenti=None) -> int:
    a = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    a.add_argument("--vocabolario", default=RADICE / "sito/vocabolario.json", type=pathlib.Path)
    a.add_argument("--archivio", default=RADICE / "dati/archivio.json", type=pathlib.Path)
    a.add_argument("--prove", default=RADICE / "dati/cache", type=pathlib.Path)
    a.add_argument("--pagina", default=RADICE / "sito/index.html", type=pathlib.Path)
    a.add_argument("--rapporto", default=RADICE / "dati/rapporto_verificatore.json", type=pathlib.Path)
    o = a.parse_args(argomenti)
    rapporto = verifica(json.loads(o.vocabolario.read_text("utf-8")), json.loads(o.archivio.read_text("utf-8")), o.prove,
                        o.pagina.read_text("utf-8") if o.pagina.exists() else "")
    o.rapporto.write_text(json.dumps(rapporto, ensure_ascii=False, indent=1) + "\n", "utf-8")
    print({k: v for k, v in rapporto.items() if k not in ("problemi", "metodo")})
    return 1 if any(rapporto["problemi_per_tipo"].get(t) for t in BLOCCANTI) else 0


if __name__ == "__main__":
    sys.exit(main())
