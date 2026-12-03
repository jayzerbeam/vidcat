import tkinter as tk
from collections.abc import Mapping
from tkinter import ttk
from typing import Any, NamedTuple

ScrollableWidget = tk.Canvas | ttk.Treeview | tk.Listbox


class ScrollableWidgetFrame[T: ScrollableWidget](ttk.Frame):
    _scroll_step: int

    class __Widgets(NamedTuple):
        child: T
        xscrollbar: ttk.Scrollbar | None
        yscrollbar: ttk.Scrollbar | None

    def __init__(
        self,
        parent: tk.Misc,
        child_type: type[T],
        child_params: Mapping[str, Any] | None = None,
        xscrollable: bool = True,
        yscrollable: bool = True,
        scroll_step: int = 3,
        *args: Any,
        **kw: Any,
    ):
        super().__init__(parent, *args, **kw)
        self._scroll_step = scroll_step

        child = child_type(self, **(child_params or {}))
        child.grid(column=0, row=0, sticky="NSEW")
        xscroll = yscroll = None
        if xscrollable:
            xscroll = ttk.Scrollbar(self, orient=tk.HORIZONTAL, command=child.xview)
            xscroll.grid(column=0, row=1, sticky="EW")
            child.config(xscrollcommand=xscroll.set)
        if yscrollable:
            yscroll = ttk.Scrollbar(self, orient=tk.VERTICAL, command=child.yview)
            yscroll.grid(column=1, row=0, sticky="NS")
            child.config(yscrollcommand=yscroll.set)

        self._widgets = __class__.__Widgets(child=child, xscrollbar=xscroll, yscrollbar=yscroll)

        def _mwheel(ev: tk.Event) -> None:
            # this may automatically be handled
            if yscrollable:
                self._widgets.child.yview_scroll(int(-1 * (ev.delta / 120) * self._scroll_step), "units")
            elif xscrollable:
                self._widgets.child.xview_scroll(int(-1 * (ev.delta / 120) * self._scroll_step), "units")

        # there's some weirdness where certain widgets with scrollbars will have their MouseWheel events
        # automatically handled and swallowed. We bind it here but the event may never actually be triggered
        self.bind("<MouseWheel>", _mwheel, add=True)

        self.columnconfigure(0, weight=1)
        self.rowconfigure(0, weight=1)

    @property
    def child(self) -> T:
        return self._widgets.child

    @property
    def xscrollbar(self) -> ttk.Scrollbar | None:
        return self._widgets.xscrollbar

    @property
    def yscrollbar(self) -> ttk.Scrollbar | None:
        return self._widgets.yscrollbar
