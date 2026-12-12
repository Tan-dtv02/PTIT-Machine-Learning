# TaFeng – Dự đoán chi tiêu tháng sau và phân cụm khách hàng

Bộ dữ liệu giao dịch của siêu thị Ta Feng (Đài Loan), từ 01/11/2000 đến 28/02/2001, lấy trên Kaggle:
https://www.kaggle.com/datasets/chiranjivdas09/ta-feng-grocery-dataset

**Bài toán:** dựa vào hành vi mua của khách từ tháng 11 đến tháng 1, dự đoán số tiền khách đó chi trong tháng 2.
Khách không quay lại thì chi tiêu tháng 2 bằng 0. Cùng bảng khách này dùng thêm cho phân cụm khách hàng.

## Các bước

| Bước                   | Làm gì                                                                             | Ở đâu                                      | Ra                         |
| ---------------------- | ---------------------------------------------------------------------------------- | ------------------------------------------ | -------------------------- |
| 1. Thu thập            | Tải từ Kaggle bằng `kagglehub`, đọc thẳng từ bộ nhớ đệm, không lưu vào repo        | `notebooks/TaFeng_kham_pha_va_xu_ly.ipynb` |                            |
| 2. Làm sạch, đặc trưng | Làm sạch, chọn mốc thời gian và ngưỡng, gom mỗi khách một dòng, tạo nhãn, chia tập | `notebooks/TaFeng_kham_pha_va_xu_ly.ipynb` | `data/02.clean/khach.csv`  |
| 3. Hồi quy             | Dự đoán chi tiêu tháng 2: mốc so sánh, LASSO một bước, hurdle (2 bước), phân tích  | `notebooks/02_hoi_quy.ipynb`               | `models/hoi_quy.joblib`    |
| 4. Phân cụm            | K-Means chia khách thành 3 nhóm, kiểm tra lại bằng tháng 2                         | `notebooks/03_phan_cum.ipynb`              | `models/phan_cum.joblib`   |

## Dữ liệu

| Tệp                                      | Nội dung                                                                            |
| ---------------------------------------- | ----------------------------------------------------------------------------------- |
| `ta_feng_all_months_merged.csv` (Kaggle) | 817.741 dòng mua (mỗi dòng một món), 32.266 khách, 23.812 sản phẩm, 2.012 nhóm hàng |
| `02.clean/khach.csv`                     | 16.734 khách, mỗi khách một dòng: đặc trưng, nhãn và cột `tap` (train / val / test) |

Làm sạch:

- Không có dòng trùng, không có số lượng hay tiền bán âm (không có dòng trả hàng).
- 626 khách không khai nhóm tuổi, điền `Unknown`.
- Các dòng tiền bán rất lớn là khách mua sỉ (đơn giá ổn định), giữ lại.
- Từ 19/12 đến 25/12/2000 mỗi ngày chỉ 73 đến 176 khách (ngày thường 800 đến 1.700), có thể thiếu dữ liệu. Nằm trong khoảng tính đặc trưng, ảnh hưởng đều mọi khách nên vẫn giữ.

Mốc thời gian và ngưỡng:

- Tháng 11 đến tháng 1 dùng để tính đặc trưng, mốc tính ngày là 31/01/2001. Tháng 2 dùng để tính nhãn.
- Chỉ giữ khách đi siêu thị từ 2 ngày trở lên trong tháng 11 đến tháng 1 (đếm không tính tháng 2 để tránh rò rỉ): 16.734 khách.

| Ngưỡng (số ngày đi) | Số khách | Có mua tháng 2 |
| ------------------- | -------- | -------------- |
| ≥ 1                 | 28.610   | 46,3%          |
| ≥ 2 (chọn)          | 16.734   | 61,0%          |
| ≥ 3                 | 10.735   | 71,7%          |
| ≥ 4                 | 7.295    | 78,7%          |
| ≥ 5                 | 5.145    | 84,1%          |

Các cột trong `khach.csv`:

| Nhóm                           | Cột                                                                                      |
| ------------------------------ | ---------------------------------------------------------------------------------------- |
| Tần suất, thời gian            | `so_lan_di`, `ngay_tu_lan_cuoi`, `ngay_tu_lan_dau`, `kc_tb_giua_2_lan`                   |
| Tiền                           | `tong_tien`, `tien_tb_moi_lan`, `tien_lon_nhat_1_lan`, `tien_thang_1`                    |
| Sản phẩm                       | `tong_sp_mua` (tổng số lượng), `so_sp_khac_nhau`, `so_nhom_hang`                         |
| Thông tin khách                | `nhom_tuoi`, `khu_vuc`                                                                   |
| Cột phụ, không đưa vào mô hình | `khach`, `tap`                                                                           |
| Nhãn                           | `tien_thang_2` (tiền chi tháng 2, không mua bằng 0), `co_mua_t2` (1 có mua, 0 không mua) |

## Chia tập

Chia ngẫu nhiên theo khách, giữ tỉ lệ có mua tháng 2 như nhau (`random_state=42`).
Không chia theo thời gian vì mọi khách dùng cùng một mốc.

