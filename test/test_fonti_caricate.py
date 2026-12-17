import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "strumenti"))
import scarica_fonti  # noqa: E402


def test_documento_caricato_a_mano_viene_usato_e_segnato(tmp_path, monkeypatch):
    cart = tmp_path / "fonti_caricate"; cart.mkdir()
    (cart / "x-prova.html").write_text("<html><body>Art. 2 Definizioni<br>a) termine: cosa</body></html>", encoding="utf-8")
    cache = tmp_path / "cache"; cache.mkdir()
    monkeypatch.setattr(scarica_fonti, "FONTI_CARICATE", cart)
    monkeypatch.setattr(scarica_fonti, "file_cache", lambda i, f: cache / f"{i}.{f}")
    monkeypatch.setattr(scarica_fonti, "file_testo", lambda i: cache / f"{i}.txt")
    esito = scarica_fonti.scarica({"id": "x-prova", "url": "https://esempio.test/atto", "controllo_contenuto": "Definizioni"})
    assert esito["ok"] and esito["caricato_a_mano"] == "x-prova.html" and esito["formato"] == "html"
    assert "Definizioni" in (cache / "x-prova.txt").read_text(encoding="utf-8")


def test_documento_caricato_a_mano_sbagliato_viene_rifiutato(tmp_path, monkeypatch):
    cart = tmp_path / "fonti_caricate"; cart.mkdir()
    (cart / "x-prova.html").write_text("<html><body>altro atto</body></html>", encoding="utf-8")
    monkeypatch.setattr(scarica_fonti, "FONTI_CARICATE", cart)
    esito = scarica_fonti.scarica({"id": "x-prova", "url": "https://esempio.test/atto", "controllo_contenuto": "Definizioni"})
    assert esito["ok"] is False and "non contiene" in esito["errore"]
