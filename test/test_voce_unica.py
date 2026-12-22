"""Documenti da cui si legge una voce sola (PTB-A 12.x, Measurement Canada, WELMEC 7.2 tradotta)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "strumenti"))
from estrai import voce_unica  # noqa: E402

FONTE = {"termine_unico": "Messdaten", "sezione": "Begriffsbestimmungen", "_pagina": 7}


def test_voce_unica_prende_tutto_il_ritaglio():
    v = voce_unica("Messdaten:\nDaten, die während des Messprozesses\nverwendet werden.\nAnmerkung: x.", FONTE)
    assert len(v) == 1
    assert v[0]["testo_verbatim"] == "Messdaten: Daten, die während des Messprozesses verwendet werden. Anmerkung: x."
    assert (v[0]["termine"], v[0]["pagina"]) == ("Messdaten", 7)


def test_voce_unica_non_legge_un_altro_termine():
    assert voce_unica("Messgerät: Gerät, das allein zum Messen verwendet wird.", FONTE) == []
