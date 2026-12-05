# -*- coding: utf-8 -*-
"""eclipse 项目单元测试：知识数据、校验、题目生成、渲染与命令行。"""

import contextlib
import io
import os
import tempfile
import unittest
from html.parser import HTMLParser
from typing import List, Sequence, Tuple

from eclipse import (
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
    render_cards,
    render_demo,
    render_sheet,
)
from eclipse.cli import main
from eclipse.knowledge import validate_count, validate_seed
from eclipse.render import write_file


def _run_cli(argv: Sequence[str]) -> Tuple[int, str, str]:
    """运行 main 并捕获 stdout / stderr，返回 (退出码, stdout, stderr)。"""
    out = io.StringIO()
    err = io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = main(list(argv))
    return code, out.getvalue(), err.getvalue()


def _parse_ok(text: str) -> bool:
    """用 html.parser 解析文本，不抛异常即为可解析。"""
    parser = HTMLParser()
    parser.feed(text)
    parser.close()
    return True


def _make_question(category: str = "类型判断",
                   question: str = "测试题目？",
                   options: List[str] = None,
                   answer: int = 0,
                   explain: str = "测试解析") -> Question:
    if options is None:
        options = ["日食", "月食", "流星", "极光"]
    return Question(category=category, question=question,
                    options=options, answer=answer, explain=explain)


class KnowledgeDataTest(unittest.TestCase):
    """知识数据完整性测试。"""

    def test_types_count_is_five(self) -> None:
        self.assertEqual(len(TYPES), 5)

    def test_types_names_unique(self) -> None:
        names = [t.name for t in TYPES]
        self.assertEqual(len(names), len(set(names)))

    def test_types_fields_nonempty(self) -> None:
        for t in TYPES:
            self.assertTrue(t.name)
            self.assertTrue(t.kind)
            self.assertTrue(t.phenomenon)
            self.assertTrue(t.condition)

    def test_types_kind_valid(self) -> None:
        for t in TYPES:
            self.assertIn(t.kind, KINDS)

    def test_types_cover_both_kinds(self) -> None:
        kinds = {t.kind for t in TYPES}
        self.assertEqual(kinds, set(KINDS))

    def test_types_expected_names(self) -> None:
        names = {t.name for t in TYPES}
        self.assertEqual(names, {"日全食", "日环食", "日偏食", "月全食", "月偏食"})

    def test_types_solar_full_phenomenon(self) -> None:
        item = next(t for t in TYPES if t.name == "日全食")
        self.assertIn("太阳", item.phenomenon)

    def test_causes_keys_both(self) -> None:
        self.assertEqual(set(CAUSES.keys()), set(KINDS))

    def test_causes_not_empty(self) -> None:
        for key in KINDS:
            self.assertTrue(CAUSES[key])

    def test_causes_solar_moon_between(self) -> None:
        self.assertIn("太阳和地球之间", CAUSES["日食"])

    def test_causes_lunar_earth_between(self) -> None:
        self.assertIn("太阳和月球之间", CAUSES["月食"])

    def test_causes_mention_shadow(self) -> None:
        self.assertIn("影子", CAUSES["日食"])
        self.assertIn("影子", CAUSES["月食"])

    def test_conditions_keys_both(self) -> None:
        self.assertEqual(set(CONDITIONS.keys()), set(KINDS))

    def test_conditions_solar_new_moon(self) -> None:
        self.assertIn("新月", CONDITIONS["日食"])

    def test_conditions_lunar_full_moon(self) -> None:
        self.assertIn("满月", CONDITIONS["月食"])

    def test_conditions_solar_straight_line(self) -> None:
        self.assertIn("一条直线", CONDITIONS["日食"])

    def test_conditions_lunar_straight_line(self) -> None:
        self.assertIn("一条直线", CONDITIONS["月食"])

    def test_observe_keys_both(self) -> None:
        self.assertEqual(set(OBSERVE.keys()), set(KINDS))

    def test_observe_solar_no_direct(self) -> None:
        self.assertIn("不可", OBSERVE["日食"])

    def test_observe_solar_filter(self) -> None:
        self.assertIn("滤光片", OBSERVE["日食"])

    def test_observe_lunar_safe(self) -> None:
        self.assertIn("肉眼", OBSERVE["月食"])

    def test_categories_four(self) -> None:
        self.assertEqual(len(CATEGORIES), 4)


