"""Regola 34: le spiegazioni usano solo i termini del vocabolario (taratura, non calibrazione)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "strumenti"))
from lessico import carica_lessico, controlla, correggi_testo
from comune import DATI


def test_sostituzioni():
    lx = carica_lessico()
    t, fatte = correggi_testo("La calibrazione periodica e la verifica periodica delle classi di precisione.", lx)
    assert t == "La taratura periodica e la verificazione periodica delle classi di accuratezza."
    assert "calibrazione → taratura" in fatte
    # "precisione" da sola non si tocca in automatico: può essere il termine VIM 2.15 o il senso comune
    t2, fatte2 = correggi_testo("La precisione di misura è l'accordo tra misure ripetute.", lx)
    assert t2.startswith("La precisione") and not fatte2


def test_schede_a_mano_rispettano_il_lessico():
    problemi = controlla(DATI / "termini", carica_lessico())
    assert problemi == [], problemi[:10]
