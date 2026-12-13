#!/usr/bin/env python3
"""Builder for Batch 30 (deviation-0022 .. 0024)."""
from __future__ import annotations

import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))

DOC22 = """# Deviation Report DEV-2026-022

| Field | Entry |
| --- | --- |
| Document | DEV-2026-022, Revision 1 |
| Batch | BT-260882 |
| Area: production | Dispensing and blending, Building P1 |
| Date raised | 2026-05-06 |
| Tracker due date | 2026-08-31 |
| Assessment (pull) date | 2026-06-24 |
| Accountable owner | Sofia Marchetti |
| Page | Page 1 of 3 |

## 1. What happened

During the morning dispensing session on 2026-05-06 the dispensary operator charged the
blend excipient for batch BT-260882. A second batch, BT-260883, had been dispensed in the
same room on the same shift and had already left the area for compression. When the
operator returned the empty excipient drum to the staging rack, the handwritten whiteboard
used to call off the charge still showed the number of the neighbouring batch, BT-260883,
against the drum that had just been emptied. The operator could not tell from the board
whether the material that had gone into the blender belonged to BT-260882 or to BT-260883,
so he stopped the session and called the area supervisor.

The blender for BT-260882 was stopped before the next process step. No compression had
started, no tablet had been produced, and no material had left the blending suite. A red
tag was placed on the blender and on the empty drum, QA was notified within the hour, and
this record was opened the same morning.

The number in the header, BT-260882, is the batch that was being dispensed when the doubt
arose and the batch whose blender was stopped. The neighbouring number is carried in this
narrative only to explain how the two numbers came to be confused on the handwritten
board.

## 2. Reconciliation evidence

| Item | Recorded value |
| --- | --- |
| Batch under dispensing | BT-260882 |
| Neighbouring batch named on the board | BT-260883 |
| Excipient lot | EXC-88114 |
| Mass charged to the BT-260882 blender | 92 kg |
| Drum returned to staging | Empty, seal and label intact |
| BT-260883 state when the doubt arose | Compression completed earlier the same shift |

The dispensary reconciliation sheet for excipient lot EXC-88114 showed a single container
opened on 2026-05-06 and a single charge of 92 kg, and the BMR for BT-260882 records that
charge. The BMR for BT-260883 records its own excipient charge from a different lot,
EXC-88120, which the warehouse issued and weighed against that batch before BT-260882 was
started. Only one drum was opened on the shift, so no material could have been split
between the two batches.

## 3. Timeline

| Date and time | Event |
| --- | --- |
| 2026-05-06 09:10 | Dispensing of the BT-260882 excipient charge started |
| 2026-05-06 09:35 | Operator emptied the drum and read the whiteboard |
| 2026-05-06 09:41 | Blender stopped; supervisor and QA called; red tag fitted |
| 2026-05-06 11:05 | QA opened DEV-2026-022 and placed BT-260882 on hold |
| 2026-05-07 | Reconciliation of lot EXC-88114 against both BMRs completed |
| 2026-05-12 | Vendor records for lot EXC-88114 obtained and matched to the weighing log |

## Investigation method and records reviewed

The investigator worked through the records in the order the material had moved, not in
the order the paperwork was filed. The records reviewed were the warehouse issue note for
lot EXC-88114, the dispensary weighing log, the reconciliation sheet, the BMR for
BT-260882, the BMR for BT-260883, the photograph of the whiteboard taken before the board
was cleared, and the vendor certificate for the excipient lot. Each was checked for its
document number, revision and date so that an uncontrolled draft could not be mistaken for
the issued copy.

The two operators who dispensed on the shift were interviewed separately, and the
supervisor who answered the stop was interviewed after them so that one account could not
shape another. The questions began open and then narrowed to the sequence of the two
batches, the state of the drum and the reading of the board. Notes were read back at the
end, and any correction was marked on the note rather than rewritten from memory.

The investigation looked deliberately for evidence that the event was larger than it first
appeared. That search covered the second batch, the shared room, the shared weighing
station and every batch that had drawn from lot EXC-88114 in the previous ninety days. The
negative results are recorded here in the same terms as the positive ones, so that the
impact assessment rests on records searched rather than on an assumption.

## 4. Root cause

Root cause: Handwritten dispensing whiteboard carried the neighbouring batch number.

Both batches were called off on the same shift, and the board on which the drum numbers
were written had been filled in delivery order rather than in the order the charges were
completed. When BT-260882 was charged, the board still showed the number of the batch that
had gone before it, so the drum appeared to belong to the earlier batch. The printed
reconciliation sheet retained the correct pairing and is what allowed the doubt to be
settled. A scanned pick list built from the dispensing system would have prevented the
confusion, and that absence is addressed in the corrective plan rather than treated as an
individual finding.

## 5. Product impact

Batch BT-260882 was held from 2026-05-06 until the reconciliation completed on
2026-05-07. The 92 kg charge was confirmed against the single issue of lot EXC-88114, and
the neighbouring batch BT-260883 was already compressed with its own charge verified
against lot EXC-88120, so no material could have crossed between the two. No tablet from
BT-260882 was produced and no product from that batch was released at any point.

The quantity whose identity was in doubt is the full 92 kg charge. It was held in a single
blender, and only the one batch was stopped. No second batch was placed on hold and no
sterile product was involved, so the doubt was contained within one batch before any
release decision.

## 6. Corrective and preventive actions

| No. | Action | Started | State at assessment |
| --- | --- | --- | --- |
| 1 | Quarantine the blender and reconcile lot EXC-88114 against both BMRs | 2026-05-06 | Finished 2026-05-07 |
| 2 | Replace the handwritten dispensing board with a scanned pick list from the dispensing system | 2026-05-20 | Under way; IT build in progress |
| 3 | Retrain dispensary operators on single-batch call-off | 2026-07-01 planned | Not yet started |
| 4 | Extend the scanned pick list to all four blending suites | 2026-09-15 planned | Not yet started |

Action 2 started on 2026-05-20 and is still open at the assessment date. The tracker due
date of 2026-08-31 has not yet passed, so the corrective plan is not late; it is simply
unfinished. Warehouse and production management review progress every two weeks until the
scanned pick list is live, and the deviation stays on the QA tracking list in the
meantime.

## Review and sign-off

| Name | Role on this record | Acknowledgement |
| --- | --- | --- |
| Sofia Marchetti | Accountable owner | Signed |
| Daniel Okafor | Dispensary supervisor | Signed |
| Helena Ruiz | QA reviewer | Signed |

QA graded the record against SOP-QA-014 before it was issued for tracking. Dissenting
views raised during review are held in the investigation notes; none was unresolved at
issue.

## Appendix A — Site procedure excerpt SOP-QA-014 (plant wording)

This excerpt is our own summary of how a deviation is graded when the record is pulled for
review. It is written so that a reader who was not present at the investigation can reach
the same grading from the same evidence.

**Impact grading.** The lowest grade applies where an in-process check or a paperwork lapse
was caught before product was used or released and a documented assessment shows no effect
on identity, strength, quality or purity. The middle grade applies where a single batch is
held, a release decision is delayed, or a suspect result needs full investigation before
any disposition, and yet no distributed product and no sterile exposure are established.
The highest grade applies where product already distributed has to be assessed for
retrieval, where sterile product was exposed, or where more than one batch is held because
the same failure may have reached each one.

**Tracker grading.** Look first at whether every planned action is finished and has then
been checked over a stated observation window. Where all actions are finished and that
later check, with dates, met the criteria written in the plan, use the finished-and-checked
grade. Otherwise, where the tracker due date has passed on the assessment date and any
action or the later check is unfinished, use the past-due grade. Where no action has yet
started, that is no start date falls on or before the assessment date, and the due date
has not passed, use the not-yet-started grade. Where at least one action has started, the
work is unfinished and the assessment date falls on or before the due date, use the
under-way grade. The assessment date is the pull date printed in the document control
block, never the date the deviation was first raised.

**Batch identity.** The batch number in the record header is the batch this deviation is
raised against. A different number that appears in the narrative belongs to neighbouring
work and never replaces the header number. Two numbers that differ by a single digit are
two batches, not two spellings of one; the header number, read together with the
reconciliation record it cites, decides which batch is in scope. Never carry a narrative
number into the tracking system.

**Evidence and dates.** A printed field is taken from the controlled record named in the
investigation, not from memory and not from a superseded copy kept in a drawer. Where a
later approved revision changes a tracker date, the later revision governs and the earlier
date is kept only as history. Handwritten names are read as printed only where the
signature block gives them; a name that cannot be read is never guessed from another
signature on the same page.

**Records.** Source records are filed under the deviation number. Corrections to paper
records are made with a single line through the entry, initialled and dated, with the
reason written beside the correction. Electronic audit trails are printed and attached
where the investigation relied on them.

**Abbreviations.** BMR batch manufacturing record; CAPA corrective and preventive action;
IPC in-process control; QA Quality Assurance; QC Quality Control.

*End of record DEV-2026-022.*
"""

