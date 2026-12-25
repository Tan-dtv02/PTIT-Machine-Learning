"""Diện mạo chung của web: CSS và vài khối dựng trang dùng cho mọi trang.

Khung chép từ app NMF-summarization của Tân, chỉ đổi màu, tên và nội dung.
Tệp này chỉ lo phần "trông ra sao": thanh điều hướng, đầu trang, thẻ, chân trang.
Không có mô hình hay số liệu nào ở đây.

Màu, phông và bo góc của các thành phần có sẵn của Streamlit (nút, ô nhập, bảng)
đặt ở .streamlit/config.toml. CSS dưới đây lo phần còn lại, dùng đúng các màu đó,
khai báo một lần ở `:root`.
"""

from __future__ import annotations

import html
from contextlib import contextmanager

import streamlit as st

LINK_MA_NGUON = "https://github.com/Tan-dtv02/PTIT-Machine-Learning"
THANH_VIEN = ["Đỗ Văn Tân", "Hoàng Minh Sơn", "Nguyễn Hải Dương"]

CSS = """
<style>
:root {
  --bg: #fcfbf7;            /* nền trang: kem rất nhạt */
  --surface: #ffffff;       /* nền thẻ */
  --line: #e9e4d8;          /* viền thẻ */
  --line-soft: #f1ede3;     /* đường kẻ mờ bên trong thẻ */
  --ink: #16140f;           /* chữ chính */
  --ink-2: #3d3a33;         /* chữ thân bài */
  --muted: #6f6a5e;         /* chữ phụ */
  --accent: #E8A400;        /* màu nhấn duy nhất: vàng đậm, dùng cho nền và thanh */
  --accent-ink: #8a6100;    /* cùng màu nhấn nhưng sẫm hơn, dùng cho chữ trên nền trắng */
  --accent-soft: #fdf3d9;   /* cùng màu nhấn pha trắng, dùng làm nền nhạt */
  --radius: 14px;
  --shadow: 0 1px 2px rgba(30, 24, 10, .04), 0 2px 8px rgba(30, 24, 10, .05);
  --nav-h: 64px;
  --page-w: 1240px;
}

/* ----- Khung trang ------------------------------------------------------ */
.stApp { background: var(--bg); }
header[data-testid="stHeader"] { display: none; }
.stMainBlockContainer {
  max-width: var(--page-w);
  padding: calc(var(--nav-h) + 30px) 28px 40px;
}
h1, h2, h3 { letter-spacing: -0.01em; color: var(--ink); }
[data-testid="stCaptionContainer"], [data-testid="stCaptionContainer"] p {
  color: var(--muted) !important; opacity: 1 !important;
}
[data-testid="stHeadingWithActionElements"] a { display: none; }  /* biểu tượng móc xích */

/* ----- Thanh điều hướng ngang, cố định ở đầu trang ------------------------ */
.st-key-navbar {
  position: fixed; top: 0; left: 0; right: 0; z-index: 1000;
  height: var(--nav-h);
  padding: 0 max(28px, calc((100vw - var(--page-w)) / 2 + 28px));
  background: rgba(255, 255, 255, .95);
  backdrop-filter: saturate(180%) blur(10px);
  -webkit-backdrop-filter: saturate(180%) blur(10px);
  border-bottom: 1px solid var(--line);
  display: flex; flex-direction: row !important; flex-wrap: nowrap;
  align-items: center; justify-content: space-between; gap: 16px;
}
.st-key-navbar > div { width: auto !important; flex: 0 0 auto; }
.brand { display: flex; align-items: center; gap: 11px; white-space: nowrap; }
.brand-mark {
  display: grid; grid-template-columns: repeat(2, 9px); gap: 3px;
  padding: 7px; border-radius: 9px; background: var(--ink);
}
.brand-mark i { width: 9px; height: 9px; border-radius: 2.5px; background: #fff; }
.brand-mark i:nth-child(4) { background: var(--accent); }
.brand-text { display: flex; flex-direction: column; line-height: 1.15; }
.brand-name { font-weight: 700; font-size: 1.05rem; color: var(--ink); }
.brand-sub { color: var(--muted); font-size: .8rem; }

.st-key-navbar [role="radiogroup"] { flex-wrap: nowrap; gap: 4px; }
.st-key-navbar [role="radiogroup"] label {
  margin: 0; padding: 8px 16px; border-radius: 999px; cursor: pointer;
  transition: background .12s ease;
}
.st-key-navbar [role="radiogroup"] label > div > div:first-child:not([data-testid]) {
  display: none;  /* chấm tròn của nút chọn */
}
.st-key-navbar [role="radiogroup"] label p {
  font-size: .95rem; font-weight: 500; color: var(--ink-2); white-space: nowrap;
}
.st-key-navbar [role="radiogroup"] label:hover { background: var(--line-soft); }
.st-key-navbar [role="radiogroup"] label[data-selected="true"] { background: var(--ink); }
.st-key-navbar [role="radiogroup"] label[data-selected="true"] p {
  color: #fff; font-weight: 600;
}
.nav-cta {
  display: inline-block; padding: 8px 18px; border-radius: 999px; white-space: nowrap;
  background: var(--accent); color: var(--ink) !important; font-weight: 600;
  font-size: .92rem; text-decoration: none !important;
}
.nav-cta:hover { filter: brightness(1.06); }

/* ----- Đầu trang ---------------------------------------------------------- */
.page-head { margin-bottom: 6px; }
.page-eyebrow {
  font-size: .76rem; font-weight: 600; letter-spacing: .09em; text-transform: uppercase;
  color: var(--accent-ink); margin-bottom: 8px;
}
.page-head h1 {
  font-size: 1.95rem; font-weight: 700; line-height: 1.25; margin: 0 0 8px;
  padding: 0 !important;
}
.page-lead { color: var(--ink-2); font-size: 1.04rem; line-height: 1.65; max-width: 60rem;
             margin: 0; }
.page-lead b { color: var(--ink); font-weight: 600; }

/* ----- Trang chủ ---------------------------------------------------------- */
.hero { text-align: center; padding: 26px 0 6px; }
.hero-pill {
  display: inline-block; padding: 5px 16px; border-radius: 999px; font-size: .86rem;
  font-weight: 500; color: var(--ink-2); border: 1px solid var(--line); background: var(--surface);
}
.hero h1 {
  font-size: 2.9rem; font-weight: 700; line-height: 1.18; margin: 20px auto 14px;
  max-width: 54rem; padding: 0 !important; letter-spacing: -0.02em;
}
.hero h1 mark {
  background: linear-gradient(transparent 58%, var(--accent) 58%, var(--accent) 92%, transparent 92%);
  color: inherit; padding: 0 .08em;
}
.hero p { color: var(--ink-2); font-size: 1.12rem; line-height: 1.6; max-width: 44rem;
          margin: 0 auto; }
.task-label { font-size: .74rem; font-weight: 600; letter-spacing: .08em;
              text-transform: uppercase; color: var(--muted); }
.task-name { font-size: 1.2rem; font-weight: 700; color: var(--ink); margin: 4px 0 6px; }
.task-question { color: var(--ink-2); line-height: 1.55; min-height: 3.1em; }
.task-number { font-size: 1.9rem; font-weight: 700; color: var(--ink); margin: 14px 0 2px;
               font-variant-numeric: tabular-nums; line-height: 1.1; white-space: nowrap; }
.task-number span { display: inline-block; width: 28px; height: 5px; border-radius: 3px;
                    background: var(--accent); vertical-align: middle; margin-right: 10px; }
.task-sub { color: var(--muted); font-size: .9rem; line-height: 1.5; min-height: 2.7em; }

/* ----- Thẻ nội dung ------------------------------------------------------- */
div[class*="st-key-card-"] {
  background: var(--surface); border: 1px solid var(--line); border-radius: var(--radius);
  box-shadow: var(--shadow); padding: 22px 24px 24px;
}
.card-title { font-size: 1.12rem; font-weight: 700; color: var(--ink); margin: 0 0 2px; }
.card-note { color: var(--muted); font-size: .9rem; margin: 0; }
/* Thẻ "Kết quả" bám theo màn hình khi cuộn. Phải đặt lên khối bọc ngay ngoài thẻ:
   khối cha của nó cao bằng cả cột nên mới có chỗ để trượt. */
[data-testid="stLayoutWrapper"]:has(> .st-key-card-ket-qua) {
  position: sticky; top: calc(var(--nav-h) + 16px);
}

/* ----- Thẻ kết quả -------------------------------------------------------- */
.verdict { font-size: 1.9rem; font-weight: 700; line-height: 1.2; margin: 6px 0 4px; }
.verdict-tag {
  display: inline-block; padding: 6px 16px; border-radius: 999px; font-size: 1.35rem;
  font-weight: 700; color: var(--ink);
}
.score-row { display: flex; justify-content: space-between; align-items: baseline;
             margin: 14px 0 6px; color: var(--ink-2); font-size: .95rem; }
.score-row b { font-size: 1.25rem; color: var(--ink); font-variant-numeric: tabular-nums; }
.bar { position: relative; height: 12px; border-radius: 999px; background: var(--line-soft); }
.bar > span { display: block; height: 100%; border-radius: 999px; background: var(--accent); }
.bar .cut { position: absolute; top: -5px; bottom: -5px; width: 2px; background: var(--ink); }
.bar-scale { display: flex; justify-content: space-between; color: var(--muted);
             font-size: .78rem; margin-top: 4px; position: relative; }
.bar-scale .cut-label { position: absolute; transform: translateX(-50%); white-space: nowrap;
                        color: var(--ink); font-weight: 600; }
.prob-list { display: grid; gap: 10px; margin-top: 10px; }
.prob-item .head { display: flex; justify-content: space-between; font-size: .95rem;
                   color: var(--ink-2); margin-bottom: 4px; }
.prob-item .head b { color: var(--ink); font-variant-numeric: tabular-nums; }
.note { color: var(--muted); font-size: .86rem; line-height: 1.5; margin-top: 12px; }
.truth { display: flex; align-items: center; gap: 10px; margin-top: 14px; padding: 10px 14px;
         border-radius: 12px; background: #f8f6f0; border: 1px solid var(--line-soft);
         font-size: .95rem; color: var(--ink-2); }
.truth b { color: var(--ink); }
.truth .mark { margin-left: auto; font-weight: 700; font-size: 1.05rem; }
.story { font-size: 1.02rem; line-height: 1.65; color: var(--ink-2); padding: 12px 14px;
         background: #f8f6f0; border-radius: 12px; border: 1px solid var(--line-soft);
         margin: 6px 0 2px; }
.cluster-tag { display: inline-block; padding: 4px 14px; border-radius: 999px;
               background: var(--accent); color: var(--ink); font-weight: 700; }
.kv { display: grid; grid-template-columns: 1fr auto; gap: 4px 16px; font-size: .95rem;
      margin-top: 8px; color: var(--ink-2); }
.kv b { color: var(--ink); text-align: right; font-variant-numeric: tabular-nums; }

/* ----- Sản phẩm giả trong mô phỏng phiên ----------------------------------- */
.product { font-weight: 600; color: var(--ink); margin-bottom: 2px; }
.product-count { color: var(--muted); font-size: .82rem; }
.action-log { display: flex; flex-wrap: wrap; gap: 6px; margin-top: 6px; }
.action-log span { padding: 2px 10px; border-radius: 999px; font-size: .82rem;
                   background: #f3f0e8; color: var(--ink-2); }
.action-log span.cart { background: var(--accent-soft); color: var(--accent-ink); font-weight: 600; }

/* ----- Từ ảnh hưởng (ĐMX) ------------------------------------------------- */
.words { font-size: 1.08rem; line-height: 2.1; color: var(--ink); }
.words span { padding: .12em .3em; border-radius: 6px; }

/* ----- Thành phần có sẵn của Streamlit ------------------------------------ */
[data-testid="stMetric"] {
  background: #f8f6f0; border: 1px solid var(--line-soft); border-radius: 12px;
  padding: 12px 16px 10px;
}
[data-testid="stMetricLabel"] p { color: var(--muted); font-size: .86rem; }
[data-testid="stMetricValue"] { color: var(--ink); font-variant-numeric: tabular-nums; }
[data-testid="stExpander"] details {
  border: 1px solid var(--line); border-radius: 12px; background: var(--surface);
}
[data-testid="stExpander"] summary { font-weight: 500; }
.stButton button, .stFormSubmitButton button { font-weight: 500; border-radius: 999px; }
/* Nút chính nền vàng: chữ sẫm để đọc rõ (chữ trắng trên vàng quá nhạt). */
.stButton button[kind="primary"], .stFormSubmitButton button[kind="primary"] {
  color: var(--ink); font-weight: 600;
}
[data-testid="stAlert"] { border-radius: 12px; }
/* Ô chọn chế độ (segmented control): mục đang chọn chữ sẫm trên nền vàng nhạt cho dễ đọc. */
[data-testid="stButtonGroup"] button[aria-checked="true"] {
  color: var(--ink); background: var(--accent-soft); border-color: var(--accent); font-weight: 600;
}
[data-testid="stButtonGroup"] button[aria-checked="true"] p { color: var(--ink); }

/* ----- Chân trang --------------------------------------------------------- */
.app-foot { margin-top: 28px; padding-top: 16px; border-top: 1px solid var(--line);
            color: var(--muted); font-size: .86rem; display: flex; flex-wrap: wrap;
            justify-content: space-between; gap: 6px 24px; }
.app-foot b { color: var(--ink-2); font-weight: 600; }

/* ----- Màn hình hẹp ------------------------------------------------------- */
@media (max-width: 1100px) {
  .brand-sub { display: none; }
  .st-key-navbar [role="radiogroup"] label { padding: 7px 11px; }
}
@media (max-width: 920px) {
  .stMainBlockContainer { padding-left: 16px; padding-right: 16px; }
  .st-key-navbar { padding: 0 16px; }
  div[class*="st-key-card-"] { padding: 16px; }
  .hero h1 { font-size: 2.1rem; }
}
</style>
"""

