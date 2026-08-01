from __future__ import annotations

import json
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BRAND = ROOT / "assets" / "brand"
REQUIRED_ASSETS = (
    "technikon-mark.svg",
    "technikon-wordmark.svg",
    "technikon-banner.svg",
    "palette.json",
    "README.md",
)
REQUIRED_COLORS = {
    "obsidian": "#0B0D0F",
    "graphite": "#15191D",
    "iron": "#252B31",
    "pharos_amber": "#F5A72C",
    "signal_orange": "#FF7A3C",
    "bone": "#E7E1D5",
    "fog": "#9CA3AA",
    "ash": "#626A72",
}


def main() -> int:
    missing = [name for name in REQUIRED_ASSETS if not (BRAND / name).is_file()]
    if missing:
        raise SystemExit(f"missing brand assets: {', '.join(missing)}")

    for name in ("technikon-mark.svg", "technikon-wordmark.svg", "technikon-banner.svg"):
        root = ET.parse(BRAND / name).getroot()
        if not root.tag.endswith("svg"):
            raise SystemExit(f"not an SVG document: {name}")

    palette = json.loads((BRAND / "palette.json").read_text(encoding="utf-8"))
    colors = palette.get("colors", {})
    for token, expected in REQUIRED_COLORS.items():
        actual = colors.get(token)
        if actual != expected:
            raise SystemExit(f"palette mismatch for {token}: expected {expected}, got {actual}")

    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    required_text = (
        "Technonomicon",
        "Executable knowledge for machines that cannot afford to forget.",
        "The model may change. The procedure remains.",
        "assets/brand/technikon-banner.svg",
    )
    for text in required_text:
        if text not in readme:
            raise SystemExit(f"README is missing canonical brand text: {text}")

    print("Technonomicon brand assets and canonical README identity are valid.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
