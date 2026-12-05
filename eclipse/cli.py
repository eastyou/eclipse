# -*- coding: utf-8 -*-
"""eclipse 命令行入口。

子命令：types / cause / condition / observe / quiz / cards / sheet / demo。
"""

import argparse
import sys
import unicodedata
from typing import List, Optional, Sequence

from .knowledge import (
    CAUSES,
    CONDITIONS,
    KINDS,
    OBSERVE,
    TYPES,
    QuizItem,
    make_questions,
    make_quiz,
    normalize_kind,
    validate_count,
    validate_seed,
)
from .render import render_cards, render_demo, render_sheet, write_file


def _ensure_utf8_console() -> None:
    """尽量让 stdout/stderr 使用 UTF-8 编码，失败时静默忽略。"""
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8")
        except (AttributeError, ValueError, OSError):
            # AttributeError：流对象不支持 reconfigure（如 io.StringIO）；
            # ValueError/OSError：无法重新配置。均忽略。
            pass


def _width(text: str) -> int:
    """计算字符串的显示宽度（中文等全角字符按 2 计）。"""
    total: int = 0
    for ch in text:
        if unicodedata.east_asian_width(ch) in ("W", "F"):
            total += 2
        else:
            total += 1
    return total


def _pad(text: str, width: int) -> str:
    """按显示宽度补齐空格。"""
    gap: int = width - _width(text)
    if gap < 0:
        gap = 0
    return text + " " * gap


def render_types() -> str:
    """生成日食与月食类型对比表文本。"""
    lines: List[str] = ["日食与月食类型对比表", ""]
    for kind in KINDS:
        lines.append("【%s】" % kind)
        lines.append("-" * 46)
        for t in TYPES:
            if t.kind != kind:
                continue
            lines.append("%s | %s" % (_pad(t.name, 8), t.phenomenon))
            lines.append("        | 条件：%s" % t.condition)
        lines.append("")
    return "\n".join(lines) + "\n"


def render_cause(kind: str) -> str:
    """生成某类天象的成因文本（位置关系、影子原理、示意图说明）。"""
    lines: List[str] = ["【%s的成因】" % kind, CAUSES[kind], ""]
    lines.append("示意图说明：太阳、地球、月球三圆位置与影子锥，"
                 "可用 demo 命令查看 SVG 示意图。")
    if kind == "日食":
        lines.append("安全提示：观测日食绝不能直视太阳，详见 observe 命令。")
    return "\n".join(lines) + "\n"


def render_condition(kind: str) -> str:
    """生成某类天象的发生条件文本。"""
    return "【%s的发生条件】\n%s\n" % (kind, CONDITIONS[kind])


def render_observe(kind: str) -> str:
    """生成某类天象的观测注意事项文本。"""
    return "【观测%s的注意事项】\n%s\n" % (kind, OBSERVE[kind])


def render_quiz(items: Sequence[QuizItem]) -> str:
    """生成四选一练习题文本。"""
    lines: List[str] = []
    for i, item in enumerate(items, start=1):
        lines.append("【第 %d 题】%s" % (i, item.question))
        for j, opt in enumerate(item.options):
            lines.append("%s. %s" % (chr(ord("A") + j), opt))
        lines.append("答案：%s" % chr(ord("A") + item.answer))
        lines.append("解析：%s" % item.explain)
        lines.append("")
    return "\n".join(lines) + "\n"


def _emit(output: Optional[str], content: str, default_name: str) -> int:
    """输出 HTML：指定 -o 时写入文件，否则直接打印到 stdout。"""
    if output is not None:
        write_file(output, content)
        sys.stdout.write("已生成：%s\n" % output)
        return 0
    sys.stdout.write(content)
    return 0


def _run(args: argparse.Namespace) -> int:
    """根据解析结果分派子命令并执行。"""
    command: str = args.command
    if command == "types":
        sys.stdout.write(render_types())
        return 0
    if command == "cause":
        kind: str = normalize_kind(args.type)
        sys.stdout.write(render_cause(kind))
        return 0
    if command == "condition":
        kind = normalize_kind(args.type)
        sys.stdout.write(render_condition(kind))
        return 0
    if command == "observe":
        kind = normalize_kind(args.type)
        sys.stdout.write(render_observe(kind))
        return 0
    if command == "quiz":
        count: int = validate_count(args.count)
        seed: int = validate_seed(args.seed)
        sys.stdout.write(render_quiz(make_quiz(count, seed)))
        return 0
    if command == "cards":
        return _emit(args.output, render_cards(), "cards.html")
    if command == "sheet":
        count = validate_count(args.count)
        seed = validate_seed(args.seed)
        questions = make_questions(count, seed)
        return _emit(args.output, render_sheet(questions, args.answers),
                     "sheet.html")
    if command == "demo":
        return _emit(args.output, render_demo(), "demo.html")
    raise ValueError("未知子命令：%s" % command)


def _build_parser() -> argparse.ArgumentParser:
    """构建命令行参数解析器。"""
    parser = argparse.ArgumentParser(
        prog="eclipse",
        description="小学科学：日食与月食（知识、观测与练习工具）",
    )
    sub = parser.add_subparsers(dest="command", metavar="子命令")

    sub.add_parser("types", help="输出日食与月食类型对比表")

    for name in ("cause", "condition", "observe"):
        help_text = {
            "cause": "输出成因（位置关系与影子原理）",
            "condition": "输出发生条件与可见范围",
            "observe": "输出观测注意事项",
        }[name]
        p = sub.add_parser(name, help=help_text)
        p.add_argument("--type", required=True,
                       help="天文现象类型：日食 或 月食")

    p = sub.add_parser("quiz", help="四选一练习题（类型判断/成因/条件/观测）")
    p.add_argument("--count", type=int, default=10, help="题目数量（1-30）")
    p.add_argument("--seed", type=int, default=1, help="随机种子（0-2147483647）")

    p = sub.add_parser("cards", help="生成日食与月食知识卡 HTML")
    p.add_argument("-o", "--output", default=None, help="输出 HTML 文件路径")

    p = sub.add_parser("sheet", help="生成 A4 练习纸 HTML（混合四类题目）")
    p.add_argument("--count", type=int, default=8, help="题目数量（1-30）")
    p.add_argument("--seed", type=int, default=1, help="随机种子（0-2147483647）")
    p.add_argument("--answers", action="store_true", help="附加答案页")
    p.add_argument("-o", "--output", default=None, help="输出 HTML 文件路径")

    p = sub.add_parser("demo", help="生成日食与月食位置关系示意图 HTML")
    p.add_argument("-o", "--output", default=None, help="输出 HTML 文件路径")

    return parser


def main(argv: Optional[Sequence[str]] = None) -> int:
    """命令行主入口：成功返回 0，输入非法或写文件失败返回 2。"""
    _ensure_utf8_console()
    parser = _build_parser()
    args = parser.parse_args(argv)
    if args.command is None:
        parser.error("请指定子命令："
                     "types/cause/condition/observe/quiz/cards/sheet/demo")
    try:
        return _run(args)
    except (TypeError, ValueError) as exc:
        sys.stderr.write("错误：%s\n" % exc)
        return 2
