import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "strumenti"))
from novita import confronta


def _s(i, fonte, sig=None):
    return {"id": i, "termine": i, "definizioni": [{"fonte_id": fonte, "riferimento": "art. 1"}], "significato_semplice": {"testo": sig} if sig else None}


def test_confronto_conta_schede_definizioni_fonti_e_spiegazioni():
    prima = {"schede": [_s("a", "f1"), _s("b", "f1")], "archivio": {}}
    dopo = {"schede": [_s("a", "f1", "spiegato"), _s("c", "f2")], "archivio": {"f1": {}}, "generato_il": "2026-12-16T23:00:00+00:00"}
    v = confronta(dopo, prima)
    assert v["schede_nuove"] == 1 and v["schede_tolte"] == 1
    assert v["esempi_schede_nuove"] == [{"id": "c", "nome": "c"}]
    assert v["fonti_nuove"] == ["f2"] and v["fonti_sparite"] == []
    assert v["definizioni_nuove"] == 1 and v["definizioni_tolte"] == 1
    assert v["spiegazioni_nuove"] == 1
    assert v["totali"]["documenti_archiviati"] == 1


def test_primo_confronto_senza_precedente():
    v = confronta({"schede": [_s("a", "f1")]}, None)
    assert v["schede_nuove"] == 1 and v["fonti_nuove"] == ["f1"]
