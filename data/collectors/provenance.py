"""Shared provenance helpers for reproducible, licence-aware data collection."""

from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterable

import yaml

DEFAULT_MANIFEST = Path("data/manifests/sources.yaml")


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def assert_source_allowed(
    source_id: str,
    intended_use: str,
    manifest_path: Path = DEFAULT_MANIFEST,
) -> dict[str, Any]:
    """Fail closed unless the source and this exact use are enabled in the manifest."""
    if not manifest_path.exists():
        raise FileNotFoundError(f"Source manifest not found: {manifest_path}")

    manifest = yaml.safe_load(manifest_path.read_text(encoding="utf-8"))
    if not isinstance(manifest, dict):
        raise ValueError("Source manifest root must be a mapping")

    sources = manifest.get("sources", [])
    source = next(
        (
            item for item in sources
            if isinstance(item, dict) and item.get("id") == source_id
        ),
        None,
    )
    if source is None:
        raise ValueError(f"Unknown data source: {source_id}")
    if source.get("enabled_by_default") is not True:
        raise PermissionError(f"Data source is disabled: {source_id}")

    allowed_uses = source.get("allowed_uses", [])
    if intended_use not in allowed_uses:
        raise PermissionError(
            f"Source {source_id!r} does not allow intended use {intended_use!r}"
        )

    return source


def write_jsonl(path: Path, records: Iterable[dict[str, Any]]) -> int:
    """Write JSONL atomically and return the number of rows."""
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary_path = path.with_suffix(path.suffix + ".tmp")
    row_count = 0
    with temporary_path.open("w", encoding="utf-8", newline="\n") as handle:
        for record in records:
            handle.write(json.dumps(record, ensure_ascii=False, sort_keys=True) + "\n")
            row_count += 1
    temporary_path.replace(path)
    return row_count


def write_provenance(
    data_path: Path,
    *,
    source_id: str,
    source_url: str,
    dataset_name: str,
    license_name: str,
    license_url: str,
    attribution: str,
    intended_use: str,
    row_count: int,
    collector: str,
    extra: dict[str, Any] | None = None,
) -> Path:
    """Create a JSON sidecar containing immutable source and output-file evidence."""
    if not data_path.is_file():
        raise FileNotFoundError(data_path)

    payload: dict[str, Any] = {
        "source_id": source_id,
        "dataset_name": dataset_name,
        "source_url": source_url,
        "license": license_name,
        "license_url": license_url,
        "attribution": attribution,
        "intended_use": intended_use,
        "collector": collector,
        "retrieved_at": utc_now(),
        "row_count": row_count,
        "file": data_path.name,
        "file_size_bytes": data_path.stat().st_size,
        "sha256": sha256_file(data_path),
    }
    if extra:
        payload["extra"] = extra

    sidecar = data_path.with_suffix(data_path.suffix + ".manifest.json")
    sidecar.write_text(
        json.dumps(payload, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    return sidecar
