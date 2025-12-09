"""Application entrypoint."""

from __future__ import annotations

from pathlib import Path
from tkinter import Tk, messagebox

from .catalog import LibraryCatalog
from .gui import LibraryAppGUI
from .storage import StorageError, StorageManager


def main() -> None:
    data_file = Path(__file__).resolve().parent.parent / "data" / "library_data.json"
    storage = StorageManager(data_file)
    catalog = _build_catalog_with_recovery(storage)
    app = LibraryAppGUI(catalog)
    app.mainloop()


def _build_catalog_with_recovery(storage: StorageManager) -> LibraryCatalog:
    """Attempt to load catalog, offering recovery if data is corrupt."""
    while True:
        try:
            return LibraryCatalog(storage)
        except StorageError as exc:
            root = Tk()
            root.withdraw()
            reset = messagebox.askyesno(
                "Pocket Library",
                (
                    "The data file could not be read. "
                    "Would you like to reset your library data? "
                    "(This will remove existing saved items.)"
                ),
            )
            if reset:
                root.destroy()
                storage.reset()
                continue
            messagebox.showerror(
                "Pocket Library",
                "Pocket Library must close because the data file is invalid.",
            )
            root.destroy()
            raise SystemExit("Unable to start without a valid data file.") from exc


if __name__ == "__main__":
    main()
