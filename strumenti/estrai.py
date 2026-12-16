"""Trova le definizioni dentro i testi scaricati e le propone come candidati.

Uso:
  python strumenti/estrai.py                 # crea dati/candidati/<fonte>.json
  python strumenti/estrai.py --unisci        # porta i candidati nelle schede (dati/termini)

Il testo della definizione è COPIATO dal testo del documento: nessuna parola
viene scritta o cambiata dal programma (regole 4 e 10). Si tolgono solo gli a capo.
Ogni candidato resta 'da verificare' finché verifica.py non lo ritrova nel documento
e una persona non ha approvato la scheda (regola 18).
"""
from __future__ import annotations

import argparse
import re
import sys

from comune import (CANDIDATI, STATO_DA_VERIFICARE, TERMINI, adesso, carica_fonti, file_testo,
                    leggi_json, scrivi_json, slug)


def _pagina_di(testo: str, posizione: int) -> int | None:
    trovate = re.findall(r"\[\[PAGINA (\d+)\]\]", testo[:posizione])
    return int(trovate[-1]) if trovate else None


CONTORNO = 700  # caratteri di contesto prima e dopo la definizione


def _estratto(testo: str, inizio: int, fine: int) -> dict:
    """Copia il pezzo di documento intorno alla definizione (regola 20: estratto cliccabile)."""
    a, b = max(0, inizio - CONTORNO), min(len(testo), fine + CONTORNO)
    return {"prima": _pulisci(testo[a:inizio]), "definizione": _pulisci(testo[inizio:fine]),
            "dopo": _pulisci(testo[fine:b]), "posizione_caratteri": [inizio, fine]}


def _pulisci(s: str) -> str:
    """Toglie solo gli a capo e i doppi spazi; le parole restano identiche."""
    s = re.sub(r"\[\[PAGINA \d+\]\]", " ", s)
    return re.sub(r"\s+", " ", s).strip()


def _sezioni_definizioni(testo: str):
    """Restituisce (articolo, inizio, fine) per ogni articolo intitolato 'Definizioni'."""
    titoli = list(re.finditer(r"(?m)^\s*(Articolo|Art\.)\s*(\d+(?:-?(?:bis|ter|quater))?)\.?\s*$", testo))
    for i, m in enumerate(titoli):
        fine = titoli[i + 1].start() if i + 1 < len(titoli) else len(testo)
        corpo = testo[m.end():fine]
        if re.match(r"\s*(\(?\s*)?Definizion", corpo):
            yield f"{m.group(1)} {m.group(2)}", m.end(), fine


def atto_ue_definizioni(testo: str, fonte: dict) -> list[dict]:
    """Atti UE in italiano: '1) «termine»: definizione;'"""
    risultati = []
    for articolo, inizio, fine in _sezioni_definizioni(testo):
        blocco = testo[inizio:fine]
        voci = list(re.finditer(r"(?m)^\s*(\d+)\)\s*«([^»]+)»\s*:?", blocco))
        for j, v in enumerate(voci):
            fine_voce = voci[j + 1].start() if j + 1 < len(voci) else len(blocco)
            risultati.append({
                "numero": v.group(1),
                "termine": _pulisci(v.group(2)),
                "testo_verbatim": _pulisci(blocco[v.start():fine_voce]),
                "riferimento": f"{articolo}, punto {v.group(1)}",
                "pagina": None,
                "estratto_fonte": _estratto(testo, inizio + v.start(), inizio + fine_voce),
            })
    return risultati


