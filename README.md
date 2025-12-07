# Pocket Library

Pocket Library is a lightweight desktop app for managing a personal collection of books and DVDs. It combines:

- Object-Oriented models for books, DVDs, and catalog operations
- JSON file storage so your collection persists between sessions
- Graceful exception handling for invalid actions (missing items, duplicate checkouts, etc.)
- A Tkinter GUI for adding, searching, checking out, and returning items

### Item management model

- `Item` parent class encapsulates `id`, `title`, `is_checked_out`, and `due_date`, plus shared behaviours such as `__str__`, `check_out()`, and `return_item()`.
- `Book(Item)` enriches the base class with `author` and `pages`.
- `DVD(Item)` adds `duration_minutes` and `rating`.
- Unique IDs are generated via a class-level counter and class method so new objects always get sequential identifiers that also persist when saved to disk.

## Requirements

- Python 3.10+
- Tkinter (ships with the standard CPython installer on most platforms)

## Running the app

From the repository root:

```bash
python -m src.app
```

The first launch creates `data/library.json`. Add items with the form at the bottom of the window. Use the search bar to filter items, select a row to check out or return, and your changes will be saved automatically.

If you need to reset the catalog, delete `data/library.json` while the app is closed.
