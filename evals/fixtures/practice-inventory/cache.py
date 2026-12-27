def merge(cache, scope, names, complete):
    old = cache.get(scope, set())
    current = set(names)
    cache[scope] = current if complete else old | current
    return old - current if complete else set()
