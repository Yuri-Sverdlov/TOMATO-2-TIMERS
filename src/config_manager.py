import json
import logging
from pathlib import Path

logger = logging.getLogger(__name__)

_CONFIG_PATH = Path(__file__).resolve().parent.parent / "config" / "config.json"

DEFAULTS: dict = {
    "t1": {"activity_minutes": 25, "break_minutes": 5},
    "t2": {"activity_minutes": 10, "break_minutes": 5},
    "link_active": False,
    "sounds": {
        "t1_activity": "signal/t1_activity.wav",
        "t1_break":    "signal/t1_break.wav",
        "t2_activity": "signal/t2_activity.wav",
        "t2_break":    "signal/t2_break.wav",
    },
}


def _deep_merge(base: dict, override: dict) -> dict:
    result = base.copy()
    for k, v in override.items():
        if k in result and isinstance(result[k], dict) and isinstance(v, dict):
            result[k] = _deep_merge(result[k], v)
        else:
            result[k] = v
    return result


def load_config() -> dict:
    try:
        with _CONFIG_PATH.open(encoding="utf-8") as fh:
            data = json.load(fh)
        return _deep_merge(DEFAULTS, data)
    except Exception as exc:
        logger.warning("Could not read config (%s); using defaults.", exc)
        return _deep_merge(DEFAULTS, {})


def save_config(cfg: dict):
    _CONFIG_PATH.parent.mkdir(parents=True, exist_ok=True)
    with _CONFIG_PATH.open("w", encoding="utf-8") as fh:
        json.dump(cfg, fh, indent=2, ensure_ascii=False)
