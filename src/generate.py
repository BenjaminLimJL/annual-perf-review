#!/usr/bin/env python3
"""CLI: NAME + ID + DEPT → grab → AI review draft → standard PPTX.

  python3 -m src.generate --name "David Chen" --id E-20001 --dept rnd

AI is pluggable (openai-compatible API, any CLI cmd, or offline mock).
Grabber is already separate; AI only does the review writing.
"""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.ai_review import run_ai_review  # noqa: E402
from src.grab import get_default_grabber  # noqa: E402
from src.render_pptx import render_review_pptx  # noqa: E402
from src.review_builder import build_review  # noqa: E402

DEFAULT_MANIFEST = {
    "json": "review.json",
    "script": "run.sh",
    "script_src": "scripts/fetch_evidence.py",
}


def load_dotenv(path: Path = ROOT / ".env") -> None:
    """Load KEY=VALUE pairs from .env into os.environ (no extra dependency)."""
    if not path.exists():
        return
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, _, value = line.partition("=")
        key = key.strip()
        value = value.strip().strip("'").strip('"')
        if key and key not in os.environ:
            os.environ[key] = value


def safe_token(value: str) -> str:
    return "".join(ch if ch.isalnum() or ch in "-_" else "_" for ch in value.strip()) or "review"


def load_criteria(criteria_dir: Path, dept: str) -> dict[str, Any]:
    path = criteria_dir / f"{dept.lower()}.json"
    if not path.exists():
        available = sorted(p.stem for p in criteria_dir.glob("*.json"))
        raise FileNotFoundError(
            f"No criteria for department {dept!r} at {path}.\n"
            f"Available: {', '.join(available) or '(none)'}\n"
            f"Add criteria/{dept.lower()}.json (see criteria/rnd.json)."
        )
    with path.open(encoding="utf-8") as fh:
        return json.load(fh)


def generate_for_person(
    *,
    name: str,
    employee_id: str,
    dept: str,
    period: str,
    output_dir: Path,
    criteria_dir: Path,
    dry_run: bool = False,
    use_ai: bool = True,
    ai_provider: str | None = None,
) -> Path:
    criteria = load_criteria(criteria_dir, dept)
    grabber = get_default_grabber(ROOT)
    provider = ai_provider or os.environ.get("PERF_REVIEW_AI_PROVIDER") or "mock"

    print(f"Name:       {name}")
    print(f"ID:         {employee_id}")
    print(f"Department: {dept} ({criteria.get('department_name')})")
    print(f"Period:     {period}")
    print(f"Criteria:   {criteria_dir / (dept.lower() + '.json')}")
    print(f"Skills:     {', '.join(s['id'] for s in criteria.get('skills', []))}")
    print(f"AI review:  {'ON (' + provider + ')' if use_ai else 'OFF'}")

    if dry_run:
        print("[dry-run] skip grab + AI + render")
        return output_dir / "dry-run.pptx"

    person = grabber.grab(name=name, employee_id=employee_id, department_id=dept)
    print(f"Grabbed:    {person.get('name')} from {person.get('source')}")

    review = build_review(criteria=criteria, person=person, period=period)

    if use_ai:
        print("AI:         drafting review from criteria + evidence …")
        review = run_ai_review(
            criteria=criteria,
            person=person,
            review=review,
            provider_name=provider,
        )
        print(f"AI:         draft ready via provider={review.get('_meta', {}).get('ai_provider')}")

    output_dir.mkdir(parents=True, exist_ok=True)
    json_name = f"{safe_token(person.get('name', name))}_{safe_token(employee_id)}_{safe_token(period)}.json"
    pptx_name = f"{safe_token(person.get('name', name))}_{safe_token(period)}.pptx"
    json_path = output_dir / json_name
    pptx_path = output_dir / pptx_name

    json_path.write_text(json.dumps(review, indent=2) + "\n", encoding="utf-8")
    render_review_pptx(review, pptx_path)
    print(f"Wrote JSON: {json_path}")
    print(f"Wrote PPTX: {pptx_path}")
    return pptx_path


def load_manifest(package_dir: Path) -> dict[str, Any]:
    manifest_path = package_dir / "manifest.json"
    data = json.loads(manifest_path.read_text(encoding="utf-8")) if manifest_path.exists() else {}
    merged = dict(DEFAULT_MANIFEST)
    merged.update({k: v for k, v in data.items() if v is not None})
    return merged


def resolve_path(package_dir: Path, value: str | None) -> Path | None:
    if not value:
        return None
    path = Path(value)
    return path if path.is_absolute() else package_dir / path


