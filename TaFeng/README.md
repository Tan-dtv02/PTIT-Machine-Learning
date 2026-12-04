# TaFeng – Dự đoán chi tiêu tháng sau và phân cụm khách hàng

Bộ dữ liệu giao dịch của siêu thị Ta Feng (Đài Loan), từ 01/11/2000 đến 28/02/2001, lấy trên Kaggle:
https://www.kaggle.com/datasets/chiranjivdas09/ta-feng-grocery-dataset

**Bài toán:** dựa vào hành vi mua của khách từ tháng 11 đến tháng 1, dự đoán số tiền khách đó chi trong tháng 2.
Khách không quay lại thì chi tiêu tháng 2 bằng 0. Cùng bảng khách này dùng thêm cho phân cụm khách hàng.

## Các bước

| Bước                   | Làm gì                                                                             | Ở đâu                                      | Ra                        |
| ---------------------- | ---------------------------------------------------------------------------------- | ------------------------------------------ | ------------------------- |
| 1. Thu thập            | Tải từ Kaggle bằng `kagglehub`, đọc thẳng từ bộ nhớ đệm, không lưu vào repo        | `notebooks/TaFeng_kham_pha_va_xu_ly.ipynb` |                           |
| 2. Làm sạch, đặc trưng | Làm sạch, chọn mốc thời gian và ngưỡng, gom mỗi khách một dòng, tạo nhãn, chia tập | `notebooks/TaFeng_kham_pha_va_xu_ly.ipynb` | `data/02.clean/khach.csv` |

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

## Việc còn lại

1. Hồi quy chi tiêu tháng 2: mốc so sánh đơn giản, hồi quy tuyến tính, Ridge, LASSO, rồi RF, GBM. Chi tiêu lệch mạnh nên dự đoán trên log(1 + tiền). Đánh giá bằng MAE, RMSE, R².
2. Mô hình hai bước (hurdle): đoán có quay lại không, rồi đoán chi bao nhiêu nếu quay lại.
3. Phân cụm khách hàng trên cùng bảng khách.
