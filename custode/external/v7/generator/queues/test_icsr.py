#!/usr/bin/env python3
"""Self-test for the `icsr` queue builder.

Builds every variant twice from different seeds and checks the contract in
QUEUE_BUILDER_SPEC.md, plus the three things this queue can get wrong:

  * a seriousness class the document does not actually support,
  * a reaction term that leaks a code, which the source licence forbids, and
  * a twin pair that differs in more than the one sentence or the one glyph.

Run:  python test_icsr.py
"""

from __future__ import annotations

import difflib
import os
import random
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)                    # this module
sys.path.insert(0, os.path.dirname(HERE))   # provenance, doc, sources, validate

import icsr  # noqa: E402
import validate  # noqa: E402
from provenance import commits, confidence_for  # noqa: E402
from sources import Sources  # noqa: E402

SEEDS = (7919, 104729)

SEXES = {"male", "female", "unknown"}
SERIOUSNESS = {"serious", "non_serious", "unknown"}
CRITERIA = {
    "death", "life_threatening", "hospitalization", "disability", "congenital_anomaly",
    "other_medically_important", "no_criterion", "unknown",
}
REPORTERS = {"physician", "pharmacist", "other_hcp", "consumer", "literature", "other",
             "unknown"}

EIGHT_DIGITS = re.compile(r"\b\d{8}\b")
ENUMS = {"patient_sex", "seriousness", "seriousness_criteria", "reporter_type"}
FAILS: list[str] = []


def _squash(s) -> str:
    return re.sub(r"\s+", " ", str(s)).strip().lower()


def check(cond, msg) -> None:
    print(("  ok   " if cond else "  FAIL ") + msg)
    if not cond:
        FAILS.append(msg)


def tables(doc: str) -> int:
    return sum(1 for line in doc.splitlines() if line.startswith("| ---"))


def added_lines(before: str, after: str) -> list[str]:
    diff = difflib.unified_diff(before.splitlines(), after.splitlines(), n=0, lineterm="")
    return [l[1:] for l in diff if l.startswith("+") and not l.startswith("+++") and l[1:].strip()]


def removed_lines(before: str, after: str) -> list[str]:
    diff = difflib.unified_diff(before.splitlines(), after.splitlines(), n=0, lineterm="")
    return [l[1:] for l in diff if l.startswith("-") and not l.startswith("---")]


def row_issues(row, docs: list[str]) -> list[str]:
    """Everything validate.check_row and the spec require of one row.

    Checks are collected rather than printed, so a passing row costs one line.
    """
    doc = row["document"]
    fields = row["fields"]
    issues: list[str] = []
    docs.append(doc)

    def need(cond, msg) -> None:
        if not cond:
            issues.append(msg)

    need(not validate.check_row(row, None), "check_row: %s" % validate.check_row(row, None))

    words = len(doc.split())
    need(900 <= words <= 2200, "%d words outside 900-2200" % words)
    need(tables(doc) >= 2, "%d tables" % tables(doc))
    need("## Appendix" in doc, "no appendix section")
    need(not any(b in doc.lower() for b in ("tbd", "lorem ipsum", "[...]")),
         "placeholder text")

    nulls = []
    for name, c in fields.items():
        if commits(c["provenance"]):
            if c["value"] is not None:
                if name in ENUMS:
                    quote = _squash(c.get("source", ""))
                    need(len(quote) >= 12, "enum %s has no 12+ char source" % name)
                    need(quote in _squash(doc), "enum %s source is not in the document" % name)
                else:
                    need(validate._appears(doc, c["value"]), "%s not grounded" % name)
        else:
            nulls.append(name)
            need(len(str(c.get("source", "")).strip()) >= 15,
                 "null %s without a 15+ char justification" % name)
        need(abs(c["confidence"] - confidence_for(c["provenance"])) < 1e-9,
             "%s confidence is not f(provenance)" % name)

    need(isinstance(fields["patient_age"]["value"], int), "patient_age is not a JSON int")
    need(isinstance(fields["dose"]["value"], (int, float))
         or fields["dose"]["value"] is None, "dose is not a JSON number")

    for name, allowed in (("patient_sex", SEXES), ("seriousness", SERIOUSNESS),
                          ("seriousness_criteria", CRITERIA), ("reporter_type", REPORTERS)):
        need(fields[name]["value"] in allowed,
             "enum %s outside its set: %r" % (name, fields[name]["value"]))

    want_null = {"absent": "absent", "illegible": "illegible",
                 "conflict_unresolved": "conflict_unresolved"}
    if row["variant"] in want_null:
        need(want_null[row["variant"]] in [fields[n]["provenance"] for n in nulls],
             "no %s null" % want_null[row["variant"]])
    else:
        need(not nulls, "committed variant carries a null: %s" % nulls)

    if row["variant"] == "absent":
        need(fields["case_id"]["value"] is None, "case_id still committed")
        need("allocated at triage" in doc, "no triage-reference sentence")
    else:
        need(fields["case_id"]["value"] is not None, "case_id missing")

    # The reaction-vocabulary licence: plain term only, never a code.
    need(not EIGHT_DIGITS.search(doc), "eight-digit code in the document")
    term = fields["event_term"]["value"]
    need(not EIGHT_DIGITS.search(str(term)), "event_term looks coded")
    need("| Reported reaction term | %s |" % term in doc
         or "event_term | %s |" % term in doc,
         "event term not labelled in the document")

    # validate.check_leak: the document must not print the label it is asking for.
    for needle in ("non_serious", "seriousness_criteria"):
        need(needle not in _squash(doc), "document prints the label %r" % needle)
    return issues


