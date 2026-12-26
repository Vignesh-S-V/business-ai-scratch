"""Validate the dataset source/licensing manifest before ingestion."""

from __future__ import annotations

import argparse
from pathlib import Path
from typing import Any

import yaml

REQUIRED_FIELDS = {
    "id", "provider", "dataset_or_collection", "source_url", "terms_url",
    "data_type", "intended_use", "license", "attribution", "commercial_use",
    "redistribution", "training_use", "allowed_uses", "approval_status",
    "enabled_by_default",
}
ALLOWED_USES = {
    "metadata", "retrieval", "live_retrieval", "analytics",
    "internal_evaluation", "asr_experiments", "structured_training",
    "instruction_training", "llm_pretraining",
}
SAFE_ENABLED_STATUSES = {
    "approved_project_generated",
    "approved_for_verified_cc_by4_catalog_items",
    "approved_for_cc0_structured_data",
    "approved_for_rate_limited_live_retrieval",
}
TRAINING_STATUSES = {
    "approved_project_generated",
    "approved_for_cc0_structured_data",
}
TRAINING_USES = {"structured_training", "instruction_training", "llm_pretraining"}


def validate_manifest_data(data: Any) -> list[str]:
    """Return validation errors; an empty list means the manifest is valid."""
    errors: list[str] = []
    if not isinstance(data, dict):
        return ["manifest root must be a mapping"]

    policy = data.get("policy")
    if not isinstance(policy, dict):
        errors.append("policy must be a mapping")
        policy = {}

    required = policy.get("required_fields")
    if not isinstance(required, list):
        errors.append("policy.required_fields must be a list")
    elif set(required) != REQUIRED_FIELDS:
        missing = sorted(REQUIRED_FIELDS - set(required))
        extra = sorted(set(required) - REQUIRED_FIELDS)
        if missing:
            errors.append(f"policy.required_fields missing: {', '.join(missing)}")
        if extra:
            errors.append(f"policy.required_fields has unknown fields: {', '.join(extra)}")

    policy_allowed_uses = policy.get("allowed_uses")
    if not isinstance(policy_allowed_uses, list) or not policy_allowed_uses:
        errors.append("policy.allowed_uses must be a non-empty list")
    elif set(policy_allowed_uses) != ALLOWED_USES:
        errors.append("policy.allowed_uses does not match the validator allowlist")

    enabled_statuses = policy.get("enabled_statuses")
    if not isinstance(enabled_statuses, list) or not enabled_statuses:
        errors.append("policy.enabled_statuses must be a non-empty list")
        enabled_statuses_set: set[str] = set()
    else:
        enabled_statuses_set = set(enabled_statuses)
        if not enabled_statuses_set.issubset(SAFE_ENABLED_STATUSES):
            errors.append(
                "policy.enabled_statuses contains an unrecognised approval status"
            )

    sources = data.get("sources")
    if not isinstance(sources, list) or not sources:
        return errors + ["sources must be a non-empty list"]

    seen_ids: set[str] = set()
    for index, source in enumerate(sources):
        prefix = f"sources[{index}]"
        if not isinstance(source, dict):
            errors.append(f"{prefix} must be a mapping")
            continue

        source_id = source.get("id")
        if not isinstance(source_id, str) or not source_id.strip():
            errors.append(f"{prefix}.id must be a non-empty string")
        elif source_id in seen_ids:
            errors.append(f"duplicate source id: {source_id}")
        else:
            seen_ids.add(source_id)

        for field in REQUIRED_FIELDS - {"enabled_by_default", "allowed_uses"}:
            value = source.get(field)
            if not isinstance(value, str) or not value.strip():
                errors.append(f"{prefix}.{field} must be a non-empty string")

        allowed_uses = source.get("allowed_uses")
        if not isinstance(allowed_uses, list):
            errors.append(f"{prefix}.allowed_uses must be a list")
            allowed_uses_set: set[str] = set()
        else:
            allowed_uses_set = set(allowed_uses)
            unknown_uses = sorted(allowed_uses_set - ALLOWED_USES)
            if unknown_uses:
                errors.append(
                    f"{prefix}.allowed_uses contains unknown values: "
                    f"{', '.join(unknown_uses)}"
                )

        enabled = source.get("enabled_by_default")
        if not isinstance(enabled, bool):
            errors.append(f"{prefix}.enabled_by_default must be a boolean")
        elif enabled:
            status = source.get("approval_status")
            if status not in enabled_statuses_set or status not in SAFE_ENABLED_STATUSES:
                errors.append(
                    f"{prefix} is enabled but approval_status={status!r} "
                    "is not in the safe allowlist"
                )
            if not allowed_uses_set:
                errors.append(f"{prefix} is enabled but allowed_uses is empty")

        if allowed_uses_set & TRAINING_USES:
            status = source.get("approval_status")
            if status not in TRAINING_STATUSES:
                errors.append(
                    f"{prefix} requests training use but approval_status={status!r} "
                    "is not approved for training"
                )
            training_text = str(source.get("training_use", "")).lower()
            restricted_terms = ("not approved", "blocked", "pending", "not included")
            if any(term in training_text for term in restricted_terms):
                errors.append(
                    f"{prefix} requests training use despite training_use "
                    "describing a restriction"
                )

    return errors


def validate_manifest(path: Path) -> list[str]:
    try:
        data = yaml.safe_load(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return [f"manifest file not found: {path}"]
    except yaml.YAMLError as exc:
        return [f"invalid YAML: {exc}"]
    return validate_manifest_data(data)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", type=Path, default=Path("data/manifests/sources.yaml"))
    args = parser.parse_args()
    errors = validate_manifest(args.manifest)
    if errors:
        for error in errors:
            print(f"ERROR: {error}")
        return 1
    print(f"Manifest valid: {args.manifest}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
