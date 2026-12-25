"""Trang chủ: giới thiệu đề tài và ba bài toán, mỗi bài một thẻ dẫn sang trang thử."""

from __future__ import annotations

import streamlit as st

import trang_cam_xuc
import trang_chi_tieu
import trang_mua_hang
from styles import card, chuyen_trang

TEN = "Trang chủ"

# Mỗi thẻ: nhãn nhỏ, tên bài toán, câu hỏi, con số nổi bật, dòng phụ, trang đích.
BAI_TOAN = [
    {
        "nhan": "Bài toán 1 · RetailRocket",
        "ten": "Dự đoán mua hàng",
        "cau_hoi": "Phiên truy cập này có kết thúc bằng mua hàng không?",
        "so": "PR-AUC 0,523",
        "phu": "Gấp khoảng 10 lần đoán theo tỉ lệ mua (0,052) · 93.507 phiên",
        "trang": trang_mua_hang.TEN,
    },
    {
        "nhan": "Bài toán 2 · Ta Feng",
        "ten": "Chi tiêu khách hàng",
        "cau_hoi": "Khách có quay lại không, sẽ chi bao nhiêu?",
        "so": "45,1%",
        "phu": "20% khách được mô hình chọn nắm 45,1% doanh thu tháng 2 · 16.734 khách",
        "trang": trang_chi_tieu.TEN,
    },
    {
        "nhan": "Bài toán 3 · Điện Máy Xanh",
        "ten": "Cảm xúc đánh giá",
        "cau_hoi": "Câu đánh giá này khen, chê hay trung tính?",
        "so": "Macro-F1 0,830",
        "phu": "Accuracy 91,4% · 44.355 câu",
        "trang": trang_cam_xuc.TEN,
    },
]


def render() -> None:
    st.html(
        '<div class="hero"><span class="hero-pill">Bài tập lớn Học máy · Nhóm 8</span>'
        "<h1>Học máy cho thương mại điện tử:<br><mark>dự đoán, phân nhóm, đọc cảm xúc</mark></h1>"
        "<p>Ba bài toán trên ba bộ dữ liệu thật, tổng 154.596 dòng. "
        "Chọn một bài, nhập dữ liệu và xem mô hình trả lời ngay.</p></div>"
    )

    # Ba nút đi tới ba trang, đặt giữa trang.
    _, giua, _ = st.columns([1, 3, 1])
    with giua:
        cot = st.columns(3)
        for i, bai in enumerate(BAI_TOAN):
            cot[i].button(
                bai["ten"],
                key=f"hero-{i}",
                type="primary" if i == 0 else "secondary",
                width="stretch",
                on_click=chuyen_trang,
                args=(bai["trang"],),
            )

    st.write("")
    cot = st.columns(3, gap="medium")
    for i, bai in enumerate(BAI_TOAN):
        with cot[i], card(f"bai-{i}"):
            st.html(
                f'<div class="task-label">{bai["nhan"]}</div>'
                f'<div class="task-name">{bai["ten"]}</div>'
                f'<div class="task-question">{bai["cau_hoi"]}</div>'
                f'<div class="task-number"><span></span>{bai["so"]}</div>'
                f'<div class="task-sub">{bai["phu"]}</div>'
            )
            st.button(
                "Thử ngay →",
                key=f"thu-{i}",
                on_click=chuyen_trang,
                args=(bai["trang"],),
            )
