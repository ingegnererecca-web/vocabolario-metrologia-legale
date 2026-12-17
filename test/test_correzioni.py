import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "strumenti"))
import correzioni  # noqa: E402

CORPO = "Scheda: x\n[TERMINE]distributore[/TERMINE]\n[TESTO]h) distributore: una persona fisica o giuridica[/TESTO]\n[NOTA]ok[/NOTA]"


def test_legge_la_segnalazione():
    c = correzioni.da_segnalazione("correzione | sbagliata | distributore | ue-2014-32 | Articolo 4, punto 8)", CORPO, "maurizio", 12)
    assert c["esito"] == "sbagliata" and c["scheda"] == "distributore" and c["fonte_id"] == "ue-2014-32"
    assert c["termine"] == "distributore" and c["testo"].startswith("h) distributore") and c["nota"] == "ok"
    assert correzioni.da_segnalazione("segnalazione qualsiasi", CORPO, "x") is None
    assert correzioni.da_segnalazione("correzione | giusta | proposta | oiml-r076-1 | voce T.1.1", CORPO, "x")["scheda"] is None


def test_applica_toglie_le_sbagliate_e_conferma_le_giuste(tmp_path, monkeypatch):
    monkeypatch.setattr(correzioni, "CORREZIONI", tmp_path / "c.jsonl")
    monkeypatch.setattr(correzioni, "TERMINI", tmp_path / "termini")
    (tmp_path / "termini").mkdir()
    scheda = {"id": "distributore", "definizioni": [
        {"fonte_id": "ue-2014-32", "riferimento": "Articolo 4, punto 8)", "testo_verbatim": "a"},
        {"fonte_id": "it-dlgs-84-2016", "riferimento": "Art. 2, lettera h)", "testo_verbatim": "b"}], "storico": []}
    correzioni.scrivi_json(tmp_path / "termini" / "distributore.json", scheda)
    assert correzioni.registra(correzioni.da_segnalazione("correzione | sbagliata | distributore | ue-2014-32 | Articolo 4, punto 8)", CORPO, "m"))
    assert not correzioni.registra(correzioni.da_segnalazione("correzione | sbagliata | distributore | ue-2014-32 | Articolo 4, punto 8)", CORPO, "m"))
    assert correzioni.registra(correzioni.da_segnalazione("correzione | giusta | distributore | it-dlgs-84-2016 | Art. 2, lettera h)", CORPO, "m"))
    esito = correzioni.applica()
    assert esito == {"tolte": 1, "confermate": 1, "correzioni": 2}
    s = correzioni.leggi_json(tmp_path / "termini" / "distributore.json")
    assert [d["fonte_id"] for d in s["definizioni"]] == ["it-dlgs-84-2016"]
    assert s["definizioni"][0]["confermata_da"]["autore"] == "m"


def test_correzioni_dal_sito(tmp_path, monkeypatch):
    monkeypatch.setattr(correzioni, "CORREZIONI", tmp_path / "c.jsonl")
    righe = [
        {"id": "a1", "esito": "giusta", "fonte_id": "oiml-r076-1", "riferimento": "voce T.1.1", "termine": "bilancia", "testo": "strumento per pesare"},
        {"id": "a1", "esito": "giusta", "fonte_id": "oiml-r076-1", "riferimento": "voce T.1.1", "termine": "bilancia", "testo": "strumento per pesare"},
        {"id": "a2", "esito": "giusta", "fonte_id": "oiml-r076-1", "riferimento": "voce T.1.1", "termine": "bilancia", "testo": "strumento per pesare"},
        {"id": "a3", "esito": "forse", "fonte_id": "x", "riferimento": "r", "testo": "t"},
        {"id": "a4", "esito": "sbagliata", "fonte_id": "../male", "riferimento": "r", "testo": "t"},
        {"id": "a5", "esito": "sbagliata", "fonte_id": "oiml-r076-1", "riferimento": "voce T.1.1", "termine": "bilancia", "testo": "strumento per pesare"},
    ]
    # a1 una volta sola, a2 registrata, a3/a4 scartate, a5 cambia idea: vale l'ultima parola
    assert correzioni.registra_dal_sito(righe) == 3
    tutte = correzioni.leggi_tutte()
    assert [c["esito"] for c in tutte] == ["giusta", "giusta", "sbagliata"] and tutte[0]["autore"] == "pagina"
    assert correzioni.registra_dal_sito(righe) == 0
