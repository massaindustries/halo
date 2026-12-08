#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
IL CUSTODE - LOGS source prototype. Deterministic, standard-library only.

Purpose
-------
Generate a synthetic, invented log corpus (no real logs, no real PII) plus a
corruption engine so that one training item = "clean ONE raw log line".

Each item carries six fields: timestamp, severity, component, host, pid, message.
The raw line may be well formed or corrupted with a VISIBLE cause. Every field's
gold is either a normalised value + calibrated confidence, or an abstention.
The timestamp is the exception: its gold is the *surface copied verbatim* (an ISO
date, a syslog date or an epoch number), because `fields.normalize` canonicalises
both sides of the comparison -- the model is never asked to do date arithmetic.

Public API
----------
    generate(seed, n) -> list[item]        # internal records w/ scenario map
    eval_items(seed, n) -> list[item]      # same shape, spec-compliant keys
    sft_rows(seed, n) -> list[row]         # {"prompt":[system,user,assistant]}

Determinism: per-item RNG seeded as f"{seed}:{i}"; Python's str seeding uses
SHA-512 (PEP-independent), so results do not depend on PYTHONHASHSEED.

Confidence policy
-----------------
    decidable, canonical surface .......... 0.95
    decidable, format variant (normalised)  0.90
    abstain (missing/garbled/truncated) ... 0.05
