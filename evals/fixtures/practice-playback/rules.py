def resolve(rules, terrain, command):
    """Return the recorded effect, or None for an illegal order."""
    if rules not in ("classic", "modern") or terrain not in ("road", "ford", "wall"):
        return None
    if command == "hold":
        return "hold"
    if command == "auto":
        return None if terrain == "wall" else "advance"
    if command == "charge" and (terrain == "road" or (terrain == "ford" and rules == "classic")):
        return "charge"
    return None
