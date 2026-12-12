# PTIT – Học máy

Dự án bài tập lớn Học máy: xây dựng mô hình của ba bộ dữ liệu độc lập, dùng một app chung để trực quan hóa

## Các bộ dữ liệu

| Thư mục      | Bộ dữ liệu                                       | Bài toán                                  | Trạng thái                                     |
| ------------ | ------------------------------------------------ | ----------------------------------------- | ---------------------------------------------- |
| RetailRocket | Nhật ký hành vi trên web bán hàng (Retailrocket) | Phân loại phiên truy cập có mua hay không | Đã tạo bảng phiên và chia tập, chưa huấn luyện |
| TaFeng       | Giao dịch siêu thị Ta-Feng                       | Hồi quy chi tiêu và phân cụm khách hàng   | Xong hồi quy và phân cụm, đã lưu mô hình       |
| DMX          | Đánh giá sản phẩm Điện Máy Xanh                  | Phân loại cảm xúc 3 lớp                   | Đã tạo vector ViSoBERT và huấn luyện bản đầu   |

## Cấu trúc

```
PTIT-Machine-Learning/
├── README.md
├── requirements.txt     một tệp chung cho cả dự án
├── .gitignore
├── app.py               web app chung (Streamlit)
├── RetailRocket/
│   ├── README.md
│   ├── data/
│   │   ├── 01.raw/          events.csv tải từ Kaggle (không đưa lên git)
│   │   └── 02.clean/        phien.csv: mỗi dòng một phiên, đã có đặc trưng, nhãn và cột chia tập
│   └── notebooks/
│       └── RR.kham_pha_va_xu_ly.ipynb
├── TaFeng/
│   ├── README.md
│   ├── data/
│   │   └── 02.clean/        khach.csv: mỗi dòng một khách, đã có đặc trưng, nhãn và cột chia tập
│   ├── notebooks/
│   │   ├── TaFeng_kham_pha_va_xu_ly.ipynb   khám phá, xử lý (dữ liệu thô tải bằng kagglehub)
│   │   ├── 02_hoi_quy.ipynb                 hồi quy chi tiêu tháng 2 (hurdle)
│   │   └── 03_phan_cum.ipynb                phân cụm khách hàng (K-Means)
│   └── models/
│       ├── hoi_quy.joblib
│       └── phan_cum.joblib
└── DMX/
    ├── README.md
    ├── prompt_gan_nhan.md   luật để Claude gán nhãn
    ├── data/
    │   ├── 01.raw/          dữ liệu thô: review, sản phẩm
    │   ├── 02.clean/        làm sạch
    │   ├── 03.labeled/      dữ liệu đã gán nhãn (nhãn sao, nhãn AI/người): dữ liệu chuẩn cuối cùng; kèm mẫu đo kappa
    │   └── 04.splits/       train / val / test để huấn luyện
    ├── src/             code từng bước (02.lam_sach.py, 04.chia_tap.py), 03.kappa.py đo độ tin cậy nhãn
    ├── notebooks/
    │   ├── DMX_kham_pha_va_xu_ly.ipynb
    │   ├── 02_vector_cau.ipynb      tạo vector câu bằng ViSoBERT
    │   └── 03_huan_luyen.ipynb
    └── models/          mô hình đã huấn luyện
```

## Quy ước chung

- Một môi trường ảo, một `requirements.txt`, một `.gitignore` ở thư mục gốc cho cả dự án.
- Mỗi bộ dữ liệu cùng một khuôn: `README.md`, `data/`, `notebooks/`, `models/`. DMX có thêm `src/` và dữ liệu chia đủ các bước `01.raw` … `04.splits`.
- Tên thư mục đặt theo tên nguồn dữ liệu, không dấu, không dấu cách.
- Không sửa tay tệp trong `01.raw/`. Các thư mục `02` và `04` do code sinh ra, xóa đi thì chạy lại code là có; `03.labeled/reviews.csv` là kết quả gán nhãn nên không tạo lại bằng code.
- Các bước đánh số giống nhau: 01 thô, 02 làm sạch, 03 gán nhãn, 04 chia tập, 05 huấn luyện. Thư mục dữ liệu và script mang số của bước tạo ra nó.
- Mỗi bộ cuối cùng lưu mô hình vào `<bộ>/models/`: nhận dữ liệu đầu vào, trả ra kết quả dự đoán. Web app chỉ đọc mô hình từ đây.

## Web app

Một app chung, thanh menu `RetailRocket | TaFeng | DMX`. Bấm vào bộ nào thì app hiện phần của bộ đó: trực quan hóa dữ liệu và nạp mô hình để nhập thử, xem kết quả.

## Cài đặt

Chạy một lần ở thư mục gốc (PowerShell):

```
python -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

Mỗi lần mở terminal mới: `.\venv\Scripts\Activate.ps1` rồi `cd` vào thư mục của bộ dữ liệu để chạy.
