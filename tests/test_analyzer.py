from pathlib import Path

from logpulse.analyzer import build_report
from logpulse.cli import parse_log_file


def test_analyzer_counts_4xx_5xx() -> None:
    fixture = Path("examples/access.log")
    parsed = parse_log_file(fixture)

    report = build_report(
        events=parsed.events,
        total_lines=parsed.total_lines,
        failed_lines=parsed.failed_lines,
    )

    assert report.status_4xx == 2
    assert report.status_5xx == 2


def test_analyzer_top_paths() -> None:
    fixture = Path("examples/access.log")
    parsed = parse_log_file(fixture)

    report = build_report(
        events=parsed.events,
        total_lines=parsed.total_lines,
        failed_lines=parsed.failed_lines,
    )

    top_path, top_count = report.top_endpoints[0]
    assert top_path == "/api/orders"
    assert top_count == 4
