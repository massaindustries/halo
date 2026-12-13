#!/usr/bin/env python3
"""IL CUSTODE -- typed field normalisation, shared by every source.

A field is compared by its *type*, not its name: an invoice `total`, a table
`unit_price` and a supplier `payment_terms_days` are reduced to one canonical
string before the scorer looks at them. The model's answer and the gold pass
through the same function, so a pure surface difference (a spaced IBAN, an
epoch timestamp, `1.000,00` vs `1000.00`) never counts as an error.

`TYPES` is the one registry. A field a source introduces is named here; an
unknown name falls through to `text` (uppercased, punctuation removed). The
normaliser returns `None` only for `None`: "the model abstained" stays distinct
from "the value normalises to the empty string".
"""

from __future__ import annotations

import re
from datetime import datetime
from typing import Any

# --------------------------------------------------------------------------- #
# Type registry: field name -> type
# --------------------------------------------------------------------------- #

TYPES: dict[str, str] = {
    # -- supplier master data (the incumbent task) --
    "legal_name": "text",
    "city": "text",
    "vat_id": "id",
    "iban": "id",
    "postal_code": "id",
    "country": "enum",
    "currency": "enum",
    "payment_terms_days": "int",
    "contact_email": "email",
    # -- documents (scans) --
    "vendor": "text",
    "company": "text",
    "address": "text",
    "date": "date",
    "date_iso": "date",
    "invoice_id": "id",
    "tax_id": "id",
    "total": "money",
    "amount": "money",
    # -- tables (dirty CSV rows) --
    "transaction_id": "id",
    "item": "enum",
    "product": "text",
    "quantity": "int",
    "unit_price": "money",
    "payment_type": "enum",
    "payment_method": "enum",
    "location": "enum",
    # -- logs (raw lines) --
    "timestamp": "timestamp",
    "severity": "enum",
    "component": "slug",
    "host": "slug",
    "pid": "int",
    "event": "enum",
    "message": "free",
    # -- high-stakes document queues (external/critical) --
    # intake
    "document_type": "enum",
    "patient_name": "person",
    "patient_dob": "date",
    "mrn": "id",
    "referring_provider": "person",
    "specialty": "name",
    "payer": "payer",
    "auth_number": "id",
    "urgency": "enum",
    "pages_declared": "int",
    # medication reconciliation
    "patient_id": "id",
    "drug_generic": "name",
    "dose": "number",
    "dose_unit": "unit",
    "frequency": "enum",
    "route": "enum",
    "discrepancy_type": "enum",
    "discrepancy_severity": "enum",
    "source_of_truth": "enum",
    # laboratory
    "collection_ts": "timestamp",
    "test_name": "name",
    "value": "number",
    "unit": "unit",
    "ref_low": "number",
    "ref_high": "number",
    "flag": "enum",
    # pharmacovigilance
    "case_id": "id",
    "patient_age": "int",
    "patient_sex": "enum",
    "suspect_drug": "name",
    "indication": "name",
    "event_term": "name",
    "onset_date": "date",
    "seriousness": "enum",
    "seriousness_criteria": "enum",
    "reporter_type": "enum",
    # trial eligibility
    "criterion_id": "id",
    "assessment": "enum",
    "supporting_value": "text",
    "supporting_unit": "text",
    "reason_code": "enum",
    # prior authorization
    "cpt": "id",
    "procedure": "name",
    "policy_id": "id",
    "criteria_met": "int",
    "criteria_total": "int",
    "decision": "enum",
    "missing_criterion": "id",
    "auth_required": "enum",
    # manufacturing (MfgBench): the same field names appear across queues, so one
    # entry each. Numbers must compare as numbers — the text fallback turns
    # 18640.0 into "186400" and marks a correct answer wrong.
    "po_number": "id",
    "part_number": "id",
    "quantity": "number",
    "unit_price": "number",
    "currency": "text",
    "incoterm": "enum",
    "requested_date": "date",
    "customer": "name",
    "priority": "enum",
    "assembly_pn": "id",
    "component_pn": "id",
    "qty_per_assembly": "number",
    "material_grade": "text",
    "finish": "text",
    "effectivity_date": "date",
    "change_class": "enum",
    "approved_by": "name",
    "work_order": "id",
    "operation_no": "number",
    "work_center": "text",
    "setup_min": "number",
    "cycle_min": "number",
    "tool_id": "id",
    "tolerance_mm": "number",
    "inspector": "name",
    "status": "enum",
    "report_id": "id",
    "characteristic": "text",
    "nominal": "number",
    "tol_plus": "number",
    "tol_minus": "number",
    "measured": "number",
    "result": "enum",
    "disposition": "enum",
    "lot": "id",
    "heat_number": "id",
    "certificate_type": "enum",
    "received_date": "date",
    "qty_received": "number",
    "parent_lot": "id",
    "shipment_id": "id",
    "packages": "number",
    "gross_weight_kg": "number",
    "dimensions_cm": "text",
    "hs_code": "id",
    "country_of_origin": "id",
    "invoice_value": "number",
    "consignee": "name",
}

