import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "strumenti"))
from scarica_fonti import ripara_legature


def test_legature_ricucite():
    assert ripara_legature("Defi nizioni. Ai fi ni del decreto, l'infl uenza e la Gazzetta Uffi ciale, verifi care, specifi che") == \
        "Definizioni. Ai fini del decreto, l'influenza e la Gazzetta Ufficiale, verificare, specifiche"


def test_parole_vere_in_fi_restano():
    assert ripara_legature("i paragrafi seguenti e i baffi neri; fi gura") == "i paragrafi seguenti e i baffi neri; figura"


def test_ricuci_sillabe_di_fine_riga():
    from scarica_fonti import ricuci_sillabe
    assert ricuci_sillabe("i controlli per mo-\ntivi di interesse pubblico, sicurezza pub-\nblica, impo-\nsizione di tasse") == "i controlli per motivi di interesse pubblico, sicurezza pubblica, imposizione di tasse"
    assert ricuci_sillabe("a non-\nautomatic weighing instrument, self-\nindicating") == "a non-automatic weighing instrument, self-indicating"
    assert ricuci_sillabe("des Mess-\nund Eichrechts") == "des Mess- und Eichrechts"
    assert ricuci_sillabe("Max-\nMin") == "Max-\nMin"  # maiuscola dopo il trattino: non si tocca
