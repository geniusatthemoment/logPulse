from __future__ import annotations

from collections import Counter

from logpulse.models import AnalyzeReport, LogEvent, SlowRequest


def _percentile_nearest_rank(values: list[int], percentile: float) -> float:
    if not values:
        return 0.0

    sorted_values = sorted(values)
    rank = max(1, int(round(percentile * len(sorted_values))))
    idx = min(len(sorted_values) - 1, rank - 1)
    return float(sorted_values[idx])


def build_report(
    events: list[LogEvent],
    total_lines: int,
    failed_lines: int,
    top_limit: int = 10,
    slowest_limit: int = 5,
) -> AnalyzeReport:
    parsed_lines = len(events)
    status_codes = Counter(event.status for event in events)
    paths = Counter(event.path for event in events)

    status_2xx = sum(count for code, count in status_codes.items() if 200 <= code <= 299)
    status_3xx = sum(count for code, count in status_codes.items() if 300 <= code <= 399)
    status_4xx = sum(count for code, count in status_codes.items() if 400 <= code <= 499)
    status_5xx = sum(count for code, count in status_codes.items() if 500 <= code <= 599)

    errors = status_4xx + status_5xx
    error_rate = (errors / parsed_lines * 100.0) if parsed_lines else 0.0

    latencies = [event.duration_ms for event in events]
    avg_latency = (sum(latencies) / parsed_lines) if parsed_lines else 0.0
    p95_latency = _percentile_nearest_rank(latencies, 0.95)

    slowest = sorted(events, key=lambda e: e.duration_ms, reverse=True)[:slowest_limit]

    return AnalyzeReport(
        total_requests=total_lines,
        parsed_lines=parsed_lines,
        failed_lines=failed_lines,
        status_2xx=status_2xx,
        status_3xx=status_3xx,
        status_4xx=status_4xx,
        status_5xx=status_5xx,
        error_rate=error_rate,
        average_latency_ms=avg_latency,
        p95_latency_ms=p95_latency,
        top_endpoints=paths.most_common(top_limit),
        top_status_codes=status_codes.most_common(top_limit),
        slowest_requests=[
            SlowRequest(
                timestamp=item.timestamp,
                method=item.method,
                path=item.path,
                status=item.status,
                duration_ms=item.duration_ms,
            )
            for item in slowest
        ],
    )
