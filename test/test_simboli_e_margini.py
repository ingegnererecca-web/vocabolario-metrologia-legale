"""22/12/2026: simboli come stampati, intestazioni ripetute, parole incollate, titoli in coda, voci seguenti."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "strumenti"))
from estrai import _senza_titoli_in_coda, atto_ue_definizioni, definizione_chiara, definizioni_generiche, glossario_alfabetico, glossario_titoli
from comune import normalizza_per_confronto, solo_lettere_e_segni
from scarica_fonti import _dividi_parole_incollate, _senza_scritta_di_traverso, intestazioni_ripetute
from simboli import segno_giusto


def test_segni_dei_caratteri_speciali():
    assert segno_giusto("t", "ABCDEF+Symbol") == "τ"
    assert segno_giusto("l", "ABCDEF+SymbolMT") == "λ"
    assert segno_giusto("·", "ABCDEF+Symbol") == "×"
    assert segno_giusto("‡", "ABCDEF+Symbol") == "≥"
    assert segno_giusto("(cid:131)", "ABCDEF+Wingdings-Regular") == "▪"
    assert segno_giusto("(cid:90)", "ABCDEF+CMEX10") == "∫"
    assert segno_giusto("(cid:62)", "ABCDEF+CMSY7") == "⊤"


def test_i_caratteri_normali_non_si_toccano():
    for segno in ("t", "l", "·", "‡", "µ"):
        assert segno_giusto(segno, "ABCDEF+TimesNewRoman") == segno
        assert segno_giusto(segno, "Helvetica") == segno


def test_intestazioni_ripetute():
    margini = [[(f"OIMLR#:#(E)", 10, 20), (f"titolo{i}", 30, 40), ("#.#", 50, 60), ("TermDefinition", 60, 70)] for i in range(12)]
    assert intestazioni_ripetute(margini) == {"OIMLR#:#(E)"}
    assert intestazioni_ripetute(margini[:2]) == set()  # due pagine non bastano


def _parola(pezzi):
    chars, x = [], 0.0
    for i, p in enumerate(pezzi):
        x += 2.0 if i else 0.0
        for c in p:
            chars.append({"text": c, "x0": x, "x1": x + 5, "size": 10, "fontname": "Times"})
            x += 5
    return {"text": "".join(pezzi), "chars": chars}


def test_parole_incollate():
    assert " ".join(_dividi_parole_incollate([_parola(["property", "of", "a", "pair", "of", "variables"])])) == "property of a pair of variables"
    normale = _parola(["mass", "es"])
    assert _dividi_parole_incollate([normale]) == ["masses"]  # riga senza parole lunghissime: non si tocca


def test_legature_rilette_dalle_lettere():
    w = _parola(["veri", "cationofapairofvariables"])
    w["chars"].insert(4, {"text": "ﬁ", "x0": 20.0, "x1": 22.0, "size": 10, "fontname": "Times"})
    assert "ﬁ" not in "".join(_dividi_parole_incollate([w]))


def test_titolo_in_coda():
    assert _senza_titoli_in_coda("26) «prodotti»: prodotti che entrano.\nCAPO II\nCOMPITI DEGLI OPERATORI ECONOMICI").strip() == "26) «prodotti»: prodotti che entrano."
    assert _senza_titoli_in_coda("21) «norma»: la norma dei prodotti.\nCAPO\xa0II\nACCREDITAMENTO").strip() == "21) «norma»: la norma dei prodotti."
    assert _senza_titoli_in_coda("T.33 Performance\nThe ability of the instrument.\nCHECKING TERMS").strip().endswith("instrument.")
    intera = "3.1 EMC\nelectromagnetic compatibility of an instrument"
    assert _senza_titoli_in_coda(intera) == intera


def test_atto_ue_si_ferma_prima_del_capo():
    testo = ("Articolo 2\nDefinizioni\nAi fini del presente regolamento si intende per:\n"
             "1) «messa a disposizione sul mercato»: la fornitura di un prodotto per la distribuzione;\n"
             "2) «normativa armonizzata»: la normativa che armonizza le condizioni di commercializzazione dei prodotti.\n"
             "CAPO II\nACCREDITAMENTO\nArticolo 3\nAmbito di applicazione\nIl presente capo si applica.")
    voci = atto_ue_definizioni(testo, {})
    assert voci[-1]["testo_verbatim"].endswith("dei prodotti.")


ES = """Artículo 2. Definiciones.
n) «Especificación técnica»: documento en el que se definen los requisitos técnicos de un instrumento de medida.
ñ) «Evaluación de la conformidad»: proceso por el que se comprueba el cumplimiento de los requisitos reglamentarios.
ac) «Mensurando»: magnitud que se desea medir.
ad) «Modificación» (de un instrumento de medida): se considera modificación la intervención que sustituye partes del instrumento.
ai) «Organismo autorizado», entidad, pública o privada, designada por habilitación de una Administración Pública.
Artículo 9. Definiciones.
a) Mensurando: Magnitud particular sometida a medición.
b) Magnitud de influencia: Magnitud que no es el mensurando pero que tiene un efecto sobre el resultado.
"""


def test_spagna_lettera_enne_con_tilde_e_doppia_definizione():
    voci = definizioni_generiche(ES, {"stile": "elenco", "sezione": "Definiciones", "tieni_omonimi": True})
    termini = [v["termine"] for v in voci]
    for t in ("Evaluación de la conformidad", "Modificación", "Organismo autorizado"):
        assert t in termini
    assert termini.count("Mensurando") == 2
    assert len({v["riferimento"] for v in voci}) == len(voci)
    assert "Evaluación" not in next(v for v in voci if v["termine"] == "Especificación técnica")["testo_verbatim"]


def test_india_import_export_e_comma_seguente():
    testo = ("Definitions\nIn this Act, unless the context otherwise requires,—\n"
             "(c) “Director” means the Director of Legal Metrology appointed under section 13;\n"
             "(d) “export” with its grammatical variations and cognate expressions, means taking out of India to a place outside India;\n"
             "(e) “import” with its grammatical variations and cognate expressions, means bringing into India from a place outside India.\n"
             "(2) For the purposes of this section, nothing else applies to the instrument.\n")
    voci = {v["termine"]: v["testo_verbatim"] for v in definizioni_generiche(testo, {"stile": "virgolette", "sezione": "section 2"})}
    assert set(voci) == {"Director", "export", "import"}
    assert voci["Director"].endswith("section 13;")
    assert voci["import"].endswith("outside India.")


def test_nist_termine_tra_virgolette():
    testo = ("C\ncurrent. – The rate of the flow of electrical charge past any one point in a circuit. [3.40]\nD\n"
             "“d,” dimension division value. – The smallest increment that the device displays for any axis. [5.58]\n"
             "decimal submultiples. – Parts of a unit of weight or measure obtained by dividing. [2.20]\n")
    voci = {v["termine"]: v["testo_verbatim"] for v in glossario_alfabetico(testo, {"sezione": "Appendix D"})}
    assert voci["current"].endswith("[3.40]")
    assert "d, dimension division value" in voci


def test_glossario_senza_numeri():
    testo = ("2 Definitions\nIndicating device\nA part of the meter which displays the results.\n"
             "Test and Examination Report (in OIML called Test Report)\nA document showing the applicable tests.\n"
             "Examination\nAn activity during which the documentation is verified.\nNote: a comment.\n3 Scope\nThis guide\nThe text.")
    fonte = {"inizio": r"2 Definitions", "fine": r"(?m)^3 Scope", "sezione": "2"}
    voci = {v["termine"]: v for v in glossario_titoli(testo, fonte)}
    assert set(voci) == {"Indicating device", "Test and Examination Report", "Examination"}
    assert voci["Examination"]["testo_verbatim"] == "Examination An activity during which the documentation is verified."
    assert definizione_chiara(voci["Examination"])


class _Pagina:
    def __init__(self, chars):
        self.chars = chars

    def filter(self, tieni):
        return _Pagina([c for c in self.chars if tieni(c)])


def _lettere(testo, matrice):
    return [{"object_type": "char", "text": c, "matrix": matrice} for c in testo]


def test_scritta_di_traverso():
    dritte, storte = (1, 0, 0, 1, 0, 0), (0.7, 0.7, -0.7, 0.7, 0, 0)
    pagina = _Pagina(_lettere("measuring", dritte) + _lettere("for reference purposes only", storte))
    assert "".join(c["text"] for c in _senza_scritta_di_traverso(pagina).chars) == "measuring"
    altra = _Pagina(_lettere("measuring", dritte) + _lettere("temperature axis", storte))
    assert len(_senza_scritta_di_traverso(altra).chars) == len(altra.chars)  # le scritte dei disegni restano


def test_sudafrica_termine_seguito_dalla_lettera_a():
    testo = ("Definitions\n‘‘market surveillance inspector’’ means a market surveillance inspector appointed in terms of section 6;\n"
             "‘‘measuring instrument’’—\n(a) means any appliance by means of which a measurement may be made; and\n(b) includes any software;\n"
             "‘‘Minister’’ means the Minister of Trade and Industry;\n")
    voci = {v["termine"]: v["testo_verbatim"] for v in definizioni_generiche(testo, {"stile": "virgolette", "sezione": "section 1"})}
    assert "measuring instrument" in voci
    assert voci["market surveillance inspector"].endswith("section 6;")


def test_titolo_dopo_un_rimando_e_didascalia():
    testo = ("IV-G2.20. Units.\nThe system is recognized (see NIST Handbook 130, UPLR\nSection IV-A6. Declaration of Quantity).\n"
             "Section IV-G3. Required Declarations\nOther text.")
    assert _senza_titoli_in_coda(testo).strip().endswith("Declaration of Quantity).")
    assert _senza_titoli_in_coda("3.7 Angle α\nThe angle from the vertical.\nL\nFig. 1 Definition of the position").strip().endswith("vertical.")


def test_secondo_confronto_della_verifica():
    documento = normalizza_per_confronto("2.6.1 Amount of substance: mole\n2.6.1.1 The mole is the amount.\nPortata (Q\n2\n)\nCommercial and Law-\nEnforcement")
    for frase in ("2.6.1 Amount of substance: mole The mole is the amount.", "Portata (Q2)", "Commercial and Law-Enforcement"):
        assert solo_lettere_e_segni(normalizza_per_confronto(frase)) in solo_lettere_e_segni(documento)
    assert solo_lettere_e_segni("The mole is an amount.") not in solo_lettere_e_segni(documento)
