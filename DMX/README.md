# DMX – Phân loại cảm xúc đánh giá sản phẩm Điện Máy Xanh

Bộ dữ liệu đánh giá (review) của khách trên dienmayxanh.com, gán 3 nhãn cảm xúc:
`1` tích cực, `0` trung tính, `-1` tiêu cực.

**Mục tiêu:** dùng toàn bộ 44.355 câu đã gán nhãn, không lấy mẫu bớt, để giữ đúng phân bố thật của khách hàng
(tích cực 53,8% – tiêu cực 36,8% – trung tính 9,4%). Lệch lớp được xử lý lúc huấn luyện, không cắt bỏ dữ liệu.
Chia train / validation / test = 70 / 15 / 15. Val và test chỉ lấy từ lớp tự nhiên (`bo_sung = 0`); lớp bổ sung (`bo_sung = 1`) chỉ nằm trong train.

## Các bước

| Bước        | Làm gì                                                                                                                  | Chạy                        | Ra                 |
| ----------- | ----------------------------------------------------------------------------------------------------------------------- | --------------------------- | ------------------ |
| 1. Thu thập | Review lấy từ dienmayxanh.com bằng công cụ (18/10/2026)                                                                 | —                           | `data/01.raw/`     |
| 2. Làm sạch | Chuẩn Unicode NFC, che SĐT/email/link, bỏ câu rỗng, vô nghĩa, trùng                                                     | `python src/02.lam_sach.py` | `data/02.clean/`   |
| 3. Gán nhãn | AI (Claude) gán theo luật `prompt_gan_nhan.md`; 402 câu có người gán thì lấy nhãn người. Kiểm tra độ tin cậy bằng kappa | `python src/03.kappa.py`    | `data/03.labeled/` |
| 4. Chia tập | Chia train / val / test, giữ tỉ lệ ba nhãn ở mỗi tập; dòng `bo_sung = 1` chỉ vào train                                  | `python src/04.chia_tap.py` | `data/04.splits/`  |

Cài đặt môi trường: xem README ở thư mục gốc. Chạy các lệnh trong thư mục `DMX`; code ở `src/`, notebook ở `notebooks/`.

## Dữ liệu

`data/01.raw/` là dữ liệu thô, giữ nguyên như lúc thu thập. `02.clean` và `04.splits` do code sinh ra, xóa đi thì chạy lại là có.
`01.raw/reviews.csv` còn SĐT/email của khách nên `.gitignore` bỏ qua, không đưa lên git; chỉ có trên máy đã thu thập, nên bước 2 chỉ chạy lại được ở đó. Từ `02.clean` trở đi đều có trong repo.
`03.labeled/reviews.csv` là kết quả gán nhãn của AI và người nên không tạo lại bằng code, đừng xóa.

| Tệp                      | Nội dung                                                                                                               |
| ------------------------ | ---------------------------------------------------------------------------------------------------------------------- |
| `01.raw/reviews.csv`     | 71.934 review thô của 2.145 sản phẩm, 29 ngành hàng; 10.191 review chỉ chấm sao, không có chữ                          |
| `01.raw/products.csv`    | Thông tin 4.811 sản phẩm (tên, ngành hàng, thương hiệu, giá, điểm trung bình, số đã bán, url)                          |
| `02.clean/reviews.csv`   | 44.355 câu sau làm sạch, giữ đủ các cột của dữ liệu thô                                                                |
| `03.labeled/reviews.csv` | 44.355 câu kèm nhãn (xem bên dưới). Đây là dữ liệu chuẩn cuối cùng                                                     |
| `03.labeled/kappa/`      | Mẫu 402 câu để đo kappa: `mau_300.xlsx`, `mau_vong2.xlsx` (người gán) và `mau_300_ai.csv`, `mau_vong2_ai.csv` (AI gán) |
| `04.splits/`             | `train.csv` (31.049), `val.csv` (6.654), `test.csv` (6.652); chỉ có `review_id, noi_dung, nhan`                        |

Các cột nhãn trong `03.labeled/reviews.csv`:

