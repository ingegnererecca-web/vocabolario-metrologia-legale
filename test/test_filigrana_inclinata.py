"""Una pagina con la scritta diagonale "GAZZETTA UFFICIALE" sopra il testo (Gazzette del 2007):
con scarta_testo_ruotato le lettere inclinate non devono finire in mezzo alle righe."""
import io
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "strumenti"))
import pytest

reportlab = pytest.importorskip("reportlab")
pdfplumber = pytest.importorskip("pdfplumber")
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas

from scarica_fonti import _carattere_dritto, _testo_due_colonne_stessa_lingua, impronta_lettura


def _pagina():
    buf = io.BytesIO()
    c = canvas.Canvas(buf, pagesize=A4)
    c.setFont("Helvetica", 10)
    for i, riga in enumerate(["Art. 2.", "Definizioni", "1. Ai fini del presente decreto legislativo s'intende per:",
                              "a) strumento di misura, ogni dispositivo o sistema"]):
        c.drawString(60, 700 - 14 * i, riga)
    c.saveState()
    c.translate(80, 600)
    c.rotate(55)
    c.setFont("Times-Roman", 28)
    c.drawString(0, 0, "GAZZETTA UFFICIALE")
    c.restoreState()
    c.save()
    buf.seek(0)
    return pdfplumber.open(buf).pages[0]


def test_lettere_inclinate_scartate():
    p = _pagina()
    assert any(not _carattere_dritto(ch) for ch in p.chars)
    con = _testo_due_colonne_stessa_lingua(p, scarta_ruotato=True)
    senza = _testo_due_colonne_stessa_lingua(p, scarta_ruotato=False)
    assert "Definizioni" in con and "GAZZETTA" not in con
    assert "GAZZETTA" in senza.replace(" ", "") or len(senza) > len(con)


def test_impronta_cambia_con_lo_scarto():
    assert impronta_lettura({"formato": "pdf"}) != impronta_lettura({"formato": "pdf", "scarta_testo_ruotato": True})
