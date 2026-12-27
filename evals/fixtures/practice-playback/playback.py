from rules import resolve


def resume(tape, offset, current_rules, post):
    orders = tape["orders"]
    for i, order in enumerate(orders[offset:]):
        if isinstance(order, str):
            action = "advance"
        else:
            action = resolve(current_rules, order["terrain"], order["command"])
        if action is None:
            return None
        post(i, action)
    return len(orders)
