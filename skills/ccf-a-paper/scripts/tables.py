"""Verify one complete protocol, then render main and ablation tables."""
import argparse
import csv
from decimal import Decimal as D, InvalidOperation, ROUND_HALF_UP
import html
from itertools import product
import json
import sys


def unique_map(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate key {key}")
        result[key] = value
    return result


def good_label(s):
    return isinstance(s, str) and bool(s) and s == s.strip() and s.isprintable()


def read_plan(path):
    with open(path, encoding="utf-8-sig") as f:
        p = json.load(f, object_pairs_hook=unique_map)
    fields = {"protocol", "datasets", "seeds", "methods", "metrics"}
    if not isinstance(p, dict) or set(p) != fields or not good_label(p["protocol"]):
        raise ValueError("expected protocol, datasets, seeds, methods, metrics")
    for key in ("datasets", "seeds", "methods", "metrics"):
        values = p[key]
        kind = list if key in ("datasets", "seeds") else dict
        if not isinstance(values, kind) or not values or not all(map(good_label, values)):
            raise ValueError(f"{key} must contain nonempty string labels")
        if len(set(values)) != len(values):
            raise ValueError(f"duplicate {key}")
    roles = list(p["methods"].values())
    if (roles.count("full") != 1 or "baseline" not in roles or
            any(r not in ("baseline", "full", "ablation") for r in roles)):
        raise ValueError("need one full model, at least one baseline, and optional ablations")
    for metric, m in p["metrics"].items():
        if (metric in ("dataset", "protocol", "method", "seed") or not isinstance(m, dict)
                or set(m) != {"direction", "unit"} or m["direction"] not in ("max", "min")
                or not good_label(m["unit"])):
            raise ValueError("invalid metric " + metric)
    return p


def read_scores(plan, path):
    expected = set(product(plan["datasets"], plan["methods"], plan["seeds"]))
    metrics = plan["metrics"]
    records = {}
    with open(path, encoding="utf-8-sig", newline="") as f:
        reader = csv.reader(f, strict=True)
        if next(reader, None) != ["dataset", "protocol", "method", "seed", *metrics]:
            raise ValueError("columns must match the plan, in order")
        for i, row in enumerate(reader, 2):
            if len(row) != 4 + len(metrics) or row[1] != plan["protocol"]:
                raise ValueError(f"wrong row width or protocol at row {i}")
            key = row[0], row[2], row[3]
            if key not in expected or key in records:
                raise ValueError(f"unexpected or duplicate observation at row {i}")
            values = {}
            for (metric, m), raw in zip(metrics.items(), row[4:]):
                try:
                    value = D(raw)
                except InvalidOperation as exc:
                    raise ValueError(f"nonnumeric {metric} at row {i}") from exc
                if not value.is_finite() or (m["unit"] == "%" and not 0 <= value <= 100):
                    raise ValueError(f"invalid {metric} at row {i}")
                values[metric] = value
            records[key] = values
    missing = expected - records.keys()
    if missing:
        raise ValueError(f"missing {len(missing)} observations, e.g. {min(missing)}")
    return records


def fmt(x):
    n = x.quantize(D("0.01"), rounding=ROUND_HALF_UP)
    return format(abs(n) if n == 0 else n, ".2f")


def summary(plan, rows, dataset):
    out = {}
    for method in plan["methods"]:
        out[method] = {}
        for name in plan["metrics"]:
            v = [rows[dataset, method, seed][name] for seed in plan["seeds"]]
            avg = sum(v) / len(v)
            sd = (sum((x-avg)**2 for x in v) / (len(v)-1)).sqrt() if len(v)>1 else None
            out[method][name] = avg, sd
    return out


def escape(s, tex):
    if not tex:
        return html.escape(s).replace("|", "&#124;")
    special = {"\\":r"\textbackslash{}", "~":r"\textasciitilde{}", "^":r"\textasciicircum{}"}
    return "".join(special.get(c, "\\"+c if c in "&%$#_{}" else c) for c in s)


def signed(x):
    value = fmt(x)
    return ("+" if D(value) > 0 else "") + value


def render(plan, rows, tex=False, spread=False, delta_row=False):
    def label(s):
        return escape(s, tex)

    def row(cells):
        return " & ".join(cells) + r" \\" if tex else "| " + " | ".join(cells) + " |"

    def highlight(v, rank):
        if rank > 1:
            return v
        if tex:
            return (r"\textbf{" if rank == 0 else r"\underline{") + v + "}"
        return "**"+v+"**" if rank == 0 else "<u>"+v+"</u>"

    roles = plan["methods"]
    metrics = plan["metrics"]
    full = next(m for m, role in roles.items() if role == "full")
    lines = []
    for ds in plan["datasets"]:
        values = summary(plan, rows, ds)
        for part in ("baseline", "ablation"):
            peers = [m for m, role in roles.items() if role == part]
            if not peers:
                continue
            names = peers + [full]
            title = label(ds) + (" / Main" if part == "baseline" else " / Ablation")
            if tex:
                lines += [r"\par\noindent\textbf{"+title+r"}\par",
                          r"\begin{tabular}{l"+"c"*len(metrics)+"}", r"\hline"]
            else:
                lines += ["### "+title, ""]
            headings, gains, winners = ["Method"], ["Improv. (relative "+label("%")+")"], []
            differences = [r"$\Delta$ (full $-$ best)" if tex else "Δ (full − best)"]
            cells = {m:[label(m)] for m in names}
            for name, spec in metrics.items():
                up = spec["direction"] == "max"
                arrow = (r"$\uparrow$" if up else r"$\downarrow$") if tex else ("↑" if up else "↓")
                headings.append(label(name+" ("+spec["unit"]+")")+" "+arrow)
                avgs = {m:values[m][name][0] for m in names}
                ranks = sorted({D(fmt(v)) for v in avgs.values()}, reverse=up)
                for m in names:
                    x, sd = values[m][name]
                    s = highlight(fmt(x), ranks.index(D(fmt(x))))
                    if spread and sd is not None:
                        s += (r" $\pm$ " if tex else " ± ") + fmt(sd)
                    cells[m].append(s)
                if part == "baseline":
                    ref = (max if up else min)(avgs[m] for m in peers)
                    winners.append(label(name)+" = "+", ".join(label(m) for m in peers if avgs[m]==ref))
                    raw_difference = avgs[full] - ref
                    unit = "pp" if spec["unit"] == "%" else spec["unit"]
                    differences.append(signed(raw_difference) + " " + label(unit))
                    delta = raw_difference * (1 if up else -1)
                    if ref <= 0:
                        gains.append("n/a")
                    else:
                        gains.append(signed(D(100)*delta/ref))
            lines += [row(headings), r"\hline" if tex else row(["---"]+[":---:"]*len(metrics))]
            lines += [row(cells[m]) for m in names]
            if part == "baseline":
                if delta_row:
                    lines += [row(differences)]
                lines += [row(gains)]
            if tex:
                lines += [r"\hline", r"\end{tabular}\par"]
            if winners:
                lines += [("% " if tex else "\n") + "Baseline per metric — " + " / ".join(winners)]
            lines += [""]
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("design")
    parser.add_argument("scores")
    parser.add_argument("--format", choices=["md","tex"], default="md")
    parser.add_argument("--sd", action="store_true", help="show sample standard deviation if n > 1")
    parser.add_argument("--delta", action="store_true", help="also show raw full minus best baseline in native units")
    args = parser.parse_args()
    try:
        plan = read_plan(args.design)
        scores = read_scores(plan, args.scores)
        print(render(plan, scores, args.format=="tex", args.sd, args.delta))
    except (OSError, ArithmeticError, ValueError, csv.Error) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