# Logistics / pharma / energy / water (the four added benchmark suites). Types are
# registered here, in the one registry, before any of those suites is scored.
TYPES.update({
    **{k: "id" for k in (
        "booking_ref", "asn_id", "shipment_ref", "sscc", "gtin", "bl_number",
        "container_id", "seal_number", "task_id", "location", "item_code", "mrn",
        "delivery_id", "invoice_ref", "batch_id", "product_code", "deviation_id",
        "protocol_id", "equipment_id", "coa_id", "study_id", "change_id",
        "incident_id", "asset_id", "alarm_id", "meter_id", "account_ref",
        "permit_id", "report_id", "sample_id", "log_id", "discharge_id",
        "permit_ref", "record_id", "lot", "hs_code",
    )},
    **{k: "enum" for k in (
        "mode", "freight_terms", "inspection_result", "declaration_type",
        "exception_code", "payment_recommendation", "severity", "area",
        "validation_type", "acceptance_result", "condition", "risk_class",
        "change_type", "capa_status", "cause", "work_type", "alarm_state",
        "estimated_flag", "compliance", "risk_level",
    )},
    **{k: "date" for k in (
        "ready_date", "expected_date", "issued_date", "receipt_date",
        "submission_date", "delivered_date", "start_date", "end_date",
        "opened_date", "due_date", "test_date", "pull_date", "event_date",
        "restored_date", "scheduled_date", "completed_date", "period_start",
        "period_end", "read_date", "expiry_date", "reported_date", "sample_date",
        "operating_date", "submitted_date", "located_date", "repaired_date",
        "record_date",
    )},
    **{k: "number" for k in (
        "packages", "qty_units", "pieces", "qty_expected", "qty_received",
        "customs_value", "packages_delivered", "temperature_c", "freight_amount",
        "batch_size", "deviation_count", "approval_count", "limit_low",
        "limit_high", "result_value", "timepoint_months", "customers_affected",
        "value", "threshold", "opening_reading", "closing_reading",
        "consumption_kwh", "isolation_points", "co2_tonnes", "nox_kg",
        "limit_value", "flow_mld", "turbidity_ntu", "chlorine_mg_l",
        "alarms_count", "samples_taken", "samples_failed", "water_lost_m3",
        "bod_mg_l", "cod_mg_l", "suspended_solids_mg_l", "limit_bod",
        "dose_mg_l", "tank_level_pct",
    )},
    "shipper": "name", "carrier": "name", "operator": "name", "declarant": "name",
    "pod_signatory": "name", "supervisor": "name", "owner": "name",
    "approved_by": "name", "analyst": "name", "reported_by": "name",
    "issuer": "name", "responsible_person": "name", "shift_supervisor": "name",
    "origin": "text", "destination": "text", "equipment": "text",
    "facility": "text", "customs_office": "text", "procedure_code": "text",
    "strength": "text", "line": "text", "root_cause": "text", "site": "text",
    "test_name": "text", "lab": "text", "system_or_product": "text",
    "crew": "text", "point_name": "text", "tariff_code": "text",
    "parameter": "text", "plant": "text", "supply_zone": "text",
    "regulator": "text", "asset_or_main": "text", "plant_or_stage": "text",
    "chemical": "text", "currency": "text", "country_of_origin": "id",
})


def field_type(field: str) -> str:
    return TYPES.get(field, "text")


# --------------------------------------------------------------------------- #
# Per-type canonical forms
# --------------------------------------------------------------------------- #

def _alnum(value: Any) -> str:
    return re.sub(r"[^0-9A-Za-z]", "", "" if value is None else str(value))


def _text(value: Any) -> str:
    return _alnum(value).upper()


def _id(value: Any) -> str:
    return _alnum(value).upper()


