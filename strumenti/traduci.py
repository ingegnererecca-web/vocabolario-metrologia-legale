"""Traduzione automatica di servizio dei termini e delle definizioni straniere.

Regola (REGOLE.md, regola 6 e 25): la definizione ufficiale resta il testo originale copiato parola per
parola; la traduzione è un aiuto alla lettura, etichettata "traduzione automatica di servizio, non
ufficiale", mai spacciata per testo ufficiale. Il traduttore è Argos Translate (programma libero, gira
dentro GitHub senza mandare testi a servizi esterni).

Che cosa fa:
  - per ogni definizione straniera con testo verbatim: riempie traduzione_italiana.testo;
  - per ogni scheda senza termine italiano ufficiale: scrive termine_tradotto {testo, etichetta, autore, data}
    (il campo 'termine' resta vuoto: lì va solo un termine italiano ufficiale o approvato da una persona);
  - prima di tutto guarda dati/traduzioni_redazione.json (su main): traduzioni rilette e corrette a mano
    sul testo originale, con i termini italiani usati nel VIM/VIML; se c'è una voce, vale quella, anche al
    posto di una traduzione del programma già presente nella scheda (mai al posto di testi "redazione (bozza…)");
  - ricorda ogni traduzione in dati/traduzioni.json (impronta del testo -> traduzione) per non rifarla;
    una persona può correggere una traduzione in quel file (campo "corretta_da") e il programma la rispetta.

Uso:  python strumenti/traduci.py [--solo-termini] [--massimo N]
"""
from __future__ import annotations

import argparse
import os
import hashlib
import re
import sys
from pathlib import Path

from comune import DATI, TERMINI, adesso, carica_fonti, leggi_json, oggi, scrivi_json

MEMORIA = DATI / "traduzioni.json"
REVISIONATE = DATI / "traduzioni_redazione.json"   # traduzioni riviste a mano: valgono più del programma
ETICHETTA = "traduzione automatica di servizio, non ufficiale"
ETICHETTA_RIVISTA = "traduzione della redazione, non ufficiale"
MOTORE = "Argos Translate (programma, senza revisione umana)"
AUTORE_RIVISTA = "redazione (traduzione rivista sul testo originale)"
GLOSSARIO = DATI / "glossario_traduzioni.json"   # parole di metrologia che il programma sbaglia sempre
DUBBI = DATI / "dubbi_traduzione.json"   # parole con senso diverso o dubbio (es. calibration/adjustment): segnalate, non corrette
PROPOSTE = DATI / "rete" / "proposte.json"   # proposte della rete neurale (tradotte anche loro)
MOTORE_GLOSSARIO = "Argos Translate (programma) con correzione automatica delle parole di metrologia"
_LINGUE_BASE = ("en", "fr", "de", "es", "pt", "nl", "sv", "da", "fi", "pl", "cs", "sk", "hr", "sl", "hu", "ro", "bg",
                "el", "lt", "lv", "et", "tr", "ru", "uk", "ja", "zh", "ko", "ar", "ms", "id")


def _lingue() -> tuple:
    """Lingue di partenza da tradurre in italiano: l'elenco base più OGNI lingua_originale delle fonti registrate.
    Regola di Maurizio (17/12/2026 sera): quando entra una nazione nuova con una lingua diversa,
    il sistema di traduzione si aggiorna da solo (si prova il modello diretto, altrimenti si passa dall'inglese)."""
    lingue = list(_LINGUE_BASE)
    try:
        for f in (carica_fonti() or {}).values():
            l = (f.get("lingua_originale") or "").strip().lower()[:2] if isinstance(f, dict) else ""
            if l and l != "it" and l.isalpha() and l not in lingue:
                lingue.append(l)
    except Exception as e:   # fonti non leggibili: resta l'elenco base
        print(f"Elenco delle fonti non leggibile per le lingue ({e}): uso l'elenco base")
    return tuple(lingue)


LINGUE = _lingue()   # lingue di partenza per cui si prova a installare il modello → it
LINGUE_RAPPORTO = DATI / "lingue_traduzione.json"   # quali lingue hanno un modello e quali no (da dire a Maurizio)


def _impronta(lingua: str, testo: str) -> str:
    return hashlib.sha1(f"{lingua}\n{testo}".encode("utf-8")).hexdigest()


