import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "strumenti"))
from bs4 import BeautifulSoup
import scopri_fonti


def test_welmec_ultima_edizione_inglese(monkeypatch):
    html = """<a href="/welmec/documents/guides/8.1/2020/WELMEC_Guide_8.1_v2020.pdf">Guide No. 8.1, Version 2020 (English)</a>
    <a href="/welmec/documents/guides/8.1/2006/WELMEC_Guide_8.1_issue_1_2006.pdf">Guide No. 8.1, Version 2006 (English)</a>
    <a href="/welmec/documents/guides/2.2/WELMEC_Guide_2.2_v2007_Issue_3_FR.pdf">Guide No. 2.2, Version 2007, Issue 3 (French translation)</a>
    <a href="/welmec/documents/guides/6.1/WELMEC_Guide_6.1_Definition_of_Terms_v2_2019.pdf">Guide No. 6.1, Version 2019, Issue 2 (English)</a>"""
    monkeypatch.setattr(scopri_fonti, "pagina", lambda url: BeautifulSoup(html, "html.parser") if "guides-and-publications" in url else None)
    trovate = scopri_fonti.scopri_welmec()
    assert [(f["id"], f["edizione"]) for f in trovate] == [("welmec-guida-6-1", "2019"), ("welmec-guida-8-1", "2020")]
    assert trovate[1]["url"].endswith("WELMEC_Guide_8.1_v2020.pdf")
