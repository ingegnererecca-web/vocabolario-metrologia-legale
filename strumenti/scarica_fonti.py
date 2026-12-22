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

from comune import (CACHE, DATI, REGISTRO_SCARICAMENTI, adesso, carica_fonti, file_cache,
                    file_testo, impronta, leggi_json, scrivi_json)
from simboli import correggi_pagina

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
    regex = [re.compile(s) for s in list(schemi) + _RIGHE_DI_SERVIZIO_COMUNI]
    return "\n".join(r for r in testo.split("\n") if not any(x.match(r.strip()) for x in regex))


# Intestazioni e piè di pagina che tornano uguali in intere famiglie di documenti (controllo di qualità del 17/12/2026):
# "OIML R 51-1: 2006 (E)", "OIML G 15 (ex P 9): 1997 (E)", "JCGM 100:2008", "© JCGM 2008", e nei manuali NIST l'avviso
# scritto in verticale che il lettore restituisce capovolto, una parola per riga
# ("7202-031.BH.TSIN/8206.01/gro.iod//:sptth", "morf", "egrahc", "fo", "eerf", "elbaliava", "si", "noitacilbup", "sihT").
_RIGHE_DI_SERVIZIO_COMUNI = [
    r"^OIML [RDGV] ?\d{1,3}(?:-\d{1,2})?(?: ?\(ex P ?\d+\))? ?: ?\d{4} ?\([EF]\)$",
    r"^(?:JCGM|OIML [RDGV]) ?\d{1,3}(?:-\d{1,2})?:\d{4}$",
    r"^© ?(?:JCGM|OIML|BIPM|WELMEC|ISO|IEC)\b.*$",
    r"^\S*//:sptth\S*$",
    r"^(?:morf|egrahc|fo|eerf|elbaliava|si|noitacilbup|sihT)$",
]


_CAMPI_LETTURA = ("colonne", "colonna_unica", "senza_tabelle", "lingue_colonne", "tolleranza_spazi", "scarta_testo_ruotato", "legature", "righe_di_servizio", "formato", "ricuci_sillabe", "scarta_pagine", "numeri_di_riga")


_VERSIONE_LETTURA = 6  # 6: simboli rimessi come stampati, intestazioni ripetute tolte, parole incollate divise; 4: colonne riconosciute da sole in ogni PDF; 2: scarto dei caratteri inclinati (filigrana diagonale della Gazzetta 2007); 3: sillabe ricucite in tutti i PDF


def impronta_lettura(fonte: dict) -> str:
    """Riassunto dei campi della fonte che cambiano il testo ricavato dal documento (non la definizione estratta)."""
    import hashlib
    import json as _json
    base = {k: fonte.get(k) for k in _CAMPI_LETTURA if fonte.get(k) is not None}
    # versione del lettore: si alza quando cambia il modo di leggere i PDF, così la cache si rinnova
    base["versione_lettura"] = _VERSIONE_LETTURA
    if fonte.get("lingua_originale") == "de":
        base["trattino_tedesco"] = 1  # «Mess-⏎und Eichrecht»: rilette le sole fonti tedesche
    return hashlib.sha256(_json.dumps(base, sort_keys=True, ensure_ascii=False).encode("utf-8")).hexdigest()[:16]


def _riga_mascherata(testo: str) -> str:
    return re.sub(r"\d+", "#", re.sub(r"\s+", "", testo))


def _righe_ai_margini(pagina) -> list[tuple[str, float, float]]:
    """Le righe stampate nel margine alto e basso della pagina (un decimo dell'altezza ciascuno):
    testo con i numeri mascherati, bordo superiore e inferiore."""
    alto, basso = pagina.height * 0.10, pagina.height * 0.90
    dentro = [c for c in pagina.chars if c["bottom"] <= alto or c["top"] >= basso]
    righe: list[list] = []
    for c in sorted((c for c in dentro if (c.get("text") or "").strip()), key=lambda c: (c["bottom"], c["x0"])):
        if righe and abs(c["bottom"] - righe[-1][0]["bottom"]) <= 2.5:
            righe[-1].append(c)
        else:
            righe.append([c])
    return [(_riga_mascherata("".join(c["text"] for c in sorted(r, key=lambda c: c["x0"]))),
             min(c["top"] for c in r), max(c["bottom"] for c in r)) for r in righe]


