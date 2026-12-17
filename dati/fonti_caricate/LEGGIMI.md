# Fonti caricate a mano

Alcuni siti ufficiali rifiutano i programmi automatici (risposta 403) o costruiscono la pagina solo nel navigatore.
Per queste fonti una persona può scaricare il documento ufficiale e metterlo qui con il nome `<id della fonte>.pdf`
(o `.html`), per esempio `ca-wma.pdf`, `fr-decret-2001-387.pdf`, `ch-ostrm-941-210.pdf`, `it-dlgs-22-2007.pdf`.

Al giro successivo il programma lo legge, lo archivia con l'impronta SHA-256 e lo verifica come gli altri.
Nel registro degli scaricamenti resta scritto che la copia è stata fornita a mano e da quale indirizzo ufficiale dichiara di venire.
Il controllo del contenuto (`controllo_contenuto` nel registro delle fonti) vale anche per i file caricati a mano:
un file sbagliato viene rifiutato.

## ca-wma.pdf (17/12/2026)
PDF ufficiale https://laws-lois.justice.gc.ca/PDF/W-6.pdf (Weights and Measures Act, R.S.C. 1985, c. W-6, codificazione bilingue
"Current to November 29, 2026", ultima modifica 20 novembre 2026), scaricato da Maurizio con il suo navigatore il 17/12/2026 e caricato qui.
Il programma legge la colonna inglese (colonne 2, lingue en/fr), toglie intestazioni e piè di pagina e ricuce le parole spezzate a fine riga.
Le 12 definizioni della sezione 2 coincidono parola per parola con quelle lette prima dalla pagina FullText.html (ca-wma.txt, ora tolto).

## Francia (17/12/2026)
- `fr-decret-2001-387.html` e `fr-arrete-2001-12-31.html`: testo consolidato di Légifrance (JORFTEXT000000579193 e JORFTEXT000000776201, versione in vigore al 17/12/2026), copiato dal navigatore perché Légifrance rifiuta i programmi e i PDF del Ministero non esistono più. Il file contiene il testo della pagina dentro `<pre>`, con l'indirizzo di origine nel `<meta name="source">`.

## Germania (18/12/2026)
- `de-messeg.pdf` e `de-messev.pdf`: i PDF ufficiali di www.gesetze-im-internet.de (MessEG.pdf e MessEV.pdf) già scaricati e archiviati dal programma il 17/12/2026 (release archivio). Il sito a volte non risponde dai server di GitHub (timeout nel giro delle 22:07 UTC): con la copia qui dentro la lettura non dipende più dalla rete.
