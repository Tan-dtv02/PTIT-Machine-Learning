"""Làm sạch: chuẩn Unicode NFC, che SĐT/email/link, bỏ câu rỗng, vô nghĩa, trùng.

Chạy:  python src/02.lam_sach.py   (trong thư mục DMX)
Vào:   data/01.raw/reviews.csv
Ra:    data/02.clean/reviews.csv  (giữ đủ các cột của dữ liệu thô; câu chữ của khách chỉ sửa bề mặt)
"""
import re
import sys
import unicodedata
from pathlib import Path

import pandas as pd

sys.stdout.reconfigure(encoding="utf-8")  # để terminal Windows in được tiếng Việt

DATA = Path(__file__).resolve().parents[1] / "data"  # src/ nằm cạnh data/; chạy từ thư mục nào cũng được
RAW, CLEAN = DATA / "01.raw", DATA / "02.clean"

EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+")
LINK = re.compile(r"https?://\S+|www\.\S+")
SDT = re.compile(r"(?<!\d)(?:\+?84|0)[1-9](?:[\s.\-]?\d){7,9}(?!\d)")


def lam_sach(cau):
    if not isinstance(cau, str) or not cau.strip():
        return ""
    cau = unicodedata.normalize("NFC", cau)
    cau = SDT.sub("[sđt]", LINK.sub("[link]", EMAIL.sub("[email]", cau)))
    return re.sub(r"\s+", " ", cau).strip()


def co_nghia(cau):
    """Phải có ít nhất 1 chữ cái; bỏ câu chỉ có 1 ký tự như 'a', '.'."""
    tu = cau.split()
    return bool(re.search(r"[a-zA-ZÀ-ỹ]", cau)) and not (len(tu) == 1 and len(tu[0]) < 2)


def khoa_so_trung(cau):
    """Viết thường, bỏ dấu câu: 'Tốt!' và 'tốt' là một."""
    return re.sub(r"\s+", " ", re.sub(r"[^\w\s]", "", cau.lower())).strip()


def main():
    df = pd.read_csv(RAW / "reviews.csv")
    n0 = len(df)
    df["noi_dung"] = df["noi_dung"].apply(lam_sach)
    df = df[df["noi_dung"] != ""]
    n1 = len(df)
    df = df[df["noi_dung"].apply(co_nghia)]
    n2 = len(df)
    df = df[~df["noi_dung"].apply(khoa_so_trung).duplicated()]
    CLEAN.mkdir(exist_ok=True)
    df.to_csv(CLEAN / "reviews.csv", index=False, encoding="utf-8-sig")
    print(f"Ban đầu {n0} | rỗng -{n0 - n1} | vô nghĩa -{n1 - n2} | trùng -{n2 - len(df)} | còn {len(df)}")
    print(f"Đã lưu {len(df)} câu vào {CLEAN / 'reviews.csv'}")


if __name__ == "__main__":
    main()