def intestazioni_ripetute(margini: list[list[tuple[str, float, float]]]) -> set[str]:
    """Intestazioni e piè di pagina: righe dei margini che tornano uguali (a parte i numeri) su almeno tre pagine
    e almeno una pagina su dieci ("OIML R 125: 1998 (E)", "17-3-2007 Supplemento ordinario alla GAZZETTA UFFICIALE…",
    "Handbook 44 – 2026 Appendix D", "- 7 -"). Sono impaginazione, non testo: lasciate lì finirebbero in mezzo alle definizioni.
    Le righe corte di sole parole ("Note", "Term Definition") e i numeri di voce ("3.12") non si toccano."""
    from collections import Counter
    quante = Counter(r for pagina in margini for r in {m[0] for m in pagina})
    soglia = max(3, len(margini) * 0.10)
    ripetute = set()
    for riga, n in quante.items():
        lettere = len(re.findall(r"[^\W\d_]", riga))
        if n < soglia or "#.#" in riga and lettere < 4 or re.search(r"(?i)term.*definition", riga):
            continue
        if lettere >= 8 or (lettere >= 4 and "#" in riga) or (lettere == 0 and "#" in riga and n >= len(margini) * 0.4):
            ripetute.add(riga)
    return ripetute


def _senza_intestazioni(pagina, margini, ripetute: set[str]):
    fasce = [(su, giu) for riga, su, giu in margini if riga in ripetute]
    if not fasce:
        return pagina
    alto, basso = pagina.height * 0.10, pagina.height * 0.90
    return pagina.filter(lambda o: o.get("object_type") != "char" or not (o["bottom"] <= alto or o["top"] >= basso)
                         or not any(su - 1 <= o["top"] and o["bottom"] <= giu + 1 for su, giu in fasce))


_SCRITTA_DI_TRAVERSO = re.compile(r"(?i)reference ?purposes? ?only|withdrawn|superseded|obsolete")


def _senza_scritta_di_traverso(pagina):
    """Le guide WELMEC ritirate hanno «Withdrawn - for reference purposes only» stampato in diagonale su ogni pagina:
    le sue lettere finirebbero dentro le parole («measurinug», «meterinog»). Si tolgono solo le lettere davvero ruotate
    (non il corsivo, che è solo inclinato) e solo se insieme formano quella scritta."""
    def ruotata(o):
        m = o.get("matrix") or (1, 0, 0, 1, 0, 0)
        return o.get("object_type") == "char" and abs(m[1]) > 0.05 and abs(m[2]) > 0.05
    scritta = re.sub(r"\s+", " ", "".join(c["text"] for c in pagina.chars if ruotata(c)))
    return pagina.filter(lambda o: not ruotata(o)) if _SCRITTA_DI_TRAVERSO.search(scritta) else pagina


_LEGATURE = {"ﬀ": "ff", "ﬃ": "ffi", "ﬄ": "ffl", "ﬁ": "fi", "ﬂ": "fl", "ﬅ": "st", "ﬆ": "st"}


def _dividi_parole_incollate(riga: list) -> list[str]:
    """Riga con parole incollate ("propertyofapairofrandomvariables", OIML G 1-102): se una parola è lunghissima
    si rilegge tutta la riga guardando lo spazio bianco tra una lettera e l'altra (più di un settimo del corpo)."""
    incollata = any(re.search(r"[a-zà-ÿ]{20,}", w["text"]) for w in riga)
    nuove = []
    for w in riga:
        pezzi, pezzo, prima = [], "", None
        for c in w.get("chars") or []:
            if prima is not None:
                corpo = max(c.get("size") or 10, prima.get("size") or 10)
                # anche in una riga normale: tra due caratteri diversi ("b" corsivo e "and" tondo, "14th" e "CGPM")
                # lo spazio stretto è uno spazio vero
                cambia = c.get("fontname") != prima.get("fontname") or abs((c.get("size") or 0) - (prima.get("size") or 0)) > 1
                lettere = c["text"].isalpha() and prima["text"].isalnum()
                if c["x0"] - prima["x1"] > 0.14 * corpo and (incollata or (cambia and lettere)):
                    pezzi.append(pezzo)
                    pezzo = ""
            pezzo += _LEGATURE.get(c["text"], c["text"])
            prima = c
        nuove.extend([*pezzi, pezzo] if pezzi else [w["text"]])
    return nuove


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


