# -*- coding: utf-8 -*-
"""eclipse 核心知识模块：日食与月食知识数据、输入校验与题目生成。

数据说明：
- 日食：月球运行到太阳和地球之间，三者大致成一直线时，月球挡住太阳光，
  地球上部分地方看不到太阳，分为日全食、日环食、日偏食。
- 月食：地球运行到太阳和月球之间，地球的影子落在月球上，分为月全食、月偏食。
"""

import random
from dataclasses import dataclass
from typing import Dict, List

# 天文现象类型（种类）。
KINDS: List[str] = ["日食", "月食"]

# 练习纸题目分类（四类混合）。
CATEGORIES: List[str] = ["类型判断", "成因排序", "条件选择", "观测安全判断"]


@dataclass(frozen=True)
class EclipseType:
    """一种日食或月食类型。"""

    name: str
    kind: str  # 日食 / 月食
    phenomenon: str
    condition: str


@dataclass(frozen=True)
class QuizItem:
    """四选一单选题（quiz 命令）。"""

    question: str
    options: List[str]
    answer: int  # 正确答案在 options 中的下标（0..3）
    explain: str


@dataclass(frozen=True)
class Question:
    """练习纸题目（sheet 命令）。"""

    category: str
    question: str
    options: List[str]
    answer: int  # 正确答案在 options 中的下标（0..3）
    explain: str


# 日食与月食类型表（名称互不重复，字段均非空，模块加载时校验）。
TYPES: List[EclipseType] = [
    EclipseType(
        name="日全食",
        kind="日食",
        phenomenon="月球完全遮住太阳，天空变暗，可看到日冕",
        condition="月球运行到太阳和地球之间，三者大致成一直线，观察者在月球本影范围内",
    ),
    EclipseType(
        name="日环食",
        kind="日食",
        phenomenon="月球遮住太阳中心，太阳四周露出明亮的光环",
        condition="月球距地球较远、影子较短时，观察者在月球伪本影范围内",
    ),
    EclipseType(
        name="日偏食",
        kind="日食",
        phenomenon="月球只遮住太阳的一部分",
        condition="观察者位于月球半影范围内，只能看到太阳被部分遮挡",
    ),
    EclipseType(
        name="月全食",
        kind="月食",
        phenomenon="月球完全进入地球本影，月面变暗，常呈暗红色（红月亮）",
        condition="地球运行到太阳和月球之间，月球全部进入地球的影子",
    ),
    EclipseType(
        name="月偏食",
        kind="月食",
        phenomenon="月球只有一部分进入地球本影，部分月面变暗",
        condition="月球部分进入地球的影子，其余部分仍处于半影中",
    ),
]

# 成因（位置关系与影子原理）。
CAUSES: Dict[str, str] = {
    "日食": "位置关系：月球运行到太阳和地球之间，三者大致成一直线。"
           "影子原理：月球挡住太阳光，太阳光无法照到地球上部分地方，"
           "这些地方看不到太阳。",
    "月食": "位置关系：地球运行到太阳和月球之间，三者大致成一直线。"
           "影子原理：地球的影子落在月球上，月球变暗。",
}

# 发生条件与可见范围。
CONDITIONS: Dict[str, str] = {
    "日食": "时间条件：一般发生在新月前后（农历初一前后）。"
           "位置条件：太阳、月球、地球三者大致成一条直线。"
           "可见范围：日全食只在月球本影扫过的狭窄区域可见，"
           "周围地区可见日偏食，月球较远时可见日环食。",
    "月食": "时间条件：一般发生在满月前后（农历十五前后）。"
           "位置条件：太阳、月球、地球三者大致成一条直线。"
           "可见范围：处于夜半球且能看到月球的地区都可以看到月食。",
}

# 观测注意事项。
OBSERVE: Dict[str, str] = {
    "日食": "安全警告：绝不可用肉眼或普通墨镜直接直视太阳，否则会严重灼伤眼睛！"
           "正确方法：使用专用太阳滤光片（如巴德膜），或用小孔成像、投影法间接观察；"
           "严禁用不加滤镜的望远镜直接看太阳。",
    "月食": "月食可以用肉眼安全观测，不需要任何防护设备；"
           "月食过程较长，可以从容观察月球逐渐变暗、变红的过程。",
}


def _validate_module() -> None:
    """模块加载校验：TYPES 名称互不重复、字段非空，字典键完整。"""
    names: List[str] = [t.name for t in TYPES]
    if len(names) != len(set(names)):
        raise ValueError("TYPES 名称存在重复，请检查知识数据")
    for t in TYPES:
        if not t.name or not t.kind or not t.phenomenon or not t.condition:
            raise ValueError("TYPES 存在空字段，请检查知识数据")
        if t.kind not in KINDS:
            raise ValueError("TYPES 存在非法种类：%s" % t.kind)
    for key in KINDS:
        if key not in CAUSES or key not in CONDITIONS or key not in OBSERVE:
            raise ValueError("知识字典缺少键：%s" % key)
        if not CAUSES[key] or not CONDITIONS[key] or not OBSERVE[key]:
            raise ValueError("知识字典存在空内容：%s" % key)


