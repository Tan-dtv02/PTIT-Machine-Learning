"""Trang bài 1: dự đoán một phiên truy cập RetailRocket có kết thúc bằng mua hàng không.

Hai cách thử: chọn một phiên thật trong tập test, hoặc tự bấm xem / thêm giỏ để
mô phỏng một phiên. Mọi tính toán nằm trong mo_hinh.py.
"""

from __future__ import annotations

import html

import pandas as pd
import streamlit as st

import mo_hinh
from styles import bieu_do_tang, card, card_title, page_header

TEN = "Dự đoán mua hàng"
CHE_DO = ["Chọn phiên thật", "Mô phỏng một phiên"]
SAN_PHAM = ["Tai nghe", "Nồi cơm điện", "Quạt đứng", "Máy xay sinh tố", "Bàn ủi hơi nước"]
SO_THAO_TAC_TOI_THIEU = 4  # dữ liệu huấn luyện chỉ gồm phiên từ 4 thao tác trở lên


def render() -> None:
    page_header(
        "Bài toán 1 · RetailRocket",
        "Dự đoán mua hàng",
        "Từ các thao tác trong một phiên truy cập (xem, thêm giỏ, thời gian, lần ghé thứ mấy), "
        "mô hình <b>Gradient Boosting</b> chấm điểm khả năng phiên đó kết thúc bằng mua hàng.",
    )
    trai, phai = st.columns([1.2, 1], gap="large")

    with trai, card("thu"):
        card_title("Thử mô hình")
        che_do = st.segmented_control(
            "Cách thử", CHE_DO, default=CHE_DO[0], key="rr_che_do", label_visibility="collapsed"
        ) or CHE_DO[0]
        if che_do == CHE_DO[0]:
            dac_trung, thuc_te = _chon_phien_that()
        else:
            dac_trung, thuc_te = _mo_phong_phien(), None

    with phai, card("ket-qua"):
        card_title("Kết quả")
        _ket_qua(dac_trung, thuc_te, mo_phong=che_do == CHE_DO[1])

    st.write("")
    with card("so-sanh"):
        card_title("So sánh các tầng mô hình", "PR-AUC trên tập val, càng cao càng tốt.")
        bieu_do_tang(
            [
                ("Mốc: đoán theo tỉ lệ mua", 0.052),
                ("Sàn: Logistic", 0.357),
                ("Chính: Random Forest", 0.494),
                ("Trần: Gradient Boosting", 0.499),
            ],
            "PR-AUC (val)",
            "Trần: Gradient Boosting",
        )
        st.caption(
            "Số trên tập val. Mô hình trần trên tập test: PR-AUC 0,523 · F1 0,471 · "
            "Precision 0,380 · Recall 0,618."
        )


# ----- Chế độ 1: chọn phiên thật ------------------------------------------------


def _chon_phien_that() -> tuple[pd.DataFrame, int]:
    mau = mo_hinh.phien_mau()

    def nhan_phien(i: int) -> str:
        p = mau.iloc[i]
        return f"Phiên {i + 1:02d} · {int(p['so_hanh_dong'])} thao tác · thêm giỏ {int(p['so_lan_them_gio'])} lần"

    def lay_ngau_nhien() -> None:
        st.session_state["rr_phien"] = int(pd.Series(range(len(mau))).sample(1).iloc[0])

    st.caption(f"{len(mau)} phiên lấy từ tập test, một nửa có mua và một nửa không.")
    chon, nut = st.columns([2.2, 1.4], vertical_alignment="bottom")
    i = chon.selectbox("Phiên", range(len(mau)), format_func=nhan_phien, key="rr_phien")
    nut.button("Lấy phiên ngẫu nhiên", on_click=lay_ngau_nhien, width="stretch")

    phien = mau.iloc[[i]]
    st.html(f'<div class="story">{html.escape(mo_hinh.mo_ta_phien(phien.iloc[0]))}</div>')
    return phien, int(phien["nhan"].iloc[0])


# ----- Chế độ 2: mô phỏng một phiên mua sắm -------------------------------------


