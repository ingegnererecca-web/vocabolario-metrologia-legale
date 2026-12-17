import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "strumenti"))
from estrai import definizioni_generiche

UK = """93 Other provisions
Some text.
94 Interpretation
(1) Except where the context otherwise requires, in this Act—
“approved verifier” has the meaning given by section 11(6A) above;
“capacity measurement” means measurement in terms of a unit of measurement included in Part IV of Schedule 1 to this Act;
“check-weighed”, in relation to any vehicle, means weighed with its load by means of the nearest suitable and available weighing equipment;
“chief inspector” means a chief inspector of weights and measures appointed under section 72(1) above;
95 Application to Crown
Nothing here.
"""

CA = """Interpretation
Definitions
2 In this Act,
dealer
means any person who in the course of that person's business sells, consigns, imports, leases or lends devices; (fournisseur)
device
means any weight, weighing machine, static measure or measuring machine and includes any equipment; (instrument)
PART I
3 The Minister may do things.
"""

DE = """§ 2 Anwendungsbereich
Dieses Gesetz gilt.
§ 3 Begriffsbestimmungen
Im Sinne dieses Gesetzes
1.
ist anerkennende Stelle: die Stelle, die auf Antrag eine Konformitätsbewertungsstelle anerkennt;
2.
Bauart: die endgültige Ausführung eines Exemplars eines bestimmten Messgerätetyps;
3.
Eichung: die nach diesem Gesetz vorgesehene Prüfung, Bewertung und Kennzeichnung eines Messgeräts;
§ 4 Verordnungsermächtigung
Das Ministerium kann.
"""

NIST = """Section 1. Definitions.
III-A1.1. Weight(s) and (or) Measure(s). – All weights and measures of every kind, instruments and devices for weighing and measuring.
III-A1.2. Weight. – As used in connection with any commodity or service, net weight.
III-A1.3. Correct. – Conformance to all applicable requirements of this Act.
Section 2. Systems of Weights and Measures.
"""


def test_stile_virgolette_regno_unito():
    voci = definizioni_generiche(UK, {"sezione": "section 94(1)"})
    termini = [v["termine"] for v in voci]
    assert termini == ["approved verifier", "capacity measurement", "check-weighed", "chief inspector"]
    assert voci[1]["testo_verbatim"].startswith("“capacity measurement” means measurement")
    assert voci[0]["riferimento"] == 'section 94(1), voce "approved verifier"'


def test_stile_riga_poi_means_canada():
    voci = definizioni_generiche(CA, {"stile": "virgolette"})
    assert [v["termine"] for v in voci] == ["dealer", "device"]
    assert "(fournisseur)" in voci[0]["testo_verbatim"]


def test_stile_elenco_tedesco():
    voci = definizioni_generiche(DE, {"stile": "elenco"})
    assert [v["termine"] for v in voci] == ["ist anerkennende Stelle", "Bauart", "Eichung"]
    assert voci[2]["testo_verbatim"].endswith("eines Messgeräts;")


def test_stile_numero_trattino_nist_su_tutto_il_documento():
    voci = definizioni_generiche(NIST, {"sezione_intera": True, "stile": "numero_trattino"})
    assert [v["termine"] for v in voci] == ["Weight(s) and (or) Measure(s)", "Weight", "Correct"]


def test_senza_sezione_di_definizioni_non_estrae_nulla():
    assert definizioni_generiche("Art. 1 Oggetto\n a) le unità di misura: cose;\n", {}) == []


def test_indice_prima_del_testo_non_blocca_la_lettura():
    testo = "§ 2 Allgemeine Begriffsbestimmungen\n§ 3 Messgerätespezifische Begriffsbestimmungen\n§ 4 Ermächtigungen\n" + DE
    voci = definizioni_generiche(testo, {"stile": "elenco"})
    assert [v["termine"] for v in voci] == ["ist anerkennende Stelle", "Bauart", "Eichung"]


def test_virgolette_doppie_singole_sudafrica():
    t = "1. Definitions\n‘‘correct’’, in relation to any measuring instrument, means compliance with any prescribed accuracy requirements;\n‘‘item’’means an individual article or unit;\n2. Application\n"
    voci = definizioni_generiche(t, {"stile": "virgolette"})
    assert [v["termine"] for v in voci] == ["correct", "item"]


def test_virgolette_su_righe_separate_regno_unito():
    t = "94 Interpretation\n(1) In this Act—\n“\ncapacity measurement\n” means measurement in terms of a unit;\n“\ncheck-weighed\n”, in relation to any vehicle, means weighed with its load;\n95 Crown\n"
    voci = definizioni_generiche(t, {"stile": "virgolette"})
    assert [v["termine"] for v in voci] == ["capacity measurement", "check-weighed"]
    assert voci[0]["testo_verbatim"].startswith("“ capacity measurement ” means")


def test_numero_a_capo_gum():
    t = "B.2 Definitions\nB.2.1\n(measurable) quantity\nattribute of a phenomenon, body or substance\nNOTE 1 x\nB.2.2\nvalue (of a quantity)\nmagnitude of a particular quantity\n"
    voci = definizioni_generiche(t, {"stile": "numero_a_capo", "sezione_intera": True})
    assert [v["termine"] for v in voci] == ["(measurable) quantity", "value (of a quantity)"]


def test_codice_punto_nist_hb130():
    t = "Section III-A1. Definitions\nWhen used in this Act:\nIII-A1.1. Weight(s) and (or) Measure(s).\nThe term “weight(s) and (or) measure(s)” means all weights and measures of every kind.\nIII-A1.2. Weight.\nThe term “weight” means net weight.\nSection III-A2. Systems of Weights and Measures\nIII-A2.1. Something.\nThe system shall be.\n"
    voci = definizioni_generiche(t, {"stile": "codice_punto"})
    assert [v["termine"] for v in voci] == ["Weight(s) and (or) Measure(s)", "Weight"]


def test_elenco_con_numero_di_nota_dopo_la_lettera():
    testo = ("Art. 4 Definizioni\nAi sensi della presente ordinanza s'intende per:\n"
             "a. 9 strumento di misurazione: le misure materializzate e gli apparecchi;\n"
             "b. metodo di misurazione: la totalità delle attività;\n"
             "c. tipo: la versione di uno strumento.\nArt. 5 Altro\n")
    voci = definizioni_generiche(testo, {"id": "x", "stile": "elenco", "sezione": "Art. 4", "lingua_originale": "it"})
    termini = [v["termine"] for v in voci]
    assert "strumento di misurazione" in termini and "metodo di misurazione" in termini and "tipo" in termini


def test_ritaglio_con_fine_facoltativa():
    from estrai import ritaglia
    testo = "indice DECRETO 1 gennaio 2007, n. 5\n...\nDECRETO 1 gennaio 2007, n. 5\nArt. 1 corpo"
    rit = {"da": r"DECRETO 1 gennaio 2007, n\. 5", "a": r"ESTRATTI"}
    assert ritaglia(testo, rit) is None
    rit["fine_facoltativa"] = True
    assert ritaglia(testo, rit).startswith("DECRETO 1 gennaio 2007, n. 5\nArt. 1")
