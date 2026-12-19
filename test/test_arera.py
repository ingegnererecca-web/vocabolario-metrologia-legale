"""Testi integrati e delibere ARERA (richiesta di Maurizio del 19/12/2026).
I testi di prova sono copiati dalle fonti ufficiali: TIME 2024-2027 (testo in vigore dal 1° gennaio 2026),
TIVG (valido dal 1° ottobre 2026), RQDG 2020-2025 (569/2019/R/gas), TIQC (199/2026/R/eel), 631/2013/R/gas."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "strumenti"))
from estrai import arera_definizioni, definizione_chiara


def _voci(testo):
    return {v["termine"]: v for v in arera_definizioni(testo, {}) if definizione_chiara(v)}


def test_time_lettera_due_punti_senza_numero_di_articolo():
    # nel PDF del TIME la riga del titolo è solo "Definizioni": il numero dell'articolo viene dal primo comma
    testo = """Titolo I – DEFINIZIONI E PRINCIPI GENERALI
Definizioni
1.1 Ai fini del presente provvedimento vengono utilizzati i seguenti acronimi:
a) GSE: il Gestore dei Servizi Energetici S.p.A.;
l) TIV è il Testo Integrato Vendita, Allegato A alla deliberazione dell’Autorità 4
agosto 2023, 362/2023/R/eel.
1.2 Ai fini del presente provvedimento si applicano le definizioni di cui al TIT, al
TISSPC, al TISDC, al TICA, al TIC, al TIS, al TIUC e al TIV, nonché le definizioni
eventualmente sostitutive delle predette formulate come segue:
g) dati di misura: le misure elettriche elaborate e validate da un soggetto
abilitato;
j) gestore del sistema di trasmissione: la società Terna;
t) operazioni di installazione e manutenzione delle apparecchiature di
misura: le operazioni finalizzate a garantire la disponibilità e il buon
funzionamento delle apparecchiature di misura;
2.1 Il presente provvedimento disciplina l’attività di misura elettrica.
"""
    v = _voci(testo)
    assert v["dati di misura"]["testo_verbatim"] == "g) dati di misura: le misure elettriche elaborate e validate da un soggetto abilitato;"
    assert v["dati di misura"]["riferimento"] == "Articolo 1, comma 1.2, lettera g)"
    assert "operazioni di installazione e manutenzione delle apparecchiature di misura" in v
    assert "2.1" not in v["operazioni di installazione e manutenzione delle apparecchiature di misura"]["testo_verbatim"]
    assert "gestore del sistema di trasmissione" in v  # breve ma chiara
    assert "TIV" not in v  # rimando a un altro atto, non un termine


def test_tivg_pallino_e_rimandi_esclusi():
    testo = """Articolo 1
Definizioni
1.1 Ai fini dell’interpretazione e dell’applicazione delle disposizioni contenute nel
presente Testo integrato valgono le seguenti definizioni:
• dato di misura è l’esito dell’attività di validazione;
• rilevazione è l’attività che comprende la raccolta e la validazione delle
misure;
• legge 129/10 è la legge 13 agosto 2010, n. 129;
• deliberazione n. 22/04 è la deliberazione dell’Autorità 26 febbraio 2004, n. 22;
Articolo 2
Ambito di applicazione
"""
    v = _voci(testo)
    assert list(v) == ["dato di misura", "rilevazione"]
    assert v["rilevazione"]["testo_verbatim"] == "• rilevazione è l’attività che comprende la raccolta e la validazione delle misure;"
    assert v["dato di misura"]["riferimento"] == 'Articolo 1, comma 1.1, voce "dato di misura"'


def test_rqdg_tiqc_virgolette():
    testo = """Articolo 1
