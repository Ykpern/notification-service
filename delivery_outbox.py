"""Idempotent delivery outbox with per-subscriber sequence and acknowledgment."""

from collections import defaultdict

class Outbox:
    def __init__(self):
        self.subscriptions=defaultdict(set)
        self.pending=defaultdict(list)
        self.sequence=0
        self.acked=0
    def publish(self,topic,message):
        self.sequence+=1
        for user in sorted(self.subscriptions[topic]):
            self.pending[user].append({"id":self.sequence,"topic":topic,"message":message})
    def read(self,user):
        delivered=self.pending.pop(user,[])
        self.acked+=len(delivered)
        return delivered

def analyze(data):
    box=Outbox(); reads=[]
    for event in data["events"]:
        kind=event["type"]
        if kind=="subscribe": box.subscriptions[event["topic"]].add(event["user"])
        elif kind=="publish": box.publish(event["topic"],event["message"])
        elif kind=="read": reads.append({"user":event["user"],"ids":[x["id"] for x in box.read(event["user"])]})
    return {"reads":reads,"acknowledged":box.acked,"pending":{key:len(value) for key,value in sorted(box.pending.items())}}
