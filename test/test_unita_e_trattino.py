"""Unità SI della direttiva 80/181/CEE e stile «– termine: definizione» delle ordinanze svizzere."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "strumenti"))
from estrai import unita_ue_definizioni, definizioni_generiche, definizione_chiara


def test_unita_ue():
    t = ("Le definizioni delle unità SI di base sono le seguenti: \n Unità di lunghezza \n Il metro è la lunghezza pari a 1 650 763,73 lunghezze d'onda nel vuoto della radiazione. \n (11a CGMP, 1960, ris. 6). \n"
         " Unità di massa \n Il chilogrammo è l'unità di massa ; esso è pari alla massa del prototipo internazionale del chilogrammo. \n (3a CGMP, 1901). \n Unità di intensità di corrente elettrica >PIC FILE= \"T0013394\">  \n (CIPM, 1946). \n")
    voci = unita_ue_definizioni(t, {})
    assert [v["termine"] for v in voci] == ["metro", "chilogrammo"]
    assert voci[0]["testo_verbatim"].endswith("radiazione.")
    assert voci[0]["riferimento"] == "Allegato, unità di lunghezza"
    assert all(definizione_chiara(v) for v in voci)


def test_stile_trattino():
    t = ("Allegato 1 (art. 3) Definizioni\nNella presente ordinanza s’intende per:\n– attivimetro: strumento di misurazione utilizzato per definire l’attività di\ndeterminate sorgenti radioattive;\n"
         "– becquerel (Bq): unità SI dell’attività di un radionuclide, dove 1 Bq = 1 disintegrazione al secondo;\nArt. 4 Requisiti\n")
    voci = definizioni_generiche(t, {"stile": "trattino", "sezione": "Allegato 1"})
    assert [v["termine"] for v in voci] == ["attivimetro", "becquerel (Bq)"]
    assert voci[0]["testo_verbatim"].endswith("radioattive;")


def test_trattino_ultima_voce_e_frase_non_termine():
    from estrai import definizioni_generiche
    testo = (
        "Allegato 1\nDefinizioni\n"
        "– sorgente di controllo: sorgente radioattiva utilizzata per l'esame di stabilità;\n"
        "– per gli strumenti che misurano il prodotto dose-superficie: il risultato della moltiplicazione;\n"
        "– valore operativo: valore di un'intensità di radiazione, dedotto da un valore limite;\n"
        "10 Strumenti di misurazione 941.210.5 Allegato 2 (art. 4–6)\nSistemi dosimetrici\n1 Costruzione\nOgni sistema è composto di una camera.\n"
    )
    voci = definizioni_generiche(testo, {"estrattore": "definizioni_generiche", "stile": "trattino", "sezione": "Allegato 1", "sezione_intera": True})
    termini = {v["termine"]: v["testo_verbatim"] for v in voci}
    assert "per gli strumenti che misurano il prodotto dose-superficie" not in termini
    assert termini["valore operativo"].endswith("valore limite;")
    assert "Allegato 2" not in termini["valore operativo"]


def test_rimando_alla_fonte_fuori_dal_termine_oiml():
    from estrai import terminologia_oiml
    testo = (
        "T Terminology\n"
        "T.5.5.1 Error (of indication) [adapted from VIM 1993, 3.10]\nIndication of an instrument minus the (conventional) true value of the corresponding mass.\n"
        "T.5.5.2 Intrinsic error [VIM: 1993, 5.4]\nError of an instrument determined under reference conditions.\n"
        "3.5.2.6 fault limit (VIML, 5.13 [2])\nvalue specified in the applicable Recommendation delimiting non-significant faults\n"
        "4 Metrological requirements\n4.1 The instrument shall comply.\n"
    )
    voci = {v["termine"]: v for v in terminologia_oiml(testo, {})}
    assert set(voci) == {"Error (of indication)", "Intrinsic error", "fault limit"}
    assert voci["Intrinsic error"]["testo_verbatim"].startswith("T.5.5.2 Intrinsic error [VIM: 1993, 5.4] Error of")


def test_pezzi_di_frase_non_sono_termini():
    from estrai import sembra_un_termine
    for t in ["a load receptor", "been verified previously", "between the calibration under ideal conditions and actual", "immune during", "for rated operating conditions"]:
        assert not sembra_un_termine(t), t
    for t in ["no-load reference value", "in-service light indicator", "the Directive", "Being in service (use)", "Capacity"]:
        assert sembra_un_termine(t), t


def test_titoli_e_doppie_voci_non_sono_termini():
    from estrai import sembra_un_termine, _RIF_FONTE_NEL_TERMINE
    for t in ["Investigation 2.11 Verification of a measuring instrument", "Conformity assessment of a measuring", "General metrological terms", "The term “uncertainty”", "Acronyms and symbols"]:
        assert not sembra_un_termine(t), t
    assert _RIF_FONTE_NEL_TERMINE.sub("", "indication (VIM3 4.1)") == "indication"
    assert _RIF_FONTE_NEL_TERMINE.sub("", "initial verification (from VIML, 2.12 [3])") == "initial verification"


def test_titolo_senza_numero_oiml_d31():
    from estrai import definizioni_generiche
    testo = (
        "measurement\nprocess of experimentally obtaining one or more quantity values that can reasonably be\nattributed to a quantity\n"
        "Note 1: Measurement does not apply to nominal properties.\nadapted from [OIML V 2-200:2012, 2.1]\n"
        "measurement data\ndata used during the measurement process\n"
        "Note: Measurement data include the measured quantity value, measurement result\nrelevant data and measurement process data, see Annex C.\n"
        "measurement error\nmeasured quantity value minus a reference quantity value\n"
    )
    v = {x["termine"]: x["testo_verbatim"] for x in definizioni_generiche(testo, {"stile": "titolo_senza_numero", "sezione_intera": True, "sezione": "3 Terms and definitions"})}
    assert v["measurement data"] == "measurement data data used during the measurement process"
    assert v["measurement"].endswith("attributed to a quantity")
    assert "measurement error" in v


def test_terminologia_oiml_ripiega_sulle_voci_senza_numero():
    from estrai import terminologia_oiml
    testo = (
        "3 Terms and definitions\n"
        "measurement data\ndata used during the measurement process\nNote: see Annex C.\n"
        "measurement error\nmeasured quantity value minus a reference quantity value\n"
        "event counter\nnon-resettable counter that increments each time an event occurs\n"
        "4 Instructions for use\n4.1 The instrument shall comply.\n"
    )
    v = {x["termine"] for x in terminologia_oiml(testo, {})}
    assert v == {"measurement data", "measurement error", "event counter"}


def test_verbatim_oiml_conserva_il_punto_dopo_il_numero():
    from estrai import terminologia_oiml
    from comune import normalizza_per_confronto
    testo = "3 Terminology\n3.2.1. actual volume V a\ntotal volume of water passing through the meter, disregarding the time taken\n[[PAGINA 9]]\nNote 1: This is the measurand.\n3.2.2. indicated volume\nvolume of water indicated by the meter, corresponding to the actual volume\n4 Requirements\n"
    v = {x["riferimento"]: x["testo_verbatim"] for x in terminologia_oiml(testo, {})}
    assert v["voce 3.2.1"].startswith("3.2.1. actual volume V a total volume")
    for t in v.values():
        assert normalizza_per_confronto(t) in normalizza_per_confronto(testo)
    assert normalizza_per_confronto("quale de- finito all’articolo") == normalizza_per_confronto("quale de-\nfinito all’articolo") == "quale definito all’articolo"


def test_titoli_di_capitolo_non_sono_note_numerate():
    """OIML R 140: la nota "3 The calorific value should be…" chiudeva la sezione di terminologia a T.1.15."""
    from estrai import _sembra_titolo_di_capitolo
    assert _sembra_titolo_di_capitolo("Terminology")
    assert _sembra_titolo_di_capitolo("Definitions.")  # documenti vecchi: "2. Definitions."
    assert _sembra_titolo_di_capitolo("Metrological requirements")
    assert not _sembra_titolo_di_capitolo("The calorific value should be determined on a mass or volumetric basis.")
    assert not _sembra_titolo_di_capitolo("CV = calorific value")
    assert not _sembra_titolo_di_capitolo("N i")
    assert not _sembra_titolo_di_capitolo("As a general rule, units other than SI units should be")


def test_unita_oiml_d2():
    """OIML D 2: termine = nome dell'unità, definizione = frase «The metre is…»; titolo anche su due righe."""
    from estrai import unita_oiml_definizioni, definizione_chiara
    testo = ("2.2.1 Length: metre (symbol: m)\nThe metre is the length of the path traveled by light in\n"
             "vacuum during a time interval of 1/299 792 458 of a\nsecond (17thCGPM, 1983).\n"
             "2.2.7 Frequency: hertz (symbol: Hz)\nThe hertz is the frequency of a periodic phenomenon,\nthe period of which is 1 second.\n1 Hz = 1 s-1\n"
             "2.4.1 Thermodynamic temperature, interval of\ntemperature: kelvin (symbol: K)\nThe kelvin, unit of thermodynamic temperature, is the\n"
             "fraction 1/273.16 of the thermodynamic temperature\nof the triple point of water (13thCGPM, 1967).\nNote: In addition\n"
             "4.4.1 tonne (symbol: t)\nand the multiples of the tonne formed according to\nsubclause 3.2.\n1 t = 1 Mg = 103kg\n"
             "4.4.2 unified atomic mass unit (symbol: u) is equal to\nthe fraction 1/12 of the mass of an atom of the nuclide\ncarbon 12.\n")
    voci = unita_oiml_definizioni(testo, {})
    termini = {v["termine"]: v for v in voci}
    assert set(termini) == {"metre", "hertz", "kelvin", "unified atomic mass unit"}
    assert termini["hertz"]["testo_verbatim"].endswith("the period of which is 1 second.")
    assert "triple point of water (13thCGPM, 1967)." in termini["kelvin"]["testo_verbatim"]
    assert all(definizione_chiara(v) for v in voci)


