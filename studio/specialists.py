"""Check the active registry and publish a compact human-readable pyramid."""

import argparse
from pathlib import Path

from . import library, routing
from .plan import require

ROOT = Path(__file__).resolve().parent.parent


def coverage():
    lines = [
        "# Visual technique index",
        "",
        (
            "Use `python -m studio pyramid D01` for options and checks, "
            "or `python -m studio pyramid K04` for reverse lookup. "
            "These are alternatives for Astra to consider."
        ),
        "",
    ]
    for name, rows in library.lookup().items():
        lines.extend(
            [f"## {name}", "", "| ID | Technique | Render or source check |", "|---|---|---|"]
        )
        for key, label in rows.items():
            check = library.INDEX["techniques"][key]["check"]
            lines.append(f"| {key} | {label} | {check} |")
        lines.append("")
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser()
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--write", action="store_true")
    group.add_argument("--check", action="store_true")
    args = parser.parse_args()
    routing.profiles()
    print("Compatibility coverage", library.check())
    path = ROOT / "docs/technique-coverage.md"
    if args.write:
        path.write_text(coverage(), encoding="utf8")
    require(path.read_text(encoding="utf8") == coverage(), "Run studio.specialists --write")


if __name__ == "__main__":
    main()