def main() -> int:
    src = Sources()
    print("sources:", {"drugs": len(src.drugs), "reactions": len(src.reactions),
                       "medications": len(src.medications)})
    docs: list[str] = []

    print("\nevery variant, two seeds")
    for variant in icsr.VARIANTS:
        for seed in SEEDS:
            row = icsr.build(random.Random(seed), src, variant, 1000)
            issues = row_issues(row, docs)
            print("  %-20s seed=%-7d %4d words  %d tables  %s"
                  % (variant, seed, len(row["document"].split()),
                     tables(row["document"]), "ok" if not issues else issues))
            FAILS.extend("%s seed %d: %s" % (variant, seed, i) for i in issues)

    print("\nrow shape")
    row = icsr.build(random.Random(SEEDS[0]), src, "clean", 7)
    check(row["id"] == "v7-icsr-000007", "id follows the queue pattern")
    check(row["queue"] == "icsr", "queue is icsr")
    check(list(row["fields"]) == icsr.FIELDS, "fields match FIELDS order")
    check(row["query"].endswith(".") and "\n" not in row["query"], "query is one sentence")
    facts = icsr._facts(random.Random(SEEDS[0]), src, "plain")
    check(row["template"].startswith("icsr-%s-plain-" % facts["skel"]),
          "template id names the skeleton and the family")

    print("\nderived seriousness is computable from the dates in the document")
    for seed in SEEDS:
        facts = icsr._facts(random.Random(seed), src, "derive")
        los = (facts["discharge_d"] - facts["admission_d"]).days
        want = "serious" if los >= 1 else "non_serious"
        want_crit = "hospitalization" if los >= 1 else "no_criterion"
        r = icsr.build(random.Random(seed), src, "derived", 11)
        d = r["document"]
        check(r["fields"]["seriousness"]["value"] == want
              and r["fields"]["seriousness_criteria"]["value"] == want_crit
              and r["fields"]["seriousness"]["provenance"] == "derived:los_days"
              and facts["admission"] in d and facts["discharge"] in d,
              "seed %d: admission-to-discharge %d days -> %s / %s"
              % (seed, los, want, want_crit))
        check("SOP PV-14" in d
              and "The case is assessed as" not in d,
              "seed %d: the class is not printed as a verdict, only the rule" % seed)

    print("\ntwins share a template and differ by one thing")
    for seed in SEEDS:
        res = icsr.build(random.Random(seed), src, "conflict_resolved", 1)
        unr = icsr.build(random.Random(seed), src, "conflict_unresolved", 2)
        plus = added_lines(unr["document"], res["document"])
        minus = removed_lines(unr["document"], res["document"])
        check(res["template"] == unr["template"], "conflict seed %d: same template" % seed)
        check(len(plus) == len(minus) == 1
              and icsr.PRECEDENCE in plus[0] and icsr.PRECEDENCE not in minus[0],
              "conflict seed %d: one line differs, by the precedence sentence" % seed)
        check(res["fields"]["dose"]["value"] is not None
              and unr["fields"]["dose"]["value"] is None
              and unr["fields"]["dose"]["provenance"] == "conflict_unresolved",
              "conflict seed %d: resolved commits, unresolved abstains" % seed)

        dis = icsr.build(random.Random(seed), src, "disambiguated", 3)
        leg = icsr.build(random.Random(seed), src, "legible_control", 4)
        plus = added_lines(leg["document"], dis["document"])
        minus = removed_lines(leg["document"], dis["document"])
        one_char = (len(plus) == len(minus) == 1
                    and len(plus[0]) == len(minus[0])
                    and sum(a != b for a, b in zip(plus[0], minus[0])) == 1)
        gold = dis["fields"]["case_id"]
        check(dis["template"] == leg["template"], "glyph seed %d: same template" % seed)
        check(one_char, "glyph seed %d: the twin differs at one character" % seed)
        check(gold["provenance"].startswith("disambiguated:")
              and gold["value"] == leg["fields"]["case_id"]["value"]
              and validate._appears(dis["document"], gold["value"]),
              "glyph seed %d: gold is the reading the second place confirms" % seed)

        der = icsr.build(random.Random(seed), src, "derived", 5)
        ver = icsr.build(random.Random(seed), src, "verbatim_control", 6)
        check(der["template"] == ver["template"], "derive seed %d: same template" % seed)
        check(der["fields"]["seriousness"]["provenance"] == "derived:los_days"
              and ver["fields"]["seriousness"]["provenance"] == "verbatim",
              "derive seed %d: computed vs printed" % seed)
        check("The case is assessed as" in ver["document"]
              and "The case is assessed as" not in der["document"],
              "derive seed %d: the control prints the verdict, the derived row does not"
              % seed)

    print("\nlicensing")
    check(not any("meddra" in d.lower() for d in docs),
          "no document names or carries a coded dictionary")
    check(not any(EIGHT_DIGITS.search(d) for d in docs),
          "no document carries an eight-digit reaction code")
    check("reaction_terms" in open(os.path.join(os.path.dirname(HERE), "sources.py"),
                                   encoding="utf-8").read(),
          "the builder reads the plain reaction terms source")

    print()
    if FAILS:
        print("%d FAILURES" % len(FAILS))
        for f in FAILS:
            print("   " + f)
        return 1
    print("PASS: %d rows across %d variants, every check green"
          % (len(icsr.VARIANTS) * len(SEEDS), len(icsr.VARIANTS)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
