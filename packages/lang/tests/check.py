#!/usr/bin/env python3
"""Check lang sources, examples and a downstream WD1 deployment."""
import argparse
import os
import re
import shutil
import subprocess
import sys
import tempfile
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from build import PACKAGE, NAME, CONCEPT, check, definitions, install

GROUPS = {
    "distinction": "distinction indication observation form mark crossing calling",
    "ontology": "entity object concept kind instance relation role property attribute",
    "identity": "identity equality equivalence difference context invariant continuity "
                "substitutability sufficiency quotient basis",
    "structure": "element member collection set list map stack tuple struct field domain "
                 "interval progression occurrence",
    "representation": "representation description schema definition record vocabulary "
                      "template variable binding expression reference namespace",
    "mechanism": "operation function transformation composition application substitution "
                 "evaluation solution constraint projection intersection walk compose fold",
    "protocol": "protocol action event state transition trace history precondition "
                "postcondition effect resource reader writer",
    "logic": "proposition predicate fact condition rule world possibility necessity "
             "default preference exception scope dependency",
    "verification": "claim assumption premise conclusion axiom theorem law obligation "
                    "inference derivation proof witness counterexample verification provenance",
}
SLOT = re.compile(rf"\{{({NAME}(?:\.{NAME})?):([a-zA-Z0-9_-]+)\}}")


def balanced(s, where):
    stack = []
    for i, char in enumerate(s):
        if char in "{[":
            stack.append((i, char))
        elif char in "}]":
            check(stack, where, f"stray {char} at column {i+1}")
            start, opening = stack.pop()
            check(opening+char in ("{}", "[]"), where, "mismatched delimiters")
            field = s[start+1:i]
            check(field.strip() and not field.startswith(":") and not field.endswith(":"),
                  where, f"missing name or role at column {start+1}")
    check(not stack, where, "unclosed template slot")


def audit(root):
    expected = {group+".ontog" for group in GROUPS}
    actual = {p.name for p in root.glob("*.ontog")}
    check(actual == expected, root, f"missing {sorted(expected-actual)}, unexpected {sorted(actual-expected)}")
    defined, refs, records, total = {}, [], 0, 0
    tables = {}
    for group, names in GROUPS.items():
        path = root / (group + ".ontog")
        want = {word+".concept" for word in names.split()}
        found, schemas, relations = set(), [], {}
        for start, name, kind, (at, header), rows in definitions(path):
            check(name not in defined, start, f"duplicate {name}, first at {defined.get(name)}")
            defined[name] = start
            tables[name] = (header, [tuple(x for _, x in row) for row in rows])
            cols = []
            for text in header.split("｜"):
                slot = SLOT.fullmatch(text)
                check(slot, at, f"invalid field {text!r}")
                cols.append(slot.groups())
            check(len({role for _, role in cols}) == len(cols), at, "duplicate role")
            if kind == "concept":
                check(header == CONCEPT and len(rows) == 1, start, "expected one bilingual concept row")
                found.add(name)
            elif kind == "schema":
                check(len(rows) == 1 and all(ty == "concept" for ty, _ in cols), start,
                      "a review schema needs one record and only concept columns")
                schemas.append((start, name.removesuffix(".schema")+".relation", cols, rows[0]))
            elif kind == "relation":
                relations[name] = (at, cols)
            for row in rows:
                check(len(row) == len(cols), row[0][0], f"{name} expects {len(cols)} fields, saw {len(row)}")
                for (ty, role), (loc, value) in zip(cols, row):
                    if ty == "concept":
                        refs.append((loc, value))
                    if ty in {"template", "port", "text", "bytes"}:
                        balanced(value, loc)
                records += 1
        check(found == want, path.name, f"missing {sorted(want-found)}, unexpected {sorted(found-want)}")
        check(len(schemas) == 1, path.name, f"expected one schema, saw {len(schemas)}")
        start, name, roles, fields = schemas[0]
        check(name in relations, start, f"missing {name} in this file")
        at, columns = relations[name]
        required = [(value.removesuffix(".concept"), role)
                    for (_, role), (_, value) in zip(roles, fields)]
        expected_header = "｜".join(f"{{{ty}:{role}}}" for ty, role in required)
        check(columns == required, at, f"header for {name} should match {start} as {expected_header}")
        total += len(found)
    for at, ref in refs:
        check(ref.endswith(".concept") and ref in defined, at, f"unresolved concept {ref!r}")
    check(total == 108, root, f"expected 108 concepts, saw {total}")
    check(len(tables) == 143, root, "unexpected change to review examples")
    examples(tables)
    external = sum(at.split(":")[0] != defined[ref].split(":")[0] for at, ref in refs)
    print(f"{len(actual)} files, {total} concepts, {len(defined)} definitions, {records} records, "
          f"{len(refs)} concept references ({external} across files).")

    return {k: v for k, v in tables.items() if k.endswith(".concept")}


