"""Prova (ramo dato-di-misura): scarica i documenti candidati, ne ricava il testo e cerca «dato di misura» in ogni lingua."""
import re, subprocess, sys, zipfile, html, pathlib, collections
D = pathlib.Path("prove_dato"); T = D / "testi"; T.mkdir(exist_ok=True)
PAROLE = re.compile(r"measure?(?:ment|d|ring) data|metrological data|metering data|legally relevant data|interval data|raw data|messdaten|messwerte?\b|relevante daten|datos? de medici[oó]n|datos? de medida|datos? medidos?|datos? metrol[oó]gicos?|dados? de medi[cç][aã]o|dados? medidos?|dados? legalmente|dati? di misur\w+|donn[ée]es? de mesur\w+|donn[ée]es? mesur[ée]es|meetgegevens?|meetdata|dane pomiarowe|danych pomiarowych|nam[eě][rř]en[áaéý]\w* (?:data|dat|údaj\w*)|m[eě][rř]ic[íi]\w* dat\w*|matavim\w* duomen\w*|m[eē]r[iī]jumu dat\w*|m[oõ][oõ]t\w*andme\w*|mätdata|mätvärde\w*|måledata|mittaustie\w*|измерительн\w+ (?:информаци\w+|данн\w+)|данны[ех] измерени\w+|результат\w* измерени\w+|вимірювальн\w+ (?:інформаці\w+|дан\w+)|дан\w+ вимірюван\w+|测量数据|计量数据|測定データ|計量データ|量測數據|측정 ?데이터|ölçüm ver\w+|mjern\w+ podac\w+|mjern\w+ podatak\w*|merni podac\w+|meriln\w+ podatk\w+|merac\w+ údaj\w*|date(?:le)? de măsur\w+|данни от измерван\w+|δεδομένα μέτρησης", re.I)
def testo(p):
    b = p.read_bytes()
    if b[:5] == b"%PDF-" or b"%PDF-" in b[:1024]:
        return subprocess.run(["pdftotext", "-layout", str(p), "-"], capture_output=True).stdout.decode("utf8", "replace")
    if b[:2] == b"PK":
        z = zipfile.ZipFile(p); b = b"\n".join(z.read(n) for n in z.namelist() if n.endswith((".xhtml", ".html", ".xml")))
    m = re.search(rb"charset=[\"']?([\w-]+)", b[:3000]); s = b.decode(m.group(1).decode() if m else "utf8", "replace")
    s = re.sub(r"(?is)<(script|style).*?</\1>", " ", s); s = re.sub(r"(?i)<(br|/p|/div|/tr|/li|/h\d)[^>]*>", "\n", s)
    return re.sub(r"\n\s*\n+", "\n", re.sub(r"[ \t]+", " ", html.unescape(re.sub(r"<[^>]+>", " ", s))))
fuori = []
def esamina(nome, t):
    righe = t.splitlines(); conta = collections.Counter(m.group(0).lower() for m in PAROLE.finditer(t))
    fuori.append(f"\n##### {nome} car={len(t)} {dict(conta.most_common(8))}")
    ult = -9
    n = 0
    for i, r in enumerate(righe):
        m = PAROLE.search(r)
        # solo righe che sembrano voci: la parola è all'inizio della riga (dopo numero o virgolette)
        if m and m.start() - (len(r) - len(r.lstrip())) <= 28 and i - ult > 2 and n < 45:
            fuori.append(f"  [{i}] " + " / ".join(x.strip()[:260] for x in righe[max(0, i-1):i+4])); ult = i; n += 1

from concurrent.futures import ThreadPoolExecutor, ProcessPoolExecutor
def esamina_uno(nome, t):
    fuori.clear(); esamina(nome, t); return "\n".join(fuori)
def rete(riga):
    nome, url = riga.split(None, 1); p = pathlib.Path("/tmp/doc_" + nome)
    r = subprocess.run(["curl", "-sSL", "-m", "45", "-A", "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/126 Safari/537.36", "-o", str(p), "-w", "%{http_code} %{content_type} %{size_download}", url.strip()], capture_output=True, text=True)
    return nome, f"{nome} {r.stdout} {r.stderr.strip()[:120]}"
def leggi(nome, p, salva):
    try:
        t = testo(p) if p.suffix != ".txt" else p.read_text(errors="replace")
        if salva: (T / (nome + ".txt")).write_text(t[:3_000_000])
        return esamina_uno(nome, t)
    except Exception as e: return f"errore {nome} {e!r}"
if __name__ == "__main__":
    if sys.argv[1] == "rete":
        righe = [r for r in (D / "indirizzi.txt").read_text().splitlines() if r.strip()]
        with ThreadPoolExecutor(16) as ex: es = list(ex.map(rete, righe))
        (D / "esiti.txt").write_text("\n".join(e for _, e in es)); voci = [(n, pathlib.Path("/tmp/doc_" + n), True) for n, _ in es]; out = "trovati.txt"
    else:
        # in archivio si legge il testo già estratto, se c'è
        c = [p for p in sorted(pathlib.Path("dati/cache").rglob("*")) if p.is_file() and p.stat().st_size < 60_000_000]
        print(collections.Counter(p.suffix for p in c))
        c = [p for p in c if p.suffix == ".txt"] or [p for p in c if p.suffix in (".pdf", ".html")]
        voci = [(str(p), p, False) for p in c]; out = "trovati_archivio.txt"
    with ProcessPoolExecutor(4) as ex: res = list(ex.map(leggi, *zip(*voci)))
    (D / out).write_text("\n".join(res))
