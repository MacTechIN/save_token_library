"""실제 PDF/DOCX/이미지/HTML 파일을 생성해 pdf2md 전 기능을 점검하는 스모크 테스트."""
import tempfile
from pathlib import Path

import pdf2md
from pdf2md import slim, count_tokens, estimate_tokens

tmp = Path(tempfile.mkdtemp(prefix="pdf2md_"))
print("작업 폴더:", tmp)


def make_pdf(p: Path):
    from reportlab.pdfgen import canvas
    c = canvas.Canvas(str(p))
    c.drawString(72, 720, "Hello pdf2md")
    c.drawString(72, 700, "This is a test PDF document.")
    c.save()


def make_docx(p: Path):
    from docx import Document
    d = Document()
    d.add_heading("Title Heading", level=1)
    d.add_paragraph("First paragraph of the word file.")
    d.add_heading("Section", level=2)
    d.add_paragraph("Bullet item one.")
    t = d.add_table(rows=2, cols=2)
    t.cell(0, 0).text = "A"; t.cell(0, 1).text = "B"
    t.cell(1, 0).text = "1"; t.cell(1, 1).text = "2"
    d.save(str(p))


def make_png(p: Path):
    from PIL import Image
    Image.new("RGB", (40, 20), (123, 200, 50)).save(p)


def make_html(p: Path):
    p.write_text(
        "<h1>HTML Title</h1><p>Para <b>bold</b>.</p>"
        "<ul><li>a</li><li>b</li></ul>",
        encoding="utf-8",
    )


# --- 1. 순수 함수 -----------------------------------------------------------
raw = "# T\n\n\n\n\nx    y   <!-- c -->\n\n\n\n```\nkeep   spaces\n```\n\n\n"
s = slim(raw, aggressive=True)
assert "\n\n\n" not in s, "빈 줄 3개 이상이 남음"
assert "keep   spaces" in s, "코드블록 내부 공백이 보존되지 않음"
assert "x y" in s, "aggressive 공백 축소 실패"
assert estimate_tokens("한글 abc") > 0
assert count_tokens("hello world") > 0
print("[OK] slim / count_tokens / estimate_tokens")

# --- 2. 포맷별 변환 ---------------------------------------------------------
make_pdf(tmp / "doc.pdf")
make_docx(tmp / "doc.docx")
make_png(tmp / "img.png")
make_html(tmp / "page.html")

for name, needle in [
    ("doc.pdf", "pdf2md"),
    ("doc.docx", "Title Heading"),
    ("page.html", "HTML Title"),
]:
    md = pdf2md.convert(tmp / name)
    assert needle in md, f"{name}: '{needle}' 가 변환 결과에 없음\n---\n{md}\n---"
    assert md.tokens > 0
    print(f"[OK] convert {name:10s} → ~{md.tokens} 토큰, title={md.title!r}")

# 이미지는 LLM 없이도 에러 없이 변환되어야 함(메타데이터 위주)
img_md = pdf2md.convert(tmp / "img.png")
print(f"[OK] convert img.png    → ~{img_md.tokens} 토큰 (LLM 없이)")

# --- 3. 저장 / out= ---------------------------------------------------------
out = pdf2md.convert(tmp / "doc.docx", out=tmp / "doc.md")
assert (tmp / "doc.md").exists(), "out= 저장 실패"
print("[OK] convert(out=) 저장")

# --- 4. 폴더 일괄 -----------------------------------------------------------
results = pdf2md.convert_dir(tmp, tmp / "md_out")
assert len(results) >= 4, f"폴더 변환 개수 부족: {len(results)}"
mdfiles = list((tmp / "md_out").rglob("*.md"))
assert len(mdfiles) == len(results), (
    f"이름 충돌로 .md 누락: 변환 {len(results)} vs 저장 {len(mdfiles)}"
)
print(f"[OK] convert_dir → {len(results)}개 변환, {len(mdfiles)}개 .md 저장(충돌 없음)")

# --- 5. 토큰 절감 효과 비교 -------------------------------------------------
big = pdf2md.convert(tmp / "doc.docx", reduce=False)
small = pdf2md.convert(tmp / "doc.docx", reduce=True)
print(f"[OK] 절감 전 {big.tokens} → 절감 후 {small.tokens} 토큰")

print("\n=== 모든 스모크 테스트 통과 ===")