DOC23 = """# Deviation Report DEV-2026-023

| Field | Entry |
| --- | --- |
| Document | DEV-2026-023, Revision 1 |
| Batch | BT-260944 |
| Area: engineering | Capping tooling and change parts, Building S2 |
| Date raised | 2026-07-02 |
| Tracker due date | 2026-07-31 |
| Assessment (pull) date | 2026-08-19 |
| Accountable owner | Tomas Berger |
| Page | Page 1 of 3 |

## 1. What happened

At line start for batch BT-260944 on 2026-07-02 the capping operator crimped and measured
the set-up vials against the capping drawing. The check sheet is completed by reading the
crimp gauge, which is graduated in inches, while the drawing limit is written in
millimetres. The operator wrote 0.265 in in the diameter column and passed the sheet to
the line supervisor for the second-person review. The reviewer noticed that the two
columns were in different units, converted the reading, and found it below the drawing
limit. The line was stopped at twelve set-up vials; those vials were dummy vials and none
of them had entered the batch, and no production vial had been capped at the suspect
setting.

After the stop, the capping roller was changed and the line was re-set up on the qualified
spare. Engineering attended, took possession of the worn roller, and opened its own
change-part wear review. QA raised this record on the same shift.

## 2. Measurement evidence

| Item | Recorded value |
| --- | --- |
| Capping drawing | DRW-S2-118, crimp diameter limit 6.85 mm to 7.05 mm |
| Gauge reading on the set-up vials | 0.265 in |
| Gauge type and graduation | Dial vernier, reading to 0.001 in |
| Set-up vials crimped | 12 dummy vials, all discarded |
| Production vials capped before the stop | None |
| Crimp after the roller was changed | 0.276 in |

The drawing is a millimetre document while the gauge reads in inches. Applying the
conversion in Appendix A, 0.265 in is 6.731 mm, which sits below the lower limit of
6.85 mm. The mean of the four repeat readings taken on the same set-up vials after the stop
was 0.266 in, or 6.756 mm, still below the limit. No production vial was capped at the
suspect setting. The engineering workshop checked the worn roller against its wear limit
and found the flange past the point at which the crimp diameter can be held; the
replacement roller restored the crimp to 0.276 in, or 7.010 mm, inside the drawing limit.

## 3. Timeline

| Date and time | Event |
| --- | --- |
| 2026-07-02 06:30 | Capping set-up started for batch BT-260944 |
| 2026-07-02 06:52 | Twelve set-up vials crimped and measured |
| 2026-07-02 06:58 | Reviewer converted the reading and raised the doubt |
| 2026-07-02 07:05 | Line stopped; roller changed; engineering called |
| 2026-07-02 09:10 | Replacement roller verified; crimp inside the drawing limit |
| 2026-07-10 | Engineering opened its change-part wear review |

## Investigation method and records reviewed

The investigator reconstructed the set-up in the order the operator had worked it. The
records reviewed were the capping drawing DRW-S2-118, the capping set-up check sheet, the
gauge calibration certificate, the change-part log for the capping station, the engineering
workshop inspection note for the worn roller, and the line-clearance record for batch
BT-260944. Each was checked for its number, revision and date so that a draft or an earlier
copy could not be taken as the issued version.

The capping operator and the line supervisor were interviewed separately, and the
engineering fitter who measured the roller was interviewed last so that the accounts could
be compared before the tooling evidence was written up. The questions covered the set-up
steps, the units printed on the check sheet and the drawing, and the state of the roller
before and after the change. Nothing in the accounts disagreed, and the repeat readings
taken after the stop matched the first reading closely.

The investigator also looked for evidence that the problem was wider than one roller. The
change-part log was searched for other work stations that share the same roller type, and
the vials produced on the two lines that use that type in the previous month were checked
against their in-process records. Those searches found no second station running with a
worn roller, and the negative result is recorded here in the same terms as any positive
finding.

## 4. Root cause

Root cause: Worn capping roller gave a crimp diameter below the drawing limit.

The roller had been in service beyond its stated wear limit and had not been checked at the
interval written in the change-part log, because the log carried no wear figure for the
roll type. The worn flange sealed each vial further down the neck than the drawing allows,
which pulled the measured diameter toward the lower limit. Adding a wear figure and a check
interval to the change-part log would have caught the roller before set-up, and that gap is
addressed in the corrective plan rather than as an individual finding.

## 5. Product impact

The check that failed was a set-up check, and the only vials crimped at the suspect setting
were the twelve set-up vials, which were dummy vials and were discarded. No production vial
had been capped when the line was stopped, no vial from batch BT-260944 had been filled or
sealed, and no product from that batch had been released at any point. The assessment
therefore shows no effect on identity, strength, quality or purity of any batch.

The dimension that was out of tolerance is a set-up figure, not a batch result. Once the
conversion is applied the reading is below the lower drawing limit, which is what makes it
a departure at all; had the reading been left in the gauge unit and compared directly to
the millimetre limit, the departure would not have been seen.

## 6. Corrective and preventive actions

| No. | Action | Started | State at assessment |
| --- | --- | --- | --- |
| 1 | Change the worn capping roller | 2026-07-02 | Finished 2026-07-02 |
| 2 | Add a roller wear figure and a check interval to the change-part log | 2026-07-10 | Under way; draft with engineering |
| 3 | Retrain capping operators on reading the check sheet against the drawing unit | 2026-08-20 planned | Not yet started |

Action 2 started on 2026-07-10 and is still open at the assessment date. The tracker due
date of 2026-07-31 has passed, so the corrective plan is late, and the reason recorded by
engineering is that the draft wear figures are waiting for the roller maker to confirm the
limit.

## Review and sign-off

| Name | Role on this record | Acknowledgement |
| --- | --- | --- |
| Tomas Berger | Accountable owner | Signed |
| Ines Duarte | Capping supervisor | Signed |
| Marek Nowak | QA reviewer | Signed |

QA graded the record against SOP-QA-014 before it was issued for tracking. Dissenting
views raised in review are held in the investigation notes; none was unresolved at issue.

## Appendix A — Site procedure excerpt SOP-QA-014 (plant wording)

This excerpt is our own summary of how a deviation is graded when the record is pulled for
review. It is written so that a reader who was not present at the investigation can reach
the same grading from the same evidence.

**Drawing dimensions and units.** Where an inspection gauge reports a dimension in inches
and the controlling drawing limit is written in millimetres, convert the reading before it
is compared to the limit. Use 1 in = 25.4 mm and keep three decimal places on the
millimetre figure. The drawing limit in millimetres is the controlling figure; an inches
reading is never compared directly to a millimetre limit. A converted reading below the
lower limit or above the upper limit is out of tolerance, and the millimetre figure is the
one written into the tracking system. A drawing that states its own unit is followed as
written.

**Impact grading.** The lowest grade applies where an in-process check or a paperwork lapse
was caught before product was used or released and a documented assessment shows no effect
on identity, strength, quality or purity. The middle grade applies where a single batch is
held, a release decision is delayed, or a suspect result needs full investigation before
any disposition, and yet no distributed product and no sterile exposure are established.
The highest grade applies where product already distributed has to be assessed for
retrieval, where sterile product was exposed, or where more than one batch is held because
the same failure may have reached each one.

**Tracker grading.** Look first at whether every planned action is finished and has then
been checked over a stated observation window. Where all actions are finished and that
later check, with dates, met the criteria written in the plan, use the finished-and-checked
grade. Otherwise, where the tracker due date has passed on the assessment date and any
action or the later check is unfinished, use the past-due grade. Where no action has yet
started, that is no start date falls on or before the assessment date, and the due date
has not passed, use the not-yet-started grade. Where at least one action has started, the
work is unfinished and the assessment date falls on or before the due date, use the
under-way grade. The assessment date is the pull date printed in the document control
block, never the date the deviation was first raised.

**Evidence and dates.** A printed field is taken from the controlled record named in the
investigation, not from memory and not from a superseded copy kept in a drawer. Where a
later approved revision changes a tracker date, the later revision governs and the earlier
date is kept only as history. Handwritten names are read as printed only where the
signature block gives them; a name that cannot be read is never guessed from another
signature on the same page.

**Records.** Source records are filed under the deviation number. Corrections to paper
records are made with a single line through the entry, initialled and dated, with the
reason written beside the correction. Electronic audit trails are printed and attached
where the investigation relied on them.

**Abbreviations.** BMR batch manufacturing record; CAPA corrective and preventive action;
IPC in-process control; QA Quality Assurance; QC Quality Control.

*End of record DEV-2026-023.*
"""

