"""Stili su richiesta per le leggi di nuove nazioni: polacco «1) termine – …», messicano «I. Término: …», croato «1. Pojam je …».
I testi di prova sono copiati dalle fonti ufficiali (Dz.U. 2022 poz. 2063, LICal DOF 01-07-2020, NN 74/2014)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "strumenti"))
from estrai import definizioni_generiche, ritaglia


def _termini(testo, fonte):
    return [v["termine"] for v in definizioni_generiche(testo, fonte)]


def test_polacco_parentesi_trattino():
    testo = """Art. 4. Użyte w ustawie określenia oznaczają:
1) legalna jednostka miary – jednostkę miary, której stosowanie jest nakazane lub dozwolone przepisem prawnym;
2) wzorzec jednostki miary – przyrząd pomiarowy przeznaczony do zdefiniowania, zrealizowania, zachowania lub
odtwarzania jednostki miary albo jednej lub wielu wartości danej wielkości fizycznej i służący jako odniesienie;
9a) producent – osobę fizyczną lub prawną albo jednostkę organizacyjną nieposiadającą osobowości prawnej, która
projektuje i wytwarza przyrząd pomiarowy;
Rozdział 2
Legalne jednostki miar
"""
    fonte = {"stile": "parentesi_trattino", "sezione_intera": True}
    t = ritaglia(testo, {"da": r"Art\. 4\. Użyte w ustawie określenia oznaczają", "a": r"(?m)^Rozdział 2$"})
    voci = definizioni_generiche(t, fonte)
    assert [v["termine"] for v in voci] == ["legalna jednostka miary", "wzorzec jednostki miary", "producent"]
    assert voci[1]["testo_verbatim"].endswith("służący jako odniesienie;")
    assert "Rozdział" not in voci[2]["testo_verbatim"]


def test_messicano_romano_due_punti():
    testo = """Artículo 4. Para los efectos de la presente Ley se entiende por:
I. Acreditación: al reconocimiento emitido por una Entidad de Acreditación por la cual se
reconoce la competencia técnica y confiabilidad de las entidades.
XIV. Metrología legal: se ocupa de verificar las unidades de medida, los métodos y procedimientos de medición.
XXI. Secretaría: a la Secretaría de Economía.
Artículo 5. El Sistema Nacional de Infraestructura de la Calidad
"""
    t = ritaglia(testo, {"da": r"Artículo 4\. Para los efectos", "a": r"(?m)^Artículo 5\."})
    assert _termini(t, {"stile": "romano_due_punti", "sezione_intera": True}) == ["Acreditación", "Metrología legal", "Secretaría"]


def test_croato_elenco_je():
    testo = """Članak 3.
Pojedini pojmovi u smislu ovoga Zakona imaju sljedeće značenje:
1. Zakonsko mjeriteljstvo je dio mjeriteljstva koji se odnosi na radnje koje nastaju iz zakonskih zahtjeva.
3. Mjerni etalon je ostvarenje definicije dane veličine, s iskazanom vrijednošću veličine i mjernom nesigurnošću.
8. Mjerilo je uređaj koji se upotrebljava za mjerenja, samostalno ili s jednim ili više dopunskih uređaja.
Članak 4.
"""
    t = ritaglia(testo, {"da": r"(?m)^Članak 3\.", "a": r"(?m)^Članak 4\."})
    assert _termini(t, {"stile": "elenco_je", "sezione_intera": True}) == ["Zakonsko mjeriteljstvo", "Mjerni etalon", "Mjerilo"]


def test_stili_nuovi_non_entrano_nel_tentativo_automatico():
    # senza "stile" dichiarato dalla fonte gli stili nuovi non si provano (non devono cambiare le fonti già registrate)
    from estrai import _STILI
    assert not {"parentesi_trattino", "romano_due_punti", "elenco_je", "numero_termine_punto"} & set(_STILI)


def test_colombiano_numero_termine_punto():
    testo = """ARTÍCULO 2.2.1.7.2.1. Definiciones. Sin perjuicio de lo establecido en las decisiones andinas y las leyes, para los efectos del presente capítulo se utilizarán las siguientes definiciones:
1. Aceptación de los resultados de evaluación de la conformidad. Utilización de un resultado de evaluación de la conformidad proporcionado por otra persona o por otro organismo.
2. Acreditación. Atestación de tercera parte relativa a un organismo de evaluación de la conformidad.
6. Acuerdo de Reconocimiento Mutuo (ARM). Acuerdo entre dos o más Estados.
ARTÍCULO 2.2.1.7.3.1. Normalización.
"""
    t = ritaglia(testo, {"da": r"(?i)Definiciones\.\s+Sin perjuicio de lo establecido en las decisiones", "a": r"(?i)art[íi]culo\s+2\.2\.1\.7\.3\.1"})
    assert _termini(t, {"stile": "numero_termine_punto", "sezione_intera": True}) == [
        "Aceptación de los resultados de evaluación de la conformidad", "Acreditación", "Acuerdo de Reconocimiento Mutuo (ARM)"]


def test_colombiano_definizione_breve_chiara():
    from estrai import definizione_chiara
    testo = """74. Productor. Persona natural o jurídica que fabrica un producto en el territorio nacional.
75.
Producto
. Todo bien o servicio.
76. Proveedor de ensayos de aptitud. Organización que asume la responsabilidad de todas las tareas.
"""
    voci = [v for v in definizioni_generiche(testo, {"stile": "numero_termine_punto", "sezione_intera": True}) if definizione_chiara(v)]
    assert "Producto" in [v["termine"] for v in voci]
    # fuori da questo stile la soglia di 20 lettere resta com'era
    assert not definizione_chiara({"termine": "Producto", "testo_verbatim": "75. Producto . Todo bien o servicio."})
