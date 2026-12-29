from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml

from crm_erp_pipeline.core.paths import get_project_root


def load_pipeline_config() -> dict[str, Any]:
    """Load pipeline YAML configuration from configs/pipeline_config.yaml."""
    cfg_path = Path(get_project_root()) / "configs" / "pipeline_config.yaml"
    with cfg_path.open("r", encoding="utf-8") as f:
        return yaml.safe_load(f) or {}
