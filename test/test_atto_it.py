"""Leggi italiane: lettere con virgola dopo il termine (D.M. 93/2017) e articolo sostituito in riga (D.Lgs. 84/2016)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "strumenti"))
from estrai import atto_it_definizioni


def test_virgola_dopo_il_termine():
    testo = (
        "Art. 1.\nOggetto\n1. Il presente decreto disciplina.\n"
        "Art. 2.\nDefinizioni\n1. Ai fini del presente decreto si intende per:\n"
        "a) «funzione di misura legale», la funzione di mi-\nsura giustificata da motivi di interesse pubblico;\n"
        "b) «strumento di misura», uno strumento di cui\nall’articolo 1, comma 1;\n"
        "Art. 3.\nAmbito\n1. Si applica."
    )
    voci = atto_it_definizioni(testo, {})
    assert [v["termine"] for v in voci] == ["funzione di misura legale", "strumento di misura"]
    assert voci[0]["testo_verbatim"].startswith("a) «funzione di misura legale», la funzione")
    assert "Art. 3" not in voci[1]["testo_verbatim"]


def test_articolo_sostituito_in_riga():
    testo = (
        "Art. 1.\nModifiche\n1. All’articolo 2 sono apportate le seguenti modificazioni:\n"
        "«Art. 2 (Definizioni). — 1. Ai fini del presente decreto si intende per:\n"
        "a) «strumento di misura»: qualsiasi dispositivo o sistema con una funzione di misura;\n"
        "b) «sottoinsieme»: un dispositivo hardware;\n"
        "«Art. 3 (Ambito di applicazione). — 1. Il presente decreto si applica.»;\n"
        "Art. 2.\nDisposizioni finali\n1. Fine."
    )
    voci = atto_it_definizioni(testo, {})
    assert [v["termine"] for v in voci] == ["strumento di misura", "sottoinsieme"]
    assert "Ambito" not in voci[1]["testo_verbatim"]
    assert voci[0]["riferimento"].startswith("Art. 2, lettera a)")