class NormalizeKindTest(unittest.TestCase):
    """normalize_kind 校验测试。"""

    def test_normalize_solar(self) -> None:
        self.assertEqual(normalize_kind("日食"), "日食")

    def test_normalize_lunar(self) -> None:
        self.assertEqual(normalize_kind("月食"), "月食")

    def test_normalize_strips_whitespace(self) -> None:
        self.assertEqual(normalize_kind(" 日食 "), "日食")

    def test_normalize_unknown_raises(self) -> None:
        with self.assertRaises(ValueError):
            normalize_kind("火星")

    def test_normalize_unknown_lists_options(self) -> None:
        with self.assertRaises(ValueError) as cm:
            normalize_kind("火星")
        message = str(cm.exception)
        self.assertIn("未知类型", message)
        self.assertIn("可选值", message)
        self.assertIn("日食", message)
        self.assertIn("月食", message)

    def test_normalize_empty_raises(self) -> None:
        with self.assertRaises(ValueError):
            normalize_kind("")

    def test_normalize_blank_raises(self) -> None:
        with self.assertRaises(ValueError):
            normalize_kind("   ")

    def test_normalize_none_raises(self) -> None:
        with self.assertRaises(ValueError):
            normalize_kind(None)

    def test_normalize_non_string_raises(self) -> None:
        with self.assertRaises(ValueError):
            normalize_kind(123)


class ValidateTest(unittest.TestCase):
    """count 与 seed 边界校验测试。"""

    def test_validate_count_min(self) -> None:
        self.assertEqual(validate_count(1), 1)

    def test_validate_count_max(self) -> None:
        self.assertEqual(validate_count(30), 30)

    def test_validate_count_zero_raises(self) -> None:
        with self.assertRaises(ValueError):
            validate_count(0)

    def test_validate_count_negative_raises(self) -> None:
        with self.assertRaises(ValueError):
            validate_count(-1)

    def test_validate_count_over_raises(self) -> None:
        with self.assertRaises(ValueError):
            validate_count(31)

    def test_validate_count_bool_raises(self) -> None:
        with self.assertRaises(ValueError):
            validate_count(True)

    def test_validate_count_string_raises(self) -> None:
        with self.assertRaises(ValueError):
            validate_count("10")

    def test_validate_seed_min(self) -> None:
        self.assertEqual(validate_seed(0), 0)

    def test_validate_seed_max(self) -> None:
        self.assertEqual(validate_seed(2 ** 31 - 1), 2 ** 31 - 1)

    def test_validate_seed_negative_raises(self) -> None:
        with self.assertRaises(ValueError):
            validate_seed(-1)

    def test_validate_seed_over_raises(self) -> None:
        with self.assertRaises(ValueError):
            validate_seed(2 ** 31)

    def test_validate_seed_bool_raises(self) -> None:
        with self.assertRaises(ValueError):
            validate_seed(False)


class MakeQuizTest(unittest.TestCase):
    """make_quiz 题目生成测试。"""

    def test_quiz_count_matches(self) -> None:
        self.assertEqual(len(make_quiz(10, 1)), 10)

    def test_quiz_options_four(self) -> None:
        for item in make_quiz(5, 1):
            self.assertEqual(len(item.options), 4)

    def test_quiz_options_unique(self) -> None:
        for item in make_quiz(10, 1):
            self.assertEqual(len(set(item.options)), 4)

    def test_quiz_answer_in_range(self) -> None:
        for item in make_quiz(10, 1):
            self.assertGreaterEqual(item.answer, 0)
            self.assertLess(item.answer, 4)

    def test_quiz_answer_matches_option(self) -> None:
        for item in make_quiz(10, 1):
            self.assertTrue(item.options[item.answer])

    def test_quiz_question_nonempty(self) -> None:
        for item in make_quiz(10, 1):
            self.assertTrue(item.question)

    def test_quiz_explain_nonempty(self) -> None:
        for item in make_quiz(10, 1):
            self.assertTrue(item.explain)

    def test_quiz_same_seed_same(self) -> None:
        a = make_quiz(10, 42)
        b = make_quiz(10, 42)
        self.assertEqual(a, b)

    def test_quiz_diff_seed_diff(self) -> None:
        a = make_quiz(30, 1)
        b = make_quiz(30, 2)
        self.assertNotEqual(a, b)

    def test_quiz_count_30_ok(self) -> None:
        items = make_quiz(30, 7)
        self.assertEqual(len(items), 30)

    def test_quiz_count_zero_raises(self) -> None:
        with self.assertRaises(ValueError):
            make_quiz(0, 1)

    def test_quiz_count_over_raises(self) -> None:
        with self.assertRaises(ValueError):
            make_quiz(31, 1)

    def test_quiz_seed_negative_raises(self) -> None:
        with self.assertRaises(ValueError):
            make_quiz(5, -1)

    def test_quiz_seed_over_raises(self) -> None:
        with self.assertRaises(ValueError):
            make_quiz(5, 2 ** 31)

    def test_quiz_items_are_quizitem(self) -> None:
        for item in make_quiz(3, 1):
            self.assertIsInstance(item, QuizItem)

    def test_quiz_seed_0_works(self) -> None:
        items = make_quiz(4, 0)
        self.assertEqual(len(items), 4)


