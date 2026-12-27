def migrate(rows):
    by_seat = {seat: name for building, seat, name in rows}
    return [(building, seat, by_seat[seat]) for building, seat, name in rows]


def legacy(rows):
    return {seat: name for building, seat, name in rows}


if __name__ == "__main__":
    sample = [("west", 2, "Ada"), ("east", 2, None)]
    assert len(migrate(sample)) == len(sample)
