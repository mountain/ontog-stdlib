# OntoG Standard Library

[简体中文](README.zh-CN.md) · [Language draft](https://github.com/mountain/ontog-spec) · [Engine and demos](https://github.com/mountain/ontog) · [MIT license](LICENSE)

This repository defines how to contribute and organize reusable OntoG packages. **No packages have been admitted yet.** The directory conventions below follow the working language draft.

## Admission criteria

A package should let another author reuse a relation and understand what an output means. Document the following in the package README and supporting material.

- **Scope and upkeep.** State which concepts, languages, regions and dates the package covers, what it omits, who maintains it and when to revisit the data. Distinguish observed facts, editorial wording and synthetic values.
- **Sources and rights.** Identify the source, edition or retrieval date, transformations, attribution and redistribution terms for each contribution. Include the necessary notices. Keep restricted material and identifiable personal records out of the public library.
- **Identity and dependencies.** List public names, stable identifiers, roles, units and imported definitions. Preserve distinct identities even when labels coincide. Explain any change to a public name or meaning and how callers can migrate.
- **Sampling and changes.** State what constitutes one choice. Explain repeated rows, grouping keys and ordering. Reordering candidates can change seeded output even when the probabilities stay the same. Record changes to weights, order or bindings with the affected tests.
- **Evidence.** Include reproducible checks for the operations the package supports. Cover valid and invalid inputs, ambiguity, shared bindings and, where applicable, exact reverse matches and sampling probabilities. Record the engine and language draft used.

The checks depend on the domain. A résumé package might verify that a city belongs to the selected province. A weather brief might check that high and low temperatures refer to the same day and unit. A geometry package might verify that a question, its solution and an SVG diagram use the same point identities.

## Directory conventions

Use `packages/<namespace>/` for a package. A namespace may contain several slash-separated segments. Only its `data/` directory is mounted. The following paths illustrate a possible layout for `geo/cn`.

| Path relative to `packages/geo/cn/` | Purpose |
| --- | --- |
| `README.md`, `README.zh-CN.md` | English and Chinese package documentation |
| `sources/` | Provenance, notices and transformation notes |
| `tests/` | Test inputs, expected results and replay instructions |
| `data/imports.schemeta` | Optional bindings from local aliases to fully qualified definitions |
| `data/labels/province.vocabulary` | Definition named `geo/cn/province.vocabulary` |
| `data/zhejiang-city.vocabulary` | Definition named `geo/cn/zhejiang-city.vocabulary` |

Ordinary folders such as `labels/` organize files without changing their names. Prefer the flat spelling above for distribution. A top-level directory named `@` in a mount is a compatibility layout. For example, `data/@/zhejiang/city.vocabulary` denotes the same definition as the last row. Keep only one spelling. POSIX permits a directory called `@` but its portable filename character set excludes that character. See [names and mounts](https://github.com/mountain/ontog-spec/blob/main/spec/names.md).

The deployment owner supplies `mounts.schemeta` outside the packages. For this layout, a deployment rooted at the repository could bind `geo/cn` to `packages/geo/cn/data`. A consuming package imports `geo/cn/province.vocabulary` under a local name such as `province`. Moving the data directory then changes only the mount record.

A deployment can pin each namespace in `libraries.schemeta`. See [library references](https://github.com/mountain/ontog-spec/blob/main/spec/libraries.md).
