"""Le definizioni degli allegati degli atti UE (MID: Allegato I e MI-001…MI-010) vengono lette."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "strumenti"))
from estrai import allegati_ue_definizioni, definizione_chiara

TESTO = """Articolo 4
Definizioni
1) «strumento di misura»: qualsiasi dispositivo o sistema con funzioni di misura di cui all'articolo 2, paragrafo 1;

ALLEGATO I


REQUISITI ESSENZIALI


Lo strumento di misura deve garantire un elevato livello di tutela metrologica.


DEFINIZIONI




Misurando


Con «misurando» si intende la quantità effettivamente sottoposta a misurazione.


Disturbo


Una grandezza d’influenza il cui valore è entro i limiti specificati nel requisito pertinente ma al di fuori delle specifiche condizioni.


REQUISITI ESSENZIALI


1.   
Errori tollerati
1.1.   In condizioni di funzionamento nominali l’errore di misurazione non deve superare il valore dell’errore massimo tollerato.

ALLEGATO III


CONTATORI DELL’ACQUA (MI-001)


Ai contatori dell’acqua si applicano i requisiti pertinenti.


DEFINIZIONI


Portata minima (Q
1
)


La portata d’acqua minima in presenza della quale il contatore dell’acqua fornisce indicazioni che soddisfano i requisiti.


Portata di transizione (Q
2
)


La portata di transizione è il valore della portata che si situa tra la portata permanente e la portata minima.


REQUISITI SPECIFICI


Condizioni di funzionamento nominali

ALLEGATO V


CONTATORI DI ENERGIA ELETTRICA ATTIVA (MI-003)


DEFINIZIONI


Un contatore di energia elettrica attiva è un dispositivo che misura l’energia elettrica attiva consumata in un circuito.


I
=
intensità della corrente elettrica che circola nel contatore;


REQUISITI SPECIFICI
"""


def test_allegati_mid():
    voci = allegati_ue_definizioni(TESTO, {})
    per_termine = {v["termine"]: v for v in voci}
    assert set(per_termine) == {"Misurando", "Disturbo", "Portata minima (Q1)", "Portata di transizione (Q2)", "contatore di energia elettrica attiva"}
    assert per_termine["Misurando"]["riferimento"] == "Allegato I, Definizioni"
    assert per_termine["Portata minima (Q1)"]["riferimento"] == "Allegato III (MI-001), Definizioni"
    assert per_termine["Portata minima (Q1)"]["testo_verbatim"].startswith("Portata minima (Q1) La portata d’acqua minima")
    assert per_termine["Portata di transizione (Q2)"]["testo_verbatim"].endswith("la portata minima.")
    assert per_termine["contatore di energia elettrica attiva"]["riferimento"] == "Allegato V (MI-003), Definizioni"
    # i requisiti e i simboli (I = ...) non diventano definizioni
    assert all(definizione_chiara(v) for v in voci)
    assert not any("Errori tollerati" in v["termine"] or v["termine"] == "I" for v in voci)