def _righe_per_linea_di_base(parole):
    """Raggruppa le parole in righe secondo la linea di base (il bordo inferiore):
    così maiuscole grandi e maiuscoletto della stessa riga restano insieme."""
    righe = []
    for w in sorted(parole, key=lambda w: (w["bottom"], w["x0"])):
        if righe and abs(w["bottom"] - righe[-1][0]["bottom"]) <= 2.5:
            righe[-1].append(w)
        else:
            righe.append([w])
    return [sorted(r, key=lambda w: w["x0"]) for r in righe]


def _carattere_dritto(c) -> bool:
    """Vero se il carattere non è ruotato né inclinato (matrice senza termini di rotazione)."""
    m = c.get("matrix")
    if not m or len(m) < 4:
        return bool(c.get("upright", True))
    return abs(m[1]) < 0.01 and abs(m[2]) < 0.01 and bool(c.get("upright", True))


def _testo_due_colonne_stessa_lingua(pagina, tolleranza_spazi: float = 3, scarta_ruotato: bool = False, numeri_di_riga: bool = False) -> str:
    """Pagina a due colonne nella stessa lingua (Gazzetta Ufficiale).

    Prima si decide se la pagina è davvero a due colonne: lo è se tra le parole di sinistra
    e quelle di destra resta una striscia bianca verticale larga almeno 6 punti (lo spazio
    tra le colonne). Se non c'è (pagina a tutta larghezza) le righe si tengono intere.
    In una pagina a due colonne le righe con una parola a cavallo della striscia bianca
    (titoli, intestazioni) si tengono intere e vengono messe prima; poi tutta la colonna
    sinistra, poi la destra. Le righe sono raggruppate per linea di base.
    """
    # tolleranza_spazi: sotto questa distanza (punti) due lettere stanno nella stessa parola;
    # le Gazzette più vecchie (2007) hanno spazi stretti e con il valore normale (3) le parole si incollano
    if scarta_ruotato:
        # le Gazzette del 2007 hanno la scritta diagonale "GAZZETTA UFFICIALE" stampata di traverso
        # sulla pagina: le sue lettere grandi, inclinate, finirebbero in mezzo alle righe
        # ("T Definizioni", "1. Z Ai fini", "dCella"). pdfplumber le considera "dritte" perché
        # l'inclinazione non è di 90 gradi: si guardano i termini di rotazione della matrice.
        pagina = pagina.filter(lambda o: o.get("object_type") != "char" or _carattere_dritto(o))
    parole = pagina.extract_words(keep_blank_chars=False, use_text_flow=False, x_tolerance=tolleranza_spazi, return_chars=True) or []
    if tolleranza_spazi == 3 and _parole_incollate(" ".join(w["text"] for w in parole)):
        # alcuni PDF (JCGM 102, GUM 6, legge sudafricana) hanno spazi strettissimi: con la tolleranza normale le parole
        # escono incollate ("forarandomvariableX"); si rilegge la pagina con una tolleranza più fine
        parole = pagina.extract_words(keep_blank_chars=False, use_text_flow=False, x_tolerance=1.5, return_chars=True) or parole
    if not parole:
        return ""
    if numeri_di_riga:
        # legge sudafricana: ogni cinque righe il margine porta il numero della riga (5, 10, 15…), che non è testo
        bordo = sorted(w["x1"] for w in parole if not w["text"].isdigit())
        bordo = bordo[int(len(bordo) * 0.98) - 1] if bordo else pagina.width
        parole = [w for w in parole if not (w["text"].isdigit() and int(w["text"]) % 5 == 0 and w["x0"] > bordo)]
    meta = _divisione_colonne(pagina)
    righe = _righe_per_linea_di_base(parole)
    sinistre = sorted(w["x1"] for w in parole if w["x1"] <= meta)
    destre = sorted(w["x0"] for w in parole if w["x0"] >= meta)
    if len(sinistre) < 10 or len(destre) < 10:
        return "\n".join(" ".join(_dividi_parole_incollate(ws)) for ws in righe)
    bordo_sx = sinistre[int(len(sinistre) * 0.98) - 1]
    bordo_dx = destre[int(len(destre) * 0.02)]
    striscia = bordo_dx - bordo_sx
    if striscia < 6:  # nessuna striscia bianca: pagina a tutta larghezza
        return "\n".join(" ".join(_dividi_parole_incollate(ws)) for ws in righe)
    # Controprova: in una pagina davvero a due colonne quasi nessuna riga di testo attraversa la striscia;
    # in una pagina a tutta larghezza la maggior parte delle righe la attraversa (anche se per caso uno spazio
    # tra due parole cade lì). Senza questa prova le pagine a tutta larghezza con margini irregolari
    # venivano spezzate in due (OIML R 91-1, premessa).
    righe_di_testo = [ws for ws in righe if len(ws) >= 4]
    if len(righe_di_testo) >= 6:
        non_attraversano = sum(1 for ws in righe_di_testo if not any(w["x0"] < meta < w["x1"] for w in ws))
        if non_attraversano < 0.9 * len(righe_di_testo):
            return "\n".join(" ".join(_dividi_parole_incollate(ws)) for ws in righe)
    # una parola "entra" nella striscia solo se la occupa per più di un quarto
    dentro_sx, dentro_dx = bordo_sx + striscia * 0.25, bordo_dx - striscia * 0.25
    intere, sx, dx = [], [], []
    for ws in righe:
        a_sinistra = [w for w in ws if w["x1"] <= meta]
        a_destra = [w for w in ws if w["x0"] >= meta]
        a_cavallo = [w for w in ws if w["x0"] < meta < w["x1"]]
        nella_striscia = [w for w in ws if (dentro_sx < w["x1"] < bordo_dx) or (bordo_sx < w["x0"] < dentro_dx)]
        if a_cavallo or nella_striscia:
            intere.append(" ".join(_dividi_parole_incollate(ws)))
        else:
            if a_sinistra:
                sx.append(" ".join(_dividi_parole_incollate(a_sinistra)))
            if a_destra:
                dx.append(" ".join(_dividi_parole_incollate(a_destra)))
    return "\n".join(intere + sx + dx)


