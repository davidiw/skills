import csv
import statistics


def mean_frame(rows):
    return statistics.mean(float(r['ms']) for r in rows)


if __name__ == '__main__':
    with open('frames.csv') as f:
        rows = list(csv.DictReader(f))
    for rig in ('Jet', 'Bay'):
        print(rig, round(mean_frame([r for r in rows if r['rig']==rig]), 2))
