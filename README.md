# Pocket Library

Pocket Library is a lightweight desktop app for managing a personal collection of books and DVDs. It combines:

- Object-Oriented models for books, DVDs, and catalog operations
- JSON file storage so your collection persists between sessions
- Graceful exception handling for invalid actions (missing items, duplicate checkouts, etc.)
- A Tkinter GUI for adding, searching, checking out, and returning items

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