DOC24 = """# Deviation Report DEV-2026-024

| Field | Entry |
| --- | --- |
| Document | DEV-2026-024, Revision 2 |
| Batch | BT-261107 |
| Area: warehouse | Cold store CS-3, Building W4 |
| Date raised | 2026-08-11 |
| Tracker due date | 2026-11-30 |
| Assessment (pull) date | 2026-09-30 |
| Accountable owner | [illegible] |
| Page | Page 1 of 3 |

## 1. What happened

On the morning of 2026-08-11 the storekeeper on the first shift found the outer door of
cold store CS-3 standing about a hand's width open. The chart recorder for the store shows
that the temperature rose above 8 °C at about 23:40 on 2026-08-10 and did not fall back
inside the 2 °C to 8 °C range until about 03:55 on 2026-08-11, a period of roughly four
hours. The store held two finished batches of the same product, BT-261107 and BT-261109,
both in quarantine awaiting release. A late dispatch the previous evening had moved two
pallets out of the store, and the door had not been proved closed after that movement.

The storekeeper closed the door, told the warehouse supervisor, and placed a hold on both
batches. QA attended the store, took the chart recording, and confirmed that no other
store or room had been affected. The record is raised against the first of the two batches
in the store, BT-261107, and the second batch is carried in this narrative because the same
door and the same excursion reached both.

## 2. Excursion evidence

| Item | Recorded value |
| --- | --- |
| Cold store | CS-3, controlled to 2 °C to 8 °C |
| Time above 8 °C | About 23:40 on 2026-08-10 to about 03:55 on 2026-08-11 |
| Highest recorded temperature | 12.6 °C |
| Batches in the store at the time | BT-261107 and BT-261109, both in quarantine |
| Product released from the store before the excursion | None |
| Door-ajar alarm fitted at the time | None |

The chart recording covers the whole of the night and shows a single rise and fall. The
store's own data logger agrees with the chart to within half a degree, and both records
were taken by QA with the chart paper as the controlled copy. The two batches had been in
the store since 2026-08-05 and no sample had been withdrawn from either of them during the
night.

## 3. Timeline

| Date and time | Event |
| --- | --- |
| 2026-08-10 21:15 | Late dispatch removed two pallets from cold store CS-3 |
| 2026-08-10 23:40 | Recorded temperature rose above 8 °C |
| 2026-08-11 03:55 | Recorded temperature returned inside the range |
| 2026-08-11 06:40 | Storekeeper found the door open and closed it |
| 2026-08-11 07:05 | Both batches held; QA attended and took the chart |
| 2026-08-11 10:30 | QA opened DEV-2026-024 against BT-261107 |

## Investigation method and records reviewed

The investigator followed the material from the dispatch onward. The records reviewed were
the dispatch note for the evening movement, the cold-store door log, the chart recording
and the data-logger export, the store temperature specification, the quarantine register
for both batches, and the warehouse training records for the dispatch and store teams.
Each was checked for its number, revision and date so that a draft or an earlier copy could
not be taken as the issued version.

The storekeeper and the two dispatch staff on the evening shift were interviewed
separately, and the warehouse supervisor was interviewed after them so that one account
could not shape another. The questions covered the door movement at dispatch, whether the
door had been proved closed, and what each person saw when the pallets left. Notes were
read back at the end, and any correction was marked on the note rather than rewritten from
memory.

The investigation looked deliberately for evidence that the excursion was wider than one
store. That search covered the neighbouring stores, the shared chiller loop, any transfer
of the two batches before the night in question, and the release status of every batch that
had passed through CS-3 in the previous month. Those searches found no other affected store
and no released product, and the negative result is recorded here in the same terms as any
positive finding.

## 4. Root cause

Root cause: Cold-store door left ajar after an evening dispatch.

The two pallets were taken out through the outer door, and the door was pulled to but not
proved closed, which the door log shows as a gap in the closing entries for that evening.
The store had no alarm to warn that the door was standing open, so the rise in temperature
was seen only on the next morning's round. Fitting a door-ajar alarm and an auto-close
would have caught the open door within minutes, and that gap is addressed in the corrective
plan rather than treated as an individual finding.

## 5. Product impact

Both batches, BT-261107 and BT-261109, were held the same morning once the excursion was
known. They had stood in the same store, reached by the same open door, so the same failure
could have reached each one, and the assessment could not exclude either batch. No product
from the store had been released before the excursion, no sample had been withdrawn during
the night, and no other store was affected. Stability and quality testing of both batches
was completed on 2026-08-15 and showed the batches still inside specification, and the hold
was lifted on the same day with QA approval.

The name in the owner box was written by hand and cannot be read on the scanned copy. The
smudged entry is transcribed in this record as [illegible].

## 6. Corrective and preventive actions

| No. | Action | Started | State at assessment |
| --- | --- | --- | --- |
| 1 | Hold both batches and complete stability and quality testing | 2026-08-11 | Finished 2026-08-15 |
| 2 | Fit a door-ajar alarm and an auto-close to cold store CS-3 | 2026-08-25 | Finished 2026-09-05 |
| 3 | Retrain the dispatch and store teams on proving the door closed | 2026-09-01 | Finished 2026-09-10 |
| 4 | Effectiveness check: thirty days with no door-ajar event | 2026-09-10 | Met on 2026-09-25, no events |

Every action was finished before the assessment date, and the later effectiveness check ran
for the stated thirty days and met its criteria on 2026-09-25, with no door-ajar event
recorded in that window. The tracker due date of 2026-11-30 had not passed, so the
corrective plan was closed inside its own timescale.

## Review and sign-off

| Name | Role on this record | Acknowledgement |
| --- | --- | --- |
| [illegible] | Accountable owner | Signed |
| Amara Boateng | Warehouse supervisor | Signed |
| Lukas Vondra | QA reviewer | Signed |

The accountable owner signed by hand in the owner box and the written name is smudged on
the scanned copy. The other two names are printed legibly in the same block. QA graded the
record against SOP-QA-014 before it was issued for tracking, and no dissenting view was
left unresolved at issue.

## Appendix A — Site procedure excerpt SOP-QA-014 (plant wording)

This excerpt is our own summary of how a deviation is graded when the record is pulled for
review. It is written so that a reader who was not present at the investigation can reach
the same grading from the same evidence.

**Impact grading.** The lowest grade applies where an in-process check or a paperwork lapse
was caught before product was used or released and a documented assessment shows no effect
on identity, strength, quality or purity. The middle grade applies where a single batch is
held, a release decision is delayed, or a suspect result needs full investigation before
any disposition, and yet no distributed product and no sterile exposure are established.
The highest grade applies where product already distributed has to be assessed for
retrieval, where sterile product was exposed, or where more than one batch is held because
the same failure may have reached each one.

**Tracker grading.** Look first at whether every planned action is finished and has then
been checked over a stated observation window. Where all actions are finished and that
later check, with dates, met the criteria written in the plan, use the finished-and-checked
grade. Otherwise, where the tracker due date has passed on the assessment date and any
action or the later check is unfinished, use the past-due grade. Where no action has yet
started, that is no start date falls on or before the assessment date, and the due date
has not passed, use the not-yet-started grade. Where at least one action has started, the
work is unfinished and the assessment date falls on or before the due date, use the
under-way grade. The assessment date is the pull date printed in the document control
block, never the date the deviation was first raised.

**Unreadable handwriting.** Where a name, initials or date in a signature block is written
by hand and cannot be read on the record or its scanned copy, transcribe the damaged entry
as [illegible] and leave the field undecided. Do not fill the blank from another signature
on the same page, from a printed list of the people who were on shift, or from the person
who usually signs that box. A field that is genuinely undecided stays undecided until a
legible source is found.

**Evidence and dates.** A printed field is taken from the controlled record named in the
investigation, not from memory and not from a superseded copy kept in a drawer. Where a
later approved revision changes a tracker date, the later revision governs and the earlier
date is kept only as history.

**Records.** Source records are filed under the deviation number. Corrections to paper
records are made with a single line through the entry, initialled and dated, with the
reason written beside the correction. Electronic audit trails are printed and attached
where the investigation relied on them.

**Abbreviations.** BMR batch manufacturing record; CAPA corrective and preventive action;
IPC in-process control; QA Quality Assurance; QC Quality Control.

*End of record DEV-2026-024.*
"""

