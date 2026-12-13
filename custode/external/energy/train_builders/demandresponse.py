#!/usr/bin/env python3
"""Training-row builder: demand-response event report, queue ``demandresponse``.

Rows follow the shared training contract::

    {"id", "queue": "demandresponse", "variant", "template", "document",
     "query", "gold": {field: {"value", "source", "confidence", "provenance"}}}

Fields: ``event_ref`` (id), ``site`` (text), ``window_start`` (date/text),
``window_end`` (date/text), ``baseline_kw`` (number), ``achieved_kw`` (number),
``reduction_kw`` (derived number: baseline_kw less achieved_kw), ``performance``
(derived enum: met / partial / missed / unknown), ``settlement`` (text).  The
delivered change is computed from the two demand quantities and the position is
concluded from the appendix share rule; neither the delivered change nor the
position is ever printed as a labelled answer.  Variants cycle clean, derived,
conflict_resolved, conflict_unresolved, disambiguated, legible_control, absent,
illegible; the pair key is ``idx // 2`` (adjacent rows share one generated case
and one template).  Provenance maps to confidence exactly as in the other
builders: verbatim 0.97, derived:* 0.85, disambiguated:* 0.75, absent /
conflict_unresolved / illegible 0.05 (null).

References (structure and vocabulary only; all wording here is our own):

* FERC Order 745 on demand response compensation --
  https://www.ferc.gov/industries-data/electric/resources/order-no-745
  Borrowed: a demand resource is compared against a baseline it would have
  drawn without the call, which is why this report keeps the baseline beside the
  demand delivered during the window rather than beside an earlier event.
* OpenADR 2.0 specification --
  https://www.openadr.org/specification
  Borrowed: an event notice names a start and a duration that bound the window
  in which demand is to be moved, which is why the window is carried as a start
  and an end beside the demand quantities.
* IEC 62746-10-1:2018 --
  https://webstore.iec.ch/publication/26271
  Borrowed: interval metering travels as time-stamped quantities at a fixed
  cadence, which is why the interval table here is ordered by its stamps.

CLI: ``python train_builders/demandresponse.py --n 250 --out
train/demandresponse.jsonl --seed 20261212`` writes the JSONL corpus after a
grounding self-check.
"""

from __future__ import annotations

import argparse
import json
import random
import re
import sys
from datetime import datetime, timedelta
from pathlib import Path

QUEUE = "demandresponse"
FIELDS = [
    "event_ref",
    "site",
    "window_start",
    "window_end",
    "baseline_kw",
    "achieved_kw",
    "reduction_kw",
    "performance",
    "settlement",
]
VARIANTS = [
    "clean",
    "derived",
    "conflict_resolved",
    "conflict_unresolved",
    "disambiguated",
    "legible_control",
    "absent",
    "illegible",
]
ENUM_FIELDS = {"performance"}
ABSTAIN = {"absent", "conflict_unresolved", "illegible"}
MET_SHARE = 0.10
PARTIAL_SHARE = 0.05

PRECEDENCE_SENTENCE = (
    "Where the event report and the aggregator settlement extract disagree on "
    "the site, the settlement entry, or the end of the window, the aggregator "
    "settlement extract governs and the event report figure is retained only as "
    "a superseded report entry."
)

SITES = [
    "Ashfield Works", "Brambleford Depot", "Campden Mill", "Denby Foundry",
    "Elmsworth Plant", "Fenwick Yard", "Garrowby Store", "Harleston Works",
    "Ingleby Depot", "Kestrelmoor Mill", "Larkfield Foundry", "Mardenhall Plant",
    "Netherby Yard", "Osterley Store", "Pennyfield Works", "Quarrymoor Depot",
    "Rothbury Mill", "Selbyford Foundry", "Thornton Plant", "Uldale Yard",
    "Verwood Store", "Wansbeck Works", "Yarnfield Depot", "Zetland Mill",
]
FIRST_NAMES = [
    "Alden", "Berta", "Caspar", "Dalia", "Emil", "Freya", "Gustav", "Hana",
    "Ivo", "Johanna", "Kilian", "Lena", "Milan", "Nadia", "Oren", "Petra",
    "Ruben", "Saskia", "Tomas", "Ute", "Viktor", "Wren", "Yara", "Zoltan",
]
SURNAMES = [
    "Almers", "Bruckner", "Castell", "Dvorak", "Eberhardt", "Falkner",
    "Grimaldi", "Hartwig", "Iversen", "Janssens", "Kovacs", "Lindqvist",
    "Marchetti", "Nowak", "Ostermann", "Pellizzari", "Quentin", "Rinaldi",
    "Sorensen", "Thalbach", "Urbanek", "Vogel", "Wendland", "Zielinski",
]
INTERVAL_NOTES = [
    "quarter-hour read accepted from the site meter",
    "interval returned after a brief communications retry",
    "interval read during a test of the meter link",
    "interval taken from the meter stored log at the site",
    "interval checked against the site's own sub-meter",
]
AMBIG_KIND = {
    "O": ("letter", "numeral", "0"), "0": ("numeral", "letter", "O"),
    "1": ("numeral", "letter", "I"), "I": ("letter", "numeral", "1"),
    "5": ("numeral", "letter", "S"), "S": ("letter", "numeral", "5"),
    "8": ("numeral", "letter", "B"), "B": ("numeral", "letter", "8"),
    "2": ("numeral", "letter", "Z"), "Z": ("numeral", "letter", "2"),
}
ABSENT_TARGETS = ["event_ref", "settlement", "site"]
ILLEGIBLE_TARGETS = ["event_ref", "settlement", "site", "window_end"]
CONFLICT_TARGETS = ["site", "settlement", "window_end"]

