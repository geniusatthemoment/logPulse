from __future__ import annotations

from rich.console import Console
from rich.panel import Panel
from rich.table import Table

from logpulse.models import AnalyzeReport, LogEvent, ParseSummary

console = Console()
stderr_console = Console(stderr=True)


def render_parse_summary(summary: ParseSummary) -> None:
    table = Table(show_header=True, header_style="bold cyan")
    table.add_column("Metric")
    table.add_column("Value", justify="right")
    table.add_row("Total lines", str(summary.total_lines))
    table.add_row("Parsed lines", str(summary.parsed_lines))
    table.add_row("Failed lines", str(summary.failed_lines))

    stderr_console.print(Panel(table, title="Parse Summary", border_style="cyan"))


def render_analysis_report(report: AnalyzeReport) -> None:
    overview = Table(show_header=False, box=None)
    overview.add_row("Total requests", str(report.total_requests))
    overview.add_row("Parsed lines", str(report.parsed_lines))
    overview.add_row("Failed lines", str(report.failed_lines))
    overview.add_row("2xx / 3xx", f"{report.status_2xx} / {report.status_3xx}")
    overview.add_row("4xx / 5xx", f"{report.status_4xx} / {report.status_5xx}")
    overview.add_row("Error rate", f"{report.error_rate:.2f}%")
    overview.add_row("Avg latency", f"{report.average_latency_ms:.2f} ms")
    overview.add_row("P95 latency", f"{report.p95_latency_ms:.2f} ms")

    top_endpoints = Table(title="Top Endpoints", header_style="bold green")
    top_endpoints.add_column("Path")
    top_endpoints.add_column("Count", justify="right")
    for path, count in report.top_endpoints:
        top_endpoints.add_row(path, str(count))

    top_status = Table(title="Top Status Codes", header_style="bold magenta")
    top_status.add_column("Status")
    top_status.add_column("Count", justify="right")
    for status, count in report.top_status_codes:
        top_status.add_row(str(status), str(count))

    slowest = Table(title="Slowest Requests", header_style="bold yellow")
    slowest.add_column("Timestamp")
    slowest.add_column("Method")
    slowest.add_column("Path")
    slowest.add_column("Status")
    slowest.add_column("Latency")
    for req in report.slowest_requests:
        slowest.add_row(
            req.timestamp.isoformat(),
            req.method,
            req.path,
            str(req.status),
            f"{req.duration_ms} ms",
        )

    console.print(Panel(overview, title="LogPulse Report", border_style="blue"))
    console.print(top_endpoints)
    console.print(top_status)
    console.print(slowest)


def render_watch_event(event: LogEvent) -> None:
    status_style = "green"
    if 400 <= event.status <= 499:
        status_style = "yellow"
    elif event.status >= 500:
        status_style = "red"

    console.print(
        f"[{status_style}]{event.status}[/{status_style}] "
        f"{event.method:<6} {event.path} "
        f"({event.duration_ms} ms)"
    )
