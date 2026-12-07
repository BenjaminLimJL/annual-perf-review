#!/usr/bin/env python3
"""Example script_src: department-owned connector.

Replace the body of collect_evidence() with calls to Jira, GitHub, Sheets,
HRIS, CSV dumps, or anything else. Output must remain a review.json that
matches schema/review.schema.json.

This sample fabricates a realistic FY2026 engineer review so the repo can
demonstrate end-to-end generation without live credentials.
"""

from __future__ import annotations

import json
import os
from datetime import date
from pathlib import Path


def collect_evidence() -> dict:
    """Plug your systems here. Return a full review document."""
    today = date.today().isoformat()
    return {
        "identity": {
            "name": "Alex Rivera",
            "employee_id": "E-10482",
            "email": "alex.rivera@example.com",
            "role": "Software Engineer",
            "level": "IC3",
            "department": "Platform Engineering",
            "manager": "Jordan Lee",
            "period": "FY2026",
            "review_type": "Annual",
        },
        "kpis": [
            {
                "objective": "Improve CI pipeline reliability",
                "measure": "Flaky-test failure rate",
                "target": "< 2%",
                "actual": "1.4%",
                "status": "Met",
                "weight": "30%",
                "evidence": "https://example.com/ci/dashboard/fy2026",
            },
            {
                "objective": "Ship service mesh migration",
                "measure": "Services migrated / planned",
                "target": "12 / 12",
                "actual": "12 / 12",
                "status": "Met",
                "weight": "30%",
                "evidence": "https://example.com/epics/mesh-migration",
            },
            {
                "objective": "Reduce P1 incident MTTR",
                "measure": "Median MTTR (minutes)",
                "target": "<= 45",
                "actual": "52",
                "status": "Partially Met",
                "weight": "20%",
                "evidence": "https://example.com/sre/mttr-fy2026",
            },
            {
                "objective": "Mentor junior engineers",
                "measure": "Mentees with mid-year skills checklist complete",
                "target": "2",
                "actual": "2",
                "status": "Met",
                "weight": "20%",
                "evidence": "https://example.com/docs/mentoring-notes",
            },
        ],
        "narrative": {
            "went_well": (
                "Led the service-mesh migration end-to-end with clear rollout gates. "
                "CI flake rate dropped below target and stayed stable for two quarters."
            ),
            "opportunity_challenge": (
                "P1 MTTR missed the stretch target. On-call handoffs and runbook depth "
                "still vary by service owner."
            ),
            "what_good_looks_like_next": (
                "Own a cross-team incident-readiness program: shared runbooks, game days, "
                "and MTTR <= 40 minutes for two consecutive quarters."
            ),
            "key_accomplishments": [
                "Completed mesh migration for all 12 planned services with zero Sev-1 during cutover",
                "Cut CI flake rate from ~5% to 1.4%",
                "Mentored two IC1/IC2 engineers through first production ownership cycle",
            ],
            "impact": (
                "Faster deploys and fewer blocked releases for product teams depending on "
                "the platform CI path."
            ),
            "collaboration": (
                "Partnered with SRE and Security on mesh policy defaults; ran weekly "
                "migration office hours attended by 4 product teams."
            ),
            "ownership_craft_values": (
                "Reliable delivery, clear written RFCs, and consistent follow-through on "
                "post-incident actions."
            ),
        },
        "rating": {
            "scale_note": (
                "1 Does Not Meet · 2 Partially Meets · 3 Meets Expectations · "
                "4 Exceeds Expectations · 5 Outstanding"
            ),
            "overall": "4 — Exceeds Expectations (draft; pending calibration)",
            "goal_delivery": "4",
            "behavior": "4",
            "peer_summary": (
                "Peers cite strong technical leadership on migration and helpful mentoring. "
                "Ask for deeper incident coaching next year."
            ),
            "manager_recommendation": "Retain — stretch scope toward incident-readiness lead",
            "calibration_notes": (
                "Compare vs other IC3 platform engineers before locking overall rating."
            ),
        },
        "forward_plan": {
            "next_goals": (
                "1) MTTR <= 40m for 2 quarters\n"
                "2) Publish org-wide incident runbook standard\n"
                "3) Lead one game-day per quarter"
            ),
            "development_actions": (
                "Incident commander workshop; shadow 2 Sev-1 bridges; draft runbook RFC."
            ),
            "support_needed": "Manager air-cover for 20% time on cross-team reliability program.",
            "employee_comments": "",
        },
        "signoff": [
            {
                "role": "Manager",
                "name": "Jordan Lee",
                "date": "",
                "acknowledgment": "",
            },
            {
                "role": "Employee",
                "name": "Alex Rivera",
                "date": "",
                "acknowledgment": "",
            },
            {
                "role": "Skip-level / HR (optional)",
                "name": "",
                "date": today,
                "acknowledgment": "",
            },
        ],
        "_meta": {
            "generated_by": "scripts/fetch_evidence.py",
            "note": "Demo data only — replace collect_evidence() for real systems.",
        },
    }


def main() -> None:
    package = Path(os.environ.get("PERF_REVIEW_PACKAGE", Path(__file__).resolve().parents[1]))
    out = package / "review.json"
    data = collect_evidence()
    out.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {out}")


if __name__ == "__main__":
    main()
