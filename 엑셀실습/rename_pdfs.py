import os
import re
import pdfplumber

folder = os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "PDF정리"
)

# make_pdfs.py 에서 사용한 것과 동일한 데이터 (순서 = 계약번호)
contracts = {
    1:  {"거래처": "한빛솔루션",  "날짜": "202601"},
    2:  {"거래처": "미래테크",    "날짜": "202601"},
    3:  {"거래처": "그린마케팅",  "날짜": "202602"},
    4:  {"거래처": "다온물류",    "날짜": "202602"},
    5:  {"거래처": "블루디자인",  "날짜": "202602"},
    6:  {"거래처": "스마트오피스","날짜": "202603"},
    7:  {"거래처": "클라우드원",  "날짜": "202603"},
    8:  {"거래처": "파인컨설팅",  "날짜": "202603"},
    9:  {"거래처": "네오프린팅",  "날짜": "202604"},
    10: {"거래처": "이지에듀",    "날짜": "202604"},
}

def get_contract_number(pdf_path):
    with pdfplumber.open(pdf_path) as pdf:
        text = pdf.pages[0].extract_text() or ""
    # "2026-001" ~ "2026-010" 패턴으로 번호 추출
    m = re.search(r"2026-(\d+)", text)
    return int(m.group(1)) if m else None

pdf_files = [f for f in os.listdir(folder) if f.lower().endswith(".pdf")]

print("=== PDF 파일 이름 정리 ===\n")
renamed, failed = 0, 0

for filename in sorted(pdf_files):
    path = os.path.join(folder, filename)
    try:
        num = get_contract_number(path)
        if num is None or num not in contracts:
            raise ValueError(f"계약번호 인식 불가")

        info     = contracts[num]
        new_name = f"{info['날짜']}_{info['거래처']}_계약서.pdf"
        new_path = os.path.join(folder, new_name)

        os.rename(path, new_path)
        print(f"  {filename}")
        print(f"    → {new_name}\n")
        renamed += 1

    except Exception as e:
        print(f"  [실패] {filename}: {e}\n")
        failed += 1

print(f"완료: {renamed}개 변경  /  {failed}개 실패")
