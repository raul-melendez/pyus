import time
from pathlib import Path

from rich.console import Console
from rich.markup import escape
from rich.progress import BarColumn, DownloadColumn, Progress, TextColumn
from rich.table import Table

from downloader import Downloader
from fetcher import Fetcher
from utils import tag, urls_from_txt

# ----- config
OUTPUT_DIR = Path.home() / "Music"
INPUT_FILE = OUTPUT_DIR / "urls.txt"
HISTORY_FILE = "history.txt"
QUALITY = "128"
RETRIES = 3
RETRY_DELAY = 2

console = Console()


def print_line(index, total, title, status, style):
    console.print(
        f"[dim]{index}/{total}[/dim] {escape(title)} - [{style}]{status}[/{style}]"
    )


def download(downloader, track, progress, task_id):
    def on_progress(data):
        if data["status"] == "downloading":
            total = data.get("total_bytes") or data.get("total_bytes_estimate")
            progress.update(
                task_id, total=total, completed=data.get("downloaded_bytes", 0)
            )

    for attempt in range(RETRIES):
        if downloader.download(track, on_progress):
            return True
        if attempt < RETRIES - 1:
            time.sleep(RETRY_DELAY * (2**attempt))
    return False


def print_summary(downloaded, skipped, failed):
    table = Table(box=None, show_header=False, padding=(0, 2))
    table.add_column()
    table.add_column(justify="right")
    table.add_row("[green]Downloaded[/green]", str(downloaded))
    table.add_row("[dim]Skipped[/dim]", str(skipped))
    table.add_row("[red]Failed[/red]", str(failed))
    console.print()
    console.print(table)
    console.print()


def main():
    urls = urls_from_txt(INPUT_FILE)
    if not urls:
        console.print("[yellow]No URLs found.[/yellow]")
        return
    fetcher = Fetcher()
    downloader = Downloader(OUTPUT_DIR, QUALITY, HISTORY_FILE)
    downloaded = skipped = failed = 0
    total = len(urls)
    console.print("\n[bold cyan]Music Downloader[/bold cyan]\n")
    progress = Progress(
        TextColumn("{task.description}"),
        BarColumn(bar_width=30),
        DownloadColumn(),
        console=console,
        transient=True,
    )
    with progress:
        for index, url in enumerate(urls, 1):
            title = url
            try:
                track = fetcher.fetch(url)
                title = track.title
                if downloader.exists(track):
                    print_line(index, total, title, "Skipped", "dim")
                    skipped += 1
                    continue
                task_id = progress.add_task(
                    f"[dim]{index}/{total}[/dim] {escape(title)}", total=None
                )
                ok = download(downloader, track, progress, task_id)
                progress.remove_task(task_id)
                if ok:
                    tag(track)
                    print_line(index, total, title, "Finished", "green")
                    downloaded += 1
                else:
                    print_line(index, total, title, "Failed", "red")
                    failed += 1
            except Exception:  # noqa: BLE001
                print_line(index, total, title, "Error", "red")
                failed += 1
    print_summary(downloaded, skipped, failed)


if __name__ == "__main__":
    main()
