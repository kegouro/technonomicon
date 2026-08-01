from __future__ import annotations

import json
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BRAND = ROOT / "assets" / "brand"


def test_svg_assets_are_parseable_and_accessible() -> None:
    for name in ("technikon-mark.svg", "technikon-wordmark.svg", "technikon-banner.svg"):
        root = ET.parse(BRAND / name).getroot()
        assert root.tag.endswith("svg")
        assert root.find("{http://www.w3.org/2000/svg}title") is not None
        assert root.find("{http://www.w3.org/2000/svg}desc") is not None


def test_palette_contains_canonical_pharos_tokens() -> None:
    palette = json.loads((BRAND / "palette.json").read_text())
    assert palette["brand"] == "Pharos Technikon"
    assert palette["colors"]["pharos_amber"] == "#F5A72C"
    assert palette["colors"]["signal_orange"] == "#FF7A3C"
    assert "cyan" in palette["rules"]["forbidden_primary_hues"]
