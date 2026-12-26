# Notification Service

Persistent publish/subscribe notification service. Subscribers choose a topic and read unread messages from SQLite inboxes. No real emails or external messages are sent.

## Run

```sh
python app.py --db notify.db subscribe alice updates
python app.py --db notify.db publish updates 'New release'
python app.py --db notify.db inbox alice
```

## Test

```sh
python test_app.py
```

This educational prototype uses Python 3.10+ and the standard library.

## Design and implementation

**Domain:** Persistent publish/subscribe

A subscription table tracks user-topic membership; publishing inserts rows into subscriber inboxes and reads mark notifications seen.

## Data contract and behavior

Commands subscribe, publish and inbox share a configured SQLite file. Delivery is local and no external messaging occurs.

## Repository structure

| File | Responsibility |
|---|---|
| app.py | Core implementation and application entry point |
| README.md | Usage and project documentation |
| test_app.py | Automated functional checks |
| .github/workflows/tests.yml | GitHub Actions workflow |

## Test coverage

Duplicate subscription, fan-out to two recipients and unread state update.

The test suite runs locally without third-party dependencies or production credentials. Continuous integration executes the same project-level test command.

## Engineering trade-offs and next steps

This repository is a self-contained implementation prototype. For a larger or production deployment: Add delivery retries, transport adapters, deduplication IDs and concurrent-consumer tests.

## Advanced workflow

Replay subscriptions and publication events through a persistent message bus, then inspect unread delivery, read receipts and topic fan-out.

The advanced workflow loads a structured scenario, executes the domain-specific pipeline, and returns a reproducible JSON report. It can be run independently of the original demonstration.

```sh
python workflow_cli.py --input examples/scenario.json --output report.json
python test_workflow.py
```

### Extended structure

| File | Responsibility |
|---|---|
| `workflow.py` | Domain-specific workflow and report logic |
| `workflow_cli.py` | JSON scenario validation, CLI and atomic report writing |
| `examples/scenario.json` | Reproducible input fixture |
| `test_workflow.py` | Functional behavior, direct execution, CLI integration and malformed input tests |

The scenario data is illustrative and can be changed locally. The original and extended test suites run independently in continuous integration.

## Interactive development workbench

Launch the local HTTP service to edit the scenario and view live execution results in a web interface.

    python dashboard_server.py --port 8000

Open http://127.0.0.1:8000. The interface loads the sample scenario, validates JSON and invokes the domain-specific workflow through the local API. Results can be exported as JSON. The service binds to loopback and is intended for local development.

### Local API

| Method | Endpoint | Response |
|---|---|---|
| GET | /api/info | Project metadata |
| GET | /api/scenario | Example input |
| POST | /api/run | Workflow execution report |

Integration verification: python test_dashboard.py. The test starts an isolated local HTTP server, loads the frontend and scenario, submits a real workflow request, and checks invalid request handling.

