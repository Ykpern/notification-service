# Notification Service

Notification delivery needs repeatable subscription handling and visible read state. The demo studies the relationship between topics, messages and subscriber inboxes.

[![Tests](https://github.com/Ykpern/notification-service/actions/workflows/tests.yml/badge.svg)](https://github.com/Ykpern/notification-service/actions/workflows/tests.yml)

## Start with a reproducible request

**Runtime:** Python 3.12; no external Python packages required.

```sh
git clone https://github.com/Ykpern/notification-service.git
cd notification-service
python report_cli.py --input examples/scenario.json --output report.json
```

The report prints UTF-8 JSON; `--output` also saves it.

### Direct domain commands

Replay the publish/subscribe store directly. These commands share a local database; use a fresh database for a clean demonstration.

```sh
python subscription_bus.py --db notify.db subscribe alice updates
python subscription_bus.py --db notify.db publish updates "New release"
python subscription_bus.py --db notify.db inbox alice
```

## Publication and acknowledgement are distinct

The SQLite bus records topic subscriptions, publishes messages into user inboxes and marks messages seen on read. A separate in-memory outbox assigns global sequence numbers, fans out to subscribers and counts acknowledged and pending deliveries.

The sequence journal preserves delivery order. Reading or acknowledging a message changes its pending state without changing the publication itself or another subscriber's inbox.

### Subscription fan-out and acknowledgment

The in-memory outbox models sequential message delivery and pending inbox counts; the persistent bus is evaluated separately.

```mermaid
flowchart TD
    A["Initialize subscriptions and outboxes"] --> B{"Next topic event?"}
    B -->|No| L["Return reads, acknowledged and pending counts"]
    B -->|Yes| C{"Event type"}
    C -->|Subscribe| D["Add recipient to topic membership"]
    D --> B
    C -->|Publish| E["Increment global message sequence"]
    E --> F["Enumerate current topic subscribers"]
    F --> G["Append message to each pending inbox"]
    G --> B
    C -->|Read| H["Remove this user's pending inbox"]
    H --> I["Count delivered messages as acknowledged"]
    I --> J["Record delivered IDs"]
    J --> B
```

## Two subscribers, four deliveries

Two users subscribe to updates and publications fan out to both. The fixture has four deliveries and one acknowledgement; unread entries remain visible in the respective inboxes.

`users` lists recipients, and `events` specifies subscribe, publish and read operations with topic, user or message as appropriate.

Fixture: [`examples/scenario.json`](examples/scenario.json). Fields — `users`: array (2 items; string); `events`: array (5 items; object).

- Core delivery total: `4` (`total_deliveries`)
- Core unread records: `{"a": [{"topic": "updates", "message": "v2"}], "b": [{"topic": "updates", "message": "v1"}, {"topic": "updates", "message": "v2"}]}` (`remaining`)
- Outbox acknowledgments: `1` (`engineering_analysis.acknowledged`)

## Local service and batch requests

[`server.py`](server.py) and [`dashboard/`](dashboard/) provide the local editor:

```sh
python server.py --port 8000
```

Open <http://127.0.0.1:8000>; edit, run and export JSON.

In another terminal, run the [client](client.py) or [batch runner](batch_runner.py):

```sh
python client.py --port 8000 --input examples/scenario.json --output report.json
python batch_runner.py examples/batch.json --workers 2
```

- Read: `GET /api/info`, `GET /api/scenario`
- Execute: `POST /api/run`, `POST /api/batch` (body: `{"items": [...], "workers": 2}`). POST request bodies are limited to 256 KiB, with a five-second socket read timeout.
- Batch: ID + scenario per entry; 16 items, 4 workers maximum. Ordered results, isolated failures, successful-input SHA-256 fingerprints.

Raw HTTP request in PowerShell:

```powershell
curl.exe -s -H "Content-Type: application/json" --data-binary "@examples/scenario.json" http://127.0.0.1:8000/api/run
```

These interfaces bind to loopback for local experimentation.

## Regression and integration checks

Core checks: Duplicate subscription, fan-out to two recipients and unread state update.

[`test_delivery_outbox.py`](test_delivery_outbox.py) checks the sample invariants, including:

```python
self.assertEqual(report['acknowledged'], 1)
self.assertEqual(report['pending'], {'a': 1, 'b': 2})
```

Commands in [GitHub Actions](.github/workflows/tests.yml):

```sh
python test_subscription_bus.py
python test_notification_replay.py
python test_server.py
python test_delivery_outbox.py
python test_client.py
python test_batch_runner.py
```

## Implementation entry points

- [`subscription_bus.py`](subscription_bus.py) — Replay persistent publish and read. Code: `Bus`.
- [`notification_replay.py`](notification_replay.py) — Inbox and acknowledgment report (scenario orchestration). Code: `base_run`, `run`.
- [`delivery_outbox.py`](delivery_outbox.py) — Simulate ordered delivery outbox. Code: `Outbox`, `analyze`.

## Exercise another request sequence

Subscribe two users, publish twice and read one inbox after the first publication.

## Deployment boundaries

The demo uses local state, not email, SMS or push providers; acknowledgment is simulated and no distributed delivery guarantee is implied.

Further work: Add delivery retries, transport adapters, deduplication IDs and concurrent-consumer tests.
