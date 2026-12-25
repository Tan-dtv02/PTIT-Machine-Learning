# RetailRocket – Dự đoán phiên truy cập có mua hàng hay không

Bài toán dự đoán hành vi mua hàng dựa trên nhật ký tương tác của người dùng trên một website thương mại điện tử thật (bộ dữ liệu Retailrocket trên Kaggle):
https://www.kaggle.com/datasets/retailrocket/ecommerce-dataset

**Mục tiêu:** từ chuỗi thao tác trước lúc mua trong một phiên truy cập (xem sản phẩm, thêm vào giỏ, từ 4 thao tác trở lên), phân loại xem phiên đó có kết thúc bằng giao dịch mua hàng hay không (`nhan = 1`: có mua, `nhan = 0`: không mua). Đây là bài toán **phân loại nhị phân mất cân bằng lớp nặng** (~94,6% không mua, ~5,4% có mua).

## 1. Tóm tắt kết quả

- **Mô hình được chọn:** `HistGradientBoostingClassifier` (`learning_rate = 0,05`, `max_leaf_nodes = 31`, dừng sớm ở vòng 103, `class_weight = "balanced"`).
- **Ngưỡng phân loại tối ưu (chọn trên `val`):** `τ = 0,8385`.
- **Hiệu năng trên tập `test` (18.875 phiên, chấm 1 lần duy nhất):**
  - **PR-AUC:** `0,523` (gấp ~10 lần mốc `0,052` trên `val`, ~9,2 lần tỉ lệ mua thực tế của `test` là `0,057`).
  - **ROC-AUC:** `0,936`.
  - **Lớp mua (`nhan = 1`):** `F1 = 0,471` | `Precision = 0,380` | `Recall = 0,618` (phát hiện **661 / 1.069** phiên mua).

## 2. Quy trình thực hiện

| Giai đoạn                | Nội dung chính                                                                                                                  | Tệp thực hiện                          | Đầu ra                    |
| :----------------------- | :------------------------------------------------------------------------------------------------------------------------------ | :------------------------------------- | :------------------------ |
| 1. Thu thập              | Tải bộ dữ liệu từ Kaggle qua `kagglehub` (không đẩy tệp gốc lên git)                                                            | `notebooks/RR.kham_pha_va_xu_ly.ipynb` | `data/01.raw/events.csv`  |
| 2. Tạo phiên & đặc trưng | Cắt phiên 30 phút, loại bỏ thao tác từ lúc mua trở đi, trích xuất 12 đặc trưng, lọc phiên ≥ 4 thao tác, chia tập theo thời gian | `notebooks/RR.kham_pha_va_xu_ly.ipynb` | `data/02.clean/phien.csv` |
| 3. Huấn luyện & đánh giá | So sánh mốc và 3 tầng mô hình, tinh chỉnh ngưỡng `τ`, chấm `test`, giải thích mô hình và phân tích lỗi                          | `notebooks/02_RR_phan_loai.ipynb`      | `models/phan_loai.joblib` |

## 3. Dữ liệu và tiền xử lý

Nhóm chỉ khai thác `events.csv` (~90 MB, tải lại bằng bước 1 của notebook); hai tệp `item_properties` phần lớn đã bị mã hóa nên chưa đưa vào mô hình.

- **Dữ liệu gốc (`events.csv`):** 2.756.101 sự kiện (**2.664.312** `view`, **69.332** `addtocart`, **22.457** `transaction`) của **1.407.580** khách (định danh theo cookie) trên **235.061** sản phẩm, giai đoạn **03/05 – 18/09/2015**.
- **Dữ liệu sạch (`data/02.clean/phien.csv`):** **93.507** phiên (mỗi dòng là một phiên), gồm 12 đặc trưng, nhãn `nhan` và cột `tap`.

### Các quy định thiết kế dữ liệu

