# -*- coding: utf-8 -*-
"""eclipse HTML/SVG 渲染模块：知识卡、A4 练习纸与位置关系示意图。

说明：按规范不使用 xml.etree，全部以字符串拼接 + html.escape 生成 HTML/SVG。
"""

import html
from typing import List, Sequence

from .knowledge import EclipseType, Question, TYPES

_CSS: str = (
    "* { box-sizing: border-box; }\n"
    "body { font-family: 'PingFang SC', 'Microsoft YaHei', sans-serif; margin: 0; "
    "background: #f5f5f5; color: #333; }\n"
    ".page { max-width: 900px; margin: 0 auto; padding: 24px; }\n"
    "h1 { text-align: center; color: #1f4e79; }\n"
    ".banner { background: #fff3cd; border: 1px solid #ffe08a; border-radius: 8px; "
    "padding: 10px 14px; margin: 16px 0; color: #7a5c00; line-height: 1.6; }\n"
    ".grid { display: flex; flex-wrap: wrap; gap: 16px; }\n"
    ".card { background: #fff; border-radius: 10px; box-shadow: 0 2px 6px "
    "rgba(0,0,0,.12); width: 260px; padding: 14px; }\n"
    ".card h3 { margin: 0 0 6px; }\n"
    ".badge { display: inline-block; border-radius: 4px; padding: 2px 8px; "
    "font-size: 12px; color: #fff; }\n"
    ".badge-solar { background: #e07b39; }\n"
    ".badge-lunar { background: #4a6fa5; }\n"
    ".card p { margin: 6px 0; font-size: 14px; line-height: 1.6; }\n"
    ".sheet { background: #fff; padding: 24px 28px; }\n"
    ".sheet h1 { margin-top: 0; }\n"
    ".meta { color: #666; margin-bottom: 16px; }\n"
    ".question { margin-bottom: 18px; page-break-inside: avoid; }\n"
    ".q-head { font-weight: bold; }\n"
    ".q-cat { color: #1f4e79; }\n"
    ".q-option { margin: 4px 0 4px 24px; }\n"
    ".answers { page-break-before: always; border-top: 1px dashed #999; "
    "padding-top: 12px; }\n"
    ".answer-item { margin: 4px 0; line-height: 1.6; }\n"
    "svg text { font-family: 'PingFang SC', sans-serif; }\n"
    "@media print { body { background: #fff; } .page { padding: 0; } }\n"
)


def _esc(text: str) -> str:
    """HTML 转义，防止文本中的特殊字符破坏页面结构。"""
    return html.escape(text, quote=True)


def write_file(path: str, content: str) -> None:
    """以 UTF-8 编码写入文件，失败时抛出中文 ValueError。"""
    if not isinstance(path, str) or not path.strip():
        raise ValueError("输出路径不能为空")
    try:
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(content)
    except OSError as exc:
        raise ValueError("写入文件失败：%s（%s）" % (path, exc))


def _page(title: str, body: str) -> str:
    """组装完整 HTML 页面。"""
    return (
        "<!DOCTYPE html>\n<html lang=\"zh-CN\">\n<head>\n"
        "<meta charset=\"utf-8\">\n"
        "<meta name=\"viewport\" content=\"width=device-width, initial-scale=1\">\n"
        "<title>%s</title>\n<style>%s</style>\n</head>\n<body>\n"
        "<div class=\"page\">\n%s\n</div>\n</body>\n</html>\n"
    ) % (_esc(title), _CSS, body)


def _banner() -> str:
    """日食观测安全警告横幅（日食与月食知识页共用）。"""
    return (
        '<div class="banner">安全警告：日食时绝不可用肉眼或普通墨镜直接直视太阳，'
        "必须使用专用滤光片或投影法观测；月食可以用肉眼安全观测。</div>"
    )


def _card(item: EclipseType) -> str:
    """生成一张知识卡。"""
    badge_class: str = "badge-solar" if item.kind == "日食" else "badge-lunar"
    return (
        '<div class="card">\n'
        '<h3>%s</h3>\n'
        '<span class="badge %s">%s</span>\n'
        "<p>现象：%s</p>\n"
        "<p>条件：%s</p>\n"
        "</div>"
    ) % (_esc(item.name), badge_class, _esc(item.kind),
         _esc(item.phenomenon), _esc(item.condition))


def render_cards() -> str:
    """生成日食与月食知识卡 HTML 页面。"""
    cards: List[str] = [_card(t) for t in TYPES]
    body: str = _banner() + '\n<div class="grid">\n' + "\n".join(cards) + "\n</div>"
    return _page("日食与月食知识卡", body)


def _question_block(index: int, q: Question) -> str:
    """生成一道练习题的 HTML 块。"""
    lines: List[str] = [
        '<div class="question">',
        '<p class="q-head"><span class="q-no">%d.</span>'
        '<span class="q-cat">【%s】</span>%s</p>' % (
            index, _esc(q.category), _esc(q.question)),
    ]
    for i, opt in enumerate(q.options):
        letter: str = chr(ord("A") + i)
        lines.append('<p class="q-option">%s. %s</p>' % (letter, _esc(opt)))
    lines.append("</div>")
    return "\n".join(lines)


