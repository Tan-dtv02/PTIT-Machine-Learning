# TaFeng – Dự đoán số tiền chi tiêu tháng sau của khách và phân cụm nhóm khách khách hàng

Bộ dữ liệu giao dịch của siêu thị Ta Feng (Đài Loan), từ 01/11/2000 đến 28/02/2001, lấy trên Kaggle:
https://www.kaggle.com/datasets/chiranjivdas09/ta-feng-grocery-dataset

Bộ này giải 2 bài toán trên cùng một bảng khách hàng (mỗi khách một dòng, hành vi từ tháng 11 đến tháng 1):

- **Hồi quy:** dự đoán số tiền khách chi trong tháng 2. Khách không quay lại thì chi tiêu tháng 2 bằng 0.
- **Phân cụm:** chia khách thành các nhóm có hành vi mua giống nhau, đặt tên và mô tả từng nhóm.

## 1. Tóm tắt kết quả

| Bài toán | Mô hình chọn                         | Kết quả trên test                                                                                     |
| -------- | ------------------------------------ | ----------------------------------------------------------------------------------------------------- |
| Hồi quy  | Hurdle: logistic + Gradient Boosting | R² 0,176 (mốc đoán bừa T2 = T1: -0,560); 20% khách được đoán chi nhiều nhất nắm 45,1% tiền tháng 2    |
| Phân cụm | K-Means, k = 3                       | 3 nhóm: Thân thiết, Mua theo đợt, Vãng lai; nhóm Thân thiết (24,5% khách) góp 48,2% doanh thu tháng 2 |

## 2. Các bước

| Bước                   | Làm gì                                                                             | Ở đâu                                      | Ra                        |
| ---------------------- | ---------------------------------------------------------------------------------- | ------------------------------------------ | ------------------------- |
| 1. Thu thập            | Tải từ Kaggle bằng `kagglehub`, đọc thẳng từ bộ nhớ đệm, không lưu vào repo        | `notebooks/TaFeng_kham_pha_va_xu_ly.ipynb` |                           |
| 2. Làm sạch, đặc trưng | Làm sạch, chọn mốc thời gian và ngưỡng, gom mỗi khách một dòng, tạo nhãn, chia tập | `notebooks/TaFeng_kham_pha_va_xu_ly.ipynb` | `data/02.clean/khach.csv` |
| 3. Hồi quy             | Mốc so sánh, LASSO một bước, hurdle 2 tầng, chấm test, phân tích, đọc mô hình      | `notebooks/02_hoi_quy.ipynb`               | `models/hoi_quy.joblib`   |
| 4. Phân cụm            | K-Means, chọn số cụm, chân dung cụm, kiểm tra lại bằng tháng 2, vẽ PCA             | `notebooks/03_phan_cum.ipynb`              | `models/phan_cum.joblib`  |

## 3. Dữ liệu và xử lý

| Tệp                                      | Nội dung                                                                              |
| ---------------------------------------- | ------------------------------------------------------------------------------------- |
| `ta_feng_all_months_merged.csv` (Kaggle) | 817 nghìn dòng mua (mỗi dòng một món), 32.266 khách, 23.812 sản phẩm, 2.012 nhóm hàng |
| `data/02.clean/khach.csv`                | 16.734 khách, mỗi khách một dòng: đặc trưng, nhãn và cột `tap` (train / val / test)   |

Tóm tắt kết quả khám phá dữ liệu, làm sạch:

- Không có dòng trùng, không có số lượng hay tiền bán âm (không có dòng trả hàng)
- 626 khách không khai nhóm tuổi, điền `Unknown`cho 626 khách trống
- Các dòng tiền bán rất lớn là khách mua sỉ, giữ lại
- Từ 19/12 đến 25/12/2000 mỗi ngày chỉ 73 đến 176 khách (ngày thường 800 đến 1.700), có thể thiếu dữ liệu. Nằm trong khoảng tính đặc trưng, ảnh hưởng đều mọi khách nên vẫn giữ.

Chọn mốc thời gian và ngưỡng:

- Tháng 11 đến tháng 1 dùng để tính đặc trưng, mốc tính ngày là 31/01/2001. Tháng 2 dùng để tính nhãn.
- Chỉ giữ khách đi siêu thị từ 2 ngày trở lên trong tháng 11 đến tháng 1 (đếm không tính tháng 2 để tránh rò rỉ): 16.734 khách.
  Cần ít nhất 2 lần đi mới tính được khoảng cách giữa các lần mua; ngưỡng cao hơn chỉ còn khách trung thành, bài toán dễ đi một cách giả tạo.

