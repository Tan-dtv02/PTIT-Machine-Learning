# RetailRocket – Dự đoán phiên truy cập có mua hàng hay không

Bộ dữ liệu nhật ký hành vi của khách trên một website bán hàng thật, do Retailrocket công bố trên Kaggle:
https://www.kaggle.com/datasets/retailrocket/ecommerce-dataset

**Bài toán:** dựa vào các thao tác khách đã làm trong một phiên truy cập (xem, thêm giỏ, từ 4 thao tác trở lên),
dự đoán phiên đó có kết thúc bằng một giao dịch mua hàng hay không. Nhãn `nhan`: `1` có mua, `0` không mua.

## Các bước

| Bước                  | Làm gì                                                                                                        | Ở đâu                                  | Ra                        |
| --------------------- | ------------------------------------------------------------------------------------------------------------- | -------------------------------------- | ------------------------- |
| 1. Thu thập           | Tải từ Kaggle bằng `kagglehub`                                                                                 | `notebooks/kham_pha_va_xu_ly.ipynb`    | `data/01.raw/`            |
| 2. Gom phiên, đặc trưng | Cắt phiên (cách nhau quá 30 phút là phiên mới), bỏ hành động từ lúc mua trở đi, tạo đặc trưng, giữ phiên có ≥ 4 thao tác, chia tập theo thời gian | `notebooks/kham_pha_va_xu_ly.ipynb` | `data/02.clean/phien.csv` |

## Dữ liệu

`data/01.raw/` không đưa lên git (`events.csv` khoảng 90MB). Chạy lại bước 1 của notebook là tải lại được.
Chỉ dùng `events.csv`; hai tệp `item_properties` phần lớn đã bị mã hóa nên chưa khai thác, hợp hơn cho bài toán hệ gợi ý.

| Tệp                       | Nội dung                                                                                         |
| ------------------------- | ------------------------------------------------------------------------------------------------ |
| `01.raw/events.csv`       | 2.756.101 hành động (xem, thêm giỏ, mua) của 1.407.580 khách, từ 3/5 đến 18/9/2015               |
| `02.clean/phien.csv`      | 93.507 phiên, mỗi phiên một dòng: đặc trưng, nhãn và cột `tap` (train / val / test)              |

Phễu xử lý: 2.756.101 hành động → 1.761.675 phiên → bỏ 938 phiên mua ngay ở thao tác đầu → giữ phiên có ≥ 4 thao tác → 93.507 phiên.

Các cột trong `phien.csv`:

| Nhóm                 | Cột                                                                                              |
| -------------------- | ------------------------------------------------------------------------------------------------ |
| Hành vi trong phiên  | `so_hanh_dong`, `so_xem`, `so_lan_them_gio`, `so_san_pham`, `so_sp_them_gio`, `xem_lap_lai`       |
| Thời gian            | `thoi_luong_giay`, `tg_tb_giua_2_hd`, `gio` (giờ UTC), `thu` (0 là thứ Hai)                       |
| Lịch sử khách        | `phien_thu`, `so_lan_mua_truoc` (chỉ đếm các phiên trước phiên đang xét)                          |
| Cột phụ, không đưa vào mô hình | `phien`, `visitorid`, `bat_dau`, `ket_thuc`, `tap`                                        |
| Nhãn                 | `nhan`                                                                                           |

`so_hanh_dong` luôn bằng `so_xem + so_lan_them_gio`; với mô hình tuyến tính bỏ `so_hanh_dong` để hệ số dễ giải thích.

## Chia tập

Chia theo thời gian bắt đầu phiên, học từ quá khứ để đoán tương lai:

| Tập   | Thời gian       | Số phiên | Phiên có mua | Tỉ lệ mua |
| ----- | --------------- | -------- | ------------ | --------- |
| train | trước 19/7      | 55.987   | 3.024        | 5,40%     |
| val   | 19/7 – 14/8     | 18.645   | 978          | 5,25%     |
| test  | từ 15/8         | 18.875   | 1.069        | 5,66%     |

5,27% phiên trong test là của khách đã có phiên trong train. `visitorid` không đưa vào mô hình nên không gây rò rỉ.

## Việc còn lại

1. Kiểm tra chất lượng: dòng trùng, phiên bất thường (có thể là bot).
2. Huấn luyện và đánh giá (lệch lớp khoảng 95/5: dùng trọng số lớp, chọn ngưỡng theo chi phí, đánh giá bằng PR-AUC và F1 lớp mua).
