"""Nạp mô hình và dự đoán cho cả ba bài toán. Các trang chỉ gọi hàm ở đây.

Mỗi mô hình chỉ nạp một lần nhờ st.cache_resource; dữ liệu mẫu đọc một lần nhờ
st.cache_data. Cách xử lý đầu vào ở đây phải giống hệt lúc huấn luyện trong
notebook, nếu không kết quả trên web sẽ lệch số trong báo cáo (xem kiem_tra_web.py).
"""

from __future__ import annotations

import os
import re
import sys
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import streamlit as st

GOC = Path(__file__).resolve().parents[1]  # thư mục gốc repo

# Hàm chuẩn hoá teencode của nhóm nằm ở DMX/src, cần cho mô hình TF-IDF dự phòng.
if str(GOC / "DMX" / "src") not in sys.path:
    sys.path.insert(0, str(GOC / "DMX" / "src"))


# =============================================================================
# Bài 1. Dự đoán mua hàng (RetailRocket)
# =============================================================================

TEP_RR = GOC / "RetailRocket" / "models" / "phan_loai.joblib"
DATA_RR = GOC / "RetailRocket" / "data" / "02.clean" / "phien.csv"

TEN_THU = ["Thứ Hai", "Thứ Ba", "Thứ Tư", "Thứ Năm", "Thứ Sáu", "Thứ Bảy", "Chủ nhật"]


@st.cache_resource(show_spinner="Đang nạp mô hình dự đoán mua hàng...")
def nap_mua_hang() -> dict:
    """Từ điển lưu ở notebook 02_RR_phan_loai: mo_hinh, cot_dac_trung, nguong, ket_qua_test."""
    return joblib.load(TEP_RR)


@st.cache_data(show_spinner=False)
def doc_phien_test() -> pd.DataFrame:
    phien = pd.read_csv(DATA_RR)
    return phien[phien["tap"] == "test"].reset_index(drop=True)


