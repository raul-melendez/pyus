import tkinter.font as tkfont

import ttkbootstrap as ttk
from ttkbootstrap.constants import *

from core import finish
from core.config import Config
from core.models import ItemInfo, SearchResult
from core.search import search
from core.tagger import Tagger
from core.ydl import YDL

# ----- app
app = ttk.App(title="Pyus", theme="pulse-dark")
app.geometry(f"{app.winfo_screenwidth()}x{app.winfo_screenheight()}")

# ----- padding
SP_XS, SP_SM, SP_MD, SP_LG = 4, 8, 16, 24

# ----- fonts
_base = tkfont.nametofont("TkDefaultFont")
_size = abs(_base.cget("size"))
FONT_TITLE = _base.copy()
FONT_TITLE.configure(size=_size + 1, weight="bold")
FONT_SUB = _base.copy()
FONT_SUB.configure(size=max(_size - 1, 6), slant="italic")

# ----- state
config = Config.from_file()
ydl = YDL(config.tmp_dir, config.quality)
tagger = Tagger(config.tmp_dir)
result = SearchResult(items=[])
to_download: list[ItemInfo] = []


# ----- components
class ScrollableFrame(ttk.Frame):
    def __init__(self, parent, **kwargs):
        super().__init__(parent, **kwargs)
        self.canvas = ttk.Canvas(self, highlightthickness=0)
        self.scrollbar = ttk.Scrollbar(
            self, orient="vertical", bootstyle="round", command=self.canvas.yview
        )
        self.scrollable_frame = ttk.Frame(self.canvas)
        self.canvas.configure(yscrollcommand=self.scrollbar.set)
        self.window = self.canvas.create_window(
            (0, 0), window=self.scrollable_frame, anchor="nw"
        )
        self.canvas.pack(side=LEFT, fill=BOTH, expand=True)
        self.scrollbar.pack(side=RIGHT, fill=Y, padx=(SP_SM, 0))

        self.scrollable_frame.bind(
            "<Configure>",
            lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all")),
        )
        self.canvas.bind(
            "<Configure>",
            lambda e: self.canvas.itemconfigure(self.window, width=e.width),
        )

        for seq in ("<MouseWheel>", "<Button-4>", "<Button-5>"):
            self.bind_all(seq, self._on_wheel, add="+")

    def _on_wheel(self, e) -> None:
        w = self.winfo_containing(e.x_root, e.y_root)
        while w is not None and w is not self:
            w = w.master
        if w is None:
            return
        if self.scrollable_frame.winfo_reqheight() <= self.canvas.winfo_height():
            self.canvas.yview_moveto(0)
            return
        up = e.num == 4 or e.delta > 0
        self.canvas.yview_scroll(-3 if up else 3, "units")


class ItemList(ScrollableFrame):
    def __init__(self, parent, icon: str, on_click, **kwargs):
        super().__init__(parent, **kwargs)
        self._icon = icon
        self._on_click = on_click

    def set_items(self, items: list[ItemInfo]) -> None:
        container = self.scrollable_frame
        for widget in container.winfo_children():
            widget.destroy()
        for item in items:
            self._card(container, item)

    def _card(self, parent, item: ItemInfo) -> ttk.Frame:
        card = ttk.Frame(parent, padding=SP_MD, relief="ridge", borderwidth=1)
        card.pack(fill=X, pady=SP_SM)
        card.columnconfigure(0, weight=1)

        ttk.Label(card, text=item.title, font=FONT_TITLE).grid(
            row=0, column=0, sticky="w"
        )
        artists = "; ".join(item.artists)
        ttk.Label(
            card,
            text=f"{item.album} - {artists}",
            font=FONT_SUB,
            bootstyle="secondary",
        ).grid(row=1, column=0, sticky="w")
        ttk.Button(card, text=self._icon, command=lambda: self._on_click(item)).grid(
            row=0, column=1, rowspan=2, sticky="e", padx=(SP_MD, 0)
        )
        return card


def subframe(parent, row: int, column: int, cls=ttk.Frame, **kwargs) -> ttk.Frame:
    frame = cls(parent, **kwargs)
    pady = SP_LG if row == 0 else (0, SP_LG)
    frame.grid(row=row, column=column, sticky="nsew", padx=SP_LG, pady=pady)
    return frame


# ----- callbacks
def on_search(query: str) -> None:
    global result
    result = search(query)
    results_list.set_items(result.items)


def on_add(item: ItemInfo) -> None:
    print(f"[on_add]: {item}")
    if item not in to_download:
        to_download.append(item)
        refresh_downloads()


def on_remove(item: ItemInfo) -> None:
    print(f"[on_remove]: {item}")
    to_download.remove(item)
    refresh_downloads()


def on_download() -> None:
    print("[on_download]: ")
    for item in to_download:
        track = ydl.fetch_track(item.url)
        ydl.download(track)
        tagger.tag(track)
        finish(track.out_file, config.music_dir)


def refresh_downloads() -> None:
    downloads_list.set_items(to_download)
    selected_label.configure(text=f"Selected: {len(to_download)}")


# ----- layout
main_frame = ttk.Frame(app)
main_frame.pack(fill=BOTH, expand=True)
main_frame.columnconfigure(0, weight=1, uniform="col")
main_frame.columnconfigure(1, weight=0)
main_frame.columnconfigure(2, weight=1, uniform="col")
main_frame.rowconfigure(0, weight=0)
main_frame.rowconfigure(1, weight=1)

ttk.Separator(main_frame, orient=VERTICAL).grid(row=0, column=1, rowspan=2, sticky="ns")

# ----- ulf
up_left_frame = subframe(main_frame, row=0, column=0)
search_entry = ttk.Entry(up_left_frame)
search_entry.pack(side=LEFT, expand=True, fill=X)
search_entry.bind("<Return>", lambda e: on_search(search_entry.get()))
search_button = ttk.Button(
    up_left_frame,
    text="🔍",
    bootstyle="primary",
    command=lambda: on_search(search_entry.get()),
)
search_button.pack(side=LEFT, padx=(SP_MD, 0))

# ----- urf
up_right_frame = subframe(main_frame, row=0, column=2)
selected_label = ttk.Label(up_right_frame, text="Selected: 0")
selected_label.pack(side=LEFT)
download_button = ttk.Button(
    up_right_frame, text="Download", bootstyle="primary", command=on_download
)
download_button.pack(side=RIGHT)

# ----- dlf
results_list = subframe(
    main_frame, row=1, column=0, cls=ItemList, icon="➕", on_click=on_add
)

# ----- drf
downloads_list = subframe(
    main_frame, row=1, column=2, cls=ItemList, icon="✖️", on_click=on_remove
)

app.mainloop()
