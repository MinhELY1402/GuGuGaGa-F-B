# Bổ sung WBS — Kiểm chứng bộ phân loại món ăn

Bản bổ sung đề xuất cho các gói hiện có `1.6.1`–`1.6.3` và `1.7.1`. Các mã bên dưới là mã tác vụ cấp 4 phục vụ một PR, không làm thay đổi phạm vi MVP hay ước tính đã lập. Người phụ trách tác vụ đề xuất: `giabaoqh`.

| Mã tác vụ | Hạng mục | Tiêu chí nghiệm thu |
| --- | --- | --- |
| `1.6.1.1` | Kiểm tra bộ dữ liệu trước huấn luyện và đánh giá | Bộ kiểm tra báo lớp thiếu/thừa, ảnh lỗi và ảnh giống hệt nhau giữa các tập `train`, `val`, `test`. Chạy trên bộ ảnh giả lập mà không cần tải mô hình. |
| `1.6.2.1` | Đồng bộ pipeline huấn luyện, đánh giá và phục vụ | Ba nơi dùng cùng danh sách nhãn, cùng kiến trúc classifier và cùng tiền xử lý khi đánh giá. Có kiểm thử khả năng nạp `state_dict` tương thích. |
| `1.6.2.2` | Tạo bằng chứng đánh giá có thể lặp lại | Báo cáo chỉ rõ tập đánh giá, số ảnh, chỉ số Top-1/Top-3, phạm vi đo latency và kích thước checkpoint. Có tùy chọn cho script trả mã lỗi nếu không đạt ngưỡng. |
| `1.6.3.1` | Kiểm tra hợp đồng Flask `/predict` | Ảnh lỗi hoặc sai định dạng trả HTTP 400 dưới dạng JSON. Phản hồi thành công giữ các trường mà backend sử dụng. |
| `1.7.1.1` | Kiểm thử tự động phần AI | Kiểm thử chạy trên CPU, dùng dữ liệu tạo cục bộ, không cần dataset thật, checkpoint đã huấn luyện, Gemini hoặc Firestore. |

Tại thời điểm đối chiếu, repo có script đánh giá nhưng không kèm tập kiểm thử thực và checkpoint đã huấn luyện. Số đo nghiệm thu chất lượng cần bộ dữ liệu riêng của nhóm. Theo dõi ở [issue #34](https://github.com/MinhELY1402/GuGuGaGa-F-B/issues/34).
