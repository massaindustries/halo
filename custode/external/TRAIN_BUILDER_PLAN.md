# Training-row builder plan

Every builder lives at `<domain>/train_builders/<queue>.py` and **mirrors
`logistics/train_builders/tracking.py` exactly** (read that file in full first —
do not guess the structure):

- Row contract, keys in this order:
  `id, queue, variant, template, document, query, gold`; `gold` is
  `{field: {value, source, confidence, provenance}}`, one entry per field below,
  in the listed order.
- 8 variants: `clean, derived, conflict_resolved, conflict_unresolved,
  disambiguated, legible_control, absent, illegible`; pair key is `idx // 2`
  (adjacent rows share one generated case + template).
- Provenance → confidence: `verbatim`/`verbatim_number` 0.97, `derived:*` 0.85,
  `disambiguated:*` 0.75, `absent`/`conflict_unresolved`/`illegible` 0.05 (null).
- `absent`/`illegible`/`conflict_unresolved` null a non-enum field only; enums
  are **never** null. Derived/computed cells are grounded by their rule, not by
  a literal substring.
- Document: markdown, ~900–1600 words, ≥2 tables, an `## Appendix` that states
  the unit/precedence/tolerance rule deciding the hard part. **Never print a
  derived answer next to its field label** (no `status:`/`result:` lines).
- Self-check every row AND every pair; write JSONL only if all checks pass.
- CLI: `python train_builders/<queue>.py --n 250 --out train/<queue>.jsonl --seed 20261212`.
- 2–3 real reference URLs in the module docstring with a `borrowed:` note
  (structure/vocabulary only; all wording is our own).

Training queues are chosen so they **do not** repeat a domain's eval queues.

## logistics  (eval: booking, asn, bol, warehouse, customs, pod)
- `quote` — freight rate quotation / rate tender.
  fields: quote_ref, shipper, lane, equipment, chargeable_weight_kg, base_rate,
  fuel_surcharge, total_amount, currency, validity_date, status.
  derived enums: equipment (dry_van/reefer/flatbed/tanker/unknown),
  status (quoted/accepted/expired/declined/unknown).
  derived: chargeable_weight_kg = max(gross, volumetric) by the stated rule;
  total_amount = base_rate + fuel_surcharge.
  refs: FIATA forwarding documents; Incoterms 2020.
- `returns` — returns merchandise authorization.
  fields: rma_ref, customer, original_order, item_sku, quantity, reason,
  disposition, received_date, credit_amount, currency.
  derived enums: reason (damaged/wrong_item/not_ordered/late_delivery/
  quality_defect/unknown), disposition (refund/replace/repair/scrap/unknown).
  derived: disposition from reason by the appendix rule;
  credit_amount = quantity × unit price.
  refs: GS1 returnable-asset guide; ISO 10002.
- `coldchain` — cold-chain excursion log.
  fields: shipment_ref, product, required_range, min_temp_c, max_temp_c,
  excursion_minutes, excursion_degree_minutes, action, log_date.
  derived enums: action (released/quarantined/destroyed/investigation/unknown).
  derived: excursion_degree_minutes = Σ (temp − limit) × minutes by the rule.
  refs: WHO TRS cold-chain guidance; EU GDP 2013/C 343/01.

## pharma  (eval: batch, deviation, validation, qc, stability, change)
- `calibration` — instrument calibration record.
  fields: asset_id, instrument, standard, calibration_date, due_date,
  as_found_error, tolerance, result, technician.
  derived enums: result (pass/fail/inconclusive/unknown).
  derived: result = pass iff |as_found_error| ≤ tolerance.
  refs: USP <1058>; ISO/IEC 17025.
- `envmonitoring` — environmental monitoring result.
  fields: sample_id, location, grade, organism, cfu, alert_limit,
  action_limit, result, sampled_date.
  derived enums: result (within/near/exceeded/unknown).
  derived: result from cfu vs the two limits.
  refs: EU GMP Annex 1; USP <1116>.
- `complaint` — customer complaint intake.
  fields: complaint_ref, product, batch, category, severity, reported_date,
  investigation, capa_ref.
  derived enums: severity (critical/major/minor/unknown),
  investigation (confirmed/unconfirmed/unknown).
  refs: ICH Q10; EU GMP Chapter 8.
- `supplieraudit` — supplier audit finding.
  fields: audit_ref, supplier, site, audit_date, finding_class, finding_area,
  capa_due, status.
  derived enums: finding_class (critical/major/minor/observation/unknown),
  status (open/closed/overdue/unknown).
  derived: status = overdue iff open and capa_due < audit close date.
  refs: WHO TRS 1019 Annex 4; PQG audit guidance.

