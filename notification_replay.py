"""Replay subscriptions and publication events through a persistent message bus, then inspect unread delivery, read receipts and topic fan-out."""
from subscription_bus import Bus
from collections import Counter
from tempfile import TemporaryDirectory
from pathlib import Path
from contextlib import ExitStack

def base_run(data):
    with TemporaryDirectory() as d, ExitStack() as resources:
        path = Path(d) / 'bus.db'
        bus = Bus(path)
        resources.callback(bus.db.close)
        deliveries = []
        reads = []
        for action in data['events']:
            if action['type'] == 'subscribe':
                bus.subscribe(action['user'], action['topic'])
            elif action['type'] == 'publish':
                deliveries.append({'topic': action['topic'], 'delivered': bus.publish(action['topic'], action['message'])})
            elif action['type'] == 'read':
                reads.append({'user': action['user'], 'messages': bus.inbox(action['user'])})
            else:
                raise ValueError('Unknown event')
        reopened = Bus(path)
        resources.callback(reopened.db.close)
        remaining = {u: reopened.inbox(u) for u in data['users']}
        return {'deliveries': deliveries, 'reads': reads, 'remaining': remaining, 'total_deliveries': sum((x['delivered'] for x in deliveries))}


from delivery_outbox import analyze as engineering_analysis

def run(data):
    """Execute core and independent engineering analyses on a shared scenario."""
    report = base_run(data)
    return {**report, "engineering_analysis": engineering_analysis(data)}
