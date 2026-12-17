"""Riquadro della fonte: per ogni definizione, un piccolo ritaglio del documento originale archiviato
(PDF, oppure la pagina HTML convertita in PDF) con la definizione evidenziata in giallo.

Il ritaglio è una fotografia del documento: non si scrive nulla a mano, si cerca nel documento lo
stesso testo che il programma ha copiato parola per parola e si fotografa la zona dove compare.
Se il testo non si ritrova nel documento, il riquadro non si fa (la pagina mostra solo la fonte).

Uso (nel giro automatico, dopo costruisci_sito.py, con i documenti in dati/cache):
    python strumenti/ritagli.py
Scrive le immagini in sito/ritagli/<id_fonte>/<impronta>.jpg e aggiunge a ogni definizione e a ogni
proposta della rete il campo  "ritaglio": {"img": "ritagli/...jpg", "pagina": N}
in sito/vocabolario.json e sito/vocabolario.js.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import sys
import unicodedata
from pathlib import Path

from comune import CACHE, SITO, leggi_json, scrivi_json

ZOOM = 1.3          # nitidezza della fotografia
QUALITA_JPG = 50
ALTEZZA_MAX = 210   # punti tipografici: oltre, il ritaglio mostra solo l'inizio della definizione
MARGINE = 26        # per trovare la larghezza della colonna
CONTESTO = 160      # punti di documento sopra e sotto la definizione, da scorrere con il mouse nel riquadro


def norm(s: str) -> str:
    """Solo lettere e cifre, minuscole, senza accenti: così «mo- tivi» e «motivi» coincidono."""
    s = unicodedata.normalize("NFKD", s or "").lower()
    return "".join(c for c in s if c.isalnum())


class Documento:
    def __init__(self, percorso: Path):
        import pymupdf
        self.pymupdf = pymupdf
        if percorso.suffix.lower() in (".html", ".htm"):
            d = pymupdf.open(str(percorso), filetype="html")
            try:
                d.layout(width=430, height=14000, fontsize=11)   # colonna stretta e pagine lunghe: niente definizioni spezzate tra due pagine
            except Exception:
                pass
            # la pagina HTML si converte in PDF (regola: se il sito non dà il PDF, il testo si converte in PDF)
            self.d = pymupdf.open("pdf", d.convert_to_pdf())
        else:
            self.d = pymupdf.open(str(percorso))
        self.parole = []          # per pagina: lista di parole (x0, y0, x1, y1, testo, blocco, riga, n)
        mappa_p, mappa_w, pezzi = [], [], []
        for p, pagina in enumerate(self.d):
            ws = pagina.get_text("words")      # ordine del documento: rispetta le colonne
            self.parole.append(ws)
            for i, w in enumerate(ws):
                n = norm(w[4])
                pezzi.append(n)
                mappa_p.extend([p] * len(n))
                mappa_w.extend([i] * len(n))
        self.s = "".join(pezzi)
        self.mappa_p, self.mappa_w = mappa_p, mappa_w

    def trova(self, testo: str):
        n = norm(testo)
        if len(n) < 8:
            return None
        i = self.s.find(n)
        if i >= 0:
            return i, i + len(n)
        a = self.s.find(n[:60])
        if a < 0:
            # testo letto con le colonne mescolate: si cerca l'inizio più lungo che si ritrova (almeno 24 caratteri)
            lungo = 0
            for L in range(24, min(len(n), 60), 4):
                if self.s.find(n[:L]) < 0:
                    break
                lungo = L
            if not lungo:
                return None
            a = self.s.find(n[:lungo])
            return a, min(len(self.s), a + min(len(n), 800))
        b = self.s.find(n[-40:], a)
        if b < 0 or b - a > len(n) * 2 + 200:
            return a, min(len(self.s), a + min(len(n), 800))
        return a, b + 40

    def fotografa(self, testo: str, uscita: Path):
        r = self.trova(testo)
        if not r:
            return None
        a, b = r
        p0, w0 = self.mappa_p[a], self.mappa_w[a]
        p1, w1 = self.mappa_p[b - 1], self.mappa_w[b - 1]
        ws = self.parole[p0]
        if p1 != p0:
            w1 = len(ws) - 1
        pymupdf = self.pymupdf
        pagina = self.d[p0]
        scelte = ws[w0:w1 + 1]
        # una striscia gialla per riga (più leggibile di un rettangolo per parola)
        righe = {}
        for w in scelte:
            k = (w[5], w[6])
            righe[k] = righe[k] | pymupdf.Rect(w[:4]) if k in righe else pymupdf.Rect(w[:4])
        strisce = sorted(righe.values(), key=lambda q: (q.y0, q.x0))
        y0 = strisce[0].y0
        strisce = [q for q in strisce if q.y1 <= y0 + ALTEZZA_MAX] or strisce[:1]
        y1 = max(q.y1 for q in strisce)
        x0 = min(q.x0 for q in strisce)
        x1 = max(q.x1 for q in strisce)
        # contesto: le righe vicine nella stessa colonna, intere
        for _ in range(3):   # si allarga finché le righe vicine stanno intere nel riquadro
            vicine = [w for w in ws if w[3] > y0 - MARGINE and w[1] < y1 + MARGINE and w[2] > x0 - 5 and w[0] < x1 + 5]
            for w in vicine:
                x0, x1 = min(x0, w[0]), max(x1, w[2])
        # contesto da scorrere: le righe intere della stessa colonna fino a CONTESTO punti sopra e sotto
        colonna = [w for w in ws if w[2] > x0 - 5 and w[0] < x1 + 5]
        alto = min([w[1] for w in colonna if w[1] >= y0 - CONTESTO and w[3] <= y0 + 1] + [y0])
        basso = max([w[3] for w in colonna if w[3] <= y1 + CONTESTO and w[1] >= y1 - 1] + [y1])
        clip = pymupdf.Rect(x0 - 8, alto - 4, x1 + 8, basso + 4) & pagina.rect
        if clip.is_empty or clip.width < 20 or clip.height < 8:
            return None
        nota = pagina.add_highlight_annot(strisce)
        try:
            pix = pagina.get_pixmap(matrix=pymupdf.Matrix(ZOOM, ZOOM), clip=clip, annots=True)
        finally:
            pagina.delete_annot(nota)
        uscita.parent.mkdir(parents=True, exist_ok=True)
        pix.save(str(uscita), jpg_quality=QUALITA_JPG)
        # dove comincia l'evidenziato, in frazione dell'altezza: la pagina apre il riquadro lì
        return p0 + 1, round(max(0.0, (y0 - clip.y0) / clip.height), 4)


def documento_di(id_fonte: str, cache: Path):
    for fm in ("pdf", "html", "htm"):
        f = cache / f"{id_fonte}.{fm}"
        if f.exists():
            return f
    return None


def testo_definizione(d: dict) -> str:
    return ((d.get("estratto_fonte") or {}).get("definizione") or d.get("testo_verbatim") or "").strip()


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--vocabolario", default=str(SITO / "vocabolario.json"))
    ap.add_argument("--cache", default=str(CACHE))
    ap.add_argument("--uscita", default=str(SITO / "ritagli"))
    a = ap.parse_args(argv)
    voc_path, cache, cartella = Path(a.vocabolario), Path(a.cache), Path(a.uscita)
    voc = leggi_json(voc_path, None)
    if not voc:
        print("vocabolario.json mancante: nessun ritaglio")
        return 0
    if cartella.exists():
        shutil.rmtree(cartella)
    # (id fonte, testo, oggetto a cui attaccare il ritaglio)
    lavori = []
    for s in voc.get("schede", []):
        for d in s.get("definizioni") or []:
            lavori.append((d.get("fonte_id"), testo_definizione(d), d))
    for p in (voc.get("proposte") or {}).get("proposte", []):
        lavori.append((p.get("fonte_id"), (p.get("testo") or "").strip(), p))
    per_fonte = {}
    for fid, t, o in lavori:
        o.pop("ritaglio", None)
        if fid and t:
            per_fonte.setdefault(fid, []).append((t, o))
    fatti = mancati = senza_doc = 0
    avvisati = set()
    mancati_per_fonte = {}
    for fid, voci in sorted(per_fonte.items()):
        f = documento_di(fid, cache)
        if not f:
            senza_doc += len(voci)
            continue
        try:
            doc = Documento(f)
        except Exception as e:  # documento illeggibile: si va avanti con gli altri
            print(f"{fid}: documento non leggibile ({e})")
            mancati += len(voci)
            continue
        fatte = {}
        for t, o in voci:
            imp = hashlib.sha1((fid + "|" + norm(t)).encode()).hexdigest()[:14]
            rel = f"ritagli/{fid}/{imp}.jpg"
            if imp not in fatte:
                try:
                    fatte[imp] = doc.fotografa(t, cartella / fid / f"{imp}.jpg")
                except Exception as e:
                    if fid not in avvisati:
                        print(f"{fid}: ritaglio non riuscito ({e})")
                        avvisati.add(fid)
                    fatte[imp] = None
            if fatte[imp]:
                # pagina HTML convertita: il numero di pagina non esiste nell'originale e non si scrive
                pg, inizio = fatte[imp]
                o["ritaglio"] = {"img": rel, "pagina": None if f.suffix.lower() in (".html", ".htm") else pg, "inizio": inizio}
                fatti += 1
            else:
                mancati += 1
                mancati_per_fonte[fid] = mancati_per_fonte.get(fid, 0) + 1
    for fid, n in sorted(mancati_per_fonte.items(), key=lambda x: -x[1])[:25]:
        print(f"  {fid}: {n} testi non ritrovati")
    peso = sum(x.stat().st_size for x in cartella.rglob("*.jpg")) if cartella.exists() else 0
    print(f"Ritagli: {fatti} definizioni con riquadro, {mancati} testi non ritrovati nel documento, "
          f"{senza_doc} senza documento in cache; immagini {peso / 1e6:.1f} MB")
    scrivi_json(voc_path, voc)
    voc_path.with_suffix(".js").write_text(
        "window.VOCABOLARIO = " + json.dumps(voc, ensure_ascii=False) + ";\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