- Kết quả xét ngưỡng (xem chi tiết trong `TaFeng_kham_pha_va_xu_ly.ipynb`)
  | Ngưỡng (số ngày đi) | Số khách | Có mua tháng 2 |
  | ------------------- | -------- | -------------- |
  | ≥ 1 | 28.610 | 46,3% |
  | ≥ 2 (chọn) | 16.734 | 61,0% |
  | ≥ 3 | 10.735 | 71,7% |
  | ≥ 4 | 7.295 | 78,7% |
  | ≥ 5 | 5.145 | 84,1% |

Dữ liệu sạch, sẵn sàng chia tập để huấn luyện và kiểm tra, nằm trong `khach.csv`, các cột lần lượt:

| Nhóm                            | Cột                                                                                      |
| ------------------------------- | ---------------------------------------------------------------------------------------- |
| Tần suất, thời gian             | `so_lan_di`, `ngay_tu_lan_cuoi`, `ngay_tu_lan_dau`, `kc_tb_giua_2_lan`                   |
| Tiền                            | `tong_tien`, `tien_tb_moi_lan`, `tien_lon_nhat_1_lan`, `tien_thang_1`                    |
| Sản phẩm                        | `tong_sp_mua` (tổng số lượng), `so_sp_khac_nhau`, `so_nhom_hang`                         |
| Thông tin khách                 | `nhom_tuoi`, `khu_vuc`                                                                   |
| Cột phụ, không đưa vào mô hình  | `khach`, `tap`                                                                           |
| Nhãn (dùng để hurdle, chia tập) | `tien_thang_2` (tiền chi tháng 2, không mua bằng 0), `co_mua_t2` (1 có mua, 0 không mua) |

## 4. Chia tập

Chia ngẫu nhiên theo khách, giữ tỉ lệ có mua tháng 2 như nhau (`random_state=42`).
Không chia theo thời gian vì mọi khách dùng cùng một mốc.

| Tập   | Số khách | Tỉ lệ có mua tháng 2 |
| ----- | -------- | -------------------- |
| train | 11.713   | 61%                  |
| val   | 2.510    | 61%                  |
| test  | 2.511    | 61%                  |

## 5. Hồi quy chi tiêu tháng 2 (`notebooks/02_hoi_quy.ipynb`)

### 5.1 Cách làm

- **Nhãn:** dự đoán `log(1 + tien_thang_2)` vì tiền tháng 2 lệch rất mạnh (trung vị 364, lớn nhất 444.328 do khách mua sỉ). 39% khách chi 0.
- **Thước đo:** MAE, RMSE, R² trên thang log, chấm trên **toàn bộ** khách kể cả khách chi 0. Trên test thêm MAE trên tiền thật
  và "top 20%": 20% khách được đoán chi nhiều nhất chiếm bao nhiêu % tiền tháng 2 (chọn bừa: 20%).
- **Mô hình hurdle (2 bước):** bước 1 logistic đoán khách có quay lại không (học trên tất cả khách); bước 2 đoán log tiền nếu quay lại
  (chỉ học trên khách có mua). Dự đoán = xác suất quay lại × log tiền nếu mua.
- Cột số chuẩn hóa, cột chữ one-hot, gói chung với mô hình trong một pipeline (chỉ học trên train). Chọn tham số trên val, chấm test một lần.

| Dòng      | Mô hình                                      | Tham số chọn trên val                   |
| --------- | -------------------------------------------- | --------------------------------------- |
| Mốc       | Đoán trung bình (chỉ chấm trên test)         |                                         |
| Sàn       | Đoán tháng 2 = tiền tháng 1                  |                                         |
| Tham khảo | LASSO một bước (không có logistic)           | alpha = 0,0001                          |
| Chính     | Hurdle: logistic + LASSO                     | logistic C = 0,01; LASSO alpha = 0,0001 |
| Trần      | Hurdle: cùng logistic đó + Gradient Boosting | 300 cây, learning rate 0,05, độ sâu 3   |

Chính và trần dùng chung bước 1, chỉ khác mô hình bước 2, nên so sánh được công bằng.

### 5.2 Kết quả

So trên val:

| Mô hình                 | MAE (log) | RMSE (log) | R²     |
| ----------------------- | --------- | ---------- | ------ |
| Sàn: T2 = T1            | 3,032     | 4,346      | -0,595 |
| LASSO một bước          | 2,780     | 3,120      | 0,178  |
| Chính: logistic + LASSO | 2,783     | 3,119      | 0,178  |
| Trần: logistic + GBM    | 2,784     | 3,117      | 0,179  |

Chấm test một lần:

