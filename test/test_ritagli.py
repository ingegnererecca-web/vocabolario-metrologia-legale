"""Riquadro della fonte: la definizione si ritrova nel PDF (anche con la parola spezzata a fine riga) e se ne fa la fotografia."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "strumenti"))
import pytest

pytest.importorskip("pymupdf")  # in GitHub arriva da requirements.txt; in locale senza PyMuPDF la prova si salta
import ritagli  # noqa: E402


def _pdf(percorso: Path):
    from reportlab.pdfgen import canvas
    c = canvas.Canvas(str(percorso))
    y = 780
    for riga in ["Articolo 2 - Definizioni", "f) immunità: l'idoneità di un'apparecchiatura a funzio-",
                 "nare normalmente senza deterioramento in presenza di una", "perturbazione elettromagnetica;",
                 "g) scopi di sicurezza: scopi di preservazione della vita;"]:
        c.drawString(60, y, riga)
        y -= 16
    c.save()


def test_ritaglio_e_campo_nel_vocabolario(tmp_path):
    cache = tmp_path / "cache"; cache.mkdir()
    _pdf(cache / "it-prova.pdf")
    testo = "l'idoneità di un'apparecchiatura a funzionare normalmente senza deterioramento in presenza di una perturbazione elettromagnetica;"
    voc = {"schede": [{"id": "immunita", "definizioni": [{"fonte_id": "it-prova", "estratto_fonte": {"definizione": testo}}]}],
           "proposte": {"proposte": [{"fonte_id": "it-prova", "testo": "testo che non c'è nel documento da nessuna parte"}]}}
    vp = tmp_path / "vocabolario.json"
    vp.write_text(json.dumps(voc), encoding="utf-8")
    ritagli.main(["--vocabolario", str(vp), "--cache", str(cache), "--uscita", str(tmp_path / "ritagli")])
    nuovo = json.loads(vp.read_text(encoding="utf-8"))
    r = nuovo["schede"][0]["definizioni"][0]["ritaglio"]
    assert r["pagina"] == 1 and 0 <= r["inizio"] < 1 and r["img"].startswith("ritagli/it-prova/")
    assert (tmp_path / r["img"]).stat().st_size > 500
    assert "ritaglio" not in nuovo["proposte"]["proposte"][0]
    assert (tmp_path / "vocabolario.js").read_text(encoding="utf-8").startswith("window.VOCABOLARIO = ")
