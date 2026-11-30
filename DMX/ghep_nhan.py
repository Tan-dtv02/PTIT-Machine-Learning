"""Ghép nhãn vào dữ liệu sạch và tách các câu chưa có nhãn để gửi Claude gán.

Chạy:  python ghep_nhan.py
Vào:   data/02.clean_reviews.csv
       data/nhan.csv              nhãn gán từ trước, khớp theo nội dung (tệp này không có review_id)
       data/claude_dot/*.csv      nhãn Claude gán thêm theo đợt: review_id,nhan,phan_van (nếu có)
Ra:    data/03.labeled.csv        dữ liệu sạch + cột nhan, nguon_nhan, phan_van
       data/can_gan.csv           câu chưa có nhãn (review_id,noi_dung), đã xáo ngẫu nhiên
"""
import sys
from pathlib import Path

import pandas as pd

from clean_reviews import clean, match_key

sys.stdout.reconfigure(encoding="utf-8")

DATA = Path(__file__).resolve().parent / "data"
MUC_TIEU = {1: 15000, -1: 9000, 0: 6000}  # tích cực : tiêu cực : trung tính = 5 : 3 : 2
# Nhãn cũ: 'ai' là Claude gán, 'nguoi' là người gán. 'sao' (1–2 sao tự gán -1 theo số sao) bỏ, coi như chưa gán.
NGUON = {"nguoi": "nguoi", "ai": "claude"}


def nhan_cu():
    cu = pd.read_csv(DATA / "nhan.csv")
    cu = cu[cu["nguon_nhan"].isin(NGUON)].copy()
    cu["nguon_nhan"] = cu["nguon_nhan"].map(NGUON)
    cu["khoa"] = cu["noi_dung"].apply(clean).apply(match_key)
    # Một nội dung có cả nhãn người và nhãn Claude thì lấy nhãn người
    cu = cu.sort_values("nguon_nhan", key=lambda s: s.ne("nguoi"), kind="stable")
    return cu.drop_duplicates("khoa")[["khoa", "nhan", "nguon_nhan", "phan_van"]]


def main():
    df = pd.read_csv(DATA / "02.clean_reviews.csv")
    df["khoa"] = df["noi_dung"].apply(match_key)
    df = df.merge(nhan_cu(), on="khoa", how="left").drop(columns="khoa")

    # Nhãn Claude gán thêm theo đợt, chỉ điền vào câu chưa có nhãn
    dot = sorted((DATA / "claude_dot").glob("*.csv"))
    if dot:
        moi = pd.concat(pd.read_csv(f) for f in dot).drop_duplicates("review_id", keep="last")
        moi = moi.set_index("review_id")
        chua = df["nhan"].isna() & df["review_id"].isin(moi.index)
        df.loc[chua, "nhan"] = df.loc[chua, "review_id"].map(moi["nhan"])
        df.loc[chua, "phan_van"] = df.loc[chua, "review_id"].map(moi["phan_van"])
        df.loc[chua, "nguon_nhan"] = "claude"
        print(f"Đọc {len(dot)} đợt Claude, điền thêm {chua.sum()} nhãn")

    df["nhan"] = df["nhan"].astype("Int64")
    df["phan_van"] = df["phan_van"].astype("Int64")
    df["nguon_nhan"] = df["nguon_nhan"].fillna("chua_gan")
    df.to_csv(DATA / "03.labeled.csv", index=False, encoding="utf-8-sig")

    can_gan = df[df["nhan"].isna()].sample(frac=1, random_state=42)[["review_id", "noi_dung"]]
    can_gan.to_csv(DATA / "can_gan.csv", index=False, encoding="utf-8-sig")

    print(pd.crosstab(df["nguon_nhan"], df["nhan"].fillna(9).map({-1: "tiêu cực", 0: "trung tính", 1: "tích cực",
                                                                  9: "chưa gán"}), margins=True, margins_name="Tổng"))
    da_co = df["nhan"].value_counts()
    for nhan, ten in [(1, "tích cực"), (-1, "tiêu cực"), (0, "trung tính")]:
        thieu = max(MUC_TIEU[nhan] - da_co.get(nhan, 0), 0)
        print(f"{ten}: có {da_co.get(nhan, 0)} / cần {MUC_TIEU[nhan]} -> thiếu {thieu}")
    print(f"Câu chưa có nhãn (data/can_gan.csv): {len(can_gan)}")


if __name__ == "__main__":
    main()