- **Đặt bài toán theo phiên (không theo khách):** khi thử lấy hành vi trước 19/08/2015 để đoán khách có mua sau mốc hay không, chỉ **170 / 96.998** khách (≥ 4 hành động) quay lại mua (**0,18%**). Mẫu dương quá thưa nên chuyển sang dự đoán ngay trong từng phiên truy cập.
- **Quy tắc cắt phiên chống rò rỉ:** hai hành động liên tiếp của cùng một `visitorid` cách nhau quá **30 phút** thì tách thành phiên mới (**1.761.675** phiên, **14.297** phiên có mua). Với phiên có mua, chỉ giữ các hành động xảy ra **trước** lần mua đầu tiên; **938** phiên mua ngay ở thao tác đầu tiên bị loại vì không có dữ liệu đầu vào trước thời điểm mua.
- **Khảo sát nhanh tín hiệu & độ tập trung:** thao tác thêm giỏ khác biệt rõ nhất (trung bình **1,79** lần ở phiên mua so với **0,31** ở phiên không mua), thời lượng trung bình cũng dài hơn (**1.474 giây** so với **918 giây**). Trong khi đó, trung vị `so_lan_mua_truoc` bằng **0** ở cả hai nhóm. **5.071** phiên mua phân tán trên **3.793** khách (khách mua nhiều nhất chỉ chiếm **2,01%**, top 10 chiếm **9,58%**, top 100 chiếm **24,85%**) nên không bị chi phối bởi vài cá nhân.

### Chọn ngưỡng số thao tác tối thiểu

| Ngưỡng tối thiểu |  Số phiên  | Phiên có mua | Tỉ lệ mua |
| :--------------: | :--------: | :----------: | :-------: |
|       ≥ 1        | 1.760.737  |    13.359    |   0,76%   |
|       ≥ 2        |  380.681   |    11.663    |   3,06%   |
|       ≥ 3        |  166.957   |    7.260     |   4,35%   |
|  **≥ 4 (chọn)**  | **93.507** |  **5.071**   | **5,42%** |
|       ≥ 5        |   60.290   |    3.831     |   6,35%   |
|       ≥ 6        |   41.532   |    2.968     |   7,15%   |
|       ≥ 7        |   30.136   |    2.393     |   7,94%   |
|       ≥ 8        |   22.897   |    2.006     |   8,76%   |

Chọn **≥ 4** để loại bớt phiên quá ngắn, ít thông tin (ngưỡng 1–2) nhưng vẫn bảo toàn số mẫu dương (từ ngưỡng 5 trở lên bị mất thêm **1.240** phiên mua, tương đương ~1/4 lớp hiếm).

**Phễu xử lý:** `2.756.101 sự kiện` → `1.761.675 phiên` → `bỏ 938 phiên mua ngay thao tác đầu` → `giữ phiên ≥ 4 thao tác` → **`93.507 phiên`** (`5.071` có mua, `5,42%`).

### Danh sách cột trong `phien.csv`

| Nhóm                | Các cột                                                                                     | Ghi chú                                                                                    |
| :------------------ | :------------------------------------------------------------------------------------------ | :----------------------------------------------------------------------------------------- |
| Hành vi trong phiên | `so_hanh_dong`, `so_xem`, `so_lan_them_gio`, `so_san_pham`, `so_sp_them_gio`, `xem_lap_lai` | `so_hanh_dong = so_xem + so_lan_them_gio` (bỏ ở mô hình tuyến tính để tránh đa cộng tuyến) |
| Thời gian           | `thoi_luong_giay`, `tg_tb_giua_2_hd`, `gio` (UTC), `thu` (0 = Thứ Hai)                      | Mô hình tuyến tính mã hóa one-hot cho `gio` và `thu`                                       |
| Lịch sử khách       | `phien_thu`, `so_lan_mua_truoc`                                                             | Chỉ đếm các phiên xảy ra trước phiên hiện tại                                              |
| Thông tin phụ       | `phien`, `visitorid`, `bat_dau`, `ket_thuc`, `tap`                                          | Không đưa vào mô hình                                                                      |
| Nhãn                | `nhan`                                                                                      | `1`: có mua, `0`: không mua                                                                |

## 4. Chia tập theo thời gian

Dữ liệu được chia nối tiếp theo thời điểm bắt đầu phiên (`bat_dau`, tỉ lệ xấp xỉ **60/20/20**) để mô phỏng đúng bài toán thực tế: học từ quá khứ, dự đoán tương lai.

| Tập     | Giai đoạn          | Số phiên | Phiên có mua | Tỉ lệ mua |
| :------ | :----------------- | :------: | :----------: | :-------: |
| `train` | 03/05 – 18/07/2015 |  55.987  |    3.024     |   5,40%   |
| `val`   | 19/07 – 14/08/2015 |  18.645  |     978      |   5,25%   |
| `test`  | 15/08 – 18/09/2015 |  18.875  |    1.069     |   5,66%   |

