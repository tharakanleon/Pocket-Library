"""JSON-based persistence for the Pocket Library."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Iterable, List

from .models import LibraryItem


class StorageError(RuntimeError):
    """Raised when storage cannot be read or written."""


class StorageManager:
    """Handles serialising the catalog to disk."""

    def __init__(self, filepath: str | Path) -> None:
        self.filepath = Path(filepath)
        self.filepath.parent.mkdir(parents=True, exist_ok=True)

    def load_items(self) -> List[LibraryItem]:
        """Load library items from disk."""
        if not self.filepath.exists():
            return []
        try:
            with self.filepath.open("r", encoding="utf-8") as handle:
                raw_items = json.load(handle)
        except json.JSONDecodeError as exc:
            raise StorageError("Storage file is corrupted.") from exc
        except OSError as exc:
            raise StorageError("Unable to open storage file.") from exc
        return [LibraryItem.from_dict(item) for item in raw_items]

    def save_items(self, items: Iterable[LibraryItem]) -> None:
        """Persist library items to disk."""
        serialised = [item.to_dict() for item in items]
        try:
            with self.filepath.open("w", encoding="utf-8") as handle:
                json.dump(serialised, handle, indent=2)
        except OSError as exc:
            raise StorageError("Unable to write storage file.") from exc
