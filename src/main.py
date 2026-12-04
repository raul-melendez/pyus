import ttkbootstrap as ttk
from ttkbootstrap.constants import *

from core.models import ItemInfo, SearchResult
from core.search import search

result = SearchResult(items=[])
urls = []


# ----- functions
def on_search(query: str) -> None:  # ----- ulf
    global result
    result = search(query)
    update_result_list()


def on_selected_item_info(item: ItemInfo) -> None:  # ----- dlf
    print(f"[on_selected_item_info]: {item.title}")
    global urls  # noqa: PLW0602
    urls.append(item.url)


def on_download() -> None:  # ----- urf
    print("[on_download]: ")


# ----- helpers
def iface_create_widget_list(widget_list: list[ttk.Frame]) -> None:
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
        parent, text="Search", command=lambda: on_search(search_bar_widget.get())
    )
    widget.pack(side=LEFT, padx=20)
    return widget


# ----- up_right_frame widgets
def selected_label(parent) -> ttk.Label:
    widget = ttk.Label(parent, text="Selected:")
    widget.pack(side=LEFT, padx=20)
    return widget


def download_button(parent, on_download=on_download):
    widget = ttk.Button(parent, text="Download", command=lambda: on_download())
    widget.pack(side=RIGHT, padx=20)
    return widget


# ----- down_left_frame widgets
def results_list_widget(
    parent, items: list[ItemInfo], on_select=on_selected_item_info
) -> ttk.Frame:
    frame = ttk.Frame(parent)
    for item in items:
        item_frame = result_item_widget(frame, item)
        if on_select:
            item_frame.bind(
                "<Button-1>", lambda event, selected=item: on_select(selected)
            )
            for child in item_frame.winfo_children():
                child.bind(
                    "<Button-1>", lambda event, selected=item: on_select(selected)
                )
    return frame


def result_item_widget(parent, item: ItemInfo) -> ttk.Frame:
    widget = ttk.Frame(parent, padding=20, relief="sunken", borderwidth=1)
    widget.pack(fill=X)
    title = ttk.Label(widget, text=item.title, font=(default, 11, "bold"))
    title.pack(anchor=W)
    artists = "; ".join(a for a in item.artists)
    info = ttk.Label(
        widget,
        text=f"{item.album} - {artists}",
        font=(default, 9, "italic"),
        bootstyle="secondary",
    )
    info.pack(anchor=W)
    return widget


# ----- GUI setup
app = ttk.App(title="Pyus", theme="bootstrap-dark")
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
down_left_frame = ttk.Frame(main_frame)
down_left_frame.grid(row=1, column=0, sticky="nsew", padx=20, pady=20)


def update_result_list(frame=down_left_frame):
    widgets = []
    for item in result.items:
        widgets.append(result_item_widget(frame, item))
    iface_create_widget_list(widgets)


# ---- drf
down_right_frame = ttk.Frame(main_frame)
down_right_frame.grid(row=1, column=2, sticky="nsew", padx=20, pady=20)

app.mainloop()