class MakeQuestionsTest(unittest.TestCase):
    """make_questions 练习纸题目生成测试。"""

    def test_questions_count_matches(self) -> None:
        self.assertEqual(len(make_questions(8, 1)), 8)

    def test_questions_categories_cycle(self) -> None:
        items = make_questions(4, 1)
        cats = {q.category for q in items}
        self.assertEqual(cats, set(CATEGORIES))

    def test_questions_category_valid(self) -> None:
        for q in make_questions(10, 1):
            self.assertIn(q.category, CATEGORIES)

    def test_questions_same_seed_same(self) -> None:
        a = make_questions(8, 9)
        b = make_questions(8, 9)
        self.assertEqual(a, b)

    def test_questions_diff_seed_diff(self) -> None:
        a = make_questions(30, 1)
        b = make_questions(30, 3)
        self.assertNotEqual(a, b)

    def test_questions_options_unique(self) -> None:
        for q in make_questions(8, 1):
            self.assertEqual(len(set(q.options)), 4)

    def test_questions_options_four(self) -> None:
        for q in make_questions(8, 1):
            self.assertEqual(len(q.options), 4)

    def test_questions_answer_valid(self) -> None:
        for q in make_questions(8, 1):
            self.assertIn(q.answer, range(4))

    def test_questions_count_zero_raises(self) -> None:
        with self.assertRaises(ValueError):
            make_questions(0, 1)

    def test_questions_count_over_raises(self) -> None:
        with self.assertRaises(ValueError):
            make_questions(31, 1)

    def test_questions_seed_negative_raises(self) -> None:
        with self.assertRaises(ValueError):
            make_questions(5, -1)

    def test_questions_seed_over_raises(self) -> None:
        with self.assertRaises(ValueError):
            make_questions(5, 2 ** 31)

    def test_questions_are_question(self) -> None:
        for q in make_questions(3, 1):
            self.assertIsInstance(q, Question)


class RenderTest(unittest.TestCase):
    """HTML / SVG 渲染测试。"""

    def test_cards_parses(self) -> None:
        self.assertTrue(_parse_ok(render_cards()))

    def test_cards_contains_all_type_names(self) -> None:
        html_text = render_cards()
        for t in TYPES:
            self.assertIn(t.name, html_text)

    def test_cards_safety_banner(self) -> None:
        self.assertIn("安全警告", render_cards())
        self.assertIn("滤光片", render_cards())

    def test_sheet_parses(self) -> None:
        questions = make_questions(4, 1)
        self.assertTrue(_parse_ok(render_sheet(questions, False)))

    def test_sheet_no_answers_by_default(self) -> None:
        questions = make_questions(4, 1)
        self.assertNotIn("参考答案", render_sheet(questions, False))

    def test_sheet_answers_page(self) -> None:
        questions = make_questions(4, 1)
        self.assertIn("参考答案", render_sheet(questions, True))

    def test_sheet_escapes_special_chars(self) -> None:
        q = _make_question(question='<script>alert("x")</script>&',
                           options=["<b>A</b>", "正常", "选项三", "选项四"],
                           answer=1, explain="测试<&")
        html_text = render_sheet([q], True)
        self.assertIn("&lt;script&gt;", html_text)
        self.assertIn("&quot;x&quot;", html_text)
        self.assertIn("&lt;b&gt;A&lt;/b&gt;", html_text)
        self.assertNotIn("<script>alert", html_text)

    def test_sheet_empty_questions(self) -> None:
        html_text = render_sheet([], False)
        self.assertTrue(html_text)
        self.assertIn("练习纸", html_text)

    def test_demo_parses(self) -> None:
        self.assertTrue(_parse_ok(render_demo()))

    def test_demo_contains_sun_earth_moon(self) -> None:
        html_text = render_demo()
        self.assertIn("太阳", html_text)
        self.assertIn("地球", html_text)
        self.assertIn("月球", html_text)

    def test_demo_has_shadow_cone(self) -> None:
        self.assertIn("<polygon", render_demo())
        self.assertIn("影子锥", render_demo())

    def test_demo_has_two_panels(self) -> None:
        html_text = render_demo()
        self.assertIn("panel-solar", html_text)
        self.assertIn("panel-lunar", html_text)