Có **5,27%** phiên trong `test` thuộc khách đã từng xuất hiện ở `train`. Việc này không gây rò rỉ dữ liệu vì `visitorid` bị loại khỏi đặc trưng và hai cột lịch sử chỉ đếm các phiên trước đó.

## 5. Huấn luyện và đánh giá mô hình (`notebooks/02_RR_phan_loai.ipynb`)

### 5.1 Đánh giá và xử lý mất cân bằng lớp

- **Không dùng accuracy:** với lớp không mua chiếm ~94,6%, đoán toàn `0` đã đạt accuracy **94,75%** trên `val` (**94,34%** trên `test`) nhưng không bắt được phiên mua nào.
- **Độ đo:** ưu tiên **PR-AUC** (`average_precision_score`) làm thước đo chính để chọn mô hình, báo kèm **ROC-AUC**; sau khi chốt ngưỡng `τ`, đánh giá thêm **F1, Precision, Recall** của lớp mua và ma trận nhầm lẫn.
- **Giữ nguyên phân bố lệch:** không lấy mẫu lại (không SMOTE, không undersampling). Thay vào đó dùng `class_weight = "balanced"` (trên `train`, trọng số lớp `1` là `9,257` so với lớp `0` là `0,529`, gấp ~17,5 lần) kết hợp **tối ưu ngưỡng `τ`** trên `val`.
- **Chống rò rỉ khi huấn luyện:** toàn bộ biến đổi dữ liệu cho Logistic nằm trong `Pipeline` chỉ học trên `train`; siêu tham số và `τ` chỉ chọn trên `val`; tập `test` chỉ được chấm **đúng 1 lần**. Mọi bước ngẫu nhiên cố định `random_state = 42`.

### 5.2 Ba tầng mô hình và tinh chỉnh trên `val`

- **Tầng sàn – Logistic Regression:** bỏ `so_hanh_dong`, áp dụng `log1p` + `StandardScaler` cho 9 cột số, `OneHotEncoder` cho `gio` và `thu` (40 đặc trưng đầu vào). Thử `C ∈ {0,01; 0,1; 1}` → chọn `C = 1` (`0,01` đạt `0,352`; `0,1` và `1` đều đạt `0,357` PR-AUC, `0,930` ROC-AUC).
- **Tầng chính – Random Forest:** dùng nguyên 12 cột gốc (`n_estimators = 200`, `class_weight = "balanced"`). Thử lưới `max_depth × min_samples_leaf`:
  - `max_depth = 10, min_samples_leaf = 5`: PR-AUC `0,479` | ROC-AUC `0,935`
  - **`max_depth = 10, min_samples_leaf = 20` (chọn):** PR-AUC **`0,494`** | ROC-AUC **`0,937`**
  - `max_depth = 20, min_samples_leaf = 5`: PR-AUC `0,487` | ROC-AUC `0,936`
  - `max_depth = 20, min_samples_leaf = 20`: PR-AUC `0,492` | ROC-AUC `0,937`
- **Tầng trần – Gradient Boosting (`HistGradientBoostingClassifier`):** dùng nguyên 12 cột gốc (`max_iter = 300`, `early_stopping = True`, `class_weight = "balanced"`). Thử lưới `learning_rate × max_leaf_nodes`:
  - `lr = 0,05, max_leaf_nodes = 15` (140 vòng): PR-AUC `0,498` | ROC-AUC `0,937`
  - **`lr = 0,05, max_leaf_nodes = 31` (103 vòng, chọn):** PR-AUC **`0,499`** | ROC-AUC **`0,936`**
  - `lr = 0,05, max_leaf_nodes = 63` (73 vòng): PR-AUC `0,494` | ROC-AUC `0,936`
  - `lr = 0,1, max_leaf_nodes = 15` (76 vòng): PR-AUC `0,494` | ROC-AUC `0,936`
  - `lr = 0,1, max_leaf_nodes = 31` (52 vòng): PR-AUC `0,495` | ROC-AUC `0,936`
  - `lr = 0,1, max_leaf_nodes = 63` (44 vòng): PR-AUC `0,495` | ROC-AUC `0,936`