# Generic desk prose.  Deliberately free of every gold value, of the word
# "performance", of "reduction", and of the enum words.
INTRO = [
    "This report brings together the utility's call for a demand event at one site with the interval metering recorded while the call was in force, and it is filed with the site's participation record for that call.",
    "The site named in the summary takes part in the demand programme under a standing agreement with the utility, and the call was issued under that agreement.",
    "The report is compiled by the operations desk from the call notice and the interval data returned by the site meter while the event was running.",
    "Each figure kept in the report preserves the wording of the record that produced it, together with the interval the figure belongs to.",
    "Nothing in the report is projected from an earlier event or from a forecast; every figure describes the interval printed beside it.",
    "The call notice and the interval data are placed one above the other so that a reviewer can compare the demand the site was asked to move with the demand the meter actually recorded.",
    "A reader who wants to follow the event should read the baseline first and then the demand delivered in the window, because the desk compares the two in that order.",
    "The report covers one called event at one site; intervals belonging to other sites or to other calls are filed under their own reports.",
    "The compiled copy is filed with the participation agreement, the interval download, and the settlement advice for the event.",
    "Where a record states a quantity in a unit other than the unit of the summary, the desk applies the conversion written in the appendix rather than rewriting the record.",
]
EVENT = [
    "The call notice names the window during which the site was asked to move demand, and the notice is reproduced with the window it named.",
    "Interval data arrives from the site meter every quarter hour while the call is in force, and the desk keeps the intervals in the order the meter produced them.",
    "Demand recorded before the window opens is the site's ordinary running level and is kept apart from the demand recorded inside the window.",
    "The baseline is the demand the site would have drawn without the call, agreed in advance under the participation agreement held at the site.",
    "Credits and charges for the event sit in the settlement advice and are not mixed with the demand figures kept here.",
    "The desk does not smooth an interval reading to a round figure; the interval is transcribed exactly as the meter reported it.",
    "Where an interval is missing, the gap is left visible and is not filled from a neighbouring interval.",
    "The delivered demand is taken from the interval download and the baseline from the participation agreement, without mixing the two sources.",
    "A window that crosses a clock change is read with its dates and times rather than in clock order alone.",
    "The desk does not adjust a delivered demand to match what was expected of the site; the recorded interval is written as it stands.",
]
INTEGRITY = [
    "Interval data arrives from the site meter over the automatic reading link and, less often, from a field visit to the meter itself.",
    "The desk matches each interval to the site and the meter it belongs to before the interval is added to this report.",
    "An interval that cannot be matched with confidence is held aside and is not written into the report until the matching question is settled.",
    "Duplicate intervals of the same meter at the same time are recognised and filed only once.",
    "Where two records describe the same quantity, the desk keeps the wording of the record that the appendix names as governing.",
    "Times are local to the site, so intervals taken across a clock change are read with their dates rather than in clock order alone.",
    "The desk does not correct a doubtful interval from memory; the interval is queried and the answer is filed with the report.",
    "The original records are retained behind the compiled report so that any figure can be traced back to the record that supplied it.",
    "Corrections received after compilation are added as a further entry rather than written over an earlier line.",
    "The report deliberately keeps an unsettled interval visible, because a gap that has been smoothed away afterwards cannot be explained.",
]
AUDIT = [
    "The compiled report is retained with the participation agreement, the interval download, and the settlement advice for the event.",
    "A reviewer can trace each figure in the summary back to the record named beside it in the tables that follow.",
    "Retention follows the desk normal period for demand records, after which the file passes to the archive store.",
    "Access to the file is limited to the operations desk, the site's metering team, and auditors working on this event.",
    "Questions about this report are sent to the desk that compiled it, quoting the document reference in the heading rather than an interval time.",
    "The compiler name is recorded in the heading so that questions about compilation choices have a named contact at the desk.",
    "No entry is removed from the filed copy after compilation; later information is added as a supplement at the end.",
    "The arithmetic in the summary is checked against the two records before the report is filed with the agreement.",
    "Where a reported unit differs from the unit of the summary, the appendix records the conversion the desk applies.",
    "Copies printed for operational use are marked as copies, while the filed electronic copy remains the copy of record.",
]
CLOSING = [
    "Readers should quote the site and the window from the summary when they question how a called event was counted.",
    "A question about an event should refer to the interval at which a demand was recorded, rather than only to the summary figure.",
    "Contacts for the utility's operations team are held in the desk directory and are not reproduced in this report.",
    "The desk asks the metering team to report a missing interval as soon as the gap is noticed, rather than reconstructing it later.",
    "A figure that has been superseded by a corrected entry is marked as superseded rather than deleted from the copy of record.",
    "Forecasts are not used to fill a missing interval, baseline, or window anywhere in this report.",
    "Anyone filing a supplement should state the record and the interval at which the supplemented figure was produced.",
    "The appendix that ends this report states, in the desk own procedure, how the two demand quantities are compared and how a quantity in another unit is converted.",
]