class Traduttore:
    """Involucro di Argos: installa i modelli che mancano, traduce, e non blocca il giro se qualcosa manca."""

    def __init__(self):
        self.pronto: dict[str, bool] = {}
        try:
            # Le versioni nuove di PyTorch (dalla 2.6) caricano i modelli solo in formato "weights_only":
            # i modelli di frase di Argos (stanza) sono nel formato vecchio e senza questa variabile
            # ogni traduzione fallisce ("Cannot use weights_only=True…", giro del 17/12/2026 sera).
            os.environ.setdefault("TORCH_FORCE_NO_WEIGHTS_ONLY_LOAD", "1")
            import argostranslate.package as pacchetti
            import argostranslate.translate as traduzione
        except ImportError:
            print("Argos Translate non installato: nessuna traduzione automatica in questo giro")
            self._tr = None
            return
        self._tr = traduzione
        try:
            pacchetti.update_package_index()
            disponibili = pacchetti.get_available_packages()
        except Exception as e:  # rete assente: si usano i modelli già installati
            print(f"Indice dei modelli non raggiungibile ({e}); uso i modelli già installati")
            disponibili = []
        installati = {(p.from_code, p.to_code) for p in pacchetti.get_installed_packages()}

        def installa(da: str, a: str) -> bool:
            if (da, a) in installati:
                return True
            pacc = [p for p in disponibili if p.from_code == da and p.to_code == a]
            if not pacc:
                return False
            try:
                pacchetti.install_from_path(pacc[0].download())
                installati.add((da, a))
                print(f"Modello {da}->{a} installato")
                return True
            except Exception as e:
                print(f"Modello {da}->{a} non installabile: {e}")
                return False

        for lingua in LINGUE:
            if installa(lingua, "it"):
                self.pronto[lingua] = True
            elif lingua != "en" and installa(lingua, "en") and installa("en", "it"):
                # Argos non ha il modello diretto (es. spagnolo->italiano): passa dall'inglese
                self.pronto[lingua] = True
                print(f"Lingua {lingua}: traduzione passando dall'inglese ({lingua}->en->it)")
            else:
                print(f"Lingua {lingua}: nessun modello disponibile, resta senza traduzione")
        try:
            scrivi_json(LINGUE_RAPPORTO, {
                "nota": "Lingue delle fonti e modello di traduzione verso l'italiano (Argos Translate). Le lingue in 'senza_modello' restano senza traduzione automatica: vanno tradotte a mano in dati/traduzioni_redazione.json.",
                "data": oggi(),
                "con_modello": sorted(l for l in LINGUE if self.pronto.get(l)),
                "senza_modello": sorted(l for l in LINGUE if not self.pronto.get(l))})
        except Exception as e:
            print(f"Rapporto lingue non scritto: {e}")

    def traduci(self, testo: str, lingua: str) -> str | None:
        if not self._tr or not self.pronto.get(lingua):
            return None
        try:
            return self._tr.translate(testo, lingua, "it").strip() or None
        except Exception as e:
            self.fallite = getattr(self, "fallite", 0) + 1
            if self.fallite <= 3:
                print(f"Traduzione fallita ({lingua}): {e}")
            return None


def _pulisci_per_traduzione(testo: str) -> str:
    """Toglie il numero di voce iniziale ("2.05 ", "T.1.1 ") e gli a capo; il verbatim nella scheda non cambia."""
    testo = re.sub(r"^\s*(?:T|[A-Z]?\d{1,2})(?:\.\d{1,3})*\.?\s+", "", testo)
    # numeri "alla francese" ("12° ", "1er ", "1re ") e lettere "a) ": Argos altrimenti traduce solo il numero
    testo = re.sub(r"^\s*\d{1,2}\s?(?:°|º|er|re|bis|ter)\s+|^\s*[a-z]\)\s+", "", testo)
    return re.sub(r"\s+", " ", testo).strip()


_CAL = re.compile(r"cali-?\s?bra[tc]|étalonn|etalonn|kalibrier", re.I)
_ADJ = re.compile(r"adjust|ajust|calibrage|justier", re.I)
_DUBBI_FONTE = [
    (re.compile(r"calibration (parameter|adjustment)|calibration parameters?\s*\(e\.\s?g\.[^)]*adjust", re.I),
     "la fonte chiama 'calibration' (taratura) un parametro che serve a regolare lo strumento: per il VIM sarebbe 'adjustment' (regolazione)"),
    (re.compile(r"\bgaug(ing|ed)\b", re.I),
     "'gauging' (serbatoi): assegnare i volumi alle tacche dell'asta; parola diversa da 'calibration': resa in modo descrittivo con il termine originale accanto"),
    (re.compile(r"verification.{0,120}adjust", re.I | re.S),
     "la fonte fa rientrare la regolazione ('adjusting') nella verificazione: senso diverso dal VIM"),
    (re.compile(r"self-calibrat|auto-?calibrat", re.I),
     "'self-calibration': per il VIM (2.39 nota 2) è in realtà una regolazione"),
]


