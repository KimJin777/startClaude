import pandas as pd
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_ALIGN_VERTICAL
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
import os

folder = os.path.dirname(os.path.abspath(__file__))
df = pd.read_csv(os.path.join(folder, "전체매출통합.csv"), encoding="utf-8-sig")
df["매출액"] = pd.to_numeric(df["매출액"])
df["수량"]   = pd.to_numeric(df["수량"])

# ── 데이터 계산 ──────────────────────────────────────────────────
grand_total   = df["매출액"].sum()
branch_sales  = (df.groupby("지점명")["매출액"].sum()
                   .sort_values(ascending=False)
                   .reset_index())
branch_sales["지점명"] = branch_sales["지점명"].str.replace("_매출", "", regex=False)
top_products  = (df.groupby("상품명")["수량"].sum()
                   .sort_values(ascending=False)
                   .head(4)
                   .reset_index())
best_branch   = branch_sales.iloc[0]
worst_branch  = branch_sales.iloc[-1]
best_product  = top_products.iloc[0]

# ── 헬퍼 함수 ───────────────────────────────────────────────────
DARK_BLUE  = RGBColor(0x1e, 0x40, 0xaf)
MID_BLUE   = RGBColor(0x25, 0x63, 0xeb)
LIGHT_BLUE = RGBColor(0xdb, 0xea, 0xfe)
WHITE      = RGBColor(0xFF, 0xFF, 0xFF)
GRAY_TEXT  = RGBColor(0x6B, 0x72, 0x80)

def set_cell_bg(cell, hex_color):
    tc   = cell._tc
    tcPr = tc.get_or_add_tcPr()
    shd  = OxmlElement("w:shd")
    shd.set(qn("w:val"),   "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"),  hex_color)
    tcPr.append(shd)

def add_paragraph(doc, text, size=11, bold=False, color=None,
                  align=WD_ALIGN_PARAGRAPH.LEFT, space_before=0, space_after=4):
    p = doc.add_paragraph()
    p.alignment = align
    p.paragraph_format.space_before = Pt(space_before)
    p.paragraph_format.space_after  = Pt(space_after)
    run = p.add_run(text)
    run.font.size = Pt(size)
    run.font.bold = bold
    if color:
        run.font.color.rgb = color
    return p

# ── 문서 생성 ───────────────────────────────────────────────────
doc = Document()

# 여백 설정 (좁게)
for section in doc.sections:
    section.top_margin    = Cm(1.8)
    section.bottom_margin = Cm(1.8)
    section.left_margin   = Cm(2.2)
    section.right_margin  = Cm(2.2)

# ── 제목 영역 ───────────────────────────────────────────────────
add_paragraph(doc, "2026년 3월 매출 현황 보고서",
              size=20, bold=True, color=DARK_BLUE,
              align=WD_ALIGN_PARAGRAPH.CENTER, space_after=2)
add_paragraph(doc, "보고일: 2026년 5월 20일  |  작성: 마케팅팀",
              size=10, color=GRAY_TEXT,
              align=WD_ALIGN_PARAGRAPH.CENTER, space_after=10)

# 구분선
doc.add_paragraph("─" * 68).paragraph_format.space_after = Pt(8)

# ── 1. 핵심 요약 카드 ────────────────────────────────────────────
add_paragraph(doc, "■  핵심 요약", size=12, bold=True, color=DARK_BLUE, space_after=4)

summary_tbl = doc.add_table(rows=1, cols=3)
summary_tbl.style = "Table Grid"
labels = ["전체 총 매출액", "최고 매출 지점", "최저 매출 지점"]
values = [
    f"{grand_total:,.0f} 원",
    f"{best_branch['지점명']}  ({best_branch['매출액']/1e8:.2f}억)",
    f"{worst_branch['지점명']}  ({worst_branch['매출액']/1e8:.2f}억)",
]
for i, cell in enumerate(summary_tbl.rows[0].cells):
    set_cell_bg(cell, "1e40af")
    cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
    p_label = cell.paragraphs[0]
    p_label.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r_label = p_label.add_run(labels[i] + "\n")
    r_label.font.size  = Pt(9)
    r_label.font.color.rgb = WHITE
    r_label.font.bold  = False
    r_val = p_label.add_run(values[i])
    r_val.font.size    = Pt(11)
    r_val.font.bold    = True
    r_val.font.color.rgb = WHITE
    p_label.paragraph_format.space_before = Pt(4)
    p_label.paragraph_format.space_after  = Pt(4)

