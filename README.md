# eclipse

[![CI](https://github.com/eastyou/eclipse/actions/workflows/ci.yml/badge.svg)](https://github.com/eastyou/eclipse/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.9%2B-brightgreen.svg)](pyproject.toml)

eclipse 是面向小学科学的「日食与月食」知识工具。它内置日食（日全食、日环食、日偏食）与月食（月全食、月偏食）的类型表、成因、发生条件与观测注意事项，并提供四选一练习、知识卡、A4 练习纸与位置关系示意图（SVG）。

安全警告：日食时绝不可用肉眼或普通墨镜直接直视太阳，必须使用专用太阳滤光片（如巴德膜）或投影法观测，否则会严重灼伤眼睛；月食可以用肉眼安全观测。请务必把这条安全警告教给小朋友。

## 特性

- 类型对比：日食与月食五种类型（日全食/日环食/日偏食/月全食/月偏食）的现象与发生条件一览。
- 成因讲解：日食为月球运行到太阳和地球之间挡住太阳光，月食为地球运行到太阳和月球之间、地球影子落在月球上。
- 条件与观测：新月前后/满月前后、三者成直线的发生条件；日食与月食各自的安全观测方法。
- 四选一练习：类型判断、成因、条件、观测四类题目随机出题，同一随机种子结果可复现。
- 知识卡与练习纸：可导出知识卡 HTML、A4 练习纸 HTML（可选答案页）。
- SVG 示意图：太阳、地球、月球三圆与影子锥的位置关系示意，可直接导出为 HTML。
- 零第三方依赖：仅用 Python 标准库，兼容 Python 3.9 及以上。

## 安装

本工具零第三方依赖，克隆仓库后即可直接运行：

```bash
python3 -m eclipse --help
```

也可以安装到环境中（可选）：

```bash
pip install .
```

## 使用

查看类型对比表：

```bash
python3 -m eclipse types
```

真实输出：

```
日食与月食类型对比表

【日食】
----------------------------------------------
日全食   | 月球完全遮住太阳，天空变暗，可看到日冕
        | 条件：月球运行到太阳和地球之间，三者大致成一直线，观察者在月球本影范围内
日环食   | 月球遮住太阳中心，太阳四周露出明亮的光环
        | 条件：月球距地球较远、影子较短时，观察者在月球伪本影范围内
日偏食   | 月球只遮住太阳的一部分
        | 条件：观察者位于月球半影范围内，只能看到太阳被部分遮挡

【月食】
----------------------------------------------
月全食   | 月球完全进入地球本影，月面变暗，常呈暗红色（红月亮）
        | 条件：地球运行到太阳和月球之间，月球全部进入地球的影子
月偏食   | 月球只有一部分进入地球本影，部分月面变暗
        | 条件：月球部分进入地球的影子，其余部分仍处于半影中
```

查看成因：

```bash
python3 -m eclipse cause --type 日食
```

真实输出：

```
【日食的成因】
位置关系：月球运行到太阳和地球之间，三者大致成一直线。影子原理：月球挡住太阳光，太阳光无法照到地球上部分地方，这些地方看不到太阳。

示意图说明：太阳、地球、月球三圆位置与影子锥，可用 demo 命令查看 SVG 示意图。
安全提示：观测日食绝不能直视太阳，详见 observe 命令。
```

查看发生条件：

```bash
python3 -m eclipse condition --type 月食
```

真实输出：

```
【月食的发生条件】
时间条件：一般发生在满月前后（农历十五前后）。位置条件：太阳、月球、地球三者大致成一条直线。可见范围：处于夜半球且能看到月球的地区都可以看到月食。
```

查看观测注意事项：

```bash
python3 -m eclipse observe --type 日食
```

真实输出：

```
【观测日食的注意事项】
安全警告：绝不可用肉眼或普通墨镜直接直视太阳，否则会严重灼伤眼睛！正确方法：使用专用太阳滤光片（如巴德膜），或用小孔成像、投影法间接观察；严禁用不加滤镜的望远镜直接看太阳。
```

四选一练习：

```bash
python3 -m eclipse quiz --count 3 --seed 1
```

真实输出：

```
【第 1 题】月球只遮住太阳的一部分，这种景象是？
A. 月偏食
B. 日全食
C. 日偏食
D. 日环食
答案：C
解析：观察者在月球半影范围内，只能看到太阳被部分遮挡。

【第 2 题】观测日食时，哪种做法是错误的？
A. 直接用肉眼直视太阳
B. 用小孔成像投影观察
C. 用专用滤光片观察
D. 看日食直播
答案：A
解析：直接直视太阳极不安全，会损伤眼睛。

【第 3 题】月球完全遮住太阳，天空变暗，还能看到太阳周围的日冕，这种景象是？
A. 日偏食
B. 月全食
C. 日全食
D. 日环食
答案：C
解析：月球本影完全盖住太阳，就是日全食。
```

生成知识卡、练习纸与示意图：

```bash
python3 -m eclipse cards -o cards.html
python3 -m eclipse sheet --count 8 --seed 1 --answers -o sheet.html
python3 -m eclipse demo -o demo.html
```

### 参数

| 子命令 | 参数 | 说明 | 默认值 |
| --- | --- | --- | --- |
| types | 无 | 输出日食与月食类型对比表 | - |
| cause / condition / observe | `--type` | 天文现象类型，可选 日食、月食 | 必填 |
| quiz | `--count` | 题目数量，1 到 30 | 10 |
| quiz | `--seed` | 随机种子，0 到 2147483647 | 1 |
| cards | `-o, --output` | 输出 HTML 文件路径；缺省时打印到标准输出 | 无 |
| sheet | `--count` | 题目数量，1 到 30 | 8 |
| sheet | `--seed` | 随机种子，0 到 2147483647 | 1 |
| sheet | `--answers` | 附加答案页 | 关闭 |
| sheet | `-o, --output` | 输出 HTML 文件路径；缺省时打印到标准输出 | 无 |
| demo | `-o, --output` | 输出 HTML 文件路径；缺省时打印到标准输出 | 无 |

### 退出码

| 退出码 | 含义 |
| --- | --- |
| 0 | 执行成功 |
| 2 | 输入非法（未知类型、count/seed 越界、未知子命令、缺少必填参数）或写文件失败 |

## 作为库使用

```python
from eclipse import make_quiz, make_questions, normalize_kind, render_cards

kind = normalize_kind("日食")          # 校验类型，返回 "日食"
items = make_quiz(count=5, seed=1)     # 5 道四选一练习题
questions = make_questions(8, 1)       # 8 道练习纸题目（四类混合）
html = render_cards()                  # 知识卡 HTML 字符串
```

## 开发与测试

项目使用 unittest，仅依赖 Python 标准库。测试文件位于 `tests/test_eclipse.py`，共 118 个测试方法，覆盖知识数据校验、边界输入（0/负数/超范围/空输入/未知名称）、seed 可复现、HTML 可解析、文件写入与全部子命令。

```bash
python -m unittest discover -s tests -v
```

## License

[MIT](LICENSE) © 2026 eastyou
