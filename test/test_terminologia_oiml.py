import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "strumenti"))
from estrai import terminologia_oiml

R76 = """CONTENTS
T Terminology.......................................................................... 5
T.1 General definitions................................................................ 5
1 Scope................................................................................ 9
[[PAGINA 5]]
T Terminology
The terminology used in this Recommendation conforms to the VIM and the VIML. In addition the following
definitions apply.
T.1 General definitions
T.1.1 Weighing instrument
Measuring instrument that serves to determine the mass of a body by using the action of gravity on
this body.
Note: In this Recommendation "mass" is preferably used in the sense of conventional mass.
T.1.2 Non-automatic weighing instrument
Instrument that requires the intervention of an operator during the weighing process to decide that the
weighing result is acceptable.
T.1.2.1 Graduated instrument
Instrument allowing the direct reading of the complete or partial weighing result.
1 Scope
This Recommendation specifies the metrological and technical requirements.
"""

R80 = """2 Terminology ..................................................... 4
3 Classification and description.................................... 6
2 TERMINOLOGY
The terminology used in this Recommendation conforms to the VIM. In
addition, for the purposes of this Recommendation, the following definitions apply.
2.1 Transportable measuring tank
Container, suitable for use as a volume measuring device for liquids, fixed on a truck (or on a railcar)
or detachably connected to it, which may be subdivided into several measuring compartments.
Note: Hereafter referred to as measuring tank or tank.
2.2 Measuring compartment
Part of a tank intended to measure a volume of liquid.
3 Classification and description
3.1 General
"""


def test_r76_numero_e_termine_sulla_stessa_riga():
    voci = terminologia_oiml(R76, {})
    assert [(v["numero"], v["termine"]) for v in voci] == [("T.1.1", "Weighing instrument"), ("T.1.2", "Non-automatic weighing instrument"), ("T.1.2.1", "Graduated instrument")]
    assert voci[0]["testo_verbatim"] == "T.1.1 Weighing instrument Measuring instrument that serves to determine the mass of a body by using the action of gravity on this body."
    assert "Scope" not in voci[2]["testo_verbatim"]


def test_r80_capitolo_numerato_in_maiuscolo():
    voci = terminologia_oiml(R80, {})
    assert [v["termine"] for v in voci] == ["Transportable measuring tank", "Measuring compartment"]
    assert voci[0]["testo_verbatim"].endswith("several measuring compartments.")


W61 = """Contents
2 Terms relating to prepackages ................................................ 7
2.1 Prepackage........................................................................ 7
[[PAGINA 7]]
WELMEC 6.1, Issue 2: Definitions of terms
2 Terms relating to prepackages
This paragraph gives three basic definitions: prepackage, packing material and medium
and three definitions that derive from that: product, container and content.
2.1 Prepackage
Prepackage – combination of a product and the packing material in which it was put,
- without the purchaser present at the time of packing when the actual quantity of
product was determined, and
- the quantity cannot be altered without opening the packing material.
Note 1: a prepackage is also called a prepacked product.
2.2 Packing material
Packing material – everything of the prepackage that is intended to be left over after use
of the product, except for items naturally in the product.
3 Terms relating to quantity
3.1 Nominal quantity of product
Nominal quantity of product – the quantity of product in a prepackage declared on the
label by the packer.
5 Bibliography
5.1 Directive 76/211/EEC
Council Directive of 20 January 1976.
"""


def test_welmec_capitoli_di_termini():
    voci = terminologia_oiml(W61, {})
    assert [(v["numero"], v["termine"]) for v in voci] == [("2.1", "Prepackage"), ("2.2", "Packing material"), ("3.1", "Nominal quantity of product")]
    assert voci[0]["testo_verbatim"].endswith("without opening the packing material.")
    assert "Bibliography" not in " ".join(v["testo_verbatim"] for v in voci)


def test_le_frasi_dei_requisiti_non_sono_termini():
    from estrai import sembra_un_termine
    assert sembra_un_termine("Weighing instrument")
    assert sembra_un_termine("Verification scale interval (e)")
    assert sembra_un_termine("Maximum permissible error (MPE)")
    assert not sembra_un_termine("A calibration data plate shall be fixed on each tank near the gauge hatch")
    assert not sembra_un_termine("A digital indication shall show at least one figure beginning at the extreme right.")
    assert not sembra_un_termine("A clinical electrical thermometer, as covered by this Recommendation, is a contact")
    assert not sembra_un_termine("A drawing shall indicate the volume taken up by heaters and/or drainage sumps, for vessels havi")
    assert not sembra_un_termine("the maximum temperature of")


def test_titoli_e_paragrafi_di_requisiti_non_sono_termini():
    from estrai import sembra_un_termine, sembra_un_requisito
    assert not sembra_un_termine("General")
    assert not sembra_un_termine("Scope")
    assert not sembra_un_termine("Abbreviations and symbols")
    assert sembra_un_termine("Load receptor")
    assert sembra_un_requisito("The metrological controls of instruments shall, in agreement with national regulation, consist of type approval")
    assert not sembra_un_requisito("part of the instrument intended to sense the load on the belt")
    testo = ("T Terminology\nT.2.1 Load receptor\nPart of the instrument intended to receive the load.\n"
             "5 Metrological controls and definitions\n5.1 General\nThe metrological controls of instruments shall consist of type approval and initial verification.\n")
    from estrai import terminologia_oiml
    voci = terminologia_oiml(testo, {})
    assert [v["termine"] for v in voci] == ["Load receptor"]