def dubbio_taratura(originale: str, italiano: str) -> list[str]:
    """Casi da segnalare (non da correggere): la parola della fonte ha un senso diverso o dubbio
    rispetto a taratura (calibration, VIM 2.39) e regolazione (adjustment, VIM 3.11)."""
    motivi = [m for r, m in _DUBBI_FONTE if r.search(originale or "")]
    resta = re.search(r"calibr", italiano or "", re.I) and not re.search(r"calibrator|calibratore", (originale or "") + (italiano or ""), re.I)
    if resta and _CAL.search(originale or ""):
        motivi.append("la fonte dice 'calibration' ma la traduzione dice 'calibrazione': in italiano metrologico è 'taratura' (VIM 2.39)")
    elif resta:
        motivi.append("nella traduzione resta 'calibr…' ma la fonte non dice né 'calibration' né 'adjustment': parola da controllare")
    if _CAL.search(originale or "") and _ADJ.search(originale or "") and not motivi:
        pass  # la fonte usa le due parole distinte: la traduzione le tiene distinte (taratura / regolazione)
    return motivi


def _radice(testo: str) -> str:
    """Parole senza l'ultima vocale: 'divisioni della scala' e 'divisione della scala' si confrontano uguali."""
    articoli = {"il", "lo", "la", "l", "i", "gli", "le", "un", "uno", "una"}
    return " ".join(re.sub(r"(?:io|ie|ia|[aeiouàèéìòù])$", "", w) for w in re.findall(r"\w+", (testo or "").lower()) if w not in articoli)


def carica_dizionario(cartella=None) -> dict:
    """Termini italiani definiti nel vocabolario, con le parole straniere che li indicano.
    Regola di Maurizio (17/12/2026): ogni parola tecnica tradotta deve derivare da un termine definito nel vocabolario."""
    diz = {}
    for percorso in sorted((cartella or TERMINI).glob("*.json")):
        s = leggi_json(percorso) or {}
        if not s.get("termine"):
            continue
        forme = list((s.get("termini_altre_lingue") or {}).items())
        for l, ts in (s.get("alias_altre_lingue") or {}).items():
            forme += [(l, t) for t in (ts if isinstance(ts, list) else [ts])]
        for l, t in forme:
            if t and len(t.strip()) >= 4:
                diz.setdefault(l, {}).setdefault(t.lower().strip(), set()).add((s["termine"], s.get("id")))
    return diz


def termini_non_usati(originale: str, lingua: str, italiano: str, diz: dict) -> list[dict]:
    """Termini del vocabolario presenti nella fonte ma non resi con il loro termine italiano.
    Si guarda prima il termine più lungo ('maximum permissible error' prima di 'error')."""
    voci = diz.get(lingua) or {}
    if not originale or not italiano or not voci:
        return []
    testo = originale.lower()
    rad_it = " " + _radice(italiano) + " "
    trovati = []
    for estero in sorted(voci, key=len, reverse=True):
        rx = re.compile(r"\b" + re.escape(estero) + r"(?:s|es)?\b")
        if not rx.search(testo):
            continue
        if " " not in estero and lingua == "en":
            # una parola sola usata come aggettivo ('measurement transducer') in italiano diventa 'di misura':
            # conta solo quando è un sostantivo a sé
            da_solo = re.compile(r"\b" + re.escape(estero) + r"(?:s|es)?\b(?=\s*(?:$|[,.;:()\[\]]|(?:of|is|are|was|were|be|and|or|in|by|for|with|to|that|which|at|on|shall|may|must|from|as|under|without|within)\b))")
            if not da_solo.search(testo):
                testo = rx.sub(" § ", testo)
                continue
        testo = rx.sub(" § ", testo)   # il termine più lungo copre quelli più corti contenuti in esso
        italiani = sorted(voci[estero])
        if not any(" " + _radice(i) + " " in rad_it for i, _ in italiani):
            trovati.append({"estero": estero, "italiano": [i for i, _ in italiani], "schede": [x for _, x in italiani]})
    return trovati


