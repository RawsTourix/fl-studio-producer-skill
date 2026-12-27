"""Validate a private run report and derive readiness labels, not evidence truth."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

GATES = ("A0", "A1", "A2", "B1", "B2", "B3", "B4", "C1", "C2", "C3", "C4", "C5", "D1", "D2", "D3")
STATUSES = {"pass", "fail", "blocked", "skipped", "not_run"}
DAW_REQUIRED = {"B1", "B2", "B3", "B4", "C1", "C2", "D3"}


def nonempty_str(value) -> bool:
    return isinstance(value, str) and bool(value.strip())


def evidence_ok(value) -> bool:
    return isinstance(value, list) and bool(value) and all(nonempty_str(item) for item in value)


def validate(report: dict) -> tuple[list[str], dict]:
    errors = []
    if not isinstance(report, dict):
        return ["Report must be a JSON object."], {}
    if report.get("schema_version") != 1:
        errors.append("schema_version must be 1.")
    for field in ("run_id", "repository_revision", "workstation"):
        if not isinstance(report.get(field), str):
            errors.append(f"{field} must be a string.")
    model = report.get("model")
    if not isinstance(model, dict):
        errors.append("model must be an object.")
        model = {}
    if not isinstance(model.get("astra_selected"), bool):
        errors.append("model.astra_selected must be boolean.")
    for field in ("name", "codex_version"):
        if not isinstance(model.get(field), str):
            errors.append(f"model.{field} must be a string.")
    raw = report.get("gates")
    if not isinstance(raw, dict):
        errors.append("gates must be an object.")
        raw = {}
    if set(raw) != set(GATES):
        errors.append("gates must contain exactly: " + ", ".join(GATES))
    statuses = {}
    for gate in GATES:
        entry = raw.get(gate, {})
        if not isinstance(entry, dict):
            errors.append(f"{gate}: expected an object.")
            continue
        status = entry.get("status")
        if not isinstance(status, str) or status not in STATUSES:
            errors.append(f"{gate}: invalid status.")
            continue
        statuses[gate] = status
        if not isinstance(entry.get("reason"), str) or not isinstance(entry.get("evidence"), list):
            errors.append(f"{gate}: reason must be string and evidence must be a list.")
            continue
        if status in {"pass", "fail"} and not evidence_ok(entry["evidence"]):
            errors.append(f"{gate}: pass/fail requires specific nonempty evidence strings.")
        if status in {"fail", "blocked", "skipped"} and not nonempty_str(entry["reason"]):
            errors.append(f"{gate}: fail/blocked/skipped requires a reason.")

    def passed(gate: str) -> bool:
        return statuses.get(gate) == "pass"

    for gate in ("B2", "B3", "B4", "C1", "C2", "C3"):
        if passed(gate) and not passed("B1"):
            errors.append(f"{gate}: cannot pass before B1 is verified.")
    if passed("C5") and not passed("C1"):
        errors.append("C5: requires a verified single FL render first.")
    if passed("A0") and not all(nonempty_str(model.get(k)) for k in ("name", "codex_version")):
        errors.append("A0: record actual model and Codex version.")
    if any(passed(gate) for gate in GATES):
        for field in ("run_id", "repository_revision", "workstation"):
            if not nonempty_str(report.get(field)):
                errors.append(f"{field}: required once a gate passes.")

    audio = report.get("audio")
    if not isinstance(audio, dict):
        errors.append("audio must be an object.")
        audio = {}
    probe = audio.get("protocol_probe")
    if not isinstance(probe, str) or probe not in STATUSES:
        errors.append("audio.protocol_probe has invalid status.")
    if audio.get("attachment_transport") not in ("unknown", "native_user_attachment", "unavailable"):
        errors.append("audio.attachment_transport is invalid.")
    if audio.get("mcp_return_transport") not in ("unknown", "native_mcp_audio", "metrics_only", "unavailable"):
        errors.append("audio.mcp_return_transport is invalid.")
    trials = audio.get("mcp_trials")
    if not isinstance(trials, list):
        errors.append("audio.mcp_trials must be a list.")
        trials = []
    correct = set()
    seen = set()
    for i, trial in enumerate(trials, 1):
        if not isinstance(trial, dict):
            errors.append(f"audio trial {i}: expected object.")
            continue
        ident = trial.get("id")
        answer, expected = trial.get("answer"), trial.get("expected")
        if not nonempty_str(ident) or ident in seen:
            errors.append(f"audio trial {i}: missing or repeated id.")
            continue
        seen.add(ident)
        if not (
            isinstance(answer, list) and all(x in ("low", "high") for x in answer)
            and isinstance(expected, list) and 3 <= len(expected) <= 6
            and all(x in ("low", "high") for x in expected)
            and isinstance(trial.get("truth_revealed_after_answer"), bool)
        ):
            errors.append(f"audio trial {i}: invalid answer/expected sequence or blinding flag.")
            continue
        if trial.get("truth_revealed_after_answer") and answer == expected:
            correct.add(ident)

    if passed("A1") and (not passed("A0") or audio.get("attachment_transport") != "native_user_attachment"):
        errors.append("A1: requires A0 and confirmed native user attachment.")
    if passed("A2") and (
        not passed("A0") or probe != "pass"
        or audio.get("mcp_return_transport") != "native_mcp_audio"
        or len(correct) < 3 or len(correct) != len(trials)
    ):
        errors.append("A2: requires A0, protocol pass, native MCP audio, and at least 3 successful blinded trials without failed trials.")
    if audio.get("mcp_return_transport") == "native_mcp_audio" and not passed("A2"):
        errors.append("Native MCP audio may be declared verified only with A2 pass.")
    if audio.get("attachment_transport") == "native_user_attachment" and not passed("A1"):
        errors.append("Native attachment may be declared verified only with A1 pass.")

    for field in ("components", "changes", "resources", "private_artifacts", "remaining_actions", "notes"):
        if not isinstance(report.get(field), list):
            errors.append(f"{field} must be a list.")

    daw_ready = all(passed(gate) for gate in DAW_REQUIRED)
    native_ready = all(passed(gate) for gate in ("A0", "A1", "A2"))
    readiness = {
        "daw_ready": daw_ready,
        "codex_daw_ready": daw_ready and passed("A0"),
        "serum1_ready": daw_ready and passed("C3"),
        "native_audio_feedback_ready": native_ready,
        "astra_native_audio_feedback_ready": native_ready and model.get("astra_selected") is True,
        "manual_attachment_fallback": passed("A1") and not passed("A2"),
        "production_evaluated": passed("D1") and passed("D2"),
        "complete_bootstrap_ready": daw_ready and passed("C3") and native_ready and model.get("astra_selected") is True,
        "not_passed": [g for g in GATES if not passed(g)]
    }
    return errors, readiness


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("report", type=Path)
    args = parser.parse_args()
    try:
        report = json.loads(args.report.read_text(encoding="utf-8-sig"))
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        print(f"Report unreadable: {exc}", file=sys.stderr)
        return 2
    errors, readiness = validate(report)
    if errors:
        for err in errors:
            print(err, file=sys.stderr)
        return 1
    print(json.dumps(readiness, indent=2))
    print("Report structure consistent; evidence itself must be independently reviewed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
