"""Chuẩn hóa câu cho TF-IDF: viết thường, dịch teencode theo data/teencode.csv ("ko" -> "không").

Chỉ dùng cho nhánh TF-IDF; ViSoBERT nhận câu gốc vì đã quen văn mạng xã hội.
Để ở src/ vì cả notebook và web cùng dùng: pipeline TF-IDF lưu bằng joblib chỉ nhớ tên hàm,
web phải import được hàm này thì mới đọc lại được mô hình.

Dùng:  from chuan_hoa import chuan_hoa
       TfidfVectorizer(preprocessor=chuan_hoa, ...)
Thử:   python src/chuan_hoa.py   (trong thư mục DMX)
"""
import re
import sys
from pathlib import Path

import pandas as pd

DATA = Path(__file__).resolve().parents[1] / "data"  # src/ nằm cạnh data/; chạy từ thư mục nào cũng được

teen = pd.read_csv(DATA / "teencode.csv", dtype=str, keep_default_na=False)
TEENCODE = dict(zip(teen["viet_tat"].str.strip(), teen["day_du"].str.strip()))  # {"ko": "không", ...}


def chuan_hoa(cau):
    cau = str(cau).lower()
    ket_qua = []
    vi_tri = 0
    for tu in re.finditer(r"\w+", cau):  # duyệt từng từ đứng riêng, giữ nguyên dấu câu và khoảng trắng
        thay = tu.group()
        dung_sau_so = re.search(r"\d\s*$", cau[:tu.start()])  # "50 k", "220 v" là đơn vị, giữ nguyên
        if thay in TEENCODE and not dung_sau_so:
            thay = TEENCODE[thay]
        ket_qua.append(cau[vi_tri:tu.start()] + thay)
        vi_tri = tu.end()
    return "".join(ket_qua) + cau[vi_tri:]


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")  # để terminal Windows in được tiếng Việt
    print(f"Teencode: {len(TEENCODE)} từ")
    for cau in ["Máy có bơm tăng áp nhưng k mạnh", "Mới dùng đc ko lâu nhưng thấy rất OK !",
                "Giá 50 k, dùng điện 220 v", "sp tốt, nv nhiệt tình, oke lun"]:
        print(f"{cau}  ->  {chuan_hoa(cau)}")
