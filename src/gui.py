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
        self.geometry("1000x640")
        self.resizable(True, True)
        self.configure(bg="#f5f6fa")
        self.protocol("WM_DELETE_WINDOW", self._handle_exit)
        self._configure_style()
        self._build_widgets()
        self._refresh_list()

    def _configure_style(self) -> None:
        style = ttk.Style(self)
        available = style.theme_names()
        theme = "clam" if "clam" in available else available[0]
        style.theme_use(theme)

        style.configure(
            "Card.TFrame",
            background="#ffffff",
            borderwidth=1,
            relief="solid",
        )
        style.configure("Title.TLabel", font=("Segoe UI", 20, "bold"), background="#f5f6fa")
        style.configure(
            "Subtitle.TLabel",
            font=("Segoe UI", 11),
            foreground="#6b6f76",
            background="#f5f6fa",
        )
        style.configure(
            "Status.TLabel",
            font=("Segoe UI", 10),
            background="#eef1f5",
            padding=6,
        )
        style.configure(
            "Treeview",
            rowheight=28,
            font=("Segoe UI", 10),
        )
        style.configure("Treeview.Heading", font=("Segoe UI", 10, "bold"))

    def _build_widgets(self) -> None:
        container = ttk.Frame(self, padding=15, style="Card.TFrame")
        container.pack(fill="both", expand=True, padx=20, pady=20)

        header = ttk.Frame(container, padding=(0, 0, 0, 10), style="Card.TFrame")
        header.pack(fill="x")
        ttk.Label(header, text="Pocket Library", style="Title.TLabel").pack(anchor="w")
        ttk.Label(
            header,
            text="Add, search, and manage your books & DVDs with a single click.",
            style="Subtitle.TLabel",
        ).pack(anchor="w", pady=(4, 0))

        # Search bar
        search_frame = ttk.Frame(container, padding=(0, 10, 0, 10))
        search_frame.pack(fill="x")

        ttk.Label(search_frame, text="Search Title/Author/Rating:").pack(side="left")
        self.search_var = tk.StringVar()
        search_entry = ttk.Entry(search_frame, textvariable=self.search_var)
        search_entry.pack(side="left", fill="x", expand=True, padx=5)
        search_entry.bind("<Return>", lambda _event: self._refresh_list())
        ttk.Button(search_frame, text="Go", command=self._refresh_list).pack(side="left")
        ttk.Button(search_frame, text="Clear", command=self._clear_search).pack(side="left", padx=5)

        # Treeview
        tree_frame = ttk.Frame(container, style="Card.TFrame")
        tree_frame.pack(fill="both", expand=True)

        columns = ("title", "media", "details", "year", "status")
        self.tree = ttk.Treeview(tree_frame, columns=columns, show="headings")
        headers = [
            ("title", "Title"),
            ("media", "Type"),
            ("details", "Details"),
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
        action_frame = ttk.Frame(container, padding=(0, 10, 0, 0))
        action_frame.pack(fill="x")
        ttk.Button(action_frame, text="Check Out", command=self._checkout_selected).pack(
            side="left"
        )
        ttk.Button(action_frame, text="Return", command=self._return_selected).pack(
            side="left", padx=5
        )
        ttk.Button(action_frame, text="Save Now", command=self._save_catalog).pack(
            side="right"
        )
        ttk.Button(action_frame, text="Save Now", command=self._save_catalog).pack(
            side="right"
        )

        # Add item form
        form_frame = ttk.LabelFrame(container, text="Add New Item")
        form_frame.pack(fill="x", pady=15)

        self.media_type_var = tk.StringVar(value="Book")
        ttk.Label(form_frame, text="Type").grid(row=0, column=0, sticky="w")
        ttk.Combobox(
            form_frame,
            textvariable=self.media_type_var,
            values=("Book", "DVD"),
            state="readonly",
        ).grid(row=0, column=1, sticky="ew", padx=5, pady=2)

        self.title_var = tk.StringVar()
        self.author_var = tk.StringVar()
        self.year_var = tk.StringVar()
        self.pages_var = tk.StringVar()
        self.duration_var = tk.StringVar()
        self.rating_var = tk.StringVar()

        ttk.Label(form_frame, text="Title").grid(row=1, column=0, sticky="w")
        ttk.Entry(form_frame, textvariable=self.title_var).grid(
            row=1, column=1, sticky="ew", padx=5, pady=2
        )

        ttk.Label(form_frame, text="Author (Books)").grid(row=2, column=0, sticky="w")
        ttk.Entry(form_frame, textvariable=self.author_var).grid(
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

        ttk.Label(form_frame, text="Rating (DVDs)").grid(row=6, column=0, sticky="w")
        ttk.Entry(form_frame, textvariable=self.rating_var).grid(
            row=6, column=1, sticky="ew", padx=5, pady=2
        )

        ttk.Button(form_frame, text="Add Item", command=self._handle_add_item).grid(
            row=7, column=0, columnspan=2, pady=5
        )

        form_frame.columnconfigure(1, weight=1)

        self.status_var = tk.StringVar(value="Welcome! Start by adding your first item.")
        status_bar = ttk.Label(
            container,
            textvariable=self.status_var,
            style="Status.TLabel",
            anchor="w",
        )
        status_bar.pack(fill="x", pady=(10, 0))

    def _clear_search(self) -> None:
        self.search_var.set("")
        self._refresh_list()

    def _refresh_list(self) -> None:
        for row in self.tree.get_children():
            self.tree.delete(row)
        query = self.search_var.get()
        items = self.catalog.search(query)
        for index, item in enumerate(items):
            details = self._details_for(item)
            status = (
                f"Out to {item.borrower} (due {item.due_date})"
                if item.is_checked_out
                else "Available"
            )
            self.tree.insert(
                "",
                "end",
                iid=item.id,
                values=(item.title, item.kind, details, item.year, status),
                tags=("evenrow" if index % 2 == 0 else "oddrow",),
            )
        self.tree.tag_configure("evenrow", background="#fbfcfe")
        self.tree.tag_configure("oddrow", background="#eef1f5")
        self._update_status(len(items))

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
        title = self.title_var.get().strip()
        if not title:
            messagebox.showerror("Validation error", "Title is required.")
            return

        if not self.author_var.get().strip() and media_type == "Book":
            messagebox.showerror("Validation error", "Author is required for books.")
            return

        try:
            if media_type == "Book":
                pages = int(self.pages_var.get() or 0)
                self.catalog.add_book(
                    title=title,
                    author=self.author_var.get().strip(),
                    pages=pages,
                    year=year,
                )
            else:
                duration = int(self.duration_var.get() or 0)
                rating = self.rating_var.get().strip()
                if not rating:
                    messagebox.showerror("Validation error", "Rating is required for DVDs.")
                    return
                self.catalog.add_dvd(
                    title=title,
                    duration_minutes=duration,
                    rating=rating,
                    year=year,
                )
        except ValueError:
            messagebox.showerror(
                "Validation error", "Pages, duration, and year must be numbers."
            )
            return

        self._clear_form()
        self._refresh_list()
        self.status_var.set(f"Added new {media_type.lower()} titled “{title}”.")

    def _clear_form(self) -> None:
        self.title_var.set("")
        self.author_var.set("")
        self.year_var.set("")
        self.pages_var.set("")
        self.duration_var.set("")
        self.rating_var.set("")

    def _save_catalog(self) -> None:
        self.catalog.save()
        messagebox.showinfo("Pocket Library", "Library saved to disk.")
        self.status_var.set("All changes saved.")

    def _handle_exit(self) -> None:
        self.catalog.save()
        self.destroy()

    def _details_for(self, item) -> str:
        if item.kind == "Book":
            return f"Author: {getattr(item, 'author', '')} • {getattr(item, 'pages', 0)} pages"
        if item.kind == "DVD":
            return f"Rating: {getattr(item, 'rating', '')} • {getattr(item, 'duration_minutes', 0)} min"
        return ""

    def _update_status(self, count: int) -> None:
        label = "items" if count != 1 else "item"
        self.status_var.set(f"Showing {count} {label} matching your filter.")