def _righe_tabella_termini(pagina, attiva: bool) -> tuple[list[str], bool]:
    """Tabelle «Source | Term | Definition» (guide WELMEC 7.x): le voci stanno in celle, non in righe di testo,
    e il testo della pagina le mescola. Quando una pagina ha una tabella con intestazione "Term" e "Definition"
    (e nelle pagine seguenti finché la tabella continua) ogni riga esce come "[[VOCE]] termine" e, sotto, la definizione:
    il termine è la penultima cella piena, la definizione l'ultima. Restituisce le righe e se la tabella è ancora aperta."""
    try:
        tabelle = pagina.extract_tables() or []
    except Exception:
        return [], False
    if not tabelle:
        return [], False
    righe = []
    for tabella in tabelle:
        for riga in tabella:
            # dentro una cella le righe vanno a capo con le sillabe spezzate ("solu-⏎tion"): prima si ricuciono
            celle = [re.sub(r"\s+", " ", ricuci_sillabe(c or "")).strip() for c in riga]
            piene = [c for c in celle if c]
            if any(c.lower().startswith("term") for c in piene) and any(c.lower().startswith("definition") for c in piene):
                attiva = True
                continue
            if not attiva or len(piene) < 2:
                continue
            termine, definizione = piene[-2], piene[-1]
            if len(termine) > 90 or len(definizione) < 25 or len(termine) >= len(definizione):
                continue
            righe.append(f"[[VOCE]] {termine}\n{definizione}")
    return righe, attiva


