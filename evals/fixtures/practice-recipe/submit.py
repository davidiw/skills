def submit(store, owner, key, frames, caption, managed, ceiling):
    if not 1 <= len(frames) <= (ceiling or 3):
        return "limit"
    if any(job["key"] == key for job in store):
        return "observe"
    store.append(dict(version=2, owner=owner, key=key, frames=frames,
                      caption=caption, recipe="batch" if ceiling else "standard"))
    return "queued"
