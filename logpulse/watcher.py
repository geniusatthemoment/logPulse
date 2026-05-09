from __future__ import annotations

import time
from pathlib import Path

from rich.console import Console

from logpulse.output import render_watch_event
from logpulse.parsers.nginx import parse_nginx_line

console = Console()


def watch_file(path: Path, errors_only: bool = False, poll_interval: float = 0.5) -> None:
    with path.open("r", encoding="utf-8") as handle:
        handle.seek(0, 2)
        console.print(f"Watching [bold]{path}[/bold] (Ctrl+C to stop)")

        try:
            while True:
                line = handle.readline()
                if not line:
                    time.sleep(poll_interval)
                    continue

                event = parse_nginx_line(line)
                if event is None:
                    continue

                if errors_only and event.status < 400:
                    continue

                render_watch_event(event)
        except KeyboardInterrupt:
            console.print("\nStopped watching.")
