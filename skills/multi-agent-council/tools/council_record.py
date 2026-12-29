#!/usr/bin/env python3
"""Validate a council record JSON file and render a Markdown decision report.

Standard library only. This tool records and checks a debate that already
happened (or is being planned); it does not wake, message, or coordinate
external agents. Whether a council seat is real is decided by the wake,
persistence, and internet gates in the skill, not by this file.

Usage:
    python3 council_record.py validate path/to/record.json
    python3 council_record.py report path/to/record.json [-o report.md]

Exit codes: 0 = valid / report written, 1 = validation errors,
2 = file or JSON could not be read.

The record format is documented in ../schema/README.md and mirrored as a
JSON Schema in ../schema/council-record.schema.json. This validator is the
executable reference: it checks structure, enums, id uniqueness, and that
every cross-reference (claim author, evidence id, objection target,
decision basis) resolves, including the honesty rule that an absent or
dropped participant cannot author claims, objections, or positions.
"""

import argparse
import json
import re
import sys
from datetime import datetime
from pathlib import Path

SCHEMA_VERSION = "1.0"
ID_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_-]*$")

TEMPLATES = {"research", "architecture", "product-criticism", "security",
             "final-decision", "other"}
RECORD_STATUSES = {"completed", "degraded", "inconclusive", "abandoned"}
PARTICIPANT_STATUSES = {"present", "absent", "manual", "dropped"}
EVIDENCE_KINDS = {"document", "measurement", "test", "observation",
                  "external", "internal"}
STANCES = {"for", "against", "neutral", "proposal"}
SEVERITIES = {"low", "medium", "high", "blocking"}
OBJECTION_STATUSES = {"open", "answered", "accepted", "rejected"}
DECISION_STATUSES = {"decided", "deferred", "no-decision"}

TOP_KEYS = {"schema_version", "id", "title", "date", "template", "question",
            "context", "constraints", "status", "participants", "evidence",
            "claims", "objections", "unresolved_disagreements", "decision"}
PARTICIPANT_KEYS = {"id", "name", "role", "status", "notes"}
EVIDENCE_KEYS = {"id", "title", "kind", "source", "summary", "verified"}
CLAIM_KEYS = {"id", "author", "text", "stance", "confidence", "evidence_ids"}
OBJECTION_KEYS = {"id", "author", "target_claim_id", "text", "severity",
                  "status", "response"}
DISAGREEMENT_KEYS = {"id", "topic", "positions", "why_unresolved",
                     "revisit_trigger"}
POSITION_KEYS = {"participant_id", "position"}
DECISION_KEYS = {"status", "summary", "rationale", "decided_by",
                 "based_on_claim_ids", "actions", "review_trigger"}
ACTION_KEYS = {"owner", "action", "due"}


def _is_number(value):
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def _check_keys(obj, allowed, required, path, errors):
    if not isinstance(obj, dict):
        errors.append(f"{path}: must be an object")
        return False
    for key in sorted(set(obj) - allowed):
        errors.append(f"{path}: unknown field '{key}'")
    for key in sorted(required - set(obj)):
        errors.append(f"{path}: missing required field '{key}'")
    return True


def _check_string(obj, key, path, errors, required=True):
    if key not in obj:
        return
    value = obj[key]
    if not isinstance(value, str) or (required and not value.strip()):
        errors.append(f"{path}.{key}: must be a non-empty string")


def _check_enum(obj, key, allowed, path, errors):
    if key in obj and obj[key] not in allowed:
        errors.append(
            f"{path}.{key}: '{obj[key]}' is not one of {sorted(allowed)}")


def _check_id_list(items, path, errors):
    """Return the set of ids, flagging malformed or duplicate ids."""
    ids = set()
    if not isinstance(items, list):
        errors.append(f"{path}: must be a list")
        return ids
    for index, item in enumerate(items):
        item_path = f"{path}[{index}]"
        if not isinstance(item, dict):
            errors.append(f"{item_path}: must be an object")
            continue
        item_id = item.get("id")
        if not isinstance(item_id, str) or not ID_RE.match(item_id):
            errors.append(f"{item_path}.id: must match {ID_RE.pattern}")
        elif item_id in ids:
            errors.append(f"{item_path}.id: duplicate id '{item_id}'")
        else:
            ids.add(item_id)
    return ids


