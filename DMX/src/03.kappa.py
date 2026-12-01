"""Đo độ đồng thuận (Cohen's kappa) giữa người và AI gán độc lập cùng một mẫu câu.

Chạy:  python src/03.kappa.py   (trong thư mục DMX)
Vào:   data/03.labeled/kappa/mau_300.xlsx     nhãn người, vòng 1 (cột nhan_v1 là nhãn gán lần đầu)
       data/03.labeled/kappa/mau_vong2.xlsx   nhãn người, vòng 2 (cột nhan), mẫu mới sau khi sửa luật
       data/03.labeled/kappa/mau_*_ai.csv     nhãn AI gán cùng mẫu (nhan_ai)
"""
import sys
from pathlib import Path

import pandas as pd

sys.stdout.reconfigure(encoding="utf-8")

MAU = Path(__file__).resolve().parents[1] / "data" / "03.labeled" / "kappa"


def kappa(a, b):
    """kappa = (po - pe) / (1 - pe); po: tỉ lệ khớp thật, pe: tỉ lệ khớp nếu hai bên gán ngẫu nhiên."""
    t = pd.crosstab(a, b).reindex(index=[-1, 0, 1], columns=[-1, 0, 1], fill_value=0).values
    n = t.sum()
    po = t.trace() / n
    pe = (t.sum(axis=0) * t.sum(axis=1)).sum() / n**2
    return n, po, (po - pe) / (1 - pe)


for ten, tep, cot in [("Vòng 1", "mau_300", "nhan_v1"), ("Vòng 2", "mau_vong2", "nhan")]:
    nguoi = pd.read_excel(MAU / f"{tep}.xlsx", sheet_name="gan_nhan")
    ai = pd.read_csv(MAU / f"{tep}_ai.csv")
    d = nguoi.merge(ai, on="ma_noi_dung").dropna(subset=[cot])  # bỏ câu người chưa gán
    n, khop, k = kappa(d[cot].astype(int), d["nhan_ai"])
    print(f"{ten}: {n} câu | khớp {khop:.1%} | kappa {k:.3f}")
