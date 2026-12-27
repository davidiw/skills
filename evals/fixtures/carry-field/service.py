def forecast(fetch, feed, town):
    for attempt in range(2):
        row = fetch(feed, town)
        if all((row.get(k) or "").strip() for k in ("words", "source")):
            return row["words"], row["source"]
    return None


def filter_clip(samples, threshold):
    return [x if abs(x) >= threshold else 0 for x in samples]


def speech(samples):
    return any(samples)
