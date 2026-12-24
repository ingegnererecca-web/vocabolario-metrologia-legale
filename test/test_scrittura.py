"""Regola 42: il controllo di scrittura riconosce i difetti e lascia passare i testi chiari."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "strumenti"))
from scrittura import difetti, spiegazioni  # noqa: E402


def test_testo_chiaro():
    assert difetti("È lo strumento che misura l'acqua. Il valore «20 litri» si legge sul display.") == []


def test_difetti_riconosciuti():
    assert difetti("Bilance, contatori ecc.") == ["abbreviazione vaga"]
    assert difetti('Il tasto "zero" della bilancia.') == ["virgolette da cambiare in «»"]
    assert difetti("Il peso — quello netto — si paga.") == ["lineetta"]
    assert difetti("parola " * 40) == ["frase di 40 parole"]


def test_solo_testi_della_redazione():
    scheda = {"definizioni": [{"testo_verbatim": "ecc."}], "scopo": {"testo": "Serve a pesare."}, "esempi": {"voci": ["Una bilancia."]}}
    assert list(spiegazioni(scheda)) == [("scopo", "Serve a pesare."), ("esempi", "Una bilancia.")]
