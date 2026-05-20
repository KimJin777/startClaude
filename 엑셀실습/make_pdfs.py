import os
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.units import cm

# 한글 폰트 등록
font_paths = [
    "C:/Windows/Fonts/malgun.ttf",
    "C:/Windows/Fonts/NanumGothic.ttf",
]
font_name = None
for fp in font_paths:
    if os.path.exists(fp):
        pdfmetrics.registerFont(TTFont("KorFont", fp))
        font_name = "KorFont"
        break
if not font_name:
    raise RuntimeError("한글 폰트를 찾을 수 없습니다.")

# ── 계약서 데이터 ──────────────────────────────────────────────
contracts = [
    {"거래처명": "(주)한빛솔루션",   "계약일": "2026-01-05", "금액": "12,500,000",  "품목": "소프트웨어 유지보수"},
    {"거래처명": "미래테크(주)",      "계약일": "2026-01-18", "금액": "8,800,000",   "품목": "서버 임대 서비스"},
    {"거래처명": "(주)그린마케팅",    "계약일": "2026-02-03", "금액": "5,000,000",   "품목": "온라인 광고 대행"},
    {"거래처명": "다온물류(주)",      "계약일": "2026-02-14", "금액": "22,000,000",  "품목": "물류 운송 계약"},
    {"거래처명": "(주)블루디자인",    "계약일": "2026-02-27", "금액": "3,300,000",   "품목": "브랜드 디자인 용역"},
    {"거래처명": "스마트오피스(주)",  "계약일": "2026-03-06", "금액": "15,000,000",  "품목": "사무기기 렌탈"},
    {"거래처명": "(주)클라우드원",    "계약일": "2026-03-12", "금액": "9,600,000",   "품목": "클라우드 스토리지"},
    {"거래처명": "파인컨설팅(주)",    "계약일": "2026-03-20", "금액": "6,000,000",   "품목": "경영 컨설팅"},
    {"거래처명": "(주)네오프린팅",    "계약일": "2026-04-02", "금액": "1,980,000",   "품목": "인쇄물 제작"},
    {"거래처명": "이지에듀(주)",      "계약일": "2026-04-15", "금액": "4,400,000",   "품목": "임직원 교육 프로그램"},
]

# 지저분한 파일명
filenames = [
    "scan_001.pdf",
    "rjfocjrPdir.pdf",
    "KakaoTalk_20260318_112847.pdf",
    "tmp_final_최종_진짜최종.pdf",
    "untitled(3).pdf",
    "계약서copy - 복사본.pdf",
    "IMG_20260402_0001.pdf",
    "asdfghjkl.pdf",
    "문서1-수정본(팀장검토후).pdf",
    "契約_Contract_v2_FINAL.pdf",
]

folder = os.path.join(os.path.dirname(os.path.abspath(__file__)), "PDF정리")

def draw_contract(path, data, idx):
    c = canvas.Canvas(path, pagesize=A4)
    W, H = A4

    # 배경 헤더 바
    c.setFillColorRGB(0x1e/255, 0x40/255, 0xaf/255)
    c.rect(0, H - 3.5*cm, W, 3.5*cm, fill=1, stroke=0)

    # 제목
    c.setFillColorRGB(1, 1, 1)
    c.setFont(font_name, 22)
    c.drawCentredString(W/2, H - 2.2*cm, "용  역  계  약  서")
    c.setFont(font_name, 10)
    c.drawCentredString(W/2, H - 3.0*cm, f"계약번호: 2026-{idx:03d}")

    # 본문 시작
    y = H - 4.8*cm
    line_h = 0.75*cm

    def label_value(label, value, y_pos, bold_val=False):
        c.setFillColorRGB(0.3, 0.3, 0.3)
        c.setFont(font_name, 11)
        c.drawString(2.5*cm, y_pos, label)
        c.setFillColorRGB(0x1e/255, 0x40/255, 0xaf/255)
        c.setFont(font_name, 12 if bold_val else 11)
        c.drawString(6.5*cm, y_pos, value)

    # 구분선
    def h_line(y_pos, r=0.8, g=0.8, b=0.8):
        c.setStrokeColorRGB(r, g, b)
        c.line(2.2*cm, y_pos - 0.15*cm, W - 2.2*cm, y_pos - 0.15*cm)

    fields = [
        ("거  래  처  명", data["거래처명"], True),
        ("계  약  일  자", data["계약일"],   False),
        ("계  약  금  액", f"{data['금액']} 원", True),
        ("계  약  품  목", data["품목"],     False),
    ]

    for label, value, bold in fields:
        label_value(label, value, y, bold_val=bold)
        h_line(y)
        y -= line_h * 1.6

    # 계약 내용 박스
    y -= 0.4*cm
    c.setFillColorRGB(0.96, 0.98, 1.0)
    c.roundRect(2.2*cm, y - 5.5*cm, W - 4.4*cm, 5.5*cm, 8, fill=1, stroke=0)

    c.setFillColorRGB(0.1, 0.1, 0.1)
    c.setFont(font_name, 10.5)
    body_lines = [
        "제 1 조 (목적)",
        f"  본 계약은 {data['거래처명']}(이하 '수급인')과 주식회사 마케팅팀(이하 '도급인') 간",
        f"  {data['품목']}에 관한 권리와 의무를 정함을 목적으로 한다.",
        "",
        "제 2 조 (계약 금액)",
        f"  본 계약의 총 금액은 금 {data['금액']}원으로 한다.",
        "  (부가가치세 별도)",
        "",
        "제 3 조 (계약 기간)",
        f"  계약 기간은 {data['계약일']}로부터 1년으로 한다.",
    ]
    text_y = y - 0.5*cm
    for line in body_lines:
        c.drawString(2.8*cm, text_y, line)
        text_y -= 0.52*cm

    # 서명란
    y_sign = 3.5*cm
    c.setStrokeColorRGB(0.6, 0.6, 0.6)
    c.setFillColorRGB(0.2, 0.2, 0.2)
    c.setFont(font_name, 10)

    for x_off, label in [(2.5*cm, "도급인 (갑)"), (W/2 + 0.5*cm, "수급인 (을)")]:
        c.drawString(x_off, y_sign + 1.8*cm, label)
        c.drawString(x_off, y_sign + 1.0*cm, "서  명: ___________________")
        c.drawString(x_off, y_sign + 0.2*cm, "날  인: ___________________")

    # 하단 날짜
    c.setFillColorRGB(0.5, 0.5, 0.5)
    c.setFont(font_name, 9)
    c.drawCentredString(W/2, 1.2*cm, f"작성일: {data['계약일']}  |  본 계약서는 2부 작성하여 각 1부씩 보관한다.")

    c.save()

for i, (filename, data) in enumerate(zip(filenames, contracts), start=1):
    path = os.path.join(folder, filename)
    draw_contract(path, data, i)
    print(f"생성: {filename}")

print("\n완료! 총 10개 PDF 생성")
