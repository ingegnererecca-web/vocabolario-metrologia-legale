"""Una pagina finta come la Gazzetta Ufficiale: titolo a tutta larghezza, poi due colonne con spazio stretto."""
import io
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "strumenti"))
import pytest

reportlab = pytest.importorskip("reportlab")
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas

from scarica_fonti import testo_da_pdf as leggi_pdf


def _pdf():
    buf = io.BytesIO()
    c = canvas.Canvas(buf, pagesize=A4)
    larg, alt = A4
    c.setFont("Helvetica", 9)
    c.drawCentredString(larg / 2, alt - 50, "DECRETO LEGISLATIVO 19 maggio 2016, n. 84.")
    sx = ["Art. 2.", "Definizioni", "1. Ai fini del presente decreto si intende per:", "a) «strumento di misura»: qualsiasi dispositivo", "o sistema con una funzione di misura;"]
    dx = ["b) «sottoinsieme»: un dispositivo hardware", "che funziona in modo indipendente;", "Art. 3.", "Ambito", "1. Il presente decreto si applica."]
    # colonne larghe 255 pt con uno spazio bianco di soli 10 pt
    for i, riga in enumerate(sx):
        c.drawString(40, alt - 90 - 12 * i, riga)
    for i, riga in enumerate(dx):
        c.drawString(305, alt - 90 - 12 * i, riga)
    c.showPage(); c.save()
    return buf.getvalue()


def test_colonne_separate_e_titolo_intero():
    testo = leggi_pdf(_pdf(), {"colonne": 2})
    righe = testo.splitlines()
    assert "DECRETO LEGISLATIVO 19 maggio 2016, n. 84." in righe
    assert "Art. 2." in righe and "Definizioni" in righe
    assert "a) «strumento di misura»: qualsiasi dispositivo" in righe
    assert "b) «sottoinsieme»: un dispositivo hardware" in righe
    # nessuna riga mescola le due colonne
    assert not any("dispositivo b)" in r or "misura; che" in r for r in righe)
    # l'ordine: prima tutta la sinistra, poi la destra
    assert righe.index("o sistema con una funzione di misura;") < righe.index("b) «sottoinsieme»: un dispositivo hardware")


def _pdf_tutta_larghezza():
    buf = io.BytesIO()
    c = canvas.Canvas(buf, pagesize=A4)
    larg, alt = A4
    righe = ["Art. 2.", "Definizioni", "1. Ai fini del presente decreto si intende per:",
             "a) «strumento di misura»: qualsiasi dispositivo o sistema con una funzione di misura regolato dal presente decreto;",
             "b) «sottoinsieme»: un dispositivo hardware che funziona in modo indipendente e costituisce uno strumento di misura;",
             "c) «controllo metrologico legale»: il controllo delle funzioni di misura cui è destinato uno strumento di misura;"]
    c.setFont("Helvetica", 9)
    for i, r in enumerate(righe):
        c.drawString(40, alt - 90 - 12 * i, r)
    # titolo in maiuscoletto: lettera grande e resto piccolo sulla stessa linea di base
    c.setFont("Helvetica", 11); c.drawString(40, alt - 60, "D")
    c.setFont("Helvetica", 8); c.drawString(48, alt - 60, "EFINIZIONI")
    c.showPage(); c.save()
    return buf.getvalue()


def test_pagina_a_tutta_larghezza_resta_intera():
    testo = leggi_pdf(_pdf_tutta_larghezza(), {"colonne": 2})
    righe = testo.splitlines()
    assert "a) «strumento di misura»: qualsiasi dispositivo o sistema con una funzione di misura regolato dal presente decreto;" in righe
    assert "D EFINIZIONI" in righe or "DEFINIZIONI" in righe


def _pdf_colonne_sfalsate():
    buf = io.BytesIO()
    c = canvas.Canvas(buf, pagesize=A4)
    larg, alt = A4
    c.setFont("Helvetica", 9)
    sx = ["Art. 2.", "Defi nizioni", "1. Ai fini del presente decreto si intende per:", "a) «strumento di misura»: qualsiasi dispositivo", "o sistema con una funzione di misura;", "b) «sottoinsieme»: un dispositivo hardware;"]
    dx = ["p) «Scia», segnalazione certificata d’inizio", "attività di cui all’articolo 19 della legge;", "q) «organismo», l’organismo che effettua", "la verificazione periodica;", "Art. 3.", "Ambito"]
    for i, riga in enumerate(sx):
        c.drawString(40, alt - 90 - 12 * i, riga)
    for i, riga in enumerate(dx):  # colonna destra spostata di 5 punti: alcune righe coincidono quasi, altre no
        c.drawString(305, alt - 95 - 12 * i, riga)
    c.showPage(); c.save()
    return buf.getvalue()


def test_colonne_sfalsate_non_si_mescolano():
    testo = leggi_pdf(_pdf_colonne_sfalsate(), {"colonne": 2})
    righe = testo.splitlines()
    assert "1. Ai fini del presente decreto si intende per:" in righe
    assert "p) «Scia», segnalazione certificata d’inizio" in righe
    assert not any("per: p)" in r for r in righe)


def test_defi_nizioni_con_legatura():
    from estrai import atto_it_definizioni
    testo = leggi_pdf(_pdf_colonne_sfalsate(), {"colonne": 2})
    voci = atto_it_definizioni(testo, {})
    assert [v["termine"] for v in voci] == ["strumento di misura", "sottoinsieme", "Scia", "organismo"]
