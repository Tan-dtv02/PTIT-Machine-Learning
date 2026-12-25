"""Đối chiếu số của web với notebook: chạy hàm dự đoán của web trên toàn bộ tập test.

Phải ra lại PR-AUC 0,523 (RetailRocket), R² 0,176 (Ta Feng), Macro-F1 0,830 (ĐMX
fine-tune) hoặc 0,806 (ĐMX TF-IDF dự phòng). Lệch là web đang xử lý đầu vào khác
lúc huấn luyện.

Chạy từ thư mục gốc repo:  python app/kiem_tra_web.py
"""

from __future__ import annotations

import logging
import sys
import warnings

warnings.filterwarnings("ignore")
sys.stdout.reconfigure(encoding="utf-8")

import numpy as np  # noqa: E402
from sklearn.metrics import average_precision_score, f1_score, r2_score  # noqa: E402

import mo_hinh  # noqa: E402

# Chạy ngoài Streamlit nên cache báo "No runtime found": bỏ qua các cảnh báo đó.
for ten_logger in list(logging.root.manager.loggerDict):
    if ten_logger.startswith("streamlit"):
        logging.getLogger(ten_logger).setLevel(logging.ERROR)


def kiem_tra(ten: str, gia_tri: float, mong_doi: float) -> bool:
    khop = round(gia_tri, 3) == mong_doi
    print(f"{'OK ' if khop else 'LỆCH'} {ten}: {gia_tri:.4f} (notebook {mong_doi})")
    return khop


ket_qua = []

# Bài 1. RetailRocket: PR-AUC trên test
test = mo_hinh.doc_phien_test()
ket_qua.append(
    kiem_tra("RetailRocket PR-AUC", average_precision_score(test["nhan"], mo_hinh.du_doan_mua(test)), 0.523)
)

# Bài 2. Ta Feng: R² trên thang log, dự đoán = xác suất × log tiền như notebook
khach = mo_hinh.doc_khach()
khach = khach[khach["tap"] == "test"]
y = np.log1p(khach["tien_thang_2"])
ket_qua.append(kiem_tra("Ta Feng R² (thang log)", r2_score(y, mo_hinh.du_doan_log_hurdle(khach)), 0.176))

# Bài 3. ĐMX: macro-F1 trên test, với mô hình web đang dùng
dmx = mo_hinh.doc_test_dmx()
xac_suat, ten = mo_hinh.du_doan_cam_xuc(dmx["noi_dung"].tolist())
du_doan = np.array([-1, 0, 1])[xac_suat.argmax(axis=1)]
mong_doi = 0.830 if ten == mo_hinh.TEN_FINETUNE else 0.806
ket_qua.append(kiem_tra(f"ĐMX macro-F1 ({ten})", f1_score(dmx["nhan"], du_doan, average="macro"), mong_doi))

print("\nTất cả khớp." if all(ket_qua) else "\nCó số lệch, xem lại cách xử lý đầu vào.")
sys.exit(0 if all(ket_qua) else 1)
