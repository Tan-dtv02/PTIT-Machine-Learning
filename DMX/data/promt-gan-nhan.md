# Hướng dẫn gán nhãn cảm xúc

*Phiên bản 2.2 – 20/10/2026. Người gán và AI dùng chung bản này.*

## Nhãn đo cái gì

Thái độ của người viết với **cả trải nghiệm mua và dùng**: sản phẩm, giao hàng, lắp đặt, bảo hành, nhân viên, **giá, khuyến mãi, thanh toán, đơn hàng**. Chỉ dựa vào **chữ**, không nhìn số sao.

| Nhãn | Ý nghĩa |
|---|---|
| `1` | Tích cực |
| `0` | Trung tính |
| `-1` | Tiêu cực |

## 1 – Tích cực

Khen, hài lòng, giới thiệu cho người khác.

- "Máy lạnh oke, bạn lắp đặt nhiệt tình"
- "sản phẩm tốt giới thiệu cho bạn bè"
- "tốt 👍", "Sản phẩm ko tệ"

**Khen lưng chừng, không chê gì, cũng là 1**: "tạm được", "bình thường", "tương đối ổn", "cũng được", "Hiện tại chưa có gì, máy hoạt động bình thường".

**Chưa dùng nhưng đã khen hoặc cho điểm tốt cũng là 1**: "Chưa sài nhưng thích là cho 5 sao".

## -1 – Tiêu cực

Chê, báo lỗi hoặc hỏng, phàn nàn dịch vụ, khuyên người khác tránh.

- "Giao hàng ko đúng lịch hẹn"
- "Mới sử dụng 1 tuần đã bị rộp mặt kính"
- "Mn nên chọn hãng khác"

Cũng là -1:

- **Lưng chừng kèm một ý chê**: "Máy hút tạm ổn, tiếng ồn lớn"; "…nói chung tạm được thôi" sau khi đã kể lỗi.
- **Nói rõ một thứ không hoạt động, kể cả viết dạng câu hỏi**: "Sao không nhận được sim", "Sao tai nghe không kết nối được vậy ạ", "Ngăn rau ko mở ra được hả ĐMX?". Không cần biết lỗi do máy hay do khách dùng sai.
- **Yêu cầu hỗ trợ kèm mô tả lỗi**: "tủ lạnh kêu to, xin KTV hỗ trợ".
- **Muốn đổi hoặc trả hàng**: "Tôi muốn trả sản phẩm, thủ tục thế nào".
- **Khiếu nại giá, khuyến mãi, thanh toán, đơn hàng**: "hôm qua mua 350k nay giảm còn 280", "Web 850 ra cửa hàng lên hóa đơn 950", "mã giảm giá ra cửa hàng báo không dùng được", "nhân viên không báo khuyến mãi, mất 100k".

## 0 – Trung tính

Chỉ dùng cho câu **không có đánh giá**:

- Câu hỏi thuần về cách dùng, tính năng: "máy này có bán hộp chứa bụi riêng không", "đồng hồ có báo nhịp tim cao không ạ".
- Yêu cầu không kèm lỗi: "gọi lại cho mình nhé", "muốn mua thêm hộp sạc".
- **Lỗi do khách tự gây ra rồi nhờ hỗ trợ** (làm rơi vào nước, làm mất tai nghe): không chê sản phẩm hay dịch vụ. Nếu chê bảo hành từ chối hoặc xử lý kém thì là -1.
- Chưa dùng, chưa đánh giá: "Đang chờ thử", "Mới dùng nên cần thời gian".
- Thông tin, góp ý: "Pin dùng được 3 lần cho điện thoại 5000mAh", "nên có video hướng dẫn".
- Không hiểu được: "Da", "No".

## Câu vừa khen vừa chê

1. **Có câu kết luận** ("nói chung", "tóm lại", "nên / không nên mua") thì theo kết luận. Riêng kết luận lưng chừng ("nói chung tạm được") mà trước đó có ý chê thì là **-1** (quy tắc lưng chừng kèm chê).
2. **Không có kết luận** thì bên nào nhiều ý hơn hoặc nặng hơn thì theo bên đó.
   - "Nghe gọi tốt, còn định vị đôi khi bị mất" → **1** (chê nhẹ, ít hơn)
   - "Sản phẩm ko tệ. Tệ nhất chỗ khuyến mãi… gây phiền phức" → **-1**
3. **Hai bên ngang nhau** thì gán 0: "Nấu cơm ko dính nồi. Nhưng lại có cơm cháy" → **0**.
4. **Không chắc bên nào nặng hơn, hoặc không chắc người viết muốn nói gì** thì gán **0**. Người gán đánh dấu câu đó là phân vân (AI ghi "?"), để xem lại nếu cần.

## Lưu ý khác

- Câu mỉa mai thì gán theo ý thật: "tuyệt vời, 1 tuần đã hỏng" → -1.
- Teencode, sai chính tả thì đọc theo nghĩa: "k ok" là "không ok", "sd" là "sử dụng".
- Câu phủ định đọc kỹ: "không chê vào đâu được" → 1, "không tốt như quảng cáo" → -1.
- Gán đứng ở vị trí doanh nghiệp: câu nào cho thấy khách **gặp vấn đề** thì là tín hiệu -1.

## Lịch sử thay đổi

| Phiên bản | Ngày | Thay đổi |
|---|---|---|
| 1 | 19/10/2026 | Bản đầu, rút từ việc đọc thử 75 câu ngẫu nhiên |
| 2 | 20/10/2026 | Sau vòng 1 (300 câu, người – AI khớp 88,3%, kappa 0,79): khen lưng chừng là 1, lưng chừng kèm chê là -1; câu nói rõ thứ không hoạt động là -1 kể cả dạng câu hỏi; muốn đổi trả là -1; khiếu nại giá, khuyến mãi, thanh toán, đơn hàng là -1; nhãn 0 chỉ còn cho câu không có đánh giá |
| 2.1 | 20/10/2026 | Sau khi chạy thử trợ lý AI (kappa 0,852 trên 102 câu vòng 2): chưa dùng nhưng đã khen là 1; lỗi do khách tự gây ra rồi nhờ hỗ trợ là 0 |
| 2.2 | 20/10/2026 | Câu phân vân (không chắc bên nào nặng hơn, hoặc không chắc ý người viết) gán 0. Trên 102 câu vòng 2, đổi các câu trợ lý phân vân sang 0 nâng kappa từ 0,852 lên 0,873 |
