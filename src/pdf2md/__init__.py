"""pdf2md — PDF·Word·이미지 등을 토큰 절약형 Markdown 으로 바꾸는 초간단 라이브러리.

빠른 시작
---------
    import pdf2md

    md = pdf2md.convert("report.pdf")     # → Markdown 문자열(결과 객체)
    print(md)                              # 그대로 출력
    print(md.tokens)                       # 토큰 수
    md.save("report.md")                   # 파일 저장

    # 한 줄로 변환 + 저장
    pdf2md.convert("manual.docx", out="manual.md")

    # 폴더 통째로
    pdf2md.convert_dir("docs/", "out_md/")
"""

from .core import MarkdownResult, SUPPORTED_EXTS, convert, convert_dir
from .tokens import count_tokens, estimate_tokens, slim

__version__ = "0.1.0"
__all__ = [
    "convert",
    "convert_dir",
    "slim",
    "count_tokens",
    "estimate_tokens",
    "MarkdownResult",
    "SUPPORTED_EXTS",
    "__version__",
]