Definizioni
1.1 Ai fini della presente Parte I si applicano le seguenti definizioni:
• “alta pressione” (AP) è la pressione relativa del gas superiore a 5 bar;
• “gruppo di misura”, o misuratore, è la parte dell’impianto di alimentazione
del cliente finale che serve per l’intercettazione, per la misura del gas;
• “dispersione di classe A1” è la dispersione di massima pericolosità che a giudizio dell’impresa
distributrice richiede un intervento immediato;
• “riattivazione della fornitura a seguito di sospensione su disposizione delle
Autorità competenti o per situazione di pericolo” è il ripristino
dell’alimentazione del punto di riconsegna;
Articolo 2
Ambito di applicazione
2.1 Il presente articolo …
"""
    v = _voci(testo)
    assert set(v) == {"alta pressione", "gruppo di misura", "dispersione di classe A1",
                      "riattivazione della fornitura a seguito di sospensione su disposizione delle Autorità competenti o per situazione di pericolo"}
    assert v["gruppo di misura"]["testo_verbatim"].startswith("• “gruppo di misura”, o misuratore, è la parte")


def test_tiqc_lettera_virgolette_con_due_punti():
    testo = """Articolo 2
Definizioni
2.1 Ai fini del presente provvedimento, si applicano le seguenti definizioni:
q) “data di messa a disposizione” è:
- per le comunicazioni trasmesse per via telematica, la data di inserimento nel sistema;
vv) “verifica del gruppo di misura” è l’accertamento del corretto funzionamento del gruppo di misura;
Articolo 3
Ambito di applicazione
"""
    v = _voci(testo)
    assert v["verifica del gruppo di misura"]["riferimento"] == "Articolo 2, comma 2.1, lettera vv)"
    assert v["data di messa a disposizione"]["testo_verbatim"].startswith("q) “data di messa a disposizione” è: - per le comunicazioni")


def test_631_breve_chiara():
    testo = """Articolo 1
Definizioni
1.1 Ai fini dell’interpretazione si applicano le definizioni:
• condizione standard di pressione è la pressione assoluta di 1,01325 bar;
• condizione standard di temperatura è la temperatura di 15°C;
Articolo 2
"""
    v = _voci(testo)
    assert set(v) == {"condizione standard di pressione", "condizione standard di temperatura"}


def test_tivg_termine_seguito_da_e_virgola():
    # «• componente CMP i è, per ciascun ambito…»: dopo "è" viene una virgola
    testo = """Articolo 1
Definizioni
1.1 Ai fini del presente provvedimento si applicano le seguenti definizioni:
• cliente finale è il consumatore che acquista gas per uso proprio;
• componente CMP i è, per ciascun ambito gas diversi, la componente, espressa in euro/GJ, a copertura dei costi di approvvigionamento e di altri costi relativi alla fornitura di gas diversi;
Articolo 2
"""
    v = _voci(testo)
    assert "componente CMP i" in v
    assert v["cliente finale"]["testo_verbatim"] == "• cliente finale è il consumatore che acquista gas per uso proprio;"


def test_tiqc_lettera_senza_virgoletta_di_apertura():
    # nel TIQC la voce yy) non ha la virgoletta d'apertura: non deve finire dentro la voce xx)
    testo = """Articolo 2
Definizioni
2.1 Ai fini del presente provvedimento, si applicano le seguenti definizioni:
xx) “voltura” è, in relazione al singolo punto di prelievo, la cessazione del contratto di trasporto con un cliente e la contestuale stipula del contratto con un nuovo cliente, senza disalimentazione del punto di prelievo stesso;
yy) conferma della richiesta della verifica dei distacchi settimanali dell’impianto di produzione” è l’accettazione da parte del cliente finale o del produttore degli oneri previsti dal presente provvedimento.
TITOLO 2 – INDICATORI DI QUALITÀ COMMERCIALE
"""
    v = _voci(testo)
    assert v["voltura"]["testo_verbatim"].endswith("senza disalimentazione del punto di prelievo stesso;")
    assert v["conferma della richiesta della verifica dei distacchi settimanali dell’impianto di produzione"]["riferimento"] == "Articolo 2, comma 2.1, lettera yy)"
