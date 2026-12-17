"""Traduzione automatica di servizio dei termini e delle definizioni straniere.

Regola (REGOLE.md, regola 6 e 25): la definizione ufficiale resta il testo originale copiato parola per
parola; la traduzione è un aiuto alla lettura, etichettata "traduzione automatica di servizio, non
ufficiale", mai spacciata per testo ufficiale. Il traduttore è Argos Translate (programma libero, gira
dentro GitHub senza mandare testi a servizi esterni).

Che cosa fa:
  - per ogni definizione straniera con testo verbatim: riempie traduzione_italiana.testo;
  - per ogni scheda senza termine italiano ufficiale: scrive termine_tradotto {testo, etichetta, autore, data}
    (il campo 'termine' resta vuoto: lì va solo un termine italiano ufficiale o approvato da una persona);
  - ricorda ogni traduzione in dati/traduzioni.json (impronta del testo -> traduzione) per non rifarla;
    una persona può correggere una traduzione in quel file (campo "corretta_da") e il programma la rispetta.

Uso:  python strumenti/traduci.py [--solo-termini] [--massimo N]
"""
from __future__ import annotations

import argparse
import hashlib
import re
import sys

from comune import DATI, TERMINI, adesso, carica_fonti, leggi_json, oggi, scrivi_json

MEMORIA = DATI / "traduzioni.json"
ETICHETTA = "traduzione automatica di servizio, non ufficiale"
MOTORE = "Argos Translate (programma, senza revisione umana)"
LINGUE = ("en", "fr", "de", "es", "pt")   # lingue di partenza per cui si prova a installare il modello → it


def _impronta(lingua: str, testo: str) -> str:
    return hashlib.sha1(f"{lingua}\n{testo}".encode("utf-8")).hexdigest()


class Traduttore:
    """Involucro di Argos: installa i modelli che mancano, traduce, e non blocca il giro se qualcosa manca."""

    def __init__(self):
        self.pronto: dict[str, bool] = {}
        try:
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

    def traduci(self, testo: str, lingua: str) -> str | None:
        if not self._tr or not self.pronto.get(lingua):
            return None
        try:
            return self._tr.translate(testo, lingua, "it").strip() or None
        except Exception as e:
            print(f"Traduzione fallita ({lingua}): {e}")
            return None


def _pulisci_per_traduzione(testo: str) -> str:
    """Toglie il numero di voce iniziale ("2.05 ", "T.1.1 ") e gli a capo; il verbatim nella scheda non cambia."""
    testo = re.sub(r"^\s*(?:T|[A-Z]?\d{1,2})(?:\.\d{1,3})*\.?\s+", "", testo)
    return re.sub(r"\s+", " ", testo).strip()


def traduci_tutto(traduttore, solo_termini: bool = False, massimo: int | None = None, memoria_file=MEMORIA) -> dict:
    memoria = leggi_json(memoria_file, {})
    fonti = carica_fonti()
    conta = {"termini": 0, "definizioni": 0, "dalla_memoria": 0, "nuove": 0, "schede_toccate": 0}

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
            if lingua and not (s.get("termine_tradotto") or {}).get("testo"):
                it = tradotto(altre[lingua], lingua)
                if it:
                    s["termine_tradotto"] = {"testo": it, "lingua_originale": lingua, "etichetta": ETICHETTA, "autore": MOTORE, "data": oggi()}
                    conta["termini"] += 1
                    cambiata = True
        if not solo_termini:
            for d in s.get("definizioni", []):
                if d.get("testo_ufficiale_italiano") or not d.get("testo_verbatim"):
                    continue
                lingua = d.get("lingua") or fonti.get(d.get("fonte_id"), {}).get("lingua_originale")
                tr = d.get("traduzione_italiana") or {}
                if tr.get("testo") or lingua not in LINGUE:
                    continue
                it = tradotto(_pulisci_per_traduzione(d["testo_verbatim"]), lingua)
                if it:
                    d["traduzione_italiana"] = {"testo": it, "etichetta": ETICHETTA, "autore": MOTORE, "data": oggi()}
                    conta["definizioni"] += 1
                    cambiata = True
        if cambiata:
            conta["schede_toccate"] += 1
            scrivi_json(percorso, s)
    scrivi_json(memoria_file, memoria)
    return conta


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--solo-termini", action="store_true")
    p.add_argument("--massimo", type=int, default=None, help="quante traduzioni nuove al massimo in questo giro")
    a = p.parse_args()
    conta = traduci_tutto(Traduttore(), a.solo_termini, a.massimo)
    print(f"Traduzioni: termini {conta['termini']}, definizioni {conta['definizioni']} "
          f"(nuove {conta['nuove']}, dalla memoria {conta['dalla_memoria']}); schede toccate {conta['schede_toccate']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
