"""Regola 34: le spiegazioni usano solo i termini del vocabolario (taratura, non calibrazione)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "strumenti"))
from lessico import carica_lessico, controlla, correggi_testo
from comune import DATI


def test_sostituzioni():
    lx = carica_lessico()
    t, fatte = correggi_testo("La calibrazione periodica e la verifica periodica rendono la bilancia precisa.", lx)
    assert t == "La taratura periodica e la verificazione periodica rendono la bilancia accurata."
    assert "calibrazione → taratura" in fatte
    t2, _ = correggi_testo("Precisissima bilancia; la precisione di misura è un'altra cosa.", lx)
    assert t2.startswith("Molto accurata")


def test_schede_a_mano_rispettano_il_lessico():
    problemi = controlla(DATI / "termini", carica_lessico())
    assert problemi == [], problemi[:10]
