def paint(units, banner, contact):
    return [(unit, banner, "contact" if contact and unit in ("guard", "bow") else "ready")
            for unit in units]
