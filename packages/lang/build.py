#!/usr/bin/env python3
"""Install the bilingual concept records from lang into a fresh WD1 data directory."""
import argparse
from pathlib import Path
import re
from shutil import copyfile

PACKAGE = Path(__file__).resolve().parent
NAME = r"[a-z0-9]+(?:-[a-z0-9]+)*"
OPEN = re.compile(rf"({NAME}\.({NAME}))[ \t]+\{{")
CONCEPT = "{name:zh}｜{description:english}｜{description:chinese}"


def check(condition, where, reason):
    if not condition:
        raise ValueError(f"{where}: {reason}")


def definitions(path):
    """The literal blocks in this package use four spaces and one-line fields."""
    active = None
    for n, raw in enumerate(path.read_text(encoding="utf-8-sig").split("\n"), 1):
        at = f"{path.name}:{n}"
        if re.match(r"[ \t]*#[ \t]", raw):
            continue
        if not active:
            if not raw.strip():
                continue
            active = OPEN.fullmatch(raw)
            check(active, at, "expected instance.kind {")
            start, blocks = at, [[]]
        elif raw == "}":
            if not blocks[-1]:
                blocks.pop()
            check(blocks and len(blocks[0]) == 1, start, "expected a one-line header and blank separator")
            yield start, *active.groups(), blocks[0][0], blocks[1:]
            active = None
        elif not raw.strip():
            if blocks[-1]:
                blocks.append([])
        else:
            check(raw.startswith("    "), at, "expected four-space indentation")
            value = raw[4:]
            check(not OPEN.fullmatch(value), at, "unexpected nested definition")
            blocks[-1].append((at, value))
    if active:
        raise ValueError(f"{start}: missing closing brace")


def exports(source):
    entries = {}
    for path in sorted(source.glob("*.ontog")):
        for at, name, kind, (_, header), rows in definitions(path):
            if kind != "concept":
                continue
            check(name not in entries, at, f"duplicate {name}")
            check(header == CONCEPT and len(rows) == 1 and len(rows[0]) == 3,
                  at, "expected one bilingual concept record")
            fields = [value for _, value in rows[0]]
            check(all(v == v.strip() and not v.startswith(("#", "\\")) for v in fields),
                  at, "expected unescaped literal fields without surrounding whitespace")
            entries[name] = header + "\n\n" + "\n".join(fields) + "\n"
    check(entries, source, "no concepts found")
    return entries


def install(destination):
    entries = exports(PACKAGE / "src")
    destination.mkdir(parents=True, exist_ok=False)
    copyfile(PACKAGE / "profile/parts.schemeta", destination / "parts.schemeta")
    for name, content in entries.items():
        (destination / name).write_bytes(content.encode("utf-8"))
    return len(entries)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destination", type=Path, help="new packages/lang/data directory")
    try:
        dest = parser.parse_args().destination
        print(f"Installed {install(dest)} concepts in {dest}")
    except (OSError, ValueError) as error:
        parser.error(str(error))