def confidence_for(provenance: str) -> float:
    if provenance in ("verbatim", "verbatim_number"):
        return 0.97
    if provenance.startswith("derived"):
        return 0.85
    if provenance.startswith("disambiguated"):
        return 0.75
    if provenance in ABSTAIN:
        return 0.05
    raise ValueError(f"unknown provenance {provenance!r}")


def cell(value, provenance: str, source: str) -> dict:
    conf = confidence_for(provenance)
    if provenance in ABSTAIN and value is not None:
        raise ValueError(f"{provenance!r} must be null, got {value!r}")
    if provenance not in ABSTAIN and value is None:
        raise ValueError(f"{provenance!r} must carry a value")
    return {"value": value, "source": source, "confidence": conf, "provenance": provenance}


def _fmt(field: str, value) -> str:
    if field in ("baseline_kw", "achieved_kw", "reduction_kw"):
        return f"{value:.1f}"
    return str(value)


def _performance(reduction_kw: float, baseline_kw: float) -> str:
    if baseline_kw <= 0:
        return "unknown"
    share = reduction_kw / baseline_kw
    if share >= MET_SHARE:
        return "met"
    if share >= PARTIAL_SHARE:
        return "partial"
    return "missed"


def _case(pair_key: int, seed: int) -> dict:
    rng = random.Random(seed * 1000003 + pair_key * 7919 + 17)
    site = rng.choice(SITES)
    sites_left = [s for s in SITES if s != site]
    site_alt = rng.choice(sites_left)
    ambig_char = rng.choice(list(AMBIG_KIND))
    digits = "0123456789"
    letters = "ABCDEFGHJKLMNPQRSTUVWXYZ"
    block = [rng.choice(digits), rng.choice(digits), ambig_char,
             rng.choice(digits), rng.choice(letters), rng.choice(digits)]
    event_ref = "DR-2026-" + "".join(block)
    month = rng.randint(1, 12)
    day = rng.randint(1, 24)
    start = datetime(2026, month, day, rng.randint(11, 19), rng.choice([0, 15, 30, 45]))
    duration = rng.choice([60, 90, 120, 180])
    end = start + timedelta(minutes=duration)
    window_start = start.strftime("%Y-%m-%d %H:%M")
    window_end = end.strftime("%Y-%m-%d %H:%M")
    end_alt = end + timedelta(minutes=rng.choice([15, 30, 45]))
    window_end_alt = end_alt.strftime("%Y-%m-%d %H:%M")
    baseline_kw = round(rng.uniform(800.0, 30000.0), 1)
    band = rng.choice(["met", "partial", "missed"])
    if band == "met":
        share = rng.uniform(0.12, 0.30)
    elif band == "partial":
        share = rng.uniform(0.055, 0.09)
    else:
        share = rng.uniform(0.01, 0.04)
    achieved_kw = round(baseline_kw * (1.0 - share), 1)
    reduction_kw = round(baseline_kw - achieved_kw, 1)
    performance = _performance(reduction_kw, baseline_kw)
    baseline_mw = round(baseline_kw / 1000.0, 4)
    settlement = f"EUR {rng.randint(1000, 90000)}.{rng.randint(0, 99):02d}"
    settlement_alt = f"EUR {rng.randint(1000, 90000)}.{rng.randint(0, 99):02d}"
    while settlement_alt == settlement:
        settlement_alt = f"EUR {rng.randint(1000, 90000)}.{rng.randint(0, 99):02d}"
    reserved = {f"{baseline_kw:.1f}", f"{achieved_kw:.1f}", f"{reduction_kw:.1f}"}
    interval = []
    t = start - timedelta(minutes=30)
    for _ in range(6):
        while True:
            kw = round(baseline_kw * rng.uniform(0.6, 1.15), 1)
            if f"{kw:.1f}" not in reserved:
                break
        interval.append({
            "stamp": t.strftime("%Y-%m-%d %H:%M"),
            "kw": kw,
            "note": rng.choice(INTERVAL_NOTES),
        })
        t += timedelta(minutes=15)
    return {
        "event_ref": event_ref,
        "ambig_char": ambig_char,
        "ambig_kind": AMBIG_KIND[ambig_char],
        "ambig_pair": f"{ambig_char}/{AMBIG_KIND[ambig_char][2]}",
        "site": site,
        "site_alt": site_alt,
        "window_start": window_start,
        "window_end": window_end,
        "window_end_alt": window_end_alt,
        "baseline_kw": baseline_kw,
        "baseline_mw": baseline_mw,
        "achieved_kw": achieved_kw,
        "reduction_kw": reduction_kw,
        "performance": performance,
        "settlement": settlement,
        "settlement_alt": settlement_alt,
        "interval": interval,
        "doc_ref": f"DRS-2026-{rng.randint(10000, 99999)}",
    }


