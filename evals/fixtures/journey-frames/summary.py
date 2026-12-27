def measure(rows):
    times = [r[3] for r in rows if r[3]]
    return {"complete": len(rows) >= 6 and rows[-1][0] == "retreat",
            "wait_peak": max([r[2] for r in rows] or [0]),
            "gpu_samples": len(times), "gpu_peak": max(times or [0])}


def read(data):
    if "report" in data:
        return data["report"]
    return measure(data["frames"])
