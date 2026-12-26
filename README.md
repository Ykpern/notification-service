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
