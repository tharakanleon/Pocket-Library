"""High-level catalog operations."""

from __future__ import annotations

from typing import Dict, List

from .models import Book, DVD, Item, ItemError
from .storage import StorageManager


class ItemNotFoundError(ItemError):
    """Raised when a requested item cannot be found."""


class LibraryCatalog:
    """Coordinates domain objects and persistence."""

    def __init__(self, storage: StorageManager) -> None:
        self._storage = storage
        self._items: Dict[str, Item] = {
            item.id: item for item in self._storage.load_items()
        }

    def add_item(self, item: Item) -> Item:
        """Add a new item to the catalog."""
        self._items[item.id] = item
        self._persist()
        return item

    def add_book(self, **kwargs) -> Book:
        """Helper to build and add a book."""
        return self.add_item(Book(**kwargs))

    def add_dvd(self, **kwargs) -> DVD:
        """Helper to build and add a DVD."""
        return self.add_item(DVD(**kwargs))

    def list_items(self) -> List[Item]:
        """Return all items."""
        return list(self._items.values())

    def search(self, query: str) -> List[Item]:
        """Case-insensitive search over title and creator."""
        query = query.strip().lower()
        if not query:
            return self.list_items()
        results = []
        for item in self._items.values():
            haystack = [
                item.title,
                getattr(item, "author", ""),
                getattr(item, "rating", ""),
            ]
            if any(query in (value or "").lower() for value in haystack):
                results.append(item)
        return results

    def checkout(self, item_id: str, borrower: str, loan_days: int = 14) -> None:
        """Check out an item if available."""
        item = self._require_item(item_id)
        item.check_out(borrower, loan_days)
        self._persist()

    def return_item(self, item_id: str) -> None:
        """Return an item to the catalog."""
        item = self._require_item(item_id)
        item.return_item()
        self._persist()

    def save(self) -> None:
        """Persist current state to storage."""
        self._persist()

    def _require_item(self, item_id: str) -> Item:
        try:
            return self._items[item_id]
        except KeyError as exc:
            raise ItemNotFoundError(f"Item {item_id} does not exist.") from exc

    def _persist(self) -> None:
        self._storage.save_items(self._items.values())