**Tổng hợp so sánh trên `val`:**

| Tầng            | Mô hình                                                    |  PR-AUC   |  ROC-AUC  |
| :-------------- | :--------------------------------------------------------- | :-------: | :-------: |
| Mốc             | Gán xác suất bằng tỉ lệ mua của `train`                    |   0,052   |   0,500   |
| Sàn             | Logistic Regression (`C = 1`)                              |   0,357   |   0,930   |
| Chính           | Random Forest (`max_depth = 10`, `min_samples_leaf = 20`)  |   0,494   |   0,937   |
| **Trần (chọn)** | **Gradient Boosting (`lr = 0,05`, `max_leaf_nodes = 31`)** | **0,499** | **0,936** |

Cả hai mô hình cây đều vượt xa Logistic (`+0,137` đến `+0,142` PR-AUC), trong khi ROC-AUC gần như bão hòa ở `0,930–0,937` — minh họa rõ lý do phải dùng PR-AUC cho bài toán lệch lớp.

### 5.3 Chọn ngưỡng `τ` và chấm `test`

Do `class_weight = "balanced"` đẩy xác suất dự đoán lên cao, ngưỡng mặc định `0,5` tạo ra quá nhiều báo nhầm. Chọn `τ` tối ưu F1 lớp mua trên `val` cho mô hình tốt nhất (`Gradient Boosting`):

| Ngưỡng (trên `val`)       | F1 lớp mua | Precision |  Recall   |
| :------------------------ | :--------: | :-------: | :-------: |
| Mặc định (`τ = 0,5`)      |   0,408    |   0,260   |   0,941   |
| **Tối ưu (`τ = 0,8385`)** | **0,451**  | **0,363** | **0,595** |

**Kết quả trên `test` (`Gradient Boosting`, `τ = 0,8385`):**

- `PR-AUC = 0,523` | `ROC-AUC = 0,936` | `F1 = 0,471` | `Precision = 0,380` | `Recall = 0,618`
- Accuracy tại `τ = 0,8385` là **92,13%** (thấp hơn đoán toàn `0` là 94,34%, nhưng bắt được **661** phiên mua thay vì 0).
- Điểm `test` nhỉnh hơn nhẹ so với `val` (`PR-AUC`: `0,523` vs `0,499`; `F1`: `0,471` vs `0,451`) → mô hình tổng quát hóa ổn định theo thời gian, không quá khớp.

| Thực tế \ Dự đoán   | Không mua (`0`) | Có mua (`1`) |  Tổng  |
| :------------------ | :-------------: | :----------: | :----: |
| **Không mua (`0`)** |   16.729 (TN)   |  1.077 (FP)  | 17.806 |
| **Có mua (`1`)**    |    408 (FN)     |   661 (TP)   | 1.069  |

### 5.4 Đọc mô hình và phân tích lỗi

**Những yếu tố mô hình dựa vào nhiều nhất:**

- **Random Forest (`feature_importances_`):** hai đặc trưng thêm giỏ chiếm tới **79,8%** tổng độ quan trọng — `so_lan_them_gio` (**0,4161**) và `so_sp_them_gio` (**0,3815**). Tiếp theo là `so_xem` (0,0536), `so_lan_mua_truoc` (0,0426), `thoi_luong_giay` (0,0220). Khung thời gian (`gio` = 0,0084, `thu` = 0,0051) hầu như không ảnh hưởng.
- **Logistic Regression (`odds ratio = e^hệ số`):** các biến đẩy mạnh khả năng mua là `so_xem` (+1,528; OR = 4,61), `so_sp_them_gio` (+1,447; OR = 4,25), `so_lan_them_gio` (+0,646; OR = 1,91) và `so_lan_mua_truoc` (+0,506; OR = 1,66). Cặp `tg_tb_giua_2_hd` (+1,983) / `thoi_luong_giay` (−1,957) và `so_san_pham` (−0,874) đổi dấu do đa cộng tuyến nên không diễn giải tách rời từng hệ số.

**Phân tích lỗi trên `test` (TP = 661 so với FN = 408 và FP = 1.077):**