| Mô hình                         | MAE (log) | RMSE (log) | R²        | MAE (tiền) | Top 20%   |
| ------------------------------- | --------- | ---------- | --------- | ---------- | --------- |
| Đoán trung bình                 | 3,297     | 3,470      | ≈ 0       | 988        | 20,4%     |
| Sàn: T2 = T1                    | 3,024     | 4,334      | -0,560    | 1.350      | 40,2%     |
| LASSO một bước                  | 2,828     | 3,163      | 0,169     | 1.054      | 43,5%     |
| Chính: logistic + LASSO         | 2,819     | 3,155      | 0,173     | 875        | 44,3%     |
| **Trần: logistic + GBM (chọn)** | **2,813** | **3,149**  | **0,176** | **855**    | **45,1%** |

Mức tối đa của cột top 20% (xếp theo tiền thật) là 69,5%.

| Hai bước của hurdle (test)               | Logistic / LASSO          | GBM                       |
| ---------------------------------------- | ------------------------- | ------------------------- |
| Bước 1: có quay lại không (AUC)          | 0,717                     |                           |
| Bước 2: chi bao nhiêu, trên khách có mua | MAE (log) 0,748, R² 0,270 | MAE (log) 0,718, R² 0,323 |

Nhận định:

- Cả 3 mô hình đều tốt hơn 2 mốc; kết quả test gần với val nên mô hình không bị quá khớp.
- Hurdle có lợi rõ nhất trên tiền thật: MAE tiền giảm từ 1.054 (LASSO một bước) xuống 855 (trần), khoảng 19%.
- Trên thang log, 3 mô hình gần như ngang nhau: GBM đoán tiền tốt hơn LASSO ở bước 2, nhưng sai số chung chủ yếu đến từ bước 1.
- Về ứng dụng: 20% khách được đoán chi nhiều nhất nắm 45,1% tiền tháng 2, gấp 2,25 lần chọn bừa, đạt khoảng 65% mức tối đa.

### 5.3 Phân tích kết quả

- **Nút thắt ở bước 1, do dữ liệu chứ không do mô hình.** Thay logistic bằng Gradient Boosting cho bước 1 chỉ tăng AUC val từ 0,728 lên 0,731.
  Tỉ lệ quay lại tăng đều theo số lần đi (2 lần: 42%, 5 lần: 75%, từ 10 lần: 95%), nhưng 56,4% khách chỉ có 2–3 lần đi,
  tỉ lệ quay lại 42–57%, gần như không đủ thông tin để đoán. Tháng 2 lại là tháng ngay sau Tết (24/01/2001).
- **Theo nhóm khách (val):** khách ít lịch sử (2–3 lần đi) AUC bước 1 chỉ 0,594, R² 0,028; khách từ 4 lần đi AUC 0,726, R² 0,149.
  Sai số lớn tập trung ở nhóm ít lịch sử, cũng là nhóm đông nhất.
- **Cách ghép 2 bước:** đặt ngưỡng (xác suất ≥ 0,5 thì đoán tiền, ngược lại đoán 0) cho MAE val thấp hơn (2,498 so với 2,784)
  nhưng R² xấu hẳn (-0,297). Nhân xác suất là đoán giá trị trung bình (hợp RMSE, R²), đặt ngưỡng là đoán giá trị trung vị (hợp MAE).
  Giữ nhân xác suất vì R² dùng để so với các mốc và dự đoán cộng lại được thành tổng doanh thu.

### 5.4 Đọc mô hình

- **Logistic (bước 1)** dựa vào tần suất và độ gần đây: `so_lan_di` +0,499 (tăng 1 độ lệch chuẩn thì odds quay lại gấp khoảng 1,65 lần),
  `ngay_tu_lan_cuoi` -0,411, `kc_tb_giua_2_lan` -0,283, `ngay_tu_lan_dau` +0,286.
- **LASSO (bước 2)** dựa vào độ rộng giỏ hàng và mức chi: `so_nhom_hang` +0,639, `tien_tb_moi_lan` +0,349; khách trên 65 và dưới 25 tuổi chi ít hơn.
  Alpha tối ưu rất nhỏ nên chỉ 2/30 cột bị đưa về 0.
- **Gradient Boosting (bước 2)** dựa nhiều nhất vào `tong_tien` (độ quan trọng khoảng 0,49), sau đó `tien_tb_moi_lan` (0,17), `tong_sp_mua` (0,09).
  Tuổi và khu vực không nằm trong top 10: mức chi chủ yếu do thói quen mua hàng.

## 6. Phân cụm khách hàng (`notebooks/03_phan_cum.ipynb`)

### 6.1 Cách làm

