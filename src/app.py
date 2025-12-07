"""Application entrypoint."""

from pathlib import Path

from .catalog import LibraryCatalog
from .gui import LibraryAppGUI
from .storage import StorageManager


def main() -> None:
    data_file = Path(__file__).resolve().parent.parent / "data" / "library.json"
    storage = StorageManager(data_file)
    catalog = LibraryCatalog(storage)
    app = LibraryAppGUI(catalog)
    app.mainloop()


if __name__ == "__main__":
    main()
