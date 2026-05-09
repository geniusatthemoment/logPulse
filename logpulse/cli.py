from __future__ import annotations

import csv
from pathlib import Path
from typing import Literal, NamedTuple

import typer
from pydantic import TypeAdapter
from rich.console import Console

from logpulse.analyzer import build_report
from logpulse.models import LogEvent, ParseSummary
from logpulse.output import render_analysis_report, render_parse_summary
from logpulse.parsers.nginx import parse_nginx_line
from logpulse.watcher import watch_file

app = typer.Typer(help="LogPulse: parse and analyze nginx access logs")
console = Console()


class ParsedData(NamedTuple):
    events: list[LogEvent]
    total_lines: int
    failed_lines: int


def parse_log_file(path: Path) -> ParsedData:
    events: list[LogEvent] = []
    total_lines = 0
    failed_lines = 0

    with path.open("r", encoding="utf-8") as handle:
        for raw_line in handle:
            total_lines += 1
            event = parse_nginx_line(raw_line)
            if event is None:
                failed_lines += 1
                continue
            events.append(event)

    return ParsedData(events=events, total_lines=total_lines, failed_lines=failed_lines)


def _export_json(events: list[LogEvent]) -> str:
    adapter = TypeAdapter(list[LogEvent])
    return adapter.dump_json(events, indent=2).decode("utf-8")


def _export_csv(events: list[LogEvent]) -> str:
    fieldnames = [
        "ip",
        "timestamp",
        "method",
        "path",
        "protocol",
        "status",
        "bytes_sent",
        "referrer",
        "user_agent",
        "duration_ms",
    ]

    output_lines: list[str] = []

    class _ListWriter:
        def write(self, value: str) -> int:
            output_lines.append(value)
            return len(value)

    writer = csv.DictWriter(_ListWriter(), fieldnames=fieldnames)
    writer.writeheader()

    for event in events:
        payload = event.model_dump()
        payload["timestamp"] = event.timestamp.isoformat()
        writer.writerow(payload)

    return "".join(output_lines)


@app.command()
def parse(
    log_file: Path = typer.Argument(
        ..., exists=True, readable=True, help="Path to access log file"
    ),
    out: Literal["json", "csv"] = typer.Option("json", "--out", help="Output format"),
    output: Path | None = typer.Option(None, "--output", "-o", help="Save output to file"),
) -> None:
    parsed = parse_log_file(log_file)
    content = _export_json(parsed.events) if out == "json" else _export_csv(parsed.events)

    if output:
        output.write_text(content, encoding="utf-8")
        console.print(f"Saved parsed data to [bold]{output}[/bold]")
    else:
        print(content)

    render_parse_summary(
        ParseSummary(
            total_lines=parsed.total_lines,
            parsed_lines=len(parsed.events),
            failed_lines=parsed.failed_lines,
        )
    )


@app.command()
def analyze(
    log_file: Path = typer.Argument(
        ..., exists=True, readable=True, help="Path to access log file"
    ),
) -> None:
    parsed = parse_log_file(log_file)
    report = build_report(
        events=parsed.events,
        total_lines=parsed.total_lines,
        failed_lines=parsed.failed_lines,
    )
    render_analysis_report(report)


@app.command()
def watch(
    log_file: Path = typer.Argument(
        ..., exists=True, readable=True, help="Path to access log file"
    ),
    errors_only: bool = typer.Option(False, "--errors-only", help="Show only 4xx/5xx events"),
) -> None:
    watch_file(log_file, errors_only=errors_only)


def main() -> None:
    app()


if __name__ == "__main__":
    main()
