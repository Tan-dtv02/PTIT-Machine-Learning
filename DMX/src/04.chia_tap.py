"""Chia train / val / test, giữ nguyên tỉ lệ ba nhãn ở mỗi tập (chia phân tầng).
Tính trên toàn bộ dữ liệu là 70 / 15 / 15. Val và test chỉ lấy từ lớp tự nhiên (bo_sung = 0) để giữ đúng
phân bố thật; lớp bổ sung (bo_sung = 1) và phần còn lại của lớp tự nhiên đều vào train.

Chạy:  python src/04.chia_tap.py   (trong thư mục DMX)
Vào:   data/03.labeled/reviews.csv
Ra:    data/04.splits/train.csv, val.csv, test.csv   chỉ có review_id, noi_dung, nhan
       (không đưa so_sao vào để mô hình không học từ số sao; cần thêm cột nào thì nối qua review_id với 03.labeled)
"""
import sys
from pathlib import Path

import pandas as pd

sys.stdout.reconfigure(encoding="utf-8")

DATA = Path(__file__).resolve().parents[1] / "data"  # src/ nằm cạnh data/; chạy từ thư mục nào cũng được
LABELED, SPLITS = DATA / "03.labeled", DATA / "04.splits"
SEED = 42  # cố định để ai chạy lại cũng ra đúng các tập này
TEN_NHAN = {-1: "tiêu cực", 0: "trung tính", 1: "tích cực"}
TY_LE = 0.15  # val và test mỗi tập chiếm 15% toàn bộ dữ liệu


def main():
    df = pd.read_csv(LABELED / "reviews.csv", usecols=["review_id", "noi_dung", "nhan", "bo_sung"])
    df = df.sample(frac=1, random_state=SEED)  # xáo trước
    tu_nhien = df[df["bo_sung"] == 0]
    vi_tri = tu_nhien.groupby("nhan").cumcount() / tu_nhien.groupby("nhan")["nhan"].transform("size")  # 0..1 trong từng nhãn
    p = TY_LE * len(df) / len(tu_nhien)  # phần của lớp tự nhiên dành cho mỗi tập val, test

    tap = pd.Series("train", index=df.index)  # mặc định vào train, gồm cả lớp bổ sung
    tap.loc[tu_nhien.index] = pd.cut(vi_tri, [0, 1 - 2 * p, 1 - p, 1], labels=["train", "val", "test"], right=False).astype(str)

    SPLITS.mkdir(exist_ok=True)
    for ten in ["train", "val", "test"]:
        df.loc[tap == ten, ["review_id", "noi_dung", "nhan"]].to_csv(SPLITS / f"{ten}.csv", index=False, encoding="utf-8-sig")

    dem = pd.crosstab(tap.rename("tập"), df["nhan"].map(TEN_NHAN)).rename_axis(columns=None).loc[["train", "val", "test"]]
    tong = dem.sum(axis=1)
    bang = (dem.div(tong, axis=0) * 100).round(1).add_suffix(" %")  # tỉ lệ từng nhãn trong tập
    bang.insert(0, "% tổng", (tong / tong.sum() * 100).round(1))  # tập chiếm bao nhiêu % toàn bộ dữ liệu
    bang.insert(0, "số câu", tong)
    print(f"Đã lưu train.csv, val.csv, test.csv vào {SPLITS}")
    print(f"Tổng {tong.sum()} câu; val và test chỉ lấy từ lớp tự nhiên")
    print(bang)


if __name__ == "__main__":
    main()
