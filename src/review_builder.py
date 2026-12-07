"""Build a standard review.json from department criteria + grabbed person data."""

from __future__ import annotations

from typing import Any


def build_review(
    *,
    criteria: dict[str, Any],
    person: dict[str, Any],
    period: str,
    review_type: str = "Annual",
) -> dict[str, Any]:
    skills = criteria.get("skills", [])
    person_skills = person.get("skills", {}) or {}

    kpis: list[dict[str, Any]] = []
    went_well: list[str] = []
    opportunities: list[str] = []
    accomplishments: list[str] = []
    good_next: list[str] = []

    for skill in skills:
        sid = skill["id"]
        evidence = person_skills.get(sid, {}) or {}
        kpis.append(
            {
                "objective": skill.get("label", sid),
                "measure": skill.get("measure", ""),
                "target": skill.get("target", ""),
                "actual": evidence.get("actual", "[pending — no evidence grabbed]"),
                "status": evidence.get("status", "Partially Met"),
                "weight": skill.get("weight", ""),
                "evidence": evidence.get("evidence", ""),
            }
        )
        if evidence.get("went_well"):
            went_well.append(str(evidence["went_well"]))
        if evidence.get("opportunity"):
            opportunities.append(str(evidence["opportunity"]))
        for item in evidence.get("accomplishments", []) or []:
            accomplishments.append(str(item))
        if skill.get("what_good_looks_like"):
            good_next.append(str(skill["what_good_looks_like"]))

    dept_name = criteria.get("department_name", person.get("department_id", ""))
    return {
        "identity": {
            "name": person.get("name", ""),
            "employee_id": person.get("employee_id", ""),
            "email": person.get("email", ""),
            "role": person.get("role") or criteria.get("default_role", ""),
            "level": person.get("level", ""),
            "department": dept_name,
            "manager": person.get("manager", ""),
            "period": period,
            "review_type": review_type,
        },
        "kpis": kpis,
        "narrative": {
            "went_well": " ".join(went_well) if went_well else "[Add what went well]",
            "opportunity_challenge": (
                " ".join(opportunities) if opportunities else "[Add opportunity / challenge]"
            ),
            "what_good_looks_like_next": (
                " ".join(good_next) if good_next else "[Define next-bar expectations]"
            ),
            "key_accomplishments": accomplishments
            or ["[Add 3–5 concrete accomplishments]"],
            "impact": "[Summarize business / team / customer impact]",
            "collaboration": "[Cross-team collaboration and influence]",
            "ownership_craft_values": "[Ownership, craft, and how work was done]",
        },
        "rating": {
            "scale_note": (
                "1 Does Not Meet · 2 Partially Meets · 3 Meets Expectations · "
                "4 Exceeds Expectations · 5 Outstanding"
            ),
            "overall": "[Pending calibration]",
            "goal_delivery": "",
            "behavior": "",
            "peer_summary": "",
            "manager_recommendation": "",
            "calibration_notes": (
                f"Auto-grabbed via {person.get('source', 'grabber')}. "
                "Manager must confirm rating."
            ),
        },
        "forward_plan": {
            "next_goals": "[Set next-period goals from skill gaps]",
            "development_actions": "[Training / mentoring / stretch]",
            "support_needed": "[Manager / org support]",
            "employee_comments": "",
        },
        "signoff": [
            {
                "role": "Manager",
                "name": person.get("manager", ""),
                "date": "",
                "acknowledgment": "",
            },
            {
                "role": "Employee",
                "name": person.get("name", ""),
                "date": "",
                "acknowledgment": "",
            },
            {
                "role": "Skip-level / HR (optional)",
                "name": "",
                "date": "",
                "acknowledgment": "",
            },
        ],
        "_meta": {
            "criteria_department_id": criteria.get("department_id"),
            "grab_source": person.get("source"),
            "skill_ids": [s.get("id") for s in skills],
        },
    }
