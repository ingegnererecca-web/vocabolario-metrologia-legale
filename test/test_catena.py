"""Prove automatiche della catena: estrazione -> schede -> verifica -> sito.

Usano un documento FINTO, scritto qui sotto, solo per provare il codice.
Non sono definizioni vere e non finiscono mai nel vocabolario.
"""
import json
import sys
from pathlib import Path

import pytest

RADICE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RADICE / "strumenti"))

import comune  # noqa: E402
import estrai  # noqa: E402
import verifica  # noqa: E402

DOCUMENTO_FINTO = """
Articolo 3
Oggetto
Testo che non c'entra.
Articolo 4
Definizioni
Ai fini della presente direttiva si applicano le seguenti definizioni:
1) «strumento di prova»: dispositivo finto usato
solo per provare il programma;
2) «seconda voce»: altra voce finta, con «virgolette» dentro;
Articolo 5
Altro
"""


@pytest.fixture
def ambiente(tmp_path, monkeypatch):
    """Sposta tutte le cartelle dei dati in una cartella temporanea."""
    dati = tmp_path / "dati"
    for modulo in (comune, estrai, verifica):
        for nome, valore in {
            "DATI": dati, "TERMINI": dati / "termini", "CANDIDATI": dati / "candidati",
            "CACHE": dati / "cache", "FONTI_FILE": dati / "fonti.json",
            "REGISTRO_SCARICAMENTI": dati / "cache" / "registro_scaricamenti.json",
        }.items():
            if hasattr(modulo, nome):
                monkeypatch.setattr(modulo, nome, valore)
    (dati / "cache").mkdir(parents=True)
    (dati / "termini").mkdir()
    fonti = {"ordine_precedenza": ["legge_it", "ue"], "fonti": [{
        "id": "prova-ue", "ente": "Ente di prova", "titolo": "Documento finto", "edizione": "2026",
        "categoria": "ue", "lingua_originale": "it", "testo_ufficiale_italiano": True,
        "url": "https://esempio.invalid/doc", "formato": "html", "estrattore": "atto_ue_definizioni",
        "diritti": "libero", "in_vigore": True}]}
    (dati / "fonti.json").write_text(json.dumps(fonti), encoding="utf-8")
    (dati / "cache" / "prova-ue.txt").write_text(DOCUMENTO_FINTO, encoding="utf-8")
    comune.scrivi_json(dati / "cache" / "registro_scaricamenti.json",
                       {"prova-ue": {"ok": True, "sha256": "abc", "url": "https://esempio.invalid/doc"}})
    return dati


def test_estrazione_copia_il_testo_senza_cambiarlo(ambiente):
    voci = estrai.atto_ue_definizioni(DOCUMENTO_FINTO, {})
    assert [v["termine"] for v in voci] == ["strumento di prova", "seconda voce"]
    assert voci[0]["testo_verbatim"] == "1) «strumento di prova»: dispositivo finto usato solo per provare il programma;"
    assert voci[0]["riferimento"] == "Articolo 4, punto 1"


def test_catena_completa_verifica_e_poi_boccia_se_il_testo_cambia(ambiente):
    estrai.estrai_tutto()
    estrai.unisci_candidati()
    scheda = ambiente / "termini" / "strumento-di-prova.json"
    assert scheda.exists()
    assert verifica.main() == 0
    s = comune.leggi_json(scheda)
    assert s["definizioni"][0]["stato"] == "verificato"
    assert s["significato_semplice"]["testo"] is None  # la redazione non è mai scritta dal programma

    # Qualcuno cambia una parola della definizione: la verifica deve bocciarla (regola 4)
    s["definizioni"][0]["testo_verbatim"] = s["definizioni"][0]["testo_verbatim"].replace("finto", "vero")
    comune.scrivi_json(scheda, s)
    verifica.main()
    s = comune.leggi_json(scheda)
    assert s["definizioni"][0]["stato"] == "da verificare"
    assert "non trovato" in s["definizioni"][0]["verifica"]["motivo"]


def test_fonte_non_scaricata_resta_da_verificare(ambiente):
    estrai.estrai_tutto()
    estrai.unisci_candidati()
    comune.scrivi_json(ambiente / "cache" / "registro_scaricamenti.json",
                       {"prova-ue": {"ok": False, "errore": "HTTP 404"}})
    verifica.main()
    s = comune.leggi_json(ambiente / "termini" / "strumento-di-prova.json")
    assert s["definizioni"][0]["stato"] == "da verificare"
    assert "404" in s["definizioni"][0]["verifica"]["motivo"]


def test_spiegazione_senza_etichetta_e_un_errore(ambiente):
    estrai.estrai_tutto()
    estrai.unisci_candidati()
    p = ambiente / "termini" / "strumento-di-prova.json"
    s = comune.leggi_json(p)
    s["significato_semplice"] = {"testo": "spiegazione", "etichetta": "definizione"}
    comune.scrivi_json(p, s)
    assert verifica.main() == 1


def test_normalizzazione_non_tocca_le_parole():
    a = "errore massi-\nmo   tollerato ﬁne"
    assert comune.normalizza_per_confronto(a) == "errore massimo tollerato fine"
    assert comune.slug("Errore massimo tollerato (EMT)") == "errore-massimo-tollerato-emt"


