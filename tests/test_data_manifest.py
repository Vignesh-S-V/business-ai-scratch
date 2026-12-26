from copy import deepcopy
from pathlib import Path

import yaml

from data.validate_manifest import validate_manifest_data

MANIFEST_PATH = Path(__file__).parents[1] / "data/manifests/sources.yaml"


def load_manifest() -> dict:
    return yaml.safe_load(MANIFEST_PATH.read_text(encoding="utf-8"))


def test_source_manifest_is_valid() -> None:
    assert validate_manifest_data(load_manifest()) == []


def test_duplicate_source_ids_are_rejected() -> None:
    manifest = load_manifest()
    manifest["sources"].append(deepcopy(manifest["sources"][0]))
    errors = validate_manifest_data(manifest)
    assert any("duplicate source id" in error for error in errors)


def test_unreviewed_source_cannot_be_enabled() -> None:
    manifest = load_manifest()
    blocked = next(source for source in manifest["sources"] if source["id"] == "samanantar-en-ta")
    blocked["enabled_by_default"] = True
    errors = validate_manifest_data(manifest)
    assert any("not in the safe allowlist" in error for error in errors)


def test_sec_source_cannot_be_used_for_model_training() -> None:
    manifest = load_manifest()
    sec = next(source for source in manifest["sources"] if source["id"] == "sec-edgar-companyfacts")
    sec["allowed_uses"].append("llm_pretraining")
    errors = validate_manifest_data(manifest)
    assert any("not approved for training" in error for error in errors)


def test_unapproved_source_cannot_request_training_use() -> None:
    manifest = load_manifest()
    blocked = next(source for source in manifest["sources"] if source["id"] == "samanantar-en-ta")
    blocked["allowed_uses"] = ["llm_pretraining"]
    errors = validate_manifest_data(manifest)
    assert any("not approved for training" in error for error in errors)
