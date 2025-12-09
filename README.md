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

### Data storage & recovery

- All items persist to `data/library_data.json` using JSON.
- The file is created automatically if it does not exist, and it is loaded on start-up so the latest catalog is always restored.
- Use the **Save Now** button (or simply close the window) to force a flush to disk.
- If the JSON becomes invalid, the app shows an error dialog and gives you the option to reset the file back to an empty catalog.

## Requirements

- Python 3.10+
- Tkinter (ships with the standard CPython installer on most platforms)

## Running the app

From the repository root:

```bash
python -m src.app
```

The first launch creates `data/library_data.json`. Add items with the form at the bottom of the window. Use the search bar to filter items, select a row to check out or return, and your changes will be saved automatically. Click **Save Now** to manually persist, or just exit the app (it saves on exit too).

If you need to reset the catalog, delete `data/library_data.json` (or accept the reset prompt if a corrupted file is detected).