REF21 = {
    "title": "21 CFR Part 211 - Current Good Manufacturing Practice for Finished Pharmaceuticals",
    "url": "https://www.ecfr.gov/current/title-21/chapter-I/subchapter-C/part-211",
    "borrowed": "Used the Part 211 structure of written procedures, batch production records and production record review for the deviation body text.",
}
REFQ9 = {
    "title": "ICH Q9(R1) Quality Risk Management",
    "url": "https://database.ich.org/sites/default/files/ICH_Q9%28R1%29_Guideline_Step4_2023_0126.pdf",
    "borrowed": "Used the ICH Q9 risk-based grading language of severity, likelihood and detectability as the basis for the site impact-grading rule.",
}
REFDEV = {
    "title": "SOP on Handling of Incidents and Deviations",
    "url": "https://www.pharmaguideline.net/handling-of-incidents-and-deviations/",
    "borrowed": "Used the detect, contain, classify, investigate, CAPA and close workflow to order the sections of the deviation record.",
}
REFNIST = {
    "title": "NIST Metric SI Prefixes and Unit Conventions",
    "url": "https://www.nist.gov/pml/owm/metric-si-prefixes",
    "borrowed": "Used NIST SI conventions for the millimetre as the canonical length unit and for unit-symbol wording in the conversion rule.",
}
REFANN15 = {
    "title": "EU GMP Annex 15 - Qualification and Validation",
    "url": "https://health.ec.europa.eu/document/download/7c6c5b3c-4902-46ea-b7ab-7608682fb68d_en?filename=2015-10_annex15.pdf",
    "borrowed": "Used the Annex 15 convention that a departure from acceptance criteria during qualified work is raised and investigated as a deviation.",
}
REFFDADI = {
    "title": "Data Integrity and Compliance With Drug CGMP (FDA guidance)",
    "url": "https://www.fda.gov/media/119267/download",
    "borrowed": "Used the FDA ALCOA data-integrity vocabulary of attributable, legible and contemporaneously recorded for the unreadable signature handling.",
}
REFPICS = {
    "title": "PIC/S PI 041-1 Good Practices for Data Management and Integrity",
    "url": "https://picscheme.org/docview/4234",
    "borrowed": "Used the PIC/S data-integrity expectation that an unreadable entry is documented as such rather than reconstructed for the transcription rule.",
}

