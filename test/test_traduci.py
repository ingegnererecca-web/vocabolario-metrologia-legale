import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "strumenti"))
import traduci  # noqa: E402


class Finto:
    def traduci(self, testo, lingua):
        return "IT:" + testo


def test_traduce_termini_e_definizioni_e_ricorda(tmp_path, monkeypatch):
    monkeypatch.setattr(traduci, "TERMINI", tmp_path)
    monkeypatch.setattr(traduci, "carica_fonti", lambda: {"oiml-x": {"lingua_originale": "en"}})
    traduci.scrivi_json(tmp_path / "a.json", {"id": "a", "termine": None, "termini_altre_lingue": {"en": "weighing instrument"},
        "definizioni": [{"fonte_id": "oiml-x", "lingua": "en", "testo_verbatim": "2.1 weighing instrument instrument that measures mass",
                         "testo_ufficiale_italiano": False, "traduzione_italiana": {"testo": None}}]})
    traduci.scrivi_json(tmp_path / "b.json", {"id": "b", "termine": "misurando", "termini_altre_lingue": {"en": "measurand"},
        "definizioni": [{"fonte_id": "it-x", "lingua": "it", "testo_verbatim": "a) misurando: ...", "testo_ufficiale_italiano": True}]})
    mem = tmp_path / "mem.json"
    c = traduci.traduci_tutto(Finto(), memoria_file=mem)
    assert c["termini"] == 1 and c["definizioni"] == 1 and c["nuove"] == 2
    a = traduci.leggi_json(tmp_path / "a.json")
    assert a["termine"] is None
    assert a["termine_tradotto"]["testo"] == "IT:weighing instrument" and a["termine_tradotto"]["etichetta"] == traduci.ETICHETTA
    assert a["definizioni"][0]["traduzione_italiana"]["testo"] == "IT:weighing instrument instrument that measures mass"  # senza il numero di voce
    assert a["definizioni"][0]["testo_verbatim"].startswith("2.1 ")  # il verbatim non cambia
    b = traduci.leggi_json(tmp_path / "b.json")
    assert "termine_tradotto" not in b and "traduzione_italiana" not in b["definizioni"][0]
    # secondo giro: tutto dalla memoria, niente di nuovo
    traduci.scrivi_json(tmp_path / "a.json", traduci.leggi_json(tmp_path / "a.json") | {"termine_tradotto": None})
    c2 = traduci.traduci_tutto(Finto(), memoria_file=mem)
    assert c2["nuove"] == 0 and c2["dalla_memoria"] == 1 and c2["termini"] == 1
