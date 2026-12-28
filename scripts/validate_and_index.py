#!/usr/bin/env python3
"""Strict validator and index.json generator for Pathspec terminal themes."""

import argparse
import json
import pathlib
import re
import sys

THEMES_DIR = pathlib.Path("themes")
INDEX_FILE = THEMES_DIR / "index.json"

MAX_FILE_BYTES = 8 * 1024
HEX_RE = re.compile(r"^#[0-9A-Fa-f]{6}$")
ID_RE = re.compile(r"^[a-z0-9_-]{1,64}$")

BUILT_IN_IDS = {
    "default",
    "dracula",
    "nord",
    "solarized-dark",
    "monokai",
    "retro-amber",
    "paper-light",
}

REQUIRED_HEX_FIELDS = (
    "background",
    "foreground",
    "cursor",
    "selection",
    "surface",
    "accent",
)

ALLOWED_KEYS = {
    "schemaVersion",
    "id",
    "name",
    "author",
    "appearance",
    *REQUIRED_HEX_FIELDS,
    "ansi",
}


def relative_luminance(hex_color: str) -> float:
    r = int(hex_color[1:3], 16) / 255.0
    g = int(hex_color[3:5], 16) / 255.0
    b = int(hex_color[5:7], 16) / 255.0

    def lin(c: float) -> float:
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4

    return 0.2126 * lin(r) + 0.7152 * lin(g) + 0.0722 * lin(b)


def contrast_ratio(bg: str, fg: str) -> float:
    l1 = relative_luminance(bg)
    l2 = relative_luminance(fg)
    lighter, darker = max(l1, l2), min(l1, l2)
    return (lighter + 0.05) / (darker + 0.05)


def validate_theme_file(path: pathlib.Path, seen_ids: set[str]) -> dict:
    errors: list[str] = []
    raw_bytes = path.read_bytes()
    if len(raw_bytes) > MAX_FILE_BYTES:
        errors.append(f"exceeds {MAX_FILE_BYTES} bytes ({len(raw_bytes)} bytes)")

    try:
        data = json.loads(raw_bytes.decode("utf-8"))
    except Exception as exc:
        raise ValueError(f"{path}: invalid UTF-8 JSON ({exc})") from exc

    if not isinstance(data, dict):
        raise ValueError(f"{path}: top-level JSON value must be an object")

    unknown = set(data.keys()) - ALLOWED_KEYS
    if unknown:
        errors.append(f"unexpected keys not allowed: {sorted(unknown)}")

    if data.get("schemaVersion") != 1:
        errors.append("schemaVersion must be integer 1")

    theme_id = data.get("id")
    if not isinstance(theme_id, str) or not ID_RE.match(theme_id):
        errors.append("id must match ^[a-z0-9_-]{1,64}$")
    else:
        if path.stem != theme_id:
            errors.append(f"filename '{path.name}' must match id '{theme_id}.json'")
        if theme_id in BUILT_IN_IDS:
            errors.append(f"id '{theme_id}' is reserved by a built-in theme")
        if theme_id in seen_ids:
            errors.append(f"duplicate theme id '{theme_id}'")
        seen_ids.add(theme_id)

    name = data.get("name")
    if not isinstance(name, str) or not (1 <= len(name.strip()) <= 64):
        errors.append("name must be a non-empty string (1-64 chars)")

    author = data.get("author")
    if not isinstance(author, str) or not (1 <= len(author.strip()) <= 64):
        errors.append("author must be a non-empty string (1-64 chars)")

    appearance = data.get("appearance")
    if appearance not in ("dark", "light"):
        errors.append("appearance must be 'dark' or 'light'")

    normalized = {
        "schemaVersion": 1,
        "id": theme_id,
        "name": name.strip() if isinstance(name, str) else "",
        "author": author.strip() if isinstance(author, str) else "",
        "appearance": appearance,
    }

    for field in REQUIRED_HEX_FIELDS:
        val = data.get(field)
        if not isinstance(val, str) or not HEX_RE.match(val):
            errors.append(f"'{field}' must be a #RRGGBB hex color")
        else:
            normalized[field] = val.upper()

    if "ansi" in data and data["ansi"] is not None:
        ansi = data["ansi"]
        if not isinstance(ansi, list) or len(ansi) != 16:
            errors.append("'ansi' must be an array of exactly 16 #RRGGBB hex colors")
        else:
            clean_ansi = []
            for idx, item in enumerate(ansi):
                if not isinstance(item, str) or not HEX_RE.match(item):
                    errors.append(f"ansi[{idx}] must be a #RRGGBB hex color")
                else:
                    clean_ansi.append(item.upper())
            normalized["ansi"] = clean_ansi

    if "background" in normalized and "foreground" in normalized:
        ratio = contrast_ratio(normalized["background"], normalized["foreground"])
        if ratio < 4.5:
            errors.append(
                f"background/foreground contrast ratio is {ratio:.2f}:1 (minimum 4.5:1)"
            )

    if errors:
        raise ValueError(f"{path}:\n  - " + "\n  - ".join(errors))

    return normalized


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--validate-only", action="store_true")
    parser.add_argument("--build-index", action="store_true")
    args = parser.parse_args()

    if not THEMES_DIR.exists():
        print("themes/ directory does not exist.", file=sys.stderr)
        return 1

    theme_files = sorted(
        p for p in THEMES_DIR.glob("*.json") if p.name != INDEX_FILE.name
    )
    seen_ids: set[str] = set()
    validated: list[dict] = []
    failures: list[str] = []

    for path in theme_files:
        try:
            validated.append(validate_theme_file(path, seen_ids))
        except ValueError as err:
            failures.append(str(err))

    if failures:
        print("Theme validation failed:\n" + "\n".join(failures), file=sys.stderr)
        return 1

    validated.sort(key=lambda t: t["name"].lower())
    print(f"Validated {len(validated)} theme(s) successfully.")

    if args.build_index:
        payload = {"schemaVersion": 1, "themes": validated}
        INDEX_FILE.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
        print(f"Wrote {INDEX_FILE} with {len(validated)} theme(s).")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
