# -*- coding: utf-8 -*-
"""eclipse：小学科学「日食与月食」知识、观测与练习工具。

内置日食（日全食/日环食/日偏食）与月食（月全食/月偏食）知识，
提供类型对比、成因、发生条件、观测注意事项、四选一练习、
知识卡、A4 练习纸与位置关系示意图（SVG）。
"""

from .knowledge import (
    CATEGORIES,
    CAUSES,
    CONDITIONS,
    KINDS,
    OBSERVE,
    TYPES,
    EclipseType,
    Question,
    QuizItem,
    make_questions,
    make_quiz,
    normalize_kind,
)
from .render import render_cards, render_demo, render_sheet

__version__ = "0.1.0"

__all__ = [
    "TYPES",
    "CAUSES",
    "CONDITIONS",
    "OBSERVE",
    "KINDS",
    "CATEGORIES",
    "EclipseType",
    "QuizItem",
    "Question",
    "normalize_kind",
    "make_quiz",
    "make_questions",
    "render_cards",
    "render_sheet",
    "render_demo",
    "__version__",
]
