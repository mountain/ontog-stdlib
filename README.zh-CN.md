# OntoG 标准库

[English](README.md) · [语言规范草案](https://github.com/mountain/ontog-spec) · [引擎与示例](https://github.com/mountain/ontog) · [MIT 许可](LICENSE)

[**lang**](packages/lang/README.zh-CN.md) 是标准库的第一个基础包，为其他包提供共用的概念名称。可以从[九份源码](packages/lang/src/)读起，也可以先看[下游引用示例](packages/lang/tests/consumer/)。

## 基础库如何生长

`lang` 不依赖其他包。其余基础包显式导入自己用到的 `lang` 概念。没有隐式导入。基础包之间也可以按需引用，依赖关系保持无环。

| 后续方向 | 可从 `lang` 导入的概念 | 留给相应库包的问题 |
| --- | --- | --- |
| 基本类型 | `kind`、`domain`、`equality` | 两种整数写法在什么条件下表示同一个值？ |
| 集合 | `member`、`occurrence`、`identity` | 按成员判断时，哪些重复出现可以合并？ |
| 逻辑 | `premise`、`inference`、`conclusion` | 撤回一项前提后，还能推出什么？ |
| `io` | `reader`、`writer`、`event` | 读取时如何区分空输入与流结束？ |
| `codecs` | `representation`、`function`、`equivalence` | 编解码往返后应当保留哪些区别？ |
| `datetime` | `identity`、`context`、`representation` | 两个时间戳何时指向同一时刻？ |

上表所列各方向仍在规划中。目前只安装 `lang`。具体行为先写在使用它的包里，配上正例和反例。等多个包共用一条规则，再审查其前提，决定是否归入 `lang`。依赖地点或日期的观测事实单独维护。例如历法规则可以精确定义，各地民用时间的变更则要注明资料来源和生效日期。

在仓库根目录用 Python 3.9 或更新版本执行

~~~sh
python3 -B packages/lang/tests/check.py
python3 -B packages/lang/build.py build/packages/lang/data
~~~

## 收录准则

其他作者应能复用库包中的关系，并理解生成结果的含义。请在库包说明及配套资料中交代以下事项。

- **范围与维护。** 说明覆盖的概念、语言、地区和时间范围，列明缺项、维护者及需要复核数据的时机。区分观测事实、编辑撰写的措辞和合成数值。
- **来源与权利。** 逐项注明来源、版本或获取日期、加工方式、署名要求和再分发条件。保留必要的权利声明。公开库不收录限制传播的材料或可识别个人身份的记录。
- **身份与依赖。** 列明公开名称、稳定标识、角色、单位及导入的定义。同名的不同对象仍须保留各自的标识。若变更公开名称或含义，说明影响和迁移方法。
- **抽样与变更。** 说明一次抽样从哪些候选中选择，解释重复记录、分组键及排列顺序。即使概率不变，调换候选次序也可能改变固定种子的输出。权重、次序或绑定有变动时，记录变更及受影响的测试。
- **验证依据。** 针对库包支持的操作提供可复验的测试，涵盖有效和无效输入、歧义及共享绑定。适用时核对精确反查结果与抽样概率。记录使用的引擎版本和语言草案版本。

具体检查取决于领域。简历库可以核对城市是否属于选中的省份。天气简报可以核对最高温与最低温是否对应同一天、采用同一单位。几何题库可以核对题面、解答与 SVG 图中各点的标识是否一致。

## 目录约定

每个库包放在 `packages/<namespace>/` 下。名字空间可由斜杠分隔的多段名称组成。只挂载安装后的 `data/` 目录。以 `src/*.ontog` 编写的包在新的部署目录中生成 `data/`，生成物不纳入版本控制。下表以假设的 `geo/cn` 库包说明布局。

| 相对于 `packages/geo/cn/` 的路径 | 用途 |
| --- | --- |
| `README.md`、`README.zh-CN.md` | 英文及中文库包说明 |
| `sources/` | 来源记录、权利声明和加工说明 |
| `tests/` | 测试输入、预期结果和复验方法 |
| `data/imports.schemeta` | 可选，记录本地别名与定义全名的绑定 |
| `data/labels/province.vocabulary` | 定义全名为 `geo/cn/province.vocabulary` |
| `data/zhejiang-city.vocabulary` | 定义全名为 `geo/cn/zhejiang-city.vocabulary` |

实例名须完整写在文件名里。把城市表移到 `data/cities/zhejiang-city.vocabulary`，全名不变。若写成 `data/zhejiang/city.vocabulary`，定义的全名就是 `geo/cn/city.vocabulary`。同一库包内的 `instance.kind` 文件名必须唯一，分放在不同子目录也不能重名。`imports.schemeta` 须放在 `data/` 的根目录。详见[名字与挂载](https://github.com/mountain/ontog-spec/blob/main/spec/names.zh-CN.md)。

部署方在库包之外提供 `mounts.schemeta`。按上述布局，若以仓库为部署根目录，可将 `geo/cn` 绑定到 `packages/geo/cn/data`。其他库包可以用 `province` 这样的本地名导入 `geo/cn/province.vocabulary`。日后移动数据目录，只需改动挂载记录。

部署方可用 `libraries.schemeta` 锁定各名字空间的版本。详见[库的引用](https://github.com/mountain/ontog-spec/blob/main/spec/libraries.zh-CN.md)。
