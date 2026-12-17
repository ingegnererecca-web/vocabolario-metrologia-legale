# Fonti caricate a mano

Alcuni siti ufficiali rifiutano i programmi automatici (risposta 403) o costruiscono la pagina solo nel navigatore.
Per queste fonti una persona può scaricare il documento ufficiale e metterlo qui con il nome `<id della fonte>.pdf`
(o `.html`), per esempio `ca-wma.pdf`, `fr-decret-2001-387.pdf`, `ch-ostrm-941-210.pdf`, `it-dlgs-22-2007.pdf`.

Al giro successivo il programma lo legge, lo archivia con l'impronta SHA-256 e lo verifica come gli altri.
Nel registro degli scaricamenti resta scritto che la copia è stata fornita a mano e da quale indirizzo ufficiale dichiara di venire.
Il controllo del contenuto (`controllo_contenuto` nel registro delle fonti) vale anche per i file caricati a mano:
un file sbagliato viene rifiutato.
