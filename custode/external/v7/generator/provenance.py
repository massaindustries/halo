#!/usr/bin/env python3
"""The v7 data contract: provenance, gold value and confidence, all from one source.

The whole point of this corpus is that the label is *computed*, never judged. When
the generator builds a row it knows exactly which operation produced the gold
value, so the confidence is a table lookup, not an annotation.

    provenance            value       confidence   committed
    --------------------  ----------  -----------  ---------
    verbatim              printed     0.97         yes
    verbatim_number       printed     0.97         yes
    derived:<rule>        computed    0.85         yes
    disambiguated:<pair>  printed     0.75         yes
    absent                null        0.05         no
    conflict_unresolved   null        0.05         no
    illegible             null        0.05         no

A reconstructed value is never a provenance: if the characters cannot be read, the
gold is `null` and the provenance says so. Reconstruction is the mechanism that
produced the "CASACADE" hallucination in v6, and it has no place in a gold set.
"""

from __future__ import annotations

COMMITTED = {
    "verbatim": 0.97,
    "verbatim_number": 0.97,
    "disambiguated": 0.75,
}

DERIVED_BASE = 0.85

ABSTAIN = {
    "absent": 0.05,
    "conflict_unresolved": 0.05,
    "illegible": 0.05,
}

VALID_PROVENANCE = set(COMMITTED) | set(ABSTAIN) | {"derived"}


def confidence_for(provenance: str) -> float:
    """The one function that turns provenance into the training target."""
    if provenance in COMMITTED:
        return COMMITTED[provenance]
    if provenance in ABSTAIN:
        return ABSTAIN[provenance]
    if provenance.startswith("derived"):
        return DERIVED_BASE
    if provenance.startswith("disambiguated"):
        return COMMITTED["disambiguated"]
    raise ValueError(f"unknown provenance {provenance!r}")


def commits(provenance: str) -> bool:
    return provenance not in ABSTAIN


def cell(value, provenance: str, source: str = "") -> dict:
    """Build one gold cell. Raises if the value and the provenance disagree."""
    conf = confidence_for(provenance)
    if commits(provenance) and value is None:
        raise ValueError(f"{provenance!r} must carry a value")
    if not commits(provenance) and value is not None:
        raise ValueError(f"{provenance!r} must be null, got {value!r}")
    out = {"value": value, "provenance": provenance, "confidence": conf}
    if source:
        out["source"] = source
    return out


# Variants that must come in pairs. A resolved conflict and an unresolved conflict
# are the same document with one appendix line added or removed; without the pair a
# model learns "two candidate values -> null" instead of "two candidates and no
# stated rule -> null". That surface rule is what cost v6 525 cells.
#
# `derived` is deliberately NOT paired: the surface feature it would need a control
# for (a threshold table in the appendix) is already present in the conflict family,
# so a control would spend half the derived budget on a distinction we have not
# measured to be a failure mode.
TWIN_PAIRS = {
    "conflict_resolved": "conflict_unresolved",
    "conflict_unresolved": "conflict_resolved",
    "disambiguated": "legible_control",
    "legible_control": "disambiguated",
}

# What each variant must look like in the gold, enforced by validate.py.
VARIANT_SHAPE = {
    "clean": "all committed",
    "conflict_resolved": "all committed",
    "disambiguated": "all committed, at least one at 0.75",
    "legible_control": "all committed",
    "derived": "all committed, at least one at 0.85",
    "verbatim_control": "all committed",
    "conflict_unresolved": "at least one null, provenance conflict_unresolved",
    "absent": "at least one null, provenance absent",
    "illegible": "at least one null, provenance illegible",
}