BRAND = (
    '<div class="brand"><span class="brand-mark"><i></i><i></i><i></i><i></i></span>'
    '<span class="brand-text"><span class="brand-name">Nhóm 8</span>'
    '<span class="brand-sub">Học máy trong thương mại điện tử</span></span></div>'
)


def navbar(trang: list[str]) -> str:
    """Vẽ thanh điều hướng ngang ở đầu trang, trả về tên trang đang được chọn.

    Các mục là một nhóm nút chọn (radio) của Streamlit được CSS vẽ lại thành thanh
    ngang, nên luôn có đúng một mục được chọn. Trang khác muốn chuyển trang thì đổi
    st.session_state["trang"] (xem `chuyen_trang`).
    """
    with st.container(key="navbar"):
        st.html(BRAND)
        chon = st.radio(
            "Trang", trang, horizontal=True, label_visibility="collapsed", key="trang"
        )
        st.html(f'<a class="nav-cta" href="{LINK_MA_NGUON}" target="_blank">Mã nguồn</a>')
    return chon


def chuyen_trang(ten: str) -> None:
    """Dùng làm on_click của nút: chọn trang `ten` trên thanh điều hướng."""
    st.session_state["trang"] = ten


def page_header(eyebrow: str, title: str, lead: str) -> None:
    """Đầu trang: nhãn nhỏ viết hoa, tiêu đề lớn, một câu giới thiệu.

    `lead` là HTML (được dùng <b>), nên chỉ truyền chữ do chương trình viết sẵn.
    """
    st.html(
        f'<div class="page-head"><div class="page-eyebrow">{html.escape(eyebrow)}</div>'
        f'<h1>{html.escape(title)}</h1><p class="page-lead">{lead}</p></div>'
    )


