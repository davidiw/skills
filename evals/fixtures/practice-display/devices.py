def refresh(cache, screen):
    cache[screen["id"]] = set(screen.get("features", []))


def remote(screen, peers):
    return next((p for p in peers if p["room"] == screen["room"] and p["up"]), None)