class WriteFileTest(unittest.TestCase):
    """文件写入测试。"""

    def test_write_file_success(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "out.html")
            write_file(path, "<p>你好</p>")
            with open(path, encoding="utf-8") as fh:
                self.assertEqual(fh.read(), "<p>你好</p>")

    def test_write_file_to_directory_raises(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(ValueError) as cm:
                write_file(tmp, "<p>x</p>")
            self.assertIn("写入文件失败", str(cm.exception))

    def test_write_file_empty_path_raises(self) -> None:
        with self.assertRaises(ValueError):
            write_file("", "x")

    def test_write_file_unicode_content(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "中文.html")
            write_file(path, "日食与月食")
            with open(path, encoding="utf-8") as fh:
                self.assertEqual(fh.read(), "日食与月食")


class CliTest(unittest.TestCase):
    """命令行行为测试。"""

    def test_cli_types_exit_zero(self) -> None:
        code, out, _ = _run_cli(["types"])
        self.assertEqual(code, 0)
        self.assertIn("日全食", out)
        self.assertIn("月全食", out)

    def test_cli_types_has_both_kinds(self) -> None:
        _, out, _ = _run_cli(["types"])
        self.assertIn("【日食】", out)
        self.assertIn("【月食】", out)

    def test_cli_cause_solar(self) -> None:
        code, out, _ = _run_cli(["cause", "--type", "日食"])
        self.assertEqual(code, 0)
        self.assertIn("成因", out)
        self.assertIn("太阳和地球之间", out)

    def test_cli_cause_lunar(self) -> None:
        code, out, _ = _run_cli(["cause", "--type", "月食"])
        self.assertEqual(code, 0)
        self.assertIn("太阳和月球之间", out)

    def test_cli_cause_unknown_returns_two(self) -> None:
        code, _, err = _run_cli(["cause", "--type", "火星"])
        self.assertEqual(code, 2)
        self.assertIn("错误：", err)
        self.assertIn("可选值", err)

    def test_cli_cause_unknown_solar_mentioned(self) -> None:
        _, _, err = _run_cli(["cause", "--type", "火星"])
        self.assertIn("日食", err)
        self.assertIn("月食", err)

    def test_cli_condition_solar(self) -> None:
        code, out, _ = _run_cli(["condition", "--type", "日食"])
        self.assertEqual(code, 0)
        self.assertIn("新月", out)

    def test_cli_condition_lunar(self) -> None:
        code, out, _ = _run_cli(["condition", "--type", "月食"])
        self.assertEqual(code, 0)
        self.assertIn("满月", out)

    def test_cli_condition_unknown_returns_two(self) -> None:
        code, _, err = _run_cli(["condition", "--type", "彗星"])
        self.assertEqual(code, 2)
        self.assertIn("错误：", err)

    def test_cli_observe_solar_warning(self) -> None:
        code, out, _ = _run_cli(["observe", "--type", "日食"])
        self.assertEqual(code, 0)
        self.assertIn("不可", out)
        self.assertIn("滤光片", out)

    def test_cli_observe_lunar_safe(self) -> None:
        code, out, _ = _run_cli(["observe", "--type", "月食"])
        self.assertEqual(code, 0)
        self.assertIn("肉眼", out)

    def test_cli_quiz_exit_zero(self) -> None:
        code, out, _ = _run_cli(["quiz", "--count", "5", "--seed", "1"])
        self.assertEqual(code, 0)
        self.assertIn("第 1 题", out)

    def test_cli_quiz_count_zero_returns_two(self) -> None:
        code, _, err = _run_cli(["quiz", "--count", "0"])
        self.assertEqual(code, 2)
        self.assertIn("错误：", err)

    def test_cli_quiz_count_over_returns_two(self) -> None:
        code, _, _ = _run_cli(["quiz", "--count", "31"])
        self.assertEqual(code, 2)

    def test_cli_quiz_seed_over_returns_two(self) -> None:
        code, _, _ = _run_cli(["quiz", "--count", "5", "--seed", "2147483648"])
        self.assertEqual(code, 2)

    def test_cli_quiz_seed_negative_returns_two(self) -> None:
        code, _, _ = _run_cli(["quiz", "--count", "5", "--seed", "-1"])
        self.assertEqual(code, 2)

    def test_cli_quiz_same_seed_same_output(self) -> None:
        a = _run_cli(["quiz", "--count", "6", "--seed", "7"])
        b = _run_cli(["quiz", "--count", "6", "--seed", "7"])
        self.assertEqual(a[0], 0)
        self.assertEqual(a[1], b[1])

    def test_cli_quiz_diff_seed_diff_output(self) -> None:
        a = _run_cli(["quiz", "--count", "30", "--seed", "1"])
        b = _run_cli(["quiz", "--count", "30", "--seed", "2"])
        self.assertNotEqual(a[1], b[1])

    def test_cli_cards_writes_file(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "cards.html")
            code, out, _ = _run_cli(["cards", "-o", path])
            self.assertEqual(code, 0)
            self.assertIn("已生成", out)
            with open(path, encoding="utf-8") as fh:
                self.assertIn("日食与月食知识卡", fh.read())

    def test_cli_cards_stdout_when_no_output(self) -> None:
        code, out, _ = _run_cli(["cards"])
        self.assertEqual(code, 0)
        self.assertIn("<!DOCTYPE html>", out)

    def test_cli_sheet_writes_file(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "sheet.html")
            code, _, _ = _run_cli(["sheet", "--count", "8", "--seed", "1",
                                   "-o", path])
            self.assertEqual(code, 0)
            with open(path, encoding="utf-8") as fh:
                content = fh.read()
                self.assertIn("练习纸", content)
                self.assertNotIn("参考答案", content)

    def test_cli_sheet_with_answers(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "sheet.html")
            code, _, _ = _run_cli(["sheet", "--count", "8", "--seed", "1",
                                   "--answers", "-o", path])
            self.assertEqual(code, 0)
            with open(path, encoding="utf-8") as fh:
                self.assertIn("参考答案", fh.read())

    def test_cli_sheet_unknown_type_not_accepted(self) -> None:
        code, _, err = _run_cli(["sheet", "--count", "0"])
        self.assertEqual(code, 2)
        self.assertIn("错误：", err)

    def test_cli_demo_writes_file(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "demo.html")
            code, _, _ = _run_cli(["demo", "-o", path])
            self.assertEqual(code, 0)
            with open(path, encoding="utf-8") as fh:
                self.assertIn("位置关系示意图", fh.read())

    def test_cli_demo_stdout_when_no_output(self) -> None:
        code, out, _ = _run_cli(["demo"])
        self.assertEqual(code, 0)
        self.assertIn("<svg", out)

    def test_cli_no_command_errors(self) -> None:
        with self.assertRaises(SystemExit) as cm:
            _run_cli([])
        self.assertEqual(cm.exception.code, 2)

    def test_cli_unknown_command_errors(self) -> None:
        with self.assertRaises(SystemExit) as cm:
            _run_cli(["frobnicate"])
        self.assertEqual(cm.exception.code, 2)

    def test_cli_missing_type_errors(self) -> None:
        with self.assertRaises(SystemExit) as cm:
            _run_cli(["cause"])
        self.assertEqual(cm.exception.code, 2)

    def test_cli_help_exits_zero(self) -> None:
        out = io.StringIO()
        with contextlib.redirect_stdout(out), self.assertRaises(SystemExit) as cm:
            main(["--help"])
        self.assertEqual(cm.exception.code, 0)
        self.assertIn("types", out.getvalue())
        self.assertIn("demo", out.getvalue())

    def test_cli_main_returns_int(self) -> None:
        code, out, _ = _run_cli(["types"])
        self.assertIsInstance(code, int)
        self.assertIn("日全食", out)


if __name__ == "__main__":
    unittest.main()