def validate_record(record):
    """Return a list of validation error strings; empty means valid."""
    errors = []
    if not isinstance(record, dict):
        return ["record: must be a JSON object"]

    _check_keys(record, TOP_KEYS,
                {"schema_version", "id", "title", "date", "template",
                 "question", "constraints", "status", "participants",
                 "evidence", "claims", "objections",
                 "unresolved_disagreements", "decision"},
                "record", errors)

    if record.get("schema_version") != SCHEMA_VERSION:
        errors.append(
            f"record.schema_version: must be '{SCHEMA_VERSION}', "
            f"got {record.get('schema_version')!r}")
    if isinstance(record.get("id"), str) and not ID_RE.match(record["id"]):
        errors.append(f"record.id: must match {ID_RE.pattern}")
    for key in ("id", "title", "question"):
        _check_string(record, key, "record", errors)
    _check_string(record, "context", "record", errors, required=False)
    _check_enum(record, "template", TEMPLATES, "record", errors)
    _check_enum(record, "status", RECORD_STATUSES, "record", errors)

    date_value = record.get("date")
    if not isinstance(date_value, str):
        errors.append("record.date: must be a string in YYYY-MM-DD form")
    else:
        try:
            datetime.strptime(date_value, "%Y-%m-%d")
        except ValueError:
            errors.append(
                f"record.date: '{date_value}' is not a valid YYYY-MM-DD date")

    constraints = record.get("constraints")
    if not isinstance(constraints, list) or not all(
            isinstance(c, str) and c.strip() for c in constraints or []):
        errors.append("record.constraints: must be a list of non-empty strings")

    # Participants -------------------------------------------------------
    participants = record.get("participants")
    participant_ids = _check_id_list(participants, "record.participants", errors)
    participant_status = {}
    if isinstance(participants, list):
        if len(participants) < 2:
            errors.append("record.participants: a council lists at least 2 seats")
        for index, person in enumerate(participants):
            path = f"record.participants[{index}]"
            if not _check_keys(person, PARTICIPANT_KEYS,
                               {"id", "name", "role", "status"}, path, errors):
                continue
            for key in ("name", "role"):
                _check_string(person, key, path, errors)
            _check_string(person, "notes", path, errors, required=False)
            _check_enum(person, "status", PARTICIPANT_STATUSES, path, errors)
            if isinstance(person.get("id"), str):
                participant_status[person["id"]] = person.get("status")
        if participant_status and not any(
                s in ("present", "manual") for s in participant_status.values()):
            errors.append(
                "record.participants: at least one seat must be present or manual")

    def check_author(author, path):
        if author not in participant_ids:
            errors.append(f"{path}: '{author}' is not a listed participant")
        elif participant_status.get(author) in ("absent", "dropped"):
            errors.append(
                f"{path}: participant '{author}' is "
                f"{participant_status[author]} and cannot author entries")

    # Evidence -----------------------------------------------------------
    evidence = record.get("evidence")
    evidence_ids = _check_id_list(evidence, "record.evidence", errors)
    if isinstance(evidence, list):
        for index, item in enumerate(evidence):
            path = f"record.evidence[{index}]"
            if not _check_keys(item, EVIDENCE_KEYS,
                               {"id", "title", "kind", "summary", "verified"},
                               path, errors):
                continue
            for key in ("title", "summary"):
                _check_string(item, key, path, errors)
            _check_string(item, "source", path, errors, required=False)
            _check_enum(item, "kind", EVIDENCE_KINDS, path, errors)
            if "verified" in item and not isinstance(item["verified"], bool):
                errors.append(f"{path}.verified: must be true or false")

    # Claims -------------------------------------------------------------
    claims = record.get("claims")
    claim_ids = _check_id_list(claims, "record.claims", errors)
    if isinstance(claims, list):
        for index, claim in enumerate(claims):
            path = f"record.claims[{index}]"
            if not _check_keys(claim, CLAIM_KEYS,
                               {"id", "author", "text", "stance", "confidence",
                                "evidence_ids"}, path, errors):
                continue
            _check_string(claim, "text", path, errors)
            _check_enum(claim, "stance", STANCES, path, errors)
            if "author" in claim:
                check_author(claim["author"], f"{path}.author")
            confidence = claim.get("confidence")
            if not _is_number(confidence) or not 0 <= confidence <= 1:
                errors.append(f"{path}.confidence: must be a number from 0 to 1")
            refs = claim.get("evidence_ids")
            if not isinstance(refs, list):
                errors.append(f"{path}.evidence_ids: must be a list")
            else:
                for ref in refs:
                    if ref not in evidence_ids:
                        errors.append(
                            f"{path}.evidence_ids: unknown evidence id '{ref}'")

    # Objections ---------------------------------------------------------
    objections = record.get("objections")
    _check_id_list(objections, "record.objections", errors)
    if isinstance(objections, list):
        for index, objection in enumerate(objections):
            path = f"record.objections[{index}]"
            if not _check_keys(objection, OBJECTION_KEYS,
                               {"id", "author", "target_claim_id", "text",
                                "severity", "status"}, path, errors):
                continue
            _check_string(objection, "text", path, errors)
            _check_string(objection, "response", path, errors, required=False)
            _check_enum(objection, "severity", SEVERITIES, path, errors)
            _check_enum(objection, "status", OBJECTION_STATUSES, path, errors)
            if "author" in objection:
                check_author(objection["author"], f"{path}.author")
            if objection.get("target_claim_id") not in claim_ids:
                errors.append(
                    f"{path}.target_claim_id: "
                    f"'{objection.get('target_claim_id')}' is not a listed claim")

    # Unresolved disagreements -------------------------------------------
    disagreements = record.get("unresolved_disagreements")
    _check_id_list(disagreements, "record.unresolved_disagreements", errors)
    if isinstance(disagreements, list):
        for index, item in enumerate(disagreements):
            path = f"record.unresolved_disagreements[{index}]"
            if not _check_keys(item, DISAGREEMENT_KEYS,
                               {"id", "topic", "positions", "why_unresolved"},
                               path, errors):
                continue
            for key in ("topic", "why_unresolved"):
                _check_string(item, key, path, errors)
            _check_string(item, "revisit_trigger", path, errors, required=False)
            positions = item.get("positions")
            if not isinstance(positions, list) or len(positions) < 2:
                errors.append(
                    f"{path}.positions: a disagreement needs at least 2 positions")
                continue
            for p_index, position in enumerate(positions):
                p_path = f"{path}.positions[{p_index}]"
                if not _check_keys(position, POSITION_KEYS,
                                   {"participant_id", "position"}, p_path, errors):
                    continue
                _check_string(position, "position", p_path, errors)
                if "participant_id" in position:
                    check_author(position["participant_id"],
                                 f"{p_path}.participant_id")

    # Decision -------------------------------------------------------------
    decision = record.get("decision")
    if _check_keys(decision, DECISION_KEYS,
                   {"status", "summary", "rationale", "based_on_claim_ids",
                    "actions"}, "record.decision", errors):
        _check_enum(decision, "status", DECISION_STATUSES,
                    "record.decision", errors)
        for key in ("summary", "rationale"):
            _check_string(decision, key, "record.decision", errors)
        for key in ("decided_by", "review_trigger"):
            _check_string(decision, key, "record.decision", errors,
                          required=False)
        refs = decision.get("based_on_claim_ids")
        if not isinstance(refs, list):
            errors.append("record.decision.based_on_claim_ids: must be a list")
        else:
            if decision.get("status") == "decided" and not refs:
                errors.append(
                    "record.decision.based_on_claim_ids: a decided record "
                    "names at least one claim it rests on")
            for ref in refs:
                if ref not in claim_ids:
                    errors.append(
                        "record.decision.based_on_claim_ids: "
                        f"unknown claim id '{ref}'")
        actions = decision.get("actions")
        if not isinstance(actions, list):
            errors.append("record.decision.actions: must be a list")
        else:
            for index, action in enumerate(actions):
                path = f"record.decision.actions[{index}]"
                if not _check_keys(action, ACTION_KEYS, {"action"}, path, errors):
                    continue
                _check_string(action, "action", path, errors)
                for key in ("owner", "due"):
                    _check_string(action, key, path, errors, required=False)

    return errors