def card_title(title: str, note: str = "") -> None:
    """Tiêu đề nhỏ ở đầu một thẻ, kèm một dòng ghi chú nếu có."""
    note_html = f'<p class="card-note">{html.escape(note)}</p>' if note else ""
    st.html(f'<div class="card-title">{html.escape(title)}</div>{note_html}')


@contextmanager
def card(key: str):
    """Một thẻ nền trắng bo góc. `key` phải khác nhau trong một trang.

    Thẻ có key "ket-qua" sẽ bám theo màn hình khi cuộn (xem CSS).
    """
    with st.container(key=f"card-{key}") as container:
        yield container


def bieu_do_tang(tang: list[tuple[str, float]], ten_do_do: str, dang_demo: str, dinh_dang: str = ".3f"):
    """Biểu đồ cột ngang so sánh các tầng mô hình. Cột của mô hình đang demo tô màu nhấn,
    các cột khác màu xám. `tang` là danh sách (tên tầng, giá trị) theo thứ tự muốn vẽ."""
    import altair as alt
    import pandas as pd

    bang = pd.DataFrame(tang, columns=["Tầng", "Giá trị"])
    bang["Demo"] = bang["Tầng"] == dang_demo
    bang["Nhãn"] = bang["Giá trị"].map(lambda v: format(v, dinh_dang).replace(".", ","))
    truc_y = alt.Y("Tầng:N", sort=list(bang["Tầng"]), title=None)
    cot = (
        alt.Chart(bang)
        .mark_bar(size=24, cornerRadiusEnd=6)
        .encode(
            x=alt.X(
                "Giá trị:Q",
                title=ten_do_do,
                # Nhãn trục viết kiểu Việt Nam (0,1 thay cho 0.1).
                axis=alt.Axis(tickCount=5, labelExpr=f"replace(format(datum.value, '{dinh_dang}'), '.', ',')"),
            ),
            y=truc_y,
            color=alt.condition("datum.Demo", alt.value("#E8A400"), alt.value("#d3cfc5")),
            tooltip=[alt.Tooltip("Tầng:N"), alt.Tooltip("Nhãn:N", title=ten_do_do)],
        )
    )
    chu = (
        alt.Chart(bang)
        .mark_text(align="left", dx=6, fontSize=14, color="#16140f")
        .encode(x="Giá trị:Q", y=truc_y, text="Nhãn:N")
    )
    bieu_do = (
        (cot + chu)
        .properties(height=46 * len(bang) + 30)
        .configure_axis(
            labelFontSize=14, titleFontSize=13, labelColor="#3d3a33", titleColor="#6f6a5e",
            titleFontWeight="normal", gridColor="#efebe2", domainColor="#e6e1d6",
            tickColor="#e6e1d6", labelLimit=320,
        )
        .configure_view(strokeWidth=0)
    )
    st.altair_chart(bieu_do, width="stretch")


def footer() -> None:
    st.html(
        '<div class="app-foot"><span><b>Học máy trong thương mại điện tử</b> · '
        "Bài tập lớn Học máy · Nhóm 8</span>"
        f"<span>{' · '.join(THANH_VIEN)}</span></div>"
    )