def examples(tables):
    """Check the claims made in the examples, using only this review profile."""
    def rows(name):
        check(name in tables, name, "missing definition")
        return tables[name][1]

    def one(name):
        record, = rows(name)
        return record

    def expect(name, actual, expected):
        check(actual == expected, name, f"got {actual!r}, expected {expected!r}")

    # The catalogue, including its own description, and the common concept header.
    entries = rows("schemata.relation")
    expect("schemata.relation", sorted(v for _, v in entries),
           sorted(k for k in tables if k.endswith(".schema")))
    fields = rows("concept-fields.relation")
    expect("whole", set(k for k, _, _ in fields), {"concept"})
    expect("concept-fields", "｜".join(f"{{{k}:{role}}}" for _, k, role in fields), CONCEPT)
    for name, (_, records) in tables.items():
        for row in records:
            for value in row:
                if re.fullmatch(rf"{NAME}\.{NAME}", value):
                    check(value in tables, name, f"unresolved local ID {value}")

    journey = one("journey.relation")
    expect("classification", set(rows("classification.relation")),
           {(v, "city", k) for v, k in zip(journey, ("origin", "stop", "destination"))})
    for role, boundary, side, point, value in rows("observations.relation"):
        expect(role, side, {"b":"inside", "c":"outside"}[role])
        inside = point == boundary+".city"
        expect("observations", value, "yes" if inside == (side == "inside") else "no")
    for left, right, within, first, second in rows("comparisons.relation"):
        def reading(city):
            if within == "english-name":
                return one(city)[0]
            expect("comparisons", within, "capital-english-name")
            return {"jiangsu":"Nanjing", "anhui":"Hefei"}[city.split("-")[0]]
        expect(within, (first, second), (reading(left), reading(right)))

    # Occurrence identity, both language labels and the shared slot matter.
    places = rows("occurrences.relation")
    expect("positions", [int(i) for _, i, _ in places], list(range(1, len(places)+1)))
    expect("vocabulary", {source for source, _, _ in places}, {"city.vocabulary"})
    expect("entries", [one(v) for _, _, v in places], rows("city.vocabulary"))
    ids = [v for _, _, v in places]
    expect("members", rows("cities.relation"), [(x,) for x in dict.fromkeys(ids)])
    expect("Hangzhou", Fraction(ids.count("hangzhou.city"), len(ids)), Fraction(2, 3))
    for text in one("arrival.article"):
        expect("arrival", SLOT.findall(text), [("city.vocabulary", "destination")])

    # Compose the declared actions in order and compare the tabulated outcomes.
    def apply(action, x):
        env = {"{magnitude}":abs(x), "{opposite}":"negative" if x > 0 else "positive"}
        magnitude, sign = one(action+".transformation")
        return env[magnitude] * {"negative":-1, "positive":1}[env.get(sign, sign)]
    expect("steps", rows("negate-then-magnitude.transformation"), [("negate",),("magnitude",)])
    for x, a, b, result in rows("calculations.relation"):
        expect("calculation", apply(b, apply(a, int(x))), int(result))

    # Only the two local O4 name rules and their handoff occur here.
    def admitted(policy, word):
        spec = one(policy+".protocol")
        if len(spec) == 2:
            law, key = spec
            expect("name rule", key, "name")
            same = {"reuse":True, "change":False}[law]
            return all((a == b) == same for a,b in zip(word, word[1:]))
        left, op, right = spec
        expect("handoff", op, "then")
        check(left != policy and right != policy and
              all(len(one(k+".protocol")) == 2 for k in (left,right)), policy, "expected atomic inputs")
        return any(admitted(left,word[:i]) and admitted(right,word[i:]) for i in range(len(word)+1))
    for policy, calls, verdict in rows("admissions.relation"):
        for step in calls.split():
            one(step+".transformation")
        expect(policy, verdict, "allow" if admitted(policy,calls.split()) else "reject")
    for scope, fact, claim, status in rows("inferences.relation"):
        expect(scope, claim, "li-gets-easier-cases")
        expect(scope, status, {"by-skill":"supported","by-rotation":"undetermined",
                                "temporary-cover":"undetermined"}[fact])
    for rewrite, test, before, after, verdict in rows("obligations.relation"):
        a,b = rewrite.split("-to-")
        def read(word):
            return {"members":" ".join(sorted(set(word))),
                    "probability-of-A":str(Fraction(word.count("A"), len(word))),
                    "occurrence-count":str(len(word))}[test]
        expect(rewrite, (before, after, verdict),
               (read(a), read(b), "pass" if read(a) == read(b) else "fail"))


def records(path, header):
    """Check the literal field-header fixtures in the staged tree."""
    heading, *body = path.read_text(encoding="utf-8").rstrip("\n").split("\n\n")
    check(heading == header, path, f"expected {header}")
    rows = [tuple(block.split("\n")) for block in body]
    check(all(len(row) == 1 + header.count("｜") for row in rows), path, "wrong width")
    return rows


