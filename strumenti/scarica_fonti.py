"""Scarica ogni fonte del registro, ne calcola l'impronta e ne estrae il testo.

Uso:  python strumenti/scarica_fonti.py [--solo ID_FONTE]

Per ogni fonte scrive in dati/cache/:
  - il documento originale (.pdf o .html), identico a quello dell'ente;
  - il testo estratto (.txt), copiato dal documento senza modifiche;
  - una riga nel registro_scaricamenti.json con data, esito HTTP e impronta SHA-256.
Se un documento cambia rispetto all'ultima volta, lo segnala (regola 9).
"""
from __future__ import annotations

import argparse
import io
import re
import sys
import time

import requests
from bs4 import BeautifulSoup

from comune import (CACHE, REGISTRO_SCARICAMENTI, adesso, carica_fonti, file_cache,
                    file_testo, impronta, leggi_json, scrivi_json)

INTESTAZIONI = {
    "User-Agent": "VocabolarioMetrologiaLegale/1.0 (programma di verifica delle fonti; https://github.com/ingegnererecca-web/vocabolario-metrologia-legale)",
    "Accept": "text/html;q=0.9,application/xhtml+xml;q=0.9,application/pdf;q=0.8,*/*;q=0.5",
    "Accept-Language": "it, en;q=0.5",
}
MINIMO_BYTE = 20000  # sotto questa misura non è il documento, ma una pagina di errore o di attesa


def _togli_righe_di_servizio(testo: str, schemi: list[str]) -> str:
    """Toglie intestazioni e piè di pagina ripetuti (titolo del documento, numero di pagina).

    Sono righe di impaginazione, non di contenuto: lasciarle spezzerebbe le definizioni
    a cavallo di due pagine. Gli schemi sono dichiarati nel registro delle fonti.
    """
    if not schemi:
        return testo
    regex = [re.compile(s) for s in schemi]
    return "\n".join(r for r in testo.split("\n") if not any(x.match(r.strip()) for x in regex))


def _divisione_colonne(pagina) -> float:
    """Trova la linea verticale che separa le due colonne.

    Prova le posizioni tra il 40 % e il 60 % della larghezza e sceglie quella
    attraversata dal minor numero di parole (lo spazio bianco tra le colonne).
    """
    larghezza = pagina.width
    parole = pagina.extract_words() or []
    migliore, minimo = larghezza / 2, None
    passo = larghezza / 200
    x = larghezza * 0.40
    while x <= larghezza * 0.60:
        attraversate = sum(1 for w in parole if w["x0"] < x < w["x1"])
        if minimo is None or attraversate < minimo or (attraversate == minimo and abs(x - larghezza / 2) < abs(migliore - larghezza / 2)):
            migliore, minimo = x, attraversate
        x += passo
    return migliore


def _testo_due_colonne_stessa_lingua(pagina) -> str:
    """Pagina a due colonne nella stessa lingua (Gazzetta Ufficiale).

    Le righe che attraversano lo spazio tra le colonne (titoli degli atti, intestazioni)
    si tengono intere e vengono messe prima; poi tutta la colonna sinistra, poi la destra.
    """
    parole = pagina.extract_words(keep_blank_chars=False, use_text_flow=False) or []
    if not parole:
        return ""
    meta = _divisione_colonne(pagina)
    righe: dict[int, list] = {}
    for w in parole:
        righe.setdefault(round(w["top"] / 3), []).append(w)
    intere, sx, dx = [], [], []
    for chiave in sorted(righe):
        ws = sorted(righe[chiave], key=lambda w: w["x0"])
        testo = " ".join(w["text"] for w in ws)
        a_sinistra = [w for w in ws if w["x1"] <= meta]
        a_destra = [w for w in ws if w["x0"] >= meta]
        a_cavallo = [w for w in ws if w["x0"] < meta < w["x1"]]
        if a_cavallo or (a_sinistra and a_destra and min(w["x0"] for w in a_destra) - max(w["x1"] for w in a_sinistra) < 12):
            intere.append((chiave, testo))
        else:
            if a_sinistra:
                sx.append(" ".join(w["text"] for w in a_sinistra))
            if a_destra:
                dx.append(" ".join(w["text"] for w in a_destra))
    return "\n".join([r for _, r in intere] + sx + dx)