def _para(rng: random.Random, bank: list, n: int) -> str:
    return " ".join(rng.sample(bank, n))


def _appendix(with_precedence: bool) -> list:
    lines = [
        "## Appendix — how this report is read",
        "",
        "### A.1 Comparing the delivered demand with the baseline",
        "",
        "The desk sets the baseline demand beside the demand delivered inside the "
        "window and works out the difference between them, taking the baseline as "
        "the basis for the comparison. The difference is judged as a share of the "
        "baseline:",
        "",
        "| Difference from the baseline | Treatment of the event |",
        "| --- | --- |",
        "| more than one tenth of the baseline | the event is counted as fully delivered |",
        "| at least one twentieth and no more than one tenth | the event is counted as partly delivered |",
        "| less than one twentieth | the event is counted as not delivered |",
        "",
        "The share is worked out on the baseline, not on the delivered demand, and "
        "is not rounded before the band is chosen. An event whose baseline is not "
        "on file leaves the position open.",
        "",
        "### A.2 Units and settlement",
        "",
        "Demand is stated in kilowatts in the summary. Where the register download "
        "or the participation agreement states a demand in megawatts, the desk "
        "converts at one megawatt equals one thousand kilowatts and does not alter "
        "the other figure. Settlement entries are carried in euros exactly as the "
        "aggregator supplied them.",
        "",
        "### A.3 Sources in this report",
        "",
    ]
    src = (
        "Each figure in the summary is taken from the record named beside it. "
        "The interval download is the utility's metered record for the event."
    )
    if with_precedence:
        src += " " + PRECEDENCE_SENTENCE
    lines.append(src)
    lines += [
        "",
        "### A.4 Unreadable entries",
        "",
        "Where a printed entry in a scanned record cannot be read, the report "
        "transcribes that entry as unreadable rather than estimating it from the "
        "surrounding lines. An estimated entry is never written into the summary "
        "or the interval table. Readers who find an unreadable entry should ask "
        "the compiling desk for the original record.",
        "",
    ]
    return lines


def _label_line(case: dict, variant: str):
    """None, or (line, is_disambiguation_note) for the disambiguated twins."""
    if variant not in ("disambiguated", "legible_control"):
        return None, False
    if variant == "legible_control":
        line = ("| Label print | Characters are printed in the standard report font and are "
                "coded as a single reference string on the event label. |")
        return line, False
    ch = case["ambig_char"]
    true_kind, alt_kind, alt_char = case["ambig_kind"]
    block = case["event_ref"].split("-")[-1]
    exemplified = "-".join(block)
    pos = block.index(ch)
    ordinal = ["first", "second", "third", "fourth", "fifth", "sixth"][pos]
    line = (
        f"| Label read-back | The final block is read back as {exemplified}; the {ordinal} "
        f"symbol of that block is the {true_kind} {ch}, not the {alt_kind} {alt_char}. |"
    )
    return line, True