def render_sheet(questions: Sequence[Question], answers: bool) -> str:
    """生成 A4 练习纸 HTML，answers 为 True 时附带答案页。"""
    parts: List[str] = [
        '<div class="sheet">\n<h1>日食与月食练习纸</h1>\n'
        '<div class="meta">姓名：______________　日期：______________　'
        "得分：______________</div>",
    ]
    for i, q in enumerate(questions, start=1):
        parts.append(_question_block(i, q))
    if answers:
        parts.append('<div class="answers">\n<h2>参考答案</h2>')
        for i, q in enumerate(questions, start=1):
            letter: str = chr(ord("A") + q.answer)
            parts.append('<p class="answer-item">%d. %s　%s</p>' % (
                i, letter, _esc(q.explain)))
        parts.append("</div>")
    parts.append("</div>")
    return _page("日食与月食练习纸", "\n".join(parts))


def _panel_solar() -> str:
    """日食位置关系 SVG 分组：太阳在左、月球居中、地球在右，影子锥指向地球。"""
    parts: List[str] = [
        '<g id="panel-solar">',
        '<rect x="10" y="10" width="390" height="320" rx="8" '
        'fill="#fdf6e3" stroke="#d9b38c"/>',
        '<text x="205" y="38" text-anchor="middle" font-size="15" '
        'font-weight="bold">日食：月球在太阳和地球之间</text>',
        '<line x1="60" y1="160" x2="370" y2="160" stroke="#999" '
        'stroke-dasharray="4 4"/>',
        '<circle cx="80" cy="160" r="38" fill="#f4c542" stroke="#d9a520"/>',
        '<text x="80" y="222" text-anchor="middle" font-size="13">太阳</text>',
        '<circle cx="210" cy="160" r="14" fill="#9aa0a6" stroke="#6c7278"/>',
        '<text x="210" y="228" text-anchor="middle" font-size="13">月球</text>',
        '<polygon points="210,146 330,140 330,180 210,174" '
        'fill="rgba(30,30,30,0.35)"/>',
        '<circle cx="330" cy="160" r="20" fill="#5b9bd5" stroke="#2e6da4"/>',
        '<text x="330" y="228" text-anchor="middle" font-size="13">地球</text>',
        '<text x="270" y="200" text-anchor="middle" font-size="12" '
        'fill="#555">影子锥</text>',
        '<text x="205" y="300" text-anchor="middle" font-size="12" '
        'fill="#555">月球挡住太阳光，影子落在地球上</text>',
        "</g>",
    ]
    return "\n".join(parts)


def _panel_lunar() -> str:
    """月食位置关系 SVG 分组：太阳在左、地球居中、月球在右，影子锥指向月球。"""
    parts: List[str] = [
        '<g id="panel-lunar">',
        '<rect x="420" y="10" width="390" height="320" rx="8" '
        'fill="#eef3fb" stroke="#9db8d8"/>',
        '<text x="615" y="38" text-anchor="middle" font-size="15" '
        'font-weight="bold">月食：地球在太阳和月球之间</text>',
        '<line x1="470" y1="160" x2="780" y2="160" stroke="#999" '
        'stroke-dasharray="4 4"/>',
        '<circle cx="490" cy="160" r="38" fill="#f4c542" stroke="#d9a520"/>',
        '<text x="490" y="222" text-anchor="middle" font-size="13">太阳</text>',
        '<circle cx="615" cy="160" r="20" fill="#5b9bd5" stroke="#2e6da4"/>',
        '<text x="615" y="228" text-anchor="middle" font-size="13">地球</text>',
        '<polygon points="615,140 730,146 730,174 615,180" '
        'fill="rgba(30,30,30,0.35)"/>',
        '<circle cx="730" cy="160" r="14" fill="#9aa0a6" stroke="#6c7278"/>',
        '<text x="730" y="228" text-anchor="middle" font-size="13">月球</text>',
        '<text x="672" y="200" text-anchor="middle" font-size="12" '
        'fill="#555">影子锥</text>',
        '<text x="615" y="300" text-anchor="middle" font-size="12" '
        'fill="#555">地球挡住太阳光，影子落在月球上</text>',
        "</g>",
    ]
    return "\n".join(parts)


def render_demo() -> str:
    """生成日食与月食位置关系示意图（SVG：太阳、地球、月球三圆与影子锥）。"""
    svg: str = (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 820 340" '
        'width="100%" height="auto">\n'
        + _panel_solar() + "\n" + _panel_lunar() + "\n</svg>"
    )
    body: str = (
        _banner()
        + "\n<h2>位置关系示意图</h2>\n"
        + svg
        + '\n<p class="meta">说明：虚线表示三者大致成一条直线；'
        "阴影部分为影子锥。日食时月球挡住太阳光，月食时地球挡住太阳光。</p>"
    )
    return _page("日食与月食位置关系示意图", body)