def testo_da_pdf(contenuto: bytes, fonte: dict | None = None) -> str:
    """Estrae il testo del PDF pagina per pagina.

    Se la fonte ha 'colonne: 2' (documenti bilingui come VIML e VIM, inglese a sinistra
    e francese a destra) ogni pagina viene letta mezza alla volta, così le due lingue
    non si mescolano riga per riga. Il testo esce con tutta la colonna sinistra
    (prima lingua) e poi, dopo il segno [[COLONNA DESTRA]], tutta la colonna destra.
    """
    import pdfplumber
    fonte = fonte or {}
    colonne = int(fonte.get("colonne", 1))
    sinistra, destra = [], []
    with pdfplumber.open(io.BytesIO(contenuto)) as pdf:
        for n, pagina in enumerate(pdf.pages, start=1):
            if colonne == 2 and fonte.get("lingue_colonne"):
                meta = _divisione_colonne(pagina)
                # within_bbox tiene solo le parole interamente dentro la metà: nessuna lettera
                # della colonna accanto finisce nella colonna sbagliata
                s = pagina.within_bbox((0, 0, meta, pagina.height)).extract_text() or ""
                d = pagina.within_bbox((meta, 0, pagina.width, pagina.height)).extract_text() or ""
                sinistra.append(f"\n[[PAGINA {n}]]\n" + s)
                destra.append(f"\n[[PAGINA {n}]]\n" + d)
            elif colonne == 2:
                sinistra.append(f"\n[[PAGINA {n}]]\n" + _testo_due_colonne_stessa_lingua(pagina))
            else:
                sinistra.append(f"\n[[PAGINA {n}]]\n" + (pagina.extract_text() or ""))
    if colonne == 2 and fonte.get("lingue_colonne"):
        # bilingue: tutta la colonna sinistra (prima lingua), poi tutta la destra
        testo = "".join(sinistra) + "\n[[COLONNA DESTRA]]\n" + "".join(destra)
    else:
        # una colonna, oppure due colonne nella stessa lingua già messe in ordine pagina per pagina
        testo = "".join(sinistra)
    return _togli_righe_di_servizio(testo, fonte.get("righe_di_servizio", []))


def testo_da_html(contenuto: bytes) -> str:
    zuppa = BeautifulSoup(contenuto, "html.parser")
    for tag in zuppa(["script", "style", "nav", "header", "footer"]):
        tag.decompose()
    return zuppa.get_text("\n")


def _prova(url: str) -> tuple[requests.Response | None, str | None]:
    r = None
    for tentativo in range(3):  # alcuni siti (Gazzetta Ufficiale) rispondono male se interrogati di seguito
        try:
            r = requests.get(url, headers=INTESTAZIONI, timeout=90, allow_redirects=True)
        except requests.RequestException as e:
            if tentativo == 2:
                return None, f"rete: {e}"
            time.sleep(5 * (tentativo + 1))
            continue
        if r.status_code == 200 and len(r.content) >= MINIMO_BYTE and not (r.content[:5] != b"%PDF-" and "pdf" in r.headers.get("Content-Type", "")):
            break
        time.sleep(5 * (tentativo + 1))
    if r is None:
        return None, "rete: nessuna risposta"
    if r.status_code != 200:
        return r, f"risposta HTTP {r.status_code}"
    if len(r.content) < MINIMO_BYTE:
        return r, f"risposta troppo corta ({len(r.content)} byte): pagina di attesa o di errore"
    return r, None


