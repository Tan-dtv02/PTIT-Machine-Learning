# DMX – Phân loại cảm xúc đánh giá sản phẩm Điện Máy Xanh

Bộ dữ liệu đánh giá (review) của khách trên dienmayxanh.com, gán 3 nhãn cảm xúc:
`1` tích cực, `0` trung tính, `-1` tiêu cực.

**Mục tiêu:** 30.000 câu theo tỉ lệ tích cực : tiêu cực : trung tính = 5 : 3 : 2
(15.000 / 9.000 / 6.000); 25.000 câu để huấn luyện, 5.000 câu cho validation và test.

## Các bước

| Bước | Làm gì | Chạy | Ra |
|---|---|---|---|
| 1. Thu thập | Cào review bằng tool (18/10/2026) | — | `data/01.raw_reviews.csv` |
| 2. Làm sạch | Chuẩn Unicode NFC, che SĐT/email/link, bỏ câu rỗng, vô nghĩa, trùng | `python clean_reviews.py` | `data/02.clean_reviews.csv` |
| 3. Gán nhãn | Ghép nhãn đã có; câu chưa có nhãn gửi Claude gán theo `prompt_gan_nhan.md` | `python ghep_nhan.py` | `data/03.labeled.csv`, `data/can_gan.csv` |
| 4. Lấy mẫu, chia tập | Rút 15.000 / 9.000 / 6.000, chia train / validation / test | (chưa làm) | |

Cần Python 3 và thư viện `pandas`.

## Dữ liệu

| Tệp | Nội dung |
|---|---|
| `data/01.raw_reviews.csv` | 71.934 review thô của 2.145 sản phẩm, 29 ngành hàng; 10.191 review chỉ chấm sao, không có chữ |
| `data/02.clean_reviews.csv` | 44.355 câu sau làm sạch: `review_id, product_id, nganh, so_sao, noi_dung` |
| `data/nhan.csv` | Nhãn gán từ trước, khớp theo nội dung câu |
| `data/claude_dot/dot_XXX.csv` | Nhãn Claude gán thêm theo đợt: `review_id, nhan, phan_van` |
| `data/03.labeled.csv` | Dữ liệu sạch kèm `nhan`, `nguon_nhan` (`claude` / `nguoi` / `chua_gan`), `phan_van` |
| `data/can_gan.csv` | Câu chưa có nhãn, đã xáo ngẫu nhiên, lấy lần lượt 1.000 câu mỗi đợt gửi Claude |

`so_sao` chỉ để tham khảo, không dùng làm nhãn: nhãn gán theo nội dung chữ.
`phan_van = 1` là câu Claude không chắc, đã gán `0` theo luật trong `prompt_gan_nhan.md`.

## Số liệu hiện tại

```
Làm sạch: 71.934 → rỗng -10.191 → vô nghĩa -297 → trùng -17.091 → còn 44.355
```

| Nguồn nhãn | Tiêu cực | Trung tính | Tích cực | Chưa gán | Tổng |
|---|---|---|---|---|---|
| Claude | 6.206 | 4.020 | 23.711 | | 33.937 |
| Người | 241 | 30 | 131 | | 402 |
| Chưa gán (review 1–2 sao) | | | | 10.016 | 10.016 |
| **Tổng** | **6.447** | **4.050** | **23.842** | **10.016** | **44.355** |

So với mục tiêu: tích cực đủ; tiêu cực thiếu 2.553; trung tính thiếu 1.950.

## Việc còn lại

1. Tiêu cực: Claude gán khoảng 3 đợt đầu của `data/can_gan.csv` (toàn review 1–2 sao, gần như đều là chê).
2. Trung tính: cào thêm review 3–4 sao (hay ra trung tính nhất), làm sạch, rồi Claude gán.
3. Viết bước 4: lấy mẫu 30.000 câu và chia tập.
