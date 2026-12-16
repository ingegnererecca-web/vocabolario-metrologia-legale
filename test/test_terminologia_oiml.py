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
