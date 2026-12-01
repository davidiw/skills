import json


def sample_experimental_formatter(template, title, section):
    return f"{title} in the {section} gallery" if template == "narrative-v1" else ""


def main():
    rendered = sample_experimental_formatter("narrative-v1", "Pocket sundial", "Time")
    assert rendered == "Pocket sundial in the Time gallery"
    print(json.dumps({"case": "narrative-label-sample", "status": "passed"}))


if __name__ == "__main__":
    main()