## energy  (eval: outage, workorder, alarm, meter, permit, emissions)
- `invoiceaudit` — utility invoice audit.
  fields: invoice_ref, account, period, metered_kwh, billed_kwh, rate, amount,
  variance_kwh, dispute.
  derived enums: dispute (none/query/escalated/unknown).
  derived: variance_kwh = billed_kwh − metered_kwh; dispute from variance vs threshold.
  refs: IEC 62056 (DLMS); EU Energy Efficiency Directive.
- `demandresponse` — demand-response event.
  fields: event_ref, site, window_start, window_end, baseline_kw, achieved_kw,
  reduction_kw, performance, settlement.
  derived enums: performance (met/partial/missed/unknown).
  derived: reduction_kw = baseline_kw − achieved_kw.
  refs: FERC Order 745 demand response; OpenADR 2.0.
- `inspection` — asset inspection report.
  fields: inspection_ref, asset, method, findings, defect_class, next_due, engineer.
  derived enums: defect_class (none/minor/major/safety_critical/unknown).
  refs: IEC 60079 (Ex inspections); API 510.
- `connection` — new connection application.
  fields: application_ref, applicant, site, capacity_kw, voltage, connection_type,
  offer_date, status.
  derived enums: connection_type (single_phase/three_phase/lv/hv/unknown),
  status (offered/accepted/declined/pending/unknown).
  refs: IEC 60364; EU DSO grid codes.

## water  (eval: quality, plantlog, compliance, leak, discharge, dosing)
- `billinganomaly` — water billing anomaly.
  fields: account, meter_id, period, consumption_m3, expected_m3, variance_pct,
  flag, action.
  derived enums: flag (normal/high/low/unknown), action (bill/estimate/investigate/unknown).
  derived: variance_pct = (consumption_m3 − expected_m3) / expected_m3.
  refs: IWA water-loss guidance; ISO 4064.
- `pressure` — pressure / flow log.
  fields: log_ref, zone, log_date, min_pressure_bar, max_pressure_bar, breaks,
  assessment.
  derived enums: assessment (acceptable/low/high/unknown).
  derived: assessment from min/max vs the zone band in the appendix.
  refs: AWWA M36; EU Drinking Water Directive 2020/2184.
- `sludge` — sludge handling record.
  fields: batch_ref, plant, sludge_type, dry_solids_pct, quantity_t, dry_tonnes,
  destination, disposal_date.
  derived enums: destination (land_application/incineration/landfill/unknown).
  derived: dry_tonnes = quantity_t × dry_solids_pct.
  refs: EU Sewage Sludge Directive 86/278/EEC.
- `sewerinspection` — sewer CCTV inspection.
  fields: inspection_ref, section, material, defect_code, structural_grade,
  service_grade, inspected_date.
  derived enums: material (vitrified_clay/concrete/pvc/cast_iron/unknown),
  structural_grade (1/2/3/4/5), service_grade (1/2/3/4/5).
  derived: grades from the defect_code table in the appendix.
  refs: EN 13508-2; WRc MSCC.

## manufacturing  (eval: po, bom, routing, quality, trace, ship)
- `maintenance` — maintenance work order.
  fields: work_order, asset, type, priority, opened_date, due_date, status,
  downtime_h.
  derived enums: type (preventive/corrective/predictive/unknown),
  priority (low/medium/high/emergency/unknown),
  status (open/in_progress/closed/overdue/unknown).
  refs: EN 13306; ISO 14224.
- `downtime` — downtime log.
  fields: event_ref, asset, cause, category, start, end, duration_min, impact.
  derived enums: category (mechanical/electrical/material/changeover/unknown),
  impact (none/partial/full/unknown).
  derived: duration_min = end − start.
  refs: EN 15341 (MCE/KPI); ISO 22400.
- `supplierclaim` — supplier claim.
  fields: claim_ref, supplier, part, po_ref, quantity, defect_class, disposition,
  claim_date, value.
  derived enums: defect_class (critical/major/minor/unknown),
  disposition (return/replace/rework/credit/unknown).
  refs: IATF 16949; ISO 9001:2015 clause 8.4.
- `calibration` — gauge calibration.
  fields: gauge_id, gauge_type, standard, calibrated_date, due_date, deviation,
  tolerance, verdict.
  derived enums: verdict (pass/fail/limited/unknown).
  derived: verdict = pass iff |deviation| ≤ tolerance.
  refs: ISO/IEC 17025; ISO 9001 clause 7.1.5.
