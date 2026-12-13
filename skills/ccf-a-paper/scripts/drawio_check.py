"""Check uncompressed Draw.io XML structure, including edge endpoints. No rendering."""
import argparse
from collections import Counter
from pathlib import Path
import re
import xml.etree.ElementTree as ET


def inspect_file(path):
    raw = Path(path).read_bytes()
    if b"<!DOCTYPE" in raw.upper():
        raise ValueError("unexpected DOCTYPE")
    root = ET.fromstring(raw)
    pages = root.findall("diagram") if root.tag == "mxfile" else [root]
    if not pages:
        raise ValueError("no diagram pages")
    output = []
    for i, page in enumerate(pages, 1):
        graph = page if page.tag == "mxGraphModel" else page.find("mxGraphModel")
        if graph is None or graph.find("root") is None:
            raise ValueError(f"page {i}: export uncompressed Draw.io XML first")
        nodes, edges, fonts = {}, [], Counter()
        hidden = 0
        for obj in graph.find("root"):
            cell = obj if obj.tag == "mxCell" else obj.find("mxCell")
            if cell is None:
                raise ValueError(f"page {i}: unsupported node {obj.tag}")
            uid = obj.get("id") or cell.get("id")
            if not uid or uid in nodes:
                raise ValueError(f"page {i}: missing or duplicate cell ID")
            nodes[uid] = cell
            if cell.get("edge") == "1":
                edges.append((uid, cell))
            hidden += int(cell.get("visible") == "0" or obj.get("visible") == "0")
            fonts.update(re.findall(r"(?:^|;)fontFamily=([^;]+)", cell.get("style", "")))
        if not nodes:
            raise ValueError(f"page {i}: empty graph")
        for uid, cell in nodes.items():
            parent = cell.get("parent")
            if parent is not None and parent not in nodes:
                raise ValueError(f"page {i}: {uid} has missing parent")
        free = 0
        for uid, cell in edges:
            for endpoint in ("source", "target"):
                target = cell.get(endpoint)
                if target is not None:
                    if target not in nodes:
                        raise ValueError(f"page {i}: {uid} has broken {endpoint}")
                elif cell.find(f"./mxGeometry/mxPoint[@as='{endpoint}Point']") is None:
                    raise ValueError(f"page {i}: {uid} has no {endpoint} anchor or position")
                else:
                    free += 1
        output.append(dict(page=i, cells=len(nodes), edges=len(edges), free_ends=free,
                           hidden=hidden, explicit_fonts=sorted(fonts)))
    return output


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("diagrams", nargs="+")
    args = parser.parse_args()
    try:
        for filename in args.diagrams:
            for result in inspect_file(filename):
                print(Path(filename).name, result)
    except (OSError, ValueError, ET.ParseError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