def atto_it_definizioni(testo: str, fonte: dict) -> list[dict]:
    """Leggi italiane: 'a) «termine»: ...' oppure 'a) termine: ...'"""
    risultati = []
    for articolo, inizio, fine in _sezioni_definizioni(testo):
        blocco = testo[inizio:fine]
        voci = list(re.finditer(r"(?m)^\s*([a-z]{1,2}(?:-bis|-ter)?)\)\s*[«\"“]?([^«»\"“”:]{2,120}?)[»\"”]?\s*:", blocco))
        for j, v in enumerate(voci):
            fine_voce = voci[j + 1].start() if j + 1 < len(voci) else len(blocco)
            risultati.append({
                "numero": v.group(1),
                "termine": _pulisci(v.group(2)),
                "testo_verbatim": _pulisci(blocco[v.start():fine_voce]),
                "riferimento": f"{articolo}, lettera {v.group(1)})",
                "pagina": None,
                "estratto_fonte": _estratto(testo, inizio + v.start(), inizio + fine_voce),
            })
    return risultati


def vocabolario_numerato(testo: str, fonte: dict) -> list[dict]:
    """Vocabolari a voci numerate (VIML, VIM): riga '2.05', riga del termine, poi definizione.

    I PDF a due colonne (inglese/francese) possono mescolare le righe: per questo
    ogni voce estratta va guardata da una persona prima di essere approvata.
    """
    risultati = []
    # Documenti bilingui: si legge solo la prima colonna (prima lingua), vedi scarica_fonti.py
    testo = testo.split("[[COLONNA DESTRA]]")[0]
    # Voce: riga con il solo numero ("0.05", "A.1", oppure "2.39 (6.11)" nel VIM), poi la riga del termine
    voci = list(re.finditer(r"(?m)^\s*([A-Z]?\d{1,2}\.\d{1,3})(?:\s*\([\d.]+\))?\s*$\n^(?!\[\[)(.+)$", testo))
    for j, v in enumerate(voci):
        fine_voce = voci[j + 1].start() if j + 1 < len(voci) else len(testo)
        corpo = testo[v.start():fine_voce]
        # La voce finisce dove cominciano note, esempi o rimandi: quelli restano nell'estratto
        corpo = re.split(r"(?m)^\s*(NOTE|Note|NOTA|EXAMPLE|Example|ESEMPIO|Esempio|\[OIML|\[JCGM|\[ISO|\[IEC)\b", corpo)[0]
        definizione = _pulisci(corpo)
        if len(definizione) < 15:
            continue
        risultati.append({
            "numero": v.group(1),
            "termine": _pulisci(v.group(2)),
            "testo_verbatim": definizione,
            "riferimento": f"voce {v.group(1)}",
            "pagina": _pagina_di(testo, v.start()),
            "estratto_fonte": _estratto(testo, v.start(), fine_voce),
            "da_controllare_a_vista": True,
        })
    return risultati


ESTRATTORI = {
    "atto_ue_definizioni": atto_ue_definizioni,
    "atto_it_definizioni": atto_it_definizioni,
    "vocabolario_numerato": vocabolario_numerato,
}


def estrai_tutto() -> None:
    CANDIDATI.mkdir(parents=True, exist_ok=True)
    for id_fonte, fonte in carica_fonti().items():
        f = file_testo(id_fonte)
        if not f.exists():
            print(f"--   {id_fonte}: testo non scaricato, salto")
            continue
        estrattore = ESTRATTORI.get(fonte.get("estrattore", ""))
        if not estrattore:
            print(f"--   {id_fonte}: nessun estrattore indicato")
            continue
        testo = f.read_text(encoding="utf-8")
        rit = fonte.get("ritaglio")
        if rit:
            # Una Gazzetta Ufficiale contiene più atti: si tiene solo quello della fonte
            inizi = list(re.finditer(rit["da"], testo))
            m = inizi[-1] if inizi else None  # l'ultima: l'indice della Gazzetta cita l'atto prima del suo testo
            if m:
                testo = testo[m.start():]
                m2 = re.search(rit["a"], testo[len(m.group(0)):])
                if m2:
                    testo = testo[:len(m.group(0)) + m2.start()]
        candidati = estrattore(testo, fonte)
        scrivi_json(CANDIDATI / f"{id_fonte}.json", {"fonte": id_fonte, "estratto_il": adesso(), "voci": candidati})
        print(f"OK   {id_fonte}: {len(candidati)} definizioni candidate")


