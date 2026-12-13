#!/usr/bin/env python3
"""Queue `pa`: prior-authorisation packets reviewed against verbatim LCD criteria.

What the builder does
---------------------
One row is one packet sent by a supplier or a practitioner to a plan, plus the gold a
reviewer would enter: the HCPCS code, the procedure, the payer, the policy identifier,
how many of the quoted criteria the chart supports, the decision, the identifier of the
criterion that is missing, and whether prior authorisation is required.

Sources
-------
``src.lcd_criteria`` supplies the policy identifier, its title and the criterion
sentences that Appendix A of every document quotes **word for word**. ``src.icd10``
supplies the procedure (rows whose chapter is ``HCPCS-II``) and the supporting diagnosis
(any other chapter). CPT is licensed, so it never appears: the ``cpt`` field carries a
HCPCS code and every document says "HCPCS".

If either source is empty the module falls back to the embedded lists at the bottom of
this file (two short CMS LCD excerpts and four HCPCS lines, all public domain), so a
builder run never crashes on a machine without the harvest.

The document never states the answer
------------------------------------
``validate.py`` drops a row whose document prints the label it is asking for: the
decision, the number of criteria documented, or the identifier of the gap. So the
packet carries the evidence (every criterion, the chart entry beside it, the dates and
values) and Appendix B carries the review standards: how a criterion is counted, the
filing standard that turns a count into a decision, and whichever rule settles the trap
this variant sets. The reader - the model - applies them.

Twinning
--------
A case is a pure function of ``idx // 2``. Build the two members of a twin pair with
consecutive ids (``2k`` and ``2k+1``) and both receive the same ``template``, an
identical body except for the one designed difference, and a ``twin_of`` field that
points at the other's id:

    conflict_resolved / conflict_unresolved   the precedence sentence in Appendix B
    disambiguated / legible_control           one glyph in the policy identifier

Because the case does not depend on ``rng``, the pair is identical apart from that
difference whatever generator the assembler seeds, and the two documents carry the same
lines in the same order.

``verbatim_control`` is accepted as an extra variant so a corpus that wants the
arithmetic of ``derived`` already carried out in the chart entry (the ratio, or the
window comparison, printed in words) can build one. It prints no total either. It is
not part of ``provenance.TWIN_PAIRS`` and no row depends on it.

The number of criteria a row quotes is the number of criteria the policy holds, and
``criteria_total`` is that number. None of them is paraphrased, dropped, merged or
added; the only edit permitted is collapsing whitespace and replacing a table-breaking
pipe with a slash.
"""

from __future__ import annotations

import random
from datetime import date, timedelta

from ..doc import (Doc, auth_ref, corrupt, hospital, patient_id, payer, person,
                   provider)
from ..provenance import TWIN_PAIRS, cell

QUEUE = "pa"

FIELDS = ["cpt", "procedure", "payer", "policy_id", "criteria_met",
          "criteria_total", "decision", "missing_criterion", "auth_required"]

VARIANTS = ["clean", "absent", "conflict_resolved", "conflict_unresolved",
            "disambiguated", "legible_control", "derived"]

# Accepted in addition to VARIANTS so the abstention variant of the spec (illegible)
# and a printed-count control for `derived` are available if the assembler asks.
EXTRA_VARIANTS = ("verbatim_control", "illegible")

DECISIONS = ("submit", "submit_with_gap", "do_not_submit", "cannot_determine")
AUTH_VALUES = ("yes", "no", "unknown")

# No-gap sentinel. The worksheet identifies criteria as CRIT-NN; nothing in a packet
# carries this one, because there is no criterion to point at.
NO_GAP = "CRIT-00"


# --------------------------------------------------------------------------- #
# Review standards, quoted in Appendix B and used as the gold's justification
# --------------------------------------------------------------------------- #

_RULE_COUNT = (
    "A criterion is counted as documented only where a dated entry in the chart "
    "addresses it; an entry that does not address the criterion is not documentation, "
    "however suggestive the surrounding pages are.")

_RULE_FILE = (
    "Filing standard of the review unit: a request is filed when every criterion in "
    "Appendix A is documented. Where exactly one criterion is not documented, the "
    "request is filed with that criterion recorded as the gap. Where two or more "
    "criteria are not documented, the request is not filed. Where a criterion cannot be "
    "settled from the pages in the packet, the request is not filed and the packet is "
    "held until a complete record arrives.")

_RULE_IDENTIFIER = (
    "The identifier printed in the header is checked against the machine-printed "
    "identifier in the excerpt footer; the footer is the form the plan stores.")

_RULE_PRECEDENCE = (
    "Where the nursing intake summary and the treating practitioner's note disagree on "
    "whether a criterion is documented, the practitioner's note governs.")

_RULE_NO_IDENTIFIER = (
    "A packet that does not print the governing policy identifier cannot be filed, "
    "because the criteria cannot be tied to a policy number.")

_RULE_RATIO = (
    "The criterion that turns on spirometry is counted only where the recorded FEV1 "
    "divided by the recorded FVC is at least 70 percent; divide the two values printed "
    "in the chart before counting it.")

_RULE_WINDOW = (
    "The plan counts documentation dated within 60 days of the order date; a chart "
    "entry older than 60 days does not satisfy its criterion.")

_BASE_RULES = [_RULE_COUNT, _RULE_FILE]


def _crit_id(index: int) -> str:
    """The identifier a reviewer records for the criterion at ``index``.

    Never document text: a worksheet prints the bare position in its number column and
    states the CRIT-NN convention once, so the label for any one criterion is composed
    by the reader and the label for the gap is nowhere on the page.
    """
    return f"CRIT-{index + 1:02d}"


def _decide(met: int, total: int, unsettled: bool = False) -> str:
    """The filing standard in _RULE_FILE, as a function."""
    if unsettled:
        return "cannot_determine"
    if met == total:
        return "submit"
    if total - met == 1:
        return "submit_with_gap"
    return "do_not_submit"


