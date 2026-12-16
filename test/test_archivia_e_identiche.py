import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "strumenti"))
import archivia  # noqa: E402
import costruisci_sito  # noqa: E402


def test_archivio_carica_solo_documenti_nuovi_o_cambiati(tmp_path):
    cache = tmp_path / "cache"; cache.mkdir()
    (cache / "a.pdf").write_bytes(b"%PDF-a"); (cache / "b.html").write_bytes(b"<b>")
    reg = tmp_path / "reg.json"; arc = tmp_path / "arc.json"
    archivia.scrivi_json(reg, {"a": {"ok": True, "sha256": "1", "formato": "pdf", "quando": "2026-12-16T10:00:00"},
                               "b": {"ok": True, "sha256": "2", "formato": "html"}, "c": {"ok": False}})
    da = archivia.prepara("archivio-1", arc, reg, cache)
    assert sorted(Path(x).name for x in da) == ["a.pdf", "b.html"]
    assert archivia.conferma("archivio-1", arc) == 2
    a = archivia.leggi_json(arc)
    assert a["a"]["url_prova"].endswith("/releases/download/archivio-1/a.pdf") and a["a"]["caricato"]
    # secondo giro: 'a' uguale (non si ricarica), 'b' cambiato (si ricarica con il tag nuovo, ricordando il precedente)
    archivia.scrivi_json(reg, {"a": {"ok": True, "sha256": "1", "formato": "pdf"}, "b": {"ok": True, "sha256": "3", "formato": "html"}})
    da2 = archivia.prepara("archivio-2", arc, reg, cache)
    assert [Path(x).name for x in da2] == ["b.html"]
    a = archivia.leggi_json(arc)
    assert a["a"]["tag"] == "archivio-1" and a["b"]["tag"] == "archivio-2" and a["b"]["precedente"]["sha256"] == "2"


def test_testi_identici_di_fonti_diverse_si_raggruppano():
    t = "Accidental breakdown and maladjustment: failure or maladjustment of a measuring instrument caused by an external event"
    defs = [{"fonte_id": "oiml-r051-1", "riferimento": "voce 3.2.2", "testo_verbatim": t, "stato": "verificato"},
            {"fonte_id": "oiml-r107-1", "riferimento": "voce 3.2.2", "testo_verbatim": t + " ", "stato": "verificato"},
            {"fonte_id": "oiml-r134-1", "riferimento": "voce 2.9", "testo_verbatim": "Another text that is long enough to count", "stato": "da verificare"}]
    out = costruisci_sito.raggruppa_identiche(defs)
    assert len(out) == 2
    assert [x["fonte_id"] for x in out[0]["fonti_identiche"]] == ["oiml-r107-1"]
    assert "fonti_identiche" not in out[1]


def test_prepara_trova_il_file_html_anche_senza_formato_nel_registro(tmp_path):
    import json
    from archivia import prepara
    cache = tmp_path / "cache"; cache.mkdir()
    (cache / "ue-x.html").write_bytes(b"<html>atto</html>")
    reg = tmp_path / "reg.json"; reg.write_text(json.dumps({"ue-x": {"ok": True, "sha256": "abc", "quando": "2026-12-16T10:00:00+00:00"}}))
    arch = tmp_path / "arch.json"
    da_caricare = prepara("archivio-test", archivio_file=arch, registro_file=reg, cache=cache)
    assert da_caricare == [str(cache / "ue-x.html")]
    assert json.loads(arch.read_text())["ue-x"]["formato"] == "html"
