import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "strumenti"))
import rete  # noqa: E402

DEFINIZIONI = [
    ("weighing instrument", "measuring instrument that serves to determine the mass of a body by using the action of gravity on this body"),
    ("verification scale interval", "value, expressed in units of mass, used for the classification and verification of an instrument"),
    ("distributore", "una persona fisica o giuridica nella catena di fornitura, diversa dal fabbricante o dall'importatore, che mette a disposizione sul mercato uno strumento"),
    ("richiamo", "qualsiasi misura volta a ottenere la restituzione di uno strumento già messo a disposizione dell'utilizzatore finale"),
    ("measurand", "quantity intended to be measured"),
    ("calibration", "operation that, under specified conditions, establishes a relation between the quantity values provided by measurement standards and corresponding indications"),
    ("norma armonizzata", "una norma armonizzata quale definita all'articolo 2, punto 1, lettera c, del regolamento (UE) n. 1025/2012"),
    ("prepackage", "combination of a product and the individual package in which it is prepacked"),
]
REQUISITI = [
    ("A drawing shall indicate the position of the tanks", "in the vessel and, for each tank, the reference height and the gauge hatch."),
    ("The tests shall be performed at the following temperatures:", "20 °C, 40 °C and -10 °C. The instrument shall be switched on for 30 min before each test."),
    ("Il fabbricante deve conservare la documentazione tecnica", "per dieci anni dalla data in cui lo strumento è stato immesso sul mercato."),
    ("Initial verification comprises:", "a) an examination of the documents; b) tests at three loads; c) a check of the markings."),
    ("Maximum permissible errors on initial verification are", "given in Table 3 for loads between zero and maximum capacity."),
    ("If the instrument is equipped with a printing device,", "the printed values shall agree with the displayed values within one scale interval."),
    ("The applicant shall submit two samples", "of the instrument together with the operating manual and the test report."),
    ("Samples of all intended printouts.", "The documentation shall also include drawings and a description of the software."),
]


def _esempi(n=12):
    esempi = []
    for k in range(n):
        for t, d in DEFINIZIONI:
            esempi.append((t, d + (" " * k), 1.0, 1.0))
        for t, d in REQUISITI:
            esempi.append((t, d + (" " * k), 0.0, 1.0))
    return esempi


def test_impara_a_distinguere_definizioni_e_requisiti():
    r, esito = rete.addestra(_esempi(), giri=8)
    assert esito["accuratezza_prova"] >= 0.9
    assert r.voto("measuring instrument", "device used for making measurements, alone or in conjunction with supplementary devices") > 0.5
    assert r.voto("The instrument shall be installed", "in such a manner that there is sufficient space for maintenance and reading.") < 0.5


def test_pesi_si_salvano_e_si_ricaricano(tmp_path):
    r, _ = rete.addestra(_esempi(4), giri=3)
    p = tmp_path / "pesi.npz"
    r.salva(p)
    r2 = rete.Rete.carica(p)
    t, d = DEFINIZIONI[0]
    assert abs(r.voto(t, d) - r2.voto(t, d)) < 0.02


def test_candidati_generici_trovano_voci_numerate_e_lettere():
    testo = ("T.1.1 Weighing instrument\nMeasuring instrument that serves to determine the mass of a body.\n"
             "T.1.2 Non-automatic weighing instrument\nInstrument that requires the intervention of an operator.\n"
             "4.10 A calibration data plate shall be fixed on each tank near the gauge hatch.\nIt shall bear the tank number and the calibration date.\n"
             "Art. 2\n1. Ai fini del presente decreto si intende per:\n"
             "a) «strumento di misura», qualsiasi dispositivo destinato a misurare;\n"
             "b) \"sottounità\": un dispositivo hardware che funziona in modo indipendente;\n")
    c = rete.candidati_generici(testo)
    termini = [x["termine"] for x in c]
    assert "Weighing instrument" in termini
    assert "strumento di misura" in termini
    assert "sottounità" in termini
    assert any(x["termine"].startswith("A calibration data plate") for x in c)
    assert all(len(x["testo"]) >= 15 for x in c)


def test_le_correzioni_delle_persone_pesano_di_piu(tmp_path, monkeypatch):
    monkeypatch.setattr(rete, "CORREZIONI", tmp_path / "correzioni.jsonl")
    monkeypatch.setattr(rete, "CANDIDATI", tmp_path / "candidati")
    (tmp_path / "candidati").mkdir()
    monkeypatch.setattr(rete, "carica_fonti", lambda: {})
    (tmp_path / "correzioni.jsonl").write_text(
        '{"esito": "giusta", "termine": "misurando", "testo": "grandezza che si intende misurare", "autore": "prova"}\n'
        '{"esito": "sbagliata", "termine": "Il fabbricante deve", "testo": "conservare la documentazione", "autore": "prova"}\n', encoding="utf-8")
    es = rete.raccogli_esempi()
    assert len(es) == 2
    assert all(p == 8.0 for _, _, _, p in es)
    assert {a for _, _, a, _ in es} == {0.0, 1.0}
