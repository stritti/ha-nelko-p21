"""Texts and limits that are kept in several files must match."""

import json
from pathlib import Path
import re

import pytest

from custom_components.nelko_p21.const import LABEL_LENGTH_RANGE, LABEL_WIDTH_RANGE
from custom_components.nelko_p21.protocol import Status
from homeassistant.util.yaml import load_yaml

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


def test_manifest_requirements_are_the_tested_versions():
    manifest = json.loads((TRANSLATIONS.parent / "manifest.json").read_text("utf-8"))
    tested = (ROOT / "requirements_test.txt").read_text("utf-8").splitlines()
    assert set(manifest["requirements"]) <= set(tested)


def test_every_status_has_texts():
    texts = json.loads((TRANSLATIONS / "en.json").read_text("utf-8"))
    for status in Status:
        assert status.name.lower() in texts["entity"]["sensor"]["status"]["state"]
        assert f"status_{status.name.lower()}" in texts["exceptions"]


@pytest.mark.parametrize("action", ["print_text", "print_image"])
@pytest.mark.parametrize(
    ("field", "limits"),
    [("label_width", LABEL_WIDTH_RANGE), ("label_length", LABEL_LENGTH_RANGE)],
)
def test_label_limits_in_the_action_dialog(action, field, limits):
    services = load_yaml(str(TRANSLATIONS.parent / "services.yaml"))
    number = services[action]["fields"][field]["selector"]["number"]
    assert (number["min"], number["max"]) == limits