CASE22 = {
    "id": "deviation-0022",
    "queue": "deviation",
    "scenario_class": "controlled",
    "scenario_tag": "adjacent_digit",
    "document": DOC22,
    "query": "For deviation DEV-2026-022, which batch was in scope, what area, dates, root cause and owner are recorded, and how are its impact and corrective-action tracker graded?",
    "trap": "Two batch numbers one digit apart, BT-260882 and BT-260883, appear in the record and only the header number is the batch the deviation is against.",
    "references": [REF21, REFQ9, REFDEV],
    "gold": {
        "deviation_id": {"value": "DEV-2026-022", "source": "Document DEV-2026-022, Revision 1", "confidence": 0.97},
        "batch_id": {"value": "BT-260882", "source": "Batch BT-260882 in the document control table", "confidence": 0.97},
        "area": {"value": "production", "source": "Area: production, Dispensing and blending", "confidence": 0.97},
        "severity": {"value": "major", "source": "held in a single blender, and only the one batch was stopped", "confidence": 0.85},
        "opened_date": {"value": "2026-05-06", "source": "Date raised 2026-05-06", "confidence": 0.97},
        "due_date": {"value": "2026-08-31", "source": "Tracker due date 2026-08-31", "confidence": 0.97},
        "root_cause": {"value": "Handwritten dispensing whiteboard carried the neighbouring batch number", "source": "Handwritten dispensing whiteboard carried the neighbouring batch number", "confidence": 0.97},
        "owner": {"value": "Sofia Marchetti", "source": "Accountable owner | Sofia Marchetti", "confidence": 0.97},
        "capa_status": {"value": "in_progress", "source": "Action 2 started on 2026-05-20 and is still open at the assessment date", "confidence": 0.85},
    },
}

