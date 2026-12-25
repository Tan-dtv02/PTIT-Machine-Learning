"""Trang bài 3: câu đánh giá Điện Máy Xanh là khen, trung tính hay chê.

Dùng ViSoBERT fine-tune; không nạp được thì dùng mô hình dự phòng TF-IDF.
Phần tô màu từ ảnh hưởng luôn tính bằng mô hình TF-IDF. Mọi tính toán nằm trong mo_hinh.py.
"""

from __future__ import annotations

import html

import streamlit as st

import mo_hinh
from mo_hinh import so_vn
from styles import bieu_do_tang, card, card_title, page_header

TEN = "Cảm xúc đánh giá"

# Màu 3 nhãn chỉ dùng ở trang này: chê đỏ nhạt, trung tính xám, khen xanh lá nhạt.
MAU_NHAN = {"Chê": "#f4c7c0", "Trung tính": "#e4e1da", "Khen": "#cfe8c6"}
MAU_THANH = {"Chê": "#d9796b", "Trung tính": "#a8a398", "Khen": "#6fb35d"}

# Câu thật trong DMX/data/04.splits/test.csv (giữ nguyên chính tả), kèm loại câu để người xem biết.
CAU_MAU = [
    ("Khen rõ", "Làm lạnh nhanh, nhiệt độ tỏa đồng đều trong tủ lạnh, khử mùi tốt"),
    ("Chê rõ", "Sản phẩm quá tệ. Hư liên tục mất thời gian và phiền phức với sản phẩm này. "
               "Tôi muốn trả sản phẩm và lấy lại tiền"),
    ("Câu hỏi", "Có bán lẻ khay chiên không ạ, mình bị mất cái khay chiên"),
    ("Câu hỏi", "Tivi này remote có chế độ giọng nói ko ạ"),
    ("Teencode", "Máy hút mạnh, ko ồn lắm, ko bị nóng máy, cảm nhận máy thật tuyệt"),
    ("Teencode", "Mua máy dc 3 tháng, bỏ ít đồ mà để 24 tiếng ko đông đá nổi"),
    ("Vừa khen vừa chê", "Mẫu mã đẹp, cơm nấu chín nhanh nhưng chức năng ủ ấm tệ, cơm mau nguội"),
    ("Vừa khen vừa chê", "Quạt điều hòa ổn sử dụng tốt nhưng hơi ồn quá tốc độ phát ra âm thanh lớn"),
]


def render() -> None:
    page_header(
        "Bài toán 3 · Điện Máy Xanh",
        "Cảm xúc đánh giá",
        "Nhập một câu đánh giá sản phẩm, mô hình <b>ViSoBERT fine-tune</b> cho biết câu đó "
        "khen, chê hay trung tính. Câu viết tắt, teencode vẫn đọc được.",
    )
    if not mo_hinh.dang_dung_finetune():
        st.warning(
            "Chưa nạp được mô hình ViSoBERT fine-tune, đang dùng mô hình dự phòng TF-IDF "
            "chuẩn hoá + Logistic (macro-F1 0,806)."
        )
    if "dmx_cau" not in st.session_state:
        st.session_state["dmx_cau"] = CAU_MAU[0][1]

    trai, phai = st.columns([1.15, 1], gap="large")
    with trai, card("thu"):
        card_title("Thử mô hình")
        cau = st.text_area("Câu đánh giá", key="dmx_cau", height=120, max_chars=1000)
        st.button("Phân tích", type="primary")  # bấm để chạy lại; kết quả cũng tự cập nhật khi rời ô nhập
        st.html('<div class="card-note" style="margin-top:6px">Câu mẫu lấy từ tập test, bấm để điền:</div>')
        _cau_mau()

    with phai, card("ket-qua"):
        card_title("Kết quả")
        _ket_qua(cau)

    st.write("")
    with card("so-sanh"):
        card_title("So sánh các tầng mô hình", "Macro-F1 trên tập test, càng cao càng tốt.")
        bieu_do_tang(
            [
                ("Mốc: đoán toàn khen", 0.239),
                ("ViSoBERT đóng băng + LinearSVC", 0.748),
                ("Sàn: TF-IDF gốc", 0.792),
                ("Chính: TF-IDF chuẩn hoá", 0.806),
                ("Trần: ViSoBERT fine-tune", 0.830),
            ],
            "Macro-F1 (test)",
            "Trần: ViSoBERT fine-tune",
        )
        st.caption("ViSoBERT fine-tune chạy 3 seed, macro-F1 test trung bình 0,829 ± 0,002; web dùng seed 44.")


def _cau_mau() -> None:
    def dien(cau: str) -> None:
        st.session_state["dmx_cau"] = cau

    cot = st.columns(2, gap="small")
    for i, (loai, cau) in enumerate(CAU_MAU):
        ngan = cau if len(cau) <= 48 else cau[:46].rstrip() + "…"
        cot[i % 2].button(f"{loai}: {ngan}", key=f"mau-{i}", on_click=dien, args=(cau,),
                          width="stretch", help=cau)


def _ket_qua(cau: str) -> None:
    if not cau.strip():
        st.info("Nhập một câu đánh giá để xem kết quả.")
        return

    xac_suat, ten_mo_hinh = mo_hinh.du_doan_cam_xuc([cau])
    xac_suat = xac_suat[0]
    nhan = mo_hinh.NHAN_CAM_XUC[int(xac_suat.argmax())]

    thanh = "".join(
        f'<div class="prob-item"><div class="head"><span>{ten}</span>'
        f"<b>{so_vn(p * 100, 1)}%</b></div>"
        f'<div class="bar"><span style="width:{p * 100:.1f}%;background:{MAU_THANH[ten]}"></span></div></div>'
        for ten, p in zip(mo_hinh.NHAN_CAM_XUC, xac_suat)
    )
    st.html(
        f'<div class="verdict"><span class="verdict-tag" style="background:{MAU_NHAN[nhan]}">'
        f"{nhan}</span></div>"
        f'<div class="prob-list">{thanh}</div>'
        f'<div class="note">Mô hình: {html.escape(ten_mo_hinh)}</div>'
    )

    st.html('<div class="card-title" style="font-size:1rem;margin-top:18px">Từ ảnh hưởng</div>')
    st.html(_to_mau_tu(cau))
    st.caption(
        "Giải thích theo mô hình TF-IDF (câu đã chuẩn hoá teencode): xanh là từ kéo về khen, "
        "đỏ là từ kéo về chê, màu càng đậm ảnh hưởng càng lớn."
    )


def _to_mau_tu(cau: str) -> str:
    doan = mo_hinh.tu_anh_huong(cau)
    lon_nhat = max((abs(d) for _, d in doan if d is not None), default=0) or 1.0
    phan = []
    for chu, diem in doan:
        if diem is None or abs(diem) < 0.15 * lon_nhat:
            phan.append(html.escape(chu))
            continue
        muc = min(abs(diem) / lon_nhat, 1.0)
        mau = "111, 179, 93" if diem > 0 else "217, 121, 107"
        phan.append(
            f'<span style="background:rgba({mau}, {0.15 + 0.6 * muc:.2f})" '
            f'title="{diem:+.2f}">{html.escape(chu)}</span>'
        )
    return f'<div class="words">{"".join(phan)}</div>'
