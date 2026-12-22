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
                    leggi_json, rimetti_segni, scrivi_json, slug)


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
    s = re.sub(r"(?<=[a-z]-)[ \t]*\n[ \t]*(?=[A-Z][a-z])", "", s)  # «Law-⏎Enforcement Equipment»: il trattino è della parola
    s = rimetti_segni(s)
    return re.sub(r"\s+", " ", s).strip()


# Titolo di capitolo o di gruppo rimasto in coda all'ultima voce prima del titolo ("CAPO II⏎ACCREDITAMENTO",
# "4. Classification of measuring instruments", "PERFORMANCE TERMS", "SECCIÓN 3⏎NORMALIZACIÓN", "Section III-B4. …"):
# non è parte della definizione (regola 4: né una parola in meno né una in più della fonte)
_TITOLO_IN_CODA = re.compile(
    r"(?m)^[ \t]*(?:(?:CAPO|Capo|CAP[IÍ]TULO|SECCI[OÓ]N|SEZIONE|CHAPTER|TITOLO|T[IÍ]TULO)[ \t\xa0]+[A-Z]{0,2}\d*[A-Z]*\b[^\n;]{0,120}$"
    r"|Section[ \t]+[IVX]+-[A-Z]\d+(?:\.\d+)?\."
    r"|Figure[ \t]+\d+[ \t]*$"
    r"|(?:[A-Z][ \t]*\n[ \t]*)?Fig\.[ \t]+\d+[ \t]+[A-Z][a-z]"  # didascalia di un disegno
    r"|\d{1,2}\.\d{1,2}\.[ \t]+[A-Z][a-z]+(?:[ \t]+[a-z]+){1,6}[ \t]*$(?=\n[A-Z])"  # «4.2. Permitted weighing instruments⏎A weighing…»
    r"|\d{1,2}\.[ \t]+[A-Z][a-z]+(?:[ \t]+[a-z]+){2,8}[ \t]*$(?=\s*\Z)"
    r"|\d{1,2}\.\d{1,2}[ \t]+[A-Z][a-z]+[ \t]+terms[ \t]*$(?=\s*\Z))")  # «2.3 Performance terms» dopo l'ultima voce
_RIGA_MAIUSCOLA_IN_CODA = re.compile(r"(?<=[.;:)\]a-z])[ \t]*\n[ \t]*(?:\d{1,2}[ \t]+)?[A-ZÀ-Ý]{4,}(?:[ \t,&’'-]+[A-ZÀ-Ý]{2,}){1,8}[ \t]*\s*\Z")


def _senza_titoli_in_coda(corpo: str) -> str:
    """Toglie il titolo che segue l'ultima voce di un gruppo. Lavora sulle righe del documento, prima che
    gli a capo spariscano; la prima riga (il termine) non si tocca mai."""
    prima = corpo.find("\n", 1)
    if prima < 0:
        return corpo
    for m in _TITOLO_IN_CODA.finditer(corpo, prima + 1):
        # se prima c'è una parentesi ancora aperta è un rimando dentro la frase («(see NIST Handbook 130, UPLR⏎Section IV-A6. …)»)
        if corpo.count("(", 0, m.start()) <= corpo.count(")", 0, m.start()):
            corpo = corpo[:m.start()]
            break
    pulito = re.sub(r"\[\[PAGINA \d+\]\]\s*\Z", "", corpo)
    m = _RIGA_MAIUSCOLA_IN_CODA.search(pulito, prima)
    return pulito[:m.start()] if m else corpo


_NUM_ART = r"([A-Z]?\d+(?:\s*-?\s*(?:bis|ter|quater|quinquies))?)"
_TIT_PAR = r"\s*\.?\s*\(\s*[^)\n]{2,80}\)\s*\.?\s*(?:—|-|–)?"
ART_TITOLO = re.compile(
    r"(?m)^\s*[«\"“]?\s*(Articolo|Art\.)\s*" + _NUM_ART + r"(?:" + _TIT_PAR + r"\s*$|\s*\.?\s*$|" + _TIT_PAR[:-1] + r"|\s*\.?\s*Defi\s?nizioni\s*\.?\s*$)"
)


def _sezioni_definizioni(testo: str):
    """Restituisce (articolo, inizio, fine) per ogni articolo intitolato 'Definizioni'.

    Riconosce sia il titolo su due righe ("Art. 2." / "Definizioni") sia quello in riga,
    tipico delle leggi che sostituiscono articoli di altre leggi: "«Art. 2 (Definizioni). — 1. ...".
    """
    titoli = list(ART_TITOLO.finditer(testo))
    for i, m in enumerate(titoli):
        fine = titoli[i + 1].start() if i + 1 < len(titoli) else len(testo)
        tipo = m.group(1)
        numero = re.sub(r"\s+", "", m.group(2))
        intestazione = m.group(0)
        corpo = testo[m.end():fine]
        # "Defi nizioni": nei PDF della Gazzetta la legatura "fi" esce seguita da uno spazio
        # "Art. 2 (Definizioni)" oppure, nelle note della Gazzetta che riportano l'articolo vigente, "“Art. 3. Definizioni."
        if re.search(r"(?:\(\s*|\.\s*)Defi\s?nizion", intestazione) or re.match(r"\s*(\(?\s*)?Defi\s?nizion", corpo):
            # l'articolo finisce anche a un titolo di articolo scritto in altro modo ("“Art. 16. Vigilanza del mercato."
            # nelle note della Gazzetta): le lettere dell'articolo seguente non sono definizioni
            altro = _QUALSIASI_ART.search(testo, m.end(), fine)
            if altro:
                fine = altro.start()
            yield f"{tipo} {numero}", m.end(), fine


_QUALSIASI_ART = re.compile(r"(?m)^\s*[«\"“]?\s*(?:Articolo|Art\.)\s*\d+(?:\s*-?\s*(?:bis|ter|quater|quinquies))?\s*[.)]?\s+\S")
_INTENDE_PER = re.compile(r"(?i)(?:s[’']\s*intende|si intende|si intendono|valgono le seguenti definizioni)[^\n]{0,40}:")
_PROSSIMO_ARTICOLO = re.compile(r"(?m)^\s*Articolo\s+\d+")


def _sezioni_ue(testo: str):
    """Gli articoli 'Definizioni' e, se non ce ne sono, i paragrafi 'Ai fini della presente direttiva s'intende per:'
    (direttive più vecchie, come la 2009/23/CE, dove le definizioni stanno nell'articolo 2 senza titolo)."""
    trovate = list(_sezioni_definizioni(testo))
    if trovate:
        yield from trovate
        return
    for m in _INTENDE_PER.finditer(testo):
        prima = testo[:m.start()]
        art = re.findall(r"(?m)^\s*Articolo\s+(\d+)", prima)
        m2 = _PROSSIMO_ARTICOLO.search(testo, m.end())
        yield f"Articolo {art[-1] if art else '?'}", m.end(), (m2.start() if m2 else len(testo))


def atto_ue_definizioni(testo: str, fonte: dict) -> list[dict]:
    """Atti UE in italiano: '1) «termine»: definizione;'"""
    risultati = []
    for articolo, inizio, fine in _sezioni_ue(testo):
        blocco = testo[inizio:fine]
        voci = list(re.finditer(r"(?m)^\s*(\d+)\)\s*«([^»]+)»\s*:?", blocco))
        if not voci:  # atti più vecchi: lettere a), b) ... con o senza virgolette
            voci = list(re.finditer(r"(?m)^\s*([a-z]{1,2})\)\s*[«\"“]?([^«»\"“”:;,\n]{2,120}?)[»\"”]?\s*[:,]", blocco))  # 2004/22/CE: a) "termine", definizione
        for j, v in enumerate(voci):
            fine_voce = voci[j + 1].start() if j + 1 < len(voci) else len(blocco)
            risultati.append({
                "numero": v.group(1),
                "termine": _pulisci(v.group(2)),
                "testo_verbatim": _pulisci(_senza_titoli_in_coda(blocco[v.start():fine_voce].lstrip())),
                "riferimento": f"{articolo}, punto {v.group(1)}",
                "pagina": None,
                "estratto_fonte": _estratto(testo, inizio + v.start(), inizio + fine_voce),
            })
    risultati.extend(allegati_ue_definizioni(testo, fonte))
    return risultati


# Definizioni negli allegati degli atti UE (es. direttiva 2014/32/UE: Allegato I e allegati MI-001…MI-010):
# un titolo "DEFINIZIONI", poi coppie "riga breve del termine" + "paragrafo della definizione",
# fino al prossimo titolo in maiuscolo (es. "REQUISITI SPECIFICI").
_ALLEGATO_UE = re.compile(r"(?m)^[ \t]*ALLEGATO[ \t]+(MI-\d{3}|[IVXLC]+|[A-H]\d?|\d+)[ \t]*$")
_TITOLO_DEFINIZIONI_ALLEGATO = re.compile(r"(?m)^[ \t]*DEFINIZIONI[ \t]*$")


def _righe_allegato(blocco: str):
    """Righe non vuote del blocco con la loro posizione; una riga con una parentesi aperta
    e non chiusa (es. 'Portata minima (Q' / '1' / ')', dove il pedice sta su una riga a sé)
    viene ricucita con le righe seguenti fino alla chiusura."""
    righe = []
    for m in re.finditer(r"[^\n]+", blocco):
        r = m.group(0).strip()
        if not r:
            continue
        if righe and righe[-1][1].count("(") > righe[-1][1].count(")") and len(righe[-1][1]) < 120:
            ini, prec, _ = righe[-1]
            sep = "" if (prec.endswith("(") or re.search(r"\([A-Za-z]{0,3}$", prec) or r.startswith(")")) else " "
            righe[-1] = (ini, prec + sep + r, m.end())
            continue
        righe.append((m.start(), r, m.end()))
    return righe


# "Un contatore di energia termica è uno strumento destinato a..." (MI-003, MI-004): il termine sta dentro la frase
_TERMINE_E_DEFINIZIONE_IN_RIGA = re.compile(
    r"^([A-ZÀ-Ü][\w’'/-]*(?:\s+[a-zà-ü][\w’'/-]*){0,7}(?:\s+\([A-Za-z]\w{0,4}\))?)\s+(?:[A-ZÀ-Ü][\w’'-]+|È)\s.{20,}$")
_TERMINE_IN_FRASE = re.compile(r"^(?:Un|Una|Uno|Il|Lo|La|L[’'])\s+([^,;:()]{3,60}?)\s+(?:è|e')\s+(?:un|uno|una|lo|la|il|l[’'])\s+(?!o\b)")


def _e_titolo_maiuscolo(riga: str) -> bool:
    lettere = re.sub(r"[^A-Za-zÀ-ÿ]", "", riga)
    return len(lettere) >= 8 and lettere.isupper()


