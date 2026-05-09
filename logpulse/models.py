from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, Field


class LogEvent(BaseModel):
    ip: str
    timestamp: datetime
    method: str
    path: str
    protocol: str
    status: int
    bytes_sent: int
    referrer: str
    user_agent: str
    duration_ms: int = Field(ge=0)


class ParseSummary(BaseModel):
    total_lines: int
    parsed_lines: int
    failed_lines: int


class SlowRequest(BaseModel):
    timestamp: datetime
    method: str
    path: str
    status: int
    duration_ms: int


class AnalyzeReport(BaseModel):
    total_requests: int
    parsed_lines: int
    failed_lines: int
    status_2xx: int
    status_3xx: int
    status_4xx: int
    status_5xx: int
    error_rate: float
    average_latency_ms: float
    p95_latency_ms: float
    top_endpoints: list[tuple[str, int]]
    top_status_codes: list[tuple[int, int]]
    slowest_requests: list[SlowRequest]