Abstention is encoded as {"value": null, "confidence": 0.05}.
"""

from __future__ import annotations

import json
import random
import re
from datetime import datetime, timedelta, timezone

# ---------------------------------------------------------------------------
# Schema / policy
# ---------------------------------------------------------------------------
FIELDS = ["timestamp", "severity", "component", "host", "pid", "message"]
SEVERITIES = ["DEBUG", "INFO", "WARN", "ERROR", "FATAL"]

DEC_CONF = 0.99   # decidable, canonical surface (this corpus parses ~99.7% right)
VAR_CONF = 0.97   # decidable, parseable but non-canonical surface
ABS_CONF = 0.05   # abstain

CORPUS_YEAR = 2026          # syslog lines have no year; normaliser assumes this
MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun",
          "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]

SYSTEM_PROMPT = (
    "You are a log-cleaning component. You receive ONE raw log line and must "
    "extract these fields: timestamp, severity, component, host, pid, message.\n"
    "Return STRICT JSON only, in this exact shape, with every field present:\n"
    '{"fields": {' + ", ".join(
        f'"{f}": {{"value": "<value or null>", "confidence": 0.0}}' for f in FIELDS
    ) + "}}\n"
    "Copy the timestamp token EXACTLY as it is printed on the line (an ISO date, "
    "a syslog date like 'Mar  5 12:03:04', or an epoch number); do NOT reformat "
    "it -- the pipeline canonicalises it later. Normalise the other fields: "
    "severity -> one "
    "of DEBUG/INFO/WARN/ERROR/FATAL (upper); pid -> integer; component and host -> "
    "lowercase; message -> trimmed, internal whitespace collapsed.\n"
    "If a field is absent, truncated away, or its value is destroyed/unparseable, "
    "output {\"value\": null} and a low confidence (~0.05). Otherwise output the "
    "normalised value with a high confidence (~0.95; ~0.90 if the surface format "
    "differs from canonical but is still decidable). No prose, JSON only."
)

USER_TEMPLATE = "Clean this raw log line and answer as strict JSON.\nRAW: {raw}"
LAYOUTS = ["syslog", "json", "logfmt"]

# ---------------------------------------------------------------------------
# Invented systems
# ---------------------------------------------------------------------------
COMPONENTS = [
    "auth", "payment-svc", "postgres", "redis", "nginx", "kafka", "scheduler",
    "billing", "notify-svc", "storage", "api-gateway", "mailer", "cache",
    "search", "session",
]
HOSTS = [
    "web-01", "web-02", "web-03", "web-04", "db-01", "db-02", "cache-01",
    "mq-01", "lb-01", "worker-01", "worker-02", "worker-03",
]

REASONS = ["insufficient funds", "card expired", "do not honor",
           "invalid cvv", "3d-secure failed", "risk block"]
TABLES = ["orders", "users", "sessions", "payments", "events"]
MOUNTS = ["/", "/data", "/var", "/home", "/tmp", "/mnt/vol1"]
PATHS = ["/api/v1/orders", "/health", "/api/v1/users/42",
         "/static/app.js", "/api/v1/payments"]
STATUS = ["200", "201", "204", "301", "400", "401", "403", "404",
          "500", "502", "503"]
METHODS = ["GET", "POST", "PUT", "DELETE"]
CHANNELS = ["email", "sms", "push"]
DOMAINS = ["example.net", "mail.corp", "notify.example"]
OPS = ["hit", "miss", "set", "expire", "evict"]
SLOTS = ["slot_a", "slot_b", "slot_replica"]
JOBS = ["nightly-compact", "rotate-keys", "rebuild-index", "send-digest", "gc-tmp"]
BROKER_REASONS = ["connection reset", "timeout", "auth failed"]
PORTS = ["9092", "5432", "6379", "443"]

# Template bank: (severity, component, message template).
# {placeholders} are filled by _PH below; invented ids only.
TEMPLATES = [
    ("INFO",  "auth",        "User {uid} logged in from {ip}"),
    ("INFO",  "auth",        "User {uid} logged out"),
    ("WARN",  "auth",        "Failed password for {uid} from {ip} (attempt {n})"),
    ("ERROR", "auth",        "Authentication service unavailable, rejecting {uid}"),
    ("INFO",  "payment-svc", "Payment {txn} captured for order {order}"),
    ("WARN",  "payment-svc", "Payment {txn} declined: {reason}"),
    ("ERROR", "payment-svc", "Payment gateway timeout after {ms}ms for order {order}"),
    ("INFO",  "postgres",    "Checkpoint complete: wrote {n} buffers"),
    ("WARN",  "postgres",    "Slow query {ms}ms on table {table}"),
    ("ERROR", "postgres",    "Could not connect to replication slot {slot}"),
    ("INFO",  "redis",       "Background saving terminated with success"),
    ("WARN",  "redis",       "Used memory at {pct}% of maxmemory"),
    ("INFO",  "nginx",       "{method} {path} {status} {ms}ms"),
    ("WARN",  "nginx",       "Upstream {host} timed out after {ms}ms"),
    ("INFO",  "kafka",       "Committed offset {n} for partition {part}"),
    ("ERROR", "kafka",       "Broker {host}:{port} disconnected: {broker_reason}"),
    ("INFO",  "scheduler",   "Job {job} finished in {ms}ms"),
    ("ERROR", "scheduler",   "Job {job} failed: {reason}"),
    ("WARN",  "storage",     "Disk usage at {pct}% on {mount}"),
    ("FATAL", "storage",     "Filesystem {mount} is read-only, halting"),
    ("INFO",  "notify-svc",  "Delivered {n} notifications via {channel}"),
    ("WARN",  "mailer",      "Deferred {n} messages to {domain}"),
    ("INFO",  "api-gateway", "{method} {path} {status} {ms}ms"),
    ("DEBUG", "cache",       "Cache {op} for key {key}"),
    ("INFO",  "billing",     "Invoice {inv} generated for {user}"),
    ("FATAL", "api-gateway", "Out of memory, terminating worker {wid}"),
]

_PH = {
    "uid": lambda r: "usr-" + "".join(r.choice("0123456789abcdef") for _ in range(6)),
    "user": lambda r: "u" + "".join(r.choice("0123456789") for _ in range(5)),
    "ip": lambda r: "%d.%d.%d.%d" % (10, r.randrange(0, 4), r.randrange(0, 256), r.randrange(1, 255)),
    "n": lambda r: str(r.randrange(1, 5000)),
    "txn": lambda r: "TXN-" + "".join(r.choice("0123456789") for _ in range(8)),
    "order": lambda r: "ORD-" + "".join(r.choice("0123456789") for _ in range(6)),
    "reason": lambda r: r.choice(REASONS),
    "broker_reason": lambda r: r.choice(BROKER_REASONS),
    "ms": lambda r: str(r.randrange(5, 5000)),
    "table": lambda r: r.choice(TABLES),
    "slot": lambda r: r.choice(SLOTS),
    "pct": lambda r: str(r.randrange(1, 100)),
    "path": lambda r: r.choice(PATHS),
    "status": lambda r: r.choice(STATUS),
    "method": lambda r: r.choice(METHODS),
    "host": lambda r: r.choice(HOSTS),
    "part": lambda r: str(r.randrange(0, 32)),
    "port": lambda r: r.choice(PORTS),
    "job": lambda r: r.choice(JOBS),
    "mount": lambda r: r.choice(MOUNTS),
    "channel": lambda r: r.choice(CHANNELS),
    "domain": lambda r: r.choice(DOMAINS),
    "op": lambda r: r.choice(OPS),
    "key": lambda r: "k:" + "".join(r.choice("0123456789abcdef") for _ in range(6)),
    "inv": lambda r: "INV-" + "".join(r.choice("0123456789") for _ in range(6)),
    "wid": lambda r: str(r.randrange(1, 9)),
}

# Garbled surfaces: visibly destroyed values -> abstain.
GARBLE = {
    "timestamp": ["########", "0000-00-00T00:00:00Z", "2026-13-45T99:99:99Z",
                   "NaN", "------------"],
    "severity":  ["UNKNOWN", "?????", "SEV_ERR", "NONE"],
    "component": ["????", "########", "<null>"],
    "host":      ["????????", "########", "host-?"],
    "pid":       ["####", "0xZZ", "ERR", "NaN"],
    "message":   ["########", "<corrupted>", "..."],
}

# ---------------------------------------------------------------------------
# Timestamp surfaces
# ---------------------------------------------------------------------------
TS_FORMATS = ["iso", "syslog", "epoch"]


def _fmt_ts(dt: datetime, fmt: str) -> str:
    if fmt == "iso":
        return dt.strftime("%Y-%m-%dT%H:%M:%SZ")
    if fmt == "syslog":
        return "%s %2d %s" % (MONTHS[dt.month - 1], dt.day, dt.strftime("%H:%M:%S"))
    if fmt == "epoch":
        return str(int(dt.timestamp()))
    raise ValueError(fmt)


# ---------------------------------------------------------------------------
# Normalisation (what the model's answer is converted to before scoring)
# ---------------------------------------------------------------------------
_SEV_MAP = {"DEBUG": "DEBUG", "INFO": "INFO", "WARN": "WARN", "WARNING": "WARN",
            "ERROR": "ERROR", "ERR": "ERROR", "FATAL": "FATAL",
            "CRIT": "FATAL", "CRITICAL": "FATAL"}


def norm_timestamp(text):
    """Any supported surface -> 'YYYY-MM-DDTHH:MM:SSZ'; None if unparseable."""
    if text is None:
        return None
    s = text.strip()
    if s.isdigit():
        try:
            return datetime.fromtimestamp(int(s), timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        except (OverflowError, OSError, ValueError):
            return None
    for fmt in ("%Y-%m-%dT%H:%M:%SZ", "%Y-%m-%dT%H:%M:%S", "%Y-%m-%d %H:%M:%S"):
        try:
            return datetime.strptime(s, fmt).replace(tzinfo=timezone.utc).strftime(
                "%Y-%m-%dT%H:%M:%SZ")
        except ValueError:
            pass
    # syslog: "Jan  5 12:03:04" -> collapse padding, assume CORPUS_YEAR
    try:
        flat = " ".join(s.split())
        dt = datetime.strptime("%d %s" % (CORPUS_YEAR, flat), "%Y %b %d %H:%M:%S")
        return dt.replace(tzinfo=timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    except ValueError:
        return None


def norm_severity(text):
    if text is None:
        return None
    return _SEV_MAP.get(text.strip().upper())


def norm_pid(text):
    if text is None:
        return None
    s = text.strip()
    return int(s) if s.isdigit() else None


def norm_id(text):
    return None if text is None else text.strip().lower()


def norm_message(text):
    return None if text is None else " ".join(text.split())


_NORMALISERS = {
    "timestamp": norm_timestamp,
    "severity": norm_severity,
    "component": norm_id,
    "host": norm_id,
    "pid": norm_pid,
    "message": norm_message,
}


def normalise(field: str, value):
    return _NORMALISERS[field](value)


# ---------------------------------------------------------------------------
# Layout builders: return (raw_line, {field: (start, end) char span)})
# ---------------------------------------------------------------------------
def _build_json(s, omit):
    parts, spans, pos = [], {}, [0]

    def add(t):
        parts.append(t)
        pos[0] += len(t)

    def fld(name):
        st = pos[0]
        add(s[name])
        spans[name] = (st, pos[0])

    add("{")
    first = True
    for key, f in [("ts", "timestamp"), ("level", "severity"), ("component", "component"),
                   ("host", "host"), ("pid", "pid"), ("msg", "message")]:
        if f in omit:
            continue
        if not first:
            add(",")
        add('"%s":"' % key)
        fld(f)
        add('"')
        first = False
    add("}")
    return "".join(parts), spans


def _build_logfmt(s, omit):
    parts, spans, pos = [], {}, [0]

    def add(t):
        parts.append(t)
        pos[0] += len(t)

    def fld(name):
        st = pos[0]
        add(s[name])
        spans[name] = (st, pos[0])

    first = True
    for key, f in [("ts", "timestamp"), ("level", "severity"), ("component", "component"),
                   ("host", "host"), ("pid", "pid"), ("msg", "message")]:
        if f in omit:
            continue
        if not first:
            add(" ")
        add(key + "=")
        if f == "message":
            add('"')
            fld(f)
            add('"')
        else:
            fld(f)
        first = False
    return "".join(parts), spans


def _build_syslog(s, omit):
    """<ts> <host> <component>[<pid>]: <SEVERITY> <message>"""
    parts, spans, pos = [], {}, [0]

    def add(t):
        parts.append(t)
        pos[0] += len(t)

    def fld(name):
        st = pos[0]
        add(s[name])
        spans[name] = (st, pos[0])

    fld("timestamp")
    add(" ")
    fld("host")
    add(" ")
    fld("component")
    if "pid" not in omit:
        add("[")
        fld("pid")
        add("]")
    add(": ")
    if "severity" not in omit:
        fld("severity")
        if "message" not in omit:
            add(" ")
    if "message" not in omit:
        fld("message")
    return "".join(parts), spans


_BUILDERS = {"json": _build_json, "logfmt": _build_logfmt, "syslog": _build_syslog}

# Fields that a layout can genuinely drop (used by the "missing" corruption).
REMOVABLE = {
    "json": set(FIELDS),
    "logfmt": set(FIELDS),
    "syslog": {"pid", "severity", "message"},
}


# ---------------------------------------------------------------------------
# Record generation
# ---------------------------------------------------------------------------
def _fill(rand, tmpl):
    for name in re.findall(r"\{(\w+)\}", tmpl):
        tmpl = tmpl.replace("{" + name + "}", _PH[name](rand))
    return tmpl


def _random_dt(rand):
    start = datetime(CORPUS_YEAR, 1, 1, tzinfo=timezone.utc)
    return start + timedelta(seconds=rand.randrange(0, 365 * 86400))


def _make_record(rand):
    sev, comp, tmpl = TEMPLATES[rand.randrange(len(TEMPLATES))]
    return {
        "timestamp": _random_dt(rand),
        "severity": sev,
        "component": comp,
        "host": rand.choice(HOSTS),
        "pid": rand.randrange(100, 99999),
        "message": _fill(rand, tmpl),
    }


def _surface_record(rand, rec):
    """Canonical rendered surfaces (timestamp format chosen per item)."""
    ts_fmt = rand.choice(TS_FORMATS)
    s = {}
    for f in FIELDS:
        if f == "timestamp":
            s[f] = _fmt_ts(rec["timestamp"], ts_fmt)
        elif f == "pid":
            s[f] = str(rec["pid"])
        else:
            s[f] = str(rec[f])
    return ts_fmt, s


def _apply_variant(rand, rec, s, ts_fmt, field):
    """Non-canonical but parseable surface -> still decidable."""
    if field == "timestamp":
        alt = [x for x in TS_FORMATS if x != ts_fmt]
        return _fmt_ts(rec["timestamp"], rand.choice(alt))
    if field == "severity":
        return rand.choice([rec["severity"].lower(), rec["severity"].capitalize()])
    if field in ("component", "host"):
        return rec[field].upper()
    if field == "pid":
        return str(rec["pid"]).zfill(6)
    return s[field]


# ---------------------------------------------------------------------------
# Item builder
# ---------------------------------------------------------------------------
VARIANT_FIELDS = ["timestamp", "severity", "component", "host", "pid"]


def _make_item(seed, i):
    rand = random.Random("%s:%d" % (seed, i))
    rec = _make_record(rand)
    layout = rand.choice(LAYOUTS)
    ts_fmt, s = _surface_record(rand, rec)
    scenario = {f: "clean" for f in FIELDS}
    omit, garbled, variant = set(), set(), set()

    # ---- pick exactly one corruption mode ----
    r = rand.random()
    mode = "clean"
    if r < 0.40:
        mode = "clean"
    elif r < 0.55:
        mode = "missing"
        f = rand.choice(sorted(REMOVABLE[layout]))
        omit.add(f)
        scenario[f] = "missing"
    elif r < 0.70:
        mode = "garbled"
        f = rand.choice(FIELDS)
        garbled.add(f)
        scenario[f] = "garbled"
    elif r < 0.85:
        mode = "truncation"
    else:
        mode = "variant"
        f = rand.choice(VARIANT_FIELDS)
        variant.add(f)
        scenario[f] = "variant"

    # ---- materialise surfaces ----
    for f in variant:
        s[f] = _apply_variant(rand, rec, s, ts_fmt, f)
    for f in garbled:
        s[f] = rand.choice(GARBLE[f])

    raw, spans = _BUILDERS[layout](s, omit)

    # ---- truncation: cut near the tail, then any field not fully inside the
    #      prefix abstains; earlier fields stay decidable ----
    if mode == "truncation":
        lo = max(8, int(len(raw) * 0.35))
        if len(raw) > lo:
            cut = rand.randrange(lo, len(raw))
            raw = raw[:cut]
            for f, (a, b) in spans.items():
                if b > cut:
                    scenario[f] = "truncated"
        else:
            mode = "clean"

    # ---- gold ----
    gold = {}
    for f in FIELDS:
        sc = scenario[f]
        if sc in ("missing", "garbled", "truncated"):
            gold[f] = {"value": None, "confidence": ABS_CONF}
        else:
            # The timestamp is echoed verbatim (the surface the model copies);
            # every other field is normalised here. `fields.normalize` canonicalises
            # both sides of the comparison, so an echoed ISO / syslog / epoch string
            # scores the same as a canonical one -- the model never has to do the
            # date arithmetic.
            value = s[f] if f == "timestamp" else normalise(f, s[f])
            gold[f] = {
                "value": value,
                "confidence": VAR_CONF if sc == "variant" else DEC_CONF,
            }

    item = {
        "id": "logs-%s-%05d" % (seed, i),
        "source": "logs",
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": USER_TEMPLATE.format(raw=raw)},
        ],
        "fields": list(FIELDS),
        "gold": gold,
        "scenario": scenario,
        "raw": raw,
        "layout": layout,
        "mode": mode,
        "ts_surface_format": ts_fmt,
    }
    return item


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------
def generate(seed, n):
    return [_make_item(seed, i) for i in range(n)]


def eval_items(seed, n):
    # Same dicts; the required keys are present plus debug keys (raw/layout).
    return generate(seed, n)


def _assistant_answer(item):
    return json.dumps({"fields": {f: item["gold"][f] for f in FIELDS}},
                      ensure_ascii=False, sort_keys=True)


def sft_rows(seed, n):
    rows = []
    for item in generate(seed, n):
        rows.append({
            "prompt": [
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": item["messages"][1]["content"]},
                {"role": "assistant", "content": _assistant_answer(item)},
            ],
            "item_id": item["id"],
            "source": "logs",
        })
    return rows


# ---------------------------------------------------------------------------
# CLI / report
# ---------------------------------------------------------------------------
def _scenario_mix(items):
    modes, per_field = {}, {f: 0 for f in FIELDS}
    layouts = {}
    for it in items:
        modes[it["mode"]] = modes.get(it["mode"], 0) + 1
        layouts[it["layout"]] = layouts.get(it["layout"], 0) + 1
        for f in FIELDS:
            if it["gold"][f]["value"] is None:
                per_field[f] += 1
    return modes, per_field, layouts


def main():
    seed = 7
    print("=== template bank: %d templates | components: %d | hosts: %d"
          % (len(TEMPLATES), len(COMPONENTS), len(HOSTS)))
    print("=== layouts:", LAYOUTS, "| ts surfaces:", TS_FORMATS)

    # five examples, one per corruption mode where possible
    wanted = ["clean", "missing", "garbled", "truncation", "variant"]
    shown, seen = [], set()
    for it in generate(seed, 400):
        if it["mode"] in wanted and it["mode"] not in seen:
            seen.add(it["mode"])
            shown.append(it)
        if len(seen) == len(wanted):
            break
    for it in shown:
        print("\n--- id=%s  layout=%s  mode=%s  ts_surface=%s"
              % (it["id"], it["layout"], it["mode"], it["ts_surface_format"]))
        print("RAW :", it["raw"])
        print("GOLD:", json.dumps(it["gold"], ensure_ascii=False, sort_keys=True))
        print("SCEN:", json.dumps(it["scenario"], sort_keys=True))

    # deterministic mix over 1000 items
    items = generate(seed, 1000)
    modes, per_field, layouts = _scenario_mix(items)
    print("\n=== scenario mix over %d items (seed=%d)" % (len(items), seed))
    for k in ["clean", "missing", "garbled", "truncation", "variant"]:
        print("  %-11s %4d  (%.1f%%)" % (k, modes.get(k, 0), 100.0 * modes.get(k, 0) / len(items)))
    print("  layouts:", {k: layouts[k] for k in sorted(layouts)})
    print("  per-field abstain:", {f: per_field[f] for f in FIELDS})

    # durability check
    a = generate(seed, 25)
    b = generate(seed, 25)
    print("\n=== determinism:", "OK" if a == b else "FAIL")
    print("=== sft row sample:")
    print(json.dumps(sft_rows(seed, 1)[0], ensure_ascii=False, indent=2)[:1200])


if __name__ == "__main__":
    main()
