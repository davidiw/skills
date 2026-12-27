from devices import remote
from transport import accept


def send(log, cache, screen, peers, key):
    target = remote(screen, peers) if key == "pad" else screen
    if target and target["up"]:
        return accept(log, target["address"], key)
    return False