def _e_riga_termine(riga: str) -> bool:
    if len(riga) > 80 or _e_titolo_maiuscolo(riga):
        return False
    if re.search(r"[.;:]$", riga) or re.match(r"^[—–-]|^\d+[.)]|^[a-z]\)|^=|^\(|^[A-Za-z]{1,3}$", riga):
        return False
    return bool(re.match(r"^[A-ZÀ-Ü]", riga)) and len(re.sub(r"[^A-Za-zÀ-ÿ]", "", riga)) >= 3 and len(riga.split()) <= 10


def _voce_allegato(testo, base, ini_rel, fin_rel, termine, nome):
    ini, fin = base + ini_rel, base + fin_rel
    verbatim = _pulisci(testo[ini:fin])
    # pedici spezzati su più righe nell'HTML: "(Q 1 )" -> "(Q1)", "(Q min )" -> "(Qmin)"
    verbatim = re.sub(r"\(([A-Za-z]{1,2}) (\w{1,3}) \)", r"(\1\2)", verbatim)
    return {
        "numero": None,
        "termine": termine,
        "testo_verbatim": verbatim,
        "riferimento": f"{nome}, Definizioni",
        "pagina": None,
        "estratto_fonte": _estratto(testo, ini, fin),
    }


def allegati_ue_definizioni(testo: str, fonte: dict) -> list[dict]:
    risultati = []
    allegati = list(_ALLEGATO_UE.finditer(testo))
    for i, a in enumerate(allegati):
        fine_allegato = allegati[i + 1].start() if i + 1 < len(allegati) else len(testo)
        corpo = testo[a.end():fine_allegato]
        titolo = re.search(r"\S[^\n]*", corpo)
        sigla = re.search(r"\((MI-\d{3})\)", titolo.group(0)) if titolo else None
        nome = f"Allegato {a.group(1)}" + (f" ({sigla.group(1)})" if sigla and not a.group(1).startswith("MI-") else "")
        for d in _TITOLO_DEFINIZIONI_ALLEGATO.finditer(corpo):
            blocco = corpo[d.end():]
            righe = _righe_allegato(blocco)
            # il blocco finisce al primo titolo in maiuscolo
            fine = len(righe)
            for k, (_, r, _) in enumerate(righe):
                if _e_titolo_maiuscolo(r):
                    fine = k
                    break
            righe = righe[:fine]
            k = 0
            while k < len(righe):
                _, r, _ = righe[k]
                if _e_riga_termine(r) and k + 1 < len(righe) and not _e_riga_termine(righe[k + 1][1]) and len(righe[k + 1][1]) >= 20:
                    j = k + 1
                    while j < len(righe) and not _e_riga_termine(righe[j][1]):
                        j += 1
                    risultati.append(_voce_allegato(testo, a.end() + d.end(), righe[k][0], righe[j - 1][2], _pulisci(r), nome))
                    k = j
                    continue
                f = _TERMINE_IN_FRASE.match(r)
                if f and len(f.group(1).split()) >= 2 and len(r) >= 40:
                    risultati.append(_voce_allegato(testo, a.end() + d.end(), righe[k][0], righe[k][2], _pulisci(f.group(1)), nome))
                    k += 1
                    continue
                # direttiva 2004/22/CE: termine e definizione sulla stessa riga ("Portata minima (Q1) La portata d'acqua minima…")
                u = _TERMINE_E_DEFINIZIONE_IN_RIGA.match(r)
                if u and len(r) > 80:
                    risultati.append(_voce_allegato(testo, a.end() + d.end(), righe[k][0], righe[k][2], _pulisci(u.group(1)), nome))
                k += 1
    return risultati


# Lettere che non introducono un termine ma una modifica normativa ("f) all'articolo 3, il comma 1 è sostituito")
_NON_E_UN_TERMINE = re.compile(r"^(?:all[’']articolo|dopo (?:l[’']articolo|il comma)|l[’']articolo|il comma|la lettera|le parole|al comma|alla lettera)\b|\b(?:è|sono) (?:sostituit|inserit|abrogat|soppress|aggiunt)", re.I)


