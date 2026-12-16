"""Scrive in dati/diagnostica/ un assaggio di ogni testo scaricato, per mettere a punto gli estrattori.

Uso:  python strumenti/diagnostica.py
Per ogni fonte: i primi 12 000 caratteri e, se presenti, 3 000 caratteri attorno ad alcune voci chiave.
Serve solo a chi sviluppa il programma; non è parte del vocabolario.
"""
import re
from comune import DATI, carica_fonti, file_testo
from estrai import ritaglia, _sezioni_definizioni

CHIAVI = ["0.05", "2.01", "2.09", "Articolo 4", "Art. 4", "Art. 2", "Art. 2.", "Definizioni", "2.39", "2.26", "DECRETO 21 aprile 2017", "DECRETO LEGISLATIVO 19 maggio 2016"]


def main():
    out = DATI / "diagnostica"
    out.mkdir(parents=True, exist_ok=True)
    for idf in carica_fonti():
        f = file_testo(idf)
        if not f.exists():
            continue
        t = f.read_text(encoding="utf-8")
        pezzi = [f"### LUNGHEZZA {len(t)} caratteri\n### INIZIO\n{t[:12000]}"]
        for k in CHIAVI:
            m = re.search(r"(?m)^\s*" + re.escape(k) + r"\b", t)
            if m:
                pezzi.append(f"\n### ATTORNO A '{k}' (pos {m.start()})\n{t[max(0, m.start()-300):m.start()+2700]}")
        rit = carica_fonti()[idf].get("ritaglio")
        if rit:
            inizi = [(m.start(), t[m.start():m.start()+80].replace("\n", " | ")) for m in re.finditer(rit["da"], t)]
            pezzi.append(f"\n### RITAGLIO: {len(inizi)} inizi trovati: {inizi[:12]}")
            r = ritaglia(t, rit)
            if r is None:
                pezzi.append("### RITAGLIO: nessun risultato (manca l'inizio o la fine)")
            else:
                sez = [(a, r[i:i+1500]) for a, i, f in _sezioni_definizioni(r)]
                pezzi.append(f"\n### RITAGLIO: {len(r)} caratteri, {len(sez)} articoli 'Definizioni'\n{r[:3000]}")
                for a, s in sez[:3]:
                    pezzi.append(f"\n### SEZIONE {a}\n{s}")
        for parola in ("terminolog", "terms and definitions", "n. 84", "n. 93"):
            m = re.search(parola, t, re.I)
            if m:
                pezzi.append(f"\n### PRIMA OCCORRENZA DI '{parola}' (pos {m.start()})\n{t[max(0, m.start()-500):m.start()+4500]}")
        (out / f"{idf}.txt").write_text("\n".join(pezzi), encoding="utf-8")
        print("diagnostica", idf)


if __name__ == "__main__":
    main()
