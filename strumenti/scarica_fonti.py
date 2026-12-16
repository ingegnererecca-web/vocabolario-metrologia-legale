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
import sys

import requests
from bs4 import BeautifulSoup

from comune import (CACHE, REGISTRO_SCARICAMENTI, adesso, carica_fonti, file_cache,
                    file_testo, impronta, leggi_json, scrivi_json)

INTESTAZIONI = {"User-Agent": "VocabolarioMetrologiaLegale/1.0 (ricerca; verifica fonti)"}


def testo_da_pdf(contenuto: bytes) -> str:
    import pdfplumber
    pagine = []
    with pdfplumber.open(io.BytesIO(contenuto)) as pdf:
        for n, pagina in enumerate(pdf.pages, start=1):
            pagine.append(f"\n[[PAGINA {n}]]\n" + (pagina.extract_text() or ""))
    return "".join(pagine)


def testo_da_html(contenuto: bytes) -> str:
    zuppa = BeautifulSoup(contenuto, "html.parser")
    for tag in zuppa(["script", "style", "nav", "header", "footer"]):
        tag.decompose()
    return zuppa.get_text("\n")


def scarica(fonte: dict) -> dict:
    esito = {"id": fonte["id"], "url": fonte.get("url"), "quando": adesso()}
    if not fonte.get("url"):
        esito.update(ok=False, errore="indirizzo mancante nel registro")
        return esito
    try:
        r = requests.get(fonte["url"], headers=INTESTAZIONI, timeout=60)
    except requests.RequestException as e:
        esito.update(ok=False, errore=f"rete: {e}")
        return esito
    esito["http"] = r.status_code
    if r.status_code != 200 or not r.content:
        esito.update(ok=False, errore=f"risposta HTTP {r.status_code}")
        return esito
    formato = fonte.get("formato", "html")
    contenuto = r.content
    file_cache(fonte["id"], formato).write_bytes(contenuto)
    testo = testo_da_pdf(contenuto) if formato == "pdf" else testo_da_html(contenuto)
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
