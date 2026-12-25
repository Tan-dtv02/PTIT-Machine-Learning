"""Trang bài 2: khách Ta Feng có quay lại tháng 2 không, chi bao nhiêu, thuộc nhóm nào.

Hai cách thử: chọn một khách thật trong tập test, hoặc nhập tay hồ sơ một khách.
Mọi tính toán nằm trong mo_hinh.py.
"""

from __future__ import annotations

import html

import altair as alt
import pandas as pd
import streamlit as st

import mo_hinh
from mo_hinh import so_vn
from styles import bieu_do_tang, card, card_title, page_header

TEN = "Chi tiêu khách hàng"
CHE_DO = ["Chọn khách thật", "Nhập tay"]
# Màu nhạt cho 3 nhóm trên biểu đồ PCA; điểm của khách đang xem mới dùng màu nhấn vàng.
MAU_NHOM = {"Thân thiết": "#7fa6c9", "Mua theo đợt": "#9cc59a", "Vãng lai": "#c9c3d9"}


def render() -> None:
    page_header(
        "Bài toán 2 · Ta Feng",
        "Chi tiêu khách hàng",
        "Từ lịch sử mua 3 tháng đầu, mô hình hai bước đoán khách có <b>quay lại tháng 2</b> không "
        "và nếu quay lại thì <b>chi khoảng bao nhiêu</b>; K-Means xếp khách vào một trong ba nhóm.",
    )
    trai, phai = st.columns([1.1, 1], gap="large")

    with trai, card("thu"):
        card_title("Thử mô hình")
        che_do = st.segmented_control(
            "Cách thử", CHE_DO, default=CHE_DO[0], key="tf_che_do", label_visibility="collapsed"
        ) or CHE_DO[0]
        if che_do == CHE_DO[0]:
            khach = _chon_khach_that()
        else:
            khach = _nhap_tay()

    with phai, card("ket-qua"):
        card_title("Kết quả")
        _ket_qua(khach, that=che_do == CHE_DO[0])

    st.write("")
    with card("so-sanh"):
        card_title(
            "So sánh các tầng mô hình",
            "Top 20% trên tập test: phần doanh thu tháng 2 nằm trong 20% khách được mô hình "
            "đoán chi nhiều nhất. Tối đa có thể đạt 69,5%.",
        )
        bieu_do_tang(
            [
                ("Mốc: đoán trung bình", 0.204),
                ("Sàn: T2 = T1", 0.402),
                ("Chính: logistic + LASSO", 0.443),
                ("Trần: logistic + GBM", 0.451),
            ],
            "Top 20% (test)",
            "Trần: logistic + GBM",
            dinh_dang=".1%",
        )


# ----- Chế độ 1: chọn khách thật ------------------------------------------------


def _chon_khach_that() -> pd.DataFrame:
    mau = mo_hinh.khach_mau()

    def nhan_khach(i: int) -> str:
        k = mau.iloc[i]
        return f"Khách {i + 1:02d} · {int(k['so_lan_di'])} lần đi · tổng chi {so_vn(k['tong_tien'])}"

    def lay_ngau_nhien() -> None:
        st.session_state["tf_khach"] = int(pd.Series(range(len(mau))).sample(1).iloc[0])

    st.caption(f"{len(mau)} khách lấy từ tập test, một nửa có quay lại tháng 2 và một nửa không.")
    chon, nut = st.columns([2.2, 1.4], vertical_alignment="bottom")
    i = chon.selectbox("Khách", range(len(mau)), format_func=nhan_khach, key="tf_khach")
    nut.button("Lấy khách ngẫu nhiên", on_click=lay_ngau_nhien, width="stretch")

    k = mau.iloc[i]
    st.html(
        f'<div class="story">Trong 3 tháng (11/2000 – 01/2001), khách đi {int(k["so_lan_di"])} lần, '
        f"tổng chi {so_vn(k['tong_tien'])}, mua {int(k['so_nhom_hang'])} nhóm hàng; lần cuối cách "
        f"{int(k['ngay_tu_lan_cuoi'])} ngày, riêng tháng 1 chi {so_vn(k['tien_thang_1'])}. "
        f"Nhóm tuổi {html.escape(str(k['nhom_tuoi']))}, khu vực {html.escape(str(k['khu_vuc']))}.</div>"
    )
    return mau.iloc[[i]]


# ----- Chế độ 2: nhập tay ---------------------------------------------------------


