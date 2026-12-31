# lang · 共有概念

[English](README.md) · [标准库](../../README.zh-CN.md) · [WD1 的库引用](https://github.com/mountain/ontog-spec/blob/main/spec/libraries.zh-CN.md)

**初始词汇表 · 2026-12-31。** 读取器是一种角色。读到流末尾时应当怎样做，由读取协议规定。第一版 `lang` 给这个角色命名并加以描述。将来 `io` 定义读取协议时，可以直接引用这个名字。

## 一个包能导入什么？

108 个公开名称都写成 `lang/<term>.concept`。英文词名标识概念。每个概念只有一条记录，表头是 `{name:zh}｜{description:english}｜{description:chinese}`，三列依次给出中文名称、英文释义和中文释义。以[读取器](src/protocol.ontog)为例。

~~~text
读取器
The role a component takes when it recovers an object from a representation under a reading protocol.
组件按读取协议从表征中还原对象时承担的角色。
~~~

| 源码 | 概念数 | 随词条一起读的例子 |
| --- | ---: | --- |
| [区分](src/distinction.ontog) | 7 | 反转指示的一侧 |
| [本体](src/ontology.ontog) | 9 | 同一座城市兼作起点和终点 |
| [同一性](src/identity.ontog) | 11 | 两座英文同名的城市 Suzhou |
| [结构](src/structure.ontog) | 14 | 三次出现、两个成员 |
| [表征](src/representation.ontog) | 12 | 描述概念记录自身的表头 |
| [机制](src/mechanism.ontog) | 14 | 交换取负和取绝对值的次序 |
| [协议](src/protocol.ontog) | 13 | 判断能否重复一次调用 |
| [逻辑](src/logic.ontog) | 13 | 撤回对默认结论的支持 |
| [核验](src/verification.ontog) | 15 | 去重后保留了哪些性质 |

`lang` 没有外部包依赖。[本地解释表](profile/parts.schemeta)让 `concept` 和 `schemeta` 都按事实读取。查一个概念，保留它的唯一记录，不消耗随机选择。解释表是安装所需的元数据。源码中另有 35 个示例定义，包括虚构的医院和有重复项的城市词表，均留在源码里。例如 `AAB` 按成员判断时可以合并两个 A，按位置等概率抽样时 A 的概率仍为 2/3。安装概念包不改变这两种解释。

## 沿着一次导入读下去

下游包的 [imports.schemeta](tests/consumer/imports.schemeta) 绑定两个本地名称。

~~~text
{name:local}｜{name:source}

input-reader
lang/reader.concept

output-writer
lang/writer.concept
~~~

再看 [transfer.schema](tests/consumer/transfer.schema)。其中 `input-reader` 承担 `source` 角色，`output-writer` 承担 `destination` 角色。测试程序显式查导入表，取出两个概念名，还原 [transfer.relation](tests/consumer/transfer.relation) 的表头。

~~~text
{reader:source}｜{writer:destination}

stdin
stdout
~~~

这里的记录按事实读取。WD1 将字段值保留为字串。模式与关系之间的对应由测试程序核对。示例不会打开任何流。两个定义的实例名都是 `transfer`，引用时须写明种类。是否阻塞、一次只读到部分数据怎么办、如何结束和报错，都留给后续协议。

## 安装与检查

在仓库根目录使用 Python 3.9 或更新版本，指定一个尚不存在的输出目录。构建脚本读取本包采用的四空格缩进字面量块，将概念记录逐一写成 WD1 文件，并复制本地解释表。九份源码放在一起维护。源码沿用 v0.0.2 研究稿的布局，WD1 部署文件仍使用 `.schemeta` 后缀。

~~~sh
python3 -B packages/lang/tests/check.py
python3 -B packages/lang/build.py build/packages/lang/data
~~~

若部署目录为 `build/`，在 `build/mounts.schemeta` 中写入下列内容，再为每个使用方各加一条挂载记录。使用方可以沿用上面的导入。只挂载安装后的文件。

~~~text
{namespace:space}｜{directory:root}

lang
packages/lang/data
~~~

检查程序逐条比对 108 项记录与导出清单，核对九组示例的模式，复算部分示例结果，并检查下游绑定。如有 Rust 版 WD1 适配器，还可以执行

~~~sh
python3 -B packages/lang/tests/check.py --adapter /path/to/ontog-wd1
~~~

这一步在临时目录中加载部署，解析两个别名并读取其记录，另检查未导入的名称、歧义名称、只在示例中存在的名称以及缺失依赖能否被拒绝。接口依据 [ontog-wd1](https://github.com/mountain/ontog/tree/310af6dc88d11c0660a43dc37f51b7f54d336718/wd1)。

## 来源与演进

九份源码和原始示例检查取自 OntoG 贡献者的 `ontog-spec` 词汇审阅稿第一版，路径为 `research/vocabulary`，修订号为 `081c88b5ca8e846e4f5d9400147f35b003150cbd`，沿用 [MIT 许可](../../LICENSE)。首批源码逐字节保留审阅稿。检查程序已适配库包布局。词条是编写的释义，不增加关键字或可执行操作。

今后在这里维护共有词汇。使用方若需要更细的区别，应当给出迫使我们作此区分的例子。改名或改变含义时，说明对原有引用的影响和迁移办法。例如逻辑组已有“前提”一词，哪些规则可以使用某项前提、撤回后有哪些影响，仍要由逻辑包规定和验证。