def test_incongruenze_distingue_uguale_parziale_diversa():
    import incongruenze
    a = "dispositivo utilizzato per fare misurazioni, da solo o insieme a dispositivi supplementari"
    assert incongruenze.confronta(a, a)["esito"] == "uguale"
    b = "dispositivo o sistema con una funzione di misura di cui all'articolo 2, paragrafo 1"
    assert incongruenze.confronta(a, b)["esito"] in ("diversa", "parziale")
    c = "attività di controllo metrologico legale per verificare il rispetto delle leggi"
    assert incongruenze.confronta(a, c)["esito"] == "diversa"


VOCABOLARIO_FINTO = """
[[PAGINA 10]]
0.05
maximum permissible measurement error
maximum permissible error
limit of error
extreme value of measurement error, with
respect to a known reference quantity value
Note 1 Usually the term is used in plural.
0.06
intrinsic error
error of indication, determined under reference
conditions
2.39 (6.11)
calibration
operation that, under specified conditions, in a first
step, establishes a relation
NOTE 1 A calibration may be expressed.
[[COLONNA DESTRA]]
0.05
erreur maximale tolérée
valeur extrême de l'erreur de mesure
"""


def test_vocabolario_numerato_legge_solo_la_prima_colonna():
    voci = estrai.vocabolario_numerato(VOCABOLARIO_FINTO, {})
    assert [v["numero"] for v in voci] == ["0.05", "0.06", "2.39"]
    assert voci[0]["termine"] == "maximum permissible measurement error"
    assert voci[0]["testo_verbatim"].startswith("0.05 maximum permissible measurement error maximum permissible error limit of error extreme value")
    assert "Note 1" not in voci[0]["testo_verbatim"]
    assert voci[0]["pagina"] == 10
    assert voci[2]["termine"] == "calibration" and "NOTE" not in voci[2]["testo_verbatim"]


GAZZETTA_FINTA = """
Art. 1.
Oggetto
1. Testo finto.
Art. 2.
Definizioni
1. Ai fini del presente decreto si intende per:
a) «strumento finto»: apparecchio
immaginario usato nelle prove;
b) «organismo finto»: ente immaginario;
Art. 3.
Altro
"""


def test_atto_italiano_con_punto_dopo_il_numero():
    voci = estrai.atto_it_definizioni(GAZZETTA_FINTA, {})
    assert [v["termine"] for v in voci] == ["strumento finto", "organismo finto"]
    assert voci[0]["testo_verbatim"] == "a) «strumento finto»: apparecchio immaginario usato nelle prove;"
    assert voci[0]["riferimento"] == "Art. 2, lettera a)"


def test_ritaglio_prende_il_testo_dell_atto_e_non_l_indice():
    gu = ("INDICE\nDECRETO 21 aprile 2017, n. 93.\nRegolamento ... Pag. 19\n"
          "DECRETO LEGISLATIVO 25 maggio 2017, n. 92.\nArt. 1.\nDefinizioni\na) «cliente»: finto;\n"
          "DECRETO 21 aprile 2017 , n. 93 .\nRegolamento\nArt. 1.\nDefinizioni\na) «organismo»: finto;\n"
          "DECRETO 22 maggio 2017, n. 94.\nAltro atto\n")
    rit = {"da": r"DECRETO\s+21\s+aprile\s+2017\s*,?\s*n\.\s*93\b",
           "a": r"(?m)^\s*(DECRETO LEGISLATIVO|DECRETO|LEGGE)\s+\d{1,2}\s+\w+\s+2017\s*,?\s*n\.\s*(?!93\b)\d+"}
    pezzo = estrai.ritaglia(gu, rit)
    assert "organismo" in pezzo and "cliente" not in pezzo and "Altro atto" not in pezzo
    assert estrai.ritaglia("niente", rit) is None


RACCOMANDAZIONE_FINTA = """
1 Scope
This Recommendation is fake.
2 Terminology
T.1
fake instrument
instrument that exists only in this test and
measures nothing
T.1.1
fake error
difference between two imaginary values
Note 1 Imaginary note.
3 Metrological requirements
3.1
Something that is not a definition at all.
"""


def test_terminologia_oiml_legge_solo_la_sezione_di_terminologia():
    voci = estrai.terminologia_oiml(RACCOMANDAZIONE_FINTA, {})
    assert [v["numero"] for v in voci] == ["T.1", "T.1.1"]
    assert voci[0]["termine"] == "fake instrument"
    assert voci[1]["testo_verbatim"] == "T.1.1 fake error difference between two imaginary values"


def test_atto_ue_con_numero_a_capo_e_articolo_r1():
    testo = "Articolo R1\nDefinizioni\nAi fini del presente atto si intende per:\n1)\n«messa a disposizione»: fornitura finta;\n2)\n«fabbricante»: persona finta;\nArticolo R2\nAltro\n"
    voci = estrai.atto_ue_definizioni(testo, {})
    assert [v["termine"] for v in voci] == ["messa a disposizione", "fabbricante"]
    assert voci[0]["riferimento"] == "Articolo R1, punto 1"


def test_incongruenze_riconosce_il_rimando():
    import incongruenze
    a = "15) «accreditamento»: accreditamento quale definito all'articolo 2, punto 10, del regolamento (CE) n. 765/2008;"
    b = "10) «accreditamento»: attestazione da parte di un organismo nazionale di accreditamento che certifica che un determinato organismo soddisfa i criteri"
    assert incongruenze.confronta(a, b)["esito"] == "rimando"
