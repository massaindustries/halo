#!/usr/bin/env python3
"""Trim calibration-0079's document under the 1,900-word target without disturbing 0080."""
import json, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
P = os.path.join(HERE, "cases_train", "calibration", "calibration-0079.json")

CUTS = [
    " Other meters visited at the same plant on the same day are recorded on separate certificates and are not reproduced here.",
    " The reference procedure is itself checked against the owner's working instruction whenever the barometer is recalibrated, and its record was current on the day of the visit.",
    " Handling marks and transport notes are copied from the work order and are not rewritten by the metrology desk.",
    " Where the laboratory and the register record different figures for the same visit, the reader is directed to the appendix rather than left to choose between them.",
    " A reviewer who finds a reading that looks unusual should quote the certificate number and the asset number rather than the workshop nickname of the panel.",
]

case = json.load(open(P, encoding="utf-8-sig"))
doc = case["document"]
for s in CUTS:
    assert s in doc, f"missing: {s[:40]}"
    doc = doc.replace(s, "")
case["document"] = doc
with open(P, "w", encoding="utf-8") as fh:
    json.dump(case, fh, ensure_ascii=False, indent=2)
    fh.write("\n")
print(f"calibration-0079 words={len(re.findall(chr(92)+'S+', doc))}")