def _parole_incollate(testo: str) -> bool:
    """Vero se il testo di una pagina ha troppo pochi spazi per essere prosa (meno di 8 ogni 100 caratteri)."""
    if len(testo) < 300:
        return False
    return testo.count(" ") / len(testo) < 0.08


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
    tabella_aperta = False
    with pdfplumber.open(io.BytesIO(contenuto)) as pdf:
        margini = [_righe_ai_margini(correggi_pagina(p)) for p in pdf.pages]
        ripetute = intestazioni_ripetute(margini)
        sp = re.compile(fonte["scarta_pagine"]) if fonte.get("scarta_pagine") else None
        for n, pagina in enumerate(pdf.pages, start=1):
            # pagine da scartare per intero (legge sudafricana: le pagine in tshivenda si alternano a quelle inglesi
            # e si riconoscono dall'intestazione, quindi si guardano prima di toglierla);
            # il segno [[PAGINA n]] resta, così la numerazione non cambia
            if sp and sp.search(pagina.extract_text() or ""):
                sinistra.append(f"\n[[PAGINA {n}]]\n")
                continue
            pagina = _senza_scritta_di_traverso(_senza_intestazioni(pagina, margini[n - 1], ripetute))
            if not fonte.get("senza_tabelle"):
                righe_tabella, tabella_aperta = _righe_tabella_termini(pagina, tabella_aperta)
                if righe_tabella:
                    sinistra.append(f"\n[[PAGINA {n}]]\n" + "\n".join(righe_tabella) + "\n")
            if colonne == 2 and fonte.get("lingue_colonne"):
                meta = _divisione_colonne(pagina)
                # within_bbox tiene solo le parole interamente dentro la metà: nessuna lettera
                # della colonna accanto finisce nella colonna sbagliata
                s = pagina.within_bbox((0, 0, meta, pagina.height)).extract_text() or ""
                d = pagina.within_bbox((meta, 0, pagina.width, pagina.height)).extract_text() or ""
                sinistra.append(f"\n[[PAGINA {n}]]\n" + s)
                destra.append(f"\n[[PAGINA {n}]]\n" + d)
            elif colonne == 2 or not fonte.get("colonna_unica"):
                # due colonne nella stessa lingua dichiarate (Gazzetta Ufficiale) oppure riconoscimento automatico
                # pagina per pagina (molti PDF OIML, es. D 2 e R 136-1, sono a due colonne senza che il registro lo dica);
                # una pagina a tutta larghezza resta intera. "colonna_unica": true nel registro spegne il riconoscimento.
                tolleranza = float(fonte.get("tolleranza_spazi", 3))
                testo_pagina = _testo_due_colonne_stessa_lingua(pagina, tolleranza, bool(fonte.get("scarta_testo_ruotato")), bool(fonte.get("numeri_di_riga")))
                sinistra.append(f"\n[[PAGINA {n}]]\n" + testo_pagina)
            else:
                sinistra.append(f"\n[[PAGINA {n}]]\n" + (pagina.extract_text() or ""))
    if colonne == 2 and fonte.get("lingue_colonne"):
        # bilingue: tutta la colonna sinistra (prima lingua), poi tutta la destra
        testo = "".join(sinistra) + "\n[[COLONNA DESTRA]]\n" + "".join(destra)
    else:
        # una colonna, oppure due colonne nella stessa lingua già messe in ordine pagina per pagina
        testo = "".join(sinistra)
    testo = _togli_righe_di_servizio(testo, fonte.get("righe_di_servizio", []))
    if fonte.get("legature"):
        testo = ripara_legature(testo)
    if fonte.get("ricuci_sillabe", True):
        testo = ricuci_sillabe(testo)
    return testo


# Prefissi che nei testi tecnici si scrivono davvero con il trattino ("non-automatic", "self-indicating"):
# se la riga finisce con uno di questi, il trattino resta.
_PREFISSI_CON_TRATTINO = re.compile(
    r"(?:\b(?:non|self|pre|post|re|co|multi|sub|anti|semi|inter|intra|over|under|cross|de|e|in|un|all|two|three|one|single|half|quasi|pseudo|auto|extra|ultra|micro|macro|low|high|long|short|full|part|dual|bi|tri|type|time|per|by|built|read|write|stand|stop|set|cut|on|off|ex))$",
    re.I,
)


_CONGIUNZIONE_TEDESCA = re.compile(r"(?:und|oder|bzw|sowie)\b")


def ricuci_sillabe(testo: str) -> str:
    """Parola spezzata a fine riga dal PDF ("mo-⏎tivi" → "motivi", richiesta di Maurizio del 17/12/2026).

    Si ricuce solo tra due lettere minuscole, e non dopo un prefisso che porta il trattino per davvero
    ("non-⏎automatic" resta "non-automatic"). Vale per tutti i PDF; una fonte può spegnerlo con ricuci_sillabe: false.
    """
    def unisci(m):
        prima, dopo = m.group(1), m.group(2)
        if _CONGIUNZIONE_TEDESCA.match(testo, m.start(2)):  # «Mess- und Eichrecht»: il trattino sta per la parola comune
            return prima + "- " + dopo
        if _PREFISSI_CON_TRATTINO.search(prima):
            return prima + "-" + dopo
        return prima + dopo
    return re.sub(r"([a-zà-ÿA-Z][a-zà-ÿ]*)-\n([a-zà-ÿ])", unisci, testo)