def _nhap_tay() -> pd.DataFrame:
    tv = mo_hinh.trung_vi_train()
    chu = mo_hinh.gia_tri_chu()
    st.caption("Giá trị mặc định là trung vị của tập train.")

    a, b = st.columns(2)
    so_lan_di = a.number_input("Số lần đi", 2, 60, int(tv["so_lan_di"]), key="tf_so_lan_di")
    tong_tien = b.number_input("Tổng tiền 3 tháng", 0, 200_000, int(tv["tong_tien"]), step=100,
                               key="tf_tong_tien")
    a, b = st.columns(2)
    ngay_cuoi = a.number_input("Số ngày từ lần cuối", 0, 89, int(tv["ngay_tu_lan_cuoi"]),
                               key="tf_ngay_cuoi")
    so_nhom = b.number_input("Số nhóm hàng đã mua", 1, 360, int(tv["so_nhom_hang"]), key="tf_so_nhom")
    a, b, c = st.columns([1.2, 1, 1])
    tien_t1 = a.number_input("Tiền tháng 1", 0, 80_000, int(tv["tien_thang_1"]), step=100,
                             key="tf_tien_t1")
    nhom_tuoi = b.selectbox("Nhóm tuổi", chu["nhom_tuoi"], key="tf_tuoi")
    khu_vuc = c.selectbox("Khu vực", chu["khu_vuc"], key="tf_khu_vuc")

    # Các cột còn lại lấy trung vị tập train; ai muốn thì sửa trong phần mở rộng.
    with st.expander("Tùy chỉnh thêm"):
        a, b = st.columns(2)
        tien_lon_nhat = a.number_input("Tiền lớn nhất một lần", 0, 200_000,
                                       int(tv["tien_lon_nhat_1_lan"]), key="tf_lon_nhat")
        tong_sp = b.number_input("Tổng số sản phẩm đã mua", 1, 5_000, int(tv["tong_sp_mua"]),
                                 key="tf_tong_sp")
        a, b = st.columns(2)
        sp_khac = a.number_input("Số sản phẩm khác nhau", 1, 2_000, int(tv["so_sp_khac_nhau"]),
                                 key="tf_sp_khac")
        ngay_dau = b.number_input("Số ngày từ lần đầu", 0, 120, int(tv["ngay_tu_lan_dau"]),
                                  key="tf_ngay_dau")
        kc = st.number_input("Khoảng cách trung bình giữa hai lần đi (ngày)", 0.0, 90.0,
                             float(tv["kc_tb_giua_2_lan"]), step=0.5, key="tf_kc")

    return pd.DataFrame([{
        "so_lan_di": so_lan_di,
        "tong_tien": tong_tien,
        "tien_tb_moi_lan": tong_tien / so_lan_di,  # suy ra từ hai ô trên
        "tien_lon_nhat_1_lan": tien_lon_nhat,
        "tong_sp_mua": tong_sp,
        "so_sp_khac_nhau": sp_khac,
        "so_nhom_hang": so_nhom,
        "ngay_tu_lan_cuoi": ngay_cuoi,
        "ngay_tu_lan_dau": ngay_dau,
        "kc_tb_giua_2_lan": kc,
        "tien_thang_1": tien_t1,
        "nhom_tuoi": nhom_tuoi,
        "khu_vuc": khu_vuc,
    }])


# ----- Thẻ kết quả -----------------------------------------------------------------


def _ket_qua(khach: pd.DataFrame, that: bool) -> None:
    xac_suat, tien = mo_hinh.du_doan_chi_tieu(khach)
    p, tien = float(xac_suat[0]), float(tien[0])
    nhom = int(mo_hinh.xep_nhom(khach)[0])
    ten_nhom = mo_hinh.ten_nhom(nhom)

    st.html(
        f'<div class="score-row"><span>Xác suất quay lại tháng 2</span><b>{so_vn(p * 100)}%</b></div>'
        f'<div class="bar"><span style="width:{p * 100:.1f}%"></span></div>'
        f'<div class="score-row" style="margin-top:18px"><span>Nếu quay lại, dự kiến chi khoảng</span>'
        f"<b>{so_vn(tien)}</b></div>"
        f'<div class="score-row" style="margin-top:18px"><span>Nhóm khách</span>'
        f'<span class="cluster-tag">{html.escape(ten_nhom)}</span></div>'
        f'<div class="note" style="margin-top:6px">{html.escape(mo_hinh.mo_ta_nhom(nhom))}</div>'
    )
    if that:
        t2 = float(khach["tien_thang_2"].iloc[0])
        thuc_te = f"chi <b>{so_vn(t2)}</b>" if t2 > 0 else "<b>không quay lại</b>"
        st.html(f'<div class="truth">Thực tế tháng 2: {thuc_te}</div>')

    st.html('<div class="card-note" style="margin-top:16px">Vị trí khách trên bản đồ 3 nhóm '
            "(PCA 2 chiều, 2.000 khách lấy mẫu)</div>")
    _bieu_do_pca(khach)


def _bieu_do_pca(khach: pd.DataFrame) -> None:
    nen = mo_hinh.diem_pca_nen()
    toa_do = mo_hinh.toa_do_pca(khach)
    diem = pd.DataFrame({"PC1": [toa_do[0, 0]], "PC2": [toa_do[0, 1]]})
    nhom = list(MAU_NHOM)
    cham_nen = (
        alt.Chart(nen)
        .mark_circle(size=14, opacity=0.6)
        .encode(
            x=alt.X("PC1:Q", title="PC1", axis=alt.Axis(labels=False, ticks=False)),
            y=alt.Y("PC2:Q", title="PC2", axis=alt.Axis(labels=False, ticks=False)),
            color=alt.Color("Nhóm:N", scale=alt.Scale(domain=nhom, range=list(MAU_NHOM.values())),
                            legend=alt.Legend(orient="bottom", title=None, labelFontSize=13)),
        )
    )
    cham_khach = (
        alt.Chart(diem)
        .mark_point(size=260, filled=True, color="#E8A400", stroke="#16140f", strokeWidth=1.5,
                    opacity=1, shape="diamond")
        .encode(x="PC1:Q", y="PC2:Q")
    )
    st.altair_chart(
        (cham_nen + cham_khach).properties(height=280).configure_view(strokeWidth=0)
        .configure_axis(gridColor="#efebe2", domainColor="#e6e1d6", titleColor="#6f6a5e"),
        width="stretch",
    )
