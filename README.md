# PTIT – Học máy

Dự án bài tập lớn Học máy: xây dựng mô hình của ba bộ dữ liệu độc lập, dùng một app chung để trực quan hóa

## Các bộ dữ liệu

| Thư mục | Bộ dữ liệu                      | Bài toán                | Trạng thái                   |
| ------- | ------------------------------- | ----------------------- | ---------------------------- |
| A       | (chưa chọn)                     |                         |                              |
| B       | (chưa chọn)                     |                         |                              |
| DMX     | Đánh giá sản phẩm Điện Máy Xanh | Phân loại cảm xúc 3 lớp | Đã chia tập, chưa huấn luyện |

## Cấu trúc

```
PTIT-Machine-Learning/
├── README.md
├── requirements.txt     một tệp chung cho cả dự án
├── .gitignore
├── app/                  web app chung
├── A/, B/
└── DMX/
    ├── README.md
    ├── prompt_gan_nhan.md   luật để Claude gán nhãn
    ├── data/
    │   ├── 01.raw/          dữ liệu thô: review, sản phẩm
    │   ├── 02.clean/        làm sạch
    │   ├── 03.labeled/      dữ liệu đã gán nhãn (nhãn sao, nhãn AI/người): dữ liệu chuẩn cuối cùng; kèm mẫu đo kappa
    │   └── 04.splits/       train / val / test để huấn luyện
    ├── src/             code từng bước (02.lam_sach.py, 04.chia_tap.py), 03.kappa.py đo độ tin cậy nhãn
    ├── notebooks/       phân tích, huấn luyện
    └── models/          mô hình đã huấn luyện (chưa có)
```

## Quy ước chung

- Một môi trường ảo, một `requirements.txt`, một `.gitignore` ở thư mục gốc cho cả dự án.
- Mỗi bộ dữ liệu cùng một khuôn: `data/` (`01.raw` … `04.splits`), `src/`, `notebooks/`, `models/`, `README.md`.
- Không sửa tay tệp trong `01.raw/`. Các thư mục `02` và `04` do code sinh ra, xóa đi thì chạy lại code là có; `03.labeled/reviews.csv` là kết quả gán nhãn nên không tạo lại bằng code.
- Các bước đánh số giống nhau: 01 thô, 02 làm sạch, 03 gán nhãn, 04 chia tập, 05 huấn luyện. Thư mục dữ liệu và script mang số của bước tạo ra nó.
- Mỗi bộ cuối cùng lưu mô hình vào `<bộ>/models/`: nhận dữ liệu đầu vào, trả ra kết quả dự đoán. Web app chỉ đọc mô hình từ đây.
- Tệp văn bản dùng xuống dòng CRLF.

## Web app

Một app chung, thanh menu `A | B | DMX`. Bấm vào bộ nào thì app hiện phần của bộ đó: trực quan hóa dữ liệu từ `03.labeled/` (khách hàng đánh giá sản phẩm thế nào) và nạp mô hình để nhập thử, xem kết quả.

## Cài đặt

Chạy một lần ở thư mục gốc (PowerShell):

```
python -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

Mỗi lần mở terminal mới: `.\venv\Scripts\Activate.ps1` rồi `cd` vào thư mục của bộ dữ liệu để chạy.
