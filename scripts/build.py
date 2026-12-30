"""Number source passages or package a model-authored plan as an offline reader."""
import argparse
import json
import re
import sys
from graphlib import TopologicalSorter
from pathlib import Path

TEMPLATE = Path(__file__).resolve().parents[1] / "assets" / "reader.html"
LINK = re.compile(r"\[([^\[\]]+)\]\(([a-z][a-z0-9-]*)\)")


def require(ok, message):
    if not ok:
        raise ValueError(message)


def nonempty(value):
    return isinstance(value, str) and value.strip()


def load(path):
    return json.loads(path.read_bytes().decode("utf-8-sig"))


def split_text(text):
    """Retain separators verbatim, including CRLF. Bound very long unbroken passages."""
    for block in re.split(r"(?<=\n\n)(?=\S)|(?<=\r\n\r\n)(?=\S)", text):
        if not block:
            continue
        while len(block) > 1500:
            cut = block.rfind(". ", 700, 1500) + 2
            if cut < 700:
                cut = block.rfind(" ", 700, 1500) + 1 or 1500
            yield block[:cut]
            block = block[cut:]
        yield block


def read_inputs(path):
    raw = load(path)
    require(isinstance(raw, dict) and nonempty(raw.get("purpose")), "Supply a purpose.")
    texts = raw.get("texts")
    require(isinstance(texts, list) and texts, "Supply at least one text.")
    documents = []
    for i, item in enumerate(texts, 1):
        require(isinstance(item, dict) and nonempty(item.get("title")), f"Text {i} needs a title.")
        require(("text" in item) != ("path" in item), f"Text {i} needs either text or path.")
        body = (path.parent / item["path"]).read_bytes().decode("utf-8") if "path" in item else item["text"]
        require(nonempty(body), f"Text {i} is empty.")
        sections = list(split_text(body))
        require("".join(sections) == body, f"Text {i} changed during indexing.")
        documents.append({"title": item["title"], "sections": sections})
    return {"purpose": raw["purpose"], "texts": documents}


def passages(data):
    for i, text in enumerate(data["texts"], 1):
        for j, section in enumerate(text["sections"], 1):
            yield f"{i}.{j}", text["title"], section


def validate(plan, data):
    valid_refs = {ref for ref, _, _ in passages(data)}
    require(isinstance(plan, list) and plan, "The plan must be a nonempty array.")
    graph = {}
    nodes = {}
    for n in plan:
        require(isinstance(n, dict), "Each plan entry must be an object.")
        key = n.get("id")
        require(nonempty(key) and re.fullmatch("[a-z][a-z0-9-]*", key), f"Invalid ID {key!r}")
        require(key not in graph and key not in {"original", "topics"}, f"Duplicate or reserved ID {key}")
        require(nonempty(n.get("title")) and nonempty(n.get("body")), f"Missing title or body on {key}")
        body = n["body"]
        require(not re.search(r"[\r\n]", body), f"Use one paragraph on {key}")
        refs = n.get("sources")
        require(isinstance(refs, list) and refs, f"Missing foot links on {key}")
        for ref in refs:
            require(isinstance(ref, str) and ref in valid_refs, f"Unknown source {ref!r} on {key}")
        parts, links, start = [], [], 0
        for m in LINK.finditer(body):
            label, dest = m.groups()
            require(label.strip(), f"Empty link on {key}")
            parts.extend([body[start:m.start()], {"label": label, "to": dest}])
            links.append(dest)
            start = m.end()
        parts.append(body[start:])
        require(not any(re.search(r"[\[\]]", s) for s in parts if isinstance(s, str)),
                f"Malformed link on {key}. Use [phrase](id).")
        graph[key] = set(links)
        nodes[key] = {"title": n["title"], "parts": parts, "sources": list(dict.fromkeys(refs))}
    require("home" in graph, "Missing home conclusion.")
    missing = set().union(*graph.values()) - graph.keys()
    require(not missing, f"Broken links to {sorted(missing)}")
    order = list(TopologicalSorter(graph).static_order())
    reachable = {"home"}
    for key in reversed(order):
        if key in reachable:
            reachable.update(graph[key])
    extra = graph.keys() - reachable
    require(not extra, f"Unreachable paragraphs {sorted(extra)}")
    return nodes


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("input", type=Path)
    cli.add_argument("plan", nargs="?", type=Path, help="JSON plan file or - for standard input")
    cli.add_argument("output", nargs="?", type=Path)
    args = cli.parse_args()
    if bool(args.plan) != bool(args.output):
        cli.error("Supply input.json alone, or input.json plan.json output.html")
    try:
        data = read_inputs(args.input)
        if not args.plan:
            for ref, title, text in passages(data):
                print(f"[{ref}] {title} | {text.strip()}")
            return
        plan = json.load(sys.stdin.buffer) if args.plan == Path("-") else load(args.plan)
        data["nodes"] = validate(plan, data)
        payload = json.dumps(data, ensure_ascii=True, separators=(",", ":")).replace("<", r"\u003c")
        html = TEMPLATE.read_text(encoding="utf-8").replace("__READER_DATA__", payload)
        require(args.output.suffix.lower() == ".html", "Choose an .html output.")
        with args.output.open("x", encoding="utf-8") as output:
            output.write(html)
        print(f"{args.output} · {len(data['nodes'])} paragraphs · {len(data['texts'])} original texts")
    except (OSError, TypeError, ValueError) as error:
        cli.error(str(error))


if __name__ == "__main__":
    main()
