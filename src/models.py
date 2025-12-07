"""Domain models for the Pocket Library application."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from datetime import datetime, timedelta
from typing import Any, ClassVar, Dict, Type


class ItemError(Exception):
    """Base exception for domain errors."""


class ItemAlreadyCheckedOut(ItemError):
    """Raised when attempting to check out an unavailable item."""


class ItemNotCheckedOut(ItemError):
    """Raised when attempting to return an item that is not checked out."""


@dataclass(kw_only=True)
class Item:
    """Parent class shared by all library items."""

    title: str
    year: int
    is_checked_out: bool = False
    due_date: str | None = None
    borrower: str | None = None
    id: str | None = None
    kind: str = field(init=False, default="Item")

    _id_sequence: ClassVar[int] = 1

    def __post_init__(self) -> None:
        if self.id is None:
            self.id = self._generate_id()

    def __str__(self) -> str:
        status = "Checked out" if self.is_checked_out else "Available"
        return f"[{self.kind}] {self.title} ({status})"

    @classmethod
    def _generate_id(cls) -> str:
        """Create a unique, human-friendly identifier."""
        value = Item._id_sequence
        Item._id_sequence += 1
        return f"ITEM-{value:05d}"

    def check_out(self, borrower: str, loan_days: int = 14) -> None:
        """Mark the item as checked out."""
        if self.is_checked_out:
            raise ItemAlreadyCheckedOut(f"{self.title} is already checked out.")
        self.is_checked_out = True
        self.borrower = borrower
        due = datetime.now() + timedelta(days=loan_days)
        self.due_date = due.strftime("%Y-%m-%d")

    def return_item(self) -> None:
        """Return the item to the catalog."""
        if not self.is_checked_out:
            raise ItemNotCheckedOut(f"{self.title} is not currently checked out.")
        self.is_checked_out = False
        self.borrower = None
        self.due_date = None

    def to_dict(self) -> Dict[str, Any]:
        """Convert the item into a JSON-serialisable dictionary."""
        data = asdict(self)
        data["class"] = self.__class__.__name__
        return data

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "Item":
        """Rehydrate an item from stored data."""
        data = dict(data)  # shallow copy
        class_name = data.pop("class", "Item")
        data.pop("kind", None)
        concrete_cls = CLASS_REGISTRY.get(class_name, Item)
        item = concrete_cls(**data)
        Item._sync_sequence(item.id)
        return item

    @classmethod
    def _sync_sequence(cls, identifier: str | None) -> None:
        if not identifier:
            return
        try:
            value = int(identifier.split("-")[-1])
        except (ValueError, AttributeError):
            return
        Item._id_sequence = max(Item._id_sequence, value + 1)


@dataclass(kw_only=True)
class Book(Item):
    """Represents a book."""

    author: str
    pages: int
    kind: str = field(init=False, default="Book")


@dataclass(kw_only=True)
class DVD(Item):
    """Represents a DVD."""

    duration_minutes: int
    rating: str
    kind: str = field(init=False, default="DVD")


CLASS_REGISTRY: Dict[str, Type[Item]] = {
    "Item": Item,
    "Book": Book,
    "DVD": DVD,
}
