from devices import remote


def controls(page, cache, screen, peers):
    known = cache.get(screen["id"], set())
    visible = known if page == "tile" else set(screen.get("features", []))
    if not remote(screen, peers):
        visible.discard("pad")
    return visible, visible if screen["up"] else set()