def _indice_termini_stranieri() -> dict[tuple[str, str], str]:
    """(lingua, termine normalizzato) -> id della scheda, per agganciare le fonti straniere alle schede italiane."""
    indice = {}
    for percorso in TERMINI.glob("*.json"):
        s = leggi_json(percorso)
        for lingua, termine in (s.get("termini_altre_lingue") or {}).items():
            indice[(lingua, slug(termine))] = s["id"]
    return indice


def unisci_candidati() -> None:
    """Aggiunge ogni candidato alla scheda del suo termine, senza toccare le parti redazionali.

    Una fonte straniera (per esempio il VIML in inglese) finisce nella scheda italiana che
    dichiara quel termine in 'termini_altre_lingue'; se non c'è, nasce una scheda nuova
    con il termine straniero, da tradurre e rinominare a mano.
    """
    fonti = carica_fonti()
    indice = _indice_termini_stranieri()
    for file_c in sorted(CANDIDATI.glob("*.json")):
        dati = leggi_json(file_c)
        fonte = fonti.get(dati["fonte"], {})
        italiano_ufficiale = fonte.get("testo_ufficiale_italiano", False)
        lingua = fonte.get("lingua_originale", "xx")
        for voce in dati["voci"]:
            chiave = slug(voce["termine"])
            if not italiano_ufficiale:
                chiave = indice.get((lingua, chiave), chiave)
            percorso = TERMINI / f"{chiave}.json"
            scheda = leggi_json(percorso) or nuova_scheda(voce["termine"], italiano_ufficiale, fonte)
            gia = any(d["fonte_id"] == dati["fonte"] and d["riferimento"] == voce["riferimento"]
                      for d in scheda["definizioni"])
            if gia:
                continue
            scheda["definizioni"].append({
                "fonte_id": dati["fonte"],
                "riferimento": voce["riferimento"],
                "pagina": voce.get("pagina"),
                "estratto_fonte": voce.get("estratto_fonte"),
                "lingua": fonte.get("lingua_originale"),
                "testo_verbatim": voce["testo_verbatim"],
                "testo_ufficiale_italiano": italiano_ufficiale,
                "traduzione_italiana": None if italiano_ufficiale else {
                    "testo": None,
                    "etichetta": "traduzione di servizio, non ufficiale",
                    "autore": None,
                    "data": None,
                },
                "stato": STATO_DA_VERIFICARE,
                "verifica": None,
                "estratto_automaticamente": True,
                "da_controllare_a_vista": voce.get("da_controllare_a_vista", False),
            })
            scheda["storico"].append({"quando": adesso(), "cosa": f"aggiunta definizione da {dati['fonte']} ({voce['riferimento']})"})
            scrivi_json(percorso, scheda)
            print(f"+    {chiave} <- {dati['fonte']} {voce['riferimento']}")


def nuova_scheda(termine: str, italiano_ufficiale: bool, fonte: dict) -> dict:
    return {
        "id": slug(termine),
        "termine": termine if italiano_ufficiale else None,
        "termini_altre_lingue": {} if italiano_ufficiale else {fonte.get("lingua_originale", "xx"): termine},
        "sigle": [],
        "ambiti": [],
        "definizioni": [],
        "significato_semplice": {"testo": None, "etichetta": "spiegazione della redazione", "autore": None, "data": None},
        "scopo": {"testo": None, "etichetta": "spiegazione della redazione", "autore": None, "data": None},
        "differenze_tra_fonti": None,
        "termini_collegati": [],
        "approvata_da": None,
        "storico": [{"quando": adesso(), "cosa": "scheda creata"}],
    }


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--unisci", action="store_true", help="porta i candidati nelle schede")
    a = p.parse_args()
    if a.unisci:
        unisci_candidati()
    else:
        estrai_tutto()
    return 0


if __name__ == "__main__":
    sys.exit(main())
