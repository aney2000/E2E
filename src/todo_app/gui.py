# src/todo_app/gui.py
from __future__ import annotations
import tkinter as tk
from tkinter import messagebox, simpledialog
from typing import Optional
from . import db
import pathlib


DEFAULT_DB = str(pathlib.Path.cwd() / "data" / "tasks.db")


class TodoApp:
    def __init__(self, master: tk.Tk, db_path: str = DEFAULT_DB):
        self.master = master
        self.db_path = db_path
        db.init_db(self.db_path)
        master.title("Todo - Tkinter + SQLite")

        # Frames
        top = tk.Frame(master)
        top.pack(padx=8, pady=8, fill=tk.X)

        tk.Label(top, text="Task title:").pack(side=tk.LEFT)
        self.entry_title = tk.Entry(top, width=40)
        self.entry_title.pack(side=tk.LEFT, padx=(6, 0))

        tk.Button(top, text="Add", command=self.add_task).pack(side=tk.LEFT, padx=6)
        tk.Button(top, text="Refresh", command=self.refresh).pack(side=tk.LEFT)

        # tasks list
        self.listbox = tk.Listbox(master, width=80, height=15)
        self.listbox.pack(padx=8, pady=8)
        self.listbox.bind("<Double-Button-1>", lambda e: self.edit_selected())

        # bottom controls
        bottom = tk.Frame(master)
        bottom.pack(padx=8, pady=(0, 8), fill=tk.X)

        tk.Button(bottom, text="Edit", command=self.edit_selected).pack(side=tk.LEFT)
        tk.Button(bottom, text="Toggle Done", command=self.toggle_selected).pack(
            side=tk.LEFT, padx=6
        )
        tk.Button(bottom, text="Delete", command=self.delete_selected).pack(side=tk.LEFT)
        tk.Button(bottom, text="Quit", command=master.quit).pack(side=tk.RIGHT)

        self.refresh()

    def refresh(self) -> None:
        self.listbox.delete(0, tk.END)
        tasks = db.get_tasks(self.db_path)
        for t in tasks:
            flag = "✓" if t.completed else " "
            display = f"[{flag}] {t.id}: {t.title} - {t.description or ''}"
            self.listbox.insert(tk.END, display)

    def _selected_task_id(self) -> Optional[int]:
        sel = self.listbox.curselection()
        if not sel:
            messagebox.showinfo("Info", "Selectează mai întâi un task")
            return None
        text = self.listbox.get(sel[0])
        # format: "[ ] <id>: ..."
        try:
            after_bracket = text.split("] ", 1)[1]
            id_str = after_bracket.split(":", 1)[0]
            return int(id_str.strip())
        except Exception:
            return None

    def add_task(self) -> None:
        title = self.entry_title.get().strip()
        if not title:
            messagebox.showwarning("Valoare", "Titlul nu poate fi gol")
            return
        desc = simpledialog.askstring("Descriere", "Descriere (opțional):")
        db.create_task(self.db_path, title=title, description=desc)
        self.entry_title.delete(0, tk.END)
        self.refresh()

    def edit_selected(self) -> None:
        task_id = self._selected_task_id()
        if task_id is None:
            return
        try:
            t = db.get_task(self.db_path, task_id)
        except KeyError as exc:
            messagebox.showerror("Eroare", str(exc))
            self.refresh()
            return
        new_title = simpledialog.askstring("Edit Title", "Titlu:", initialvalue=t.title)
        if new_title is None:
            return
        new_desc = simpledialog.askstring(
            "Edit Description", "Descriere:", initialvalue=t.description or ""
        )
        db.update_task(self.db_path, task_id, title=new_title, description=new_desc)
        self.refresh()

    def toggle_selected(self) -> None:
        task_id = self._selected_task_id()
        if task_id is None:
            return
        try:
            t = db.get_task(self.db_path, task_id)
        except KeyError as exc:
            messagebox.showerror("Eroare", str(exc))
            self.refresh()
            return
        db.update_task(self.db_path, task_id, completed=not t.completed)
        self.refresh()

    def delete_selected(self) -> None:
        task_id = self._selected_task_id()
        if task_id is None:
            return
        if not messagebox.askyesno("Sterge", "Ștergi task-ul selectat?"):
            return
        try:
            db.delete_task(self.db_path, task_id)
        except KeyError as exc:
            messagebox.showerror("Eroare", str(exc))
        self.refresh()


def run(db_path: str = DEFAULT_DB) -> None:
    root = tk.Tk()
    app = TodoApp(root, db_path=db_path)
    root.mainloop()


if __name__ == "__main__":
    run()
