# pdf2md

> **PDF · Word · 이미지 등 문서를 LLM 토큰 절약형 Markdown 으로 바꿔주는 초간단 라이브러리**
> Microsoft [markitdown](https://github.com/microsoft/markitdown) 을 변환 엔진으로 감싸,
> "한 줄로 변환 + 토큰 절감 + 토큰 카운팅"까지 되도록 단순화했습니다.

---

## 왜 만들었나

LLM 에 PDF/워드/이미지를 그대로 넣을 수 없고, 텍스트로 풀면 **빈 줄·공백·잡음 때문에 토큰이 낭비**됩니다.
`pdf2md` 는 다양한 문서를 **구조(제목·목록·표·링크)를 살린 Markdown** 으로 바꾸고,
바로 **토큰 절감(slim)** 처리까지 해서 LLM 비용을 줄여줍니다.

| 항목 | 내용 |
|---|---|
| 한 줄 변환 | `pdf2md.convert("a.pdf")` |
| 지원 형식 | PDF, DOCX/DOC, PPTX, XLSX/XLS, 이미지(JPG/PNG), HTML, CSV/JSON/XML, EPUB, ZIP, ipynb, Outlook msg |
| 토큰 절감 | 변환 직후 자동 적용(코드블록·표는 보존) |
| 토큰 카운팅 | `tiktoken` 있으면 정확, 없으면 자동 근사 |
| 이미지 설명 | OpenAI 등 LLM 클라이언트로 캡션 생성(선택) |
| CLI | `pdf2md report.pdf -o report.md` |

---

## 설치

### 1) 원격에서 바로 설치 (GitHub) — 추천

별도 PyPI 등록 없이 **깃 저장소에서 바로** 설치할 수 있습니다.

```bash
pip install "git+https://github.com/MacTechIN/save_token_library.git"
```

옵션 기능까지:

```bash
# 정확한 토큰 카운팅(tiktoken) + 이미지 LLM 캡션(openai)
pip install "pdf2md[all] @ git+https://github.com/MacTechIN/save_token_library.git"
```

> 설치되는 import 패키지 이름은 `pdf2md` 입니다 (저장소 이름과 다름).
> 즉 설치 후엔 `import pdf2md` 로 사용합니다.

### 2) 로컬 소스에서 설치

```bash
git clone https://github.com/MacTechIN/save_token_library.git
cd save_token_library
pip install -e .          # 개발용(editable)
# 또는
pip install .
```

### 3) (선택) PyPI 에 올린 뒤

```bash
pip install pdf2md
```

> **요구 사항**: Python 3.10+
> 이미지 EXIF 메타데이터까지 뽑으려면 [`exiftool`](https://exiftool.org/) 을 설치하면 됩니다(선택).

---

## 빠른 시작 (Python)

```python
import pdf2md

# 1) 파일 → Markdown 문자열
md = pdf2md.convert("report.pdf")
print(md)                # 결과 객체는 문자열처럼 그대로 사용 가능

# 2) 토큰 수 확인
print(md.tokens)         # 예: 1234

# 3) 파일로 저장
md.save("report.md")

# 4) 변환과 동시에 저장 (한 줄)
pdf2md.convert("manual.docx", out="manual.md")

# 5) 폴더 통째로 변환 → out_md/ 에 같은 이름 .md 로 저장
results = pdf2md.convert_dir("docs/", "out_md/")
print(len(results), "개 변환")
```

### 결과 객체 (`MarkdownResult`)

`convert()` 가 돌려주는 값은 `str` 의 하위 클래스라 **어디서든 문자열처럼** 쓰면서
부가 정보를 갖습니다.

| 속성/메서드 | 설명 |
|---|---|
| `str(md)` / `print(md)` | Markdown 본문 |
| `md.tokens` | (추정) 토큰 수 |
| `md.title` | 문서 제목(있으면) |
| `md.source` | 원본 경로/URL |
| `md.save(path)` | 파일로 저장하고 경로 반환 |

---

## 토큰 절감 (slim)

변환 결과는 기본적으로 자동 절감됩니다. 직접 제어하려면:

```python
# 절감 끄기(원본 그대로)
md = pdf2md.convert("report.pdf", reduce=False)

# 더 공격적으로(코드/표 밖 다중 공백까지 1칸으로)
md = pdf2md.convert("report.pdf", aggressive=True)

# 이미 가진 Markdown 문자열만 다듬기
from pdf2md import slim, count_tokens
clean = slim(raw_markdown, aggressive=True)
print(count_tokens(clean))
```

절감 규칙(요약):
- 줄 끝 공백 제거, HTML 주석 제거
- 빈 줄 3줄 이상 → 1줄로 축소, 문서 양끝 정리
- `aggressive=True` 면 다중 공백을 1칸으로 (단, **코드블록 ```과 표는 보존**)

---

## 이미지 → 설명문 (LLM 캡션, 선택)

이미지는 기본적으로 EXIF 메타데이터 위주로 변환됩니다.
LLM 클라이언트를 넘기면 **이미지 내용을 설명하는 캡션**을 추가합니다.

```bash
pip install "pdf2md[llm] @ git+https://github.com/wooriszhome/pdf2md.git"
```

```python
import pdf2md
from openai import OpenAI

client = OpenAI()   # OPENAI_API_KEY 환경변수 필요

md = pdf2md.convert(
    "diagram.png",
    llm=client,
    llm_model="gpt-4o",
    llm_prompt="이 이미지를 한국어로 자세히 설명해줘.",   # 선택
)
print(md)
```

---

## 명령줄(CLI)

설치하면 `pdf2md` 명령이 생깁니다.

```bash
pdf2md report.pdf                 # 표준출력으로 Markdown
pdf2md report.pdf -o report.md    # 파일로 저장
pdf2md docs/ -o out_md/           # 폴더 통째로 변환
pdf2md report.pdf --tokens        # 토큰 수만 출력
pdf2md report.pdf --aggressive    # 공백까지 더 줄이기
pdf2md report.pdf --no-reduce     # 절감 없이 원본 변환
```

| 옵션 | 설명 |
|---|---|
| `-o, --out` | 출력 파일(파일 입력) / 출력 폴더(폴더 입력) |
| `--no-reduce` | 토큰 절감 끄기 |
| `--aggressive` | 공백까지 공격적으로 축소 |
| `--tokens` | Markdown 대신 토큰 수만 출력 |
| `--no-recursive` | 폴더를 하위까지 훑지 않음 |
| `-V, --version` | 버전 |

---

## API 레퍼런스

```python
convert(source, *, out=None, reduce=True, aggressive=False,
        llm=None, llm_model="gpt-4o", llm_prompt=None) -> MarkdownResult

convert_dir(src_dir, out_dir=None, *, recursive=True, exts=None,
            reduce=True, aggressive=False, llm=None, llm_model="gpt-4o",
            on_error="skip") -> dict[str, MarkdownResult]

slim(markdown, *, aggressive=False) -> str
count_tokens(text, model="gpt-4o") -> int      # tiktoken 있으면 정확
estimate_tokens(text) -> int                   # 항상 동작(근사)
```

---

## 동작 원리

```
입력 파일 ──▶ markitdown(변환 엔진) ──▶ slim(토큰 절감) ──▶ MarkdownResult
   PDF/DOCX/이미지/…        구조 보존 Markdown        군더더기 제거        문자열+토큰정보
```

- **변환**: Microsoft `markitdown` 의 포맷별 컨버터(PDF=pdfminer, DOCX=mammoth, 이미지=exiftool+LLM 등)를 그대로 활용.
- **절감/카운팅/배치/간편 API**: 이 라이브러리(`pdf2md`)가 추가.

---

## 라이선스

MIT. 변환 엔진인 [markitdown](https://github.com/microsoft/markitdown) 역시 MIT 라이선스입니다.