def carica_glossario(percorso=GLOSSARIO) -> list[tuple]:
    regole = []
    for r in (leggi_json(percorso, {}) or {}).get("regole", []):
        regole.append((re.compile(r["cerca"], re.IGNORECASE), r["sostituisci"],
                       re.compile(r["se_originale"], re.IGNORECASE) if r.get("se_originale") else None,
                       re.compile(r["salvo_originale"], re.IGNORECASE) if r.get("salvo_originale") else None))
    return regole


def applica_glossario(it: str, originale: str, regole: list[tuple]) -> str:
    """Cambia solo parole di metrologia sbagliate dal programma (es. 'calibrazione' -> 'taratura').
    Mantiene la maiuscola iniziale. Non aggiunge e non toglie concetti: sostituisce una parola con quella giusta."""
    for cerca, sost, se_orig, salvo in regole:
        if se_orig and not se_orig.search(originale):
            continue
        if salvo and salvo.search(originale):
            continue

        def _rimpiazza(m, sost=sost):
            nuovo = m.expand(sost)
            return nuovo[:1].upper() + nuovo[1:] if m.group(0)[:1].isupper() else nuovo
        it = cerca.sub(_rimpiazza, it)
    return it


def _sostituibile(voce: dict | None) -> bool:
    """Una traduzione già nella scheda si può sostituire con quella rivista solo se l'ha fatta il programma."""
    if not voce or not voce.get("testo"):
        return True
    return voce.get("autore") in (MOTORE, MOTORE_GLOSSARIO, AUTORE_RIVISTA)


def _diversa(voce: dict | None, testo_rivisto: str) -> bool:
    voce = voce or {}
    return voce.get("testo") != testo_rivisto or voce.get("autore") != AUTORE_RIVISTA


