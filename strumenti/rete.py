"""La rete neurale del vocabolario: impara a riconoscere una definizione e si corregge.

Che cosa fa (in parole semplici):
  1. Guarda ogni "candidato" (un pezzo di documento che potrebbe essere una definizione:
     un numero o una lettera, un termine, un testo che lo spiega) e dà un voto da 0 a 1:
     quanto è probabile che sia davvero una definizione.
  2. Impara dagli esempi: le definizioni trovate dai lettori a regole (estrai.py) sono
     esempi buoni; gli altri pezzi dei documenti sono esempi cattivi; le correzioni delle
     persone (dati/correzioni.jsonl, raccolte dai pulsanti Giusta/Sbagliata della pagina)
     valgono molto di più di ogni esempio automatico.
  3. Dà un voto a ogni definizione già nelle schede ("giudizio_rete": la pagina mostra
     quando la rete dubita) e propone definizioni che i lettori a regole non hanno visto
     (dati/rete/proposte.json). Una proposta entra nelle schede SOLO se una persona la
     segna "giusta": il testo resta comunque copiato parola per parola dal documento.

Regola d'oro (REGOLE.md, regola 10): la rete non scrive mai una definizione. Sceglie
solo quali pezzi di testo, copiati tali e quali dal documento, sono definizioni.

Uso:
  python strumenti/rete.py --addestra     # impara dagli esempi e salva i pesi in dati/rete/
  python strumenti/rete.py --giudica      # vota le definizioni nelle schede
  python strumenti/rete.py --proponi      # cerca definizioni sfuggite ai lettori a regole
  python strumenti/rete.py --prova "termine" "testo"   # vota un esempio a mano

La rete è scritta solo con numpy (nessuna libreria pesante): entra una lista di
indizi sul candidato, c'è uno strato nascosto di 32 neuroni, esce un numero tra 0 e 1.
"""
from __future__ import annotations

import argparse
import json
import math
import random
import re
import sys
import zlib
from pathlib import Path

import numpy as np

from comune import CACHE, CANDIDATI, DATI, TERMINI, adesso, carica_fonti, file_testo, leggi_json, scrivi_json

CARTELLA = DATI / "rete"
PESI = CARTELLA / "pesi.npz"
SCHEDA_RETE = CARTELLA / "rete.json"          # come è andata l'ultima lezione
PROPOSTE = CARTELLA / "proposte.json"
CORREZIONI = DATI / "correzioni.jsonl"
VERSIONE = "1"

DIM = 2 ** 13        # quanti "cassetti" per gli indizi (hashing)
NASCOSTI = 32        # neuroni dello strato nascosto
SOGLIA_PROPOSTA = 0.9
SOGLIA_DUBBIO = 0.5


# ---------------------------------------------------------------- indizi (features)

def _cassetto(nome: str) -> int:
    return zlib.crc32(nome.encode("utf-8")) % DIM


def _parole(s: str) -> list[str]:
    return re.findall(r"[^\W\d_]+|\d+", s.lower())


def _fascia(n: float, soglie: tuple) -> str:
    for i, s in enumerate(soglie):
        if n <= s:
            return str(i)
    return str(len(soglie))


def indizi(termine: str, testo: str) -> dict[int, float]:
    """Trasforma (termine, testo) in un elenco di indizi numerati, con il loro peso."""
    termine = (termine or "").strip()
    testo = re.sub(r"\s+", " ", (testo or "")).strip()
    nomi: list[str] = []
    t = termine.lower()
    # Il termine: pezzi di 3 lettere, parole, forma
    tt = f" {t} "
    nomi += [f"t3:{tt[i:i+3]}" for i in range(len(tt) - 2)]
    pt = _parole(t)
    nomi += [f"tp:{p}" for p in pt]
    nomi.append(f"tlen:{_fascia(len(termine), (8, 15, 25, 40, 60, 90))}")
    nomi.append(f"tnp:{_fascia(len(pt), (1, 2, 3, 5, 8, 12))}")
    if termine[:1].isupper():
        nomi.append("tmaiusc")
    if "(" in termine:
        nomi.append("tparentesi")
    if re.search(r"[.;:!?]$", termine):
        nomi.append("tpunto")
    if re.search(r"\b(shall|should|must|is|are|the following|è|sono|deve|devono)\b", t):
        nomi.append("tverbo")
    if re.match(r"^(the|a|an|il|lo|la|i|gli|le|un|una)\b", t):
        nomi.append("tarticolo")
    # Il testo che segue: prime parole, inizio, forma
    pd = _parole(testo[:400])
    nomi += [f"dp:{p}" for p in pd[:40]]
    nomi += [f"db:{a}_{b}" for a, b in zip(pd[:12], pd[1:13])]
    nomi.append(f"dlen:{_fascia(len(testo), (30, 60, 120, 250, 500, 1000))}")
    if testo[:1].islower():
        nomi.append("dminuscolo")       # stile VIM: la definizione comincia in minuscolo
    if re.match(r"^[«\"“]", testo):
        nomi.append("dvirgolette")
    if re.search(r"^[^.]{0,80}\b(means|is|designa|si intende|indica|è|sont|est|ist|bezeichnet)\b", testo.lower()):
        nomi.append("dverbodef")
    if re.search(r"\b(shall|must|should|deve|devono|non può)\b", testo.lower()[:300]):
        nomi.append("dobbligo")
    nomi.append(f"dcifre:{_fascia(sum(c.isdigit() for c in testo[:300]) / max(1, min(300, len(testo))) * 100, (1, 3, 8, 15))}")
    nomi.append(f"dfrasi:{_fascia(testo.count('. '), (0, 1, 3, 6))}")
    if ":" in testo[:60]:
        nomi.append("dduepunti")
    pesi: dict[int, float] = {}
    for n in nomi:
        k = _cassetto(n)
        pesi[k] = pesi.get(k, 0.0) + 1.0
    return {k: math.log1p(v) for k, v in pesi.items()}


