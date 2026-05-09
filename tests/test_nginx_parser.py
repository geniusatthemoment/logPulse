from datetime import datetime

from logpulse.parsers.nginx import parse_nginx_line


def test_parse_valid_nginx_line() -> None:
    line = (
        '127.0.0.1 - - [09/May/2026:12:01:33 +0300] "GET /api/orders HTTP/1.1" '
        '200 532 "-" "curl/8.0" 0.123'
    )

    event = parse_nginx_line(line)

    assert event is not None
    assert event.ip == "127.0.0.1"
    assert event.duration_ms == 123


def test_timestamp_parsed_correctly() -> None:
    line = (
        '127.0.0.1 - - [09/May/2026:12:01:33 +0300] "GET /health HTTP/1.1" '
        '204 0 "-" "probe" 0.010'
    )

    event = parse_nginx_line(line)

    assert event is not None
    assert event.timestamp == datetime.fromisoformat("2026-05-09T12:01:33+03:00")


def test_method_status_path_parsed_correctly() -> None:
    line = (
        '10.0.0.2 - - [09/May/2026:12:03:10 +0300] "POST /api/orders HTTP/2" '
        '404 120 "-" "curl/8.0" 0.250'
    )

    event = parse_nginx_line(line)

    assert event is not None
    assert event.method == "POST"
    assert event.path == "/api/orders"
    assert event.status == 404


def test_invalid_line_returns_none() -> None:
    line = "this is not nginx access log"

    assert parse_nginx_line(line) is None