def imported_concepts(root):
    """Resolve only the direct concept imports in this fixture."""
    mounts = dict(records(root / "mounts.schemeta", "{namespace:space}｜{directory:root}"))
    imports = root / mounts["consumer"] / "imports.schemeta"
    resolved = {}
    for alias, target in records(imports, "{name:local}｜{name:source}"):
        space, name = target.split("/")
        check(alias not in resolved, imports, f"duplicate alias {alias}")
        check(space in mounts, imports, f"missing mount {space}")
        path = root / mounts[space] / name
        check(path.is_file() and name.endswith(".concept"), imports, f"missing concept {target}")
        check(len(records(path, CONCEPT)) == 1, path, "expected a single concept")
        resolved[alias] = target
    return resolved


def deployment(root, concepts, adapter):
    data = root / "packages/lang/data"
    install(data)
    check({p.name for p in data.iterdir()} == set(concepts) | {"parts.schemeta"},
          data, "unexpected exports or dependencies")
    for name, (header, rows) in concepts.items():
        check(records(data / name, header) == rows, name, "changed record")
    parts = "{relation:whole}｜{relation:part}"
    check(records(data / "parts.schemeta", parts) == [("schemeta", "facts"), ("concept", "facts")],
          data, "expected a facts reading without choices")

    consumer = root / "consumer"
    shutil.copytree(HERE / "consumer", consumer)
    mounts = root / "mounts.schemeta"
    mounts.write_text("{namespace:space}｜{directory:root}\n\nlang\npackages/lang/data\n\n"
                      "consumer\nconsumer\n", encoding="utf-8")
    imports = consumer / "imports.schemeta"
    aliases = imported_concepts(root)
    check(aliases == {"input-reader": "lang/reader.concept", "output-writer": "lang/writer.concept"},
          imports, "changed aliases")
    check(records(consumer / "parts.schemeta", parts) ==
          [("schemeta", "facts"), ("schema", "facts"), ("relation", "facts")],
          consumer, "unexpected consumer readings")
    # Resolve the two literal cells explicitly. The engine assigns no meaning to a role name.
    [(source, destination)] = records(consumer / "transfer.schema", "{concept:source}｜{concept:destination}")
    left, right = [aliases[x].split("/")[1].split(".")[0] for x in (source, destination)]
    header = f"{{{left}:source}}｜{{{right}:destination}}"
    check(records(consumer / "transfer.relation", header) == [("stdin", "stdout")],
          consumer, "unexpected transfer")
    print(f"{len(concepts)} concept records agree. Both import aliases match the transfer schema.")

    if adapter:
        exercise_adapter(root, adapter, aliases, concepts)
    mounts.write_text("{namespace:space}｜{directory:root}\n\nconsumer\nconsumer\n", encoding="utf-8")
    try:
        imported_concepts(root)
    except ValueError as error:
        check("missing mount lang" in str(error), imports, str(error))
    else:
        raise ValueError("consumer still resolves its aliases without lang")
    print("Removing the lang mount breaks the imports as expected.")
    if adapter:
        run(root, adapter, "list", succeeds=False)
        print("WD1 adapter passed lookups, facts, scope, ambiguity and missing dependency checks.")


def run(root, adapter, *args, succeeds=True):
    result = subprocess.run([adapter, *args], capture_output=True, encoding="utf-8",
                            env=dict(os.environ, ONTOG_ROOT=str(root)), timeout=30)
    check((result.returncode == 0) if succeeds else (result.returncode > 0),
          args, result.stderr or "unexpected adapter exit status")
    return result.stdout.strip()


def exercise_adapter(root, adapter, aliases, concepts):
    from functools import partial
    wd1 = partial(run, root, adapter)
    wd1("list")
    for alias, target in aliases.items():
        check(wd1("where", "consumer", alias).splitlines()[0] == target, alias, "wrong target")
        [values] = concepts[target.split("/")[1]][1]
        check(wd1("run", "consumer", alias) == "\n".join(values), alias, "wrong record")
    wd1("where", "consumer", "reader", succeeds=False)
    wd1("where", "consumer", "transfer", succeeds=False)
    wd1("where", "lang", "hangzhou.city", succeeds=False)
    for name, value in (("transfer.schema", "input-reader\noutput-writer"),
                        ("transfer.relation", "stdin\nstdout")):
        check(wd1("run", "consumer", name) == value, name, "wrong consumer record")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--adapter", help="also run the ontog-wd1 executable")
    args = parser.parse_args()
    try:
        public = audit(PACKAGE / "src")
        with tempfile.TemporaryDirectory() as directory:
            deployment(Path(directory), public, args.adapter)
        if not args.adapter:
            print("Static checks only. Supply --adapter to run ontog-wd1.")
    except (ValueError, KeyError, IndexError, OSError, subprocess.TimeoutExpired) as e:
        parser.error(str(e))
