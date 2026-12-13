#!/usr/bin/env python3
"""Document builder and procedural corruption for the v7 corpus.

Two jobs, both deliberately dumb:

1. `Doc` writes a markdown document from sections, tables and appendices, so a
   template is data and not a wall of string concatenation.
2. `corrupt` applies a *runtime* edit to a value and returns the corrupted surface
   plus the name of the glyph pair used. The v6 corpus drew corruptions from a fixed
   list, and the model memorised them: "Cascade" became "CASACADE" on payers it had
   never seen. Here the corruption is a function of the target string, so there is
   nothing fixed to memorise, and the corrupted form never enters a gold.
"""

from __future__ import annotations

import random
import re
import unicodedata

GLYPH_PAIRS = [("0", "O"), ("1", "l"), ("1", "I"), ("5", "S"), ("8", "B"), ("2", "Z")]


# --------------------------------------------------------------------------- #
# Procedural corruption
# --------------------------------------------------------------------------- #

def corrupt(value: str, rng: random.Random) -> tuple[str, str]:
    """Return (corrupted_surface, pair_name) for a string.

    Pick a digit or letter that is part of a glyph pair, and swap it. If none is
    available, transpose two adjacent characters instead. Never returns the original.
    """
    s = str(value)
    candidates = []
    for i, ch in enumerate(s):
        for a, b in GLYPH_PAIRS:
            if ch == a:
                candidates.append((i, b, f"{a}/{b}"))
            elif ch == b:
                candidates.append((i, a, f"{a}/{b}"))
    if candidates:
        i, repl, pair = rng.choice(candidates)
        return s[:i] + repl + s[i + 1:], pair

    # no glyph-pair character: transpose two neighbours
    if len(s) >= 4:
        i = rng.randrange(1, len(s) - 2)
        return s[:i] + s[i + 1] + s[i] + s[i + 2:], "transposed"

    # last resort: duplicate a character
    i = rng.randrange(len(s))
    return s[:i] + s[i] + s[i:], "doubled"


def taxicab_pairs(value: str) -> list[tuple[str, str]]:
    """Every glyph-pair variant of a string, for the disambiguation family."""
    out = []
    for i, ch in enumerate(str(value)):
        for a, b in GLYPH_PAIRS:
            if ch == a:
                out.append((str(value)[:i] + b + str(value)[i + 1:], f"{a}/{b}"))
            elif ch == b:
                out.append((str(value)[:i] + a + str(value)[i + 1:], f"{a}/{b}"))
    return out


def has_glyph_pair(value: str) -> bool:
    return any(ch in (a if i % 2 == 0 else b)
               for ch in str(value)
               for i, (a, b) in enumerate(GLYPH_PAIRS)) if value else False


# --------------------------------------------------------------------------- #
# Document builder
# --------------------------------------------------------------------------- #

class Doc:
    """A markdown document assembled from sections, tables and appendices."""

    def __init__(self, title: str):
        self.parts: list[str] = [f"# {title}", ""]
        self._table_open = False

    def h(self, text: str, level: int = 2) -> "Doc":
        self._table_open = False
        self.parts += ["", "#" * level + f" {text}", ""]
        return self

    def p(self, text: str) -> "Doc":
        self._table_open = False
        self.parts += [text, ""]
        return self

    def blank(self) -> "Doc":
        self.parts.append("")
        return self

    def table(self, header: list[str], rows: list[list[str]]) -> "Doc":
        self._table_open = False
        self.parts.append("| " + " | ".join(str(h) for h in header) + " |")
        self.parts.append("|" + "|".join(" --- " for _ in header) + "|")
        for r in rows:
            self.parts.append("| " + " | ".join(str(c) for c in r) + " |")
        self.parts.append("")
        self._table_open = True
        return self

    def kv(self, pairs: list[tuple[str, str]]) -> "Doc":
        return self.table(["Field", "Entry"], [[k, v] for k, v in pairs])

    def appendix(self, title: str, lines: list[str]) -> "Doc":
        self.h(f"Appendix {title}", 2)
        for line in lines:
            self.p(self.parts and line or line)
        return self

    def render(self) -> str:
        text = "\n".join(self.parts)
        text = re.sub(r"\n{3,}", "\n\n", text)
        return text.strip() + "\n"

    def words(self) -> int:
        return len(re.findall(r"\w+", self.render()))


# --------------------------------------------------------------------------- #
# Synthetic names, deliberately disjoint from the published benchmark
# --------------------------------------------------------------------------- #

SURNAMES = [
    "Ashdown", "Brennick", "Cardew", "Dunmore", "Eastlake", "Fennimore", "Gravesend",
    "Halloway", "Ingerthorpe", "Jessop", "Kettlewell", "Lindhurst", "Marchetti-Rowe",
    "Netherby", "Orpington", "Pennyfeather", "Quarrier", "Ravensworth", "Selkirk",
    "Thurlow", "Underhill", "Vasterling", "Wexford", "Yarborough", "Zelinsky",
    "Brandeis", "Corbin", "Draycott", "Elmsworth", "Fairholt", "Gilbraith", "Harkness",
]
GIVEN = [
    "Aldous", "Beatrix", "Cormac", "Delphine", "Emeric", "Fenella", "Gideon", "Hesper",
    "Isolde", "Jarvis", "Keziah", "Lorne", "Mireille", "Nestor", "Oriel", "Perdita",
    "Quentin", "Rosalind", "Silas", "Tamsin", "Ulric", "Verity", "Wendell", "Xenia",
]
PAYERS = [
    "Aldergate Health Plan", "Brackenhurst Mutual", "Cedar Point Assurance",
    "Dunhollow Benefit Trust", "Evermere Health", "Fairwater Mutual",
    "Glenmarch Assurance", "Hollowbrook Health Plan", "Ironvale Benefits",
    "Juniper Ridge Health", "Kestrel Point Assurance", "Lantern Bay Health Plan",
]
PROVIDERS = [
    "Dr. Imogen Sayer", "Dr. Roderick Vane", "Dr. Priya Anand-Ross", "Dr. Callum Nyberg",
    "Dr. Yvette Mbeki", "Dr. Stefan Kowal", "Dr. Aisling Denholm", "Dr. Marcus Teale",
]
HOSPITALS = [
    "Whitbourne General Hospital", "Ashfell Regional Medical Center",
    "Carrowmore District Hospital", "Thornbury University Hospital",
    "Larkmoor Community Hospital", "Redcliff General Infirmary",
]


def person(rng: random.Random) -> str:
    return f"{rng.choice(GIVEN)} {rng.choice(SURNAMES)}"


def patient_id(rng: random.Random) -> str:
    return str(rng.randrange(1_000_000, 9_999_999))


def auth_ref(rng: random.Random) -> str:
    return f"AUTH-{rng.randrange(2024, 2028)}-{rng.randrange(100000, 999999)}"


def payer(rng: random.Random) -> str:
    return rng.choice(PAYERS)


def provider(rng: random.Random) -> str:
    return rng.choice(PROVIDERS)


def hospital(rng: random.Random) -> str:
    return rng.choice(HOSPITALS)


def pad(doc: Doc, target: int, rng: random.Random, filler: list[str]) -> Doc:
    """Add neutral prose until the document clears the minimum length."""
    guard = 0
    while doc.words() < target and guard < 40:
        doc.p(rng.choice(filler))
        guard += 1
    return doc