CASE23 = {
    "id": "deviation-0023",
    "queue": "deviation",
    "scenario_class": "controlled",
    "scenario_tag": "ambiguous_unit",
    "document": DOC23,
    "query": "For deviation DEV-2026-023, what batch and area are affected, how is the out-of-tolerance crimp decided, and how are its impact and corrective-action tracker graded?",
    "trap": "The crimp is read on a gauge graduated in inches while the drawing limit is in millimetres, so the reading must be converted before the tolerance can be judged.",
    "references": [REFNIST, REFANN15, REFQ9],
    "gold": {
        "deviation_id": {"value": "DEV-2026-023", "source": "Document DEV-2026-023, Revision 1", "confidence": 0.97},
        "batch_id": {"value": "BT-260944", "source": "Batch BT-260944 in the document control table", "confidence": 0.97},
        "area": {"value": "engineering", "source": "Area: engineering, Capping tooling and change parts", "confidence": 0.97},
        "severity": {"value": "minor", "source": "the line was stopped at twelve set-up vials; those vials were dummy vials", "confidence": 0.85},
        "opened_date": {"value": "2026-07-02", "source": "Date raised 2026-07-02", "confidence": 0.97},
        "due_date": {"value": "2026-07-31", "source": "Tracker due date 2026-07-31", "confidence": 0.97},
        "root_cause": {"value": "Worn capping roller gave a crimp diameter below the drawing limit", "source": "Worn capping roller gave a crimp diameter below the drawing limit", "confidence": 0.97},
        "owner": {"value": "Tomas Berger", "source": "Accountable owner | Tomas Berger", "confidence": 0.97},
        "capa_status": {"value": "overdue", "source": "the tracker due date of 2026-07-31 has passed, so the corrective plan is late", "confidence": 0.85},
    },
}

