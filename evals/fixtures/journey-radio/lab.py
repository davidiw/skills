def select(parts):
    for part in parts:
        if part.get("kind") == "report":
            for line in part["lines"]:
                if "[1]" in line and "1" in part["links"]:
                    return line.split("[1]")[0] + "[1]", [part["links"]["1"]]


def sample(load):
    return select(load()) or select(load())