def test_voci_senza_numero_unite_alle_numerate():
    """OIML R 61-1 / R 91-1: sotto i titoli numerati ci sono voci senza numero; si uniscono, senza righe di simboli o pezzi di frase."""
    from estrai import terminologia_oiml
    testo = ("3 Terms and definitions\n3.1 General\n"
             "speed meter\ninstrument that measures and displays the speed of a distant vehicle within specified error limits\n"
             "evidence file\nelectronic file containing all relevant data related to a speed measurement and its context\n"
             "box which fully encloses the object\nsomething long enough to look like a definition of a term here\n"
             "ind\nn maximum number of load cell verification intervals F.2, F.4 LC N, NET, Net, net net value T.5.2.2\n"
             "3.2 Mode of use\nego speed\nspeed (relative to the road surface) of the speed meter during a measurement of a target\n"
             + "riga di riempimento per allungare la sezione senza voci numerate.\n" * 40 +
             "4 Metrological requirements\n4.1 Something else entirely\n")
    termini = {v["termine"] for v in terminologia_oiml(testo, {"id": "prova"})}
    assert {"speed meter", "evidence file", "ego speed"} <= termini
    assert "box which fully encloses the object" not in termini
    assert "ind" not in termini


def test_stile_tedesco_ist():
    """MessEG § 3 / MessEV § 6: «1. Begriff ist …» senza due punti."""
    from estrai import definizioni_generiche
    testo = ("§ 6 Begriffsbestimmungen\nIm Sinne dieser Verordnung sind die folgenden Begriffsbestimmungen anzuwenden:\n"
             "1. amtlicher Verkehr ist jede von einer Behörde oder in ihrem Auftrag zu öffentlichen Zwecken\nvorgenommene Handlung,\n"
             "2. Baumuster eines Messgeräts ist ein für die geplante Produktion repräsentatives Muster des betreffenden\nMessgeräts,\n"
             "3. Einflussgrößen sind Größen, die nicht die Messgröße sind, jedoch das Messergebnis beeinflussen.\n§ 7 Allgemeine Anforderungen\n")
    voci = definizioni_generiche(testo, {"stile": "elenco_ist", "sezione": "§ 6"})
    assert [v["termine"] for v in voci] == ["amtlicher Verkehr", "Baumuster eines Messgeräts", "Einflussgrößen"]
    assert voci[1]["testo_verbatim"].startswith("2. Baumuster eines Messgeräts ist ein")


def test_stile_tabella_welmec():
    """Guide WELMEC 7.x: le voci stanno in una tabella Term | Definition; il lettore dei PDF le scrive come [[VOCE]] termine + definizione."""
    from estrai import terminologia_oiml
    from comune import normalizza_per_confronto
    testo = ("\n[[PAGINA 5]]\n1 Terminology\nSource Term Definition\n"
             "[[VOCE]] acceptable solution\nA design or a principle of a software module or hardware unit, or of a feature that is considered to comply with a particular requirement.\n"
             "[[VOCE]] attack vector\nTechnical steps taken by an attacker to realize a threat.\n"
             "\n[[PAGINA 6]]\n[[VOCE]] audit trail\nContinuous data containing a time stamped information record of events.\n\n2 Requirements\n")
    voci = terminologia_oiml(testo, {"id": "prova"})
    assert [v["termine"] for v in voci] == ["acceptable solution", "attack vector", "audit trail"]
    assert voci[1]["testo_verbatim"] == "attack vector Technical steps taken by an attacker to realize a threat."
    assert all(normalizza_per_confronto(v["testo_verbatim"]) in normalizza_per_confronto(testo) for v in voci)
