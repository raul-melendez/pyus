import ttkbootstrap as ttk
from ttkbootstrap.constants import *

from core.models import ItemInfo, SearchResult
from core.search import search
from core.tagger import Tagger
from core.ydl import YDL

ydl = YDL()
tagger = Tagger()

result = SearchResult(items=[])
to_download = []


# ----- functions
def on_search(query: str) -> None:  # ----- ulf
    global result
    result = search(query)
    update_result_list()


def on_selected_result_item(item: ItemInfo) -> None:  # ----- dlf
    print(f"[on_selected_result_item]: {item}")
    to_download.append(item)
    update_download_list()


def on_selected_download_item(item: ItemInfo) -> None:
    print(f"[on_selected_download_item]: {item}")
    to_download.remove(item)
    update_download_list()


def on_download() -> None:  # ----- urf
    print("[on_download]: ")
    for item in to_download:
        url = item.url
        track = ydl.fetch_track(url)
        ydl.download(track)
        tagger.tag(track)


# ----- helpers
def iface_create_widget_list(widget_list: list[ttk.Frame]) -> None:
    if not widget_list:
        return
    for widget in widget_list:
        widget.pack(fill=X, pady=10)


def iface_clear_widgets(parent: ttk.Frame) -> None:
    for widget in parent.winfo_children():
        widget.destroy()


# ----- up_left_frame widgets
def search_bar(parent):
    widget = ttk.Entry(parent)
    widget.pack(side=LEFT, expand=True, fill=X)
    return widget


def search_button(parent, search_bar_widget, on_search=on_search):
    widget = ttk.Button(
        parent,
        text="🔍",
        bootstyle="primary",
        command=lambda: on_search(search_bar_widget.get()),
    )
    widget.pack(side=LEFT, padx=20)
    return widget


# ----- up_right_frame widgets
def selected_label(parent) -> ttk.Label:
    widget = ttk.Label(parent, text="Selected:")
    widget.pack(side=LEFT, padx=20)
    return widget


def download_button(parent, on_download=on_download):
    widget = ttk.Button(
        parent, text="Download", bootstyle="primary", command=lambda: on_download()
    )
    widget.pack(side=RIGHT, padx=20)
    return widget


# ----- down_left_frame widgets
def result_item_widget(parent, item: ItemInfo) -> ttk.Frame:
    widget = ttk.Frame(parent, padding=20, relief="ridge", borderwidth=1)
    widget.pack(fill=X)
    widget.columnconfigure(0, weight=1)
    title = ttk.Label(widget, text=item.title, font=(default, 11, "bold"))
    title.grid(row=0, column=0, sticky="w")
    artists = "; ".join(a for a in item.artists)
    info = ttk.Label(
        widget,
        text=f"{item.album} - {artists}",
        font=(default, 9, "italic"),
        bootstyle="secondary",
    )
    info.grid(row=1, column=0, sticky="w")
    add_button = ttk.Button(
        widget, text="➕", command=lambda: on_selected_result_item(item)
    )
    add_button.grid(row=0, column=1, rowspan=2, sticky="e")
    return widget


# ----- down_right_frame widgets
def download_item_widget(parent, item: ItemInfo) -> ttk.Frame:
    widget = ttk.Frame(parent, padding=20, relief="ridge", borderwidth=1)
    widget.pack(fill=X)
    widget.columnconfigure(0, weight=1)
    title = ttk.Label(widget, text=item.title, font=(default, 11, "bold"))
    title.grid(row=0, column=0, sticky="w")
    artists = "; ".join(a for a in item.artists)
    info = ttk.Label(
        widget,
        text=f"{item.album} - {artists}",
        font=(default, 9, "italic"),
        bootstyle="secondary",
    )
    info.grid(row=1, column=0, sticky="w")
    add_button = ttk.Button(
        widget, text="✖️", command=lambda: on_selected_download_item(item)
    )
    add_button.grid(row=0, column=1, rowspan=2, sticky="e")
    return widget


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
        self.canvas.pack(side="left", fill="both", expand=True)
        self.scrollbar.pack(side="right", fill="y", padx=20, pady=20)
        self.scrollable_frame.bind(
            "<Configure>",
            lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all")),
        )
        self.canvas.bind(
            "<Configure>",
            lambda e: self.canvas.itemconfigure(self.window, width=e.width),
        )


# ----- GUI setup
app = ttk.App(title="Pyus", theme="pulse-dark")
app.geometry(f"{app.winfo_screenwidth()}x{app.winfo_screenheight()}")

# ----- fonts
default = "TkDefaultFont"

# ----- main_frame
main_frame = ttk.Frame(app)
main_frame.pack(fill=BOTH, expand=True)
main_frame.columnconfigure(0, weight=1)
main_frame.columnconfigure(1, weight=0)
main_frame.columnconfigure(2, weight=1)
main_frame.rowconfigure(0, weight=0)
main_frame.rowconfigure(1, weight=1)

ttk.Separator(main_frame, orient=VERTICAL).grid(row=0, column=1, rowspan=2, sticky="ns")

# ----- ulf
up_left_frame = ttk.Frame(main_frame)
up_left_frame.grid(row=0, column=0, sticky="nsew", padx=20, pady=20)
search_bar_widget = search_bar(up_left_frame)
search_button_widget = search_button(up_left_frame, search_bar_widget)

# ----- urf
up_right_frame = ttk.Frame(main_frame)
up_right_frame.grid(row=0, column=2, sticky="nsew", padx=20, pady=20)
download_button_widget = download_button(up_right_frame)
urls_label_widget = selected_label(up_right_frame)

# ---- dlf
down_left_frame = ScrollableFrame(main_frame)
down_left_frame.grid(row=1, column=0, sticky="nsew", padx=20, pady=20)


def update_result_list(frame=down_left_frame.scrollable_frame):
    widgets = []
    iface_clear_widgets(frame)
    if result:
        for item in result.items:
            widgets.append(result_item_widget(frame, item))
        iface_create_widget_list(widgets)


# ---- drf
down_right_frame = ScrollableFrame(main_frame)
down_right_frame.grid(row=1, column=2, sticky="nsew", padx=20, pady=20)


def update_download_list(frame=down_right_frame.scrollable_frame):
    widgets = []
    iface_clear_widgets(frame)
    if to_download:
        for item in to_download:
            widgets.append(download_item_widget(frame, item))
        iface_create_widget_list(widgets)


app.mainloop()