| Cột          | Ý nghĩa                                                                      |
| ------------ | ---------------------------------------------------------------------------- |
| `nhan_sao`   | Nhãn suy ra từ số sao: 1–2 sao = `-1`, 3 sao = `0`, 4–5 sao = `1`            |
| `nhan`       | Nhãn dùng để huấn luyện: nhãn người nếu câu có người gán, còn lại là nhãn AI |
| `nguon_nhan` | `nguoi` (402 câu) hoặc `claude`: ai đã gán `nhan`                            |
| `phan_van`   | `1` là câu AI không chắc, đã gán `0` theo luật trong `prompt_gan_nhan.md`    |

Nhãn sao chỉ khớp `nhan` 77,8%. Điển hình là review 3 sao (6.056 câu): 74,6% là chê, 16,4% trung tính, 9,0% khen.
Vì vậy không dùng nhãn sao làm nhãn thật mà để AI đọc chữ gán lại.

Mô hình chỉ học từ `noi_dung`. `so_sao` và `ghi_chu_ho_tro` (phản hồi của Điện Máy Xanh) lộ thái độ khách nên không dùng làm đặc trưng;
vì vậy `04.splits/` không có hai cột này.

**Khi dùng trên web:** đọc `03.labeled/reviews.csv` và `01.raw/products.csv` (nối qua `product_id`, chỉ hiện sản phẩm có đánh giá), không đọc `01.raw/reviews.csv` vì chưa che SĐT/email.
Tỉ lệ khen / chê chỉ tính review có `bo_sung = 0`.
2.015 câu `bo_sung = 1` là review 1–3 sao lấy thêm của 83 sản phẩm có hơn 200 đánh giá (113 sản phẩm trước khi làm sạch), 84% là chê, tính vào sẽ làm lệch tỉ lệ. Vì thế chúng chỉ nằm trong train, val và test đều là phân bố thật.
Xếp hạng sản phẩm chỉ lấy sản phẩm có từ 20 đánh giá trở lên (538 sản phẩm).

## Phân bố nhãn

| Nguồn `nhan` | Tiêu cực   | Trung tính | Tích cực   | Tổng       |
| ------------ | ---------- | ---------- | ---------- | ---------- |
| AI (Claude)  | 16.069     | 4.147      | 23.737     | 43.953     |
| Người        | 241        | 30         | 131        | 402        |
| **Tổng**     | **16.310** | **4.177**  | **23.868** | **44.355** |

Làm sạch: 71.934 → rỗng -10.191 → vô nghĩa -297 → trùng -17.091 → còn 44.355.
Val và test có tỉ lệ ba nhãn 34,5% – 9,4% – 56,1% (đúng phân bố thật); train 37,7% – 9,4% – 52,8% vì có thêm lớp bổ sung. Lớp trung tính có 2.922 / 628 / 627 câu ở train / val / test.

## Độ tin cậy nhãn

Luật gán nhãn được thử bằng cách cho người và AI gán độc lập cùng một mẫu câu rồi so. Chạy `python src/03.kappa.py` để tính lại.

| Lần đo                                        | Mẫu     | Khớp  | Cohen's kappa |
| --------------------------------------------- | ------- | ----- | ------------- |
| Vòng 1 (luật bản đầu, nhãn người gán lần đầu) | 299 câu | 88,3% | 0,790         |
| Vòng 2 (luật đã sửa, mẫu mới)                 | 102 câu | 92,2% | 0,853         |

Vòng 1 có 299 câu. Sau vòng 1 người sửa lại một số nhãn theo luật mới (cột `sua_v2` trong `mau_300.xlsx`), nhãn sau sửa là nhãn nằm trong `03.labeled`.
Kappa chỉ đo được trên mẫu 401 câu có người gán. Các câu còn lại AI gán theo cùng luật nên chưa có kappa riêng.

## Việc còn lại

1. Huấn luyện và đánh giá mô hình trên `04.splits/` (trong `notebooks/`), báo cáo macro-F1 và F1 từng lớp; lớp trung tính ít nhất nên khó nhất.
2. Làm trang DMX trên web từ `03.labeled/` và `01.raw/products.csv`.
