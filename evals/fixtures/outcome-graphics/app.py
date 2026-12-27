def render(width, center, mode):
    if mode == "reference":
        return [255 if abs(i - center) <= 1 else 0 for i in range(width)]
    pixels = [0] * width
    for i in range(center - 1, min(width, center + 2)):
        pixels[i] = 255
    return pixels


if __name__ == "__main__":
    assert render(9, 4, "fast") == render(9, 4, "reference")
