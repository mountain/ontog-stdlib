# OntoG Standard Library

[简体中文](README.zh-CN.md) · [Language draft](https://github.com/mountain/ontog-spec) · [Engine and demos](https://github.com/mountain/ontog) · [MIT license](LICENSE)

[**lang**](packages/lang/README.md) is the first foundation package. It gives other packages names for the concepts they use. Start with the nine [source files](packages/lang/src/) or try the [consumer fixture](packages/lang/tests/consumer/).

## How the foundation grows

`lang` has no package dependencies. Each other foundation package explicitly imports the concepts it uses from `lang`. There is no implicit prelude. A package may also depend on another foundation package. Keep the dependency graph acyclic.

| Planned work | Examples of concepts from `lang` | A question for the package |
| --- | --- | --- |
| Basic types | `kind`, `domain`, `equality` | When do two integer spellings denote one value? |
| Sets | `member`, `occurrence`, `identity` | Which duplicates disappear under membership? |
| Logic | `premise`, `inference`, `conclusion` | What follows when a premise is withdrawn? |
| `io` | `reader`, `writer`, `event` | How does a read distinguish empty input from end of stream? |
| `codecs` | `representation`, `function`, `equivalence` | Which distinctions survive a round trip? |
| `datetime` | `identity`, `context`, `representation` | When do two timestamps denote the same instant? |

Only `lang` is installed by the instructions below. The table identifies future work. Specify each behavior in its owning package with an example and a counterexample. When several packages share a rule, review its assumptions before moving it into `lang`. Keep observations that depend on place or time outside the shared definitions. For instance, a calendar rule can be defined exactly while local changes of civil time need a dated source.

From the repository root with Python 3.9 or newer, run

~~~sh
python3 -B packages/lang/tests/check.py
python3 -B packages/lang/build.py build/packages/lang/data
~~~

## Admission criteria

A package should let another author reuse a relation and understand what an output means. Document the following in the package README and supporting material.

- **Scope and upkeep.** State which concepts, languages, regions and dates the package covers, what it omits, who maintains it and when to revisit the data. Distinguish observed facts, editorial wording and synthetic values.
- **Sources and rights.** Identify the source, edition or retrieval date, transformations, attribution and redistribution terms for each contribution. Include the necessary notices. Keep restricted material and identifiable personal records out of the public library.
- **Identity and dependencies.** List public names, stable identifiers, roles, units and imported definitions. Preserve distinct identities even when labels coincide. Explain any change to a public name or meaning and how callers can migrate.
- **Sampling and changes.** State what constitutes one choice. Explain repeated rows, grouping keys and ordering. Reordering candidates can change seeded output even when the probabilities stay the same. Record changes to weights, order or bindings with the affected tests.
- **Evidence.** Include reproducible checks for the operations the package supports. Cover valid and invalid inputs, ambiguity, shared bindings and, where applicable, exact reverse matches and sampling probabilities. Record the engine and language draft used.

The checks depend on the domain. A résumé package might verify that a city belongs to the selected province. A weather brief might check that high and low temperatures refer to the same day and unit. A geometry package might verify that a question, its solution and an SVG diagram use the same point identities.

## Directory conventions

Use `packages/<namespace>/` for a package. A namespace may contain several slash-separated segments. Only the installed `data/` directory is mounted. For a package authored in `src/*.ontog`, build this directory in a fresh deployment tree. Keep generated files out of version control. The following paths illustrate a possible layout for `geo/cn`.

| Path relative to `packages/geo/cn/` | Purpose |
| --- | --- |
| `README.md`, `README.zh-CN.md` | English and Chinese package documentation |
| `sources/` | Provenance, notices and transformation notes |
| `tests/` | Test inputs, expected results and replay instructions |
| `data/imports.schemeta` | Optional bindings from local aliases to fully qualified definitions |
| `data/labels/province.vocabulary` | Definition named `geo/cn/province.vocabulary` |
| `data/zhejiang-city.vocabulary` | Definition named `geo/cn/zhejiang-city.vocabulary` |

Keep the full instance name in the filename. You can move the city table to `data/cities/zhejiang-city.vocabulary` without changing its name. The shorter path `data/zhejiang/city.vocabulary` defines `geo/cn/city.vocabulary`. Within one package, each `instance.kind` filename must be unique across all subdirectories. Keep `imports.schemeta` at the root of `data/`. See [names and mounts](https://github.com/mountain/ontog-spec/blob/main/spec/names.md).

The deployment owner supplies `mounts.schemeta` outside the packages. For this layout, a deployment rooted at the repository could bind `geo/cn` to `packages/geo/cn/data`. A consuming package imports `geo/cn/province.vocabulary` under a local name such as `province`. Moving the data directory then changes only the mount record.

A deployment can pin each namespace in `libraries.schemeta`. See [library references](https://github.com/mountain/ontog-spec/blob/main/spec/libraries.md).