| Đặc trưng          | TP (trung vị) | FN (trung vị) | TP (trung bình) | FN (trung bình) |
| :----------------- | :-----------: | :-----------: | :-------------: | :-------------: |
| `so_hanh_dong`     |     7,00      |     5,00      |      9,11       |      7,91       |
| `so_xem`           |     5,00      |     4,00      |      7,33       |      6,04       |
| `so_lan_them_gio`  |     1,00      |     1,00      |      1,77       |      1,88       |
| `so_san_pham`      |     3,00      |     3,00      |      5,24       |      4,46       |
| `so_sp_them_gio`   |     1,00      |     1,00      |      1,68       |      1,60       |
| `xem_lap_lai`      |     2,00      |     1,00      |      2,30       |      1,96       |
| `thoi_luong_giay`  |   1.273,58    |    617,47     |    1.789,83     |    1.029,17     |
| `tg_tb_giua_2_hd`  |    202,14     |    107,20     |     232,49      |     154,65      |
| `phien_thu`        |     3,00      |     1,00      |      44,19      |      2,68       |
| `so_lan_mua_truoc` |     0,00      |     0,00      |      15,42      |      0,25       |

- **Thiếu thao tác thêm giỏ trong phiên:** **12,0%** phiên bị bỏ sót (**49 / 408** phiên FN) có `so_lan_them_gio = 0`, trong khi ở TP tỉ lệ này là **0,0%** (có thể khách đã thêm giỏ từ phiên trước).
- **Khách mới / ít lịch sử:** **65,7%** phiên FN là lần ghé đầu (`phien_thu = 1`) so với **32,1%** ở TP; chỉ **2,9%** phiên FN từng mua trước đó so với **48,4%** ở TP.
- **Phiên ngắn hơn rõ rệt:** trung vị thời lượng của FN chỉ **617,47 giây** (bằng gần một nửa TP là **1.273,58 giây**).
- **Báo nhầm (FP = 1.077):** toàn bộ 100% phiên FP đều có thêm giỏ (trung vị 1 lần, thời lượng trung vị 1.114,96 giây). Trên `test` có tới **2.845** phiên không mua nhưng vẫn có thêm giỏ, nên khi thiếu thông tin giá cả/danh mục sản phẩm, khó tách hoàn toàn khách bỏ giỏ khỏi khách chốt đơn.

## 6. Triển khai mô hình (`models/phan_loai.joblib`)

Tệp `models/phan_loai.joblib` chứa một `dict` gồm 5 khóa:

- `mo_hinh`: đối tượng `HistGradientBoostingClassifier` đã huấn luyện.
- `ten_mo_hinh`: `"Trần: Gradient Boosting"`.
- `cot_dac_trung`: danh sách đúng 12 tên cột đầu vào như trong `phien.csv`.
- `nguong`: `0,8385` (ngưỡng `τ` tối ưu F1 trên `val`).
- `ket_qua_test`: dict 5 chỉ số đánh giá trên `test` (`PR-AUC`, `ROC-AUC`, `F1`, `precision`, `recall`).

Cách nạp và dự đoán cho ứng dụng web:

```python
import joblib

goi = joblib.load("RetailRocket/models/phan_loai.joblib")
diem = goi["mo_hinh"].predict_proba(bang[goi["cot_dac_trung"]])[:, 1]
du_doan = (diem >= goi["nguong"]).astype(int)  # 1: có khả năng mua, 0: ít khả năng mua
```

**Lưu ý khi hiển thị trên web:** do mô hình huấn luyện với `class_weight = "balanced"`, giá trị `predict_proba` bị đẩy cao hơn xác suất mua thực tế; nên so với ngưỡng `0,8385` và hiển thị dưới dạng nhãn/điểm rủi ro thay vì hiểu trực tiếp là `"% chắc chắn mua"`. Cần dùng phiên bản `scikit-learn` tương thích khi nạp lại tệp.

## 7. Cách chạy lại

1. Chạy `notebooks/RR.kham_pha_va_xu_ly.ipynb` để tải `events.csv` qua `kagglehub`, xử lý phiên, tạo đặc trưng và xuất `data/02.clean/phien.csv`.
2. Chạy `notebooks/02_RR_phan_loai.ipynb` để huấn luyện 3 tầng mô hình, tối ưu ngưỡng `τ`, chấm `test`, phân tích lỗi và lưu `models/phan_loai.joblib`.