# Parole italiane che finiscono davvero in -fi/-ffi: dopo di loro lo spazio è vero e non va tolto
_PAROLE_IN_FI = {"baffi", "graffi", "tuffi", "soffi", "sbuffi", "ciuffi", "tartufi", "scafi", "orafi", "fotografi", "geografi", "paragrafi", "sottoparagrafi", "telegrafi", "autografi", "calligrafi", "cinematografi", "catastrofi", "apostrofi", "filosofi"}


def ripara_legature(testo: str) -> str:
    """Nei PDF della Gazzetta Ufficiale le legature "fi", "fl", "ffi" escono seguite da uno spazio
    ("Defi nizioni", "infl uenza", "Uffi ciale"). Si toglie quello spazio quando la lettera prima
    è una lettera e quella dopo è minuscola, salvo le poche parole italiane che finiscono in -fi."""
    def ricuci(m):
        parola = m.group(1)
        if parola.lower() in _PAROLE_IN_FI:
            return m.group(0)
        return parola + m.group(2)
    return re.sub(r"(\w*(?:ffi|ffl|fi|fl)) ([a-zà-ÿ])", ricuci, testo)


def testo_da_html(contenuto: bytes) -> str:
    zuppa = BeautifulSoup(contenuto, "html.parser")
    for tag in zuppa(["script", "style", "nav", "header", "footer"]):
        tag.decompose()
    return zuppa.get_text("\n")


def _prova(url: str, minimo: int = MINIMO_BYTE) -> tuple[requests.Response | None, str | None]:
    r = None
    for tentativo in range(3):  # alcuni siti (Gazzetta Ufficiale) rispondono male se interrogati di seguito
        try:
            r = requests.get(url, headers=INTESTAZIONI, timeout=90, allow_redirects=True)
        except requests.RequestException as e:
            if tentativo == 2:
                return None, f"rete: {e}"
            time.sleep(5 * (tentativo + 1))
            continue
        if r.status_code == 200 and len(r.content) >= minimo and not (r.content[:5] != b"%PDF-" and "pdf" in r.headers.get("Content-Type", "")):
            break
        if r.status_code in (401, 403, 404, 410):  # il documento non c'è: inutile riprovare
            break
        time.sleep(5 * (tentativo + 1))
    if r is None:
        return None, "rete: nessuna risposta"
    if r.status_code != 200:
        return r, f"risposta HTTP {r.status_code}"
    if len(r.content) < minimo:
        return r, f"risposta troppo corta ({len(r.content)} byte): pagina di attesa o di errore"
    return r, None


FONTI_CARICATE = DATI / "fonti_caricate"  # documenti scaricati a mano da una persona (siti che rifiutano i programmi)


def documento_caricato_a_mano(fonte: dict) -> dict | None:
    """Se una persona ha messo in dati/fonti_caricate/<id>.pdf (o .html) la copia ufficiale di una fonte che il
    programma non riesce a scaricare, si usa quella: letta, archiviata e verificata come le altre, ma il registro
    dice chiaramente che è stata fornita a mano e da quale indirizzo ufficiale dichiara di venire."""
    for formato in ("pdf", "html", "htm", "xml", "txt"):
        f = FONTI_CARICATE / f"{fonte['id']}.{formato}"
        if f.exists() and f.stat().st_size > 0:
            contenuto = f.read_bytes()
            fmt = "pdf" if contenuto[:5] == b"%PDF-" else "html"
            try:
                testo = testo_da_pdf(contenuto, fonte) if fmt == "pdf" else testo_da_html(contenuto)
            except Exception as e:
                return {"id": fonte["id"], "url": fonte.get("url"), "quando": adesso(), "ok": False,
                        "errore": f"documento caricato a mano non leggibile ({type(e).__name__})", "caricato_a_mano": str(f.name)}
            atteso = fonte.get("controllo_contenuto")
            if atteso and " ".join(atteso.split()) not in " ".join(testo.split()):
                return {"id": fonte["id"], "url": fonte.get("url"), "quando": adesso(), "ok": False,
                        "errore": f"il documento caricato a mano non contiene il testo atteso «{atteso}»", "caricato_a_mano": str(f.name)}
            file_cache(fonte["id"], fmt).write_bytes(contenuto)
            file_testo(fonte["id"]).write_text(testo, encoding="utf-8")
            return {"id": fonte["id"], "url": fonte.get("url"), "quando": adesso(), "ok": True, "http": None,
                    "url_usato": fonte.get("url"), "caricato_a_mano": str(f.name),
                    "tentativi": [f"dati/fonti_caricate/{f.name} -> ok (copia fornita a mano da una persona)"],
                    "sha256": impronta(contenuto), "byte": len(contenuto), "formato": fmt}
    return None