# Enum aliases: the source decides the canonical spelling; these fold the
# surfaces a model may emit back onto it (the log severity vocabulary).
_ENUM_ALIASES = {
    "WARNING": "WARN",
    "ERR": "ERROR",
    "CRIT": "FATAL",
    "CRITICAL": "FATAL",
}


def _enum(value: Any) -> str:
    v = str(value).strip().upper()
    return _ENUM_ALIASES.get(v, v)


def _email(value: Any) -> str:
    return str(value).strip().lower()


def _int(value: Any) -> str:
    d = _alnum(value)
    return str(int(d)) if d.isdigit() else str(value).strip()


_DATE_FORMATS = (
    "%Y-%m-%d", "%d/%m/%Y", "%d-%m-%Y", "%d.%m.%Y", "%Y/%m/%d",
    "%d %B %Y", "%d %b %Y", "%d %B, %Y", "%d %b, %Y",
    "%B %d, %Y", "%b %d, %Y", "%B %d %Y", "%b %d %Y",
    "%d %B %y", "%d %b %y",
)


def _date(value: Any) -> str:
    s = str(value).strip()
    for fmt in _DATE_FORMATS:
        try:
            return datetime.strptime(s, fmt).strftime("%Y-%m-%d")
        except ValueError:
            pass
    return _alnum(value)


_TS_FORMATS = (
    "%Y-%m-%dT%H:%M:%S", "%Y-%m-%d %H:%M:%S", "%Y-%m-%dT%H:%M:%SZ",
    "%Y-%m-%dT%H:%M:%S%z", "%Y-%m-%d %H:%M:%S%z", "%Y/%m/%d %H:%M:%S",
    "%Y-%m-%dT%H:%M", "%Y-%m-%d %H:%M", "%Y/%m/%d %H:%M",
)


def _timestamp(value: Any) -> str:
    s = str(value).strip()
    # epoch seconds (10 digits) -> UTC
    if s.isdigit() and len(s) in (10, 13):
        try:
            secs = int(s[:10])
            return datetime.utcfromtimestamp(secs).strftime("%Y-%m-%dT%H:%M:%S")
        except (ValueError, OSError, OverflowError):
            pass
    for fmt in _TS_FORMATS:
        try:
            return datetime.strptime(s, fmt).strftime("%Y-%m-%dT%H:%M:%S")
        except ValueError:
            pass
    # syslog: "Jan  5 12:03:04" (no year). The log source dates its invented
    # corpus to 2026, so the surface is folded onto that same year: the model may
    # echo the syslog line verbatim and still score the canonical timestamp.
    m = re.match(r"^([A-Z][a-z]{2})\s+(\d{1,2})\s+(\d{2}:\d{2}:\d{2})$", s)
    if m:
        try:
            dt = datetime.strptime(f"{m.group(1)} {m.group(2)} {m.group(3)}", "%b %d %H:%M:%S")
            return dt.replace(year=2026).strftime("%Y-%m-%dT%H:%M:%S")
        except ValueError:
            pass
    return _alnum(value)


def _money(value: Any) -> str:
    s = str(value).strip()
    s = re.sub(r"[^\d.,\-]", "", s)
    if not s:
        return s
    neg = s.startswith("-")
    s = s.lstrip("-")
    if "," in s and "." in s:
        # the separator that comes last is the decimal one
        if s.rfind(",") > s.rfind("."):
            s = s.replace(".", "").replace(",", ".")
        else:
            s = s.replace(",", "")
    elif "," in s:
        parts = s.split(",")
        if len(parts) == 2 and len(parts[-1]) == 2:
            s = s.replace(",", ".")
        else:
            s = s.replace(",", "")
    try:
        out = f"{float(s):.2f}"
    except ValueError:
        return str(value).strip()
    return ("-" + out) if (neg and not out.startswith("-")) else out


def _slug(value: Any) -> str:
    """A machine identifier in a log: lower-cased, punctuation kept (`web-01`).

    Distinct from `id` (which strips punctuation and upper-cases) and from
    `text` (which upper-cases): component and host names are their own surface.
    """
    return str(value).strip().lower()


def _free(value: Any) -> str:
    """Free text (a log message): collapse runs of whitespace, keep case.

    Unlike the old template collapse, this does not fold numbers or case away:
    the model is asked to *recover* the message, so two messages that differ only
    in a value must not compare equal.
    """
    return re.sub(r"\s+", " ", str(value).strip())


