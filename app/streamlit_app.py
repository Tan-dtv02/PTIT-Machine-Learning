"""Điểm vào của web demo Nhóm 8: thanh điều hướng và trang được chọn.

Chạy từ thư mục gốc của repo:

    streamlit run app/streamlit_app.py
"""

from __future__ import annotations

import streamlit as st

import styles
import trang_cam_xuc
import trang_chi_tieu
import trang_chu
import trang_mua_hang

TRANG = {
    trang_chu.TEN: trang_chu.render,
    trang_mua_hang.TEN: trang_mua_hang.render,
    trang_chi_tieu.TEN: trang_chi_tieu.render,
    trang_cam_xuc.TEN: trang_cam_xuc.render,
}


def main() -> None:
    st.set_page_config(page_title="Nhóm 8 · Học máy trong thương mại điện tử", layout="wide")
    st.html(styles.CSS)
    trang = styles.navbar(list(TRANG))
    TRANG[trang]()
    styles.footer()


main()
