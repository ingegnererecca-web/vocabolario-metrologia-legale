"""Simboli dei PDF scritti con i caratteri speciali (Symbol, Wingdings, CMEX...).

Molti PDF usano per lettere greche, segni matematici e pallini un carattere a parte, senza dire
al lettore che lettera sia: «τ» esce come «t», «λ» come «l», «×» come «·», «≈» come «»», il pallino
come «(cid:131)». Per chi legge è un testo diverso da quello della fonte (regola 4). Qui ogni segno
torna quello stampato, secondo le tabelle pubbliche di quei caratteri (Adobe Symbol, Adobe Standard,
TeX cmex10/cmsy10) e, per Wingdings, guardando la pagina stampata.
Controllo indipendente: strumenti/verificatore_indipendente.py rilegge i PDF con un altro programma.
"""
from __future__ import annotations

import re

# Tabella Adobe Symbol: codice -> segno stampato
_SYMBOL = {0x20 + i: c for i, c in enumerate(
    " !∀#∃%&∋()∗+,−./0123456789:;<=>?≅ΑΒΧΔΕΦΓΗΙϑΚΛΜΝΟΠΘΡΣΤΥςΩΞΨΖ[∴]⊥_‾αβχδεφγηιϕκλμνοπθρστυϖωξψζ{|}∼")}
_SYMBOL.update({0xA1 + i: c for i, c in enumerate(
    "ϒ′≤⁄∞ƒ♣♦♥♠↔←↑→↓°±″≥×∝∂•÷≠≡≈…⏐⎯↵ℵℑℜ℘⊗⊕∅∩∪⊃⊇⊄⊂⊆∈∉∠∇®©™∏√⋅¬∧∨⇔⇐⇑⇒⇓◊〈®©™∑⎛⎜⎝⎡⎢⎣⎧⎨⎩⎪")})
_SYMBOL.update({0xF1 + i: c for i, c in enumerate("〉∫⌠⎮⌡⎞⎟⎠⎤⎥⎦⎫⎬⎭")})

# Tabella Adobe Standard: quando il PDF non dice nulla, il lettore crede che il codice sia questo
_STANDARD = {"'": 0x27, "’": 0x27, "‘": 0x60, "¡": 0xA1, "¢": 0xA2, "£": 0xA3, "⁄": 0xA4, "¥": 0xA5, "ƒ": 0xA6,
             "§": 0xA7, "¤": 0xA8, "“": 0xAA, "«": 0xAB, "‹": 0xAC, "›": 0xAD, "ﬁ": 0xAE, "ﬂ": 0xAF, "–": 0xB1,
             "†": 0xB2, "‡": 0xB3, "·": 0xB4, "¶": 0xB6, "•": 0xB7, "‚": 0xB8, "„": 0xB9, "”": 0xBA, "»": 0xBB,
             "…": 0xBC, "‰": 0xBD, "¿": 0xBF}

_WINGDINGS = {57: "✓", 131: "▪", 133: "☐", 134: "☐", 146: "✸", 0x6E: "■", 0xA7: "▪", 0xA8: "◻", 0xD8: "➢",
              0xE0: "→", 0xE8: "➔", 0xFC: "✓", 0xFE: "☑"}

# Caratteri matematici di TeX: segni grandi (cmex10) e simboli (cmsy10)
_CMEX = {}
for _base in (0, 16, 18, 32, 48):
    _CMEX.update({_base: "(", _base + 1: ")"})
for _base in (2, 20, 34):
    _CMEX.update({_base: "[", _base + 1: "]"})
_CMEX.update({8: "{", 9: "}", 26: "{", 27: "}", 40: "{", 41: "}", 12: "|", 13: "‖", 80: "∑", 81: "∏", 82: "∫",
              88: "∑", 89: "∏", 90: "∫", 98: "ˆ", 99: "ˆ", 100: "ˆ", 101: "˜", 102: "˜", 103: "˜", 112: "√"})
_CMSY = {0: "−", 1: "·", 2: "×", 13: "○", 15: "•", 20: "≤", 21: "≥", 33: "→", 50: "∈", 62: "⊤", 106: "|", 112: "√"}

_CID = re.compile(r"^\(cid:(\d+)\)$")


def segno_giusto(testo: str, carattere: str) -> str:
    """Il segno davvero stampato, dato quello letto e il nome del carattere tipografico del PDF."""
    nome = carattere.split("+")[-1].lower()
    m = _CID.match(testo)
    codice = int(m.group(1)) if m else None
    if codice is None and len(testo) == 1 and 0xF020 <= ord(testo) <= 0xF0FF:
        codice = ord(testo) - 0xF000  # zona privata: il numero dentro il codice è quello del carattere
    if nome.startswith("wingdings"):
        return _WINGDINGS.get(codice, testo) if codice is not None else testo
    if nome.startswith("cmex"):
        return _CMEX.get(codice, testo) if codice is not None else testo
    if nome.startswith("cmsy"):
        return _CMSY.get(codice, testo) if codice is not None else testo
    if nome.startswith("symbol"):
        if codice is None and len(testo) == 1:
            if testo in _STANDARD:
                codice = _STANDARD[testo]
            elif testo.isascii() and (testo.isalpha() or testo in "\"$'*-@\\^`~"):
                codice = ord(testo)
        return _SYMBOL.get(codice, testo) if codice is not None else testo
    if codice is not None and nome.startswith("timesnewroman"):
        # OIML R 15, R 40...: pallino; U+F020 è uno spazio
        return {127: "•", 0x20: " "}.get(codice, testo)
    return testo


def correggi_pagina(pagina):
    """Rimette i segni giusti in una pagina di pdfplumber, prima di ricavarne le parole."""
    for c in pagina.chars:
        t = c.get("text") or ""
        if t:
            c["text"] = segno_giusto(t, c.get("fontname") or "")
    return pagina
