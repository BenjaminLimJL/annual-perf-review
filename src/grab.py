"""Person grabbers: look up NAME + ENGINEER ID and return evidence per skill.

Default grabber reads people/directory.json (demo). Swap GRABBER or implement
CompanyGrabber against HRIS / Jira / Git / etc. — keep the same return shape.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Protocol


class Grabber(Protocol):
    def grab(self, *, name: str, employee_id: str, department_id: str) -> dict[str, Any]:
        """Return person profile + per-skill evidence."""


def _norm(value: str) -> str:
    return " ".join(value.strip().lower().split())


class DirectoryGrabber:
    """Demo / offline grabber backed by a JSON people directory."""

    def __init__(self, directory_path: Path) -> None:
        self.directory_path = directory_path

    def _load(self) -> list[dict[str, Any]]:
        if not self.directory_path.exists():
            raise FileNotFoundError(
                f"People directory not found: {self.directory_path}\n"
                "Add people there, or plug a real grabber (see src/grab.py)."
            )
        with self.directory_path.open(encoding="utf-8") as fh:
            data = json.load(fh)
        return list(data.get("people", []))

    def grab(self, *, name: str, employee_id: str, department_id: str) -> dict[str, Any]:
        people = self._load()
        eid = employee_id.strip()
        want_name = _norm(name)

        by_id = next((p for p in people if str(p.get("employee_id", "")).strip() == eid), None)
        if by_id is None:
            raise KeyError(
                f"No person with employee_id={eid!r} in {self.directory_path}.\n"
                "Add them to people/directory.json or connect a real HRIS grabber."
            )

        got_name = _norm(str(by_id.get("name", "")))
        if want_name and got_name and want_name not in got_name and got_name not in want_name:
            raise ValueError(
                f"Name mismatch for {eid}: asked {name!r}, directory has {by_id.get('name')!r}."
            )

        dept = str(by_id.get("department_id", "")).lower()
        if dept and dept != department_id.lower():
            raise ValueError(
                f"Department mismatch for {eid}: criteria={department_id!r}, "
                f"directory={dept!r}."
            )

        return {
            "employee_id": by_id.get("employee_id", eid),
            "name": by_id.get("name", name),
            "email": by_id.get("email", ""),
            "role": by_id.get("role", ""),
            "level": by_id.get("level", ""),
            "manager": by_id.get("manager", ""),
            "department_id": by_id.get("department_id", department_id),
            "skills": by_id.get("skills", {}),
            "source": f"directory:{self.directory_path.name}",
        }


def get_default_grabber(root: Path) -> Grabber:
    return DirectoryGrabber(root / "people" / "directory.json")
