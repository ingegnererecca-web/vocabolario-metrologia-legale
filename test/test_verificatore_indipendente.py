import ast
import hashlib
import json
import sys
from pathlib import Path

RADICE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RADICE / "strumenti"))
import verificatore_indipendente as vi
from alleggerisci import alleggerisci

HTML = "<html><meta charset=utf-8><p>3) «taratura»: operazione che stabilisce una relazione tra i valori.</p><p>4) «errore»: differenza.</p></html>".encode()


def _scheda(testo, **altro):
    r = {"testo": "x", "etichetta": "spiegazione della redazione"}
    return {"id": "taratura", "termine": "taratura", "significato_semplice": r, "scopo": r, "importanza": r,
            "esempi": {"voci": ["x"], "etichetta": "spiegazione della redazione"},
            "definizioni": [{"fonte_id": "f1", "riferimento": "voce 3.1", "lingua": "it", "testo_verbatim": testo}], **altro}


def _giro(tmp_path, scheda, impronta=None, pagina=""):
    (tmp_path / "f1.html").write_bytes(HTML)
    archivio = {"f1": {"formato": "html", "sha256": impronta or hashlib.sha256(HTML).hexdigest(), "url_prova": "https://esempio.it/f1.html"}}
    return vi.verifica({"schede": [scheda], "fonti": {"f1": {"url": "https://esempio.it"}}}, archivio, tmp_path, pagina)


def test_non_usa_gli_altri_moduli():
    albero = ast.parse((RADICE / "strumenti/verificatore_indipendente.py").read_text("utf-8"))
    importati = {n.name.split(".")[0] for x in ast.walk(albero) if isinstance(x, ast.Import) for n in x.names}
    importati |= {x.module.split(".")[0] for x in ast.walk(albero) if isinstance(x, ast.ImportFrom)}
    assert importati <= set(sys.stdlib_module_names)


def test_scheda_giusta(tmp_path):
    r = _giro(tmp_path, _scheda("3) «taratura»: operazione che stabilisce una relazione tra i valori."))
    assert r["confronto_parola_per_parola"] == {"identica": 1} and r["problemi"] == []


def test_una_parola_cambiata_si_vede(tmp_path):
    r = _giro(tmp_path, _scheda("«regolazione»: operazione svolta per avere valori prescritti dal fabbricante"))
    assert r["problemi_per_tipo"] == {"parole_diverse": 1}


def test_impronta_sbagliata(tmp_path):
    r = _giro(tmp_path, _scheda("operazione che stabilisce una relazione"), impronta="0" * 64)
    assert r["problemi_per_tipo"] == {"impronta_sbagliata": 1}


def test_manca_l_etichetta_della_traduzione(tmp_path):
    s = _scheda("operazione che stabilisce una relazione")
    s["definizioni"][0].update(lingua="en", traduzione_italiana={"testo": "x", "etichetta": "traduzione"})
    assert _giro(tmp_path, s)["problemi_per_tipo"] == {"etichetta_mancante": 1}


def test_difetti_del_testo():
    assert vi._PULIZIA["simboli_illeggibili"].search("which cannot: (cid:131) display")
    assert vi._PULIZIA["intestazione_di_pagina"].search("the measurand OIMLR 125: 1998 (E) or")
    assert vi._PULIZIA["titolo_in_coda"].search("dei prodotti. CAPO II ACCREDITAMENTO")
    assert vi.voce_seguente("3.4 error difference between two values of a quantity. 3.5 bias systematic part", "voce 3.4")
    assert not vi.voce_seguente("3.4 error difference between two values, see 3.5 of the Guide", "voce 3.4")
    assert vi.parole_incollate("scope ofthe act", ["scope of the act"], {"scope", "of", "the", "act"}) == ["of|the"]


def test_parole_vietate_nella_pagina():
    assert vi.parole_vietate_pagina("<p>Scritto con Claude, vedi GitHub</p>") == ["claude", "github"]
    assert vi.parole_vietate_pagina('<a href="https://github.com/x/y">prova</a>') == []


def test_pagina_vera_senza_parole_vietate():
    assert vi.parole_vietate_pagina((RADICE / "sito/index.html").read_text("utf-8")) == []


def test_i_file_leggeri_non_perdono_testo():
    s = _scheda("operazione", incongruenze_rilevate={"confronti": [{"esito": "diverso", "a": "f1", "b": "f2"}, {"esito": "uguale"}]}, storico=[1])
    s["definizioni"][0].update(citazione="Breve citazione", ritaglio={"img": "x.jpg"}, estratto_fonte={"prima": "a", "definizione": "b", "dopo": "c"})
    v = {"generato_il": "2026-12-22", "fonti": {"f1": {"url": "https://esempio.it", "diritti": "x"}}, "schede": [s], "novita": list(range(30))}
    leggero, confronti = alleggerisci(json.loads(json.dumps(v)))
    x = leggero["schede"][0]
    assert x["definizioni"][0]["testo_verbatim"] == "operazione" and x["significato_semplice"] == s["significato_semplice"]
    assert leggero["fonti"]["f1"]["citazione"] == "Breve citazione"
    assert x["confronti"] == {"quanti": 2, "diversi": 1} and len(confronti["taratura"]) == 2
    assert "storico" not in x and len(leggero["novita"]) == 10
