# RetailRocket – Dự đoán phiên truy cập có mua hàng hay không

Bộ dữ liệu nhật ký hành vi của khách trên một website bán hàng thật, do Retailrocket công bố trên Kaggle:
https://www.kaggle.com/datasets/retailrocket/ecommerce-dataset

**Bài toán:** dựa vào các thao tác khách đã làm trong một phiên truy cập (xem, thêm giỏ, từ 4 thao tác trở lên),
dự đoán phiên đó có kết thúc bằng một giao dịch mua hàng hay không. Nhãn `nhan`: `1` có mua, `0` không mua.

## Các bước

| Bước                    | Làm gì                                                                                                                                            | Ở đâu                                  | Ra                        |
| ----------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------- | -------------------------------------- | ------------------------- |
| 1. Thu thập             | Tải từ Kaggle bằng `kagglehub`                                                                                                                    | `notebooks/RR.kham_pha_va_xu_ly.ipynb` | `data/01.raw/`            |
| 2. Gom phiên, đặc trưng | Cắt phiên (cách nhau quá 30 phút là phiên mới), bỏ hành động từ lúc mua trở đi, tạo đặc trưng, giữ phiên có ≥ 4 thao tác, chia tập theo thời gian | `notebooks/RR.kham_pha_va_xu_ly.ipynb` | `data/02.clean/phien.csv` |
| 3. Huấn luyện, đánh giá | 3 tầng mô hình, chọn ngưỡng, chấm test, phân tích lỗi (xem mục Huấn luyện bên dưới)                                                               | `notebooks/02_RR_phan_loai.ipynb`         | `models/phan_loai.joblib` |

## Dữ liệu

`data/01.raw/` không đưa lên git (`events.csv` khoảng 90MB). Chạy lại bước 1 của notebook là tải lại được.
Chỉ dùng `events.csv`; hai tệp `item_properties` phần lớn đã bị mã hóa nên chưa khai thác, hợp hơn cho bài toán hệ gợi ý.

| Tệp                  | Nội dung                                                                            |
| -------------------- | ----------------------------------------------------------------------------------- |
| `01.raw/events.csv`  | 2.756.101 hành động (xem, thêm giỏ, mua) của 1.407.580 khách, từ 3/5 đến 18/9/2015  |
| `02.clean/phien.csv` | 93.507 phiên, mỗi phiên một dòng: đặc trưng, nhãn và cột `tap` (train / val / test) |

Phễu xử lý: 2.756.101 hành động → 1.761.675 phiên → bỏ 938 phiên mua ngay ở thao tác đầu → giữ phiên có ≥ 4 thao tác → 93.507 phiên.

Các cột trong `phien.csv`:

| Nhóm                           | Cột                                                                                         |
| ------------------------------ | ------------------------------------------------------------------------------------------- |
| Hành vi trong phiên            | `so_hanh_dong`, `so_xem`, `so_lan_them_gio`, `so_san_pham`, `so_sp_them_gio`, `xem_lap_lai` |
| Thời gian                      | `thoi_luong_giay`, `tg_tb_giua_2_hd`, `gio` (giờ UTC), `thu` (0 là thứ Hai)                 |
| Lịch sử khách                  | `phien_thu`, `so_lan_mua_truoc` (chỉ đếm các phiên trước phiên đang xét)                    |
| Cột phụ, không đưa vào mô hình | `phien`, `visitorid`, `bat_dau`, `ket_thuc`, `tap`                                          |
| Nhãn                           | `nhan`                                                                                      |

`so_hanh_dong` luôn bằng `so_xem + so_lan_them_gio`; với mô hình tuyến tính bỏ `so_hanh_dong` để hệ số dễ giải thích.

## Chia tập

Chia theo thời gian bắt đầu phiên, học từ quá khứ để đoán tương lai:

| Tập   | Thời gian   | Số phiên | Phiên có mua | Tỉ lệ mua |
| ----- | ----------- | -------- | ------------ | --------- |
| train | trước 19/7  | 55.987   | 3.024        | 5,40%     |
| val   | 19/7 – 14/8 | 18.645   | 978          | 5,25%     |
| test  | từ 15/8     | 18.875   | 1.069        | 5,66%     |

5,27% phiên trong test là của khách đã có phiên trong train. `visitorid` không đưa vào mô hình nên không gây rò rỉ.

## Huấn luyện (`notebooks/02_RR_phan_loai.ipynb`)

Một notebook duy nhất

### Chấm điểm thế nào

- Lệch lớp khoảng 95/5: đoán toàn "không mua" đã đúng ~94,6% nên **không dùng accuracy**.
- Thước đo chính: **PR-AUC** (`average_precision_score`). Đoán bừa chỉ được bằng tỉ lệ mua (~0,05). Kèm ROC-AUC.
- Khi đã chọn ngưỡng: F1, precision, recall của lớp mua và ma trận nhầm lẫn.
- Giữ nguyên tỉ lệ lệch, **không lấy mẫu lại** (không SMOTE, không cắt bớt). Xử lý lệch bằng `class_weight` và chọn ngưỡng τ.
- Chọn tham số **trên val**. **Test chỉ chấm 1 lần ở mục 8**, các mục trước không được đụng tới test.