def scarica(fonte: dict) -> dict:
    """Prova l'indirizzo principale e poi quelli alternativi; si ferma al primo documento valido."""
    a_mano = documento_caricato_a_mano(fonte)
    if a_mano:
        return a_mano
    esito = {"id": fonte["id"], "url": fonte.get("url"), "quando": adesso()}
    indirizzi = [u for u in [fonte.get("url"), *fonte.get("url_alternativi", [])] if u]
    if not indirizzi:
        esito.update(ok=False, errore="indirizzo mancante nel registro")
        return esito
    r, errore, tentativi, testo, formato = None, None, [], "", fonte.get("formato", "html")
    atteso = fonte.get("controllo_contenuto")
    ripiego = None  # ultimo documento leggibile ma senza il testo atteso: si tiene per la diagnostica
    for url in indirizzi:
        r, errore = _prova(url, int(fonte.get("minimo_byte") or MINIMO_BYTE))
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
    esito.update(ok=True, sha256=impronta(contenuto), byte=len(contenuto), url_finale=r.url, formato=formato)
    return esito


def parti_oiml(contenuto: bytes, testo: str, fonte: dict) -> list[dict]:
    """Molte pubblicazioni OIML in più parti hanno un PDF "copertina" di una pagina che
    rimanda ai file delle parti (es. R 76-1:2006, R 76-2:2007). Qui si ricavano le parti:
    1) dai collegamenti presenti nel PDF; 2) dai codici "R 76-1:2006" scritti nel testo,
    tradotti nel nome del file secondo lo schema dell'OIML (r076-1-e06.pdf).
    Le parti diventano fonti a sé, scaricate e lette come tutte le altre.
    """
    if fonte.get("categoria") != "oiml" or len(testo) > 3000 or fonte.get("parte_di"):
        return []
    import pdfplumber
    indirizzi: list[str] = []
    try:
        with pdfplumber.open(io.BytesIO(contenuto)) as pdf:
            for pagina in pdf.pages:
                for h in (pagina.hyperlinks or []):
                    u = h.get("uri") or ""
                    if u.lower().endswith(".pdf") and u not in indirizzi:
                        indirizzi.append(u)
    except Exception:
        pass
    base = fonte["url"].rsplit("/", 1)[0]
    m_num = re.search(r"/([rdg])(\d{3})", fonte["url"])
    if m_num:
        lettera, num = m_num.group(1), m_num.group(2)
        for m in re.finditer(r"\b[RDG]\s*" + str(int(num)) + r"((?:-\d+(?:/-?\d+)*))\s*:\s*(\d{4})", testo):
            parti = m.group(1).replace("/-", "-").replace("/", "-").strip("-").replace("--", "-")
            anno = m.group(2)[2:]
            for u in (f"{base}/{lettera}{num}-{parti}-e{anno}.pdf", f"{base}/{lettera}{num}-{parti}-ef{anno}.pdf"):
                if u not in indirizzi:
                    indirizzi.append(u)
    nuove = []
    for u in indirizzi:
        nome = u.rsplit("/", 1)[-1]
        m = re.search(r"^([rdg]\d{3})-((?:\d+-)*\d+)-(e|ef)(\d{2})\.pdf$", nome)
        if not m:
            continue
        idp = f"oiml-{m.group(1)}-{m.group(2)}"
        if any(n["id"] == idp for n in nuove):
            continue
        bilingue = m.group(3) == "ef"
        nuove.append({**{k: v for k, v in fonte.items() if k not in ("url_alternativi", "scoperta_da")},
                      "id": idp, "titolo": f"{fonte['titolo']} - parte {m.group(2).replace('-', '/')} (file {nome})",
                      "url": u, "url_alternativi": [u.replace("-e", "-ef") if not bilingue else u.replace("-ef", "-e")],
                      "colonne": 2 if bilingue else 1, "lingue_colonne": ["en", "fr"] if bilingue else None,
                      "parte_di": fonte["id"], "scoperta_il": adesso(), "scoperta_da": "copertina " + fonte["url"]})
    return nuove


