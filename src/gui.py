"""Tkinter-powered GUI."""

from __future__ import annotations

import tkinter as tk
from tkinter import messagebox, simpledialog, ttk

from .catalog import ItemNotFoundError, LibraryCatalog
from .models import ItemAlreadyCheckedOut, ItemNotCheckedOut


class LibraryAppGUI(tk.Tk):
    """Main Tkinter window."""

    def __init__(self, catalog: LibraryCatalog) -> None:
        super().__init__()
        self.catalog = catalog
        self.title("Pocket Library")
        self.geometry("960x600")
        self.resizable(True, True)
        self._build_widgets()
        self._refresh_list()

    def _build_widgets(self) -> None:
        # Search bar
        search_frame = ttk.Frame(self)
        search_frame.pack(fill="x", padx=10, pady=5)

        ttk.Label(search_frame, text="Search:").pack(side="left")
        self.search_var = tk.StringVar()
        search_entry = ttk.Entry(search_frame, textvariable=self.search_var)
        search_entry.pack(side="left", fill="x", expand=True, padx=5)
        search_entry.bind("<Return>", lambda _event: self._refresh_list())
        ttk.Button(search_frame, text="Go", command=self._refresh_list).pack(side="left")
        ttk.Button(search_frame, text="Clear", command=self._clear_search).pack(side="left", padx=5)

        # Treeview
        tree_frame = ttk.Frame(self)
        tree_frame.pack(fill="both", expand=True, padx=10, pady=(0, 5))

        columns = ("title", "creator", "media", "year", "status")
        self.tree = ttk.Treeview(tree_frame, columns=columns, show="headings")
        headers = [
            ("title", "Title"),
            ("creator", "Author / Director"),
            ("media", "Type"),
            ("year", "Year"),
            ("status", "Status"),
        ]
        for col, label in headers:
            self.tree.heading(col, text=label)
            self.tree.column(col, stretch=True, width=120)

        tree_scroll = ttk.Scrollbar(tree_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=tree_scroll.set)
        self.tree.grid(row=0, column=0, sticky="nsew")
        tree_scroll.grid(row=0, column=1, sticky="ns")
        tree_frame.columnconfigure(0, weight=1)
        tree_frame.rowconfigure(0, weight=1)

        # Action buttons
        action_frame = ttk.Frame(self)
        action_frame.pack(fill="x", padx=10, pady=5)
        ttk.Button(action_frame, text="Check Out", command=self._checkout_selected).pack(
            side="left"
        )
        ttk.Button(action_frame, text="Return", command=self._return_selected).pack(
            side="left", padx=5
        )

        # Add item form
        form_frame = ttk.LabelFrame(self, text="Add New Item")
        form_frame.pack(fill="x", padx=10, pady=10)

        self.media_type_var = tk.StringVar(value="Book")
        ttk.Label(form_frame, text="Type").grid(row=0, column=0, sticky="w")
        ttk.Combobox(
            form_frame,
            textvariable=self.media_type_var,
            values=("Book", "DVD"),
            state="readonly",
        ).grid(row=0, column=1, sticky="ew", padx=5, pady=2)

        self.title_var = tk.StringVar()
        self.creator_var = tk.StringVar()
        self.year_var = tk.StringVar()
        self.pages_var = tk.StringVar()
        self.duration_var = tk.StringVar()

        ttk.Label(form_frame, text="Title").grid(row=1, column=0, sticky="w")
        ttk.Entry(form_frame, textvariable=self.title_var).grid(
            row=1, column=1, sticky="ew", padx=5, pady=2
        )

        ttk.Label(form_frame, text="Author / Director").grid(row=2, column=0, sticky="w")
        ttk.Entry(form_frame, textvariable=self.creator_var).grid(
            row=2, column=1, sticky="ew", padx=5, pady=2
        )

        ttk.Label(form_frame, text="Year").grid(row=3, column=0, sticky="w")
        ttk.Entry(form_frame, textvariable=self.year_var).grid(
            row=3, column=1, sticky="ew", padx=5, pady=2
        )

        ttk.Label(form_frame, text="Pages (Books)").grid(row=4, column=0, sticky="w")
        ttk.Entry(form_frame, textvariable=self.pages_var).grid(
            row=4, column=1, sticky="ew", padx=5, pady=2
        )

        ttk.Label(form_frame, text="Duration (min, DVDs)").grid(row=5, column=0, sticky="w")
        ttk.Entry(form_frame, textvariable=self.duration_var).grid(
            row=5, column=1, sticky="ew", padx=5, pady=2
        )

        ttk.Button(form_frame, text="Add Item", command=self._handle_add_item).grid(
            row=6, column=0, columnspan=2, pady=5
        )

        form_frame.columnconfigure(1, weight=1)

    def _clear_search(self) -> None:
        self.search_var.set("")
        self._refresh_list()

    def _refresh_list(self) -> None:
        for row in self.tree.get_children():
            self.tree.delete(row)
        query = self.search_var.get()
        for item in self.catalog.search(query):
            status = (
                f"Out to {item.checked_out_by} (due {item.due_date})"
                if item.checked_out_by
                else "Available"
            )
            self.tree.insert(
                "",
                "end",
                iid=item.item_id,
                values=(item.title, item.creator, item.media_type, item.year, status),
            )

    def _selected_item_id(self) -> str | None:
        selection = self.tree.selection()
        if not selection:
            messagebox.showinfo("Pocket Library", "Select an item first.")
            return None
        return selection[0]

    def _checkout_selected(self) -> None:
        item_id = self._selected_item_id()
        if not item_id:
            return
        borrower = simpledialog.askstring("Borrower", "Borrower name:")
        if not borrower:
            return
        try:
            self.catalog.checkout(item_id, borrower)
        except ItemAlreadyCheckedOut as exc:
            messagebox.showerror("Checkout failed", str(exc))
        except ItemNotFoundError as exc:
            messagebox.showerror("Error", str(exc))
        else:
            self._refresh_list()

    def _return_selected(self) -> None:
        item_id = self._selected_item_id()
        if not item_id:
            return
        try:
            self.catalog.return_item(item_id)
        except ItemNotCheckedOut as exc:
            messagebox.showerror("Return failed", str(exc))
        except ItemNotFoundError as exc:
            messagebox.showerror("Error", str(exc))
        else:
            self._refresh_list()

    def _handle_add_item(self) -> None:
        try:
            year = int(self.year_var.get())
        except ValueError:
            messagebox.showerror("Validation error", "Year must be a number.")
            return

        media_type = self.media_type_var.get()
        common_kwargs = {
            "title": self.title_var.get().strip(),
            "creator": self.creator_var.get().strip(),
            "year": year,
        }
        if not all(common_kwargs.values()):
            messagebox.showerror("Validation error", "Fill in title, creator, and year.")
            return

        try:
            if media_type == "Book":
                pages = int(self.pages_var.get() or 0)
                self.catalog.add_book(pages=pages, **common_kwargs)
            else:
                duration = int(self.duration_var.get() or 0)
                self.catalog.add_dvd(duration_minutes=duration, **common_kwargs)
        except ValueError:
            messagebox.showerror("Validation error", "Pages and duration must be numbers.")
            return

        self._clear_form()
        self._refresh_list()

    def _clear_form(self) -> None:
        self.title_var.set("")
        self.creator_var.set("")
        self.year_var.set("")
        self.pages_var.set("")
        self.duration_var.set("")