def _render(idx: int, seed: int):
    variant = VARIANTS[idx % len(VARIANTS)]
    pair_key = idx // 2
    template_idx = pair_key % 3
    template = ["demandresponse-form-a", "demandresponse-memo-b", "demandresponse-extract-c"][template_idx]
    case = _case(pair_key, seed)
    doc_rng = random.Random(seed * 99991 + pair_key * 104729 + 12345)
    compiler = f"{doc_rng.choice(FIRST_NAMES)} {doc_rng.choice(SURNAMES)}"
    intro = _para(doc_rng, INTRO, 7)
    event = _para(doc_rng, EVENT, 7)
    integrity = _para(doc_rng, INTEGRITY, 7)
    audit = _para(doc_rng, AUDIT, 7)
    closing = _para(doc_rng, CLOSING, 5)

    hide = ABSENT_TARGETS[pair_key % len(ABSENT_TARGETS)] if variant == "absent" else None
    obscure = ILLEGIBLE_TARGETS[pair_key % len(ILLEGIBLE_TARGETS)] if variant == "illegible" else None
    conflict_target = CONFLICT_TARGETS[pair_key % len(CONFLICT_TARGETS)] if variant.startswith("conflict") else None
    derived_unit = variant == "derived"

    SUMMARY_ORDER = ("event_ref", "site", "window_start", "window_end",
                     "baseline_kw", "achieved_kw", "settlement")
    LABELS = {
        "event_ref": "Event reference",
        "site": "Site",
        "window_start": "Window start",
        "window_end": "Window end",
        "baseline_kw": "Baseline demand",
        "achieved_kw": "Delivered demand",
        "settlement": "Settlement",
    }

    def shown_value(field: str):
        if hide == field:
            return None
        if obscure == field:
            return "[illegible]"
        if field == "event_ref":
            return case["event_ref"]
        if field == "site":
            return case["site_alt"] if conflict_target == "site" else case["site"]
        if field == "window_start":
            return case["window_start"]
        if field == "window_end":
            return case["window_end_alt"] if conflict_target == "window_end" else case["window_end"]
        if field == "baseline_kw":
            if derived_unit:
                return f"{case['baseline_mw']:.4f} MW"
            return f"{case['baseline_kw']:.1f} kW"
        if field == "achieved_kw":
            return f"{case['achieved_kw']:.1f} kW"
        if field == "settlement":
            return case["settlement_alt"] if conflict_target == "settlement" else case["settlement"]
        raise ValueError(field)

    def label_value(field: str):
        label = LABELS[field]
        if field == "baseline_kw" and derived_unit:
            label = "Baseline demand (reported in MW)"
        return label, shown_value(field)

    line_by_field: dict = {}

    def summary_table(segment_style: bool) -> list:
        lines = []
        if segment_style:
            seg = {"event_ref": "Header", "site": "Header", "window_start": "Notice",
                   "window_end": "Notice", "baseline_kw": "Baseline",
                   "achieved_kw": "Demand", "settlement": "Settlement"}
            meaning = {"event_ref": "event reference", "site": "site",
                       "window_start": "window start", "window_end": "window end",
                       "baseline_kw": "baseline demand", "achieved_kw": "delivered demand",
                       "settlement": "settlement entry"}
            lines += ["| Line | Meaning | Entry |", "| --- | --- | --- |"]
            for field in SUMMARY_ORDER:
                _label, value = label_value(field)
                if value is None:
                    continue
                line = f"| {seg[field]} | {meaning[field]} | {value} |"
                lines.append(line)
                if conflict_target != field and obscure != field and hide != field:
                    line_by_field[field] = line
        else:
            lines += ["| Field | Entry |", "| --- | --- |"]
            for field in SUMMARY_ORDER:
                label, value = label_value(field)
                if value is None:
                    continue
                line = f"| {label} | {value} |"
                lines.append(line)
                if conflict_target != field and obscure != field and hide != field:
                    line_by_field[field] = line
        return lines

    def extract_table() -> list:
        rows = [
            ("event_ref", "| Header | event reference | " + case["event_ref"] + " |"),
            ("site", "| Header | site | " + case["site"] + " |"),
            ("window_start", "| Header | window start | " + case["window_start"] + " |"),
            ("window_end", "| Header | window end | " + case["window_end"] + " |"),
            ("baseline_kw", f"| Baseline | baseline demand | {case['baseline_kw']:.1f} kW |"),
            ("achieved_kw", f"| Demand | delivered demand | {case['achieved_kw']:.1f} kW |"),
            ("settlement", "| Settlement | settlement entry | " + case["settlement"] + " |"),
        ]
        lines = ["| Line | Meaning | Value in the extract |", "| --- | --- | --- |"]
        for field, line in rows:
            lines.append(line)
            line_by_field[field + "__ext"] = line
        return lines

    ordered = list(reversed(case["interval"])) if derived_unit else list(case["interval"])
    interval_lines = []
    for r in ordered:
        interval_lines.append(f"| {r['stamp']} | {r['kw']:.1f} | {r['note']} |")

    def interval_table() -> list:
        head = ["| Interval start | Demand (kW) | Note |", "| --- | --- | --- |"]
        return head + interval_lines

    first_date = case["interval"][0]["stamp"]
    compile_date = (datetime.strptime(first_date, "%Y-%m-%d %H:%M") + timedelta(days=1)).strftime("%Y-%m-%d")

    def control_table() -> list:
        return [
            "| Document control | Entry |",
            "| --- | --- |",
            f"| Document reference | {case['doc_ref']} |",
            f"| Compiled | {compile_date} by {compiler}, operations desk |",
            "| Pages | 4 including the appendix |",
            "| Records filed behind this report | participation agreement, interval download, settlement advice |",
        ]

    label_line, _is_disambig_note = _label_line(case, variant)

    def label_table() -> list:
        return ["| Label check | Entry |", "| --- | --- |", label_line]

    def conflict_block() -> list:
        return (["## Aggregator settlement extract", "",
                 "The aggregator transmitted the following entries for the same event; "
                 "they are reproduced here exactly as received.", ""]
                + extract_table() + [""])

    def label_block() -> list:
        return ["## Event label", ""] + label_table() + [""]

    lines: list = []
    if template_idx == 0:
        lines += [f"# Demand-response event report — {case['doc_ref']}", "", intro, ""]
        lines += ["## Document control", ""] + control_table() + [""]
        title = "Event summary" if not conflict_target else "Report summary"
        lines += [f"## {title}", ""] + summary_table(segment_style=False) + [""]
        if variant.startswith("conflict"):
            lines += conflict_block()
        if label_line:
            lines += label_block()
        lines += ["## Interval readings", ""] + interval_table() + [""]
        lines += [event, "", integrity, "", audit, "", closing, ""]
    elif template_idx == 1:
        lines += [
            "# Demand memorandum — event reconciliation", "",
            f"To: operations desk file ({case['doc_ref']})", "",
            f"From: {compiler}, operations desk", "",
            f"Date: {compile_date}", "",
            "Subject: comparison of the delivered demand with the baseline for the event below", "",
            intro, "", event, "",
        ]
        title = "Report summary" if conflict_target else "Event facts"
        lines += [f"## {title}", ""] + summary_table(segment_style=False) + [""]
        if variant.startswith("conflict"):
            lines += conflict_block()
        if label_line:
            lines += label_block()
        lines += ["## Interval readings", ""] + interval_table() + [""]
        lines += [integrity, "", audit, "", closing, ""]
    else:
        lines += [f"# Demand event extract read against the call notice — {case['doc_ref']}", "", intro, ""]
        if conflict_target:
            lines += ["## Report summary", ""] + summary_table(segment_style=False) + [""]
            lines += conflict_block()
        else:
            lines += ["## Decoded call lines", ""] + summary_table(segment_style=True) + [""]
        if label_line:
            lines += label_block()
        lines += ["## Interval readings", ""] + interval_table() + [""]
        lines += [event, "", integrity, "", audit, "", closing, ""]

    lines += _appendix(with_precedence=(variant == "conflict_resolved"))
    document = "\n".join(lines).strip() + "\n"

    # ---- gold -------------------------------------------------------------
    gold: dict = {}

    def governing_line(field: str) -> str:
        if conflict_target == field:
            return line_by_field[field + "__ext"]
        return line_by_field[field]

    alt_fmt = None
    if conflict_target == "site":
        alt_fmt = case["site_alt"]
    elif conflict_target == "settlement":
        alt_fmt = case["settlement_alt"]
    elif conflict_target == "window_end":
        alt_fmt = case["window_end_alt"]

    target_fmt = None
    if hide in ("event_ref", "settlement", "site"):
        target_fmt = str(case[hide])
    if obscure in ("event_ref", "settlement", "site", "window_end"):
        target_fmt = str(case[obscure])

    label_words = {
        "event_ref": "event reference",
        "site": "site",
        "window_start": "window start",
        "window_end": "window end",
        "baseline_kw": "baseline demand",
        "achieved_kw": "delivered demand",
        "settlement": "settlement entry",
    }
    direct_values = {
        "event_ref": case["event_ref"],
        "site": case["site"],
        "window_start": case["window_start"],
        "window_end": case["window_end"],
        "baseline_kw": case["baseline_kw"],
        "achieved_kw": case["achieved_kw"],
        "settlement": case["settlement"],
    }
    for field in SUMMARY_ORDER:
        label_word = label_words[field]
        if hide == field:
            gold[field] = cell(None, "absent",
                               f"No {label_word} is printed anywhere in this report; the summary, "
                               f"the interval table, and the appendix carry no such entry.")
        elif obscure == field:
            gold[field] = cell(None, "illegible",
                               f"The printed {label_word} entry is obscured in the scanned record "
                               f"and transcribed only as unreadable, so it cannot be settled.")
        elif variant == "conflict_unresolved" and conflict_target == field:
            gold[field] = cell(None, "conflict_unresolved",
                               f"Two records in this report print different values for the {label_word} "
                               f"and the report states no precedence between them, so neither governs.")
        elif field == "baseline_kw" and derived_unit:
            gold[field] = cell(case["baseline_kw"], "derived:mw_to_kw", line_by_field[field])
        elif field == "event_ref" and variant == "disambiguated":
            gold[field] = cell(case["event_ref"], f"disambiguated:{case['ambig_pair']}", label_line)
        else:
            gold[field] = cell(direct_values[field], "verbatim", governing_line(field))

    anchor_line = governing_line("baseline_kw")
    gold["reduction_kw"] = cell(case["reduction_kw"], "derived:reduction", anchor_line)
    gold["performance"] = cell(case["performance"], "derived:performance", anchor_line)
    gold = {field: gold[field] for field in FIELDS}

    queries = [
        "Using this demand-response event report, give the event reference, the site, the window start and end, the baseline and delivered demand in kilowatts, the change achieved in kilowatts, how the event is counted, and the settlement entry.",
        "From the demand event report, report the event reference and site, the window during which demand was called, the baseline and the delivered demand in kilowatts, the change between them, how the event is treated, and the settlement entry.",
        "Read the demand reconciliation and state the event reference, site and window, the baseline and delivered demand in kilowatts, the change achieved, how the event is counted, and the settlement entry.",
    ]
    row = {
        "id": f"demandresponse-{idx:06d}",
        "queue": QUEUE,
        "variant": variant,
        "template": template,
        "document": document,
        "query": queries[pair_key % len(queries)],
        "gold": gold,
    }
    meta = {
        "idx": idx,
        "pair_key": pair_key,
        "template_idx": template_idx,
        "hide": hide,
        "obscure": obscure,
        "conflict_target": conflict_target,
        "alt_fmt": alt_fmt,
        "target_fmt": target_fmt,
        "baseline_mw": case["baseline_mw"],
        "baseline_kw": case["baseline_kw"],
        "achieved_kw": case["achieved_kw"],
        "reduction_kw": case["reduction_kw"],
        "performance": case["performance"],
        "label_line": label_line,
        "case_ref": case["event_ref"],
        "derived_unit": derived_unit,
    }
    return row, meta


