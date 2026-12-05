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
    "invoice_id": "id",
    "tax_id": "id",
    "total": "money",
    "amount": "money",
    # -- tables (dirty CSV rows) --
    "transaction_id": "id",
    "item": "text",
    "product": "text",
    "quantity": "int",
    "unit_price": "money",
    "payment_type": "text",
    # -- logs (raw lines) --
    "timestamp": "timestamp",
    "severity": "enum",
    "component": "text",
    "host": "id",
    "pid": "int",
    "event": "enum",
    "message": "template",
}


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


def _enum(value: Any) -> str:
    return str(value).strip().upper()


def _email(value: Any) -> str:
    return str(value).strip().lower()


def _int(value: Any) -> str:
    d = _alnum(value)
    return str(int(d)) if d.isdigit() else str(value).strip()


_DATE_FORMATS = ("%Y-%m-%d", "%d/%m/%Y", "%d-%m-%Y", "%d.%m.%Y", "%Y/%m/%d")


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
    # syslog: "Jan  5 12:03:04" (no year) -> month/day/time, year normalised out
    m = re.match(r"^([A-Z][a-z]{2})\s+(\d{1,2})\s+(\d{2}:\d{2}:\d{2})$", s)
    if m:
        try:
            dt = datetime.strptime(f"{m.group(1)} {m.group(2)} {m.group(3)}", "%b %d %H:%M:%S")
            return dt.strftime("0000-%m-%dT%H:%M:%S")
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


def _template(value: Any) -> str:
    """Collapse a free-text message to its log template (LogHub-style)."""
    s = str(value).strip().lower()
    s = re.sub(r"0x[0-9a-f]+", "<hex>", s)
    s = re.sub(r"\b\d+(?:\.\d+)?\b", "<n>", s)
    s = re.sub(r"[^a-z<>_ ]+", " ", s)
    return re.sub(r"\s+", " ", s).strip()


_NORMALISERS = {
    "text": _text,
    "id": _id,
    "enum": _enum,
    "email": _email,
    "int": _int,
    "date": _date,
    "timestamp": _timestamp,
    "money": _money,
    "template": _template,
}


def normalize(field: str, value: Any) -> str | None:
    """Canonical form used for equality and as the stored answer.

    `None` -> `None` (the model abstained). Any other value -> a string.
    """
    if value is None:
        return None
    return _NORMALISERS[field_type(field)](value)
