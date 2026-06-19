import logging
import threading
import winsound
from pathlib import Path

logger = logging.getLogger(__name__)

_BASE = Path(__file__).resolve().parent.parent


class SoundPlayer:
    def __init__(self, sounds_config: dict):
        self._paths: dict[str, Path] = {}
        for key, rel in sounds_config.items():
            path = _BASE / rel
            if path.exists():
                self._paths[key] = path
            else:
                logger.warning("Sound file not found: %s", path)

    def play(self, key: str):
        path = self._paths.get(key)
        if path is None:
            return
        threading.Thread(target=self._play, args=(path,), daemon=True).start()

    @staticmethod
    def _play(path: Path):
        try:
            winsound.PlaySound(str(path), winsound.SND_FILENAME)
        except Exception as exc:
            logger.warning("Failed to play %s: %s", path, exc)