def atto_it_definizioni(testo: str, fonte: dict) -> list[dict]:
    """Leggi italiane: 'a) «termine»: ...' oppure 'a) termine: ...'"""
    risultati = []
    for articolo, inizio, fine in _sezioni_definizioni(testo):
        blocco = testo[inizio:fine]
        # lettere anche "h-nonies", "i-decies"; termine tra virgolette anche a cavallo di due righe ("strumento per pesare a
        # funzionamento non au-⏎tomatico") e con un secondo nome dopo "o" («… o “strumento”:», d.lgs. 83/2016)
        voci = list(re.finditer(r"(?m)^\s*([a-z]{1,2}(?:\s*-\s*(?:bis|ter|quater|quinquies|sexies|septies|octies|nonies|decies|undecies|duodecies|terdecies|quaterdecies))?)\s*\)\s*\n?\s*(?:«([^»]{2,120}?)»|[\"“]([^\"”]{2,120}?)[\"”](?:\s*(?:o|oppure)\s*[\"“][^\"”\n]{1,60}[\"”])?|([^«»\"“”:;,\n]{2,120}?))\s*[:,]", blocco))
        for j, v in enumerate(voci):
            fine_voce = voci[j + 1].start() if j + 1 < len(voci) else len(blocco)
            termine = _pulisci(v.group(2) or v.group(3) or v.group(4))
            if _NON_E_UN_TERMINE.search(termine):
                continue  # lettera di un articolo che modifica un altro atto, non una definizione
            risultati.append({
                "numero": re.sub(r"\s+", "", v.group(1)),
                "termine": termine,
                "testo_verbatim": _pulisci(_senza_titoli_in_coda(blocco[v.start():fine_voce].lstrip())),
                "riferimento": f"{articolo}, lettera {re.sub(r'\\s+', '', v.group(1))})",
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
    # "2.39 (6.11)" e "2.42 (6.10 Note 2)" nel VIM: tra parentesi il numero della vecchia edizione
    voci = list(re.finditer(r"(?m)^\s*([A-Z]?\d{1,2}\.\d{1,3})(?:\s*\([^()\n]{1,30}\))?\s*$\n^(?!\[\[)(.+)$", testo))
    for j, v in enumerate(voci):
        fine_voce = voci[j + 1].start() if j + 1 < len(voci) else len(testo)
        corpo = testo[v.start():fine_voce]
        # La voce finisce dove cominciano note, esempi o rimandi: quelli restano nell'estratto
        corpo = re.split(r"(?m)^\s*(NOTE|Note|NOTA|EXAMPLE|Example|ESEMPIO|Esempio|\[OIML|\[JCGM|\[ISO|\[IEC)\b", corpo)[0]
        definizione = _pulisci(_senza_titoli_in_coda(corpo))
        if len(definizione) < 15:
            continue
        # Termine spezzato su due righe ("metrological compatibility of" / "measurement results", VIM 2.47):
        # la riga del termine che finisce con una parola di legamento continua sulla riga dopo
        termine = _pulisci(v.group(2))
        righe_dopo = corpo[v.end() - v.start():].split("\n")[1:]
        for riga in righe_dopo[:2]:
            if not _termine_tronco(termine) or not riga.strip() or riga.startswith("[["):
                break
            termine = _pulisci(termine + " " + riga)
        risultati.append({
            "numero": v.group(1),
            "termine": termine,
            "testo_verbatim": definizione,
            "riferimento": f"voce {v.group(1)}",
            "pagina": _pagina_di(testo, v.start()),
            "estratto_fonte": _estratto(testo, v.start(), fine_voce),
            "da_controllare_a_vista": True,
        })
    return risultati


def _sembra_titolo_di_capitolo(titolo: str) -> bool:
    """Un titolo di capitolo ("3 Terminology", "6 Metrological requirements") non è una frase.
    Si scartano le note numerate ("3 The calorific value should be determined on a mass…"),
    le righe di formula ("1 CV = calorific value", "1 N i") e le righe spezzate a metà frase:
    prese per titoli, chiudevano la sezione di terminologia a metà (OIML R 140 si fermava a T.1.15)."""
    t = titolo.strip()
    # i documenti più vecchi chiudono il titolo con un punto ("2. Definitions."): un titolo di una o due parole resta tale
    if t.endswith(".") and len(t.split()) <= 3 and re.fullmatch(r"[A-Za-z ,/-]+\.", t):
        t = t[:-1]
    if "=" in t or t.endswith((".", ";", ",")):
        return False
    if _FRASE.search(t):
        return False
    parole = re.findall(r"[^\W\d_]{4,}", t)
    return len(parole) >= 1


def terminologia_oiml(testo: str, fonte: dict) -> list[dict]:
    """Raccomandazioni e Documenti OIML, guide WELMEC: sezione 'Terminology' con voci numerate.

    Voci del tipo 'T.1.1 Weighing instrument' oppure '2.1 Transportable measuring tank' (numero e
    termine sulla stessa riga, definizione nelle righe seguenti) oppure, nei documenti più vecchi,
    numero su una riga e termine su quella dopo. Si legge solo la sezione di terminologia: dal titolo
    'Terminology' / 'Terms and definitions' / 'Definitions' nel corpo (non nell'indice, che ha i puntini)
    fino al successivo titolo di capitolo. Note ed esempi restano nell'estratto ma non nella definizione.
    Solo la prima colonna nei documenti bilingui. Ogni voce va controllata a vista prima dell'approvazione.
    """
    testo = testo.split("[[COLONNA DESTRA]]")[0]
    # Capitoli del documento: "T Terminology", "2 TERMINOLOGY", "3 Terms relating to quantity", "1 Scope"...
    # (senza i puntini dell'indice). Si leggono i capitoli il cui titolo parla di terminologia o definizioni.
    # anche "2.a Abbreviations and symbols" (OIML G 19) è un capitolo
    capitoli = [m for m in re.finditer(r"(?m)^\s*(T|\d{1,2}(?:\.[a-z])?)\s*\.?[ \t]+([A-Z][^\n]{2,80}?)\s*$", testo)
                if not re.search(r"\.{4,}", m.group(0)) and _sembra_titolo_di_capitolo(m.group(2))]

    def fine_sezione(da: int, fine_capitolo: int) -> int:
        # la sezione di terminologia finisce al capitolo successivo o, prima, a un annesso/appendice/bibliografia
        m2 = _FINE_TERMINOLOGIA.search(testo, da, fine_capitolo)
        return m2.start() if m2 else fine_capitolo

    spezzoni = []
    ultimo = 0
    for i, m in enumerate(capitoli):
        if re.search(r"(?i)terminolog|\bterms\b|definition", m.group(2)):
            # un capitolo «2 Terminology 3.2 …» che viene dopo il capitolo 3 è una riga della tabella delle revisioni
            # in fondo al documento (R 126-1), non un secondo capitolo di definizioni
            if m.group(1).isdigit():
                if spezzoni and int(m.group(1)) < ultimo:
                    continue
                ultimo = int(m.group(1))
            fine = capitoli[i + 1].start() if i + 1 < len(capitoli) else len(testo)
            spezzoni.append((m.end(), fine_sezione(m.end(), fine)))
    if not spezzoni:
        titolo = re.search(r"(?im)^\s*(Terminology|Terms and definitions|Definitions)\s*(\([^)\n]*\))?\s*$", testo)
        if not titolo:
            spezzoni = []
        # senza capitoli riconoscibili la sezione finisce al primo titolo di capitolo che segue (non a fine documento:
        # altrimenti entrerebbero i paragrafi di requisiti, che non sono definizioni)
        else:
            dopo = [m for m in capitoli if m.start() > titolo.end()]
            fine = dopo[0].start() if dopo else len(testo)
            spezzoni = [(titolo.end(), fine_sezione(titolo.end(), fine))]
    risultati = []
    if "[[VOCE]]" in testo:
        # tabelle Term | Definition (guide WELMEC 7.x): le righe scritte dal lettore dei PDF
        risultati.extend(definizioni_generiche(testo, {**fonte, "stile": "tabella", "sezione_intera": True,
                                                       "sezione": fonte.get("sezione") or "Terminology"}))
        gia_tabella = {_chiave_termine(v["termine"]) for v in risultati}
    else:
        gia_tabella = set()
    for inizio_sez, fine_sez in spezzoni:
        numerate = [v for v in _voci_sezione(testo, inizio_sez, fine_sez) if _chiave_termine(v["termine"]) not in gia_tabella]
        blocco = testo[inizio_sez:fine_sez]
        if len(numerate) < 3 or len(numerate) < len(blocco) / 400:
            # Capitolo di definizioni senza numeri di voce (OIML D 31:2023, R 91-1:2025) o con voci numerate rade
            # e, in mezzo, voci senza numero sotto titoli numerati (R 61-1:2017: "fill", "weight", "weighing"…).
            # Nessun termine deve mancare: si legge anche nell'altro modo e si uniscono le voci
            # (le numerate hanno la precedenza, una voce senza numero entra solo se il termine è nuovo).
            senza_numero = definizioni_generiche(blocco, {**fonte, "stile": "titolo_senza_numero", "sezione_intera": True,
                                                          "sezione": fonte.get("sezione") or "Terms and definitions"})
            gia = {_chiave_termine(v["termine"]) for v in numerate}
            for v in senza_numero:
                dove = blocco.find("\n" + v["termine"] + "\n")
                v["pagina"] = _pagina_di(testo, inizio_sez + max(dove, 0))
                if not _voce_senza_numero_valida(v["termine"], v["testo_verbatim"], blocco, dove):
                    continue
                if _e_sinonimo_di_voce_numerata(blocco, dove):
                    continue  # "model" sotto "3.7 measurement model / model of measurement" (GUM 102): termine ammesso, non voce nuova
                if _chiave_termine(v["termine"]) not in gia and not _termine_tronco(v["termine"]):
                    numerate.append(v)
                    gia.add(_chiave_termine(v["termine"]))
            # una voce numerata seguita da voci senza numero ("3.3.6.6 software separation" poi "data storage device",
            # "interface"…, R 61-1) finisce dove comincia la prima di quelle: la definizione non deve inglobare le vicine
            inizi = [v["testo_verbatim"][:70] for v in numerate if v.get("numero") is None]
            for v in numerate:
                if v.get("numero") is None:
                    continue
                tagli = [v["testo_verbatim"].find(i, len(v["termine"]) + 20) for i in inizi if len(i) >= 40]
                tagli = [t for t in tagli if t > 0]
                if tagli:
                    v["testo_verbatim"] = v["testo_verbatim"][:min(tagli)].rstrip()
            # un titolo numerato ("3.2 Mode of use") il cui testo comincia con una delle voci senza numero è un titolo, non un termine
            aggiunte = [v["testo_verbatim"][:60] for v in numerate if v.get("numero") is None]
            numerate = [v for v in numerate if v.get("numero") is None
                        or not any(v["testo_verbatim"].startswith(f"{v['numero']} {v['termine']} {t}") for t in aggiunte)]
        risultati.extend(numerate)
    return risultati


# Parole che in un "termine" senza numero rivelano un pezzo di frase ("box which fully encloses the object")
_PAROLE_DI_FRASE = re.compile(r"\b(?:which|that|who|whose|starting|carried|having|provided|especially|not|from|than|as|at|under|with|all|any|such|into|about|between|during|when|where|while|also|either|neither)\b", re.I)


_RIGA_NUMERATA = re.compile(r"^\s*(?:T|[A-Z]?\d{1,2})(?:\.\d{1,3})+\.?(?:[ \t]+\S.*)?$")
_RIGA_NUMERO_SOLO = re.compile(r"^\s*(?:T|[A-Z]?\d{1,2})(?:\.\d{1,3})+\.?\s*$")


def _e_sinonimo_di_voce_numerata(blocco: str, dove: int) -> bool:
    """Riga corta che sta subito sotto il numero di una voce scritta alla maniera del VIM (numero da solo su una riga,
    poi il termine e i termini ammessi su righe corte: "3.7" / "measurement model" / "model of measurement" / "model"):
    è un termine ammesso della stessa voce, non una voce a sé. Sotto un titolo numerato con il testo in riga
    ("3.1 General", "3.2 Mode of use") le righe corte sono invece voci vere (R 91-1)."""
    if dove < 0:
        return False
    righe = blocco[:dove].split("\n")
    for riga in reversed(righe[-5:]):
        if not riga.strip():
            return False
        if _RIGA_NUMERO_SOLO.match(riga):
            return True
        if _RIGA_NUMERATA.match(riga):
            return False
        if len(riga.strip()) > 60 or riga.rstrip().endswith((".", ";")):
            return False
    return False


def _voce_senza_numero_valida(termine: str, testo: str, blocco: str, dove: int) -> bool:
    """Una voce senza numero, aggiunta a un capitolo con voci numerate, entra solo se è davvero una definizione:
    non una riga della tabella dei simboli ("ind n maximum number of load cell verification intervals F.2, F.4"),
    non una formula ("p, n-1", "max min"), non un pezzo di frase spezzata da una colonna all'altra
    ("urement transducer (or transducers) which measures", "measure or a reference material, and the corres-"),
    non un titolo di paragrafo."""
    if len(termine) <= 3 or termine.endswith("-") or not re.search(r"[^\W\d_]{4,}", termine):
        return False
    if _PAROLE_DI_FRASE.search(termine) or len(termine.split()) > 7:
        return False
    if re.sub(r"[^a-z ]", "", termine.lower()).strip() in _TITOLI_NON_TERMINI | {"requirement", "instrument", "device", "reading"}:
        return False
    # elenco di rimandi a paragrafi ("F.3, F.4", "T.5.2.2, 4.6.5, 4.6.11"): riga della tabella dei simboli
    if re.search(r"\b[A-Z]?\d+(?:\.\d+)+,\s*[A-Z]?\d+(?:\.\d+)+\b", testo) or len(re.findall(r"\b[A-Z]?\d+(?:\.\d+)+\b", testo)) >= 4:
        return False
    # la riga prima del termine finisce con un trattino: il "termine" è la coda di una parola spezzata
    if dove > 0 and blocco[:dove].rstrip("\n").endswith("-"):
        return False
    return True


def _chiave_termine(termine: str) -> str:
    return re.sub(r"[^a-z0-9]+", " ", termine.lower()).strip()



# Titoli di capitolo e paragrafi di requisiti che hanno la forma di un termine ma non lo sono
_TITOLI_NON_TERMINI = {
    "general", "scope", "application", "terminology", "tests", "documentation", "examination", "controls",
    "mounting", "abbreviations", "symbols", "acronyms and symbols", "general metrological terms",
    "terms specific to this guide", "terms specific to this recommendation", "the term uncertainty", "categories of instruments",
    "indications and errors", "influences and reference conditions", "construction of an instrument",
    "abbreviations and symbols", "abbreviations and acronyms", "references", "introduction", "units of measurement",
    "general requirements", "performance tests", "requirements", "scope and application", "definitions", "terms and definitions",
    "foreword", "contents", "annex", "bibliography", "installation", "maintenance",
    "metrological requirements", "technical requirements", "metrological controls", "presentation", "tests and requirements",
    "metrological characteristics",
}
_FRASE = re.compile(r"\b(shall|should|must|may|is|are|be|has|have|was|were|the following|in particular|if the|when the|at least|not subject)\b|[.;:,]$|\b(the|of|a|an|and|or|to|by|for|with|in|on)$", re.I)


def sembra_un_termine(termine: str) -> bool:
    """Un termine è corto (al massimo 70 caratteri e 8 parole) e non è una frase:
    niente verbi come 'shall'/'is', niente righe spezzate che finiscono con 'the', 'of', una virgola."""
    if not termine or len(termine) > 70 or len(termine.split()) > 8:
        return False
    if re.sub(r"[^a-z ]", "", termine.lower()).strip() in _TITOLI_NON_TERMINI:
        return False
    if _INIZIO_FRASE.match(termine) or (_FINE_FRASE.search(termine) and not re.search(r"\b[A-Z]\b", termine)):
        return False  # "a load receptor", "been verified previously", "immune during": pezzi di frase, non termini
        # (ma "actual volume V a" della R 49 è un termine con il simbolo V_a: le lettere isolate lo salvano)
    if _FINE_GERUNDIO.search(termine) and len(termine.split()) > 4:
        return False  # "the instrument used for weighing" è una frase; "coupled wagon weighing", "train weighing" (R 106-1) sono termini
    if re.search(r"\s\d{1,2}\.\d{1,3}\s", termine):
        return False  # "Investigation 2.11 Verification of a measuring instrument": due voci sulla stessa riga
    return not _FRASE.search(termine)


# Un termine non comincia con un articolo indeterminativo, una preposizione o un verbo ausiliare seguiti da spazio
# ("in-service light indicator" e "no-load reference value" invece sono termini) e non finisce con una parola di servizio
_INIZIO_FRASE = re.compile(r"^(?:a|an|and|or|of|in|on|at|by|for|with|to|from|under|into|between|been|that|which|is|are|was|were|has|have|had|be|as|if|when|where|not)\s", re.I)
_FINE_FRASE = re.compile(r"\s(?:a|an|the|and|or|of|in|on|at|by|for|with|to|from|under|into|between|that|which|is|are|was|were|has|have|had|be|as|if|when|where|not|its|their|any|each|during)$", re.I)
_FINE_GERUNDIO = re.compile(r"\s(?:measuring|weighing)$", re.I)


_REQUISITO = re.compile(r"\b(shall|must|should)\b|\b(deve|devono|dovrà|dovranno)\b", re.I)
_FINE_TERMINOLOGIA = re.compile(r"(?m)^\s*(?:Annex|Appendix|Bibliography|Allegato|Annexe|Anhang|\d{1,2}\.[a-z] Abbreviations)\b")
# Paragrafo descrittivo o facoltativo ("An instrument may be equipped with…", "If a respective OIML Certificate exists…"):
# comincia con un articolo o una congiunzione e contiene un verbo di prescrizione o facoltà nelle prime parole
_PRESCRIZIONE_DEBOLE = re.compile(
    r"^(?:The|A|An|Each|Every|All|Any|If|When|Where|Whenever|For|In|On|This|These|It|They|Unless|Subject to)\b(?:[^.;:]|(?<=\d)\.(?=\d)){0,200}?\b(?:may|shall|must|should|need not|is permitted|are permitted|is required|are required|is not required)\b",
    re.I,
)


def sembra_un_requisito(definizione: str) -> bool:
    """Un paragrafo che prescrive ("the instrument shall…") o concede ("an instrument may be equipped…")
    non è una definizione, anche se ha un titolo corto. Una definizione nomina la cosa definita
    ("instrument that…", "device for…", "quantity of…"), non dice che cosa si deve o si può fare."""
    return bool(_REQUISITO.search(definizione[:220])) or bool(_PRESCRIZIONE_DEBOLE.match(definizione.strip()))


# "calibration (OIML V 2-200, 2.39) [2]", "drift (adapted from OIML V 2-200 4.21)", "y [VIM:1993, 5.20 [1]]",
# "accreditation (ISO/IEC 17000:2004; 5.6) [1]1": rimando alla fonte, con eventuale numero di bibliografia in coda
_RIF_FONTE_NEL_TERMINE = re.compile(r"(?:\s*[\[(](?:adapted from |from |see )?(?:VIM3?|VIML|OIML|ISO|IEC|JCGM|GUM)\b(?:[^\])]|\[[^\]]*\])*[\])])?(?:\s*\[\d{1,2}\]\d?)*\s*$", re.I)


def _voci_sezione(testo: str, inizio_sez: int, fine_sez: int) -> list[dict]:
    sezione = testo[inizio_sez:fine_sez]
    voce = re.compile(r"(?m)^\s*((?:T|[A-Z]?\d{1,2})(?:\.\d{1,3})+)\.?[ \t]+([A-Za-z(][^\n]{1,120}?)\s*$|^\s*((?:T|[A-Z]?\d{1,2})(?:\.\d{1,3})+)\.?\s*$\n^(?!\[\[)([A-Za-z(][^\n]{1,120}?)\s*$")
    voci = [v for v in voce.finditer(sezione) if not re.search(r"\.{4,}", v.group(0))]
    risultati = []
    for j, v in enumerate(voci):
        numero = v.group(1) or v.group(3)
        termine_riga = _pulisci(v.group(2) or v.group(4)).rstrip(",")  # "multi-tariff meter," nelle liste
        # "intrinsic error (VIML, 0.06 [2])", "Load cell [OIML R 60: 2000, 2.1.2]": il rimando alla fonte
        # non fa parte del termine (resta nel testo parola per parola); così la voce si aggancia alla scheda italiana
        termine = _RIF_FONTE_NEL_TERMINE.sub("", termine_riga).strip() or termine_riga
        # "actual volume V a", "maximum capacity Max", "scale interval d": il simbolo in coda non è una parola di frase
        senza_simboli = re.sub(r"(?:\s+(?:[A-Za-z]|Max|Min|[A-Z][a-z]?\d?)\s?\d?)+$", "", termine) or termine
        if not sembra_un_termine(termine) and not sembra_un_termine(senza_simboli):
            continue  # riga di un requisito ("4.10 A calibration data plate shall be fixed..."), non un termine
        fine_voce = voci[j + 1].start() if j + 1 < len(voci) else len(sezione)
        corpo = sezione[v.end():fine_voce]
        corpo = re.split(r"(?m)^\s*(NOTE|Note|NOTA|EXAMPLE|Example|Examples|ESEMPIO|Esempio|\[OIML|\[JCGM|\[ISO|\[IEC)\b", corpo)[0]
        definizione = _pulisci(_senza_titoli_in_coda(corpo))
        if len(definizione) < 15:  # sottotitoli come "T.1 General definitions"
            continue
        if sembra_un_requisito(definizione):
            continue  # paragrafo di requisiti ("5.1 General The metrological controls shall…"), non una definizione
        risultati.append({
            "numero": numero,
            "termine": termine,
            # il testo parola per parola si prende dal documento ("3.2.1. actual volume", con il punto dopo il numero),
            # non si ricompone: altrimenti la verifica non lo ritrova identico
            "testo_verbatim": _pulisci(f"{v.group(0).strip()} {definizione}"),
            "riferimento": f"voce {numero}",
            "pagina": None,
            "estratto_fonte": _estratto(testo, inizio_sez + v.start(), inizio_sez + fine_voce),
        })
    return risultati


def glossario_alfabetico(testo: str, fonte: dict) -> list[dict]:
    """Glossari alfabetici come l'Appendix D del NIST Handbook 44:
    'termine. – definizione [riferimenti]' con il termine a inizio riga; la voce dura fino alla voce dopo.
    I titoli di lettera (una riga con la sola lettera) e le intestazioni di pagina non sono voci."""
    voce = re.compile(r"(?m)^[“\"]?([A-Za-z][^\n]{0,90}?)\.\s*[–—-]\s+(?=\S)")
    voci = list(voce.finditer(testo))
    risultati = []
    for j, v in enumerate(voci):
        fine = voci[j + 1].start() if j + 1 < len(voci) else len(testo)
        corpo = re.sub(r"(?:\n[ \t]*(?:[A-Z]|\[\[PAGINA \d+\]\])?[ \t]*)+\Z", "", testo[v.start():fine])  # titolo di lettera (A, B, C...)
        termine = _pulisci(re.sub(r"[“”\"]", "", v.group(1)))
        if len(termine) < 2 or len(_pulisci(corpo)) < 20:
            continue
        risultati.append({
            "numero": None,
            "termine": termine,
            "testo_verbatim": _pulisci(corpo),
            "riferimento": f"{fonte.get('sezione', 'Appendix D')}, voce \"{termine}\"",
            "pagina": None,
            "estratto_fonte": _estratto(testo, v.start(), fine),
        })
    return risultati


# Parole che, nel titolo di un articolo o paragrafo, annunciano un elenco di definizioni (una per lingua)
_TITOLI_DEFINIZIONI = re.compile(
    r"(?im)^[^\n]{0,60}\b(Definizioni|Definitions?|Interpretation|Begriffsbestimmungen|D[ée]finitions|Definiciones|Defini[çc][õo]es|Begripsbepalingen)\b[^\n]{0,40}$"
    r"|^[^\n]{0,120}\b(wordt verstaan onder)\s*:?\s*$"  # leggi olandesi: "In deze wet ... wordt verstaan onder:"
)
# Un titolo di articolo/paragrafo qualsiasi: chiude la sezione delle definizioni
_TITOLO_QUALSIASI = re.compile(r"(?m)^\s*(?:Art(?:icolo|icle|ikel|[ií]culo|igo)?\.?|§|Section|Regulation|Hoofdstuk|Chapter|Capo|Titolo|Kapitel)\s*(?:\d+[a-z]?|[IVX]+-[A-Z]\d*\.)\b")


def _sezioni_definizioni_generiche(testo: str, fonte: dict) -> list[tuple[str, int]]:
    """I pezzi di testo in cui cercare le voci: tutto il documento se la fonte dice sezione_intera,
    altrimenti ogni titolo che parla di definizioni (anche nell'indice: lì il blocco sarà vuoto e non conta)
    fino al titolo successivo."""
    if fonte.get("sezione_intera"):
        return [(testo, 0)]
    blocchi = []
    for m in _TITOLI_DEFINIZIONI.finditer(testo):
        resto = testo[m.end():]
        m2 = _TITOLO_QUALSIASI.search(resto, 1)
        fine = m.end() + (m2.start() if m2 else len(resto))
        blocchi.append((testo[m.end():fine], m.end()))
    return blocchi


# Stile «"termine" means ...» delle leggi di lingua inglese (Regno Unito, Canada, India, Sudafrica, Australia)
_VOCE_VIRGOLETTE = re.compile(
    r"(?m)^\s*(?:\(?[a-z]{1,3}\)|\(\d{1,3}\))?\s*(?:[“\"]|‘‘|‘)\s*([^”\"’]{2,100}?)\s*(?:[”\"]|’’|’)\s*(?=,|\s+or\s+[“\"‘]|\s*(?:means|includes|has|in relation|shall|is|are|refers|does not|with its grammatical variations)\b"
    r"|\s*[—–]\s*\([a-z]\)\s*(?:means|includes)\b)"  # legge sudafricana: «‘‘measuring instrument’’—⏎(a) means any…»
    r"|^\s*([a-z][\w\s()/,'’-]{1,60}?)\s*\n\s*(?=(?:means|includes|has the (?:same )?meaning)\b)"
    # testo integrale canadese (laws-lois.justice.gc.ca): «dealer means any person…», «measure, when used as a verb, includes…»
    r"|^([a-z][\w ()/'’-]{1,60}?)(?:, when used as an? (?:verb|noun)[^\n]{0,40}?)? (?=(?:means|includes)\b)"
)
# Stile «1. Termine: definizione» / «a. termine: definizione» / «1° terme : définition» (tedesco, olandese, svizzero, spagnolo, francese)
# Dopo una lettera può esserci il numero di una nota a piè di pagina ("a. 9 strumento di misurazione:" su Fedlex)
# Real Decreto spagnolo: le lettere comprendono «ñ)» e «añ)», e dopo «termine» può venire una parentesi o una virgola
# («Modificación» (de un instrumento de medida): …; «Organismo autorizado…», entidad…)
_VOCE_ELENCO = re.compile(
    r"(?m)^\s*(?:([a-zñ]{1,2})\s*[.)°]\s*(?:\d{1,2}\s+)?|(\d{1,3}|[ivx]{1,5})\s*[.)°]\s*)\n?\s*"
    r"(?:«([^»\n]{2,100})»(?:\s*\([^)\n]{2,60}\)\s*:|\s*,)|[„«\"“‘]?([^:„“«»\"”\n]{2,100}?)[“»\"”’]?\s*:)"
)
# Stile «III-A1.1. Termine. – definizione» / «1.1. Term. - definition» dei manuali NIST (Handbook 130)
_VOCE_NUMERO_TRATTINO = re.compile(r"(?m)^\s*(?:[A-Z]{1,4}-)?[A-Z]?\d+(?:\.\d+)*\.?\s+([A-Z][^\n]{1,90}?)\.\s*[–—-]\s+(?=\S)")

# Stile «B.2.1⏎(measurable) quantity⏎attribute of…» (GUM, annesso B): numero solo sulla riga, termine sulla riga dopo
_VOCE_NUMERO_A_CAPO = re.compile(r"(?m)^\s*[A-Z]?\.?\d+(?:\.\d+)+\s*\n\s*([a-z(][^\n]{1,90}?)\s*\n(?=\s*\S)")
# Stile «III-A1.1. Weight(s) and (or) Measure(s).⏎The term “…” means…» (NIST Handbook 130)
_VOCE_CODICE_PUNTO = re.compile(r"(?m)^\s*[IVX]+-[A-Z]\d*\.\d+(?:\.\d+)*\.\s+([A-Z][^\n]{1,90}?)\.?\s*\n(?=\s*\S)")

# Stile tedesco «1. amtlicher Verkehr ist jede …», «2. Baumuster eines Messgeräts ist ein …» (MessEG § 3, MessEV § 6):
# numero, termine, poi "ist"/"sind" e la definizione sulla stessa riga, senza due punti
_VOCE_ELENCO_IST = re.compile(r"(?m)^\s*(\d{1,3})\.\s+([A-Za-zÄÖÜäöüß][^\n:]{2,80}?)\s+(?=(?:ist|sind)\b)")
_STILI = {"virgolette": _VOCE_VIRGOLETTE, "elenco": _VOCE_ELENCO, "numero_trattino": _VOCE_NUMERO_TRATTINO,
          "numero_a_capo": _VOCE_NUMERO_A_CAPO, "codice_punto": _VOCE_CODICE_PUNTO, "elenco_ist": _VOCE_ELENCO_IST}
# Stile «C.3.8 The t-distribution; Student's distribution⏎The t-distribution or Student's distribution is…» (GUM, annesso C.3):
# numero e titolo sulla stessa riga. Si usa solo se la fonte lo chiede (non nel tentativo automatico, prenderebbe i titoli dei paragrafi).
_VOCE_NUMERO_TITOLO_IN_RIGA = re.compile(r"(?m)^\s*[A-Z]\.\d+\.\d+\s+([A-Z][^\n]{1,90}?)\s*\n(?=\s*\S)")
# Stile «– termine: definizione;» (ordinanze svizzere, es. OSMRI 941.210.5 allegato 1)
_VOCE_TRATTINO = re.compile(r"(?m)^\s*[–—-]\s*([^:\n]{2,100}?)\s*:")
# Stile «measurement data⏎data used during the measurement process⏎Note: …» (OIML D 31:2023, capitolo 3): voci senza numero,
# termine su una riga corta che inizia in minuscolo, definizione sulla riga dopo (lunga, in minuscolo). Solo su richiesta della fonte.
# il termine può portare in coda il rimando alla fonte: "interface (OIML D 31 [9])", "module (VIML, 4.04 [2])" (R 61-1)
_VOCE_TITOLO_SENZA_NUMERO = re.compile(r"(?m)^[ \t]*([a-z][a-z0-9 ()/'’,-]{1,60}?(?:[ \t]*\((?:[^()\n]|\[[^\]\n]*\])*\)|[ \t]*\[[^\]\n]{1,40}\])?)[ \t]*\n(?=[ \t]*[a-z(][^\n]{28,})")
# Stile «[[VOCE]] termine⏎definizione»: righe delle tabelle Term | Definition scritte dal lettore dei PDF (guide WELMEC 7.x)
_VOCE_TABELLA = re.compile(r"(?m)^\[\[VOCE\]\][ \t]*([^\n]{2,90})[ \t]*\n(?=\S)")
# Stile polacco «1) legalna jednostka miary – jednostkę miary, …» (Prawo o miarach, art. 4): numero con parentesi, termine, lineetta
_VOCE_PARENTESI_TRATTINO = re.compile(r"(?m)^\s*\d{1,3}[a-z]?\)\s*([^–—\n]{2,100}?)\s+[–—]\s+(?=\S)")
# Stile messicano «I. Acreditación: al reconocimiento …» (Ley de Infraestructura de la Calidad, art. 4): numero romano maiuscolo
_VOCE_ROMANO_DUE_PUNTI = re.compile(r"(?m)^\s*[IVXL]{1,7}\.\s*([^:\n]{2,100}?)\s*:\s")
# Stile croato «1. Zakonsko mjeriteljstvo je dio mjeriteljstva …» (Zakon o mjeriteljstvu, čl. 3): numero, termine, poi "je"/"su"
_VOCE_ELENCO_JE = re.compile(r"(?m)^\s*\d{1,3}\.\s+([A-ZČĆŠŽĐ][^\n:]{2,80}?)\s+(?=(?:je|su)\b)")
# Stile colombiano «1. Acreditación. Atestación de tercera parte …» (Decreto 1595 de 2015, art. 2.2.1.7.2.1): numero, termine, punto
# (nelle pagine web il numero, il termine e il punto possono stare su righe separate: «1.⏎Acreditación⏎. Atestación …»)
_VOCE_NUMERO_TERMINE_PUNTO = re.compile(r"(?m)^[ \t]*\d{1,3}[ \t]*\n?[ \t]*\.[ \t]*\n?[ \t]*([A-ZÁÉÍÓÚÑ][^\n.]{1,150}?(?:\([^)]{1,40}\))?)[ \t]*\n?[ \t]*\.\s+(?=[A-ZÁÉÍÓÚÑ«“\"])")
_STILI_SU_RICHIESTA = {"numero_titolo_in_riga": _VOCE_NUMERO_TITOLO_IN_RIGA, "trattino": _VOCE_TRATTINO,
                       "titolo_senza_numero": _VOCE_TITOLO_SENZA_NUMERO, "tabella": _VOCE_TABELLA,
                       "parentesi_trattino": _VOCE_PARENTESI_TRATTINO, "romano_due_punti": _VOCE_ROMANO_DUE_PUNTI,
                       "elenco_je": _VOCE_ELENCO_JE, "numero_termine_punto": _VOCE_NUMERO_TERMINE_PUNTO}
_NOTA_O_RIMANDO = re.compile(r"(?m)^\s*(?:NOTE|Note|NOTA|EXAMPLE|Example|Examples|ESEMPIO|Esempio|adapted from|\[OIML|\[JCGM|\[ISO|\[IEC)\b")
# Un "termine" che comincia con una preposizione o una congiunzione è un pezzo di frase, non un termine definito
_TERMINE_PREPOSIZIONE = re.compile(r"^(?:per|con|senza|nel|nella|nei|nelle|dal|dalla|dai|dalle|se|quando|for|with|without|when|if|pour|avec|sans|für|mit|ohne|wenn|bei)\b", re.I)


# L'ultima voce di un blocco non ha una voce dopo che la delimiti: si chiude al primo titolo
# (riga breve senza punteggiatura finale, o "Marginal note:" delle leggi canadesi) e comunque entro un limite,
# altrimenti si porterebbe dietro tutto il resto dell'atto (successo con il Weights and Measures Act: 47 000 caratteri).
_RIGA_TITOLO = re.compile(r"(?m)^[ \t]*(?:Marginal note:.*|PART\s+[IVX\d]+.*|CHAPTER\s+\S+.*|Sections?\s+\d.*|R\.S\.,.*|\d{4}, c\. \d+.*|(?:\d{1,2}(?:\.[a-z0-9]{1,3})*\s+)?[A-Z][A-Za-z0-9 ,'’()/-]{2,60})[ \t]*$")
# L'ultima voce di un blocco finisce anche a un cambio di pagina, se prima del cambio c'è un punto o un punto e virgola
# (legge sudafricana: le pagine inglesi si alternano a quelle in tshivenda)
_FINE_A_PAGINA = re.compile(r"[;.][ \t]*(?:\d{1,2}[ \t]*)?\n(?=\[\[PAGINA \d+\]\])")
_LIMITE_ULTIMA_VOCE = 3000


def _fine_ultima_voce(blocco: str, dopo: int) -> int:
    m = _RIGA_TITOLO.search(blocco, dopo)
    while m and (m.start() == dopo or not blocco[m.start() - 1:m.start()] in ("\n", "")):
        m = _RIGA_TITOLO.search(blocco, m.end())
    fine = m.start() if m else len(blocco)
    pg = _FINE_A_PAGINA.search(blocco, dopo, fine)
    if pg:
        fine = pg.start() + 1
    if fine - dopo > _LIMITE_ULTIMA_VOCE:
        taglio = blocco.rfind(". ", dopo, dopo + _LIMITE_ULTIMA_VOCE)
        fine = taglio + 1 if taglio > dopo else dopo + _LIMITE_ULTIMA_VOCE
    return fine


_PAROLE_GRAMMATICALI = {"el", "la", "los", "las", "un", "una", "todo", "toda", "todos", "es", "son", "que", "de", "del",
                        "the", "a", "an", "any", "is", "le", "les", "un", "une", "est", "il", "lo", "è", "der", "die", "das", "ist"}


def _definizione_breve_chiara(resto: str) -> bool:
    parole = re.findall(r"[^\W\d_]+", resto.lower())
    return len("".join(parole)) >= 12 and any(p in _PAROLE_GRAMMATICALI for p in parole)


def _senza_codice(testo: str) -> str:
    return re.sub(r"\W+", "", re.sub(r"^[IVX]+-[A-Z]\d*(?:\.\d+)+", "", testo)).lower()


def _senza_lettera(testo: str) -> str:
    return _senza_codice(re.sub(r"^[a-zñ]{1,3}\)", "", testo))


def definizioni_generiche(testo: str, fonte: dict) -> list[dict]:
    """Lettore generale per leggi e manuali in varie lingue. La fonte può indicare lo stile
    (virgolette, elenco, numero_trattino); se non lo indica si prova ogni stile e si tiene quello che trova più voci.
    Le voci vengono prese dentro le sezioni di definizioni (o in tutto il documento se sezione_intera)."""
    tutti = {**_STILI, **_STILI_SU_RICHIESTA}
    richiesti = fonte.get("stile")
    if isinstance(richiesti, str):
        richiesti = [richiesti]
    richiesti = [n for n in (richiesti or []) if n in tutti]
    risultati = []
    for blocco, base in _sezioni_definizioni_generiche(testo, fonte):
        if not blocco.strip():
            continue
        migliori: list = []
        if len(richiesti) > 1:
            # più stili dichiarati dalla fonte (es. GUM annesso C: C.2 con numero a capo, C.3 con numero e titolo in riga): si sommano
            migliori = sorted((v for n in richiesti for v in tutti[n].finditer(blocco)), key=lambda v: v.start())
        else:
            for nome in (richiesti or list(_STILI)):
                voci = list(tutti[nome].finditer(blocco))
                if len(voci) > len(migliori):
                    migliori = voci
        # un "termine" che è un pezzo di frase ("any liquid commodity by" davanti a "means of") non è una voce
        # e non deve nemmeno fare da confine alla voce precedente
        migliori = [v for v in migliori if not _termine_tronco(_pulisci(([g for g in v.groups() if g] or [""])[-1]))]
        if len(migliori) < 2 and not fonte.get("sezione_intera"):
            continue  # una voce sola: quasi sempre è l'indice o una citazione, non l'elenco delle definizioni
        for j, v in enumerate(migliori):
            fine = migliori[j + 1].start() if j + 1 < len(migliori) else _fine_ultima_voce(blocco, v.end())
            if "trattino" in richiesti:
                # «– termine: definizione;» ogni voce finisce al punto e virgola di fine riga:
                # l'ultima non deve portarsi dietro l'allegato seguente ("valore operativo … ; 10 Strumenti di misurazione…")
                m_fine = re.compile(r";[ \t]*\n").search(blocco, v.end(), fine)
                if m_fine:
                    fine = m_fine.end()
            if "titolo_senza_numero" in richiesti:
                # la definizione finisce alla prima nota, esempio o rimando alla fonte (che restano nell'estratto)
                m_nota = _NOTA_O_RIMANDO.search(blocco, v.end(), fine)
                if m_nota:
                    fine = m_nota.start()
            gruppi = [g for g in v.groups() if g]
            termine = _pulisci(gruppi[-1]) if gruppi else ""
            termine = termine.strip(" ,;.")
            # "(Sicerco⏎)" di una pagina web spezzata su due righe: nel nome del termine niente spazi dentro le parentesi
            if "numero_termine_punto" in richiesti:
                termine = re.sub(r"\(\s+", "(", re.sub(r"\s+\)", ")", termine))
            # "user interface (VIML 6.08 [2])", "calibration (OIML V 2-200, 2.39) [2]": il rimando alla fonte non fa parte
            # del termine (resta nel testo parola per parola); così la voce si aggancia alla scheda giusta e non ne nasce una doppia
            termine = _RIF_FONTE_NEL_TERMINE.sub("", termine).strip() or termine
            if "titolo_senza_numero" in richiesti and not sembra_un_termine(termine):
                continue
            if _TERMINE_PREPOSIZIONE.match(termine):
                continue  # "per gli strumenti che misurano il prodotto dose-superficie": è una frase, non un termine (regola 31)
            if "tabella" in richiesti:
                # ogni riga della tabella finisce alla voce seguente o alla prima riga vuota / segno di pagina
                m_fine = re.compile(r"\n[ \t]*\n|\n\[\[").search(blocco, v.end(), fine)
                if m_fine:
                    fine = m_fine.start()
            intero = blocco[v.start():fine]
            # leggi inglesi, australiane, sudafricane: il comma seguente ("(2) For the purposes of this section…")
            # non fa parte dell'ultima voce dell'elenco
            m_comma = re.search(r"\n[ \t]*(?:\d{0,2}[ \t]*\.?[ \t]*[—–-]?[ \t]*)?\((?:[2-9]|1\d|1A)\)\s+[A-Z]", intero)
            if m_comma and m_comma.start() > 20 and "(1)" not in intero[:m_comma.start()] and "virgolette" in (richiesti or ["virgolette"]):
                # e nemmeno la parentesi di modifica che apre il comma seguente («[ F49 (1A) …», leggi britanniche)
                intero = re.sub(r"\[\s*F\d+\s*\Z", "", intero[:m_comma.start()])
            if "virgolette" in (richiesti or ["virgolette"]):
                intero = re.sub(r"\n\s*\d{1,3}\.\s*\Z", "", intero)  # numero dell'articolo seguente, da solo su una riga
            inizio = len(intero) - len(intero.lstrip())
            corpo = _pulisci(_senza_titoli_in_coda(intero[inizio:]).replace("[[VOCE]]", ""))
            if re.search(r"\bEMC-\d+\.\d+ (?:Amended|Added)\b", corpo):  # tabella delle modifiche in fondo al NIST HB 130
                continue
            if len(termine) < 2 or len(corpo) < len(termine) + 10 or len(termine) > 100 or len(termine.split()) > 12 or sembra_un_requisito(corpo[len(termine):].lstrip(" :\"”»")):
                continue
            risultati.append({
                "numero": None,
                "termine": termine,
                "testo_verbatim": corpo,
                "riferimento": f"{fonte.get('sezione', 'definizioni')}, voce \"{termine}\"",
                "pagina": _pagina_di(testo, base + v.start()),
                "estratto_fonte": _estratto(testo, base + v.start(), base + fine),
                # «75. Producto. Todo bien o servicio.»: definizione breve ma chiara (termine e definizione separati dal punto,
                # almeno 12 lettere e una parola grammaticale): solo per lo stile numero_termine_punto, vedi definizione_chiara
                **({"breve_ammessa": True} if "numero_termine_punto" in richiesti and _definizione_breve_chiara(blocco[v.end():fine]) else {}),
            })
    # stesso termine ripetuto (indice + testo): si tiene la voce più lunga
    per_termine: dict = {}
    for r in risultati:
        k = r["termine"].lower()
        codice = re.match(r"[IVX]+-[A-Z]\d*(?:\.\d+)+", r["testo_verbatim"])
        if codice and k in per_termine and _senza_codice(per_termine[k]["testo_verbatim"]) != _senza_codice(r["testo_verbatim"]):
            # NIST Handbook 130: ogni regolamento modello ha il suo elenco («Package» in III-A1.7 e in IV-A2.1):
            # sono definizioni diverse e restano tutte, con il numero della sezione nel riferimento
            r["riferimento"] = f"{fonte.get('sezione', 'definizioni')}, {codice.group(0)}, voce \"{r['termine']}\""
            k = f"{k} {codice.group(0)}"
        lettera = re.match(r"([a-zñ]{1,3})\)", r["testo_verbatim"])
        if fonte.get("tieni_omonimi") and lettera and k in per_termine and _senza_lettera(per_termine[k]["testo_verbatim"]) != _senza_lettera(r["testo_verbatim"]):
            # decreto spagnolo: «Mensurando» è definito all'articolo 2 e, con altre parole, nell'allegato
            r["riferimento"] = f"{fonte.get('sezione', 'definizioni')} (secondo elenco), lettera {lettera.group(1)}), voce \"{r['termine']}\""
            k = f"{k} {lettera.group(1)}"
        if k not in per_termine or len(r["testo_verbatim"]) > len(per_termine[k]["testo_verbatim"]):
            per_termine[k] = r
    return list(per_termine.values())

_UNITA_UE = re.compile(r"(?m)^[ \t]*Unità di ([^\n>]+?)[ \t]*\n[ \t]*((?:Il|La|Lo|L[’'])\s*([a-zà-ÿ]+)[^\n]*)")


def unita_ue_definizioni(testo: str, fonte: dict) -> list[dict]:
    """Direttiva 80/181/CEE, allegato: «Unità di lunghezza⏎Il metro è la lunghezza pari a…».
    Il termine è il nome dell'unità (metro, chilogrammo, secondo…); la definizione finisce alla riga
    della risoluzione CGPM tra parentesi o alla voce successiva. Le unità date solo come immagine
    (ampere, candela nel file EUR-Lex) non si leggono: niente viene scritto a mano."""
    risultati = []
    voci = list(_UNITA_UE.finditer(testo))
    for j, v in enumerate(voci):
        limite = voci[j + 1].start() if j + 1 < len(voci) else len(testo)
        m = re.compile(r"(?m)^[ \t]*\(").search(testo, v.end(), limite)  # riga "(11a CGMP, 1960, ris. 6)."
        fine = m.start() if m else limite
        risultati.append({
            "numero": None,
            "termine": v.group(3),
            "testo_verbatim": _pulisci(testo[v.start():fine]),
            "riferimento": f"Allegato, unità di {_pulisci(v.group(1))}",
            "pagina": None,
            "estratto_fonte": _estratto(testo, v.start(), fine),
        })
    return risultati


# OIML D 2 (unità legali): "2.2.1 Length: metre (symbol: m)" (anche su due righe) e sotto "The metre is the length…";
# nel capitolo 4: "4.4.2 unified atomic mass unit (symbol: u) is equal to…" oppure "4.5.2 electronvolt (symbol: eV)⏎equal to…"
_UNITA_OIML_SI = re.compile(r"(?m)^[ \t]*(2\.\d{1,2}\.\d{1,2})[ \t]+([A-Z][^:()]{1,70}?):[ \t\n]*([a-z][a-z \n]{1,45}?)[ \t\n]*\(symbol:?[ \t]*([^)\n]*\)?[^)\n]*)\)")
_UNITA_OIML_ALTRE = re.compile(r"(?m)^[ \t]*(4\.\d{1,2}\.\d{1,2})[ \t]+([a-z][a-z \n]{1,45}?)[ \t\n]*\(symbol:?[ \t]*([^)\n]*)\)[ \t]*")
_UNITA_OIML_GRANDEZZA = re.compile(r"(?m)^[ \t]*(2\.\d{1,2}\.\d{1,2})[ \t]+([A-Z][a-z][^:()\n]{1,60}?)[ \t]*\(symbol:?[ \t]*([^)\n]*)\)")
_FINE_UNITA = re.compile(r"(?m)^[ \t]*(?:\d{1,2}(?:\.\d{1,2}){1,2}[ \t]+\S|1[ \t]+\S{1,12}[ \t]*(?:=|≈)|\d+[ \t]*$|Approximate value|Its use|\[\[PAGINA)")


def unita_oiml_definizioni(testo: str, fonte: dict) -> list[dict]:
    """OIML D 2 'Legal units of measurement': il termine è il nome dell'unità (metre, radian, kilogram per metre…),
    la definizione è la frase "The metre is the length of the path…" che segue il titolo numerato, fino alla riga
    di formula ("1 Hz = 1 s-1"), al titolo seguente o alla fine della frase. Nel capitolo 4 ("Other units") si tengono
    solo le unità davvero definite ("is equal to…", "equal to…"); le righe "and the multiples of the tonne…" no."""
    risultati = []
    testo = testo.split("[[COLONNA DESTRA]]")[0]
    for v in _UNITA_OIML_SI.finditer(testo):
        unita = _pulisci(v.group(3))
        m = _FINE_UNITA.search(testo, v.end())
        fine = m.start() if m else min(len(testo), v.end() + 800)
        corpo = testo[v.end():fine]
        # la definizione è la prima frase che nomina l'unità ("The metre is…"); le frasi dopo il punto a fine riga restano nell'estratto
        frase = re.search(r"(?s)\bThe " + re.escape(unita.split()[0]) + r"\b.*?[.)]\s*$", corpo, re.M)
        definizione = _pulisci(frase.group(0)) if frase else _pulisci(corpo)
        if not frase and len(re.findall(r"[^\W\d_]", corpo)) < 20:
            continue
        risultati.append({
            "numero": v.group(1),
            "termine": unita,
            "testo_verbatim": _pulisci(v.group(0)) + " " + definizione,
            "riferimento": f"punto {v.group(1)} ({_pulisci(v.group(2))}, simbolo {_pulisci(v.group(4))})",
            "pagina": _pagina_di(testo, v.start()),
            "estratto_fonte": _estratto(testo, v.start(), fine),
        })
    # grandezze definite senza nome dell'unità ("2.3.6 Moment of force (symbol: N ⋅m)" + "The moment of a force about a point is equal to…")
    for v in _UNITA_OIML_GRANDEZZA.finditer(testo):
        if _UNITA_OIML_SI.match(testo, v.start()):
            continue
        m = _FINE_UNITA.search(testo, v.end())
        fine = m.start() if m else min(len(testo), v.end() + 800)
        corpo = _pulisci(testo[v.end():fine])
        if not re.match(r"The ", corpo):
            continue
        risultati.append({
            "numero": v.group(1),
            "termine": _pulisci(v.group(2)),
            "testo_verbatim": _pulisci(v.group(0)) + " " + corpo,
            "riferimento": f"punto {v.group(1)} (simbolo {_pulisci(v.group(3))})",
            "pagina": _pagina_di(testo, v.start()),
            "estratto_fonte": _estratto(testo, v.start(), fine),
        })
    for v in _UNITA_OIML_ALTRE.finditer(testo):
        unita = _pulisci(v.group(2))
        m = _FINE_UNITA.search(testo, v.end())
        fine = m.start() if m else min(len(testo), v.end() + 800)
        corpo = _pulisci(testo[v.end():fine])
        if not re.match(r"(?i)(is |equal to|the )", corpo):
            continue
        risultati.append({
            "numero": v.group(1),
            "termine": unita,
            "testo_verbatim": _pulisci(v.group(0)) + " " + corpo,
            "riferimento": f"punto {v.group(1)} (simbolo {_pulisci(v.group(3))})",
            "pagina": _pagina_di(testo, v.start()),
            "estratto_fonte": _estratto(testo, v.start(), fine),
        })
    return risultati


# Testi integrati e delibere ARERA (Autorità di Regolazione per Energia Reti e Ambiente), richiesta di Maurizio del 19/12/2026.
# Nell'articolo "Definizioni" le voci sono scritte in tre modi:
#   «a) apparecchiatura di misura: l'insieme …»            (TIME, lettera e due punti)
#   «a) “accettazione del preventivo” è l'accettazione …»  (TIQC, lettera, virgolette e "è")
#   «• dato di misura è l'esito dell'attività di validazione;»  (TIVG, RQDG, 631/2013: pallino e "è")
# Il termine finisce ai due punti o alla parola "è"/"sono"; tra virgolette può seguire la sigla: «“alta pressione” (AP) è …».
_LETTERA_IT = r"[a-z]{1,2}(?:\s*-\s*(?:bis|ter|quater|quinquies|sexies|septies|octies|nonies|decies))?"
_VOCE_ARERA = re.compile(
    r"(?m)^[ \t]*(?:[•●▪]|(" + _LETTERA_IT + r")\s*\))[ \t]*"
    # tra virgolette il termine è sempre una voce, qualunque cosa segua: «“gruppo di misura”, o misuratore, è …»,
    # «“data di messa a disposizione” è:», «“codice di rintracciabilità” codice comunicato …»
    r"(?:[\"“«]([^\"”»\n•]{2,120}?(?:\n[^\"”»\n•]{1,80}?)?)[\"”»]"
    # senza virgolette il termine finisce ai due punti o a "è"/"sono" (anche alla riga dopo, se il termine va a capo)
    r"|([^\n:•“”\"«»]{2,120}?(?:\n[ \t]*[^\n:•“”\"«»]{1,60}?)?)[ \t]*[”\"»]?(?=:|[ \t]+(?:è|sono)[ \t\n:,]))"
)
# Dopo l'ultima voce l'elenco finisce al comma seguente («1.3 Ai fini …»), a un titolo, a una sezione o al segno «--*--» (TIVG)
_FINE_ELENCO_ARERA = re.compile(r"(?m)[ \t]*-{2}\*-{2}|^[ \t]*(?:\d{1,3}\.\d{1,3}(?:\.\d+)?[ \t]+\S|TITOLO\b|Titolo\b|SEZIONE\b|PARTE\b|Parte\b|CAPO\b)")
# Le voci che danno solo il nome breve di un altro atto («legge n. 481/95 è la legge 14 novembre 1995, n. 481»,
# «TIT è il Testo integrato …», «RTDG è la Parte II del TUDG …») sono rimandi, non termini: non entrano nel vocabolario
_ATTO_CITATO = re.compile(r"^(?:legge|decreto|d\.\s?lgs|d\.\s?p\.\s?r|deliberazione|delibera|direttiva|regolamento)\b.*\d", re.I)
_RIMANDO_AD_ATTO = re.compile(
    r"^[:\s]*(?:è\s+)?(?:il|la|l[’'])\s*(?:legge|decreto|deliberazione|direttiva|regolamento|allegato|testo\s+(?:integrato|unico)"
    r"|parte\s+[IVX]+\s+del|codice\s+di\s+(?:trasmissione|condotta))\b", re.I)
_COMMA_ARERA = re.compile(r"(?m)^[ \t]*(\d{1,3}\.\d{1,3})[ \t]+\S")


_TITOLO_SOLO_DEFINIZIONI = re.compile(r"(?m)^[ \t]*Definizioni[ \t]*$")


def _sezioni_definizioni_arera(testo: str):
    """Gli articoli "Definizioni" con il loro numero e, in più, quelli il cui PDF non riporta "Articolo N"
    (TIME 2024-2027: la riga del titolo è solo «Definizioni»). In questo caso il numero dell'articolo è quello
    del primo comma («1.1 Ai fini …») e l'articolo finisce al primo comma di un altro articolo («2.1 …») o a un titolo."""
    yield from _sezioni_definizioni(testo)
    for m in _TITOLO_SOLO_DEFINIZIONI.finditer(testo):
        primo = re.compile(r"(?m)^[ \t]*(\d{1,3})\.\d{1,3}[ \t]+\S").search(testo, m.end(), m.end() + 600)
        if not primo:
            continue  # riga dell'indice o titolo senza commi: non è l'articolo
        n = primo.group(1)
        fine = re.compile(r"(?m)^[ \t]*(?:(?!" + n + r"\.)\d{1,3}\.1[ \t]+\S|TITOLO\b|Titolo\b|SEZIONE\b|Articolo\b)").search(testo, primo.end())
        yield f"Articolo {n}", m.end(), (fine.start() if fine else len(testo))


def _lettera_successiva_arera(lettera: str) -> re.Pattern:
    """Riga che inizia con la lettera che viene dopo (x → y, z → aa, xx → yy) o con la stessa lettera -bis/-ter…"""
    base = re.match(r"[a-z]+", re.sub(r"\s+", "", lettera)).group(0)
    if base[-1] == "z":
        succ = "a" * (len(base) + 1)
    else:
        succ = "".join(chr(ord(c) + 1) for c in base)
    return re.compile(r"(?m)^[ \t]*(?:" + succ + r"|" + base + r"\s*-\s*[a-z]+)\s*\)[ \t]")


def arera_definizioni(testo: str, fonte: dict) -> list[dict]:
    """Delibere e testi integrati ARERA: voci a lettera o a pallino dentro gli articoli "Definizioni"."""
    risultati = []
    for articolo, inizio, fine in _sezioni_definizioni_arera(testo):
        blocco = testo[inizio:fine]
        voci = list(_VOCE_ARERA.finditer(blocco))
        for j, v in enumerate(voci):
            fine_voce = voci[j + 1].start() if j + 1 < len(voci) else len(blocco)
            m_fine = _FINE_ELENCO_ARERA.search(blocco, v.end(), fine_voce)
            if m_fine:
                fine_voce = m_fine.start()
            if v.group(1):
                # la lettera successiva chiude la voce anche se il suo termine non ha le virgolette
                # (TIQC 2026: «yy) conferma della richiesta … ” è» senza virgoletta d'apertura)
                m_succ = _lettera_successiva_arera(v.group(1)).search(blocco, v.end(), fine_voce)
                if m_succ:
                    fine_voce = m_succ.start()
            termine = _pulisci(v.group(2) or v.group(3) or "").strip(" ,;.")
            if not termine or (not v.group(2) and len(termine.split()) > 14) or _NON_E_UN_TERMINE.search(termine) or _TERMINE_PREPOSIZIONE.match(termine):
                continue
            resto = blocco[v.end():fine_voce]
            if _ATTO_CITATO.match(termine) or _RIMANDO_AD_ATTO.match(re.sub(r"^[\"”»\s]*", "", resto)):
                continue
            commi = list(_COMMA_ARERA.finditer(blocco, 0, v.start()))
            comma = f", comma {commi[-1].group(1)}" if commi else ""
            lettera = re.sub(r"\s+", "", v.group(1)) if v.group(1) else None
            riferimento = f"{articolo}{comma}, " + (f"lettera {lettera})" if lettera else f"voce \"{termine}\"")
            risultati.append({
                "numero": lettera,
                "termine": termine,
                "testo_verbatim": _pulisci(_senza_titoli_in_coda(blocco[v.start():fine_voce].lstrip())),
                "riferimento": riferimento,
                "pagina": _pagina_di(testo, inizio + v.start()),
                "estratto_fonte": _estratto(testo, inizio + v.start(), inizio + fine_voce),
                # «condizione standard di temperatura è la temperatura di 15°C;»: breve ma chiara (vedi definizione_chiara)
                **({"breve_ammessa": True} if _definizione_breve_chiara(resto) else {}),
            })
    # stesso termine in due articoli "Definizioni" dello stesso testo: si tiene la voce più lunga
    per_termine: dict = {}
    for r in risultati:
        k = r["termine"].lower()
        if k not in per_termine or len(r["testo_verbatim"]) > len(per_termine[k]["testo_verbatim"]):
            per_termine[k] = r
    return list(per_termine.values())


def glossario_titoli(testo: str, fonte: dict) -> list[dict]:
    """Glossario senza numeri né tabella (WELMEC 10.4): il termine sta da solo su una riga e la definizione comincia
    alla riga dopo con un articolo («Conversion Factor⏎The quotient of…») o con le parole di fonte["altri_inizi"].
    La sezione va da fonte["inizio"] a fonte["fine"]; fonte["fine_voce"] chiude una voce prima di un commento."""
    a = re.search(fonte["inizio"], testo)
    if not a:
        return []
    b = re.compile(fonte["fine"]).search(testo, a.end())
    sezione = testo[a.end():b.start() if b else len(testo)]
    voce = re.compile(r"(?m)^(?!Notes?\b)([A-Z][^\n:]{2,74}[^\n.,;:])[ \t]*\n(?=(?:An?|The)[ ][a-z]"
                      + (f"|{fonte['altri_inizi']}" if fonte.get("altri_inizi") else "") + ")")
    voci = [v for v in voce.finditer(sezione)
            if re.search(r"(?:^|[.)\]:]|\]\])\s*\Z", sezione[max(0, v.start() - 80):v.start()])]
    risultati = []
    for j, v in enumerate(voci):
        fine = voci[j + 1].start() if j + 1 < len(voci) else len(sezione)
        corpo = re.split(r"(?m)^\s*(?:NOTE\b|Notes?\b" + (f"|{fonte['fine_voce']}" if fonte.get("fine_voce") else "") + ")", sezione[v.start():fine])[0]
        corpo = re.sub(r"\[\[PAGINA \d+\]\]", "", corpo)
        termine = _pulisci(re.sub(r"\s*\((?:OIML|in OIML)[^)]*\)", "", v.group(1)))
        risultati.append({
            "numero": None,
            "termine": termine,
            "testo_verbatim": _pulisci(corpo),
            "titolo_ammesso": True,  # nel glossario anche «Examination» è un termine definito, non un titolo di servizio
            "riferimento": f"{fonte.get('sezione', 'Definitions')}, voce \"{termine}\"",
            "pagina": _pagina_di(testo, a.end() + v.start()),
            "estratto_fonte": _estratto(testo, a.end() + v.start(), a.end() + v.start() + len(corpo)),
        })
    return risultati


def voce_unica(testo: str, fonte: dict) -> list[dict]:
    """Documento da cui si legge una voce sola: il ritaglio della fonte comincia dal termine e finisce al termine
    seguente, quindi la definizione è tutto il ritaglio (note comprese), parola per parola.
    Il nome del termine è in "termine_unico" (PTB-A 12.x «Messdaten:», Measurement Canada «Measurement data»)."""
    corpo = _pulisci(testo)
    termine = fonte.get("termine_unico") or ""
    if not termine or termine.lower() not in corpo[:len(termine) + 20].lower():
        return []
    return [{"numero": None, "termine": termine, "testo_verbatim": corpo,
             "riferimento": f"{fonte.get('sezione', 'definizioni')}, voce \"{termine}\"",
             "pagina": fonte.get("_pagina") or _pagina_di(testo, 0), "estratto_fonte": _estratto(testo, 0, len(testo))}]


ESTRATTORI = {
    "voce_unica": voce_unica,
    "glossario_titoli": glossario_titoli,
    "arera_definizioni": arera_definizioni,
    "unita_oiml_definizioni": unita_oiml_definizioni,
    "unita_ue_definizioni": unita_ue_definizioni,
    "definizioni_generiche": definizioni_generiche,
    "glossario_alfabetico": glossario_alfabetico,
    "terminologia_oiml": terminologia_oiml,
    "atto_ue_definizioni": atto_ue_definizioni,
    "atto_it_definizioni": atto_it_definizioni,
    "vocabolario_numerato": vocabolario_numerato,
}


def ritaglia(testo: str, rit: dict) -> str | None:
    """Restituisce il solo testo dell'atto, dall'ultima occorrenza del titolo fino al titolo dell'atto successivo."""
    inizi = list(re.finditer(rit["da"], testo))
    if not inizi:
        return None
    m = inizi[-1]  # l'ultima: l'indice della Gazzetta cita l'atto prima del suo testo
    resto = testo[m.end():]
    m2 = re.search(rit["a"], resto)
    if not m2:
        if rit.get("fine_facoltativa"):
            # supplemento che contiene solo questo atto: si tiene tutto fino alla fine del documento
            return testo[m.start():]
        return None
    return testo[m.start():m.end() + m2.start()]


_TITOLI_DI_SERVIZIO = _TITOLI_NON_TERMINI | {
    "deleted", "equations", "errors", "figure", "figures", "table", "tables", "notes", "note", "examples", "example",
    "remarks", "general considerations", "generalities", "general provisions", "preamble", "purpose", "objective",
    "normative references", "field of application", "descriptive documents", "electrical data", "test report", "summary",
    "general information", "miscellaneous", "other", "others", "reserved", "vacant", "intentionally left blank",
}


_PAROLE_VUOTE = {"and", "or", "by", "of", "the", "a", "an", "in", "on", "to", "for", "with", "as", "at", "also", "any",
                 "et", "ou", "de", "la", "le", "und", "oder", "der", "die", "das", "y", "o", "e", "di", "il"}


def _termine_tronco(termine: str) -> bool:
    """Termine che finisce con una parola di legamento ("any liquid commodity by"): è un pezzo di frase."""
    parole = re.findall(r"[^\W\d_]+", re.sub(r"\b[^\W\d_]{1,3}\d+\w*", "codice", termine.lower()))
    return bool(parole) and parole[-1] in ("and", "or", "by", "of", "the", "a", "an", "to", "for", "with", "under", "in")


def _frammento_di_frase(termine: str) -> bool:
    """Un pezzo di frase preso per un termine: "a thing by", "and", "by or under this Act and also",
    "in [6])", "instrument ) by", oppure una parola di una lingua non letta (venda nella legge sudafricana:
    "khwathisedzoineyatevhela", con il segno "˙")."""
    t = termine.strip().lower()
    # un codice in coda al termine ("dispersione di classe A1", "misuratore G4") non è una parola di legamento:
    # senza questa riga la "a" di "A1" faceva scartare la voce come pezzo di frase
    parole = re.findall(r"[^\W\d_]+(?:-[^\W\d_]+)*", re.sub(r"\b[^\W\d_]{1,3}\d+\w*", "codice", t))
    if not parole or all(p in _PAROLE_VUOTE for p in parole):
        return True
    if parole[0] in ("and", "or", "by", "also", "thing") or parole[-1] in ("and", "or", "by", "of", "the", "also", "a", "an", "to", "for", "with", "under"):
        return True
    if t.startswith("a thing"):
        return True
    if "˙" in termine or "ˆ" in termine:
        return True
    if termine.count("(") != termine.count(")") or termine.count("[") != termine.count("]"):
        return True
    # un simbolo tra parentesi spaziate "( X )" (NIST: "systematic (average) error ( X )") è un simbolo, non un frammento
    termine = re.sub(r"\(\s+(\S{1,3})\s+\)", r"(\1)", termine)
    # "(measurable) quantity" (GUM: parole facoltative tra parentesi) va bene; "(a) by" o "[6]) x" no
    if re.search(r"\s[\)\]]", termine) or re.match(r"^\[", termine) or re.match(r"^\([^)]*\)\s*$", termine) or re.match(r"^\([a-z]{1,3}\)", termine):
        return True
    if len(parole) == 1 and len(parole[0]) > 22:
        return True
    return False


_RIMANDO = re.compile(r"^(?:See|Voir|Siehe|Véase|Vedi|Cfr\.?|Refer to)\b|^has the same meaning as\b", re.I)


def definizione_chiara(voce: dict) -> bool:
    """Regola 31: resta solo ciò che definisce con chiarezza un termine.
    Si scartano i titoli di servizio dei documenti ("Deleted", "Equations", "Errors", "General Considerations"),
    le voci senza un testo che spieghi (meno di 20 lettere dopo il termine) e i blocchi di sole formule o sigle."""
    termine = (voce.get("termine") or "").strip()
    testo = (voce.get("testo_verbatim") or "").strip()
    if not termine or not testo:
        return False
    if re.sub(r"[^a-z ]", "", termine.lower()).strip() in _TITOLI_DI_SERVIZIO and not voce.get("titolo_ammesso"):
        return False
    if _frammento_di_frase(termine):
        return False
    corpo = testo
    i = corpo.lower().find(termine.lower())
    if 0 <= i <= 40:
        corpo = corpo[i + len(termine):]
    lettere = re.findall(r"[^\W\d_]", corpo)
    if len(lettere) < (12 if voce.get("breve_ammessa") else 20):
        return False
    # un rimando ("See 'excess and deficiency'", "has the same meaning as in the Fuel Tax Act") non definisce nulla
    if _RIMANDO.match(corpo.strip(" .–-:")) and len(lettere) < 90:
        return False
    # un blocco di formule o tabelle ha poche lettere rispetto a simboli e cifre;
    # i rimandi in coda "[3.30, 3.31, 3.34]" e "(Added 2007)" dei glossari NIST non contano
    senza_rimandi = re.sub(r"\[[^\]]*\]|\((?:Added|Amended)[^)]*\)", "", corpo)
    if len(lettere) < 0.5 * len(senza_rimandi.replace(" ", "")):
        return False
    return True


def estrai_tutto() -> None:
    CANDIDATI.mkdir(parents=True, exist_ok=True)
    for id_fonte, fonte in carica_fonti().items():
        f = file_testo(id_fonte)
        if not f.exists():
            print(f"--   {id_fonte}: testo non scaricato, salto")
            continue
        estrattore = ESTRATTORI.get(fonte.get("estrattore") or "")
        if not estrattore:
            print(f"--   {id_fonte}: nessun estrattore indicato (fonte scaricata e collegamento verificato, lettura da scrivere)")
            continue
        testo = f.read_text(encoding="utf-8")
        rit = fonte.get("ritaglio")
        if rit:
            # Una Gazzetta Ufficiale contiene più atti: si tiene solo quello della fonte.
            # Se non si trovano con certezza inizio e fine dell'atto, NON si estrae nulla:
            # meglio zero definizioni che definizioni attribuite all'atto sbagliato.
            intero = testo
            testo = ritaglia(testo, rit)
            if testo and fonte.get("estrattore") == "voce_unica":
                # il ritaglio comincia sulla riga del termine: la pagina si conta sul documento intero
                dove = intero.rfind(testo)
                fonte = {**fonte, "_pagina": _pagina_di(intero, dove + len(testo) - len(testo.lstrip()))}
            if testo is None:
                print(f"!!   {id_fonte}: inizio o fine dell'atto non trovati nel documento, nessuna estrazione")
                scrivi_json(CANDIDATI / f"{id_fonte}.json", {"fonte": id_fonte, "estratto_il": adesso(), "voci": [], "errore": "ritaglio dell'atto non riuscito"})
                continue
        candidati = [v for v in estrattore(testo, fonte) if definizione_chiara(v)]
        scrivi_json(CANDIDATI / f"{id_fonte}.json", {"fonte": id_fonte, "estratto_il": adesso(), "voci": candidati})
        print(f"OK   {id_fonte}: {len(candidati)} definizioni candidate")


def _indice_termini_stranieri() -> dict[tuple[str, str], str]:
    """(lingua, termine normalizzato) -> id della scheda, per agganciare le fonti straniere alle schede italiane."""
    indice = {}
    for percorso in TERMINI.glob("*.json"):
        s = leggi_json(percorso)
        for lingua, termine in (s.get("termini_altre_lingue") or {}).items():
            indice[(lingua, slug(termine))] = s["id"]
        for lingua, lista in (s.get("alias_altre_lingue") or {}).items():
            for termine in lista:
                indice.setdefault((lingua, slug(termine)), s["id"])
    return indice


def unisci_candidati() -> None:
    """Aggiunge ogni candidato alla scheda del suo termine, senza toccare le parti redazionali.

    Una fonte straniera (per esempio il VIML in inglese) finisce nella scheda italiana che
    dichiara quel termine in 'termini_altre_lingue'; se non c'è, nasce una scheda nuova
    con il termine straniero, da tradurre e rinominare a mano.
    """
    fonti = carica_fonti()
    indice = _indice_termini_stranieri()
    try:
        from correzioni import leggi_tutte
        sbagliate = {(c.get("fonte_id"), c.get("riferimento")) for c in leggi_tutte() if c.get("esito") == "sbagliata"}
    except ImportError:
        sbagliate = set()
    for file_c in sorted(CANDIDATI.glob("*.json")):
        dati = leggi_json(file_c)
        fonte = fonti.get(dati["fonte"], {})
        italiano_ufficiale = fonte.get("testo_ufficiale_italiano", False)
        lingua = fonte.get("lingua_originale", "xx")
        for voce in dati["voci"]:
            if (dati["fonte"], voce["riferimento"]) in sbagliate:
                continue  # una persona ha detto che non è una definizione (dati/correzioni.jsonl)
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
                **({"proposta_dalla_rete": True, "confermata_da": {"autore": voce.get("confermata_da")}} if voce.get("proposta_dalla_rete") else {}),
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
