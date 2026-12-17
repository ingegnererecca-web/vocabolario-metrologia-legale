"""Scopre nuove fonti da solo, leggendo i cataloghi degli enti (regola 2: nessuna fonte esclusa).

Uso:  python strumenti/scopri_fonti.py

Cataloghi letti:
  - OIML: elenco delle Raccomandazioni (R) dalle pagine del sito (per ogni pubblicazione
    si apre la sua pagina e si prende il PDF in inglese o bilingue); Documenti (D) e Guide (G)
    dall'elenco che il sito stesso usa (@@API/publications), perché le loro pagine sono vuote.
  - WELMEC: pagina delle guide (si provano più indirizzi, il sito cambia).
Scrive dati/fonti_scoperte.json: ogni voce ha lo stesso formato del registro dati/fonti.json
e viene usata dal programma di scaricamento insieme alle fonti registrate a mano.
Niente viene inventato: titolo e indirizzo sono quelli letti nel catalogo; il documento
sarà poi scaricato, controllato e letto come tutte le altre fonti.
"""
from __future__ import annotations

import re
import sys
from urllib.parse import urljoin

import requests
from bs4 import BeautifulSoup

from comune import DATI, adesso, leggi_json, scrivi_json

INTESTAZIONI = {"User-Agent": "VocabolarioMetrologiaLegale/1.0 (scoperta fonti; https://github.com/ingegnererecca-web/vocabolario-metrologia-legale)"}
USCITA = DATI / "fonti_scoperte.json"

CATALOGHI_OIML = [
    ("R", "https://www.oiml.org/en/publications/recommendations", r"/en/publications/recommendations/\d+/?$"),
    ("D", "https://www.oiml.org/en/publications/documents", r"/en/publications/documents/\d+/?$"),
    ("D", "https://www.oiml.org/en/publications/documents/", r"/en/publications/documents/\d+/?$"),
    ("G", "https://www.oiml.org/en/publications/guides", r"/en/publications/guides/\d+/?$"),
    ("G", "https://www.oiml.org/en/publications/guides/", r"/en/publications/guides/\d+/?$"),
]
CATALOGHI_WELMEC = [
    "https://www.welmec.org/guides-and-publications/guides/",
    "https://welmec-upgrade.bs.ptb.de/guides-and-publications/guides",
    "https://www.welmec.org/welmec/guides/",
    "https://www.welmec.org/guides/",
    "https://www.welmec.org/welmec/publications/",
    "https://www.welmec.org/publications/",
]


def pagina(url: str) -> BeautifulSoup | None:
    try:
        r = requests.get(url, headers=INTESTAZIONI, timeout=60)
    except requests.RequestException:
        return None
    if r.status_code != 200:
        return None
    return BeautifulSoup(r.content, "html.parser")


def _testo_pulito(s: str) -> str:
    return re.sub(r"\s+", " ", s or "").strip()


def _pdf_nella_pagina(z: BeautifulSoup, base: str) -> dict:
    pdf = {}
    for a in z.find_all("a", href=True):
        h = urljoin(base, a["href"])
        if h.lower().endswith(".pdf") and "/files/pdf_" in h:
            pdf.setdefault(h, _testo_pulito(a.get_text()))
    return pdf