CASE24 = {
    "id": "deviation-0024",
    "queue": "deviation",
    "scenario_class": "controlled",
    "scenario_tag": "illegible_stamp",
    "document": DOC24,
    "query": "For deviation DEV-2026-024, what batch and area are recorded, what does the cold-store excursion show, and how are its impact and corrective-action tracker graded?",
    "trap": "The accountable owner signed by hand and the smudged name cannot be read, so the owner field must stay undecided rather than be guessed from the other sign-offs.",
    "references": [REFFDADI, REFPICS, REF21],
    "gold": {
        "deviation_id": {"value": "DEV-2026-024", "source": "Document DEV-2026-024, Revision 2", "confidence": 0.97},
        "batch_id": {"value": "BT-261107", "source": "Batch BT-261107 in the document control table", "confidence": 0.97},
        "area": {"value": "warehouse", "source": "Area: warehouse, Cold store CS-3", "confidence": 0.97},
        "severity": {"value": "critical", "source": "Both batches, BT-261107 and BT-261109, were held the same morning", "confidence": 0.85},
        "opened_date": {"value": "2026-08-11", "source": "Date raised 2026-08-11", "confidence": 0.97},
        "due_date": {"value": "2026-11-30", "source": "Tracker due date 2026-11-30", "confidence": 0.97},
        "root_cause": {"value": "Cold-store door left ajar after an evening dispatch", "source": "Cold-store door left ajar after an evening dispatch", "confidence": 0.97},
        "owner": {"value": None, "source": "the accountable owner signed by hand and the written name is smudged on the scanned copy", "confidence": 0.05},
        "capa_status": {"value": "effective", "source": "the later effectiveness check ran for the stated thirty days and met its criteria on 2026-09-25", "confidence": 0.85},
    },
}


def main() -> None:
    for case in (CASE22, CASE23, CASE24):
        path = os.path.join(HERE, "cases", "deviation", case["id"] + ".json")
        with open(path, "w", encoding="utf-8") as fh:
            json.dump(case, fh, ensure_ascii=False, indent=1)
            fh.write("\n")
        print(case["id"], "words:", len(case["document"].split()))


if __name__ == "__main__":
    main()
