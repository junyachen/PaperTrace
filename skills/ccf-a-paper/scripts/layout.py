"""Heuristic short-line candidates for English PDF text. Always inspect the rendered pages."""
import argparse
import re
from statistics import median


def group_lines(words):
    lines = []
    for word in sorted(words, key=lambda w: (w["top"], w["x0"])):
        if not lines or abs(lines[-1][0]["top"] - word["top"]) > 2.4:
            lines.append([])
        lines[-1].append(word)
    for line in lines:
        line.sort(key=lambda w: w["x0"])
    return lines


def text(line):
    return " ".join(w["text"] for w in line)


def candidates(words, min_words=4):
    lines = group_lines(words)
    if len(lines) < 3:
        return []
    widths = [row[-1]["x1"]-row[0]["x0"] for row in lines]
    wide = sorted(widths)[int(0.80*len(widths))]
    height = median(w["bottom"]-w["top"] for w in words)
    if wide <= 0 or height <= 0:
        return []
    starts = [row[0]["x0"] for row, w in zip(lines,widths) if w >= .8*wide]
    left = median(starts)
    result = []
    for i in range(1,len(lines)):
        line = lines[i]
        if widths[i-1] < .78*wide or widths[i] > .68*wide:
            continue
        if abs(line[0]["x0"]-left) > .9*height:
            continue
        if not .6*height <= line[0]["top"]-lines[i-1][0]["top"] <= 1.7*height:
            continue
        s = text(line)
        count = len(re.findall(r"[A-Za-z]+(?:[-'’][A-Za-z]+)*", s))
        if 0 < count < min_words and re.search(r"[.!?][”’\"')\]]*$", s):
            result.append((round(line[0]["top"]), count))
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pdf")
    parser.add_argument("--columns", type=int, choices=[1,2], default=2)
    parser.add_argument("--body-end", type=int, help="last expected body page, inclusive")
    parser.add_argument("--min-words", type=int, default=4)
    args = parser.parse_args()
    if args.min_words < 1 or (args.body_end is not None and args.body_end < 1):
        parser.error("use positive counts")
    try:
        import pdfplumber
    except ImportError:
        parser.error("optional dependency pdfplumber is required for this command")
    with pdfplumber.open(args.pdf) as doc:
        print(f"PDF pages: {len(doc.pages)}. Candidate coordinates in pt from top.")
        if args.body_end and args.body_end > len(doc.pages):
            parser.error("body-end exceeds document length")
        hits = 0
        headings = set()
        for no, page in enumerate(doc.pages, 1):
            items = page.extract_words(x_tolerance=1.7, y_tolerance=2.2)
            if not items:
                print(f"p{no}: no extractable text")
                continue
            for col in range(args.columns):
                words = [w for w in items if col <= (w["x0"]+w["x1"])*args.columns/(2*page.width) < col+1]
                for row in group_lines(words):
                    if re.fullmatch(r"(?:\d+\.?\s+)?(?:references|bibliography)", text(row), re.I):
                        headings.add(no)
                if args.body_end and no > args.body_end:
                    continue
                if no in headings and args.body_end is None:
                    continue
                if args.body_end is None and headings and no >= min(headings):
                    continue
                for y,count in candidates(words, args.min_words):
                    print(f"p{no} column {col+1} y={y} words={count} inspect")
                    hits += 1
        print(f"Reference-heading candidates: {sorted(headings) or 'unknown'}")
        print(f"Short-tail candidates: {hits}. Check layout visually, including floats and column breaks.")


if __name__ == "__main__":
    main()