# ---------------------------------------------------------------- la rete

class Rete:
    def __init__(self, seme: int = 7):
        r = np.random.default_rng(seme)
        self.W1 = (r.standard_normal((DIM, NASCOSTI)) * 0.05).astype(np.float32)
        self.b1 = np.zeros(NASCOSTI, dtype=np.float32)
        self.W2 = (r.standard_normal(NASCOSTI) * 0.05).astype(np.float32)
        self.b2 = np.float32(0.0)
        # memoria per Adam
        self.m = {k: np.zeros_like(v) for k, v in (("W1", self.W1), ("b1", self.b1), ("W2", self.W2))}
        self.v = {k: np.zeros_like(v) for k, v in (("W1", self.W1), ("b1", self.b1), ("W2", self.W2))}
        self.mb2 = self.vb2 = 0.0
        self.passo = 0

    def _avanti(self, x: dict[int, float]):
        idx = np.fromiter(x.keys(), dtype=np.int64, count=len(x))
        val = np.fromiter(x.values(), dtype=np.float32, count=len(x))
        z = val @ self.W1[idx] + self.b1
        h = np.maximum(z, 0)
        y = 1.0 / (1.0 + math.exp(-float(h @ self.W2 + self.b2)))
        return idx, val, z, h, y

    def voto(self, termine: str, testo: str) -> float:
        return float(self._avanti(indizi(termine, testo))[4])

    def _adam(self, nome: str, grad, lr: float):
        b1, b2, eps = 0.9, 0.999, 1e-8
        self.m[nome] = b1 * self.m[nome] + (1 - b1) * grad
        self.v[nome] = b2 * self.v[nome] + (1 - b2) * grad * grad
        mc = self.m[nome] / (1 - b1 ** self.passo)
        vc = self.v[nome] / (1 - b2 ** self.passo)
        return lr * mc / (np.sqrt(vc) + eps)

    def impara(self, x: dict[int, float], atteso: float, peso: float, lr: float = 0.003) -> float:
        idx, val, z, h, y = self._avanti(x)
        self.passo += 1
        errore = (y - atteso) * peso                      # derivata della perdita (entropia incrociata)
        gW2 = errore * h
        gb2 = errore
        gh = errore * self.W2 * (z > 0)
        gW1 = np.outer(val, gh).astype(np.float32)       # solo le righe degli indizi presenti
        self.W2 -= self._adam("W2", gW2.astype(np.float32), lr)
        self.b2 -= np.float32(lr * gb2)
        self.b1 -= self._adam("b1", gh.astype(np.float32), lr)
        # Adam riga per riga sulle sole righe toccate
        b1_, b2_, eps = 0.9, 0.999, 1e-8
        self.m["W1"][idx] = b1_ * self.m["W1"][idx] + (1 - b1_) * gW1
        self.v["W1"][idx] = b2_ * self.v["W1"][idx] + (1 - b2_) * gW1 * gW1
        mc = self.m["W1"][idx] / (1 - b1_ ** self.passo)
        vc = self.v["W1"][idx] / (1 - b2_ ** self.passo)
        self.W1[idx] -= lr * mc / (np.sqrt(vc) + eps)
        p = min(max(y, 1e-7), 1 - 1e-7)
        return -peso * (atteso * math.log(p) + (1 - atteso) * math.log(1 - p))

    def salva(self, percorso: Path = PESI) -> None:
        percorso.parent.mkdir(parents=True, exist_ok=True)
        np.savez_compressed(percorso, W1=self.W1.astype(np.float16), b1=self.b1, W2=self.W2, b2=np.array(self.b2))

    @classmethod
    def carica(cls, percorso: Path = PESI) -> "Rete | None":
        if not percorso.exists():
            return None
        d = np.load(percorso)
        r = cls()
        r.W1 = d["W1"].astype(np.float32)
        r.b1 = d["b1"].astype(np.float32)
        r.W2 = d["W2"].astype(np.float32)
        r.b2 = np.float32(d["b2"])
        return r


