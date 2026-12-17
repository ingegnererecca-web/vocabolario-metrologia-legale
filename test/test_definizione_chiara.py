"""Regola 31: i titoli di servizio e i blocchi senza spiegazione non sono definizioni."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "strumenti"))
from estrai import definizione_chiara


def _v(t, d):
    return {"termine": t, "testo_verbatim": d}


def test_titoli_di_servizio_scartati():
    assert not definizione_chiara(_v("Deleted", "5.12 Deleted compliance R 126:2012 (E) R 126:2021 (E) Ref. Description"))
    assert not definizione_chiara(_v("Equations", "3.9 Equations P = I + ½ d – ΔL = Indication prior to rounding E = I – L = Error"))
    assert not definizione_chiara(_v("General Considerations", "IV-F3.1. General Considerations."))
    assert not definizione_chiara(_v("Definitions", "IV-B2.27.1. Definitions. 117 7202-031"))


def test_voce_senza_spiegazione_scartata():
    assert not definizione_chiara(_v("Food Wrap", "IV-B2.13.2.1. Food Wrap."))
    assert not definizione_chiara(_v("dip", "3.19 Dip"))


def test_definizione_vera_tenuta():
    assert definizione_chiara(_v("Dip", "3.19 Dip Vertical distance between the dipping datum point and the liquid level."))
    assert definizione_chiara(_v("flow rate", "3.3.1 flow rate Q Q = dV/dt where V is actual volume (3.2.1) and t is the time taken for this volume to pass through the meter"))
    assert definizione_chiara(_v("strumento di misura", "a) strumento di misura, ogni dispositivo o sistema con funzioni di misura rientrante nell'articolo 1;"))


def test_rimandi_scartati():
    assert not definizione_chiara(_v("deficiency", "deficiency. – See “excess and deficiency.” [1.10]"))
    assert not definizione_chiara(_v("fuel tax credit", "fuel tax credit has the same meaning as in the Fuel Tax Act 2006 ."))
    assert definizione_chiara(_v("graduation", "graduation. – A defining line or one of the lines defining the subdivisions of a graduated series."))


def test_frammenti_di_frase_scartati():
    for t in ("a thing by", "and", "by", "by or under this Act and also", "any other valuable consideration and",
              "in [6])", "instrument ) by", "khwathisedzoineyatevhela", "and initial verification 6.6.1 errors for type approval"):
        assert not definizione_chiara(_v(t, t + " means something that is clearly explained in many words here")), t
    for t in ("accuracy class (VIM 4.25)", "calibration [VIM 2.39]", "current (I)", "counterbalance weight(s)", "by-pass valve"):
        assert definizione_chiara(_v(t, t + " means something that is clearly explained in many words here")), t