def build_row(idx: int, seed: int = 20261212) -> dict:
    row, _meta = _render(idx, seed)
    return row


def _check_row(row: dict, meta: dict) -> None:
    doc = row["document"]
    rid = row["id"]
    words = len(doc.split())
    if not (900 <= words <= 1600):
        raise ValueError(f"{rid}: document word count {words} outside 900-1600")
    separators = len(re.findall(r"(?m)^\|[\s:\-|]+\|$", doc))
    if separators < 2:
        raise ValueError(f"{rid}: fewer than two tables ({separators})")
    if "## Appendix" not in doc:
        raise ValueError(f"{rid}: appendix heading missing")
    if list(row.keys()) != ["id", "queue", "variant", "template", "document", "query", "gold"]:
        raise ValueError(f"{rid}: row keys {list(row.keys())}")
    if row["queue"] != QUEUE or row["variant"] not in VARIANTS:
        raise ValueError(f"{rid}: bad queue/variant")
    if list(row["gold"].keys()) != FIELDS:
        raise ValueError(f"{rid}: gold fields {list(row['gold'].keys())}")
    low = doc.lower()
    for banned in ("performance", "reduction"):
        if banned in low:
            raise ValueError(f"{rid}: derived field name {banned!r} printed in document")
    for token in ("met", "partial", "missed"):
        if re.search(rf"\b{token}\b", low):
            raise ValueError(f"{rid}: derived enum token {token!r} printed in document")

    nulls = []
    for field in FIELDS:
        c = row["gold"][field]
        if list(c.keys()) != ["value", "source", "confidence", "provenance"]:
            raise ValueError(f"{rid}.{field}: cell keys {list(c.keys())}")
        if c["confidence"] != confidence_for(c["provenance"]):
            raise ValueError(f"{rid}.{field}: confidence/provenance mismatch")
        if c["provenance"] in ABSTAIN:
            nulls.append(field)
            if c["value"] is not None:
                raise ValueError(f"{rid}.{field}: abstention provenance with a value")
            if len(c["source"]) < 15:
                raise ValueError(f"{rid}.{field}: null source too short")
            if field in ENUM_FIELDS:
                raise ValueError(f"{rid}.{field}: enum field must never be null")
            continue
        if c["value"] is None:
            raise ValueError(f"{rid}.{field}: committed provenance with null value")
        if len(c["source"]) < 8 or c["source"] not in doc:
            raise ValueError(f"{rid}.{field}: source is not a document substring")
        if field in ENUM_FIELDS:
            if c["value"] != _performance(meta["reduction_kw"], meta["baseline_kw"]):
                raise ValueError(f"{rid}.{field}: position does not follow from the share rule")
        elif field == "baseline_kw" and meta["derived_unit"]:
            if f"{meta['baseline_mw']:.4f} MW" not in c["source"]:
                raise ValueError(f"{rid}.{field}: derived quantity source lacks the MW figure")
            if c["value"] != round(meta["baseline_mw"] * 1000.0, 1):
                raise ValueError(f"{rid}.{field}: derived quantity does not recompute")
        elif field == "reduction_kw":
            if c["value"] != round(meta["baseline_kw"] - meta["achieved_kw"], 1):
                raise ValueError(f"{rid}.{field}: difference does not recompute")
            if _fmt(field, c["value"]) in doc:
                raise ValueError(f"{rid}.{field}: derived difference printed in document")
        else:
            if _fmt(field, c["value"]) not in doc:
                raise ValueError(f"{rid}.{field}: value {_fmt(field, c['value'])!r} not printed")

    variant = row["variant"]
    expected_nulls = {
        "clean": 0, "derived": 0, "conflict_resolved": 0, "disambiguated": 0,
        "legible_control": 0, "absent": 1, "illegible": 1, "conflict_unresolved": 1,
    }[variant]
    if len(nulls) != expected_nulls:
        raise ValueError(f"{rid}: variant {variant} has nulls {nulls}, expected {expected_nulls}")
    if variant == "absent":
        if row["gold"][meta["hide"]]["provenance"] != "absent":
            raise ValueError(f"{rid}: absent target provenance wrong")
        if meta["target_fmt"] and meta["target_fmt"] in doc:
            raise ValueError(f"{rid}: absent value {meta['target_fmt']!r} leaks into document")
    if variant == "illegible":
        target = meta["obscure"]
        if row["gold"][target]["provenance"] != "illegible":
            raise ValueError(f"{rid}: illegible target provenance wrong")
        if "[illegible]" not in doc:
            raise ValueError(f"{rid}: illegible marker missing")
        if meta["target_fmt"] and meta["target_fmt"] in doc:
            raise ValueError(f"{rid}: illegible value {meta['target_fmt']!r} leaks into document")
    if variant.startswith("conflict"):
        if meta["alt_fmt"] not in doc:
            raise ValueError(f"{rid}: conflicting alternative value missing from document")
        if variant == "conflict_resolved":
            if PRECEDENCE_SENTENCE not in doc:
                raise ValueError(f"{rid}: precedence sentence missing")
            if row["gold"][meta["conflict_target"]]["provenance"] != "verbatim":
                raise ValueError(f"{rid}: resolved conflict target must be verbatim")
        else:
            if PRECEDENCE_SENTENCE in doc:
                raise ValueError(f"{rid}: precedence sentence present in unresolved twin")
            if row["gold"][meta["conflict_target"]]["provenance"] != "conflict_unresolved":
                raise ValueError(f"{rid}: unresolved conflict target provenance wrong")
    if variant == "derived":
        if row["gold"]["baseline_kw"]["provenance"] != "derived:mw_to_kw":
            raise ValueError(f"{rid}: derived variant lacks the megawatt conversion")
        stamps = re.findall(r"(?m)^\| (\d{4}-\d{2}-\d{2} \d{2}:\d{2}) \|", doc)
        if stamps == sorted(stamps):
            raise ValueError(f"{rid}: derived variant interval table is not shuffled")
    if variant == "disambiguated":
        c = row["gold"]["event_ref"]
        if not c["provenance"].startswith("disambiguated:") or c["confidence"] != 0.75:
            raise ValueError(f"{rid}: disambiguated reference provenance wrong")
    if variant == "legible_control":
        c = row["gold"]["event_ref"]
        if c["provenance"] != "verbatim":
            raise ValueError(f"{rid}: legible control reference must be verbatim")
        if "Label read-back" in doc:
            raise ValueError(f"{rid}: legible control carries a read-back note")
    if variant in ("clean", "legible_control", "conflict_resolved"):
        if row["gold"]["baseline_kw"]["provenance"] != "verbatim":
            raise ValueError(f"{rid}: baseline demand must be verbatim in {variant}")