doc.add_paragraph("").paragraph_format.space_after = Pt(6)

# ── 2. 지점별 매출 표 ────────────────────────────────────────────
add_paragraph(doc, "■  지점별 총 매출액", size=12, bold=True, color=DARK_BLUE, space_after=4)

cols = ["순위", "지점명", "총 매출액 (원)", "비중 (%)"]
tbl = doc.add_table(rows=1 + len(branch_sales), cols=4)
tbl.style = "Table Grid"
col_widths = [Cm(1.4), Cm(3.2), Cm(5.5), Cm(2.5)]

# 헤더
hdr_cells = tbl.rows[0].cells
for i, (cell, col) in enumerate(zip(hdr_cells, cols)):
    set_cell_bg(cell, "2563eb")
    cell.width = col_widths[i]
    p = cell.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run(col)
    run.font.size  = Pt(10)
    run.font.bold  = True
    run.font.color.rgb = WHITE

# 데이터 행
for idx, row in branch_sales.iterrows():
    cells = tbl.rows[idx + 1].cells
    ratio = row["매출액"] / grand_total * 100
    data  = [str(idx + 1), row["지점명"],
             f"{row['매출액']:,.0f}", f"{ratio:.1f}%"]
    bg = "dbeafe" if idx % 2 == 0 else "eff6ff"
    for i, (cell, val) in enumerate(zip(cells, data)):
        set_cell_bg(cell, bg)
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER if i != 1 else WD_ALIGN_PARAGRAPH.LEFT
        run = p.add_run(val)
        run.font.size = Pt(10)
        if idx == 0:
            run.font.bold = True
            run.font.color.rgb = DARK_BLUE

doc.add_paragraph("").paragraph_format.space_after = Pt(6)

# ── 3. 판매 상위 상품 ────────────────────────────────────────────
add_paragraph(doc, "■  판매량 상위 상품 Top 4 (수량 기준)",
              size=12, bold=True, color=DARK_BLUE, space_after=4)

ptbl = doc.add_table(rows=1 + len(top_products), cols=3)
ptbl.style = "Table Grid"
p_hdrs = ["순위", "상품명", "판매 수량 (개)"]
for i, (cell, h) in enumerate(zip(ptbl.rows[0].cells, p_hdrs)):
    set_cell_bg(cell, "2563eb")
    p = cell.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run(h)
    run.font.size = Pt(10); run.font.bold = True; run.font.color.rgb = WHITE

for idx, row in top_products.iterrows():
    cells = ptbl.rows[idx + 1].cells
    bg = "dbeafe" if idx % 2 == 0 else "eff6ff"
    for i, (cell, val) in enumerate(zip(cells,
            [f"{idx+1}위", row["상품명"], f"{int(row['수량']):,}"])):
        set_cell_bg(cell, bg)
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = p.add_run(val)
        run.font.size = Pt(10)

doc.add_paragraph("").paragraph_format.space_after = Pt(6)

# ── 4. 종합 의견 ─────────────────────────────────────────────────
add_paragraph(doc, "■  종합 의견", size=12, bold=True, color=DARK_BLUE, space_after=4)

opinions = [
    f"• 3월 전체 매출은 {grand_total/1e8:.2f}억 원으로 집계되었습니다.",
    f"• {best_branch['지점명']}이 {best_branch['매출액']/1e8:.2f}억 원으로 1위를 기록하였으며, "
    f"{worst_branch['지점명']}({worst_branch['매출액']/1e8:.2f}억 원)과의 격차가 큰 편입니다.",
    f"• 판매 수량 기준으로는 {best_product['상품명']}이 {int(best_product['수량']):,}개로 가장 많이 판매되었습니다.",
    "• 하위 지점에 대한 원인 분석 및 지원 방안 마련이 필요합니다.",
]
for op in opinions:
    p = doc.add_paragraph(op)
    p.paragraph_format.space_after  = Pt(3)
    p.paragraph_format.left_indent  = Cm(0.3)
    p.runs[0].font.size = Pt(10.5)

# 저장
out_path = os.path.join(folder, "2026년3월_매출요약보고서.docx")
doc.save(out_path)
print(f"저장 완료: {out_path}")
