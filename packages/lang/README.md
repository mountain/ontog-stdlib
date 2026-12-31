# lang · Shared concepts

[简体中文](README.zh-CN.md) · [Standard library](../../README.md) · [WD1 imports](https://github.com/mountain/ontog-spec/blob/main/spec/libraries.md)

**Initial vocabulary · 2026-12-31.** A reader is a role. What happens when it reaches the end of a stream belongs to the reading protocol. The first version of `lang` gives the role a name and a description. A package such as `io` can use that name while it develops the protocol.

## What can a package import?

Each of the 108 public names has the form `lang/<term>.concept`. The English term identifies the concept. Its single record has the header `{name:zh}｜{description:english}｜{description:chinese}`. The fields give a Chinese label and two descriptions. As an example, here is the record for [reader](src/protocol.ontog).

~~~text
读取器
The role a component takes when it recovers an object from a representation under a reading protocol.
组件按读取协议从表征中还原对象时承担的角色。
~~~

| Source | Concepts | Example to read alongside the terms |
| --- | ---: | --- |
| [Distinction](src/distinction.ontog) | 7 | Reverse the indicated side |
| [Ontology](src/ontology.ontog) | 9 | One city as both origin and destination |
| [Identity](src/identity.ontog) | 11 | Two cities called Suzhou |
| [Structure](src/structure.ontog) | 14 | Three occurrences, two members |
| [Representation](src/representation.ontog) | 12 | Describe the concept header itself |
| [Mechanism](src/mechanism.ontog) | 14 | Negate and take magnitude in either order |
| [Protocol](src/protocol.ontog) | 13 | Decide whether a call may repeat |
| [Logic](src/logic.ontog) | 13 | Withdraw support for a default |
| [Verification](src/verification.ontog) | 15 | Test what survives removal of duplicates |

`lang` imports nothing. The [local reading](profile/parts.schemeta) treats both `concept` and `schemeta` as facts. A lookup retains the single record and consumes no random choice. The reading table is installation metadata. The other 35 source definitions, including the fictional hospital and the repeated city entries, serve as examples only. In the example `AAB`, membership forgets the repeated A while uniform sampling of positions gives A probability 2/3. Installing the concepts does not change either interpretation.

## Follow one import

In a consuming package, [imports.schemeta](tests/consumer/imports.schemeta) binds two local names.

~~~text
{name:local}｜{name:source}

input-reader
lang/reader.concept

output-writer
lang/writer.concept
~~~

Read [transfer.schema](tests/consumer/transfer.schema) next. It pairs `input-reader` with the role `source` and `output-writer` with `destination`. The test looks up each cell through the import table and uses the two concept names to reconstruct the header of [transfer.relation](tests/consumer/transfer.relation).

~~~text
{reader:source}｜{writer:destination}

stdin
stdout
~~~

The fixture reads these records as facts. WD1 leaves the cells as strings. The test supplies the link between a schema and a relation. No stream opens. The two definitions share the instance name `transfer`, so a caller must specify the kind. The example leaves blocking, partial reads, termination and error handling open.

## Install and check

Run from the repository root with Python 3.9+ and a fresh output directory. The build accepts this package's literal, four-space-indented blocks. It writes the concept records as individual WD1 files and copies the local reading. Keep the nine sources together. The snapshot uses the v0.0.2 study layout and WD1 still spells the deployment suffix `.schemeta`.

~~~sh
python3 -B packages/lang/tests/check.py
python3 -B packages/lang/build.py build/packages/lang/data
~~~

For an application rooted at `build/`, put the following in `build/mounts.schemeta` and add a record for each consumer. A consumer can use the imports above. Mount only the installed files.

~~~text
{namespace:space}｜{directory:root}

lang
packages/lang/data
~~~

The check compares all 108 records and the export list, checks the nine example schemas, recomputes selected example results and inspects the consumer bindings. To exercise a Rust WD1 adapter too, run

~~~sh
python3 -B packages/lang/tests/check.py --adapter /path/to/ontog-wd1
~~~

The optional pass loads a temporary deployment, resolves both aliases and reads their rows. It also expects rejection of an unimported name, an ambiguous name, an example-only name and a missing dependency. The adapter interface follows [ontog-wd1](https://github.com/mountain/ontog/tree/310af6dc88d11c0660a43dc37f51b7f54d336718/wd1).

## Source and changes

The nine sources and the original example checks come from OntoG contributors' `ontog-spec` vocabulary review draft 1, `research/vocabulary` at `081c88b5ca8e846e4f5d9400147f35b003150cbd`, under the [MIT license](../../LICENSE). The initial source files preserve the reviewed bytes. The checks were adapted for packaging. The descriptions are editorial. They introduce no keywords or executable operations.

Maintain the shared vocabulary here. When a consumer needs a finer distinction, include the case that requires it. Document the effect on existing imports and provide a migration for a renamed or changed concept. For instance, the logic group already names a premise. A logic package still has to state which rules may use that premise and test the effect of withdrawing it.
