"""Controllo di qualità: ogni tipo di difetto viene riconosciuto su schede di prova."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "strumenti"))
from qualita import controlla_tutto, voci_successive, numero_della_voce


def _df(testo, rif="voce 3.3.6.6", fonte="oiml-r061-1", lingua="en", **kw):
    d = {"fonte_id": fonte, "riferimento": rif, "lingua": lingua, "testo_verbatim": testo, "stato": "verificato",
         "traduzione_italiana": {"testo": "traduzione italiana finta abbastanza lunga da sembrare completa per il controllo delle traduzioni monche, con molte parole quante quelle delle definizioni di prova", "etichetta": "traduzione della redazione, non ufficiale"}}
    d.update(kw)
    return d


def _sc(id_, en, defs, **kw):
    spieg = {"testo": "x", "etichetta": "spiegazione della redazione"}
    s = {"id": id_, "termine": None, "termini_altre_lingue": {"en": en}, "definizioni": defs,
         "termine_tradotto": {"testo": "nome di prova " + id_.replace("-", " ") + " finale"}, "significato_semplice": spieg, "scopo": spieg, "importanza": spieg,
         "esempi": {"voci": ["x"], "etichetta": "spiegazione della redazione"}}
    s.update(kw)
    return s


def _codici(rap, id_):
    return sorted({x["codice"] for x in rap["schede"].get(id_, [])})


def test_numeri_vicini():
    assert voci_successive(numero_della_voce("voce 3.3.6.6")) == {"3.3.6.7", "3.3.7", "3.4"}


def test_difetti_riconosciuti():
    schede = [
        _sc("buona", "data storage device", [_df("storage device used for keeping weighing data ready after completion of the measurement for subsequent indication", rif="voce 3.3.6.7")]),
        _sc("ingloba", "software separation", [_df("3.3.6.6 software separation separation of the software in measuring instruments which can be divided into a legally relevant part and a legally non-relevant part data storage device storage device used for keeping weighing data ready after completion of the measurement for subsequent indication")]),
        _sc("vuota", "x", []),
        _sc("tronca", "metrological compatibility of", [_df("property of a set of measurement results for a specified measurand, such that the absolute value of the")]),
        _sc("trattino", "motivo", [_df("per i mo- tivi indicati nella norma vigente.", lingua="it", rif="art. 2")]),
        _sc("pagina", "pippo", [_df("value of something measured OIML R 76-1: 2006 (E) at a stated time.", rif="voce 2.1")]),
        _sc("senzatrad", "pluto", [_df("a long enough definition text here.", rif="voce 2.2", traduzione_italiana=None)]),
    ]
    rap = controlla_tutto({"schede": schede})
    assert "buona" not in rap["schede"]
    assert "C" in _codici(rap, "ingloba")
    assert _codici(rap, "vuota") == ["A"]
    assert "B" in _codici(rap, "tronca") and "E" in _codici(rap, "tronca")
    assert "D" in _codici(rap, "trattino")
    assert "F" in _codici(rap, "pagina")
    assert "I" in _codici(rap, "senzatrad")


def test_congiunzioni_dopo_trattino_non_sono_difetti():
    rap = controlla_tutto({"schede": [_sc("a", "pre and post", [_df("tests before pre- and post-installation of the meter.", rif="voce 1.1")])]})
    assert "a" not in rap["schede"]


def test_traduzione_monca():
    t = "12° « Accréditation » : l'accréditation au sens de l'article 2, point 10), du règlement (CE) n° 765/2008 ;"
    rap = controlla_tutto({"schede": [_sc("m", "accréditation", [_df(t, lingua="fr", rif="art. 1", traduzione_italiana={"testo": "12°", "etichetta": "traduzione automatica, non ufficiale"})])]})
    assert "I" in _codici(rap, "m")


def test_stesso_nome_con_maiuscole_diverse():
    rap = controlla_tutto({"schede": [
        _sc("contatore-del-gas", "x", [_df("meter for measuring the volume of gas that passed through it.", rif="voce 1.1")], termine="Contatore del gas"),
        _sc("gas-meter", "gas meter", [_df("instrument designed to measure the quantity of gas that has passed.", rif="voce 1.2")], termine_tradotto={"testo": "contatore del gas"}),
    ]})
    assert "H" in _codici(rap, "gas-meter") and "H" in _codici(rap, "contatore-del-gas")
    assert "B" in _codici(rap, "contatore-del-gas")
