"""Controllo di qualità di tutte le schede, una per una.

Legge il vocabolario costruito (sito/vocabolario.json) e cerca i difetti che un lettore vede:
  A. scheda senza definizione ufficiale;
  B. nome del termine troncato o sporco (finisce con "of", "the", "di", "del"…; contiene numeri di voce;
     è lunghissimo perché ha inghiottito la definizione);
  C. definizione che ingloba le voci vicine (dentro compare il numero della voce che segue);
  D. trattino a metà parola rimasto dalla fine riga ("mo- tivi");
  E. definizione che non chiude (finisce con una preposizione o un articolo: testo tagliato);
  F. intestazioni, piè di pagina, numeri di pagina o indirizzi web finiti dentro la definizione;
  G. definizione troppo corta o vuota;
  H. stessa definizione, stessa fonte, su due schede diverse (doppione);
  I. definizione straniera senza traduzione italiana; termine straniero senza nome italiano;
  L. spiegazioni della redazione mancanti (significato, scopo, importanza, esempi);
  M. definizione "da verificare" (testo non trovato identico nel documento);
  N. etichette mancanti (traduzioni e spiegazioni devono dire chi le ha scritte e che non sono ufficiali).

Non corregge niente: scrive dati/rapporto_qualita.json e un riepilogo leggibile.
Le definizioni ufficiali non si toccano mai (regola 4): i difetti di estrazione si correggono nel lettore
(strumenti/estrai.py) rileggendo la fonte; quelli della redazione si correggono in dati/termini.

Uso:
  python strumenti/qualita.py [--vocabolario sito/vocabolario.json] [--soglia N]
  esce con 1 se i difetti GRAVI (A, C, G, H) superano la soglia (predefinita: nessun limite).
"""
from __future__ import annotations

import argparse
import collections
import json
import re
import sys
import unicodedata
from pathlib import Path

RADICE = Path(__file__).resolve().parent.parent
VOCABOLARIO = RADICE / "sito" / "vocabolario.json"
NOMI_PROPRI = {"Unioncamere", "Scia", "MeV", "OIML", "SI", "CE", "UE", "WELMEC"}