def scopri_oiml() -> list[dict]:
    trovate = []
    for tipo, indice, schema in CATALOGHI_OIML:
        z = pagina(indice)
        if z is None:
            print(f"--   catalogo OIML {tipo}: non raggiungibile")
            continue
        pagine_pub = {}
        for a in z.find_all("a", href=True):
            href = urljoin(indice, a["href"])
            if re.search(schema, href):
                pagine_pub.setdefault(href, _testo_pulito(a.get_text()))
        print(f"OK   catalogo OIML {tipo}: {len(pagine_pub)} pubblicazioni elencate")
        for url_pub, nome in sorted(pagine_pub.items()):
            zp = pagina(url_pub)
            if zp is None:
                continue
            titolo = _testo_pulito((zp.find("title") or zp.find("h1")).get_text()) if (zp.find("title") or zp.find("h1")) else nome
            titolo = re.sub(r"\s*[—-]\s*International Organization of Legal Metrology\s*$", "", titolo)
            pdf = _pdf_nella_pagina(zp, url_pub)
            if not pdf:
                # i file stanno nelle pagine delle edizioni (es. /recommendations/76/2006/): la prima è quella in vigore
                edizioni = []
                for a in zp.find_all("a", href=True):
                    h = urljoin(url_pub, a["href"])
                    if re.search(re.escape(url_pub.rstrip("/")) + r"/\d{4}/?$", h) and h not in edizioni:
                        edizioni.append(h)
                if edizioni:
                    ze = pagina(edizioni[0])
                    if ze is not None:
                        pdf = _pdf_nella_pagina(ze, edizioni[0])
                        te = ze.find("title")
                        if te:
                            titolo = re.sub(r"\s*[—-]\s*International Organization of Legal Metrology\s*$", "", _testo_pulito(te.get_text()))
            if not pdf:
                continue
            # Preferenza: inglese ("-e") o bilingue inglese/francese ("-ef"); si evita il solo francese ("-f")
            def punteggio(u):
                n = u.rsplit("/", 1)[-1].lower()
                return (0 if re.search(r"-e\d", n) else 1 if "-ef" in n else 2 if "-e" in n else 5, n)
            scelto = sorted(pdf, key=punteggio)[0]
            nome_file = scelto.rsplit("/", 1)[-1]
            bilingue = "-ef" in nome_file.lower()
            num = re.search(r"/(\d+)/?$", url_pub).group(1)
            trovate.append({
                "id": f"oiml-{tipo.lower()}{int(num):03d}",
                "ente": "OIML - Organizzazione Internazionale di Metrologia Legale",
                "titolo": titolo if titolo.startswith("OIML") else f"OIML {tipo} {num} - {titolo}",
                "edizione": f"file {nome_file} (edizione indicata nel documento)",
                "categoria": "oiml", "lingua_originale": "en", "testo_ufficiale_italiano": False,
                "url": scelto, "url_alternativi": [u for u in pdf if u != scelto][:3], "url_pagina": url_pub,
                "formato": "pdf", "colonne": 2 if bilingue else 1, "lingue_colonne": ["en", "fr"] if bilingue else None,
                "righe_di_servizio": [r"^OIML [RDG] [\d\-]+:?\d* ?\([EF/]+\)$", r"^\d{1,3}$"],
                "estrattore": "terminologia_oiml",
                "diritti": "da chiarire: documento OIML protetto da diritto d'autore; breve citazione con fonte o permesso dell'OIML",
                "in_vigore": True, "url_verificato": False, "scoperta_il": adesso(), "scoperta_da": indice,
            })
    return trovate


# Il sito OIML carica gli elenchi dei Documenti (D) e delle Guide (G) con un programma nella pagina,
# che chiede i dati a questo indirizzo (letto nel file publication_view.js del sito):
# id_type 2 = Documenti, 3 = Guide; id_status 1 = in vigore. La risposta è un elenco con
# riferimento ("D 2-en"), titolo e percorso del PDF ("en/files/pdf_d/d002-e07.pdf").
API_OIML = "https://www.oiml.org/en/@@API/publications?id_type={tipo}&id_status=1"
TIPI_API_OIML = [("D", 2), ("G", 3)]


def scopri_oiml_api() -> list[dict]:
    trovate = []
    for lettera, id_type in TIPI_API_OIML:
        indice = API_OIML.format(tipo=id_type)
        try:
            r = requests.get(indice, headers=INTESTAZIONI, timeout=60)
            dati = r.json() if r.status_code == 200 else None
        except (requests.RequestException, ValueError):
            dati = None
        if not dati or not isinstance(dati.get("publications"), list):
            print(f"--   catalogo OIML {lettera} (API): non raggiungibile")
            continue
        n = 0
        for pub in dati["publications"]:
            percorso = pub.get("url_en") or pub.get("url") or ""
            rif = _testo_pulito(pub.get("ref_en") or pub.get("ref") or "")
            m = re.match(rf"^{lettera}\s*(\d+)(?:-([\w]+))?", rif)
            if not percorso.lower().endswith(".pdf") or not m or pub.get("fileExists_en") is False:
                continue
            num, parte = int(m.group(1)), (m.group(2) or "").lower()
            if parte in ("en", "fr", "e", "f"):
                parte = ""
            url = urljoin("https://www.oiml.org/", percorso)
            nome_file = url.rsplit("/", 1)[-1]
            bilingue = "-ef" in nome_file.lower()
            titolo = _testo_pulito(pub.get("title") or "")
            breve = _testo_pulito(pub.get("shortTitle") or f"{lettera} {num}")
            edizione = pub.get("edition_en") or pub.get("edition")
            ident = f"oiml-{lettera.lower()}{num:03d}" + (f"-{parte}" if parte else "")
            trovate.append({
                "id": ident,
                "ente": "OIML - Organizzazione Internazionale di Metrologia Legale",
                "titolo": f"OIML {breve.split('(')[0].strip()} - {titolo}" if titolo else f"OIML {breve}",
                "edizione": str(edizione) if edizione else f"file {nome_file} (edizione indicata nel documento)",
                "categoria": "oiml", "lingua_originale": "en", "testo_ufficiale_italiano": False,
                "url": url, "url_alternativi": [], "url_pagina": "https://www.oiml.org/en/publications/" + ("documents" if lettera == "D" else "guides"),
                "formato": "pdf", "colonne": 2 if bilingue else 1, "lingue_colonne": ["en", "fr"] if bilingue else None,
                "righe_di_servizio": [r"^OIML [RDG] [\d\-]+:?\d* ?\([EF/]+\)$", r"^\d{1,3}$"],
                "estrattore": "terminologia_oiml",
                "diritti": "da chiarire: documento OIML protetto da diritto d'autore; breve citazione con fonte o permesso dell'OIML",
                "in_vigore": True, "url_verificato": False, "scoperta_il": adesso(), "scoperta_da": indice,
            })
            n += 1
        print(f"OK   catalogo OIML {lettera} (API): {n} pubblicazioni in vigore")
    return trovate