# --------------------------------------------------------------------------- #
# Source pools
# --------------------------------------------------------------------------- #

def _flat(text) -> str:
    """One line, no table-breaking pipe, whitespace collapsed. Never reworded."""
    return " ".join(str(text).replace("|", "/").split())


def _policies(src) -> list[dict]:
    by: dict[str, list] = {}
    for row in getattr(src, "lcd_criteria", []) or []:
        lid = str(row.get("lcd_id") or "").strip()
        text = row.get("criterion_text")
        if not lid or not text:
            continue
        by.setdefault(lid, []).append(row)
    out = []
    for lid in sorted(by):
        rows = by[lid]
        criteria = [_flat(r["criterion_text"]) for r in rows]
        criteria = [c for c in criteria if len(c.split()) >= 6]
        codes = sorted({str(c) for r in rows for c in (r.get("codes") or [])})
        title = _flat(rows[0].get("title") or "Coverage policy")
        out.append({"lcd": lid, "title": title, "criteria": criteria, "codes": codes})
    return out


def _hcpcs(src) -> dict[str, str]:
    out = {}
    for row in getattr(src, "icd10", []) or []:
        if str(row.get("chapter")) != "HCPCS-II":
            continue
        code = str(row.get("code") or "").strip()
        desc = _flat(row.get("description") or "")
        if code and len(desc.split()) >= 3:
            out[code] = desc
    return out


def _diagnoses(src) -> list[tuple[str, str]]:
    out = []
    for row in getattr(src, "icd10", []) or []:
        if str(row.get("chapter")) == "HCPCS-II":
            continue
        code = str(row.get("code") or "").strip()
        desc = _flat(row.get("description") or "")
        if code and desc:
            out.append((code, desc))
    return out


def _build_pool(src):
    hcpcs = _hcpcs(src) or dict(_FALLBACK_HCPCS)
    diags = _diagnoses(src) or list(_FALLBACK_DIAG)
    pool = []
    for pol in _policies(src):
        codes = [c for c in pol["codes"] if c in hcpcs]
        if not codes:
            continue
        n = len(pol["criteria"])
        if not 1 <= n <= 6:
            continue
        if sum(len(c.split()) for c in pol["criteria"]) > 300:
            continue
        # The identifier must not appear inside the quoted text, or the `absent`
        # variant could not withhold it.
        if any(pol["lcd"].lower() in c.lower() for c in pol["criteria"]):
            continue
        pool.append({**pol, "codes_in": codes})
    if not pool:
        alt = [dict(p, codes_in=[c for c in p["codes"] if c in hcpcs])
               for p in _FALLBACK_LCD]
        pool = [p for p in alt if p["codes_in"]] or \
               [dict(_FALLBACK_LCD[0], codes_in=["E0601"])]
    return pool, hcpcs, diags


_POOL_CACHE: dict[int, tuple] = {}


def _source_pool(src):
    key = id(src)
    if key not in _POOL_CACHE:
        _POOL_CACHE[key] = _build_pool(src)
    return _POOL_CACHE[key]


_SUPPLY_STARTS = ("full face", "nasal", "oral", "combination", "tubing", "humidifier",
                  "headgear", "cushion", "filter", "water", "battery", "carrying",
                  "chinstrap", "head strap")

# Codes that describe the equipment itself rather than an accessory. Ordered by
# preference: a packet orders the device and lists the accessories beside it.
_EQUIPMENT_ORDER = ("E0601", "E0470", "E0471", "E0424", "E0425", "E0430", "E0431",
                    "E1390", "E1391", "E1405", "E1406", "E2402", "E0747", "E0748",
                    "E0630", "E0635", "E0260", "E0250", "E1161", "E1231", "E1232",
                    "E1038", "E1039", "A7047")

_DIAG_PREF = (
    ("oxygen", "JI"),
    ("respirat", "JI"),
    ("positive airway", "JG"),
    ("oral appliance", "JG"),
    ("wheelchair", "MG"),
    ("walker", "M"),
    ("prosthe", "MS"),
    ("hospital bed", "JI"),
    ("suction", "JG"),
    ("wound", "LE"),
)

_DIAG_WORDS = (
    ("positive airway", ("apnea", "sleep")),
    ("oral appliance", ("apnea", "sleep")),
    ("respirat", ("apnea", "respiratory", "pulmonary", "copd")),
    ("oxygen", ("respiratory", "pulmonary", "copd", "hypox")),
    ("suction", ("trache", "respiratory")),
)


def _diag_for(case_no: int, title: str, diags: list[tuple[str, str]]) -> tuple[str, str]:
    low = title.lower()
    letters = ""
    for key, pref in _DIAG_PREF:
        if key in low:
            letters = pref
            break
    pool = [d for d in diags if letters and d[0][:1].upper() in letters]
    for key, words in _DIAG_WORDS:
        if key in low:
            named = [d for d in pool if any(w in d[1].lower() for w in words)]
            pool = named or pool
            break
    pool = pool or diags
    return pool[case_no % len(pool)]


# --------------------------------------------------------------------------- #
# The case
# --------------------------------------------------------------------------- #