### Các mục trong notebook

| Mục                           | Nội dung                                                                                                                              |
| ----------------------------- | ------------------------------------------------------------------------------------------------------------------------------------- |
| 1. Chuẩn bị                   | Clone repo, đọc `phien.csv`, tách train/val/test theo cột `tap`, kiểm tra 3 tập nối tiếp nhau theo thời gian                          |
| 2. Mốc                        | Đoán toàn "không mua": accuracy cao nhưng PR-AUC chỉ ~0,05                                                                            |
| 3. Sàn: logistic              | Pipeline: bỏ `so_hanh_dong`, log1p các cột đếm và thời gian, chuẩn hóa, one-hot `gio` và `thu`; `class_weight="balanced"`; thử C      |
| 4. Chính: Random Forest       | Xem gợi ý tham số bên dưới                                                                                                            |
| 5. Trần: Gradient Boosting    | `HistGradientBoostingClassifier`, xem gợi ý tham số bên dưới                                                                          |
| 6. So sánh trên val           | Bảng PR-AUC, ROC-AUC của mốc và 3 tầng; vẽ đường PR của 3 tầng chung 1 hình                                                           |
| 7. Chọn ngưỡng τ              | Trên val, với mô hình có PR-AUC val cao nhất: chọn τ cho F1 lớp mua lớn nhất                                                          |
| 8. Chấm test (1 lần)          | Mô hình tốt nhất + τ: PR-AUC, ROC-AUC, F1, precision, recall lớp mua, ma trận nhầm lẫn                                                |
| 9. Đọc mô hình, phân tích lỗi | Hệ số logistic (odds ratio = e^hệ số), độ quan trọng đặc trưng của Random Forest; so sánh phiên mua bị bỏ sót với phiên mua đoán đúng |
| 10. Lưu mô hình               | `models/phan_loai.joblib` (xem định dạng bên dưới)                                                                                    |

Mỗi ô code có 1 ô nhận xét ngắn bên dưới (số chính và kết luận, mỗi ý 1 dòng, khớp đúng số chạy ra).

### Biến dùng chung (tạo sẵn ở mục 1–3, các mục sau dùng lại)

| Biến                              | Là gì                                                                 |
| --------------------------------- | --------------------------------------------------------------------- |
| `train`, `val`, `test`            | 3 bảng con của `phien.csv`                                            |
| `COT_DAC_TRUNG`                   | 12 cột đặc trưng (mô hình cây dùng nguyên 12 cột)                     |
| `danh_gia(ten, y_that, xac_suat)` | In và trả về PR-AUC, ROC-AUC                                          |
| `ket_qua`                         | dict: tên mô hình -> kết quả trên val, mỗi tầng ghi thêm 1 dòng       |
| `xs_val`                          | dict: tên mô hình -> xác suất mua dự đoán trên val, dùng cho mục 6, 7 |

Mỗi tầng làm theo cùng 1 khuôn: thử vài bộ tham số, chọn bộ có PR-AUC val cao nhất,
rồi ghi `ket_qua[ten] = danh_gia(...)` và `xs_val[ten] = ...predict_proba(val)[:, 1]`.

### Gợi ý tham số (lưới nhỏ, mỗi tầng 3–6 lần thử)

- **Random Forest** (`RandomForestClassifier`): `n_estimators=200`, `class_weight="balanced"`, `n_jobs=-1`, `random_state=42`;
  thử `max_depth` trong `[10, 20]` và `min_samples_leaf` trong `[5, 20]`.
  Không để cây sâu vô hạn: file mô hình sẽ rất nặng (GitHub giới hạn 100MB/tệp).
- **Gradient Boosting** (`HistGradientBoostingClassifier`): `max_iter=300`, `early_stopping=True`, `class_weight="balanced"`, `random_state=42`;
  thử `learning_rate` trong `[0.05, 0.1]` và `max_leaf_nodes` trong `[15, 31, 63]`.
- Mô hình cây dùng nguyên 12 cột, không cần log, không cần chuẩn hóa.

### Định dạng `models/phan_loai.joblib` (cho web)

dict gồm: `mo_hinh` (pipeline/mô hình tốt nhất), `ten_mo_hinh`, `cot_dac_trung`, `nguong` (τ), `ket_qua_test`.
Web dùng: xác suất = `mo_hinh.predict_proba(bang[cot_dac_trung])[:, 1]`, kết luận "có mua" nếu xác suất ≥ `nguong`.
Lưu bằng `joblib.dump(..., compress=3)`, kiểm tra kích thước < 100MB.
