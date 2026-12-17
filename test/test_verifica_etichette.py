import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "strumenti"))
from verifica import etichetta_di_traduzione_valida


def test_etichette_di_traduzione_accettate():
    assert etichetta_di_traduzione_valida("traduzione di servizio, non ufficiale")
    assert etichetta_di_traduzione_valida("traduzione automatica di servizio, non ufficiale")
    assert etichetta_di_traduzione_valida("traduzione della redazione, non ufficiale")


def test_etichette_di_traduzione_rifiutate():
    assert not etichetta_di_traduzione_valida(None)
    assert not etichetta_di_traduzione_valida("traduzione ufficiale")
    assert not etichetta_di_traduzione_valida("spiegazione della redazione")