def _mo_phong_phien() -> pd.DataFrame | None:
    if "rr_hanh_dong" not in st.session_state:
        st.session_state["rr_hanh_dong"] = []
    hanh_dong: list[tuple[str, str]] = st.session_state["rr_hanh_dong"]

    def them(loai: str, san_pham: str) -> None:
        st.session_state["rr_hanh_dong"].append((loai, san_pham))

    st.caption("Bấm Xem hoặc Thêm vào giỏ như đang mua sắm. Kết quả bên phải cập nhật sau mỗi lần bấm.")
    for k, sp in enumerate(SAN_PHAM):
        so_xem = sum(1 for loai, x in hanh_dong if loai == "xem" and x == sp)
        so_gio = sum(1 for loai, x in hanh_dong if loai == "gio" and x == sp)
        ten, nut_xem, nut_gio = st.columns([2.2, 1, 1.5], vertical_alignment="center", gap="small")
        ten.html(
            f'<div class="product">{sp}</div>'
            f'<div class="product-count">đã xem {so_xem} · đã thêm giỏ {so_gio}</div>'
        )
        nut_xem.button("Xem", key=f"xem-{k}", on_click=them, args=("xem", sp), width="stretch")
        nut_gio.button("Thêm vào giỏ", key=f"gio-{k}", on_click=them, args=("gio", sp),
                       type="primary", width="stretch")

    if hanh_dong:
        nhat_ky = "".join(
            f'<span class="{"cart" if loai == "gio" else ""}">'
            f'{"Thêm giỏ" if loai == "gio" else "Xem"} {html.escape(sp)}</span>'
            for loai, sp in hanh_dong
        )
        st.html(f'<div class="action-log">{nhat_ky}</div>')
    st.button("Làm lại phiên", on_click=lambda: st.session_state["rr_hanh_dong"].clear())

    st.divider()
    a, b = st.columns(2)
    gio = a.slider("Giờ bắt đầu", 0, 23, 20, key="rr_gio")
    thu = b.selectbox("Thứ", range(7), index=5, format_func=lambda t: mo_hinh.TEN_THU[t], key="rr_thu")
    a, b, c = st.columns(3)
    phien_thu = a.number_input("Lần ghé thứ", 1, 500, 1, key="rr_phien_thu")
    mua_truoc = b.number_input("Đã mua trước đó (lần)", 0, 100, 0, key="rr_mua_truoc")
    giay = c.number_input("Giây giữa hai thao tác", 1, 3600, 120, step=10, key="rr_giay")

    if len(hanh_dong) < SO_THAO_TAC_TOI_THIEU:
        return None
    dac_trung = mo_hinh.dac_trung_mo_phong(hanh_dong, gio, thu, phien_thu, mua_truoc, giay)
    return pd.DataFrame([dac_trung])


# ----- Thẻ kết quả -----------------------------------------------------------------


def _ket_qua(dac_trung: pd.DataFrame | None, thuc_te: int | None, mo_phong: bool) -> None:
    if dac_trung is None:
        so = len(st.session_state.get("rr_hanh_dong", []))
        st.info(f"Cần ít nhất {SO_THAO_TAC_TOI_THIEU} thao tác (đang có {so}). "
                "Mô hình chỉ học trên phiên từ 4 thao tác trở lên.")
        return

    diem = float(mo_hinh.du_doan_mua(dac_trung)[0])
    nguong = mo_hinh.nguong_mua()
    co_mua = diem >= nguong
    if co_mua:
        nhan = '<span class="verdict-tag" style="background:var(--accent)">Có khả năng mua</span>'
    else:
        nhan = '<span class="verdict-tag" style="background:#ebe7de">Khó mua</span>'
    diem_chu = mo_hinh.so_vn(diem, 3)
    nguong_chu = mo_hinh.so_vn(nguong, 4)
    st.html(
        f'<div class="verdict">{nhan}</div>'
        f'<div class="score-row"><span>Điểm mua</span><b>{diem_chu}</b></div>'
        f'<div class="bar"><span style="width:{diem * 100:.1f}%"></span>'
        f'<i class="cut" style="left:{nguong * 100:.1f}%"></i></div>'
        f'<div class="bar-scale"><span>0</span>'
        f'<span class="cut-label" style="left:{nguong * 100:.1f}%">ngưỡng {nguong_chu}</span>'
        "<span>1</span></div>"
        '<div class="note">Mô hình học với trọng số lớp cân bằng nên điểm này dùng để xếp hạng, '
        "không phải tỉ lệ mua thật.</div>"
    )

    if thuc_te is not None:
        dung = co_mua == bool(thuc_te)
        st.html(
            f'<div class="truth">Thực tế: <b>{"Có mua" if thuc_te else "Không mua"}</b>'
            f'<span class="mark" style="color:{"#2f7d32" if dung else "#c0392b"}">'
            f'{"✓ mô hình đúng" if dung else "✗ mô hình sai"}</span></div>'
        )

    if mo_phong:
        with st.expander("12 đặc trưng vừa tính"):
            st.dataframe(
                dac_trung.T.rename(columns={0: "Giá trị"}), width="stretch"
            )