def traduci_tutto(traduttore, solo_termini: bool = False, massimo: int | None = None, memoria_file=MEMORIA,
                  revisionate_file=REVISIONATE, glossario_file=GLOSSARIO, dubbi_file=None, proposte_file=None) -> dict:
    memoria = leggi_json(memoria_file, {})
    riviste = leggi_json(revisionate_file, {})
    regole = carica_glossario(glossario_file)
    fonti = carica_fonti()
    conta = {"termini": 0, "definizioni": 0, "dalla_memoria": 0, "nuove": 0, "schede_toccate": 0, "riviste": 0, "glossario": 0}
    dubbi = []
    _defs_da_segnare = []

    diz = carica_dizionario()
    non_usati = []

    def segna(scheda: str, cosa: str, fonte, originale: str, voce: dict | None, lingua: str | None = None):
        it = (voce or {}).get("testo") or ""
        for motivo in dubbio_taratura(originale, it):
            dubbi.append({"scheda": scheda, "cosa": cosa, "fonte": fonte, "motivo": motivo,
                          "originale": originale[:300], "italiano": it[:300], "autore": (voce or {}).get("autore")})
        if lingua and it:
            for t in termini_non_usati(originale, lingua, it, diz):
                non_usati.append({"scheda": scheda, "cosa": cosa, "fonte": fonte, **t,
                                  "italiano_tradotto": it[:300], "autore": (voce or {}).get("autore")})

    def con_glossario(voce: dict, originale: str, lingua: str | None = None) -> bool:
        """Ripassa col glossario una traduzione del programma già presente nella scheda.
        Se era già stata corretta, riparte dall'uscita grezza del programma (in memoria):
        così una regola cambiata (es. calibrazione -> taratura solo se l'originale dice 'calibration')
        si applica davvero e una correzione sbagliata non resta."""
        if not voce or voce.get("autore") not in (MOTORE, MOTORE_GLOSSARIO) or not voce.get("testo"):
            return False
        base = voce["testo"]
        grezza = (memoria.get(_impronta(lingua, originale)) or {}).get("it") if lingua else None
        if voce.get("autore") == MOTORE_GLOSSARIO and grezza:
            base = grezza
        nuovo = applica_glossario(base, originale, regole)
        autore = MOTORE if (grezza and base == grezza and nuovo == grezza) else MOTORE_GLOSSARIO
        if nuovo == voce["testo"] and autore == voce.get("autore"):
            return False
        voce["testo"], voce["autore"] = nuovo, autore
        conta["glossario"] += 1
        return True

    def rivista(testo: str, lingua: str) -> str | None:
        voce = riviste.get(_impronta(lingua, testo))
        return voce.get("it") if voce else None

    def tradotto(testo: str, lingua: str) -> str | None:
        k = _impronta(lingua, testo)
        voce = memoria.get(k)
        if voce and voce.get("it"):
            conta["dalla_memoria"] += 1
            return voce["it"]
        if massimo is not None and conta["nuove"] >= massimo:
            return None
        it = traduttore.traduci(testo, lingua)
        if it:
            memoria[k] = {"lingua": lingua, "originale": testo[:200], "it": it, "motore": MOTORE, "quando": adesso()}
            conta["nuove"] += 1
            if conta["nuove"] % 100 == 0:   # salvataggio a tappe: se il giro si interrompe, il lavoro fatto resta
                scrivi_json(memoria_file, memoria)
                print(f"  …{conta['nuove']} traduzioni nuove finora", flush=True)
        return it

    for percorso in sorted(TERMINI.glob("*.json")):
        s = leggi_json(percorso)
        cambiata = False
        if not s.get("termine"):
            altre = s.get("termini_altre_lingue") or {}
            lingua = next((l for l in LINGUE if altre.get(l)), None)
            rv = rivista(altre[lingua], lingua) if lingua else None
            if rv and _sostituibile(s.get("termine_tradotto")) and _diversa(s.get("termine_tradotto"), rv):
                s["termine_tradotto"] = {"testo": rv, "lingua_originale": lingua, "etichetta": ETICHETTA_RIVISTA,
                                         "autore": AUTORE_RIVISTA, "data": oggi()}
                conta["termini"] += 1
                conta["riviste"] += 1
                cambiata = True
            elif lingua and con_glossario(s.get("termine_tradotto"), altre[lingua], lingua):
                cambiata = True
            elif lingua and not (s.get("termine_tradotto") or {}).get("testo"):
                it = tradotto(altre[lingua], lingua)
                if it:
                    gl = applica_glossario(it, altre[lingua], regole)
                    s["termine_tradotto"] = {"testo": gl, "lingua_originale": lingua, "etichetta": ETICHETTA,
                                             "autore": MOTORE if gl == it else MOTORE_GLOSSARIO, "data": oggi()}
                    conta["termini"] += 1
                    cambiata = True
        if not s.get("termine"):
            altre = s.get("termini_altre_lingue") or {}
            lg = next((l for l in LINGUE if altre.get(l)), None)
            if lg:
                segna(percorso.stem, "termine", None, altre[lg], s.get("termine_tradotto"), lg)
        if not solo_termini:
            for d in s.get("definizioni", []):
                if d.get("testo_ufficiale_italiano") or not d.get("testo_verbatim"):
                    continue
                lingua = d.get("lingua") or fonti.get(d.get("fonte_id"), {}).get("lingua_originale")
                tr = d.get("traduzione_italiana") or {}
                if lingua not in LINGUE:
                    continue
                pulito = _pulisci_per_traduzione(d["testo_verbatim"])
                _defs_da_segnare.append((percorso.stem, d.get("fonte_id"), pulito, d, lingua))
                rv = rivista(pulito, lingua)
                if rv and _sostituibile(tr) and _diversa(tr, rv):
                    d["traduzione_italiana"] = {"testo": rv, "etichetta": ETICHETTA_RIVISTA, "autore": AUTORE_RIVISTA, "data": oggi()}
                    conta["definizioni"] += 1
                    conta["riviste"] += 1
                    cambiata = True
                    continue
                if tr.get("testo"):
                    if con_glossario(tr, pulito, lingua):
                        cambiata = True
                    continue
                it = tradotto(pulito, lingua)
                if it:
                    gl = applica_glossario(it, pulito, regole)
                    d["traduzione_italiana"] = {"testo": gl, "etichetta": ETICHETTA,
                                                "autore": MOTORE if gl == it else MOTORE_GLOSSARIO, "data": oggi()}
                    conta["definizioni"] += 1
                    cambiata = True
        for scheda, fonte, pulito, d, lg in _defs_da_segnare:
            segna(scheda, "definizione", fonte, pulito, d.get("traduzione_italiana"), lg)
        _defs_da_segnare.clear()
        if cambiata:
            conta["schede_toccate"] += 1
            scrivi_json(percorso, s)
    # Proposte della rete neurale (vista "Considerazioni della RETE NEURALE"): anche lì termine e testo
    # stranieri si mostrano in italiano, con l'originale a un clic (Maurizio 18/12/2026).
    if proposte_file is None and Path(memoria_file) == MEMORIA:
        proposte_file = PROPOSTE
    if proposte_file is not None and not solo_termini and Path(proposte_file).exists():
        pr = leggi_json(proposte_file, {})
        toccate = 0
        for p in pr.get("proposte", []):
            lingua = p.get("lingua") or fonti.get(p.get("fonte_id"), {}).get("lingua_originale")
            if lingua not in LINGUE:
                continue
            for campo, uscita in (("termine", "termine_tradotto"), ("testo", "traduzione_italiana")):
                orig = p.get(campo) or ""
                if not orig or (p.get(uscita) or {}).get("testo"):
                    continue
                pulito = _pulisci_per_traduzione(orig) if campo == "testo" else orig
                rv = rivista(pulito, lingua)
                if rv:
                    p[uscita] = {"testo": rv, "etichetta": ETICHETTA_RIVISTA, "autore": AUTORE_RIVISTA, "data": oggi()}
                else:
                    it = tradotto(pulito, lingua)
                    if not it:
                        continue
                    gl = applica_glossario(it, pulito, regole)
                    p[uscita] = {"testo": gl, "etichetta": ETICHETTA, "autore": MOTORE if gl == it else MOTORE_GLOSSARIO, "data": oggi()}
                p["lingua"] = lingua
                toccate += 1
        if toccate:
            scrivi_json(proposte_file, pr)
        conta["proposte"] = toccate
    scrivi_json(memoria_file, memoria)
    if dubbi_file is None:   # nelle prove (memoria in una cartella temporanea) non si tocca il file vero
        dubbi_file = DUBBI if Path(memoria_file) == MEMORIA else Path(memoria_file).with_name("dubbi_traduzione.json")
    scrivi_json(dubbi_file, {"nota": "Casi in cui la parola della fonte (calibration, adjustment, gauging, verification…) ha un senso diverso o dubbio rispetto al VIM: segnalati, non corretti. VIM 2.39 nota 2: https://jcgm.bipm.org/vim/en/2.39.html ; VIM 3.11 nota 2: https://jcgm.bipm.org/vim/en/3.11.html",
                        "quanti": len(dubbi), "casi": dubbi,
                        "nota_termini": "Regola di Maurizio (17/12/2026): ogni parola tecnica tradotta deve derivare da un termine definito nel vocabolario. Qui i casi in cui la fonte usa un termine che ha una scheda italiana, ma la traduzione non usa quel termine italiano (a volte perché la fonte lo usa in un altro senso, es. 'quantity' = quantità di prodotto).",
                        "termini_non_usati_quanti": len(non_usati), "termini_non_usati": non_usati})
    conta["dubbi"] = len(dubbi)
    conta["termini_non_usati"] = len(non_usati)
    return conta


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--solo-termini", action="store_true")
    p.add_argument("--massimo", type=int, default=None, help="quante traduzioni nuove al massimo in questo giro")
    a = p.parse_args()
    tr = Traduttore()
    if not LINGUE_RAPPORTO.exists():   # traduttore non installabile: il rapporto c'è lo stesso (il giro lo salva)
        scrivi_json(LINGUE_RAPPORTO, {"nota": "Traduttore automatico non disponibile in questo giro.", "data": oggi(),
                                      "con_modello": [], "senza_modello": list(LINGUE)})
    conta = traduci_tutto(tr, a.solo_termini, a.massimo)
    if getattr(tr, "fallite", 0):
        print(f"ATTENZIONE: {tr.fallite} traduzioni del programma non riuscite: quei testi restano senza italiano")
    print(f"Dubbi segnalati: {conta.get('dubbi', 0)}; termini del vocabolario non usati nella traduzione: {conta.get('termini_non_usati', 0)}")
    print(f"Traduzioni: termini {conta['termini']}, definizioni {conta['definizioni']} "
          f"(nuove {conta['nuove']}, dalla memoria {conta['dalla_memoria']}, riviste a mano {conta['riviste']}); schede toccate {conta['schede_toccate']}")
    print(f"Proposte della rete tradotte: {conta.get('proposte', 0)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
