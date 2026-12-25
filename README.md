# PTIT – Học máy: Bài tập lớn nhóm 8

## Tên đề tài: Ứng dụng học máy trong việc Phân tích và Dự đoán trong lĩnh vực Thương mại điện tử

Các bài toán bao gồm: Dự đoán mua hàng, Dự đoán chi tiêu và Phân tích cảm xúc đánh giá sản phẩm của khách hàng.

Nhóm xây dựng mô hình cho **3 bộ dữ liệu độc lập cùng chủ đề mua sắm và đánh giá sản phẩm**. Mỗi bộ giải một bài toán riêng
(hồi quy, phân cụm, phân loại nhị phân, phân loại văn bản 3 lớp).

## 1. Thành viên và phân công

**Đỗ Văn Tân** (nhóm trưởng) : Tiền xử lý dữ liệu thô và trích chọn đặc trưng cho ba bộ dữ liệu, Xử lý Huấn luyện bộ TaFeng

- Khám phá và xử lý dữ liệu, trích chọn đặc trưng cho cả 3 bộ dữ liệu
- DMX: cào dữ liệu, làm sạch, gán nhãn, đo kappa, chia tập, chuẩn hóa teencode
- Huấn luyện và đánh giá bài toán Hồi quy chi tiêu và phân cụm khách hàng trên tập dữ liệu TaFeng
- Thực hiện huấn luyện và đánh giá tầng sàn cho bộ dữ liệu RetailRocket (Logistic Regression)

**Nguyễn Hải Dương** : Chịu trách nhiệm xử lý và huấn luyện mô hình trên bộ dữ liệu Đánh giá sản phẩm trên Điện Máy Xanh

- DMX: Tiền xử lý dữ liệu đánh giá: làm sạch, chuẩn hóa teencode
- DMX: trích xuất đặc trưng bằng ViSoBERT
- DMX: huấn luyện và so sánh mô hình: 3 cách biểu diễn câu (TF-IDF gốc, TF-IDF chuẩn hóa teencode, ViSoBERT) × 2 thuật toán (Logistic Regression, LinearSVC)
- DMX: tinh chỉnh (fine-tune) toàn bộ ViSoBERT
- Xây dựng web demo cho cả 3 bài toán

**Hoàng Minh Sơn** : Chịu trách nhiệm huấn luyện và đánh giá mô hình trên bộ dữ liệu Nhật ký hành vi trên web bán hàng Retailrocket

- RetailRocket: huấn luyện và so sánh mô hình: tầng chính Random Forest, tầng trần Gradient Boosting

## 2. Ba bộ dữ liệu

| Thư mục        | Nguồn                                                       | Bài toán                                                     | Mỗi dòng là | Số dòng              |
| -------------- | ----------------------------------------------------------- | ------------------------------------------------------------ | ----------- | -------------------- |
| `TaFeng`       | Giao dịch siêu thị Ta Feng (Đài Loan), Kaggle               | Hồi quy chi tiêu tháng 2 của khách; phân cụm khách hàng      | 1 khách     | 16.7 nghìn dòng      |
| `RetailRocket` | Nhật ký hành vi trên web bán hàng Retailrocket, Kaggle      | Phân loại nhị phân: phiên truy cập có kết thúc bằng mua hàng | 1 phiên     | 93.5 nghìn dòng      |
| `DMX`          | Đánh giá sản phẩm Điện Máy Xanh, nhóm tự cào và tự gán nhãn | Phân loại cảm xúc 3 lớp: chê, trung tính, khen               | 1 câu       | 44.3 nghìn dòng      |
| **Tổng**       |                                                             |                                                              |             | **154.5** nghìn dòng |

Chi tiết từng bộ xem `README.md` trong thư mục của bộ đó.

## 3. Cách làm chung

- Khám phá dữ liệu, làm sạch, tạo đặc trưng, chia train / val / test có chống rò rỉ (TaFeng chia theo khách, RetailRocket chia theo thời gian, DMX chia phân tầng theo nhãn).
- Mỗi bộ so sánh **mốc đơn giản** và **3 tầng mô hình**: sàn (mô hình đơn giản), chính, trần (mô hình mạnh nhất).
- Chọn tham số trên val; **chấm test đúng một lần** với mô hình đã chọn.
- Phân tích lỗi và đọc mô hình (hệ số, độ quan trọng đặc trưng) để giải thích kết quả.
- Lưu mô hình cuối vào `<bộ>/models/` để web app dùng.

## 4. Cấu trúc thư mục