| Tập   | Số khách | Tỉ lệ có mua tháng 2 |
| ----- | -------- | -------------------- |
| train | 11.713   | 61%                  |
| val   | 2.510    | 61%                  |
| test  | 2.511    | 61%                  |

## Kết quả hồi quy

Dự đoán trên log(1 + tiền tháng 2), chấm trên toàn bộ khách (kể cả khách chi 0). Mô hình hurdle gồm 2 bước:
bước 1 logistic đoán khách có quay lại không, bước 2 đoán chi bao nhiêu nếu quay lại (học trên khách có mua).
Dự đoán = xác suất quay lại × log tiền nếu mua.

| Mô hình                        | MAE (log) | RMSE (log) | R²     | MAE (tiền) | Top 20% khách nắm % tiền T2 |
| ------------------------------ | --------- | ---------- | ------ | ---------- | --------------------------- |
| Đoán trung bình                | 3,297     | 3,470      | ≈ 0    | 988        | 20,4%                       |
| Sàn: T2 = T1                   | 3,024     | 4,334      | -0,560 | 1.350      | 40,2%                       |
| LASSO một bước (tham khảo)     | 2,828     | 3,163      | 0,169  | 1.054      | 43,5%                       |
| Chính: logistic + LASSO        | 2,819     | 3,155      | 0,173  | 875        | 44,3%                       |
| **Trần: logistic + GBM (chọn)** | **2,813** | **3,149**  | **0,176** | **855** | **45,1%**                   |

Kết quả trên tập test. Mức tối đa của cột top 20% (xếp theo tiền thật) là 69,5%.

| Phần của hurdle (mức trần)            | Kết quả trên test         |
| ------------------------------------- | ------------------------- |
| Bước 1: có quay lại không (logistic)  | AUC 0,717                 |
| Bước 2: chi bao nhiêu (GBM, khách có mua) | MAE (log) 0,718, R² 0,323 |

Nhận định chính:

- Cả 3 mô hình đều tốt hơn 2 mốc. Hurdle có lợi rõ nhất trên tiền thật: MAE tiền giảm từ 1.054 xuống 855 (~19%).
- Nút thắt là bước 1. Bước 2 đoán tiền khá tốt, nhưng đoán khách có quay lại hay không chỉ đạt AUC ~0,72.
  Thử mô hình mạnh hơn (GBM) và thêm đặc trưng đều không vượt được -> giới hạn nằm ở dữ liệu:
  56,4% khách chỉ có 2-3 lần đi trước tháng 2, và tháng 2 là tháng ngay sau Tết (24/01/2001).
- Đặt ngưỡng 0,5 thay cho nhân xác suất cho MAE thấp hơn (2,50 trên val) nhưng R² xấu đi: nhân xác suất là đoán giá trị trung bình (hợp RMSE, R²), đặt ngưỡng là đoán giá trị trung vị (hợp MAE).
- Về ứng dụng: 20% khách được đoán chi nhiều nhất nắm 45,1% tiền tháng 2, gấp 2,25 lần chọn bừa.

## Kết quả phân cụm

K-Means trên 5 cột `so_lan_di`, `ngay_tu_lan_cuoi`, `tong_tien`, `tien_tb_moi_lan`, `so_nhom_hang` (lấy log1p rồi chuẩn hóa).
Chọn k = 3 bằng elbow và silhouette (0,287). Hành vi tháng 2 chỉ dùng để kiểm tra lại, không dùng để phân cụm.

| Cụm          | % khách | Số lần đi | Chi mỗi lần | Quay lại T2 | % doanh thu T2 |
| ------------ | ------- | --------- | ----------- | ----------- | -------------- |
| Thân thiết   | 24,5%   | 8         | 704         | 86%         | 48,2%          |
| Mua theo đợt | 42,3%   | 3         | 1.207       | 54%         | 38,9%          |
| Vãng lai     | 33,2%   | 2         | 326         | 52%         | 12,9%          |

Số lần đi và chi mỗi lần là trung vị của từng cụm.

- 1/4 khách (Thân thiết) mang lại gần 1/2 doanh thu tháng 2.
- Mua theo đợt đi ít như Vãng lai nhưng mỗi lần chi gấp ~3,7 lần.
- Khớp với phần hồi quy: 2 nhóm Mua theo đợt và Vãng lai chỉ quay lại ~50%, nên khó đoán.

## Dùng mô hình

Hai tệp trong `models/` là dict, đọc bằng `joblib.load`:

| Tệp               | Gồm                                                                                   | Cách dự đoán                                                                 |
| ----------------- | ------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------- |
| `hoi_quy.joblib`  | `logistic`, `buoc_2` (GBM), `cot_so`, `cot_chu`, `ten_mo_hinh`, `ket_qua_test`        | p = `logistic.predict_proba`, tiền = expm1(p × `buoc_2.predict`)             |
| `phan_cum.joblib` | `chuan_hoa`, `kmeans`, `pca`, `cot`, `ten_cum`, `chan_dung`, `kiem_tra_t2`            | 5 cột -> log1p -> `chuan_hoa.transform` -> `kmeans.predict` -> `ten_cum`     |

Mô hình lưu bằng scikit-learn trên Colab, cần cài cùng phiên bản scikit-learn khi nạp lại.