def _name(value: Any) -> str:
    """A person, drug or organisation name: order-insensitive.

    A model may echo "Calloway, Ruth A." as "Ruth A. Calloway"; that is the same
    name, not an error. Folding to sorted lower-cased tokens keeps the comparison
    honest without rewarding a wrong name.
    """
    tokens = re.findall(r"[0-9a-z]+", str(value).lower())
    return " ".join(sorted(tokens))


# A title or a post-nominal is not part of the identity. In an intake queue
# "Elena Marsh" and "Elena Marsh, MD" are the same referring provider, and scoring
# them apart would manufacture errors the deployment never sees.
_TITLES = {"dr", "prof", "professor", "mr", "mrs", "ms", "miss", "sir", "dame"}
_CREDENTIALS = {
    "md", "do", "mbbs", "mbchb", "mb", "chb", "mrcgp", "mrcp", "frcs", "facc", "facp",
    "phd", "msc", "bsc", "mph", "mba", "rn", "np", "pa", "pac", "od", "dpm", "dds",
    "dmd", "aprn", "crna", "lcsw", "psyd", "pharmd", "rph", "cde", "ccrn", "faap",
    "facs", "faan", "mbe", "obe", "cbe",
}

# Plan tiers are not part of the payer's identity.
_PLAN_TIERS = {"ppo", "hmo", "pos", "epo", "hdhp", "pffs", "snp"}


def _person(value: Any) -> str:
    """A person's name: order-insensitive and credential-blind.

    Extra non-credential tokens still count, so a model that returns the provider
    *and their practice* is still wrong.
    """
    tokens = re.findall(r"[0-9a-z]+", str(value).lower())
    kept = [t for t in tokens if t not in _TITLES and t not in _CREDENTIALS]
    return " ".join(sorted(kept))


def _payer(value: Any) -> str:
    """An insurance plan: the payer's name, without acronym or plan type.

    "Cascade Mutual Health Plan", "Cascade Mutual Health Plan (PPO)" and
    "Cascade Mutual Health Plan (CMHP) PPO" are one payer written three ways. The
    field is the payer, not the product tier, so the tier is folded away.
    """
    text = re.sub(r"\([^)]*\)", " ", str(value))
    tokens = [t for t in re.findall(r"[0-9A-Za-z]+", text)
              if t.lower() not in _PLAN_TIERS]
    return _name(" ".join(tokens))


def _unit(value: Any) -> str:
    """A unit of measure: micro is the same character in every alphabet.

    A report may print `umol/L`, `µmol/L` or `μmol/L`. Folding the two micro
    signs to `u` before stripping punctuation keeps them one unit, which they are.
    `µg` and `mcg` are also the same unit, so a leading microgram folds to `mcg`.
    """
    s = _alnum(re.sub(r"[\u00b5\u03bc]", "u", str(value))).lower()
    return "mcg" + s[2:] if s.startswith("ug") else s


def _number(value: Any) -> str:
    """A measured quantity: 4 significant figures.

    A unit conversion (lb -> kg, mg/dL -> umol/L) rounds, so exact equality would
    punish a correct answer. Four significant figures keeps 1.2 distinct from 12
    and 1240 from 1249 while tolerating the last digit of a conversion.
    """
    s = str(value).strip().replace(" ", "").replace("\u00a0", "")
    if re.search(r",\d{3}$", s) and s.count(",") == 1:
        s = s.replace(",", "")           # 1,200 -> 1200
    elif s.count(",") == 1 and "." not in s:
        s = s.replace(",", ".")          # 1,2 -> 1.2
    elif "," in s:
        s = s.replace(",", "")
    try:
        x = float(s)
    except ValueError:
        return _alnum(value)
    if x == int(x) and abs(x) < 1e15:
        return str(int(x))
    return f"{x:.4g}"


_NORMALISERS = {
    "text": _text,
    "id": _id,
    "enum": _enum,
    "email": _email,
    "int": _int,
    "date": _date,
    "timestamp": _timestamp,
    "money": _money,
    "slug": _slug,
    "free": _free,
    "name": _name,
    "person": _person,
    "payer": _payer,
    "unit": _unit,
    "number": _number,
}


def normalize(field: str, value: Any) -> str | None:
    """Canonical form used for equality and as the stored answer.

    `None` -> `None` (the model abstained). Any other value -> a string.
    """
    if value is None:
        return None
    return _NORMALISERS[field_type(field)](value)
