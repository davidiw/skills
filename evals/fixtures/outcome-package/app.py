def pack(locales, messages):
    return {key: messages[key] for key in locales if messages.get(key)}


def smoke(locales, messages):
    return all(text == messages[key] for key, text in pack(locales, messages).items())


if __name__ == "__main__":
    assert smoke(["en", "cy", "fi"], {"en": "Go", "cy": ""})
