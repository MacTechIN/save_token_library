"""pdf2md 빠른 사용 예제.

실행:  python examples/quickstart.py <변환할_파일경로>
"""
import sys
import pdf2md

if len(sys.argv) < 2:
    print("사용법: python examples/quickstart.py <파일경로 또는 URL>")
    raise SystemExit(1)

src = sys.argv[1]

# 1) 변환 (토큰 절감 자동 적용)
md = pdf2md.convert(src)

# 2) 결과 출력 + 정보
print(md)
print("\n" + "=" * 50)
print(f"원본   : {md.source}")
print(f"제목   : {md.title}")
print(f"토큰수 : {md.tokens}")

# 3) 같은 폴더에 .md 로 저장
saved = md.save("output.md")
print(f"저장   : {saved}")

# 4) (선택) 이미지 설명까지 원하면:
#   from openai import OpenAI
#   md = pdf2md.convert(src, llm=OpenAI(), llm_model="gpt-4o")