_validate_module()


def normalize_kind(text: str) -> str:
    """校验并规范化天文现象类型，未知类型抛出中文 ValueError 并列出可选值。

    参数 text 为外部输入（命令行 --type），必须为 日食 或 月食。
    """
    if not isinstance(text, str):
        raise ValueError("类型必须是字符串，可选值：%s" % "、".join(KINDS))
    name = text.strip()
    for kind in KINDS:
        if name == kind:
            return kind
    raise ValueError("未知类型：%s，可选值：%s" % (text, "、".join(KINDS)))


def validate_count(count: int) -> int:
    """校验题目数量，必须是 1 到 30 之间的整数（bool 不算数值）。"""
    if isinstance(count, bool) or not isinstance(count, int):
        raise ValueError("count 必须是 1 到 30 之间的整数")
    if count < 1 or count > 30:
        raise ValueError("count 必须是 1 到 30 之间的整数")
    return count


def validate_seed(seed: int) -> int:
    """校验随机种子，必须是 0 到 2**31-1 之间的整数（bool 不算数值）。"""
    if isinstance(seed, bool) or not isinstance(seed, int):
        raise ValueError("seed 必须是 0 到 2147483647 之间的整数")
    if seed < 0 or seed > 2 ** 31 - 1:
        raise ValueError("seed 必须是 0 到 2147483647 之间的整数")
    return seed


