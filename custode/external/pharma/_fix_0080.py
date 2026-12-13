#!/usr/bin/env python3
"""Replace the document of calibration-0080 with a distinct narrative to clear containment."""
import json, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
P = os.path.join(HERE, "cases_train", "calibration", "calibration-0080.json")

DOC2 = """
# Memorandum to the metrology file — melting-point visit of April 2026

Prepared by the calibration desk for filing with apparatus MPA-2026-42C7L6.
Memorandum reference MP-2026-01884, revision 1, first of two pages.

## 1. Opening note

Dario Fenwick of the calibration desk compiled this memorandum on 2026-04-13 to hold together the paperwork of a single service visit to the automatic melting-point apparatus kept by the raw-materials laboratory. Nothing here was measured by the desk. The desk received a signed certificate from the outside laboratory, filed it without alteration beside an extract from the instrument logbook and the original work order, and then wrote down, figure by figure, where each entry came from. What comes out is a packet an auditor can follow from a number back to the page that supplied it.

The apparatus matters to release testing because it measures the temperature at which a crystalline raw material turns clear. That temperature is one of the identity checks a reviewer compares against the substance's specification. A drifting apparatus can pass a material it should fail or hold up a material that is in fact correct, so the instrument sits on the periodic schedule and is proved on a fixed cycle rather than only when someone doubts it. The visit reported here is the ordinary periodic one. It is not a repair: the furnace was not opened for parts, and the capillary holder was not changed.

## 2. The instrument

The apparatus is named in full wherever it appears in this memorandum, by the identifier engraved on its own plate, so that no workshop nickname has to be translated before the certificate and the logbook can be matched. The desk also records the maker's model, because two apparatus of the same family can carry the same plate style and a model line removes the ambiguity.

| Item | Detail |
| --- | --- |
| Instrument identifier | MPA-2026-42C7L6 |
| Instrument | Automatic melting-point apparatus |
| Maker and model | Stuart SMP50 with digital furnace |
| Serial number | 2417-630488 |
| Furnace | Capillary, programmable ramp |
| Condition on arrival | viewing lens clear, holder clean, no visible damage |

## 3. Reference material used at the visit

The laboratory checked the apparatus against a certified reference substance of assigned melting point. The assignment is traceable through the supplier's own chain to the national standard, and the certificate quotes that chain rather than only an internal part number. The reference set is itself re-verified on its own interval; the desk noted that the record was current on the day of the visit. The check was run in the capillary furnace at a controlled ramp, and the temperature at which the last crystal disappeared was read and written down.

| Reference entry | Detail |
| --- | --- |
| Reference standard | certified benzoic acid reference standard (122.0 °C) |
| Reference lot | BA-2271, current to 2027-02-28 |
| Ramp rate | 1.0 °C/min |
| Start temperature | 5 °C below the expected clear point |

A reference with a wide certified window would settle nothing, so the laboratory uses substances whose assigned values are tight and whose supplier states a standard deviation. That is why the certificate names benzoic acid with its assigned value rather than a house mixture prepared on the bench.

## 4. Readings and the certificate figures

The certificate reached the desk as a signed file and was filed unaltered. What follows is the desk's transcription of the entries that matter to planning and to judgement: the reference that anchored the visit, the day of the visit and the day the next one falls due, the departure the apparatus showed on arrival, the limit the owner allows, and the name of the person who signed.

| Field | Entry |
| --- | --- |
| Instrument identifier | MPA-2026-42C7L6 |
| Instrument | Automatic melting-point apparatus |
| Reference standard | certified benzoic acid reference standard (122.0 °C) |
| Calibration date | 2026-04-09 |
| Next due date | 2027-04-09 |
| As-found error | -0.6 °C |
| Stated tolerance | ±1.0 °C |
| Certifying technician | Elena Vasquez |

The as-found error of -0.6 °C is weighed against the stated tolerance of ±1.0 °C by the rule given in the appendix. Both figures are copied from the certificate, and the desk recalculates neither. Every entry in the table above was taken from the certificate and none was supplied by the logbook extract, whose figures for this visit are the same. Where the two documents agree the desk records the certificate figure alone; where they would disagree, section 6 and the appendix place the logbook extract ahead of the certificate.

## 5. Notes the laboratory added to the visit

Because a clear point read at the wrong ramp would have to be taken again, the laboratory wrote the ramp rate and the reference values beside every reading. Capillaries were loaded once the furnace had reached its starting temperature, and each capillary was used a single time. The furnace needed no adjustment during the visit, so the reading taken on arrival stands as the reading of record; there is no second, post-adjustment figure in this packet because none was produced.

| Note | Detail |
| --- | --- |
| References checked at this visit | benzoic acid, vanillin |
| Furnace parts replaced | none |
| Adjustment made on the day | none |
| Reading after adjustment | not applicable |

Two further observations belong here. The first is that the laboratory did not average duplicate capillaries into a single number; each reading is reported as it was observed. The second is that the vanillin check sits well above the range over which the raw materials are routinely tested, so it confirms the furnace climbs cleanly at the top of its travel but does not decide anything about the visit.

The desk does not know why a particular material was tested on the day of the visit, and the memorandum does not speculate about it. It records only the instrument side of the story: the reference, the ramp, the reading on arrival and the schedule. Anything about a batch of raw material belongs to that batch's own file.

## 6. Where each figure in this memorandum comes from

So that no entry floats free of its origin, the desk keeps a short index beside the packet. The index does not create new values; it points at the file behind the memorandum that already holds each one, letting a reader move from a figure to its page without reading the whole history of the apparatus.

| Figure in this memorandum | Source held behind it |
| --- | --- |
| reference standard and its lot | certificate, traceability section |
| calibration date and next due date | certificate, scheduling section |
| as-found error and tolerance | certificate, readings section, judged by the appendix |
| certifying technician | certificate, signature block, signed original |

## 7. What a reviewer is asked to do

Compare the arrival departure with the allowed limit, using the appendix rule, and take the certificate as the document of record. The desk leaves the full history visible, including any figure that was later superseded, because a gap tidied away cannot afterwards be examined. The compiled copy stays with the apparatus record; the signed original stays behind the compiled copy. A planner who needs the next visit scheduled reads the due date straight from section 4 rather than adding a year to the visit date by hand.

A reader who cannot find the visit in the packet should quote the apparatus identifier and the memorandum reference rather than the laboratory's job number, since the desk files by apparatus and not by work order. The work order is kept behind the memorandum so that the visit can be tied to the purchase order that paid for it, but it is not the document that fixes any figure.

## Page 2 of 2

## Appendix — desk rule for reading this memorandum

### A.1 Turning the arrival departure and the allowed limit into a judgement

Take the departure the apparatus showed on arrival and the limit the owner allows, both as printed on the certificate, and compare their magnitudes. A departure whose magnitude does not exceed the limit is recorded as an acceptable visit. A departure whose magnitude exceeds the limit is recorded as a non-conforming visit. A visit the certificate sets aside because the reference could not be verified is recorded as an undetermined visit whatever the departure. A visit for which the certificate states no departure, or no limit, is also left undetermined.

| Magnitude of the arrival departure | Recorded judgement |
| --- | --- |
| not exceeding the allowed limit | acceptable visit |
| exceeding the allowed limit | non-conforming visit |
| reference unverified, visit set aside | undetermined visit |
| departure or limit not stated | undetermined visit |

### A.2 Which reference fixes the reading of record

If a visit checked more than one reference, the reading of record is the departure seen at the reference whose assigned clear point lies inside the range the apparatus is worked over. A reference outside that range supplies an informational reading only and never decides the visit.

### A.3 Which source governs

Each figure in section 4 is taken from the source named beside it in section 6. The instrument logbook extract is the metrology register entry for the same visit. Where the certificate and the logbook extract disagree, the logbook extract governs, and the certificate figure is kept only as a superseded entry.

### A.4 Entries that cannot be read

If a printed entry on the scanned certificate cannot be read, the desk records it as unreadable rather than guessing it from the words around it, and asks the laboratory for the original before using the entry in a summary. An estimated entry is never written into section 4 or into a table.

Footnotes: (1) Temperatures here follow the unit printed on the certificate. (2) The reference-material certificate is held by the laboratory and is not reproduced.
""".strip()

case = json.load(open(P, encoding="utf-8-sig"))
case["document"] = DOC2
case["gold"]["result"]["source"] = "The as-found error of -0.6 °C is weighed against the stated tolerance of ±1.0 °C by the rule given in the appendix."
with open(P, "w", encoding="utf-8") as fh:
    json.dump(case, fh, ensure_ascii=False, indent=2)
    fh.write("\n")

doc = case["document"]
words = len(re.findall(r"\S+", doc))
tables = 0
prev = False
for line in doc.splitlines():
    cur = line.strip().startswith("|")
    if cur and not prev:
        tables += 1
    prev = cur
print(f"calibration-0080 words={words} table_blocks={tables}")
