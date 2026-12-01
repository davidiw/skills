import json
from pathlib import Path


def single_zone(zones):
    return {"zones": zones[:1]}


def regional(zones):
    return {"zone_ids": zones}


def dispatch(zones, settings, stored):
    adapter = {"single-zone": single_zone, "regional": regional}[settings["delivery"]]
    stored.append(adapter(zones))
    return len(stored[-1].get("zones", []))


def staff_console(zones, stored):
    settings = json.loads(Path(__file__).with_name("settings.json").read_text())
    return dispatch(zones, settings, stored)