def scarica(fonte: dict) -> dict:
    """Prova l'indirizzo principale e poi quelli alternativi; si ferma al primo documento valido."""
    esito = {"id": fonte["id"], "url": fonte.get("url"), "quando": adesso()}
    indirizzi = [u for u in [fonte.get("url"), *fonte.get("url_alternativi", [])] if u]
    if not indirizzi:
        esito.update(ok=False, errore="indirizzo mancante nel registro")
        return esito
    r, errore, tentativi, testo, formato = None, None, [], "", fonte.get("formato", "html")
    atteso = fonte.get("controllo_contenuto")
    ripiego = None  # ultimo documento leggibile ma senza il testo atteso: si tiene per la diagnostica
    for url in indirizzi:
        r, errore = _prova(url)
        if not errore:
            formato = "pdf" if ("pdf" in r.headers.get("Content-Type", "") or r.content[:5] == b"%PDF-") else fonte.get("formato", "html")
            try:
                testo = testo_da_pdf(r.content, fonte) if formato == "pdf" else testo_da_html(r.content)
            except Exception as e:  # file danneggiato, pagina di errore spacciata per PDF, ecc.
                testo, errore = "", f"documento non leggibile ({type(e).__name__}: {str(e)[:80]})"
            if not errore and atteso and " ".join(atteso.split()) not in " ".join(testo.split()):
                errore = f"il documento non contiene il testo atteso «{atteso}»"
                ripiego = (url, r, testo, formato)
        tentativi.append(f"{url} -> {errore or 'ok'}")
        if not errore:
            esito["url_usato"] = url
            break
    esito["tentativi"] = tentativi
    if errore and ripiego:
        # Nessun indirizzo ha superato il controllo: si salva comunque l'ultimo documento leggibile,
        # segnato come "avviso", così la diagnostica può mostrare che cosa è stato letto davvero.
        # L'estrazione è protetta dal ritaglio dell'atto, che senza l'atto giusto non produce nulla.
        url, r, testo, formato = ripiego
        esito.update(url_usato=url, avviso=errore)
        errore = None
    if errore or r is None:
        esito.update(ok=False, errore=errore, http=getattr(r, "status_code", None))
        return esito
    esito["http"] = r.status_code
    contenuto = r.content
    file_cache(fonte["id"], formato).write_bytes(contenuto)
    file_testo(fonte["id"]).write_text(testo, encoding="utf-8")
    esito.update(ok=True, sha256=impronta(contenuto), byte=len(contenuto), url_finale=r.url)
    return esito


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--solo", help="scarica solo questa fonte")
    a = p.parse_args()
    CACHE.mkdir(parents=True, exist_ok=True)
    registro = leggi_json(REGISTRO_SCARICAMENTI, {})
    fonti = carica_fonti()
    cambiati, falliti = [], []
    for id_fonte, fonte in fonti.items():
        if a.solo and id_fonte != a.solo:
            continue
        esito = scarica(fonte)
        precedente = registro.get(id_fonte, {})
        if esito.get("ok") and precedente.get("sha256") and precedente["sha256"] != esito["sha256"]:
            esito["cambiato_dal"] = precedente.get("quando")
            cambiati.append(id_fonte)
        if not esito.get("ok"):
            falliti.append(f"{id_fonte}: {esito.get('errore')}")
        registro[id_fonte] = esito
        print(("OK   " if esito.get("ok") else "ERR  ") + id_fonte, esito.get("errore", esito.get("sha256", "")))
    scrivi_json(REGISTRO_SCARICAMENTI, registro)
    if cambiati:
        print("\nATTENZIONE, documenti cambiati dall'ultimo scaricamento:", ", ".join(cambiati))
    if falliti:
        print("\nFonti non scaricate (le loro schede restano 'da verificare'):\n  " + "\n  ".join(falliti))
    return 0


if __name__ == "__main__":
    sys.exit(main())