@st.cache_data(show_spinner=False)
def phien_mau(so_phien: int = 30, seed: int = 8) -> pd.DataFrame:
    """Khoảng 30 phiên test, nửa có mua nửa không, cố định bằng seed.

    Tập test chỉ khoảng 5% phiên có mua; lấy ngẫu nhiên thì gần như toàn phiên không
    mua, nên lấy riêng mỗi nhóm một nửa cho người xem thấy cả hai trường hợp.
    """
    test = doc_phien_test()
    co_mua = test[test["nhan"] == 1].sample(so_phien // 2, random_state=seed)
    khong_mua = test[test["nhan"] == 0].sample(so_phien - so_phien // 2, random_state=seed)
    return pd.concat([co_mua, khong_mua]).sample(frac=1, random_state=seed).reset_index(drop=True)


def du_doan_mua(dac_trung: pd.DataFrame) -> np.ndarray:
    """Điểm mua (0–1) cho từng phiên. `dac_trung` cần đủ 12 cột của mô hình."""
    goi = nap_mua_hang()
    return goi["mo_hinh"].predict_proba(dac_trung[goi["cot_dac_trung"]])[:, 1]


def nguong_mua() -> float:
    return float(nap_mua_hang()["nguong"])


def mo_ta_phien(p: pd.Series) -> str:
    """Kể lại một phiên bằng lời, ví dụ "Khách xem 6 lượt trên 4 sản phẩm, ..."."""
    phut = p["thoi_luong_giay"] / 60
    thoi_luong = f"{phut:.0f} phút" if phut >= 1 else f"{p['thoi_luong_giay']:.0f} giây"
    gio_hang = (
        f"thêm giỏ {int(p['so_lan_them_gio'])} lần"
        if p["so_lan_them_gio"] > 0
        else "không thêm giỏ lần nào"
    )
    lan_ghe = "đây là lần ghé đầu tiên" if p["phien_thu"] == 1 else f"đây là lần ghé thứ {int(p['phien_thu'])}"
    da_mua = (
        f"đã mua {int(p['so_lan_mua_truoc'])} lần trước đó"
        if p["so_lan_mua_truoc"] > 0
        else "chưa mua lần nào trước đó"
    )
    return (
        f"Khách xem {int(p['so_xem'])} lượt trên {int(p['so_san_pham'])} sản phẩm, {gio_hang}, "
        f"phiên kéo dài {thoi_luong}, bắt đầu {int(p['gio'])} giờ {TEN_THU[int(p['thu'])]}, "
        f"{lan_ghe}, {da_mua}."
    )


def dac_trung_mo_phong(
    hanh_dong: list[tuple[str, str]],
    gio: int,
    thu: int,
    phien_thu: int,
    so_lan_mua_truoc: int,
    giay_giua_2_hd: float,
) -> dict:
    """Tính 12 đặc trưng từ danh sách thao tác (loại, sản phẩm), đúng như lúc tạo dữ liệu.

    loại là "xem" hoặc "gio" (thêm vào giỏ).
    """
    xem = [sp for loai, sp in hanh_dong if loai == "xem"]
    gio_hang = [sp for loai, sp in hanh_dong if loai == "gio"]
    so_xem, so_gio = len(xem), len(gio_hang)
    so_hanh_dong = so_xem + so_gio
    return {
        "so_hanh_dong": so_hanh_dong,
        "so_xem": so_xem,
        "so_lan_them_gio": so_gio,
        "so_san_pham": len(set(xem) | set(gio_hang)),
        "so_sp_them_gio": len(set(gio_hang)),
        "xem_lap_lai": so_xem - len(set(xem)),
        "thoi_luong_giay": giay_giua_2_hd * max(so_hanh_dong - 1, 0),
        "tg_tb_giua_2_hd": giay_giua_2_hd,
        "gio": gio,
        "thu": thu,
        "phien_thu": phien_thu,
        "so_lan_mua_truoc": so_lan_mua_truoc,
    }


# =============================================================================
# Bài 2. Chi tiêu và nhóm khách hàng (Ta Feng)
# =============================================================================

TEP_HOI_QUY = GOC / "TaFeng" / "models" / "hoi_quy.joblib"
TEP_PHAN_CUM = GOC / "TaFeng" / "models" / "phan_cum.joblib"
DATA_TF = GOC / "TaFeng" / "data" / "02.clean" / "khach.csv"


@st.cache_resource(show_spinner="Đang nạp mô hình chi tiêu...")
def nap_hoi_quy() -> dict:
    """Từ điển lưu ở notebook 02_hoi_quy: logistic (bước 1), buoc_2 (GBM), cot_so, cot_chu."""
    return joblib.load(TEP_HOI_QUY)


@st.cache_resource(show_spinner="Đang nạp mô hình phân nhóm khách...")
def nap_phan_cum() -> dict:
    """Từ điển lưu ở notebook 03_phan_cum: chuan_hoa, kmeans, pca, cot, ten_cum, chan_dung."""
    return joblib.load(TEP_PHAN_CUM)


@st.cache_data(show_spinner=False)
def doc_khach() -> pd.DataFrame:
    return pd.read_csv(DATA_TF)


@st.cache_data(show_spinner=False)
def khach_mau(so_khach: int = 30, seed: int = 8) -> pd.DataFrame:
    """Khoảng 30 khách test, nửa có quay lại tháng 2, nửa không."""
    test = doc_khach()
    test = test[test["tap"] == "test"]
    co = test[test["co_mua_t2"] == 1].sample(so_khach // 2, random_state=seed)
    khong = test[test["co_mua_t2"] == 0].sample(so_khach - so_khach // 2, random_state=seed)
    return pd.concat([co, khong]).sample(frac=1, random_state=seed).reset_index(drop=True)


@st.cache_data(show_spinner=False)
def trung_vi_train() -> dict:
    """Trung vị các cột số trên tập train, làm giá trị mặc định cho ô nhập tay."""
    khach = doc_khach()
    return khach[khach["tap"] == "train"][nap_hoi_quy()["cot_so"]].median().to_dict()


@st.cache_data(show_spinner=False)
def gia_tri_chu() -> dict:
    """Các giá trị có trong dữ liệu của nhom_tuoi và khu_vuc, cho hộp chọn.

    Giữ nguyên kiểu như khi đọc csv lúc huấn luyện (khu_vuc là số), xếp theo số khách giảm dần.
    """
    khach = doc_khach()
    return {cot: khach[cot].value_counts().index.tolist() for cot in ["nhom_tuoi", "khu_vuc"]}


def du_doan_chi_tieu(khach: pd.DataFrame) -> tuple[np.ndarray, np.ndarray]:
    """Trả về (xác suất quay lại tháng 2, tiền dự kiến nếu quay lại).

    Tiền = expm1(buoc_2.predict), vì bước 2 học log(1 + tiền) trên khách có quay lại.
    Không dùng expm1(xác suất × log tiền): cách đó làm tiền thấp hơn thật nhiều
    (báo cáo mục 4.6.4).
    """
    goi = nap_hoi_quy()
    x = khach[goi["cot_so"] + goi["cot_chu"]]
    xac_suat = goi["logistic"].predict_proba(x)[:, 1]
    tien = np.expm1(goi["buoc_2"].predict(x))
    return xac_suat, tien


def du_doan_log_hurdle(khach: pd.DataFrame) -> np.ndarray:
    """Dự đoán trên thang log như notebook dùng để tính R²: xác suất × log tiền."""
    goi = nap_hoi_quy()
    x = khach[goi["cot_so"] + goi["cot_chu"]]
    return goi["logistic"].predict_proba(x)[:, 1] * goi["buoc_2"].predict(x)


def _x_cum(khach: pd.DataFrame) -> np.ndarray:
    """5 cột → log1p → chuẩn hoá. Bước log1p không nằm trong file nên phải tự làm."""
    goi = nap_phan_cum()
    return goi["chuan_hoa"].transform(np.log1p(khach[goi["cot"]]))


def xep_nhom(khach: pd.DataFrame) -> np.ndarray:
    """Số thứ tự nhóm của từng khách (0, 1, 2)."""
    return nap_phan_cum()["kmeans"].predict(_x_cum(khach))


def ten_nhom(so: int) -> str:
    return nap_phan_cum()["ten_cum"][int(so)]


def toa_do_pca(khach: pd.DataFrame) -> np.ndarray:
    return nap_phan_cum()["pca"].transform(_x_cum(khach))


@st.cache_data(show_spinner=False)
def diem_pca_nen(so_khach: int = 2000, seed: int = 8) -> pd.DataFrame:
    """Khoảng 2.000 khách lấy mẫu, kèm toạ độ PCA và tên nhóm, làm nền cho biểu đồ."""
    mau = doc_khach().sample(so_khach, random_state=seed)
    toa_do = toa_do_pca(mau)
    return pd.DataFrame(
        {
            "PC1": toa_do[:, 0],
            "PC2": toa_do[:, 1],
            "Nhóm": [ten_nhom(c) for c in xep_nhom(mau)],
        }
    )


def mo_ta_nhom(so: int) -> str:
    """Một dòng mô tả nhóm, lấy từ bảng trung vị (chan_dung) và tỉ lệ quay lại tháng 2
    (kiem_tra_t2) lưu sẵn trong phan_cum.joblib."""
    goi = nap_phan_cum()
    tv = goi["chan_dung"].loc[int(so)]
    quay_lai = goi["kiem_tra_t2"].loc[ten_nhom(so), "ti_le_quay_lai"]
    return (
        f"Khách trong nhóm đi trung vị {so_vn(tv['so_lan_di'])} lần, lần cuối cách "
        f"{so_vn(tv['ngay_tu_lan_cuoi'])} ngày, mỗi lần chi khoảng {so_vn(tv['tien_tb_moi_lan'])}; "
        f"{so_vn(quay_lai * 100)}% quay lại trong tháng 2. "
        f"Nhóm chiếm {so_vn(tv['ti_le_%'], 1)}% số khách."
    )


def so_vn(x: float, le: int = 0) -> str:
    """Viết số kiểu Việt Nam: 12.345,6 (chấm ngăn nghìn, phẩy thập phân)."""
    chu = f"{x:,.{le}f}"
    return chu.replace(",", " ").replace(".", ",").replace(" ", ".")


# =============================================================================
# Bài 3. Cảm xúc đánh giá (Điện Máy Xanh)
# =============================================================================

# Mô hình fine-tune (khoảng 373 MB) không đưa lên GitHub được. Web tìm theo thứ tự:
#   1. Thư mục DMX/models/dmx_visobert_finetune trên máy (tải từ Output của notebook 04 trên Kaggle)
#   2. Repo trên Hugging Face có tên ở HF_ID (để trống nếu chưa đưa lên)
#   3. Không có cả hai: dùng mô hình dự phòng TF-IDF chuẩn hoá + logistic
THU_MUC_FINETUNE = GOC / "DMX" / "models" / "dmx_visobert_finetune"
HF_ID = ""  # ví dụ "ten-tai-khoan/dmx-visobert-finetune"
MAX_LEN = 128  # giống notebook 04
TEP_TFIDF = GOC / "DMX" / "models" / "dmx_tfidf_clf.joblib"
DATA_DMX = GOC / "DMX" / "data" / "04.splits" / "test.csv"

NHAN_CAM_XUC = ["Chê", "Trung tính", "Khen"]  # thứ tự lớp của cả hai mô hình (nhãn gốc −1, 0, 1)
TEN_FINETUNE = "ViSoBERT fine-tune (seed 44)"
TEN_TFIDF = "TF-IDF chuẩn hoá + Logistic (dự phòng)"


@st.cache_resource(show_spinner="Đang nạp mô hình TF-IDF...")
def nap_tfidf() -> dict:
    """Từ điển lưu ở notebook 03: mo_hinh là Pipeline(TfidfVectorizer, LogisticRegression).

    Pipeline không tự chuẩn hoá teencode, phải gọi chuan_hoa trước khi dự đoán.
    """
    goi = joblib.load(TEP_TFIDF)
    # File lưu bằng scikit-learn 1.9, web chạy 1.6.1. Bản 1.9 đã bỏ thuộc tính multi_class
    # (luôn dùng softmax cho nhiều lớp), bản 1.6.1 lại cần nó khi tính xác suất.
    # "auto" ở 1.6.1 với 3 lớp cũng là softmax, nên kết quả giống hệt (kiem_tra_web.py ra lại 0,806).
    logistic = goi["mo_hinh"].steps[-1][1]
    if not hasattr(logistic, "multi_class"):
        logistic.multi_class = "auto"
    return goi


@st.cache_resource(show_spinner="Đang nạp ViSoBERT fine-tune (lần đầu có thể mất vài chục giây)...")
def nap_finetune():
    """Trả về (tokenizer, mô hình, nguồn) hoặc None nếu không nạp được."""
    nguon = None
    if (THU_MUC_FINETUNE / "config.json").exists():
        nguon = str(THU_MUC_FINETUNE)
    elif HF_ID:
        nguon = HF_ID
    if nguon is None:
        return None
    try:
        os.environ.setdefault("USE_HUB_KERNELS", "0")  # transformers 5.x, giống notebook 04
        import torch
        from transformers import AutoModelForSequenceClassification, AutoTokenizer

        tokenizer = AutoTokenizer.from_pretrained(nguon)
        mo_hinh = AutoModelForSequenceClassification.from_pretrained(nguon).eval()
        torch.set_grad_enabled(False)
        return tokenizer, mo_hinh, nguon
    except Exception as loi:  # mất mạng, sai tên repo, thiếu thư viện...
        print(f"Không nạp được mô hình fine-tune từ {nguon}: {loi}")
        return None


def du_doan_cam_xuc(cau: list[str]) -> tuple[np.ndarray, str]:
    """Xác suất 3 lớp (chê, trung tính, khen) cho từng câu và tên mô hình đã dùng."""
    finetune = nap_finetune()
    if finetune is not None:
        return _xac_suat_finetune(cau, finetune), TEN_FINETUNE
    return xac_suat_tfidf(cau), TEN_TFIDF


def _xac_suat_finetune(cau: list[str], finetune, lo: int = 32) -> np.ndarray:
    """Câu giữ nguyên (không chuẩn hoá), cắt ở 128 token, logits → softmax."""
    import torch

    tokenizer, mo_hinh, _ = finetune
    ket_qua = []
    for i in range(0, len(cau), lo):
        ma_hoa = tokenizer(
            [str(c) for c in cau[i : i + lo]],
            truncation=True,
            max_length=MAX_LEN,
            padding=True,
            return_tensors="pt",
        )
        with torch.no_grad():
            logits = mo_hinh(**ma_hoa).logits
        ket_qua.append(torch.softmax(logits, dim=-1).numpy())
    return np.vstack(ket_qua)


def xac_suat_tfidf(cau: list[str]) -> np.ndarray:
    from chuan_hoa import chuan_hoa

    return nap_tfidf()["mo_hinh"].predict_proba([chuan_hoa(c) for c in cau])


def dang_dung_finetune() -> bool:
    return nap_finetune() is not None


def tu_anh_huong(cau: str) -> list[tuple[str, float | None]]:
    """Tách câu (đã chuẩn hoá teencode) thành từng đoạn, mỗi từ kèm điểm khen − chê.

    Điểm của một từ = giá trị TF-IDF × (hệ số lớp khen − hệ số lớp chê) của chính từ đó,
    cộng một nửa điểm của mỗi cặp hai từ chứa nó. Dương là kéo về khen, âm là kéo về chê.
    Đoạn không phải từ (dấu câu, khoảng trắng) và từ một ký tự có điểm None.
    """
    from chuan_hoa import chuan_hoa

    pipeline = nap_tfidf()["mo_hinh"]
    tfidf, logistic = pipeline.steps[0][1], pipeline.steps[-1][1]
    lop = list(logistic.classes_)
    huong = logistic.coef_[lop.index(1)] - logistic.coef_[lop.index(-1)]
    tu_vung = tfidf.vocabulary_

    da_chuan_hoa = chuan_hoa(cau)
    vec = tfidf.transform([da_chuan_hoa]).tocsr()
    gia_tri = dict(zip(vec.indices, vec.data))

    def diem(cum: str) -> float:
        j = tu_vung.get(cum)
        return float(gia_tri.get(j, 0.0) * huong[j]) if j is not None else 0.0

    # Cách TfidfVectorizer tách từ: từ có ít nhất 2 ký tự chữ/số.
    tu = re.findall(r"(?u)\b\w\w+\b", da_chuan_hoa)
    diem_tu = [diem(t) for t in tu]
    for i in range(len(tu) - 1):
        cap = diem(f"{tu[i]} {tu[i + 1]}")
        diem_tu[i] += cap / 2
        diem_tu[i + 1] += cap / 2

    # Ghép lại thành các đoạn theo đúng thứ tự trong câu để hiển thị.
    doan, vi_tri, k = [], 0, 0
    for m in re.finditer(r"(?u)\b\w\w+\b", da_chuan_hoa):
        if m.start() > vi_tri:
            doan.append((da_chuan_hoa[vi_tri : m.start()], None))
        doan.append((m.group(), diem_tu[k]))
        k += 1
        vi_tri = m.end()
    if vi_tri < len(da_chuan_hoa):
        doan.append((da_chuan_hoa[vi_tri:], None))
    return doan


@st.cache_data(show_spinner=False)
def doc_test_dmx() -> pd.DataFrame:
    return pd.read_csv(DATA_DMX)