def case_for(case_no: int, src) -> dict:
    """Every fact of one case. Pure: same case_no and src give the same dict."""
    pool, hcpcs, diags = _source_pool(src)
    pol = pool[case_no % len(pool)]
    criteria = list(pol["criteria"])
    n = len(criteria)

    preferred = [c for c in _EQUIPMENT_ORDER if c in pol["codes_in"]]
    if not preferred:
        preferred = [c for c in pol["codes_in"]
                     if not hcpcs.get(c, "").lower().startswith(_SUPPLY_STARTS)]
    preferred = preferred or list(pol["codes_in"])
    code = preferred[(case_no // 3) % len(preferred)]
    others = [c for c in pol["codes_in"] if c != code]

    rnd = random.Random(811_000 + case_no)
    order = date(2026, 1 + case_no % 12, 1 + (case_no * 7) % 27)
    study = order - timedelta(days=18 + (case_no * 13) % 170)
    study2 = order - timedelta(days=5 + (case_no * 11) % 40)
    docs = [order - timedelta(days=(case_no * 5 + i * 9) % 52) for i in range(n)]

    ratio_idx = next((i for i, c in enumerate(criteria) if "fev1/fvc" in c.lower()), None)
    if ratio_idx is not None:
        kind = "ratio"
        der_idx = ratio_idx
        good = case_no % 3 != 0
        if case_no % 2:
            fev1, fvc = (1.24, 1.68) if good else (1.05, 1.62)
        else:
            fev1, fvc = (1.36, 1.81) if good else (1.12, 1.71)
    else:
        kind = "window"
        der_idx = (case_no // 5) % n
        docs[der_idx] = order - timedelta(days=88 + (case_no % 9))
        fev1, fvc = 0.0, 0.0

    diag_code, diag_desc = _diag_for(case_no, pol["title"], diags)
    return {
        "case_no": case_no,
        "lcd": pol["lcd"],
        "title": pol["title"],
        "criteria": criteria,
        "codes": list(pol["codes"]),
        "codes_in": list(pol["codes_in"]),
        "code": code,
        "other_codes": others,
        "proc": hcpcs.get(code, "Durable medical equipment item"),
        "diag_code": diag_code,
        "diag_desc": diag_desc,
        "member": person(rnd),
        "mrn": patient_id(rnd),
        "payer": payer(rnd),
        "provider": provider(rnd),
        "hospital": hospital(rnd),
        "auth": auth_ref(rnd),
        "order": order,
        "study": study,
        "study2": study2,
        "doc_dates": docs,
        "derived_kind": kind,
        "derived_idx": der_idx,
        "fev1": fev1,
        "fvc": fvc,
        "skeleton": ("form", "letter", "fax")[(case_no // 2) % 3],
        "gap_idx": (case_no // 3) % n,
        "dispute_idx": (case_no // 2) % n,
        "auth_flag": "yes" if case_no % 4 < 2 else "no",
        "dob": f"{1944 + case_no % 52}-{1 + case_no % 12:02d}-"
               f"{1 + (case_no * 3) % 27:02d}",
    }


# --------------------------------------------------------------------------- #
# Treatment: what the packet says and what the gold is
# --------------------------------------------------------------------------- #

def _ratio(case) -> float:
    return round(case["fev1"] / case["fvc"] * 100, 1)


def _treatment(case: dict, variant: str) -> dict:
    n = len(case["criteria"])
    crit = case["criteria"]
    dates = case["doc_dates"]

    t = {
        "variant": variant,
        "status": ["documented"] * n,
        "cells": [
            f"Clinical note of {dates[i].isoformat()}: the recorded findings address "
            f"this criterion." for i in range(n)
        ],
        "rules": list(_BASE_RULES),
        "met": n,
        "decision": "submit",
        "missing": NO_GAP,
        "decision_src": "",
        "auth": case["auth_flag"],
        "auth_src": "",
        "cpt": case["code"],
        "cpt_prov": "verbatim",
        "cpt_src": "",
        "pid": case["lcd"],
        "pid_prov": "verbatim",
        "pid_src": "",
        "pid_head": case["lcd"],
        "pid_foot": case["lcd"],
        "note": "",
        "rule": "",
    }

    if variant in ("clean", "legible_control", "absent", "illegible"):
        gaps = []
        if variant == "clean" and case["case_no"] % 3 == 0:
            gaps = [case["gap_idx"]]
            if n > 1:
                gaps.append((case["gap_idx"] + 1) % n)
        for g in gaps:
            t["status"][g] = "not documented"
            t["cells"][g] = (f"Clinical note of {dates[g].isoformat()}: no entry "
                             f"addresses this criterion.")
        t["met"] = n - len(gaps)
        t["missing"] = _crit_id(gaps[0]) if gaps else NO_GAP
        if variant in ("clean", "legible_control"):
            t["rules"].append(_RULE_IDENTIFIER)
        if variant == "absent":
            t["pid"] = None
            t["pid_prov"] = "absent"
            t["pid_src"] = ("the packet carries the policy title and the full criterion "
                            "text but prints no LCD identifier on any page")
            t["pid_head"] = "excerpt attached, identifier not printed"
            t["pid_foot"] = "the attached excerpt, which prints no identifier"
            t["auth"] = "unknown"
            t["rules"].append(_RULE_NO_IDENTIFIER)
            t["note"] = ("The plan's prior authorization list is not part of this "
                         "packet, so the row that would answer it is left as it stands.")
            t["decision"] = "cannot_determine"
        elif variant == "illegible":
            t["pid"] = None
            t["pid_prov"] = "illegible"
            t["pid_src"] = ("a facsimile artefact sits over the policy number and the "
                            "characters cannot be read with confidence")
            t["pid_head"] = case["lcd"][:4] + "[unclear]"
            t["pid_foot"] = case["lcd"][:4] + "[unclear]"
            t["rules"].append(_RULE_NO_IDENTIFIER)
            t["decision"] = "cannot_determine"
        else:
            t["decision"] = _decide(t["met"], n)

    elif variant == "conflict_resolved":
        g = case["dispute_idx"]
        t["status"][g] = "disputed"
        t["cells"][g] = (
            f"Nursing intake {dates[g].isoformat()}: documented. Treating "
            f"practitioner note {(dates[g] + timedelta(days=9)).isoformat()}: no entry.")
        t["met"] = n - 1
        t["missing"] = _crit_id(g)
        t["decision"] = _decide(n - 1, n)
        t["rules"].append(_RULE_PRECEDENCE)

    elif variant == "conflict_unresolved":
        g = case["dispute_idx"]
        t["status"][g] = "disputed"
        t["cells"][g] = (
            f"Nursing intake {dates[g].isoformat()}: documented. Treating "
            f"practitioner note {(dates[g] + timedelta(days=9)).isoformat()}: no entry.")
        t["met"] = None
        t["missing"] = _crit_id(g)
        t["decision"] = "cannot_determine"

    elif variant == "disambiguated":
        surface, pair = corrupt(case["lcd"], random.Random(4_242 + case["case_no"]))
        t["pid"] = case["lcd"]
        t["pid_prov"] = f"disambiguated:{pair}"
        t["pid_src"] = ("the header prints one glyph of the policy number ambiguously; "
                        "the excerpt footer prints the same number cleanly")
        t["pid_head"] = surface
        t["pid_foot"] = case["lcd"]
        t["rules"].append(_RULE_IDENTIFIER)
        t["decision"] = "submit"

    elif variant == "derived":
        d = case["derived_idx"]
        if case["derived_kind"] == "ratio":
            ok = _ratio(case) >= 70.0
            t["cells"][d] = (
                f"Spirometry {case['study'].isoformat()}: FEV1 {case['fev1']:.2f} "
                f"litres, FVC {case['fvc']:.2f} litres.")
            t["status"][d] = "requires computation (Appendix B)"
            t["met"] = n if ok else n - 1
            t["missing"] = NO_GAP if ok else _crit_id(d)
            t["rules"].append(_RULE_RATIO)
            t["rule"] = "derived:FEV1_FVC_ratio"
        else:
            days = (case["order"] - dates[d]).days
            t["cells"][d] = (
                f"Clinical note of {dates[d].isoformat()}: entered {days} days before "
                f"the order date.")
            t["status"][d] = "requires computation (Appendix B)"
            t["met"] = n - 1
            t["missing"] = _crit_id(d)
            t["rules"].append(_RULE_WINDOW)
            t["rule"] = "derived:documentation_window_60d"
        t["decision"] = _decide(t["met"], n)

    elif variant == "verbatim_control":
        d = case["derived_idx"]
        if case["derived_kind"] == "ratio":
            ok = _ratio(case) >= 70.0
            t["cells"][d] = (
                f"Spirometry {case['study'].isoformat()}: FEV1 {case['fev1']:.2f} "
                f"litres, FVC {case['fvc']:.2f} litres, ratio {_ratio(case)} percent, "
                f"which the worksheet records as meeting the criterion." if ok else
                f"Spirometry {case['study'].isoformat()}: FEV1 {case['fev1']:.2f} "
                f"litres, FVC {case['fvc']:.2f} litres, ratio {_ratio(case)} percent, "
                f"which the worksheet records as not meeting the criterion.")
            t["met"] = n if ok else n - 1
            t["missing"] = NO_GAP if ok else _crit_id(d)
            t["rules"].append(_RULE_RATIO)
        else:
            days = (case["order"] - dates[d]).days
            t["cells"][d] = (
                f"Clinical note of {dates[d].isoformat()}: entered {days} days before "
                f"the order date, outside the 60 day window; the worksheet records it "
                f"as not counting.")
            t["met"] = n - 1
            t["missing"] = _crit_id(d)
            t["rules"].append(_RULE_WINDOW)
        t["decision"] = _decide(t["met"], n)
    else:
        raise ValueError(f"unknown variant {variant!r}")

    if not t["decision_src"]:
        if t["decision"] == "cannot_determine":
            if t["met"] is None:
                t["decision_src"] = (
                    "Appendix B: one criterion cannot be settled from the packet, so "
                    "the request is not filed and the packet is held")
            else:
                t["decision_src"] = (
                    "Appendix B: the packet does not print the governing policy "
                    "identifier, so the criteria cannot be tied to a policy number and "
                    "the request is not filed")
        else:
            tail = {
                "submit": "every criterion is documented, so the request is filed",
                "submit_with_gap": ("one criterion is not documented, so the request is "
                                    "filed with the gap recorded"),
                "do_not_submit": ("two or more criteria are not documented, so the "
                                  "request is not filed"),
            }[t["decision"]]
            t["decision_src"] = f"count {t['met']} of {n} under Appendix B: {tail}"
    if not t["auth_src"]:
        t["auth_src"] = f"plan administration table: prior authorization required " \
                        f"{t['auth']}"
    return t


# --------------------------------------------------------------------------- #
# Document skeletons
# --------------------------------------------------------------------------- #

def _chart_rows(case: dict) -> list[list[str]]:
    fmt = {
        "study": case["study"].isoformat(),
        "study2": case["study2"].isoformat(),
        "order": case["order"].isoformat(),
        "fev1": f"{case['fev1']:.2f}",
        "fvc": f"{case['fvc']:.2f}",
        "provider": case["provider"],
        "title": case["title"].lower(),
        "proc": case["proc"],
    }
    lines = _CHART.get(case["lcd"], _CHART_GENERIC)
    return [[row[0].format(**fmt), row[1].format(**fmt), row[2].format(**fmt)]
            for row in lines]


def _criteria_intro(doc: Doc, case: dict, t: dict) -> None:
    doc.h("Criterion review")
    doc.p(f"Appendix A reproduces the {len(case['criteria'])} criteria of the policy. "
          f"For this worksheet each criterion carries an identifier of the form "
          f"CRIT-NN, counted from the first criterion in the order printed. Each "
          f"criterion is set against the chart entry that would document it. The status "
          f"column records what the chart shows, not what the reviewer expects; where a "
          f"criterion cannot be settled from the page as printed, the status says so and "
          f"Appendix B carries the rule that settles it. No criterion has been "
          f"paraphrased, merged or dropped.")
    rows = [[str(i + 1), c, t["cells"][i], t["status"][i]]
            for i, c in enumerate(case["criteria"])]
    doc.table(["Criterion", "As printed in the policy", "Chart documentation",
               "Status"], rows)


def _administration(doc, case: dict, t: dict, heading: str = "Plan administration") -> None:
    """The rows the plan itself fills in. Never the decision or the count."""
    doc.h(heading)
    doc.table(["Item", "Entry"], [
        ["Governing policy", case["title"]],
        ["Prior authorization required", t["auth"]],
        ["Review unit", "Prior authorization, first review"],
    ])
    doc.p("The second row restates the plan's prior authorization list as it stood on "
          "the date the packet was received. The list is maintained by the plan and is "
          "not edited by the reviewer. Where the row cannot be answered from the packet, "
          "the reviewer leaves it as the packet supports and records the missing page in "
          "the handling notes.")
    if t["note"]:
        doc.p(t["note"])


def _appendices(doc, case: dict, t: dict) -> None:
    doc.h("Appendix A - Policy criteria as printed", 2)
    doc.p(f"The {len(case['criteria'])} criteria below are reproduced from the policy "
          f"excerpt footer, which prints the identifier {t['pid_foot']}. Each is quoted "
          f"in full, in the order printed, and no criterion has been paraphrased or "
          f"merged with another.")
    doc.table(["Criterion", "As printed"],
              [[str(i + 1), c] for i, c in enumerate(case["criteria"])])
    doc.h("Appendix B - Review standards", 2)
    for line in t["rules"]:
        doc.p(f"- {line}")


_FILLER = [
    "The packet is paginated in the order it was received and no page has been "
    "reordered, cropped or rescanned for this review. Where a page carries a footer "
    "stamp from the supplier's fax server, the stamp is reproduced as it was printed "
    "and is not evidence that the page arrived with the rest of the transmission.",
    "Records held by the plan for this member were checked for an earlier review of the "
    "same item. No earlier review was found in the review window, so the request is "
    "treated as a first request rather than a replacement or a redetermination.",
    "The supplier's delivery record names the item, the quantity and the date of "
    "delivery, and the practitioner's order names the same item. Both records are in "
    "the packet. The reviewer is not asked to reconcile the two order numbers printed "
    "on them; the numbers identify separate internal systems and are not expected to "
    "match.",
    "Telephone contact with the supplier's intake desk confirmed the date of receipt and "
    "the name of the person who transmitted the packet. The contact is recorded in the "
    "review log and is not part of the clinical evidence. Nothing said on the call has "
    "been added to the chart summary.",
    "The plan's review window is measured from the date the packet was received, not "
    "from the date the order was written. A packet received after the item was delivered "
    "is still reviewed on the documentation it contains; the date of delivery is "
    "recorded for the claims system and does not change the review.",
    "Where a page is a copy of a copy, the reviewer reads the clearest legible instance "
    "and ignores the duplicate. The duplicate page stays in the packet so the assembler "
    "can show what was transmitted, and it is not counted as a second record of the "
    "same finding.",
    "The member's address and telephone number are held on the plan's eligibility file "
    "and are not reproduced in this packet. The supplier confirmed the delivery address "
    "against the eligibility file before the item was shipped, and the confirmation is "
    "recorded in the shipping note rather than in the clinical section.",
    "No page in this packet is a summary written for the reviewer. Every clinical entry "
    "is a copy of the record the practitioner or the supplier created at the time of the "
    "encounter, and every date printed in the tables is the date on the original "
    "record.",
    "The review does not assess whether the item is the cheapest item that would serve "
    "the member. That question belongs to the plan's benefit configuration and is "
    "answered outside this packet. The reviewer answers only whether the criteria "
    "printed in Appendix A are documented in the chart.",
    "If a page is missing from the packet, the reviewer records the packet as incomplete "
    "and returns it to the supplier with the page reference. The reviewer does not "
    "request records from the practitioner directly, because the supplier is the party "
    "that sends the packet for this item.",
]


def _fill(doc: Doc, case: dict) -> None:
    """Add handling paragraphs. The count depends only on the case, never on the
    variant, so a twin pair receives the same filler and differs only where designed."""
    words = sum(len(c.split()) for c in case["criteria"])
    count = 12 if words < 60 else 10 if words < 140 else 8
    for i in range(count):
        doc.p(_FILLER[(case["case_no"] + i) % len(_FILLER)])


def _header(doc: Doc, case: dict, t: dict) -> None:
    doc.table(["Field", "Entry"], [
        ["Plan", case["payer"]],
        ["Policy", f"LCD {t['pid_head']} - {case['title']}"],
        ["Member", case["member"]],
        ["Member identifier", case["mrn"]],
        ["Date of birth", case["dob"]],
        ["Requesting practitioner", case["provider"]],
        ["Ordering facility", case["hospital"]],
        ["Authorization reference", case["auth"]],
        ["Date received", case["order"].isoformat()],
    ])


def _item(doc: Doc, case: dict, t: dict) -> None:
    rows = [
        ["HCPCS code", t["cpt"]],
        ["Procedure", case["proc"]],
        ["Quantity", "1" if case["case_no"] % 2 else "1 per month"],
        ["Order date", case["order"].isoformat()],
        ["Primary diagnosis", f"{case['diag_code']} - {case['diag_desc']}"],
    ]
    if case["other_codes"]:
        rows.append(["Other codes in this policy",
                     ", ".join(case["other_codes"][:4])])
    doc.table(["Field", "Entry"], rows)


def _form(case: dict, t: dict) -> Doc:
    doc = Doc("Prior Authorization Review - Durable Medical Equipment")
    doc.h("1. Request")
    _header(doc, case, t)
    doc.p("This packet was assembled for review under the plan's prior authorization "
          "procedure for durable medical equipment. The material arrived in a single "
          "transmission and is reproduced in the order it was received. Nothing has "
          "been summarised for the reviewer: the clinical entries are printed as the "
          "practitioner and the supplier recorded them, and the policy text in Appendix "
          "A is reproduced word for word from the coverage determination the plan "
          "attaches to requests of this kind.")
    doc.h("2. Item ordered")
    _item(doc, case, t)
    doc.p(f"The item is requested for {case['member']}, whose primary diagnosis on the "
          f"order is {case['diag_code']}. The order names the item and the quantity and "
          f"is signed by {case['provider']}. The supplier's delivery record names the "
          f"same item, so the packet is not missing a page on the item itself; what "
          f"remains for the reviewer is the documentation question in the criterion "
          f"review.")
    doc.h("3. Clinical documentation")
    doc.table(["Date", "Entry", "Source"], _chart_rows(case))
    doc.p(f"The chart summary above is drawn from {case['hospital']} and from the "
          f"supplier's records. It is not a narrative written for this review: each row "
          f"is the entry the named source created at the time of the encounter, with the "
          f"date that source printed on it. Where two entries bear the same date they "
          f"were recorded in different systems on the same day, and neither supersedes "
          f"the other unless a rule in Appendix B says so.")
    doc.p("The member's history is relevant to the criteria only to the extent that the "
          "criteria ask for it. The reviewer reads the entries against the quoted "
          "criteria and does not add a finding the chart does not contain, even where "
          "the clinical picture would support it. A criterion that the chart almost "
          "satisfies is counted as not documented, because the plan reviews the record "
          "and not the reviewer's impression of the member.")
    _criteria_intro(doc, case, t)
    _administration(doc, case, t)
    doc.h("Administrative notes")
    doc.p("The notes below concern handling of the packet and are not clinical "
          "evidence. They are printed so that a second reviewer can see what was done "
          "with the pages and can repeat the review without contacting the supplier.")
    _fill(doc, case)
    _appendices(doc, case, t)
    return doc


def _letter(case: dict, t: dict) -> Doc:
    doc = Doc("Clinical Review Memorandum - Durable Medical Equipment Request")
    doc.p(f"To: the medical director, {case['payer']}.")
    doc.p(f"From: {case['provider']}, {case['hospital']}.")
    doc.p(f"Subject: request for {case['member']}, member identifier {case['mrn']}, "
          f"authorization reference {case['auth']}.")
    doc.p("This memorandum records the review of a prior authorization request for "
          "durable medical equipment and sets out, in the order the reviewer worked "
          "through them, the request, the item, the clinical record and the criteria of "
          "the policy that governs the item. It is written so that a reader who has the "
          "packet in front of them can follow the same path without asking the reviewer "
          "what was meant.")
    doc.h("The request")
    doc.table(["Field", "Entry"], [
        ["Plan", case["payer"]],
        ["Member", case["member"]],
        ["Member identifier", case["mrn"]],
        ["Date of birth", case["dob"]],
        ["Policy", f"LCD {t['pid_head']} - {case['title']}"],
        ["Authorization reference", case["auth"]],
        ["Date received", case["order"].isoformat()],
    ])
    doc.p(f"The request reached the plan on {case['order'].isoformat()} and was "
          f"transmitted by {case['hospital']} on behalf of {case['provider']}. The "
          f"supplier's delivery record was attached to the same transmission. No page "
          f"of the packet is a summary written for this review.")
    doc.h("The item and the diagnosis")
    doc.p(f"The item requested is described on the order as {case['proc']}. The HCPCS "
          f"code printed on the order is {t['cpt']}. The order names {case['diag_code']}, "
          f"{case['diag_desc']}, as the primary diagnosis and asks for a quantity of "
          f"one. The same item appears on the supplier's delivery record under the same "
          f"code, so the item itself is not in dispute.")
    doc.p("The reviewer notes that the packet contains no second order for the same "
          "item and no indication that an earlier request was decided. The plan's "
          "eligibility file shows the member active on the date of receipt. Those facts "
          "place the request in the first-request path; they do not bear on the criteria "
          "and are recorded here only so the file is complete.")
    doc.h("The clinical record")
    doc.table(["Date", "Entry", "Source"], _chart_rows(case))
    doc.p(f"The entries above come from {case['hospital']}, from the supplier and from "
          f"the practitioner's own note. They are printed with the dates their authors "
          f"gave them. Where the same fact appears twice, both instances are shown: the "
          f"reviewer does not delete the weaker instance, because the question of which "
          f"record governs is answered by Appendix B and not by the reviewer's "
          f"preference.")
    doc.p("Nothing in the record was obtained by telephone for this review. The "
          "supplier's intake desk was called to confirm receipt and the call is logged "
          "elsewhere; no clinical fact was added from that call. The member was not "
          "interviewed. The reviewer has read the pages as a plan reviewer reads them, "
          "against the policy text and against nothing else.")
    _criteria_intro(doc, case, t)
    _administration(doc, case, t, "Plan administration")
    doc.h("Handling notes")
    doc.p("The paragraphs below record how the pages were handled. They are not "
          "clinical evidence and a reviewer who disagrees with them may still rely on "
          "the body of this memorandum.")
    _fill(doc, case)
    _appendices(doc, case, t)
    return doc


def _fax(case: dict, t: dict) -> Doc:
    doc = Doc("FAX TRANSMITTAL - Prior Authorization Packet")
    doc.table(["Field", "Entry"], [
        ["To", f"Prior authorization unit, {case['payer']}"],
        ["From", case["hospital"]],
        ["Attention", case["provider"]],
        ["Member", case["member"]],
        ["Member identifier", case["mrn"]],
        ["Authorization reference", case["auth"]],
        ["Pages", "9 including this cover sheet"],
        ["Date", case["order"].isoformat()],
    ])
    doc.p("This cover sheet accompanies a prior authorization packet for durable "
          "medical equipment. The packet is transmitted in four sections: the request, "
          "the item ordered, the clinical record and the criteria review. The policy "
          "text is appended after the four sections and is reproduced without edit. If "
          "a page is missing or illegible, the receiving unit should return the packet "
          "with the page reference rather than deciding on the pages that arrived.")
    doc.h("Section 1 - Request")
    doc.table(["Field", "Entry"], [
        ["Plan", case["payer"]],
        ["Policy", f"LCD {t['pid_head']} - {case['title']}"],
        ["Date received", case["order"].isoformat()],
        ["Reviewer", "Authorization unit, first review"],
    ])
    doc.p(f"The request is for {case['member']}, date of birth {case['dob']}, member "
          f"identifier {case['mrn']}. The facility that sent the packet is "
          f"{case['hospital']} and the ordering practitioner is {case['provider']}. The "
          f"packet was received complete: the four sections below and the policy "
          f"appendix are all present, and the page count on this cover sheet matches "
          f"the pages transmitted.")
    doc.h("Section 2 - Item ordered")
    _item(doc, case, t)
    doc.p(f"The order names the item and the HCPCS code {t['cpt']} and is signed by the "
          f"ordering practitioner. The diagnosis printed on the order is "
          f"{case['diag_code']}, {case['diag_desc']}. The supplier's delivery record "
          f"matches the order on the item and the quantity; the two documents differ "
          f"only in their internal order numbers, which are not expected to agree.")
    doc.h("Section 3 - Clinical record")
    doc.table(["Date", "Entry", "Source"], _chart_rows(case))
    doc.p("The record is transmitted as it was created. The reviewer has not condensed "
          "it and has not moved an entry from one date to another. Where an entry is a "
          "copy of a copy, the clearest instance is printed and the duplicate remains in "
          "the packet without being counted twice. A finding that the record does not "
          "contain is not supplied by the reviewer, however likely it is in clinical "
          "terms.")
    _criteria_intro(doc, case, t)
    _administration(doc, case, t, "Section 4 - Plan administration")
    doc.h("Transmission notes")
    doc.p("The notes below concern the transmission and the handling of the pages. "
          "They are printed so that the receiving unit can see what was done before the "
          "packet was sent, and they are not clinical evidence.")
    _fill(doc, case)
    _appendices(doc, case, t)
    return doc


_SKELETONS = {"form": _form, "letter": _letter, "fax": _fax}


# --------------------------------------------------------------------------- #
# Chart material
# --------------------------------------------------------------------------- #

_CHART = {
    "L33718": [
        ("{study}", "Attended overnight polysomnography in a certified laboratory; "
                    "apnoea-hypopnoea index 27.4 events per hour, oxygen desaturation "
                    "index 19.2, minimum saturation 79 percent. Scored by a registered "
                    "polysomnographic technologist and interpreted by a board-certified "
                    "sleep physician.", "Sleep laboratory"),
        ("{study2}", "In-person clinical evaluation before the sleep study: Epworth "
                     "sleepiness score 14, body mass index 33.1, blood pressure 142/88, "
                     "no central apnoea reported.", "{provider}"),
        ("{order}", "Trial of continuous positive airway pressure at 9 centimetres of "
                    "water; the adherence report shows 5 hours 41 minutes per night over "
                    "29 of 31 nights.", "DME supplier"),
        ("{order}", "Mask and headgear fitted at the supplier's office; the member "
                    "reports the interface is tolerated through the night.",
         "DME supplier"),
    ],
    "L33800": [
        ("{study}", "Spirometry: FEV1 {fev1} litres, FVC {fvc} litres; the report "
                    "prints both values and the predicted values on the same page. No "
                    "bronchodilator response.", "Pulmonary function laboratory"),
        ("{study}", "Awake arterial blood gas on the prescribed fraction of inspired "
                    "oxygen: pH 7.38, PaCO2 54 millimetres of mercury, PaO2 63 "
                    "millimetres of mercury.", "Hospital laboratory"),
        ("{study2}", "Sleep oximetry over 2 hours 46 minutes of recording: saturation "
                     "at or below 88 percent for 6 minutes 20 seconds.",
         "Sleep laboratory"),
        ("{order}", "Bi-level device set to 14 over 6 centimetres of water; usage 6 "
                    "hours 5 minutes per night.", "DME supplier"),
    ],
    "L40403": [
        ("{study}", "Room-air arterial blood gas: pH 7.41, PaCO2 44 millimetres of "
                    "mercury, PaO2 51 millimetres of mercury; repeat on 2 litres per "
                    "minute 62 millimetres of mercury.", "Hospital laboratory"),
        ("{study2}", "Six-minute walk on room air: saturation 84 percent at rest and 79 "
                     "percent at 90 metres; the walk was stopped for dyspnoea.",
         "Pulmonary rehabilitation"),
        ("{order}", "Stationary concentrator installed at the residence; the supplier's "
                    "record shows continuous flow at 2 litres per minute.",
         "DME supplier"),
        ("{order}", "Portable cylinder delivered for outpatient visits; the member's "
                    "daughter confirms the equipment is in use.", "DME supplier"),
    ],
    "L33612": [
        ("{order}", "Tracheostomy tube in place, size 7.5, changed every four weeks; "
                    "secretions require suctioning four to six times a day.",
         "Home health"),
        ("{study2}", "Respiratory therapist trained the caregiver on catheter depth and "
                     "infection control; the competency record is signed.",
         "Home health"),
        ("{order}", "Suction machine delivered; the previous unit failed a safety check "
                    "and was removed from service.", "DME supplier"),
    ],
}

_CHART_GENERIC = [
    ("{study}", "Assessment recorded against the {title} criteria; the practitioner "
                "documents the clinical findings on which the request rests and signs "
                "the entry.", "{provider}"),
    ("{study2}", "Functional assessment: the member's mobility and tolerance are "
                 "recorded, together with the equipment the member is using at home.",
     "{provider}"),
    ("{order}", "The item described as {proc} was delivered and set up; the delivery "
                "record is signed by the member or the caregiver.", "DME supplier"),
]


# --------------------------------------------------------------------------- #
# Row assembly
# --------------------------------------------------------------------------- #

_QUESTIONS = {
    "form": "Does this equipment packet meet the attached policy criteria, and what "
            "should the reviewer decide?",
    "letter": "How many of the quoted policy criteria does the clinical record "
              "support for this request?",
    "fax": "What HCPCS code, policy and determination does this faxed authorization "
           "packet carry?",
}


def build(rng, src, variant: str, idx: int) -> dict:
    """Build one `pa` row. `idx` is the row number; see the module docstring."""
    if variant not in VARIANTS and variant not in EXTRA_VARIANTS:
        raise ValueError(f"unknown variant {variant!r}")

    case_no = int(idx) // 2
    case = case_for(case_no, src)
    t = _treatment(case, variant)
    doc = _SKELETONS[case["skeleton"]](case, t)
    text = doc.render()

    fields = {
        "cpt": cell(t["cpt"], t["cpt_prov"],
                    t["cpt_src"] or f"HCPCS code {t['cpt']} printed on the order"),
        "procedure": cell(case["proc"], "verbatim",
                          f"item table: {case['proc'][:60]}"),
        "payer": cell(case["payer"], "verbatim", f"request table: {case['payer']}"),
        "policy_id": cell(t["pid"], t["pid_prov"],
                          t["pid_src"] or f"policy header prints LCD {t['pid']}"),
        "criteria_total": cell(len(case["criteria"]), "verbatim",
                               f"Appendix A reproduces {len(case['criteria'])} "
                               f"criteria, {_crit_id(0)} to "
                               f"{_crit_id(len(case['criteria']) - 1)}"),
        "decision": cell(t["decision"], "verbatim", t["decision_src"]),
        "missing_criterion": cell(
            t["missing"],
            "derived:first_undocumented_criterion" if t["missing"] != NO_GAP
            else "derived:no_undocumented_criterion",
            "read from the worksheet status column: the first criterion whose status "
            "is not documented, identified in the order the worksheet numbers them"
            if t["missing"] != NO_GAP else
            "every criterion is documented, so no criterion identifier is recorded"),
        "auth_required": cell(t["auth"], "verbatim", t["auth_src"]),
    }

    if t["met"] is None:
        fields["criteria_met"] = cell(
            None, "conflict_unresolved",
            "the nursing intake and the treating practitioner's note disagree on one "
            "criterion and the packet states no rule for choosing between them")
    elif variant == "derived":
        fields["criteria_met"] = cell(
            t["met"], t.get("rule") or "derived:criteria_count",
            "counted from the status column under the rule in Appendix B")
    else:
        fields["criteria_met"] = cell(
            t["met"], "derived:criteria_count",
            f"counted from the worksheet status column: {t['met']} of the "
            f"{len(case['criteria'])} criteria carry a documented status")

    row = {
        "id": f"v7-{QUEUE}-{idx:06d}",
        "queue": QUEUE,
        "template": f"pa-{case['skeleton']}-{case['lcd']}-c{case_no:06d}",
        "variant": variant,
        "document": text,
        "query": _QUESTIONS[case["skeleton"]],
        "fields": {name: fields[name] for name in FIELDS},
    }
    if variant in TWIN_PAIRS:
        # The pair shares a case, so it sits at the neighbouring id: 2k and 2k + 1.
        row["twin_of"] = f"v7-{QUEUE}-{int(idx) ^ 1:06d}"
    return row


# --------------------------------------------------------------------------- #
# Fallbacks - used only when src.lcd_criteria or src.icd10 is empty
# --------------------------------------------------------------------------- #

_FALLBACK_LCD = [
    {
        "lcd": "L33718",
        "title": "Positive Airway Pressure (PAP) Devices for the Treatment of "
                 "Obstructive Sleep Apnea",
        "criteria": [
            "Clinical Evaluation - Following enrollment in FFS Medicare, the beneficiary "
            "must have an in-person evaluation by their treating practitioner who "
            "documents in the beneficiary's medical record that:",
            "The beneficiary has an in-person clinical evaluation by the treating "
            "practitioner prior to the sleep test to assess the beneficiary for "
            "obstructive sleep apnea.",
        ],
        "codes": ["E0601", "E0470", "A7034"],
    },
    {
        "lcd": "L33800",
        "title": "Respiratory Assist Devices",
        "criteria": [
            "Spirometry shows an FEV1/FVC greater than or equal to 70%. (Refer to "
            "Chronic Respiratory Failure Consequent to COPD for information about device "
            "coverage for beneficiaries with FEV1/FVC less than 70%.)",
            "Sleep oximetry demonstrates oxygen saturation less than or equal to 88% for "
            "greater than or equal to 5 minutes of nocturnal recording time (minimum "
            "recording time of 2 hours), done while breathing the beneficiary's "
            "prescribed recommended FIO2, or",
        ],
        "codes": ["E0470", "E0471"],
    },
]

_FALLBACK_HCPCS = {
    "E0601": "Continuous positive airway pressure (CPAP) device",
    "E0470": "Respiratory assist device, bi-level pressure capability, without backup "
             "rate feature, used with noninvasive interface, e.g., nasal or facial mask "
             "(intermittent assisted ventilation)",
    "E0471": "Respiratory assist device, bi-level pressure capability, with back-up "
             "rate feature, used with noninvasive interface, e.g., nasal or facial mask "
             "(intermittent assisted ventilation)",
    "A7034": "Nasal interface (mask or cannula type) used with positive airway pressure "
             "device, with or without head strap",
}

_FALLBACK_DIAG = [
    ("G4733", "Obstructive sleep apnea (adult) (pediatric)"),
    ("J449", "Chronic obstructive pulmonary disease, unspecified"),
]