- 5 cột hành vi: `so_lan_di` (tần suất), `ngay_tu_lan_cuoi` (độ gần đây), `tong_tien` (giá trị), `tien_tb_moi_lan`, `so_nhom_hang`.
- Lấy log1p (các cột lệch mạnh, có khách mua sỉ) rồi chuẩn hóa, vì K-Means tính khoảng cách.
- Dùng cả 16.734 khách. Nhãn tháng 2 **không dùng để phân cụm**, chỉ dùng để kiểm tra lại sau cùng.

### 6.2 Chọn số cụm

Thử k từ 2 đến 8 (silhouette tính trên mẫu 5.000 khách):

| k          | 2      | 3      | 4      | 5      | 6      | 7      | 8      |
| ---------- | ------ | ------ | ------ | ------ | ------ | ------ | ------ |
| Quán tính  | 53.589 | 40.639 | 34.947 | 30.403 | 27.690 | 25.352 | 23.626 |
| Silhouette | 0,304  | 0,287  | 0,242  | 0,244  | 0,247  | 0,231  | 0,231  |

Chọn **k = 3**: đúng điểm gãy của đường elbow, silhouette vẫn cao. k = 2 quá thô (chỉ tách được đi nhiều / đi ít).
Silhouette khoảng 0,29 là mức thường gặp với dữ liệu khách hàng thật: hành vi thay đổi liên tục, các cụm không tách rời hẳn.

### 6.3 Ba nhóm khách và kiểm tra bằng tháng 2

| Nhóm         | % khách | Số lần đi | Lần cuối cách | Tổng chi | Chi mỗi lần | Số nhóm hàng | Quay lại T2 | % doanh thu T2 |
| ------------ | ------- | --------- | ------------- | -------- | ----------- | ------------ | ----------- | -------------- |
| Thân thiết   | 24,5%   | 8         | 5 ngày        | 5.768    | 704         | 35           | 86%         | 48,2%          |
| Mua theo đợt | 42,3%   | 3         | 16 ngày       | 3.380    | 1.207       | 20           | 54%         | 38,9%          |
| Vãng lai     | 33,2%   | 2         | 20 ngày       | 928      | 326         | 7            | 52%         | 12,9%          |

Các cột hành vi là trung vị của từng nhóm (tháng 11 đến tháng 1).

- 1/4 khách (Thân thiết) mang lại gần 1/2 doanh thu tháng 2.
- Mua theo đợt đi ít như Vãng lai nhưng mỗi lần chi gấp khoảng 3,7 lần: đi ít không có nghĩa là kém giá trị.
- Phân cụm chỉ dùng dữ liệu tháng 11 đến tháng 1 nhưng tách được hành vi tháng 2, nên các cụm có ý nghĩa thật.
- Khớp với phần hồi quy: 2 nhóm Mua theo đợt và Vãng lai chỉ quay lại khoảng 50%, nên khó đoán.
- PCA nén 5 cột về 2 chiều giữ lại 83,3% thông tin: 3 nhóm chiếm 3 vùng liền nhau của cùng một đám khách, giải thích vì sao silhouette không cao.

## 7. Mô hình đã lưu

Hai tệp trong `models/` là dict, đọc bằng `joblib.load`:

| Tệp               | Gồm                                                                            | Cách dùng                                                                                                                        |
| ----------------- | ------------------------------------------------------------------------------ | -------------------------------------------------------------------------------------------------------------------------------- |
| `hoi_quy.joblib`  | `logistic`, `buoc_2` (GBM), `cot_so`, `cot_chu`, `ten_mo_hinh`, `ket_qua_test` | p = `logistic.predict_proba(...)[:, 1]`, tiền nếu mua = expm1(`buoc_2.predict(...)`), dự đoán = expm1(p × `buoc_2.predict(...)`) |
| `phan_cum.joblib` | `chuan_hoa`, `kmeans`, `pca`, `cot`, `ten_cum`, `chan_dung`, `kiem_tra_t2`     | 5 cột -> log1p -> `chuan_hoa.transform` -> `kmeans.predict` -> `ten_cum`                                                         |

Cả hai mô hình nhận bảng có đúng tên cột như `khach.csv`. Mô hình lưu bằng scikit-learn trên Colab, cần cài cùng phiên bản scikit-learn khi nạp lại.

## 8.

1. `TaFeng_kham_pha_va_xu_ly.ipynb`: tải dữ liệu thô bằng `kagglehub`, tạo `data/02.clean/khach.csv`.
2. `02_hoi_quy.ipynb` và `03_phan_cum.ipynb`: đọc `khach.csv`, huấn luyện, lưu mô hình vào `models/`.