def _name_map(record):
    return {p["id"]: p["name"] for p in record.get("participants", [])}


def render_report(record):
    """Render a validated record as a readable Markdown decision report."""
    names = _name_map(record)
    lines = []
    lines.append(f"# Council decision report - {record['title']}")
    lines.append("")
    lines.append(f"- Record: `{record['id']}` (schema {record['schema_version']})")
    lines.append(f"- Date: {record['date']}")
    lines.append(f"- Template: {record['template']}")
    lines.append(f"- Status: {record['status']}")
    lines.append("")
    lines.append("## Question")
    lines.append("")
    lines.append(record["question"])
    if record.get("context"):
        lines.append("")
        lines.append(record["context"])
    lines.append("")
    lines.append("## Constraints")
    lines.append("")
    if record["constraints"]:
        lines.extend(f"- {c}" for c in record["constraints"])
    else:
        lines.append("- None recorded.")
    lines.append("")
    lines.append("## Participants")
    lines.append("")
    lines.append("| Seat | Role | Status | Notes |")
    lines.append("|---|---|---|---|")
    for person in record["participants"]:
        notes = person.get("notes", "")
        lines.append(f"| {person['name']} | {person['role']} | "
                     f"{person['status']} | {notes} |")
    absent = [p["name"] for p in record["participants"]
              if p["status"] in ("absent", "dropped")]
    if absent:
        lines.append("")
        lines.append(f"Absent or dropped seats: {', '.join(absent)}. "
                     "They authored no claims or objections in this record.")
    lines.append("")
    lines.append("## Evidence")
    lines.append("")
    if record["evidence"]:
        lines.append("| Id | Evidence | Kind | Verified | Summary |")
        lines.append("|---|---|---|---|---|")
        for item in record["evidence"]:
            source = f" ({item['source']})" if item.get("source") else ""
            lines.append(f"| {item['id']} | {item['title']}{source} | "
                         f"{item['kind']} | {'yes' if item['verified'] else 'no'} | "
                         f"{item['summary']} |")
    else:
        lines.append("No evidence recorded. Treat every claim below as unverified.")
    lines.append("")
    lines.append("## Claims")
    lines.append("")
    if record["claims"]:
        for claim in record["claims"]:
            author = names.get(claim["author"], claim["author"])
            evidence = ", ".join(claim["evidence_ids"]) or "none"
            lines.append(f"- **{claim['id']}** ({author}, {claim['stance']}, "
                         f"confidence {claim['confidence']:.2f}, "
                         f"evidence: {evidence}): {claim['text']}")
    else:
        lines.append("No claims recorded.")
    lines.append("")
    lines.append("## Objections")
    lines.append("")
    if record["objections"]:
        for objection in record["objections"]:
            author = names.get(objection["author"], objection["author"])
            lines.append(f"- **{objection['id']}** ({author} on "
                         f"{objection['target_claim_id']}, "
                         f"{objection['severity']}, {objection['status']}): "
                         f"{objection['text']}")
            if objection.get("response"):
                lines.append(f"  - Response: {objection['response']}")
    else:
        lines.append("No objections recorded.")
    lines.append("")
    lines.append("## Unresolved disagreements")
    lines.append("")
    if record["unresolved_disagreements"]:
        for item in record["unresolved_disagreements"]:
            lines.append(f"### {item['topic']}")
            lines.append("")
            for position in item["positions"]:
                who = names.get(position["participant_id"],
                                position["participant_id"])
                lines.append(f"- {who}: {position['position']}")
            lines.append(f"- Why unresolved: {item['why_unresolved']}")
            if item.get("revisit_trigger"):
                lines.append(f"- Revisit when: {item['revisit_trigger']}")
            lines.append("")
    else:
        lines.append("None. Every disagreement raised was resolved or withdrawn.")
        lines.append("")
    decision = record["decision"]
    lines.append("## Decision")
    lines.append("")
    lines.append(f"- Status: {decision['status']}")
    if decision.get("decided_by"):
        lines.append(f"- Decided by: {decision['decided_by']}")
    lines.append(f"- Summary: {decision['summary']}")
    lines.append(f"- Rationale: {decision['rationale']}")
    if decision["based_on_claim_ids"]:
        lines.append("- Rests on claims: "
                     + ", ".join(decision["based_on_claim_ids"]))
    if decision.get("review_trigger"):
        lines.append(f"- Review when: {decision['review_trigger']}")
    lines.append("")
    lines.append("### Actions")
    lines.append("")
    if decision["actions"]:
        for action in decision["actions"]:
            owner = f"{action['owner']}: " if action.get("owner") else ""
            due = f" (due {action['due']})" if action.get("due") else ""
            lines.append(f"- {owner}{action['action']}{due}")
    else:
        lines.append("- None recorded.")
    lines.append("")
    lines.append("---")
    lines.append("")
    lines.append("Generated by `tools/council_record.py` from the council "
                 "record JSON. The tool validates and renders records; it "
                 "does not wake or coordinate external agents.")
    lines.append("")
    return "\n".join(lines)


