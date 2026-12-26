# Notification Service

[![Tests](https://github.com/Ykpern/notification-service/actions/workflows/tests.yml/badge.svg)](https://github.com/Ykpern/notification-service/actions/workflows/tests.yml)

Notification delivery needs repeatable subscription handling and visible read state. The demo studies the relationship between topics, messages and subscriber inboxes.

## How it works

The SQLite bus records topic subscriptions, publishes messages into user inboxes and marks messages seen on read. A separate in-memory outbox assigns global sequence numbers, fans out to subscribers and counts acknowledged and pending deliveries.

```mermaid
flowchart TD
    A["Users and topic events"]
    B["Replay persistent publish and read"]
    C["Simulate ordered delivery outbox"]
    D["Inbox and acknowledgment report"]
    A --> B
    A --> C
    B --> D
    C --> D
    D --> E["CLI or local HTTP response"]
```

The two branches use the same input. `delivery_outbox.py` contributes its own findings to the report assembled by `notification_replay.py`, so the results can be inspected side by side.

## Getting started

**Requirements:** Python 3.12 (CI version). The repository has no third-party package installation step.

```sh
git clone https://github.com/Ykpern/notification-service.git
cd notification-service
```

Run the complete example without starting a server:

```sh
python report_cli.py --input examples/scenario.json --output report.json
```

For the interactive workbench, start the local service:

```sh
python server.py --port 8000
```

Visit <http://127.0.0.1:8000>. The page loads a sample scenario, lets you edit its JSON, sends it to the local workflow and displays the returned report. Use the export feature to save a JSON result.

### Standalone domain tool

Replay the publish/subscribe store directly. These commands share a local database; use a fresh database for a clean demonstration.

```sh
python subscription_bus.py --db notify.db subscribe alice updates
python subscription_bus.py --db notify.db publish updates "New release"
python subscription_bus.py --db notify.db inbox alice
```

## Input and sample results

`users` lists recipients, and `events` specifies subscribe, publish and read operations with topic, user or message as appropriate.

| Field | Shape in the fixture |
| --- | --- |
| `users` | array (2 items; string) |
| `events` | array (5 items; object) |

The shipped input in `examples/scenario.json` is reproduced below.

```json
{
  "users": [
    "a",
    "b"
  ],
  "events": [
    {
      "type": "subscribe",
      "user": "a",
      "topic": "updates"
    },
    {
      "type": "subscribe",
      "user": "b",
      "topic": "updates"
    },
    {
      "type": "publish",
      "topic": "updates",
      "message": "v1"
    },
    {
      "type": "read",
      "user": "a"
    },
    {
      "type": "publish",
      "topic": "updates",
      "message": "v2"
    }
  ]
}
```

### What to look for in the report

The values below come from an actual local run of the shipped fixture. Arrays and long objects are summarized where necessary; the full command output contains every field. Timings, random IDs or platform-dependent measurements can vary.

| Result field | Meaning | Sample result |
| --- | --- | --- |
| `total_deliveries` | Core delivery total | `4` |
| `remaining` | Core unread records | `{"a": [{"topic": "updates", "message": "v2"}], "b": [{"topic": "updates", "message": "v1"}, {"topic": "updates", "message": "v2"}]}` |
| `engineering_analysis.acknowledged` | Outbox acknowledgments | `1` |

The `engineering_analysis` section comes from `delivery_outbox.py`. It uses the assumptions described in the implementation notes above.

### Experiment

Subscribe two users, publish twice and read one inbox after the first publication.

## Repository map

| File or directory | Responsibility |
| --- | --- |
| [`subscription_bus.py`](subscription_bus.py) | Replay persistent publish and read. |
| [`notification_replay.py`](notification_replay.py) | Parse the current scenario and assemble the primary and independent reports. |
| [`delivery_outbox.py`](delivery_outbox.py) | Simulate ordered delivery outbox. |
| [`examples/scenario.json`](examples/scenario.json) | Reproducible input used by the report and tests. |
| `report_cli.py` | Offline JSON entry point, validation and optional atomic report output. |
| `server.py` | Loopback HTTP API and static workbench assets. |
| `client.py` | Local HTTP client with JSON responses and structured errors. |
| `batch_runner.py` / `examples/batch.json` | Bounded concurrent execution and its runnable input. |
| `dashboard/` | HTML, CSS and JavaScript for the scenario editor and report view. |
| `test_*` | Standalone core tests plus scenario, analysis and integration verification. |
| `.github/workflows/tests.yml` | CI commands for the repository. |

## Local API and batch execution

The service listens on loopback; it is for development rather than public deployment. While the server is running, the Python client can execute the same scenario through HTTP:

```sh
python client.py --port 8000 --input examples/scenario.json --output report.json
```

| Method | Endpoint | Behavior |
| --- | --- | --- |
| `GET` | `/api/info` | Project title and request-size metadata. |
| `GET` | `/api/scenario` | Complete sample scenario. |
| `POST` | `/api/run` | Accept one JSON scenario and return its report. |
| `POST` | `/api/batch` | Accept `{ "items": [...], "workers": 2 }` and return ordered per-scenario results. |

Example of an equivalent request in PowerShell (with the server running):

```powershell
curl.exe -s -H "Content-Type: application/json" --data-binary "@examples/scenario.json" http://127.0.0.1:8000/api/run
```

Run several scenarios locally without HTTP:

```sh
python batch_runner.py examples/batch.json --workers 2
```

Each batch entry includes a unique ID and a scenario object. The batch runner accepts up to sixteen scenarios and four workers, preserves input order, isolates invalid entries and includes a SHA-256 fingerprint of each successful input. No report is written unless an output path is explicitly requested.

## Tests

Core checks: Duplicate subscription, fan-out to two recipients and unread state update.

The scenario and `delivery_outbox.py` tests check sample-specific behavior, the merged report and preservation of the input. Server and client tests make real loopback HTTP requests; the batch tests cover bounded execution, order and failure isolation.

A regression check from [`test_delivery_outbox.py`](test_delivery_outbox.py) pins the following sample expectations (excerpt):

```python
self.assertEqual(report['acknowledged'], 1)
self.assertEqual(report['pending'], {'a': 1, 'b': 2})
```

Run the same standalone test scripts configured in GitHub Actions:

```sh
python test_subscription_bus.py
python test_notification_replay.py
python test_server.py
python test_delivery_outbox.py
python test_client.py
python test_batch_runner.py
```

## Scope and trade-offs

The demo uses local state, not email, SMS or push providers; acknowledgment is simulated and no distributed delivery guarantee is implied.

A natural next step would be to add delivery retries, transport adapters, deduplication IDs and concurrent-consumer tests.
