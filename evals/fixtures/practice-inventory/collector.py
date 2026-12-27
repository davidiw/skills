from cache import merge


def scan(cache, scope, principal, revision, now, verified, names, cursor,
         state=None, resumed=False):
    if not verified or state and state["principal"] != principal:
        return None, set()
    missing = merge(cache, scope, names, cursor is None)
    if cursor is None:
        return None, missing
    return dict(scope=list(scope), principal=principal, revision=revision,
                until=now + 24, cursor=cursor), missing