# 题目库：每题为四选一，distractors 提供错误选项（至少 3 个，选项互不相同）。
_BANK: List[Dict[str, object]] = [
    # ---------- 类型判断 ----------
    {
        "category": "类型判断",
        "question": "月球运行到太阳和地球之间，三者大致成一直线时，"
                    "地球上部分地方看不到太阳，这种现象是？",
        "answer": "日食",
        "distractors": ["月食", "流星雨", "极光"],
        "explain": "月球在太阳和地球之间挡住太阳光，形成日食。",
    },
    {
        "category": "类型判断",
        "question": "地球运行到太阳和月球之间，地球的影子落在月球上，"
                    "使月球变暗，这种现象是？",
        "answer": "月食",
        "distractors": ["日食", "流星雨", "极光"],
        "explain": "地球在太阳和月球之间挡住太阳光，形成月食。",
    },
    {
        "category": "类型判断",
        "question": "月球完全遮住太阳，天空变暗，还能看到太阳周围的日冕，"
                    "这种景象是？",
        "answer": "日全食",
        "distractors": ["日环食", "日偏食", "月全食"],
        "explain": "月球本影完全盖住太阳，就是日全食。",
    },
    {
        "category": "类型判断",
        "question": "月球遮住太阳的中心，太阳四周露出明亮的光环，这种景象是？",
        "answer": "日环食",
        "distractors": ["日全食", "日偏食", "月食"],
        "explain": "月球较远时遮不住整个太阳，四周露出光环，就是日环食。",
    },
    {
        "category": "类型判断",
        "question": "月球只遮住太阳的一部分，这种景象是？",
        "answer": "日偏食",
        "distractors": ["日全食", "日环食", "月偏食"],
        "explain": "观察者在月球半影范围内，只能看到太阳被部分遮挡。",
    },
    {
        "category": "类型判断",
        "question": "月球全部进入地球的影子，月面变暗、常呈暗红色，这种景象是？",
        "answer": "月全食",
        "distractors": ["月偏食", "日全食", "日环食"],
        "explain": "月球完全进入地球本影，就是月全食。",
    },
    {
        "category": "类型判断",
        "question": "月球只有一部分进入地球的影子，这种景象是？",
        "answer": "月偏食",
        "distractors": ["月全食", "日偏食", "日环食"],
        "explain": "月球部分进入地球本影，就是月偏食。",
    },
    # ---------- 成因排序 ----------
    {
        "category": "成因排序",
        "question": "关于日食的成因顺序，排列正确的是哪一项？",
        "answer": "月球运行到太阳和地球之间 → 月球挡住太阳光 → "
                  "地球上部分地方看不到太阳",
        "distractors": [
            "月球挡住太阳光 → 月球运行到太阳和地球之间 → 地球上部分地方看不到太阳",
            "地球运行到太阳和月球之间 → 地球的影子落在月球上 → 月球变暗",
            "月球运行到地球和太阳之间 → 地球挡住太阳光 → 月球变暗",
        ],
        "explain": "先有月球运行到日地之间，再挡住太阳光，地球上才看不到太阳。",
    },
    {
        "category": "成因排序",
        "question": "关于月食的成因顺序，排列正确的是哪一项？",
        "answer": "地球运行到太阳和月球之间 → 地球的影子落在月球上 → 月球变暗",
        "distractors": [
            "地球的影子落在月球上 → 地球运行到太阳和月球之间 → 月球变暗",
            "月球运行到太阳和地球之间 → 月球挡住太阳光 → 地球上部分地方看不到太阳",
            "地球运行到太阳和地球之间 → 月球挡住太阳光 → 月球变暗",
        ],
        "explain": "先有地球运行到日月之间，地球影子落在月球上，月球才变暗。",
    },
    {
        "category": "成因排序",
        "question": "形成日环食的顺序，排列正确的是哪一项？",
        "answer": "月球距地球较远 → 月球遮住太阳中心 → 四周露出光环",
        "distractors": [
            "月球距地球较近 → 月球完全遮住太阳 → 天空变暗",
            "地球距月球较远 → 地球遮住太阳中心 → 月球变暗",
            "月球距地球较远 → 月球完全遮住太阳 → 天空变暗",
        ],
        "explain": "月球较远时影子较短，遮不住整个太阳，四周露出光环。",
    },
    {
        "category": "成因排序",
        "question": "月食时月面变暗的顺序，排列正确的是哪一项？",
        "answer": "太阳光被地球挡住 → 地球影子落在月球上 → 月球部分或全部变暗",
        "distractors": [
            "太阳光被月球挡住 → 月球影子落在地球上 → 地球变暗",
            "地球影子落在月球上 → 太阳光被地球挡住 → 月球变暗",
            "月球影子落在地球上 → 太阳光被地球挡住 → 地球变暗",
        ],
        "explain": "地球挡住太阳光，影子落到月球上，月球才变暗。",
    },
    # ---------- 条件选择 ----------
    {
        "category": "条件选择",
        "question": "日食一般发生在什么时期？",
        "answer": "新月前后",
        "distractors": ["满月前后", "上弦月前后", "下弦月前后"],
        "explain": "新月时月球在太阳和地球之间，是日食发生的时期。",
    },
    {
        "category": "条件选择",
        "question": "月食一般发生在什么时期？",
        "answer": "满月前后",
        "distractors": ["新月前后", "上弦月前后", "下弦月前后"],
        "explain": "满月时地球在太阳和月球之间，是月食发生的时期。",
    },
    {
        "category": "条件选择",
        "question": "发生日食或月食时，太阳、月球、地球三者的大致位置关系是？",
        "answer": "大致成一条直线",
        "distractors": ["大致成直角", "大致成三角形", "完全没有规律"],
        "explain": "只有三者大致成一条直线，影子才能落到目标天体上。",
    },
    {
        "category": "条件选择",
        "question": "为什么不是每个月的新月都会发生日食？",
        "answer": "月球轨道面与地球公转轨道面不在同一平面",
        "distractors": ["月球有时会消失", "太阳有时不在", "地球转得太快"],
        "explain": "月球轨道与地球公转轨道有一夹角，多数时候三者不完全成直线。",
    },
    {
        "category": "条件选择",
        "question": "月食发生时，处在夜半球且能看到月球的地区，能不能看到月食？",
        "answer": "能看到月食",
        "distractors": ["看不到月食", "只能看到日食", "只能看到月偏食"],
        "explain": "月食的可见范围很大，夜半球能看到月球的地区都能看到。",
    },
    {
        "category": "条件选择",
        "question": "日全食只在什么范围内可见？",
        "answer": "月球本影扫过的狭窄区域",
        "distractors": ["全世界任何地方", "整个夜半球", "月球的背面"],
        "explain": "月球影子只扫过地球上一小片区域，日全食只见于该区域。",
    },
    # ---------- 观测安全判断 ----------
    {
        "category": "观测安全判断",
        "question": "观测日食时，哪种做法是正确的？",
        "answer": "使用专用滤光片或投影法间接观察",
        "distractors": ["直接用肉眼直视太阳", "用普通墨镜看太阳", "用不戴滤镜的望远镜看太阳"],
        "explain": "直视太阳会灼伤眼睛，必须用专用滤光片或投影法。",
    },
    {
        "category": "观测安全判断",
        "question": "观测日食时，哪种做法是错误的？",
        "answer": "直接用肉眼直视太阳",
        "distractors": ["用专用滤光片观察", "用小孔成像投影观察", "看日食直播"],
        "explain": "直接直视太阳极不安全，会损伤眼睛。",
    },
    {
        "category": "观测安全判断",
        "question": "用普通墨镜观测日食，是否安全？",
        "answer": "不安全，必须使用专用太阳滤光片",
        "distractors": ["安全，可以放心使用", "只对日偏食安全", "只对日环食安全"],
        "explain": "普通墨镜不能阻挡足够的太阳光，仍会灼伤眼睛。",
    },
    {
        "category": "观测安全判断",
        "question": "观测月食时，哪种做法是正确的？",
        "answer": "用肉眼直接安全观测",
        "distractors": ["必须戴专用滤光片", "必须戴墨镜", "不能看，很危险"],
        "explain": "月食是地球影子落在月球上，用肉眼观看完全安全。",
    },
    {
        "category": "观测安全判断",
        "question": "日食观测中，能否用不加滤镜的望远镜直接看太阳？",
        "answer": "绝对不能",
        "distractors": ["可以，看得很清楚", "可以，只要看一分钟", "只有日环食时可以"],
        "explain": "望远镜会汇聚太阳光，不加滤镜直视极其危险。",
    },
]