def run_refresh_script(script_path: Path, package_dir: Path, dry_run: bool = False) -> None:
    if dry_run:
        print(f"[dry-run] would execute: {script_path}")
        return
    env = os.environ.copy()
    env["PERF_REVIEW_PACKAGE"] = str(package_dir)
    cmd = (
        [sys.executable, str(script_path)]
        if script_path.suffix == ".py"
        else ["bash", str(script_path)]
    )
    print(f"Running script: {' '.join(cmd)}")
    subprocess.run(cmd, cwd=str(package_dir), env=env, check=True)


def generate_from_package(
    package_dir: Path,
    output_dir: Path,
    *,
    skip_script: bool = False,
    dry_run: bool = False,
) -> Path:
    package_dir = package_dir.resolve()
    output_dir = output_dir.resolve()
    manifest = load_manifest(package_dir)
    json_path = resolve_path(package_dir, manifest.get("json"))
    script_path = resolve_path(package_dir, manifest.get("script"))

    print(f"Package mode: {package_dir}")
    if not skip_script and script_path and script_path.exists():
        run_refresh_script(script_path, package_dir, dry_run=dry_run)
    if dry_run:
        return output_dir / "dry-run.pptx"
    assert json_path is not None
    review = json.loads(json_path.read_text(encoding="utf-8"))
    identity = review.get("identity", {})
    out_name = (
        f"{safe_token(identity.get('name') or package_dir.name)}_"
        f"{safe_token(identity.get('period') or 'review')}.pptx"
    )
    out_path = output_dir / out_name
    render_review_pptx(review, out_path)
    print(f"Wrote PPTX: {out_path}")
    return out_path


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description=(
            "NAME + ENGINEER ID + DEPT from CLI → grab evidence → AI drafts review → PPTX."
        )
    )
    parser.add_argument("--name", help="Engineer full name (from CLI)")
    parser.add_argument("--id", dest="employee_id", help="Company engineer / employee ID (from CLI)")
    parser.add_argument(
        "--dept",
        help="Department criteria id (from CLI), e.g. rnd, finance, hr",
    )
    parser.add_argument("--period", default="FY2026", help="Review period (default: FY2026)")
    parser.add_argument(
        "--criteria-dir",
        type=Path,
        default=ROOT / "criteria",
        help="Folder of department criteria JSON files",
    )
    parser.add_argument(
        "-o",
        "--output-dir",
        type=Path,
        default=ROOT / "output",
        help="Output folder for JSON + PPTX (default: ./output)",
    )
    parser.add_argument(
        "--ai-provider",
        default=None,
        help="AI backend: mock | openai | cmd (default: env PERF_REVIEW_AI_PROVIDER or mock)",
    )
    parser.add_argument(
        "--no-ai",
        action="store_true",
        help="Skip AI review draft (grab + template fill only)",
    )
    parser.add_argument(
        "--package",
        type=Path,
        help="Advanced: legacy input package folder instead of --name/--id/--dept",
    )
    parser.add_argument(
        "--skip-script",
        action="store_true",
        help="Package mode only: do not run package script",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Resolve inputs only; do not grab/AI/write files",
    )
    parser.add_argument(
        "--list-depts",
        action="store_true",
        help="List available department criteria and exit",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    load_dotenv()
    args = build_parser().parse_args(argv)
    try:
        if args.list_depts:
            for path in sorted(args.criteria_dir.glob("*.json")):
                data = json.loads(path.read_text(encoding="utf-8"))
                skills = ", ".join(s.get("label", s.get("id", "?")) for s in data.get("skills", []))
                print(f"{path.stem:12}  {data.get('department_name', '')}  | skills: {skills}")
            return 0

        if args.package:
            generate_from_package(
                args.package,
                args.output_dir,
                skip_script=args.skip_script,
                dry_run=args.dry_run,
            )
            return 0

        missing = [
            flag
            for flag, val in [("--name", args.name), ("--id", args.employee_id), ("--dept", args.dept)]
            if not val
        ]
        if missing:
            raise SystemExit(
                "CLI requires --name, --id, and --dept.\n"
                f"Missing: {', '.join(missing)}\n"
                "Example:\n"
                '  python3 -m src.generate --name "David Chen" --id E-20001 --dept rnd\n'
                "With OpenAI-compatible API:\n"
                "  export PERF_REVIEW_AI_PROVIDER=openai\n"
                "  export PERF_REVIEW_AI_API_KEY=...\n"
                '  python3 -m src.generate --name "David Chen" --id E-20001 --dept rnd'
            )

        generate_for_person(
            name=args.name,
            employee_id=args.employee_id,
            dept=args.dept,
            period=args.period,
            output_dir=args.output_dir.resolve(),
            criteria_dir=args.criteria_dir.resolve(),
            dry_run=args.dry_run,
            use_ai=not args.no_ai,
            ai_provider=args.ai_provider,
        )
    except (
        FileNotFoundError,
        KeyError,
        ValueError,
        RuntimeError,
        subprocess.CalledProcessError,
        json.JSONDecodeError,
    ) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
