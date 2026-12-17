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