# 兜底干扰选项（保证每道题都有 4 个互不相同的选项）。
_EXTRA_DISTRACTORS: List[str] = [
    "流星", "彗星", "极光", "彩虹", "台风", "闪电", "海市蜃楼",
    "冰雹", "龙卷风", "雾凇", "地震", "火山喷发",
]


def _bank_str(raw: Dict[str, object], key: str) -> str:
    """从题目字典中安全读取字符串字段。"""
    value = raw.get(key)
    if not isinstance(value, str) or not value:
        raise ValueError("题目数据格式错误：%s 字段为空或类型错误" % key)
    return value


def _bank_distractors(raw: Dict[str, object]) -> List[str]:
    """从题目字典中安全读取干扰选项列表。"""
    value = raw.get("distractors")
    if not isinstance(value, list):
        raise ValueError("题目数据格式错误：distractors 必须是列表")
    result: List[str] = []
    for item in value:
        if isinstance(item, str) and item:
            result.append(item)
    if len(result) < 3:
        raise ValueError("题目数据格式错误：distractors 至少需要 3 项")
    return result


def _build_options(rng: random.Random, answer: str, distractors: List[str]) -> List[str]:
    """生成 4 个互不相同且包含正确答案的选项，并随机打乱顺序。"""
    seen: set = {answer}
    options: List[str] = [answer]
    for item in distractors:
        if item not in seen:
            seen.add(item)
            options.append(item)
        if len(options) == 4:
            break
    for item in _EXTRA_DISTRACTORS:
        if len(options) == 4:
            break
        if item not in seen:
            seen.add(item)
            options.append(item)
    rng.shuffle(options)
    return options


def _pick_bank(rng: random.Random, count: int) -> List[Dict[str, object]]:
    """按数量从题目库抽取题目（数量大于题库时允许重复抽取）。"""
    if count <= len(_BANK):
        return list(rng.sample(_BANK, count))
    return list(rng.choices(_BANK, k=count))


def make_quiz(count: int, seed: int) -> List[QuizItem]:
    """生成 count 道四选一练习题，同一种子结果完全一致。"""
    count = validate_count(count)
    seed = validate_seed(seed)
    rng = random.Random(seed)
    items: List[QuizItem] = []
    for raw in _pick_bank(rng, count):
        answer: str = _bank_str(raw, "answer")
        options: List[str] = _build_options(rng, answer, _bank_distractors(raw))
        items.append(QuizItem(
            question=_bank_str(raw, "question"),
            options=options,
            answer=options.index(answer),
            explain=_bank_str(raw, "explain"),
        ))
    return items


def make_questions(count: int, seed: int) -> List[Question]:
    """生成 count 道练习纸题目，四类（类型判断/成因排序/条件选择/观测安全判断）
    循环混合，同一种子结果完全一致。"""
    count = validate_count(count)
    seed = validate_seed(seed)
    rng = random.Random(seed)
    by_category: Dict[str, List[Dict[str, object]]] = {}
    for cat in CATEGORIES:
        by_category[cat] = [raw for raw in _BANK if _bank_str(raw, "category") == cat]
    questions: List[Question] = []
    for i in range(count):
        cat: str = CATEGORIES[i % len(CATEGORIES)]
        pool: List[Dict[str, object]] = by_category[cat]
        if not pool:
            raise ValueError("题目库缺少分类：%s" % cat)
        raw: Dict[str, object] = rng.choice(pool)
        answer: str = _bank_str(raw, "answer")
        options: List[str] = _build_options(rng, answer, _bank_distractors(raw))
        questions.append(Question(
            category=cat,
            question=_bank_str(raw, "question"),
            options=options,
            answer=options.index(answer),
            explain=_bank_str(raw, "explain"),
        ))
    return questions