def scopri_welmec() -> list[dict]:
    for indice in CATALOGHI_WELMEC:
        z = pagina(indice)
        if z is None:
            continue
        trovate, visti = [], set()
        collegamenti = [(urljoin(indice, a["href"]), _testo_pulito(a.get_text())) for a in z.find_all("a", href=True)]
        # pagine di dettaglio delle guide (es. /guides-and-publications/guides/8-1): dentro c'è il PDF
        for h, testo in list(collegamenti):
            if re.search(r"/guides-and-publications/guides/[^/?#]+/?$", h) and h.rstrip("/") != indice.rstrip("/"):
                zd = pagina(h)
                if zd is None:
                    continue
                for a in zd.find_all("a", href=True):
                    hd = urljoin(h, a["href"])
                    if hd.lower().endswith(".pdf"):
                        collegamenti.append((hd, _testo_pulito(a.get_text()) or testo))
        # Sulla pagina il testo del collegamento è "Guide No. 8.1, Version 2020 (English)":
        # si tiene, per ogni numero di guida, solo l'edizione inglese più recente
        migliori: dict[str, tuple[int, str, str]] = {}
        for h, testo in collegamenti:
            if not h.lower().endswith(".pdf") or "/welmec/documents/guides/" not in h:
                continue
            m = re.search(r"Guide\s*No\.?\s*(\d{1,2}(?:[.,]\d{1,2})?)\s*,?\s*Version\s*(\d{4})", testo, re.I)
            if not m:
                continue
            if re.search(r"translation|french|german|serbian|spanish|russian|italian|\bFR\b|\bDE\b|\bRS\b|\bES\b", testo, re.I) and "english" not in testo.lower():
                continue
            numero, anno = m.group(1).replace(",", "."), int(m.group(2))
            if numero not in migliori or anno > migliori[numero][0]:
                migliori[numero] = (anno, h, testo)
        for numero, (anno, h, testo) in sorted(migliori.items(), key=lambda kv: [int(x) for x in kv[0].split(".")]):
            trovate.append({
                "id": f"welmec-guida-{numero.replace('.', '-')}",
                "ente": "WELMEC - Cooperazione europea in metrologia legale",
                "titolo": f"WELMEC Guide {numero} ({anno})",
                "edizione": str(anno), "categoria": "guida", "lingua_originale": "en",
                "testo_ufficiale_italiano": False, "url": h, "url_alternativi": [], "url_pagina": indice,
                "formato": "pdf", "colonne": 1,
                # La guida 8.1 è una tabella a cinque colonne che confronta i termini della MID con VIM, VIML e OIML:
                # il programma non la legge riga per riga (le colonne si mescolano); resta come fonte da consultare a vista
                "estrattore": None if numero == "8.1" else "terminologia_oiml",
                "nota": "Tabella di confronto tra i termini della MID e quelli di VIM, VIML, OIML: da consultare a vista, non letta dal programma." if numero == "8.1" else None,
                "diritti": "da chiarire: guida WELMEC; breve citazione con fonte", "in_vigore": True,
                "url_verificato": False, "scoperta_il": adesso(), "scoperta_da": indice,
            })
        if trovate:
            print(f"OK   catalogo WELMEC {indice}: {len(trovate)} guide")
            return trovate
        print(f"--   catalogo WELMEC {indice}: nessuna guida trovata")
    return []


def main() -> int:
    precedenti = {f["id"]: f for f in leggi_json(USCITA, {"fonti": []})["fonti"]}
    nuove = scopri_oiml() + scopri_oiml_api() + scopri_welmec()
    a_mano = leggi_json(DATI / "fonti.json", {"fonti": []})["fonti"]
    registrate = {f["id"] for f in a_mano}
    # lo stesso documento può essere registrato a mano con un id diverso (es. oiml-d1 e oiml-d001): comanda il file
    file_registrati = {str(f.get("url", "")).rsplit("/", 1)[-1].lower() for f in a_mano if f.get("url")}
    aggiunte = 0
    for f in nuove:
        if f["id"] in registrate or f["url"].rsplit("/", 1)[-1].lower() in file_registrati:
            continue  # già nel registro a mano: comanda quello
        if f["id"] not in precedenti:
            aggiunte += 1
        precedenti[f["id"]] = {**precedenti.get(f["id"], {}), **f}
    scrivi_json(USCITA, {"aggiornato_il": adesso(), "fonti": sorted(precedenti.values(), key=lambda x: x["id"])})
    print(f"Fonti scoperte in totale: {len(precedenti)} (nuove oggi: {aggiunte})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
