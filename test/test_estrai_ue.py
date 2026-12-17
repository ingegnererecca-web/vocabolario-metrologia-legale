import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "strumenti"))
from estrai import atto_ue_definizioni


def test_direttiva_vecchia_con_intende_per_senza_titolo_definizioni():
    t = ("Articolo 1\n\nLa presente direttiva si applica.\n\nArticolo 2\n\n\nAi fini della presente direttiva, s’intende per:\n\n\n\n1)\n\n\n«strumento per pesare» uno strumento di misura che serve per determinare la massa;\n\n\n\n2)\n\n\n«strumento» uno strumento per pesare che necessita l'intervento di un operatore;\n\n\nArticolo 3\n\nAltro.\n")
    voci = atto_ue_definizioni(t, {})
    assert [v["termine"] for v in voci] == ["strumento per pesare", "strumento"]
    assert voci[0]["riferimento"] == "Articolo 2, punto 1"


def test_direttiva_2004_22_con_virgolette_dritte_e_virgola():
    t = 'Articolo 4\nDefinizioni\nAi fini della presente direttiva s\'intende per:\na) "strumento di misura", ogni dispositivo o sistema con funzioni di misura;\nb) "sottounità", un dispositivo hardware;\nArticolo 5\nAltro\n'
    voci = atto_ue_definizioni(t, {})
    assert [v["termine"] for v in voci] == ["strumento di misura", "sottounità"]
