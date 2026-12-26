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
