import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "strumenti"))
from scarica_fonti import ripara_legature


def test_legature_ricucite():
    assert ripara_legature("Defi nizioni. Ai fi ni del decreto, l'infl uenza e la Gazzetta Uffi ciale, verifi care, specifi che") == \
        "Definizioni. Ai fini del decreto, l'influenza e la Gazzetta Ufficiale, verificare, specifiche"


def test_parole_vere_in_fi_restano():
    assert ripara_legature("i paragrafi seguenti e i baffi neri; fi gura") == "i paragrafi seguenti e i baffi neri; figura"
