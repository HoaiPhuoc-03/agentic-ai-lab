# Yêu cầu nghiệp vụ Lab Buổi 1 · Mộc Bàn

Khách hàng của Mộc Bàn liên hệ qua chat để theo dõi đơn đã đặt, kiểm tra sản phẩm trước khi mua và hỏi về dịch vụ sau mua. Mã đơn và mã sản phẩm trong các câu hỏi dưới đây là dữ liệu minh họa.

## Nhãn ý định và câu hỏi mẫu

| Loại yêu cầu | Nhãn ý định dự kiến | Câu hỏi mẫu | Thông tin cần xử lý |
| --- | --- | --- | --- |
| Tra trạng thái đơn hàng | `order_status` | “Đơn MB1024 của mình đã giao cho bên vận chuyển chưa?” | Dùng mã đơn để tra trạng thái. Nếu câu hỏi có số điện thoại đặt hàng, trích xuất số đó ở dạng chuỗi để giữ số 0 đầu. |
| Kiểm tra tồn kho | `stock_lookup` | “Giá đỡ laptop mã GD-LT01 còn hàng không?” | Dùng mã sản phẩm để tra số lượng. Hỏi lại mã hoặc phiên bản sản phẩm khi mô tả chưa đủ để xác định mặt hàng. |
| Hỏi phí và thời gian giao hàng | `shipping_policy` | “Giao đèn bàn tới Đà Nẵng mất mấy ngày và phí bao nhiêu?” | Xác định khu vực nhận hàng và thông tin khách muốn biết trước khi tư vấn chính sách giao hàng. |
| Hỏi về đổi hoặc trả hàng | `return_exchange` | “Mình nhận giá đỡ sai màu. Có thể đổi sang đúng màu không?” | Xác định lý do đổi trả và mã đơn nếu khách cung cấp. |
| Hỏi về bảo hành | `warranty_policy` | “Đèn bàn đã dùng ba tháng rồi mới không lên. Mình có thể bảo hành không?” | Xác định sản phẩm, thời điểm mua và lỗi cần được kiểm tra. |

## Phạm vi xử lý dự kiến

- **Đơn hàng và tồn kho.** Agent gọi hai tool chỉ đọc trên dữ liệu JSON giả và trả lời theo kết quả tra cứu. Khi thiếu mã hoặc không tìm thấy dữ liệu, agent hỏi lại hoặc báo rõ tình trạng.
- **Giao hàng, đổi trả và bảo hành.** Agent nhận diện loại yêu cầu. Khi chưa có nguồn chính sách, agent nêu thông tin cần xác nhận và hướng dẫn khách liên hệ bộ phận hỗ trợ.
