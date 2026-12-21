"""Builds the ZIP the ChatGPT plugin portal takes. Standard library only.

    python scripts/build_openai_zip.py --demo-url https://...   # for submission
    python scripts/build_openai_zip.py --draft                  # to look at it; not submittable

The ZIP holds only what the portal reads: plugin.json, mcp.json, skills/ and
assets/. The review block (openai/review.json) is merged into the ZIP's
plugin.json, with the demo recording's address from --demo-url, and the ZIP's
top-level description is ChatGPT's own (openai/listing.json: Claude's without
plan names), so the repository's own plugin.json stays the same file every
other client reads.

Reviewer credentials never go in the ZIP (the portal rejects them): they are
typed into the portal.
"""

from __future__ import annotations

import argparse
import json
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PACKED_DIRS = ("skills", "assets")
# One fixed timestamp, so the same sources always give the same ZIP.
STAMP = (2026, 1, 1, 0, 0, 0)


def plugin_json(demo_url: str | None) -> dict:
    plugin = json.loads((ROOT / "plugin.json").read_text(encoding="utf-8"))
    extra = json.loads((ROOT / "openai" / "review.json").read_text(encoding="utf-8"))
    listing = json.loads((ROOT / "openai" / "listing.json").read_text(encoding="utf-8"))
    plugin["description"] = listing["description"]
    openai = plugin["extensions"]["com.openai"]
    openai["review"] = extra["review"]
    openai["publication"] = extra["publication"]
    if demo_url:
        openai["review"]["demo_recording_url"] = demo_url
    return plugin


def add(archive: zipfile.ZipFile, name: str, data: bytes) -> None:
    info = zipfile.ZipInfo(name, date_time=STAMP)
    info.compress_type = zipfile.ZIP_DEFLATED
    info.external_attr = 0o644 << 16
    archive.writestr(info, data)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--demo-url", help="https address of the demo recording the review needs")
    parser.add_argument("--draft", action="store_true", help="build without a demo recording (not submittable)")
    parser.add_argument("--out", help="where to write the ZIP (default: dist/ulsa-<version>.zip)")
    args = parser.parse_args()

    if not args.demo_url and not args.draft:
        print("Give --demo-url https://... (the review needs a demo recording), or --draft.", file=sys.stderr)
        return 2
    if args.demo_url and not args.demo_url.startswith("https://"):
        print("--demo-url must be an https address.", file=sys.stderr)
        return 2

    plugin = plugin_json(args.demo_url)
    out = Path(args.out) if args.out else ROOT / "dist" / f"{plugin['name']}-{plugin['version']}.zip"
    out.parent.mkdir(parents=True, exist_ok=True)

    names = []
    with zipfile.ZipFile(out, "w") as archive:
        add(archive, "plugin.json", (json.dumps(plugin, indent=2, ensure_ascii=False) + "\n").encode("utf-8"))
        add(archive, "mcp.json", (ROOT / "mcp.json").read_bytes())
        names += ["plugin.json", "mcp.json"]
        for folder in PACKED_DIRS:
            for path in sorted((ROOT / folder).rglob("*")):
                if path.is_file() and not path.name.startswith("."):
                    name = path.relative_to(ROOT).as_posix()
                    add(archive, name, path.read_bytes())
                    names.append(name)

    print(f"{out.relative_to(ROOT) if out.is_relative_to(ROOT) else out}: {out.stat().st_size} bytes, {len(names)} files")
    for name in names:
        print("  " + name)
    if args.draft and not args.demo_url:
        print("Draft: no demo_recording_url. Build again with --demo-url before submitting.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