def _leggi(percorso: Path) -> dict:
    try:
        return json.loads(percorso.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
RAPPORTO = RADICE / "dati" / "rapporto_qualita.json"

GRAVI = {"A", "C", "G", "H"}

NOMI = {
    "A": "scheda senza definizione ufficiale",
    "B": "nome del termine troncato o sporco",
    "C": "definizione che ingloba le voci vicine",
    "D": "trattino a metà parola",
    "E": "definizione tagliata (non chiude)",
    "F": "intestazione, piè di pagina o indirizzo dentro la definizione",
    "G": "definizione vuota o troppo corta",
    "H": "doppione: stesso concetto o stessa definizione su due schede",
    "I": "traduzione italiana mancante",
    "L": "spiegazione della redazione mancante",
    "M": "definizione da verificare",
    "N": "etichetta mancante su traduzione o spiegazione",
}

# Parole con cui un nome o una definizione non può finire (lingue delle fonti).
FINALI_TRONCHI = {
    "en": {"of", "the", "a", "an", "and", "or", "to", "for", "in", "on", "by", "with", "from", "at", "as",
           "which", "that", "is", "are", "be", "its", "their", "than", "between"},
    "it": {"di", "del", "della", "dei", "degli", "delle", "dello", "il", "lo", "la", "i", "gli", "le", "un",
           "uno", "una", "e", "o", "a", "al", "alla", "ai", "agli", "alle", "da", "dal", "dalla", "in", "nel",
           "nella", "con", "su", "sul", "per", "tra", "fra", "che", "è", "sono"},
    "fr": {"de", "du", "des", "le", "la", "les", "un", "une", "et", "ou", "à", "au", "aux", "en", "dans",
           "par", "pour", "sur", "avec", "que", "qui", "est"},
    "de": {"der", "die", "das", "des", "dem", "den", "ein", "eine", "einer", "eines", "und", "oder", "zu",
           "zur", "zum", "von", "vom", "mit", "für", "auf", "in", "im", "an", "am", "bei", "ist"},
    "es": {"de", "del", "la", "el", "los", "las", "un", "una", "y", "o", "a", "al", "en", "por", "para",
           "con", "que", "es"},
    "nl": {"de", "het", "een", "van", "en", "of", "in", "op", "met", "voor", "door", "aan", "is"},
}
TUTTI_FINALI = set().union(*FINALI_TRONCHI.values())

# Righe di servizio tipiche finite dentro le definizioni.
SERVIZIO = [
    (re.compile(r"\bOIML\s+[RDGV]\s*\d+(?:-\d+)*\s*:\s*\d{4}\s*\((?:E|F)\)"), "intestazione OIML"),
    (re.compile(r"\bWELMEC\s+Guide\s+\d+(?:\.\d+)*\s*:\s*\d{4}\s+\d+\b"), "piè di pagina WELMEC"),
    (re.compile(r"\b(?:Page|Seite|Pagina|Página)\s+\d+\s+(?:of|von|di|de)\s+\d+\b", re.I), "numero di pagina"),
    (re.compile(r"\[\[PAGINA \d+\]\]"), "segno di pagina"),
    (re.compile(r"\[\[VOCE\]\]"), "segno di voce"),
    (re.compile(r"https?://\S+|www\.\S+\.\w{2,}"), "indirizzo web"),
    (re.compile(r"Gazzetta Ufficiale .{0,40}Serie generale", re.I), "testata della Gazzetta"),
    (re.compile(r"Official Journal of the European Union|Gazzetta ufficiale dell'Unione europea\s+L\s*\d", re.I),
     "testata della Gazzetta UE"),
    (re.compile(r"//:sptth|gro\.\w+//|\.HB\.TSIN"), "intestazione di pagina capovolta"),
    (re.compile(r"\u00a9|\(c\)\s*OIML|All rights reserved", re.I), "nota di copyright"),
]

# Trattino a metà parola: minuscola-trattino-spazio-minuscola, esclusi i casi veri ("pre- and post-", "e-mail").
TRATTINO = re.compile(r"\b([a-zà-ÿ]{2,})-\s+([a-zà-ÿ]{2,})\b")
CONGIUNZIONI_DOPO_TRATTINO = {"and", "or", "und", "oder", "e", "o", "et", "ou", "y", "en", "of"}

NUMERO_VOCE = re.compile(r"(?<![\d.,])(\d{1,2}(?:\.\d{1,3}){1,4})\.?(?![\d,])")


def _norm(t: str) -> str:
    t = unicodedata.normalize("NFKC", t or "").lower()
    return re.sub(r"[^\w]+", " ", t).strip()


def _ultima_parola(t: str) -> str:
    parole = re.findall(r"[\wà-ÿ]+", t or "")
    return parole[-1].lower() if parole else ""


def numero_della_voce(rif: str | None) -> tuple[int, ...] | None:
    m = re.search(r"(\d+(?:\.\d+)+)", rif or "")
    return tuple(int(x) for x in m.group(1).split(".")) if m else None


def voci_successive(num: tuple[int, ...]) -> set[str]:
    """I numeri che una voce vicina può avere: 3.3.6.6 → 3.3.6.7, 3.3.7, 3.4."""
    fuori = set()
    for livello in range(len(num), 1, -1):
        testa = list(num[:livello])
        testa[-1] += 1
        fuori.add(".".join(map(str, testa)))
    return fuori


def _testo_def(df: dict) -> str:
    return (df.get("testo_verbatim") or "").strip()


def _corpo_def(df: dict, nome: str) -> str:
    """La definizione senza il numero e il nome in testa (le voci OIML li conservano)."""
    t = _testo_def(df)
    t = re.sub(r"^\s*\d+(?:\.\d+)*\.?\s*", "", t)
    if nome and _norm(t).startswith(_norm(nome)):
        # toglie tante parole quante ne ha il nome
        n = len(nome.split())
        t = " ".join(t.split()[n:])
    return t.strip()


def controlla_scheda(sc: dict) -> list[dict]:
    difetti = []

    def d(codice, dettaglio, definizione=None):
        voce = {"codice": codice, "dettaglio": dettaglio}
        if definizione is not None:
            voce["fonte_id"] = definizione.get("fonte_id")
            voce["riferimento"] = definizione.get("riferimento")
        difetti.append(voce)

    defs = sc.get("definizioni") or []
    altri = sc.get("termini_altre_lingue") or {}
    nomi = [sc.get("termine")] + list(altri.values())
    nomi = [n for n in nomi if n]
    nome_orig = next(iter(altri.values()), None) or sc.get("termine") or ""

    # A
    if not defs:
        d("A", "nessuna definizione ufficiale agganciata")

    # B
    for lingua, nome in [("it", sc.get("termine"))] + list(altri.items()):
        if not nome:
            continue
        ult = _ultima_parola(nome)
        simbolo = re.search(r",\s*\S{1,4}$|\(\w{1,3}\)$", nome)
        if not simbolo and ult in FINALI_TRONCHI.get(lingua, TUTTI_FINALI) and len(nome.split()) > 1:
            d("B", f"nome {lingua} «{nome}» finisce con «{ult}»")
        if len(nome) > 90:
            d("B", f"nome {lingua} lungo {len(nome)} caratteri: forse contiene la definizione")
        if re.search(r"(?:^|\s)\d+(?:\.\d+)+\s|\s\d{1,2}\s+[A-Z][a-z]", nome + " "):
            d("B", f"nome {lingua} «{nome}» contiene un numero di voce")
        if re.search(r"\badapted from\b|\b(?:VIM|VIML|OIML|ISO|IEC)\b.{0,20}\d|\[\d+\]", nome, re.I):
            d("B", f"nome {lingua} «{nome}» contiene un riferimento alla fonte")
        if nome != nome.strip() or "  " in nome:
            d("B", f"nome {lingua} «{nome}» con spazi di troppo")
    tt = (sc.get("termine_tradotto") or {}).get("testo")
    nome_it = sc.get("termine") or tt
    if nome_it and re.match(r"^[A-ZÀ-Ý][a-zà-ÿ]", nome_it) and nome_it.split()[0] not in NOMI_PROPRI:
        d("B", f"nome italiano «{nome_it}» con l'iniziale maiuscola (nei vocabolari i termini comuni si scrivono minuscoli)")
    if tt and not re.search(r",\s*\S{1,4}$|\(\w{1,3}\)$", tt) and _ultima_parola(tt) in FINALI_TRONCHI["it"] and len(tt.split()) > 1:
        d("B", f"nome italiano tradotto «{tt}» finisce con «{_ultima_parola(tt)}»")

    for df in defs:
        testo = _testo_def(df)
        corpo = _corpo_def(df, nome_orig)
        lingua = df.get("lingua") or "en"
        # G
        if len(_norm(corpo)) < 12:
            d("G", f"definizione di {len(corpo)} caratteri: «{testo[:80]}»", df)
            continue
        # C
        num = numero_della_voce(df.get("riferimento"))
        if num and len(num) >= 2:
            trovati = []
            for m in NUMERO_VOCE.finditer(corpo):
                if m.group(1) in voci_successive(num):
                    # deve essere seguito da parole (un titolo), non da un'unità o una cifra
                    dopo = corpo[m.end():m.end() + 30]
                    if re.match(r"\s+[A-Za-zÀ-ÿ]", dopo):
                        trovati.append(m.group(1))
            if trovati:
                d("C", f"dentro la voce {'.'.join(map(str, num))} compaiono le voci {', '.join(sorted(set(trovati)))}", df)
        if len(corpo) > 2500 and df.get("fonte_id", "").startswith(("oiml", "welmec", "jcgm")):
            d("C", f"definizione lunga {len(corpo)} caratteri: forse contiene più voci", df)
        # D
        for m in TRATTINO.finditer(testo):
            if m.group(2).lower() in CONGIUNZIONI_DOPO_TRATTINO:
                continue
            d("D", f"«{m.group(0)}»", df)
            break
        # E
        fine = testo.rstrip()
        ult = _ultima_parola(fine)
        if fine and fine[-1] not in ".;:)]»\"'”’" and ult in FINALI_TRONCHI.get(lingua, TUTTI_FINALI):
            d("E", f"finisce con «…{fine[-40:]}»", df)
        elif fine.endswith(("-", "–", "(")) or (fine.endswith(",") and not re.search(r"§|Art\.|art\.|section|regulation|lettera|Definiciones|Article", df.get("riferimento") or "")):
            d("E", f"finisce con «…{fine[-40:]}»", df)
        # F
        for sch, cosa in SERVIZIO:
            m = sch.search(testo)
            if m:
                d("F", f"{cosa}: «{m.group(0)[:60]}»", df)
        # I
        if lingua != "it" and not df.get("testo_ufficiale_italiano"):
            tr = df.get("traduzione_italiana")
            if not tr or not (tr.get("testo") or "").strip():
                d("I", f"definizione in {lingua} senza traduzione italiana", df)
            elif len(testo) > 60 and len(re.findall(r"[^\W\d_]", tr["testo"])) < 0.3 * len(re.findall(r"[^\W\d_]", testo)):
                # traduzione monca: per esempio solo il numero «12°» della voce di un decreto francese
                d("I", f"traduzione italiana incompleta: «{tr['testo'][:40]}»", df)
            elif not re.search(r"non ufficiale", tr.get("etichetta") or "", re.I):
                d("N", "traduzione senza etichetta «non ufficiale»", df)
        # M
        if df.get("stato") != "verificato":
            d("M", f"stato «{df.get('stato')}»", df)

    # I (nome)
    if not sc.get("termine") and not tt and any(df.get("lingua") != "it" for df in defs):
        d("I", "termine straniero senza nome italiano")
    # L / N
    for campo in ("significato_semplice", "scopo", "importanza", "esempi"):
        v = sc.get(campo)
        if not v or not (v.get("testo") or v.get("voci")):
            if defs:
                d("L", f"manca «{campo}»")
        elif "spiegazione" not in (v.get("etichetta") or ""):
            d("N", f"«{campo}» senza etichetta «spiegazione della redazione»")
    return difetti


def _inizi_di_definizione(schede: list) -> dict[str, set]:
    """Le prime 8 parole di ogni definizione (senza numero e nome), per riconoscerle dentro altre voci."""
    inizi = collections.defaultdict(set)
    for sc in schede:
        altri = sc.get("termini_altre_lingue") or {}
        nome = next(iter(altri.values()), None) or sc.get("termine") or ""
        for df in sc.get("definizioni") or []:
            parole = _norm(_corpo_def(df, nome)).split()
            if len(parole) >= 8:
                inizi[" ".join(parole[:8])].add(sc["id"])
    return inizi


def voci_inglobate(sc: dict, inizi: dict) -> list[dict]:
    """C: la definizione contiene, non all'inizio, l'inizio di una definizione di un'altra scheda."""
    fuori = []
    altri = sc.get("termini_altre_lingue") or {}
    nome = next(iter(altri.values()), None) or sc.get("termine") or ""
    for df in sc.get("definizioni") or []:
        parole = _norm(_corpo_def(df, nome)).split()
        if len(parole) < 20:
            continue
        for i in range(0, len(parole) - 7):
            chiave = " ".join(parole[i:i + 8])
            ids = inizi.get(chiave)
            if ids and sc["id"] not in ids:
                if i < 7:
                    fuori.append({"codice": "H", "fonte_id": df.get("fonte_id"), "riferimento": df.get("riferimento"),
                                  "dettaglio": f"stesso concetto anche nella scheda «{sorted(ids)[0]}» (da unire)"})
                    continue
                fuori.append({"codice": "C", "fonte_id": df.get("fonte_id"), "riferimento": df.get("riferimento"),
                              "dettaglio": f"contiene la definizione di «{sorted(ids)[0]}» a partire da «{chiave}»"})
                break
    return fuori


def controlla_tutto(voc: dict) -> dict:
    schede = voc.get("schede") or []
    per_scheda = {}
    inizi = _inizi_di_definizione(schede)
    # H: doppioni
    visti = collections.defaultdict(list)
    for sc in schede:
        for df in sc.get("definizioni") or []:
            chiave = (df.get("fonte_id"), _norm(_corpo_def(df, "")))
            if len(chiave[1]) >= 20:
                visti[chiave].append(sc["id"])
    # H: stesso nome italiano (senza badare alle maiuscole) su due schede, salvo omonimi registrati
    omonimi = {g["nome"] for g in _leggi(RADICE / "dati" / "qualita_omonimi.json").get("gruppi", []) if not g.get("ids")}
    fuori = {i for g in _leggi(RADICE / "dati" / "qualita_omonimi.json").get("gruppi", []) for i in g.get("ids", [])}
    per_nome = collections.defaultdict(list)
    for sc in schede:
        n = (sc.get("termine") or (sc.get("termine_tradotto") or {}).get("testo") or "").strip().lower()
        if n and n not in omonimi and sc["id"] not in fuori:
            per_nome[n].append(sc["id"])
    for sc in schede:
        dif = controlla_scheda(sc)
        n = (sc.get("termine") or (sc.get("termine_tradotto") or {}).get("testo") or "").strip().lower()
        altri_nome = [x for x in per_nome.get(n, []) if x != sc["id"]]
        if altri_nome:
            dif.append({"codice": "H", "dettaglio": f"stesso nome italiano «{n}» anche nella scheda: {', '.join(sorted(altri_nome)[:5])}"})
        gia = {(x.get("fonte_id"), x.get("riferimento")) for x in dif if x["codice"] == "C"}
        dif += [x for x in voci_inglobate(sc, inizi) if (x["fonte_id"], x["riferimento"]) not in gia]
        for df in sc.get("definizioni") or []:
            chiave = (df.get("fonte_id"), _norm(_corpo_def(df, "")))
            altri = [x for x in visti.get(chiave, []) if x != sc["id"]]
            if altri:
                dif.append({"codice": "H", "dettaglio": f"stessa definizione anche in: {', '.join(sorted(set(altri))[:5])}",
                            "fonte_id": df.get("fonte_id"), "riferimento": df.get("riferimento")})
        if dif:
            per_scheda[sc["id"]] = dif
    conteggi = collections.Counter(x["codice"] for v in per_scheda.values() for x in v)
    per_fonte = collections.defaultdict(collections.Counter)
    for v in per_scheda.values():
        for x in v:
            if x.get("fonte_id"):
                per_fonte[x["fonte_id"]][x["codice"]] += 1
    return {
        "vocabolario_generato_il": voc.get("generato_il"),
        "schede_controllate": len(schede),
        "schede_con_difetti": len(per_scheda),
        "schede_senza_difetti": len(schede) - len(per_scheda),
        "conteggi": {k: {"nome": NOMI[k], "quanti": conteggi.get(k, 0)} for k in NOMI},
        "per_fonte": {f: dict(c) for f, c in sorted(per_fonte.items(), key=lambda kv: -sum(kv[1].values()))},
        "schede": per_scheda,
    }


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--vocabolario", default=str(VOCABOLARIO))
    ap.add_argument("--rapporto", default=str(RAPPORTO))
    ap.add_argument("--soglia", type=int, default=None)
    a = ap.parse_args(argv)
    voc = json.loads(Path(a.vocabolario).read_text(encoding="utf-8"))
    rap = controlla_tutto(voc)
    Path(a.rapporto).write_text(json.dumps(rap, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"Schede controllate: {rap['schede_controllate']}, senza difetti: {rap['schede_senza_difetti']}")
    for k, v in rap["conteggi"].items():
        print(f"  {k} {v['nome']}: {v['quanti']}")
    gravi = sum(rap["conteggi"][k]["quanti"] for k in GRAVI)
    if a.soglia is not None and gravi > a.soglia:
        print(f"Difetti gravi {gravi} oltre la soglia {a.soglia}")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
