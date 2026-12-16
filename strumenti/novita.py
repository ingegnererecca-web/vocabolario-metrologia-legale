"""Che cosa è cambiato a questo giro: confronta il vocabolario appena costruito (sito/vocabolario.json)
con quello del giro precedente (copia del ramo aggiornamento-automatico, passata con --precedente)
e aggiunge una voce in testa a dati/novita.json (si tengono le ultime 30).

Uso: python strumenti/novita.py --precedente /tmp/vocabolario_precedente.json
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from comune import DATI, SITO, adesso, leggi_json, scrivi_json  # noqa: E402

NOVITA = DATI / "novita.json"
MASSIMO_VOCI = 30
MASSIMO_ESEMPI = 40


def _nome(s: dict) -> str:
    return s.get("termine") or (s.get("termine_tradotto") or {}).get("testo") or next(iter((s.get("termini_altre_lingue") or {}).values()), s.get("id"))


def _chiavi_definizioni(v: dict) -> set:
    return {(s["id"], d.get("fonte_id"), d.get("riferimento")) for s in v.get("schede", []) for d in s.get("definizioni", [])}


def confronta(nuovo: dict, precedente: dict | None) -> dict:
    precedente = precedente or {"schede": [], "fonti": {}}
    nuove_s = {s["id"]: s for s in nuovo.get("schede", [])}
    vecchie_s = {s["id"]: s for s in precedente.get("schede", [])}
    def_nuove = _chiavi_definizioni(nuovo) - _chiavi_definizioni(precedente)
    def_tolte = _chiavi_definizioni(precedente) - _chiavi_definizioni(nuovo)
    fonti_prima = {d.get("fonte_id") for s in precedente.get("schede", []) for d in s.get("definizioni", [])}
    fonti_ora = {d.get("fonte_id") for s in nuovo.get("schede", []) for d in s.get("definizioni", [])}
    spiegate_prima = {i for i, s in vecchie_s.items() if (s.get("significato_semplice") or {}).get("testo")}
    spiegate_ora = {i for i, s in nuove_s.items() if (s.get("significato_semplice") or {}).get("testo")}
    schede_nuove = sorted(set(nuove_s) - set(vecchie_s))
    schede_tolte = sorted(set(vecchie_s) - set(nuove_s))
    return {
        "quando": nuovo.get("generato_il") or adesso(),
        "totali": {"schede": len(nuove_s), "definizioni": len(_chiavi_definizioni(nuovo)), "fonti_con_definizioni": len(fonti_ora),
                   "documenti_archiviati": len(nuovo.get("archivio", {}))},
        "schede_nuove": len(schede_nuove), "schede_tolte": len(schede_tolte),
        "definizioni_nuove": len(def_nuove), "definizioni_tolte": len(def_tolte),
        "fonti_nuove": sorted(fonti_ora - fonti_prima), "fonti_sparite": sorted(fonti_prima - fonti_ora),
        "spiegazioni_nuove": len(spiegate_ora - spiegate_prima),
        "esempi_schede_nuove": [{"id": i, "nome": _nome(nuove_s[i])} for i in schede_nuove[:MASSIMO_ESEMPI]],
        "esempi_schede_tolte": [{"id": i, "nome": _nome(vecchie_s[i])} for i in schede_tolte[:MASSIMO_ESEMPI]],
        "esempi_spiegazioni_nuove": [{"id": i, "nome": _nome(nuove_s[i])} for i in sorted(spiegate_ora - spiegate_prima)[:MASSIMO_ESEMPI]],
    }


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--precedente", default="/tmp/vocabolario_precedente.json")
    p.add_argument("--nuovo", default=str(SITO / "vocabolario.json"))
    a = p.parse_args()
    nuovo = leggi_json(Path(a.nuovo))
    if not nuovo:
        print("vocabolario nuovo non trovato: niente novità")
        return 0
    precedente = leggi_json(Path(a.precedente)) if Path(a.precedente).exists() else None
    voce = confronta(nuovo, precedente)
    voce["primo_confronto"] = precedente is None
    storico = leggi_json(NOVITA, {"giri": []})
    storico["giri"] = [voce] + storico.get("giri", [])[:MASSIMO_VOCI - 1]
    scrivi_json(NOVITA, storico)
    # la pagina legge le novità dentro vocabolario.json/.js: si riscrivono con il campo aggiunto
    nuovo["novita"] = storico["giri"]
    scrivi_json(SITO / "vocabolario.json", nuovo)
    import json
    (SITO / "vocabolario.js").write_text("window.VOCABOLARIO = " + json.dumps(nuovo, ensure_ascii=False) + ";\n", encoding="utf-8")
    print(f"Novità: +{voce['schede_nuove']} schede, -{voce['schede_tolte']}, +{voce['definizioni_nuove']} definizioni, fonti nuove {len(voce['fonti_nuove'])}, spiegazioni nuove {voce['spiegazioni_nuove']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
