"""Archivio delle fonti originali come prova (regola 25).

Ogni documento scaricato (PDF o pagina HTML) viene conservato tale e quale in una "release" del
repository GitHub, con la sua impronta SHA-256: è la prova di che cosa diceva la fonte il giorno
in cui il programma l'ha letta. Da ogni definizione la pagina rimanda al file archiviato.

Il flusso di lavoro fa:
  1. python strumenti/archivia.py --prepara <tag>   -> stampa i file da caricare (uno per riga) e aggiorna
     dati/archivio.json con l'indirizzo che avranno; carica solo i documenti nuovi o cambiati
     (stessa impronta = stesso file già archiviato: si tiene il collegamento vecchio).
  2. gh release create <tag> ... ; gh release upload <tag> <file...>
  3. python strumenti/archivia.py --conferma <tag>  -> segna come caricati i file del passo 1.

dati/archivio.json: { id_fonte: { "sha256", "byte", "formato", "quando", "tag", "file", "url_prova", "caricato" } }
"""
from __future__ import annotations

import argparse
import sys

from comune import CACHE, DATI, REGISTRO_SCARICAMENTI, adesso, leggi_json, scrivi_json

ARCHIVIO = DATI / "archivio.json"
REPO = "ingegnererecca-web/vocabolario-metrologia-legale"


def url_prova(tag: str, nome_file: str) -> str:
    return f"https://github.com/{REPO}/releases/download/{tag}/{nome_file}"


def prepara(tag: str, archivio_file=ARCHIVIO, registro_file=REGISTRO_SCARICAMENTI, cache=CACHE) -> list[str]:
    archivio = leggi_json(archivio_file, {})
    registro = leggi_json(registro_file, {})
    da_caricare = []
    for id_fonte, esito in registro.items():
        if not esito.get("ok") or not esito.get("sha256"):
            continue
        formato = esito.get("formato")
        if not formato:  # registri vecchi (prima del 16/12/2026) non dicevano il formato: si cerca il file che c'è
            formato = next((fm for fm in ("pdf", "html") if (cache / f"{id_fonte}.{fm}").exists()), "pdf")
        f = cache / f"{id_fonte}.{formato}"
        if not f.exists():
            continue
        voce = archivio.get(id_fonte)
        if voce and voce.get("sha256") == esito["sha256"] and voce.get("caricato"):
            continue   # stesso documento già in archivio: il collegamento vecchio resta valido
        nome = f"{id_fonte}.{formato}"
        archivio[id_fonte] = {
            "sha256": esito["sha256"], "byte": esito.get("byte"), "formato": formato,
            "quando": esito.get("quando"), "url_originale": esito.get("url_usato") or esito.get("url"),
            "tag": tag, "file": nome, "url_prova": url_prova(tag, nome), "caricato": False,
            "precedente": {k: voce[k] for k in ("sha256", "tag", "url_prova", "quando") if k in voce} if voce else None,
        }
        da_caricare.append(str(f))
    scrivi_json(archivio_file, archivio)
    return da_caricare


def conferma(tag: str, archivio_file=ARCHIVIO) -> int:
    archivio = leggi_json(archivio_file, {})
    n = 0
    for voce in archivio.values():
        if voce.get("tag") == tag and not voce.get("caricato"):
            voce["caricato"] = True
            voce["caricato_il"] = adesso()
            n += 1
    scrivi_json(archivio_file, archivio)
    return n


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--prepara", metavar="TAG")
    p.add_argument("--conferma", metavar="TAG")
    a = p.parse_args()
    if a.prepara:
        for f in prepara(a.prepara):
            print(f)
    if a.conferma:
        print(f"Archiviati {conferma(a.conferma)} documenti con il tag {a.conferma}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
