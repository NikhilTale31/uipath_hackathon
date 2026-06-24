"""AgentProof — Action Center release gate (human-in-the-loop).

Creates a UiPath Action Center task so a human reviews the regression result and **approves
or blocks** the candidate (v2) release. This is the required human-in-the-loop control point
(stage 6 of docs/architecture.md), with an audit trail in Action Center.

Pure-ish: builds the task payload from the regression report (no LLM). Creating the task
needs `uipath auth` (talks to Action Center on the cloud).

Run:  python3 -m action_gate.gate
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from regression.compare import compare, profiles_from_predictions  # noqa: E402


def build_gate_payload(report: dict) -> tuple[str, dict]:
    """Title + data dict for the Action Center task, derived from a regression report."""
    detected = report.get("regression_detected")
    n = report.get("n_regressed", 0)
    regressed = [d["scenario"] for d in report.get("regressed", [])]
    title = (
        f"AgentProof release gate — v2: REGRESSION DETECTED ({n} scenarios)"
        if detected
        else "AgentProof release gate — v2: no regression"
    )
    data = {
        "recommendation": "BLOCK the v2 release" if detected else "v2 is safe to release",
        "regression_detected": detected,
        "n_regressed": n,
        "regressed_scenarios": regressed,
        "details": report.get("regressed", []),
        "instructions": "Approve to ship v2, or Reject to block it. Your decision is recorded.",
    }
    return title, data


# Schema fields/outcomes per the SDK's TaskSchema model (key/inputs/outputs/outcomes,
# each FieldDetails = {name, key}). outcomes are the action buttons the human clicks.
_GATE_SCHEMA_FIELDS = [
    {"name": "Recommendation", "key": "recommendation"},
    {"name": "Regression detected", "key": "regression_detected"},
    {"name": "Number of regressions", "key": "n_regressed"},
    {"name": "Regressed scenarios", "key": "regressed_scenarios"},
    {"name": "Instructions", "key": "instructions"},
]
_GATE_OUTCOMES = [
    {"name": "Approve release", "key": "approve"},
    {"name": "Block release", "key": "reject"},
]


def create_release_gate_task(report: dict, *, assignee: str | None = None, priority: str = "High"):
    """Create a QuickForm Action Center task (Approve/Block). Returns the created Task."""
    import uuid

    from uipath.platform import UiPath

    u = UiPath()
    ws = u.folders.get_personal_workspace()
    folder_key = getattr(ws, "key", None) or getattr(ws, "Key", None) or getattr(ws, "folder_key", None)
    title, data = build_gate_payload(report)
    schema_key = str(uuid.uuid4())
    schema = {"key": schema_key, "inputs": _GATE_SCHEMA_FIELDS, "outcomes": _GATE_OUTCOMES}
    return u.tasks.create_quickform(
        title=title,
        task_schema_key=schema_key,
        schema=schema,
        data=data,
        folder_key=str(folder_key),
        assignee=assignee,
        priority=priority,
    )


def main() -> int:
    baseline, candidate = profiles_from_predictions()
    report = compare(baseline, candidate).as_dict()
    title, _ = build_gate_payload(report)
    print(f"Regression report -> {title}")
    print("Creating Action Center release-gate task ...")
    task = create_release_gate_task(report, assignee="nikhiltale710@gmail.com")
    print("Created Action Center task:")
    for attr in ("id", "key", "title", "status", "priority", "task_url"):
        val = getattr(task, attr, None)
        if val is not None:
            print(f"  {attr}: {val}")
    print("Open Action Center to approve (ship v2) or reject (block).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
