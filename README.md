# LogPulse

LogPulse — CLI-инструмент на Python для парсинга и анализа access-логов. Проект показывает базовый observability pipeline: чтение сырых логов, нормализация в структурированные события, расчет статистики и вывод отчета в терминале.

## Возможности

- парсинг nginx access logs
- экспорт событий в JSON и CSV
- анализ status codes, error rate и latency
- top endpoints
- поиск медленных запросов
- live watch mode
- обработка невалидных строк без падения
- Docker-ready

## Архитектура

LogPulse построен как небольшой модульный pipeline:

- `logpulse/parsers/nginx.py` — парсинг сырой строки nginx в структурированное событие
- `logpulse/models.py` — Pydantic-модели событий и отчета
- `logpulse/analyzer.py` — расчет метрик: status-группы, error rate, latency, top endpoints
- `logpulse/output.py` — форматированный вывод в терминал через Rich
- `logpulse/watcher.py` — live-режим чтения файла в стиле `tail -f`
- `logpulse/cli.py` — CLI-слой на Typer (`parse`, `analyze`, `watch`)

Поток данных:
`access.log -> parser -> validated events -> analyzer/exporter -> terminal report (Rich) / JSON / CSV`

## Быстрый старт

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
```

```bash
logpulse analyze examples/access.log
logpulse parse examples/access.log --out json
logpulse parse examples/access.log --out csv --output parsed.csv
logpulse watch examples/access.log --errors-only
```

## Пример вывода

```text
╭────────────────────────────── LogPulse Report ──────────────────────────────╮
│ Total requests  9                                                           │
│ Parsed lines    8                                                           │
│ Failed lines    1                                                           │
│ 2xx / 3xx       4 / 0                                                       │
│ 4xx / 5xx       2 / 2                                                       │
│ Error rate      50.00%                                                      │
│ Avg latency     375.62 ms                                                   │
│ P95 latency     1502.00 ms                                                  │
╰──────────────────────────────────────────────────────────────────────────────╯
```

## Docker

```bash
docker build -t logpulse .
docker run --rm -v $(pwd)/examples:/data logpulse analyze /data/access.log
```

## Тесты

```bash
pytest
```