```
PTIT-Machine-Learning/
├── README.md
├── requirements.txt
├── .gitignore
├── .streamlit/                      cấu hình giao diện web
├── app/                             web app demo (Streamlit)
│   ├── streamlit_app.py             điểm vào, thanh điều hướng
│   ├── trang_chu.py                 trang chủ
│   ├── trang_mua_hang.py            bài 1: dự đoán mua hàng (RetailRocket)
│   ├── trang_chi_tieu.py            bài 2: chi tiêu và nhóm khách (TaFeng)
│   ├── trang_cam_xuc.py             bài 3: cảm xúc đánh giá (DMX)
│   ├── mo_hinh.py                   nạp mô hình, xử lý đầu vào, dự đoán
│   ├── styles.py                    giao diện dùng chung
│   ├── kiem_tra_web.py              đối chiếu số của web với notebook
│   ├── static/fonts/                phông chữ
│   └── requirements.txt             thư viện riêng của web
├── TaFeng/
│   ├── README.md
│   ├── data/02.clean/khach.csv      mỗi dòng 1 khách: đặc trưng, nhãn, cột chia tập
│   ├── notebooks/
│   │   ├── TaFeng_kham_pha_va_xu_ly.ipynb   khám phá, làm sạch, tạo đặc trưng, chia tập
│   │   ├── 02_hoi_quy.ipynb                 hồi quy chi tiêu tháng 2 (hurdle)
│   │   └── 03_phan_cum.ipynb                phân cụm khách hàng (K-Means)
│   └── models/                      hoi_quy.joblib, phan_cum.joblib
├── RetailRocket/
│   ├── README.md
│   ├── data/02.clean/phien.csv      mỗi dòng 1 phiên: đặc trưng, nhãn, cột chia tập
│   ├── notebooks/
│   │   ├── RR.kham_pha_va_xu_ly.ipynb       khám phá, cắt phiên, tạo đặc trưng, chia tập
│   │   └── 02_RR_phan_loai.ipynb            3 tầng mô hình, chọn ngưỡng, chấm test, phân tích lỗi
│   └── models/                      phan_loai.joblib
└── DMX/
    ├── README.md
    ├── prompt_gan_nhan.md           luật gán nhãn cảm xúc
    ├── data/
    │   ├── 01.raw/                  review và sản phẩm thô
    │   ├── 02.clean/                sau làm sạch
    │   ├── 03.labeled/              đã gán nhãn (dữ liệu chuẩn cuối cùng), kèm mẫu đo kappa
    │   ├── 04.splits/               train / val / test
    │   ├── 05.vectors/              vector câu ViSoBERT
    │   └── teencode.csv             từ điển viết tắt
    ├── src/
    │   ├── 02.lam_sach.py           làm sạch
    │   ├── 03.kappa.py              đo độ tin cậy nhãn
    │   ├── 04.chia_tap.py           chia tập
    │   └── chuan_hoa.py             chuẩn hóa teencode, dùng chung cho notebook và web
    ├── notebooks/
    │   ├── DMX_kham_pha_va_xu_ly.ipynb      khám phá dữ liệu
    │   ├── 02_vector_cau.ipynb              tạo vector câu bằng ViSoBERT
    │   ├── 03_huan_luyen.ipynb              TF-IDF và ViSoBERT đóng băng, chấm test, phân tích lỗi
    │   └── 04_fine_tune.ipynb               tinh chỉnh ViSoBERT (chạy trên Kaggle, cần GPU)
    └── models/                      dmx_tfidf_clf.joblib, dmx_visobert_clf.joblib, kết quả fine-tune (.txt)
```

## 6. Cài đặt và chạy

Chạy một lần ở thư mục gốc (PowerShell):

```
python -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

- Notebook huấn luyện chạy trên Google Colab hoặc Kaggle. Dữ liệu thô của TaFeng và RetailRocket không lưu trong repo, notebook khám phá tự tải lại bằng `kagglehub`.

**Web demo** dùng môi trường riêng (Python 3.11, scikit-learn 1.6.1), không dùng chung với notebook:

```
python -m venv venv-web
.\venv-web\Scripts\Activate.ps1
python -m pip install -r app/requirements.txt
streamlit run app/streamlit_app.py
```

- Web không huấn luyện lại, chỉ đọc mô hình trong các thư mục `models/` và lấy mẫu từ dữ liệu của từng bộ.
- Mô hình ViSoBERT fine-tune nặng khoảng 373 MB, vượt giới hạn của GitHub nên không có trong repo. Tải từ Output của notebook `04_fine_tune.ipynb` trên Kaggle rồi đặt vào `DMX/models/dmx_visobert_finetune/`. Không có thư mục này thì trang cảm xúc dùng mô hình TF-IDF dự phòng và hiện cảnh báo.
- Kiểm tra web cho ra đúng số của notebook: `python app/kiem_tra_web.py`.

## 7. Quy ước chung

- Một môi trường ảo, một `requirements.txt`, một `.gitignore` ở thư mục gốc cho cả dự án; riêng web demo có môi trường và `app/requirements.txt` riêng.
- Mỗi bộ dữ liệu cùng một khuôn: `README.md`, `data/`, `notebooks/`, `models/`. DMX có thêm `src/`.
- `random_state=42` ở mọi bước ngẫu nhiên để chạy lại ra cùng kết quả; riêng fine-tune ViSoBERT chạy 3 seed 42, 43, 44 rồi báo trung bình.
