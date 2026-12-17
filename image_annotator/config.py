"""Load and validate project configuration."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any


def load_config(path: str | Path) -> dict[str, Any]:
    """Load label configuration from JSON and perform basic checks."""
    config_path = Path(path)
    try:
        data = json.loads(config_path.read_text(encoding="utf-8"))
    except FileNotFoundError as exc:
        raise FileNotFoundError(f"Configuration file not found: {config_path}") from exc
    except json.JSONDecodeError as exc:
        raise ValueError(f"Invalid JSON in {config_path}: {exc}") from exc

    image_labels = data.get("image_labels")
    object_labels = data.get("object_labels")
    if not isinstance(image_labels, list) or not image_labels:
        raise ValueError("Configuration must define a non-empty image_labels list.")
    if not isinstance(object_labels, list) or not object_labels:
        raise ValueError("Configuration must define a non-empty object_labels list.")
    if len(set(image_labels)) != len(image_labels):
        raise ValueError("image_labels contains duplicate values.")
    if len(set(object_labels)) != len(object_labels):
        raise ValueError("object_labels contains duplicate values.")
    if data.get("unknown_label") not in object_labels:
        raise ValueError("unknown_label must be included in object_labels.")
    return data
