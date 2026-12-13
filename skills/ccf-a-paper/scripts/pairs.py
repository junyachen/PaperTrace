"""Compare pre-aligned classification snapshots. Print aggregate CSV only."""
import argparse
from collections import Counter, defaultdict
import csv
import sys


HEADER = ["dataset", "protocol", "seed", "item", "point", "truth", "pred"]


def read_rows(path):
    rows = {}
    with open(path, encoding="utf-8-sig", newline="") as f:
        reader = csv.reader(f, strict=True)
        if next(reader, None) != HEADER:
            raise ValueError("expected header " + ",".join(HEADER))
        for i, row in enumerate(reader, 2):
            if len(row) != len(HEADER) or any(not v.strip() or v.strip() != v for v in row):
                raise ValueError(f"invalid or blank field on row {i}")
            key = tuple(row[:5])
            if key in rows:
                raise ValueError(f"duplicate key on row {i}")
            rows[key] = tuple(row[5:])
    if not rows:
        raise ValueError("empty prediction file")
    return rows


def compare(a, b):
    if a.keys() != b.keys():
        raise ValueError(f"unpaired observations: A-only {len(a.keys()-b.keys())}, B-only {len(b.keys()-a.keys())}")
    counts = defaultdict(Counter)
    for key, (truth, pred_a) in a.items():
        other_truth, pred_b = b[key]
        if other_truth != truth:
            raise ValueError("ground truth mismatch between paired observations")
        dataset, protocol, seed, _, point = key
        counts[dataset, protocol, seed, point][pred_a == truth, pred_b == truth] += 1
    out = []
    for group, c in sorted(counts.items()):
        n = sum(c.values())
        g, l = c[False, True], c[True, False]
        out.append([*group, n, c[True, True], g, l, c[False, False], g-l, f"{100*(g-l)/n:+.2f}"])
    return out


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("a")
    parser.add_argument("b")
    args = parser.parse_args()
    try:
        out = compare(read_rows(args.a), read_rows(args.b))
    except (OSError, ValueError, csv.Error) as exc:
        parser.error(str(exc))
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(["dataset", "protocol", "seed", "point", "n", "kept_correct",
                     "fixed", "broken", "both_wrong", "net", "delta_accuracy_pp"])
    writer.writerows(out)


if __name__ == "__main__":
    main()
