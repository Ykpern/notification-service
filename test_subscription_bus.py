from subscription_bus import Bus
b = Bus(':memory:')
b.subscribe('alice', 'updates')
b.subscribe('alice', 'updates')
b.subscribe('bob', 'updates')
assert b.publish('updates', 'hello') == 2
assert b.inbox('alice') == [{'topic': 'updates', 'message': 'hello'}]
assert b.inbox('alice') == []
assert len(b.inbox('bob')) == 1
print('4 checks passed')