def _ore_da(quando: str | None) -> float:
    """Ore passate da un istante scritto come nel registro (ISO 8601); infinito se manca o non si legge."""
    from datetime import datetime, timezone
    if not quando:
        return float("inf")
    try:
        t0 = datetime.fromisoformat(quando.replace("Z", "+00:00"))
        if t0.tzinfo is None:
            t0 = t0.replace(tzinfo=timezone.utc)
        return (datetime.now(timezone.utc) - t0).total_seconds() / 3600
    except ValueError:
        return float("inf")


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--solo", help="scarica solo questa fonte")
    p.add_argument("--riusa-ore", type=float, default=0,
                   help="se una fonte è stata scaricata bene da meno di queste ore e il testo è in cache, non la riscarica (0 = riscarica sempre)")
    a = p.parse_args()
    CACHE.mkdir(parents=True, exist_ok=True)
    registro = leggi_json(REGISTRO_SCARICAMENTI, {})
    fonti = carica_fonti()
    scoperte_file = CACHE.parent / "fonti_scoperte.json"
    scoperte = leggi_json(scoperte_file, {"fonti": []})
    ids_scoperte = {f["id"] for f in scoperte["fonti"]}
    cambiati, falliti = [], []
    coda = list(fonti.items())
    while coda:
        id_fonte, fonte = coda.pop(0)
        if a.solo and id_fonte != a.solo:
            continue
        prima = registro.get(id_fonte) or {}
        # Il documento in cache si riusa solo se anche il modo di leggerlo è lo stesso: se cambiano colonne,
        # tolleranza degli spazi, testo ruotato o ritaglio, il testo va rifatto dal documento originale.
        impronta = impronta_lettura(fonte)
        if a.riusa_ore and prima.get("ok") and prima.get("url") == fonte.get("url") and file_testo(id_fonte).exists() \
                and _ore_da(prima.get("quando")) < a.riusa_ore and prima.get("impronta_lettura") == impronta:
            esito = dict(prima, riusato=True, impronta_lettura=impronta)
            print(f"=    {id_fonte}: riusato dalla cache (scaricato {prima.get('quando', '')[:16]})")
        else:
            esito = scarica(fonte)
            esito["impronta_lettura"] = impronta
        if esito.get("ok"):
            try:
                nuove = parti_oiml(file_cache(id_fonte, "pdf").read_bytes() if file_cache(id_fonte, "pdf").exists() else b"",
                                   file_testo(id_fonte).read_text(encoding="utf-8"), fonte)
            except Exception as e:
                nuove = []
                print(f"--   {id_fonte}: ricerca delle parti non riuscita ({e})")
            for n in nuove:
                if n["id"] in fonti or n["id"] in ids_scoperte:
                    continue
                fonti[n["id"]] = n
                scoperte["fonti"].append(n); ids_scoperte.add(n["id"])
                coda.append((n["id"], n))
                print(f"+    {id_fonte}: trovata la parte {n['id']} -> {n['url']}")
            if nuove:
                esito["parti"] = [n["id"] for n in nuove]
        precedente = registro.get(id_fonte, {})
        if esito.get("ok") and precedente.get("sha256") and precedente["sha256"] != esito["sha256"]:
            esito["cambiato_dal"] = precedente.get("quando")
            cambiati.append(id_fonte)
        if not esito.get("ok"):
            falliti.append(f"{id_fonte}: {esito.get('errore')}")
        registro[id_fonte] = esito
        print(("OK   " if esito.get("ok") else "ERR  ") + id_fonte, esito.get("errore", esito.get("sha256", "")))
    scrivi_json(REGISTRO_SCARICAMENTI, registro)
    scoperte["aggiornato_il"] = adesso()
    scrivi_json(scoperte_file, scoperte)
    if cambiati:
        print("\nATTENZIONE, documenti cambiati dall'ultimo scaricamento:", ", ".join(cambiati))
    if falliti:
        print("\nFonti non scaricate (le loro schede restano 'da verificare'):\n  " + "\n  ".join(falliti))
    return 0


if __name__ == "__main__":
    sys.exit(main())
