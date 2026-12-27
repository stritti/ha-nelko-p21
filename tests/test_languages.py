"""Both languages must stay complete."""

import json
from pathlib import Path
import re

ROOT = Path(__file__).parent.parent
TRANSLATIONS = ROOT / "custom_components" / "nelko_p21" / "translations"


def _texts(value, path=""):
    if isinstance(value, dict):
        return {
            k: v for key, item in value.items() for k, v in _texts(item, f"{path}/{key}").items()
        }
    return {path: sorted(re.findall(r"{\w+}", value))}


def test_translations_have_the_same_keys_and_placeholders():
    english, german = (
        _texts(json.loads((TRANSLATIONS / f"{language}.json").read_text("utf-8")))
        for language in ("en", "de")
    )
    assert english == german


def test_documentation_has_the_same_pages():
    docs = ROOT / "docs"
    assert {p.name for p in docs.glob("*.md")} == {p.name for p in (docs / "de").glob("*.md")}