def load_record(path):
    with open(path, "r", encoding="utf-8") as handle:
        return json.load(handle)


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Validate a council record and render its decision report.")
    sub = parser.add_subparsers(dest="command", required=True)
    validate_parser = sub.add_parser("validate", help="validate a record JSON")
    validate_parser.add_argument("record")
    report_parser = sub.add_parser("report", help="render a Markdown report")
    report_parser.add_argument("record")
    report_parser.add_argument("-o", "--out", help="write report to this file")
    args = parser.parse_args(argv)

    try:
        record = load_record(args.record)
    except (OSError, json.JSONDecodeError) as exc:
        print(f"error: cannot read record: {exc}", file=sys.stderr)
        return 2

    errors = validate_record(record)
    if errors:
        print(f"INVALID - {len(errors)} problem(s) in {args.record}:",
              file=sys.stderr)
        for error in errors:
            print(f"  - {error}", file=sys.stderr)
        return 1

    if args.command == "validate":
        print(f"OK - {args.record} is a valid council record "
              f"({len(record['participants'])} participants, "
              f"{len(record['claims'])} claims, "
              f"{len(record['objections'])} objections, "
              f"{len(record['unresolved_disagreements'])} unresolved, "
              f"decision: {record['decision']['status']}).")
        return 0

    report = render_report(record)
    if args.out:
        Path(args.out).write_text(report, encoding="utf-8")
        print(f"Wrote {args.out} ({len(report)} chars).")
    else:
        print(report)
    return 0


if __name__ == "__main__":
    sys.exit(main())
