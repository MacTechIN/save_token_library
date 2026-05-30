"""핵심 변환 로직.

markitdown 을 변환 엔진으로 감싸(wrap) 초간단 API 를 제공한다.
- convert():      파일 1개 → Markdown
- convert_dir():  폴더 통째로 → Markdown 파일들
- MarkdownResult: str 처럼 쓰지만 .tokens / .title / .save() 가 붙은 결과 객체
"""

from __future__ import annotations

import os
from pathlib import Path
from typing import Iterable

from .tokens import count_tokens, slim

__all__ = ["convert", "convert_dir", "MarkdownResult", "SUPPORTED_EXTS"]

# 이 라이브러리가 변환을 보장하는 확장자(기본 의존성 설치 기준).
SUPPORTED_EXTS = {
    # 문서
    ".pdf", ".docx", ".doc", ".pptx", ".xlsx", ".xls",
    # 이미지
    ".jpg", ".jpeg", ".png",
    # 웹/데이터/기타
    ".html", ".htm", ".csv", ".json", ".xml", ".txt", ".md",
    ".epub", ".zip", ".ipynb", ".msg",
}


class MarkdownResult(str):
    """변환 결과. 문자열처럼 동작하되 부가 정보를 함께 들고 다닌다.

    예) md = convert("a.pdf"); print(md)           # 그냥 문자열로 출력
        md.tokens; md.title; md.source; md.save("a.md")
    """

    title: str | None
    source: str | None

    def __new__(cls, text: str, *, title=None, source=None):
        obj = super().__new__(cls, text)
        obj.title = title
        obj.source = source
        return obj

    @property
    def tokens(self) -> int:
        """이 Markdown 의 (추정) 토큰 수."""
        return count_tokens(str(self))

    def save(self, path: str | os.PathLike) -> Path:
        """Markdown 을 파일로 저장하고 경로를 반환."""
        p = Path(path)
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(str(self), encoding="utf-8")
        return p

    def __repr__(self) -> str:  # 디버깅 편의
        head = str(self)[:60].replace("\n", " ")
        return f"<MarkdownResult title={self.title!r} tokens~{self.tokens} {head!r}…>"


def _build_engine(llm=None, llm_model="gpt-4o", llm_prompt=None, enable_plugins=False):
    """markitdown 엔진 인스턴스를 만든다. LLM 클라이언트가 있으면 이미지 캡션 활성화."""
    try:
        from markitdown import MarkItDown
    except ImportError as e:  # pragma: no cover
        raise ImportError(
            "변환 엔진(markitdown)이 없습니다.  pip install pdf2md  로 설치하세요."
        ) from e

    kwargs = {"enable_plugins": enable_plugins}
    if llm is not None:
        kwargs["llm_client"] = llm
        kwargs["llm_model"] = llm_model
        if llm_prompt:
            kwargs["llm_prompt"] = llm_prompt
    return MarkItDown(**kwargs)


def convert(
    source: str | os.PathLike,
    *,
    out: str | os.PathLike | None = None,
    reduce: bool = True,
    aggressive: bool = False,
    llm=None,
    llm_model: str = "gpt-4o",
    llm_prompt: str | None = None,
) -> MarkdownResult:
    """파일(또는 URL) 하나를 Markdown 으로 변환한다.

    Parameters
    ----------
    source : 변환할 파일 경로 또는 URL (PDF/DOCX/이미지/HTML/… )
    out : 지정하면 결과를 이 경로의 .md 파일로 저장한다.
    reduce : True(기본)면 토큰 절감(slim) 적용.
    aggressive : True 면 더 공격적으로 공백까지 축소(코드/표는 보존).
    llm : 이미지 설명을 만들 LLM 클라이언트(예: openai.OpenAI()). None 이면 캡션 생략.
    llm_model : LLM 모델명.
    llm_prompt : 이미지 캡션 지시문(커스텀).

    Returns
    -------
    MarkdownResult : 문자열처럼 쓰는 결과 객체.
    """
    engine = _build_engine(llm, llm_model, llm_prompt)
    result = engine.convert(str(source))
    text = result.text_content or ""
    if reduce:
        text = slim(text, aggressive=aggressive)

    title = getattr(result, "title", None)
    md = MarkdownResult(text, title=title, source=str(source))
    if out is not None:
        md.save(out)
    return md


def convert_dir(
    src_dir: str | os.PathLike,
    out_dir: str | os.PathLike | None = None,
    *,
    recursive: bool = True,
    exts: Iterable[str] | None = None,
    reduce: bool = True,
    aggressive: bool = False,
    llm=None,
    llm_model: str = "gpt-4o",
    on_error: str = "skip",  # "skip" | "raise"
) -> dict[str, MarkdownResult]:
    """폴더 안의 지원 파일들을 모두 변환한다.

    out_dir 를 주면 같은 이름의 .md 파일로 저장한다.
    반환값: {원본경로: MarkdownResult} 딕셔너리.
    """
    src = Path(src_dir)
    out = Path(out_dir).resolve() if out_dir is not None else None
    allow = {e.lower() for e in (exts or SUPPORTED_EXTS)}
    files = (src.rglob("*") if recursive else src.glob("*"))
    results: dict[str, MarkdownResult] = {}

    for f in sorted(files):
        if not f.is_file() or f.suffix.lower() not in allow:
            continue
        # 출력 폴더가 입력 폴더 안에 있을 때, 이미 만든 .md 를 다시 변환하지 않도록.
        if out is not None and out in f.resolve().parents:
            continue
        try:
            md = convert(
                f, reduce=reduce, aggressive=aggressive,
                llm=llm, llm_model=llm_model,
            )
        except Exception:
            if on_error == "raise":
                raise
            continue
        if out is not None:
            # 원본 확장자를 보존해 이름 충돌 방지: report.pdf → report.pdf.md
            rel = f.relative_to(src)
            md.save(out / rel.parent / (rel.name + ".md"))
        results[str(f)] = md
    return results
