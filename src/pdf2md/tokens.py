"""토큰 절감(slim) 및 토큰 수 추정 유틸리티.

markitdown 이 만들어낸 Markdown 은 LLM 에 그대로 넣기엔 빈 줄/공백/잡음이
많아 토큰을 낭비한다. 이 모듈은 코드블록과 표를 보존하면서 군더더기만
제거해 토큰을 줄인다.
"""

from __future__ import annotations

import re

__all__ = ["slim", "count_tokens", "estimate_tokens"]

# fenced code block (``` ... ```)  — 이 안의 내용은 절대 건드리지 않는다.
_FENCE_RE = re.compile(r"(```.*?```|~~~.*?~~~)", re.DOTALL)
_HTML_COMMENT_RE = re.compile(r"<!--.*?-->", re.DOTALL)
_TRAILING_WS_RE = re.compile(r"[ \t]+(\n|$)")
_MULTI_BLANK_RE = re.compile(r"\n{3,}")
_MULTI_SPACE_RE = re.compile(r"[ \t]{2,}")


def _is_table_line(line: str) -> bool:
    s = line.strip()
    return s.startswith("|") or bool(re.match(r"^[ \t]*[-:|]+[ \t]*$", s))


def _slim_text_chunk(text: str, aggressive: bool) -> str:
    """코드블록이 아닌 일반 텍스트 조각을 정리한다."""
    text = _HTML_COMMENT_RE.sub("", text)
    text = _TRAILING_WS_RE.sub(r"\1", text)

    if aggressive:
        # 표/들여쓰기(리스트·인용)를 깨지 않으면서 중간 다중 공백만 1칸으로.
        out_lines = []
        for line in text.split("\n"):
            if _is_table_line(line):
                out_lines.append(line)
                continue
            indent_len = len(line) - len(line.lstrip(" \t"))
            indent, body = line[:indent_len], line[indent_len:]
            out_lines.append(indent + _MULTI_SPACE_RE.sub(" ", body))
        text = "\n".join(out_lines)

    # 빈 줄 3개 이상 → 1개의 빈 줄로 축소.
    text = _MULTI_BLANK_RE.sub("\n\n", text)
    return text


def slim(markdown: str, *, aggressive: bool = False) -> str:
    """Markdown 토큰을 줄인다.

    - 항상: 줄 끝 공백 제거, HTML 주석 제거, 3줄 이상 빈 줄 → 1줄, 양끝 정리.
    - aggressive=True: 코드/표 밖의 다중 공백을 1칸으로 추가 축소.

    fenced code block(``` ... ```)과 표 구조는 보존된다.
    """
    parts = _FENCE_RE.split(markdown)
    # split 결과: [텍스트, 코드블록, 텍스트, 코드블록, ...]  — 홀수 인덱스가 코드.
    rebuilt = []
    for i, part in enumerate(parts):
        if i % 2 == 1:  # 코드블록은 그대로
            rebuilt.append(part)
        else:
            rebuilt.append(_slim_text_chunk(part, aggressive))
    return "".join(rebuilt).strip() + "\n"


def estimate_tokens(text: str) -> int:
    """tiktoken 없이 쓰는 경험적 추정치.

    영문/코드 ~4자=1토큰, 한글/CJK 는 글자당 토큰 비중이 높으므로 보정한다.
    """
    cjk = len(re.findall(r"[　-鿿가-힣]", text))
    other = len(text) - cjk
    return int(cjk * 1.1 + other / 4) + 1


def count_tokens(text: str, model: str = "gpt-4o") -> int:
    """가능하면 tiktoken 으로 정확히, 없으면 estimate_tokens 로 추정."""
    try:
        import tiktoken
    except ImportError:
        return estimate_tokens(text)
    try:
        enc = tiktoken.encoding_for_model(model)
    except KeyError:
        enc = tiktoken.get_encoding("o200k_base")
    return len(enc.encode(text))
