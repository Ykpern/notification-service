import argparse
import json
import sqlite3

class Bus:

    def __init__(self, path):
        self.db = sqlite3.connect(path)
        self.db.executescript('CREATE TABLE IF NOT EXISTS subscriptions(user TEXT,topic TEXT,PRIMARY KEY(user,topic)); CREATE TABLE IF NOT EXISTS inbox(id INTEGER PRIMARY KEY,user TEXT,topic TEXT,message TEXT,seen INTEGER DEFAULT 0);')

    def subscribe(self, user, topic):
        with self.db:
            self.db.execute('INSERT OR IGNORE INTO subscriptions VALUES (?,?)', (user, topic))

    def publish(self, topic, message):
        with self.db:
            return self.db.execute('INSERT INTO inbox(user,topic,message) SELECT user,topic,? FROM subscriptions WHERE topic=?', (message, topic)).rowcount

    def inbox(self, user):
        with self.db:
            rows = self.db.execute('SELECT id,topic,message FROM inbox WHERE user=? AND seen=0 ORDER BY id', (user,)).fetchall()
            self.db.executemany('UPDATE inbox SET seen=1 WHERE id=?', [(r[0],) for r in rows])
        return [{'topic': r[1], 'message': r[2]} for r in rows]
if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--db', default='notify.db')
    sub = p.add_subparsers(dest='cmd', required=True)
    s = sub.add_parser('subscribe')
    s.add_argument('user')
    s.add_argument('topic')
    s = sub.add_parser('publish')
    s.add_argument('topic')
    s.add_argument('message')
    s = sub.add_parser('inbox')
    s.add_argument('user')
    a = p.parse_args()
    b = Bus(a.db)
    if a.cmd == 'subscribe':
        b.subscribe(a.user, a.topic)
    elif a.cmd == 'publish':
        print(b.publish(a.topic, a.message), 'delivered')
    else:
        print(json.dumps(b.inbox(a.user), indent=2))