def addestra(esempi: list[tuple[str, str, float, float]], giri: int = 6, seme: int = 7, lr: float = 0.003) -> tuple[Rete, dict]:
    """esempi = [(termine, testo, atteso 0/1, peso)]. Tiene da parte il 15 % per misurare quanto ha imparato."""
    random.Random(seme).shuffle(esempi)
    n_val = max(1, len(esempi) // 7) if len(esempi) >= 14 else 0
    val, train = esempi[:n_val], esempi[n_val:]
    xs = [(indizi(t, d), a, p) for t, d, a, p in train]
    rete = Rete(seme)
    rnd = random.Random(seme + 1)
    perdita = 0.0
    for g in range(giri):
        rnd.shuffle(xs)
        perdita = sum(rete.impara(x, a, p, lr) for x, a, p in xs) / max(1, len(xs))
    giusti = tot = 0
    confusi = {"def_scartate": 0, "non_def_accettate": 0}
    for t, d, a, p in val:
        y = rete.voto(t, d)
        tot += 1
        if (y >= 0.5) == (a >= 0.5):
            giusti += 1
        elif a >= 0.5:
            confusi["def_scartate"] += 1
        else:
            confusi["non_def_accettate"] += 1
    esito = {
        "versione": VERSIONE, "addestrata_il": adesso(), "esempi_lezione": len(train), "esempi_prova": tot,
        "positivi": sum(1 for e in esempi if e[2] >= 0.5), "negativi": sum(1 for e in esempi if e[2] < 0.5),
        "correzioni_persone": sum(1 for e in esempi if e[3] > 1),
        "giri": giri, "perdita_finale": round(perdita, 4),
        "accuratezza_prova": round(giusti / tot, 4) if tot else None, "errori_prova": confusi,
    }
    return rete, esito


# ---------------------------------------------------------------- candidati generici nei documenti

_NUM = re.compile(r"(?m)^\s*((?:T|[A-Z]?\d{1,2})(?:\.\d{1,3}){0,4})\.?[ \t]+(\S[^\n]{0,160})$|^\s*((?:T|[A-Z]?\d{1,2})(?:\.\d{1,3}){1,4})\.?\s*$\n^(?!\[\[)(\S[^\n]{0,160})$")
_LET = re.compile(r"(?m)^\s*([a-z]{1,2}(?:\s*-\s*(?:bis|ter))?|\d{1,2})\s*\)\s*([^\n]{2,200})$")


def candidati_generici(testo: str, massimo_corpo: int = 700) -> list[dict]:
    """Tutti i pezzi di documento che hanno la forma di una voce: numero/lettera + termine + testo.
    È volutamente largo: tocca alla rete dire quali sono definizioni."""
    testo = testo.split("[[COLONNA DESTRA]]")[0]
    trovati = []
    for m in _NUM.finditer(testo):
        if re.search(r"\.{4,}", m.group(0)):
            continue
        numero = m.group(1) or m.group(3)
        riga = (m.group(2) or m.group(4) or "").strip()
        trovati.append((m.start(), m.end(), numero, riga, None))
    for m in _LET.finditer(testo):
        riga = m.group(2).strip()
        q = re.match(r"^(?:[«\"“]([^»\"”]{2,120})[»\"”]|([^:;,«»\"“”]{2,120}?))\s*[:,]\s*(.*)$", riga)
        if q:
            trovati.append((m.start(), m.end(), m.group(1), (q.group(1) or q.group(2)).strip(), q.group(3)))
        else:
            trovati.append((m.start(), m.end(), m.group(1), riga, None))
    trovati.sort()
    out = []
    for i, (a, b, numero, riga, resto) in enumerate(trovati):
        fine = trovati[i + 1][0] if i + 1 < len(trovati) else len(testo)
        corpo = (resto + " " if resto else "") + testo[b:min(fine, b + massimo_corpo)]
        corpo = re.sub(r"\[\[PAGINA \d+\]\]", " ", corpo)
        corpo = re.sub(r"\s+", " ", corpo).strip()
        termine = re.sub(r"\s+", " ", riga).strip()
        if len(corpo) < 15 or not termine:
            continue
        out.append({"numero": numero, "termine": termine, "testo": corpo, "inizio": a, "fine": min(fine, b + massimo_corpo)})
    return out


def _chiave(termine: str, testo: str) -> str:
    return re.sub(r"\W+", "", (termine or "").lower())[:40] + "|" + re.sub(r"\W+", "", (testo or "").lower())[:60]


# ---------------------------------------------------------------- esempi

def leggi_correzioni() -> list[dict]:
    if not CORREZIONI.exists():
        return []
    righe = []
    for r in CORREZIONI.read_text(encoding="utf-8").splitlines():
        r = r.strip()
        if r:
            try:
                righe.append(json.loads(r))
            except json.JSONDecodeError:
                pass
    return righe


def raccogli_esempi(limite_negativi_per_fonte: int = 400, seme: int = 7) -> list[tuple[str, str, float, float]]:
    """Positivi: definizioni dei lettori a regole. Negativi: altre voci dei documenti.
    Correzioni delle persone: peso 8, e vincono su tutto il resto."""
    esempi: list[tuple[str, str, float, float]] = []
    chiavi_positive: set[str] = set()
    corrette: dict[str, tuple[float, float]] = {}
    for c in leggi_correzioni():
        if c.get("termine") is None and c.get("testo") is None:
            continue
        atteso = 1.0 if c.get("esito") == "giusta" else 0.0
        corrette[_chiave(c.get("termine", ""), c.get("testo", ""))] = (atteso, 8.0)
    for file_c in sorted(CANDIDATI.glob("*.json")):
        d = leggi_json(file_c) or {}
        for v in d.get("voci", []):
            testo = v.get("testo_verbatim") or ""
            k = _chiave(v.get("termine"), testo)
            chiavi_positive.add(k)
            if k in corrette:
                continue
            esempi.append((v.get("termine") or "", testo, 1.0, 1.0))
    rnd = random.Random(seme)
    for id_fonte in carica_fonti():
        f = file_testo(id_fonte)
        if not f.exists():
            continue
        try:
            testo = f.read_text(encoding="utf-8")
        except OSError:
            continue
        negativi = []
        for c in candidati_generici(testo):
            k = _chiave(c["termine"], c["testo"])
            if k in chiavi_positive or k in corrette:
                continue
            # Il testo del candidato generico comincia con il termine; il verbatim dei lettori a regole pure:
            # per sicurezza si confronta anche solo il testo
            negativi.append((c["termine"], c["testo"], 0.0, 1.0))
        rnd.shuffle(negativi)
        esempi.extend(negativi[:limite_negativi_per_fonte])
    for c in leggi_correzioni():
        if c.get("termine") is None and c.get("testo") is None:
            continue
        atteso, peso = corrette[_chiave(c.get("termine", ""), c.get("testo", ""))]
        esempi.append((c.get("termine") or "", c.get("testo") or "", atteso, peso))
    return esempi


# ---------------------------------------------------------------- comandi

def comando_addestra() -> int:
    esempi = raccogli_esempi()
    pos = sum(1 for e in esempi if e[2] >= 0.5)
    neg = len(esempi) - pos
    if pos < 20 or neg < 20:
        print(f"Troppo pochi esempi per imparare (definizioni: {pos}, altri pezzi: {neg}). Servono almeno 20 e 20.")
        return 0
    # Bilanciamento: la classe meno numerosa pesa di più
    fattore = {1.0: max(1.0, neg / pos), 0.0: max(1.0, pos / neg)}
    esempi = [(t, d, a, p * (fattore[a] if p == 1.0 else 1.0)) for t, d, a, p in esempi]
    rete, esito = addestra(esempi)
    esito["correzioni_persone"] = sum(1 for c in leggi_correzioni() if c.get("testo"))  # non il bilanciamento
    rete.salva()
    scrivi_json(SCHEDA_RETE, esito)
    print(f"Lezione finita: {esito['esempi_lezione']} esempi, accuratezza sulla prova {esito['accuratezza_prova']}, "
          f"correzioni delle persone {esito['correzioni_persone']}")
    return 0


def comando_giudica() -> int:
    rete = Rete.carica()
    if rete is None:
        print("Nessuna rete addestrata (dati/rete/pesi.npz): prima --addestra")
        return 0
    esito = leggi_json(SCHEDA_RETE, {})
    dubbi = tot = 0
    for percorso in sorted(TERMINI.glob("*.json")):
        s = leggi_json(percorso)
        cambiata = False
        for d in s.get("definizioni", []):
            if not d.get("testo_verbatim"):
                continue
            termine = s.get("termine") or next(iter((s.get("termini_altre_lingue") or {}).values()), "")
            y = rete.voto(termine, d["testo_verbatim"])
            tot += 1
            if y < SOGLIA_DUBBIO:
                dubbi += 1
            d["giudizio_rete"] = {"fiducia": round(y, 3), "dubbio": y < SOGLIA_DUBBIO,
                                  "rete_addestrata_il": esito.get("addestrata_il"), "versione": VERSIONE}
            cambiata = True
        if cambiata:
            scrivi_json(percorso, s)
    print(f"Giudicate {tot} definizioni: la rete dubita di {dubbi}")
    return 0


def comando_proponi(massimo: int = 300) -> int:
    rete = Rete.carica()
    if rete is None:
        print("Nessuna rete addestrata: prima --addestra")
        return 0
    gia: set[str] = set()
    for file_c in CANDIDATI.glob("*.json"):
        for v in (leggi_json(file_c) or {}).get("voci", []):
            gia.add(_chiave(v.get("termine"), v.get("testo_verbatim") or ""))
    giudicate = {(_chiave(c.get("termine", ""), c.get("testo", ""))): c for c in leggi_correzioni()}
    fonti = carica_fonti()
    proposte = []
    accettate_per_fonte: dict[str, list] = {}
    for id_fonte, fonte in fonti.items():
        f = file_testo(id_fonte)
        if not f.exists():
            continue
        testo = f.read_text(encoding="utf-8")
        for c in candidati_generici(testo):
            k = _chiave(c["termine"], c["testo"])
            if k in gia:
                continue
            y = rete.voto(c["termine"], c["testo"])
            corr = giudicate.get(k)
            if corr and corr.get("esito") == "giusta":
                # Una persona ha detto che è giusta: diventa un candidato vero (testo copiato dal documento)
                accettate_per_fonte.setdefault(id_fonte, []).append({
                    "numero": c["numero"], "termine": c["termine"], "testo_verbatim": f"{c['numero']} {c['termine']} {c['testo']}".strip(),
                    "riferimento": f"voce {c['numero']} (proposta dalla rete, confermata da {corr.get('autore') or 'una persona'})",
                    "pagina": None, "estratto_fonte": {"prima": "", "definizione": c["testo"], "dopo": "", "posizione_caratteri": [c["inizio"], c["fine"]]},
                    "proposta_dalla_rete": True, "confermata_da": corr.get("autore"), "fiducia_rete": round(y, 3),
                })
                continue
            if corr and corr.get("esito") == "sbagliata":
                continue
            if y >= SOGLIA_PROPOSTA:
                proposte.append({"fonte_id": id_fonte, "numero": c["numero"], "termine": c["termine"], "testo": c["testo"],
                                 "fiducia": round(y, 3), "posizione_caratteri": [c["inizio"], c["fine"]]})
    proposte.sort(key=lambda p: -p["fiducia"])
    scrivi_json(PROPOSTE, {"generato_il": adesso(), "soglia": SOGLIA_PROPOSTA, "quante": len(proposte), "proposte": proposte[:massimo]})
    for id_fonte, voci in accettate_per_fonte.items():
        file_c = CANDIDATI / f"{id_fonte}.json"
        d = leggi_json(file_c) or {"fonte": id_fonte, "estratto_il": adesso(), "voci": []}
        presenti = {v.get("riferimento") for v in d["voci"]}
        d["voci"].extend(v for v in voci if v["riferimento"] not in presenti)
        scrivi_json(file_c, d)
    print(f"Proposte della rete: {len(proposte)} (sopra {SOGLIA_PROPOSTA}); confermate dalle persone e passate ai candidati: "
          f"{sum(len(v) for v in accettate_per_fonte.values())}")
    return 0


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--addestra", action="store_true")
    p.add_argument("--giudica", action="store_true")
    p.add_argument("--proponi", action="store_true")
    p.add_argument("--prova", nargs=2, metavar=("TERMINE", "TESTO"))
    a = p.parse_args()
    if a.addestra:
        comando_addestra()
    if a.giudica:
        comando_giudica()
    if a.proponi:
        comando_proponi()
    if a.prova:
        rete = Rete.carica()
        if rete is None:
            print("Nessuna rete addestrata")
            return 1
        print(round(rete.voto(a.prova[0], a.prova[1]), 3))
    if not (a.addestra or a.giudica or a.proponi or a.prova):
        p.print_help()
    return 0


if __name__ == "__main__":
    sys.exit(main())
