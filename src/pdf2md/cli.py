"""명령줄 인터페이스.

    pdf2md report.pdf                 # 표준출력으로 Markdown
    pdf2md report.pdf -o report.md    # 파일로 저장
    pdf2md docs/ -o out_md/           # 폴더 통째로 변환
    pdf2md report.pdf --tokens        # 변환 후 토큰 수만 출력
    pdf2md report.pdf --aggressive    # 공백까지 더 줄이기
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from . import __version__
from .core import convert, convert_dir


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(
        prog="pdf2md",
        description="PDF·Word·이미지 등을 토큰 절약형 Markdown 으로 변환합니다.",
    )
    p.add_argument("source", help="변환할 파일/폴더 경로 또는 URL")
    p.add_argument("-o", "--out", help="출력 파일(파일 입력) 또는 출력 폴더(폴더 입력)")
    p.add_argument("--no-reduce", action="store_true", help="토큰 절감 끄기")
    p.add_argument("--aggressive", action="store_true", help="공백까지 더 공격적으로 축소")
    p.add_argument("--tokens", action="store_true", help="Markdown 대신 토큰 수만 출력")
    p.add_argument("--no-recursive", action="store_true", help="폴더를 하위까지 훑지 않음")
    p.add_argument("-V", "--version", action="version", version=f"pdf2md {__version__}")
    args = p.parse_args(argv)

    reduce = not args.no_reduce
    src = Path(args.source)

    # 폴더 입력 → 일괄 변환
    if src.is_dir():
        results = convert_dir(
            src, args.out, recursive=not args.no_recursive,
            reduce=reduce, aggressive=args.aggressive,
        )
        total = sum(r.tokens for r in results.values())
        dest = f" → {args.out}" if args.out else ""
        print(f"변환 완료: {len(results)}개 파일{dest} (총 ~{total} 토큰)", file=sys.stderr)
        return 0

    # 단일 파일/URL
    md = convert(src, reduce=reduce, aggressive=args.aggressive)

    if args.tokens:
        print(md.tokens)
        return 0

    if args.out:
        path = md.save(args.out)
        print(f"저장 완료: {path}  (~{md.tokens} 토큰)", file=sys.stderr)
    else:
        sys.stdout.write(str(md))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
