from __future__ import annotations

import re
from datetime import datetime

from logpulse.models import LogEvent

NGINX_ACCESS_RE = re.compile(
    r'^(?P<ip>\S+)\s+\S+\s+\S+\s+\[(?P<timestamp>[^\]]+)\]\s+'
    r'"(?P<method>\S+)\s+(?P<path>\S+)\s+(?P<protocol>[^"]+)"\s+'
    r'(?P<status>\d{3})\s+(?P<bytes_sent>\d+)\s+"(?P<referrer>[^"]*)"\s+'
    r'"(?P<user_agent>[^"]*)"\s+(?P<duration_sec>[0-9]*\.?[0-9]+)$'
)

TS_FORMAT = "%d/%b/%Y:%H:%M:%S %z"


def parse_nginx_line(line: str) -> LogEvent | None:
    match = NGINX_ACCESS_RE.match(line.strip())
    if not match:
        return None

    payload = match.groupdict()

    try:
        timestamp = datetime.strptime(payload["timestamp"], TS_FORMAT)
        duration_ms = int(round(float(payload["duration_sec"]) * 1000))

        return LogEvent(
            ip=payload["ip"],
            timestamp=timestamp,
            method=payload["method"],
            path=payload["path"],
            protocol=payload["protocol"],
            status=int(payload["status"]),
            bytes_sent=int(payload["bytes_sent"]),
            referrer=payload["referrer"],
            user_agent=payload["user_agent"],
            duration_ms=duration_ms,
        )
    except (ValueError, TypeError):
        return None
