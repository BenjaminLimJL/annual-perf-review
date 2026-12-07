#!/usr/bin/env python3
"""Generate a standard performance-review PPTX from a department input package.

An input package is a folder containing a manifest that points at:
  - json       : review data (required)
  - script     : optional command/script to refresh the JSON before render
  - script_src : optional path to the connector/source departments customize

This keeps the core generic: any org plugs in its own fetch script + JSON.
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

from src.render_pptx import render_review_pptx  # noqa: E402


DEFAULT_MANIFEST = {
    "json": "review.json",
    "script": "run.sh",
    "script_src": "scripts/fetch_evidence.py",
}


def load_manifest(package_dir: Path) -> dict[str, Any]:
    manifest_path = package_dir / "manifest.json"
    if manifest_path.exists():
        with manifest_path.open(encoding="utf-8") as fh:
            data = json.load(fh)
    else:
        data = {}
    merged = dict(DEFAULT_MANIFEST)
    merged.update({k: v for k, v in data.items() if v is not None})
    return merged


def resolve_path(package_dir: Path, value: str | None) -> Path | None:
    if not value:
        return None
    path = Path(value)
    if not path.is_absolute():
        path = package_dir / path
    return path


def run_refresh_script(script_path: Path, package_dir: Path, dry_run: bool = False) -> None:
    if not script_path.exists():
        raise FileNotFoundError(f"script not found: {script_path}")

    if dry_run:
        print(f"[dry-run] would execute: {script_path}")
        return

    env = os.environ.copy()
    env["PERF_REVIEW_PACKAGE"] = str(package_dir)

    if script_path.suffix == ".py":
        cmd = [sys.executable, str(script_path)]
    else:
        cmd = ["bash", str(script_path)]

    print(f"Running script: {' '.join(cmd)}")
    subprocess.run(cmd, cwd=str(package_dir), env=env, check=True)


def load_review(json_path: Path) -> dict[str, Any]:
    if not json_path.exists():
        raise FileNotFoundError(
            f"json not found: {json_path}\n"
            "Provide review.json or run the package script first."
        )
    with json_path.open(encoding="utf-8") as fh:
        return json.load(fh)


def default_output_name(review: dict[str, Any], package_dir: Path) -> str:
    identity = review.get("identity", {})
    name = identity.get("name") or package_dir.name
    period = identity.get("period") or "review"
    safe_name = "".join(ch if ch.isalnum() or ch in "-_" else "_" for ch in name)
    safe_period = "".join(ch if ch.isalnum() or ch in "-_" else "_" for ch in period)
    return f"{safe_name}_{safe_period}.pptx"


def generate(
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
    script_src = resolve_path(package_dir, manifest.get("script_src"))

    print(f"Package:    {package_dir}")
    print(f"json:       {json_path}")
    print(f"script:     {script_path}")
    print(f"script_src: {script_src}")

    if not skip_script and script_path and script_path.exists():
        run_refresh_script(script_path, package_dir, dry_run=dry_run)
    elif not skip_script and script_path:
        print(f"Note: script declared but missing ({script_path}); using existing json.")

    if dry_run:
        print("[dry-run] skip render")
        return output_dir / "dry-run.pptx"

    assert json_path is not None
    review = load_review(json_path)
    out_name = default_output_name(review, package_dir)
    out_path = output_dir / out_name
    render_review_pptx(review, out_path)
    print(f"Wrote: {out_path}")
    return out_path


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Generate a standard performance-review PPTX from an input package."
    )
    parser.add_argument(
        "package",
        type=Path,
        help="Path to department input package (folder with manifest.json / review.json)",
    )
    parser.add_argument(
        "-o",
        "--output-dir",
        type=Path,
        default=ROOT / "output",
        help="Directory for generated PPTX (default: ./output)",
    )
    parser.add_argument(
        "--skip-script",
        action="store_true",
        help="Do not run the package script; use existing json only",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Print resolved paths / script command without writing PPTX",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        generate(
            args.package,
            args.output_dir,
            skip_script=args.skip_script,
            dry_run=args.dry_run,
        )
    except (FileNotFoundError, subprocess.CalledProcessError, json.JSONDecodeError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
