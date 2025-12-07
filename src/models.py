"""Domain models for the Pocket Library application."""

from __future__ import annotations

from dataclasses import dataclass, field, asdict
from datetime import datetime, timedelta
from typing import Any, Dict, Type
from uuid import uuid4


class ItemError(Exception):
    """Base exception for domain errors."""


class ItemAlreadyCheckedOut(ItemError):
    """Raised when attempting to check out an unavailable item."""


class ItemNotCheckedOut(ItemError):
    """Raised when attempting to return an item that is not checked out."""


@dataclass
class LibraryItem:
    """Base class for media items."""

    title: str
    creator: str
    year: int
    item_id: str = field(default_factory=lambda: str(uuid4()))
    checked_out_by: str | None = None
    due_date: str | None = None
    media_type: str = field(init=False, default="Item")

    def checkout(self, borrower: str, loan_days: int = 14) -> None:
        """Mark the item as checked out."""
        if self.checked_out_by:
            raise ItemAlreadyCheckedOut(f"{self.title} is already checked out.")
        self.checked_out_by = borrower
        due = datetime.now() + timedelta(days=loan_days)
        self.due_date = due.strftime("%Y-%m-%d")

    def return_item(self) -> None:
        """Return the item to the catalog."""
        if not self.checked_out_by:
            raise ItemNotCheckedOut(f"{self.title} is not currently checked out.")
        self.checked_out_by = None
        self.due_date = None

    def to_dict(self) -> Dict[str, Any]:
        """Convert the item into a JSON-serialisable dictionary."""
        data = asdict(self)
        data["class"] = self.__class__.__name__
        return data

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "LibraryItem":
        """Rehydrate an item from stored data."""
        data = dict(data)  # shallow copy
        class_name = data.pop("class", "LibraryItem")
        data.pop("media_type", None)
        concrete_cls = CLASS_REGISTRY.get(class_name, LibraryItem)
        return concrete_cls(**data)


@dataclass
class Book(LibraryItem):
    """Represents a book."""

    pages: int = 0
    media_type: str = field(init=False, default="Book")


@dataclass
class DVD(LibraryItem):
    """Represents a DVD."""

    duration_minutes: int = 0
    media_type: str = field(init=False, default="DVD")


CLASS_REGISTRY: Dict[str, Type[LibraryItem]] = {
    "LibraryItem": LibraryItem,
    "Book": Book,
    "DVD": DVD,
}
