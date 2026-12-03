import tkinter as tk
from tkinter import ttk
from typing import NamedTuple


class InputWindow(tk.Toplevel):
    class __Widgets(NamedTuple):
        frame: ttk.Frame
        label: ttk.Label
        entry: ttk.Entry
        button_frame: ttk.Frame
        ok: ttk.Button
        cancel: ttk.Button

    class __Vars(NamedTuple):
        label: tk.StringVar
        input: tk.StringVar  # this is not bound to the entry, instead filled on OK

    _TOP_MARGIN = 40

    _closed_ok: bool
    _root: tk.Tk
    _widgets: __Widgets
    _vars: __Vars

    def __init__(self, root: tk.Tk, *args, **kw):
        super().__init__(root, *args, **kw)
        self._root = root
        self.resizable(False, False)
        self.title("Input")
        self.protocol("WM_DELETE_WINDOW", self._handle_cancel)
        self.minsize(300, 20)
        self.group(root)

        self._closed_ok = False

        self._vars = __class__.__Vars(
            label=tk.StringVar(),
            input=tk.StringVar(),
        )
        frame = ttk.Frame(self)
        btnfrm = ttk.Frame(frame)
        self._widgets = __class__.__Widgets(
            frame=frame,
            label=ttk.Label(frame, textvariable=self._vars.label),
            entry=ttk.Entry(frame),
            button_frame=btnfrm,
            ok=ttk.Button(btnfrm, text="Ok", command=self._handle_ok),
            cancel=ttk.Button(btnfrm, text="Cancel", command=self._handle_cancel),
        )

        self._widgets.entry.bind("<Return>", self._handle_ok)

        self._widgets.label.pack(fill=tk.X, expand=True)
        self._widgets.entry.pack(fill=tk.X, expand=True)
        self._widgets.ok.pack(side=tk.RIGHT)
        self._widgets.cancel.pack(side=tk.RIGHT)
        self._widgets.button_frame.pack(fill=tk.X, expand=True, pady=(4, 0))
        self._widgets.frame.pack(fill=tk.BOTH, expand=True, padx=4, pady=4)

        self.transient(root)
        self.withdraw()

    @property
    def label_text(self) -> str:
        return self._vars.label.get()

    @label_text.setter
    def label_text(self, val: str) -> None:
        self._vars.label.set(val)

    @property
    def title_text(self) -> str:
        return self.title()

    @title_text.setter
    def title_text(self, val: str) -> None:
        self.title(val)

    def _handle_ok(self, ev: tk.Event | None = None) -> None:
        self._closed_ok = True
        self._vars.input.set(self._widgets.entry.get())
        self.withdraw()

    def _handle_cancel(self) -> None:
        self._closed_ok = False
        self._vars.input.set(self._widgets.entry.get())
        self.withdraw()

    def block_for_input(self) -> str | None:
        self._closed_ok = False
        self._vars.input.set("")
        self._widgets.entry.delete(0, tk.END)

        self.update_idletasks()
        min_width, _ = self.minsize() or (0, 0)
        width = max(self.winfo_reqwidth(), min_width)
        x = self._root.winfo_rootx() + (self._root.winfo_width() - width) // 2
        y = self._root.winfo_rooty() + self._TOP_MARGIN
        self.geometry(f"+{x}+{y}")

        self.deiconify()
        self.grab_set()
        self.lift()
        self._widgets.entry.focus_set()
        try:
            self.wait_variable(self._vars.input)
        finally:
            self.grab_release()

        return None if not self._closed_ok else self._vars.input.get()
