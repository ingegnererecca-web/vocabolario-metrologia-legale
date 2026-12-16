import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "strumenti"))
from estrai import glossario_alfabetico


def test_glossario_nist():
    testo = ("A\n"
             "accuracy class. – A class of measuring instruments that are subject to specified metrological requirements. [2.20, 2.21]\n"
             "approval seal. – A label or tag affixed to a weighing or measuring device, which indicates\n"
             "that the device has been examined by a weights and measures official. [1.10]\n"
             "B\n"
             "beam. – A lever used in a weighing device. [2.20]\n")
    voci = glossario_alfabetico(testo, {"sezione": "Appendix D"})
    assert [v["termine"] for v in voci] == ["accuracy class", "approval seal", "beam"]
    assert voci[1]["testo_verbatim"].endswith("official. [1.10]")
    assert "B" not in voci[1]["testo_verbatim"].split()[-1]
