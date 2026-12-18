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


def test_traduzione_rivista_vale_piu_del_programma_ma_non_tocca_la_redazione(tmp_path, monkeypatch):
    monkeypatch.setattr(traduci, "TERMINI", tmp_path)
    monkeypatch.setattr(traduci, "carica_fonti", lambda: {"oiml-x": {"lingua_originale": "en"}})
    auto = {"testo": "dispositivi di punta", "etichetta": traduci.ETICHETTA, "autore": traduci.MOTORE}
    traduci.scrivi_json(tmp_path / "a.json", {"id": "a", "termine": None, "termini_altre_lingue": {"en": "Tare devices"},
        "termine_tradotto": auto,
        "definizioni": [{"fonte_id": "oiml-x", "lingua": "en", "testo_verbatim": "T.2 Tare devices devices for tare",
                         "testo_ufficiale_italiano": False, "traduzione_italiana": dict(auto)}]})
    traduci.scrivi_json(tmp_path / "b.json", {"id": "b", "termine": None, "termini_altre_lingue": {"en": "Tare devices"},
        "termine_tradotto": {"testo": "scritto a mano", "etichetta": "traduzione della redazione, non ufficiale",
                             "autore": "redazione (bozza da approvare)"}, "definizioni": []})
    riv = tmp_path / "riv.json"
    traduci.scrivi_json(riv, {traduci._impronta("en", "Tare devices"): {"it": "Dispositivi di tara"},
                              traduci._impronta("en", "Tare devices devices for tare"): {"it": "Dispositivi di tara dispositivi per la tara"}})
    c = traduci.traduci_tutto(Finto(), memoria_file=tmp_path / "mem.json", revisionate_file=riv)
    a = traduci.leggi_json(tmp_path / "a.json")
    assert a["termine_tradotto"]["testo"] == "Dispositivi di tara"
    assert a["termine_tradotto"]["etichetta"] == traduci.ETICHETTA_RIVISTA
    assert a["definizioni"][0]["traduzione_italiana"]["testo"] == "Dispositivi di tara dispositivi per la tara"
    assert a["definizioni"][0]["testo_verbatim"].startswith("T.2 ")
    b = traduci.leggi_json(tmp_path / "b.json")
    assert b["termine_tradotto"]["testo"] == "scritto a mano"   # la bozza della redazione non si tocca
    assert c["riviste"] == 2
    # secondo giro: nulla da cambiare
    assert traduci.traduci_tutto(Finto(), memoria_file=tmp_path / "mem.json", revisionate_file=riv)["riviste"] == 0


def test_glossario_corregge_le_parole_di_metrologia():
    regole = traduci.carica_glossario()
    g = lambda it, en: traduci.applica_glossario(it, en, regole)
    assert g("Calibrazione dello strumento di pesatura", "Calibration of the weighing instrument") == "Taratura dello strumento per pesare"
    assert g("errore massimo ammissibile", "maximum permissible error") == "errore massimo tollerato"
    assert g("valore dell'intervallo di scala di verifica", "value of verification scale interval") == "valore della divisione di verifica"
    assert g("standard di misura", "measurement standard") == "campione di misura"
    assert g("quantità di influenza", "influence quantity") == "grandezza d'influenza"
    # senza la parola nell'originale la regola condizionata non scatta
    assert g("la distanza tra le lauree", "distance between degrees") == "la distanza tra le lauree"


def test_taratura_dipende_dalla_parola_originale():
    from traduci import carica_glossario, applica_glossario
    r = carica_glossario()
    assert applica_glossario("calibrazione dello strumento", "calibration of the instrument", r) == "taratura dello strumento"
    assert applica_glossario("calibrazione dello strumento", "adjustment of the instrument", r) == "regolazione dello strumento"
    assert applica_glossario("calibrazione", "Eichung", r) == "verificazione"
    assert applica_glossario("calibrazione", "étalonnage", r) == "taratura"
    assert applica_glossario("calibrazione", "calibrage", r) == "regolazione"
    # parola diversa nella fonte: non si tocca, si segnala
    assert applica_glossario("calibrazione del serbatoio", "gauging of the tank", r) == "calibrazione del serbatoio"


def test_dubbi_segnalati():
    from traduci import dubbio_taratura
    assert dubbio_taratura("calibration parameters (e.g. span adjustment)", "parametri di taratura")
    assert dubbio_taratura("gauging of the tank", "calibrazione del serbatoio")
    assert not dubbio_taratura("calibration of the instrument", "taratura dello strumento")


def test_proposte_della_rete_tradotte_con_originale_intatto(tmp_path, monkeypatch):
    # regola di Maurizio 18/12/2026: anche le proposte della rete si mostrano in italiano, originale a un clic
    termini = tmp_path / "termini"
    termini.mkdir()
    monkeypatch.setattr(traduci, "TERMINI", termini)
    monkeypatch.setattr(traduci, "carica_fonti", lambda: {"es-x": {"lingua_originale": "es"}, "it-x": {"lingua_originale": "it"}})
    prop = tmp_path / "proposte.json"
    traduci.scrivi_json(prop, {"proposte": [
        {"fonte_id": "es-x", "numero": "e)", "termine": "Certificado de verificación", "testo": "documento emitido por un organismo", "fiducia": 1.0},
        {"fonte_id": "it-x", "numero": "a)", "termine": "strumento", "testo": "dispositivo", "fiducia": 1.0}]})
    c = traduci.traduci_tutto(Finto(), memoria_file=tmp_path / "mem.json", revisionate_file=tmp_path / "riv.json", proposte_file=prop)
    p = traduci.leggi_json(prop)["proposte"]
    assert c["proposte"] == 2
    assert p[0]["termine"] == "Certificado de verificación" and p[0]["testo"] == "documento emitido por un organismo"
    assert p[0]["termine_tradotto"]["testo"] and "non ufficiale" in p[0]["termine_tradotto"]["etichetta"]
    assert p[0]["traduzione_italiana"]["testo"] and p[0]["lingua"] == "es"
    assert "traduzione_italiana" not in p[1]