def _check_pairs(rows: list, metas: list) -> None:
    for start in range(0, len(rows) - 1, 2):
        a, b = rows[start], rows[start + 1]
        ma, mb = metas[start], metas[start + 1]
        if ma["pair_key"] != mb["pair_key"]:
            raise ValueError(f"{a['id']}/{b['id']}: pair key mismatch")
        if a["template"] != b["template"]:
            raise ValueError(f"{a['id']}/{b['id']}: twin template mismatch")
        if ma["case_ref"] != mb["case_ref"]:
            raise ValueError(f"{a['id']}/{b['id']}: twin case mismatch")
        pair = (a["variant"], b["variant"])
        if pair == ("conflict_resolved", "conflict_unresolved"):
            cleaned = a["document"].replace(" " + PRECEDENCE_SENTENCE, "")
            if cleaned != b["document"]:
                raise ValueError(f"{a['id']}/{b['id']}: conflict twins differ beyond the precedence sentence")
        if pair == ("disambiguated", "legible_control"):
            if ma["label_line"] and mb["label_line"] and ma["label_line"] in a["document"]:
                cleaned = a["document"].replace(ma["label_line"], mb["label_line"])
                if cleaned != b["document"]:
                    raise ValueError(f"{a['id']}/{b['id']}: glyph twins differ beyond the label line")


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Build demandresponse training rows (demand-response event report).")
    parser.add_argument("--n", type=int, default=250)
    parser.add_argument("--out", default="train/demandresponse.jsonl")
    parser.add_argument("--seed", type=int, default=20261212)
    args = parser.parse_args(argv)
    if args.n <= 0:
        parser.error("--n must be positive")

    rows, metas = [], []
    for idx in range(args.n):
        row, meta = _render(idx, args.seed)
        _check_row(row, meta)
        rows.append(row)
        metas.append(meta)
    _check_pairs(rows, metas)

    out_path = Path(args.out)
    if str(out_path.parent) not in ("", "."):
        out_path.parent.mkdir(parents=True, exist_ok=True)
    with out_path.open("w", encoding="utf-8") as fh:
        for row in rows:
            fh.write(json.dumps(row, ensure_ascii=False) + "\n")
    print(f"wrote {len(rows)} rows to {out_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
