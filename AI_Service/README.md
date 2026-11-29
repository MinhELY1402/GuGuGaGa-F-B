# Kiểm tra bộ phân loại món ăn

Chạy các lệnh sau trong thư mục `AI_Service/`, với Python 3.12 và các thư viện trong `requirements.txt`.

## Kiểm tra bộ dữ liệu

Mỗi tập `train`, `val`, `test` chứa thư mục theo đúng 30 tên trong [food_labels.py](food_labels.py). Sau khi chuẩn bị bộ dữ liệu, chạy:

```bash
python audit_dataset.py --data-dir dataset --out models/audit_report.json
```

Audit báo lớp thiếu, lớp thừa, lớp rỗng, ảnh không đọc được, đường dẫn liên kết và ảnh giống hệt nhau giữa các tập. Phép so sánh SHA-256 tìm các bản sao có byte giống nhau. Ảnh đã đổi kích cỡ, nén lại hoặc cắt có thể cần kiểm tra bổ sung. Lệnh trả mã 1 nếu có lỗi. Dùng `--splits train val` khi chỉ muốn kiểm tra hai tập dùng để huấn luyện.

## Đọc kết quả kiểm tra dữ liệu

Báo cáo JSON có trường `splits` chứa số ảnh của từng lớp và mảng `issues` chứa các vấn đề tìm được. Mỗi mục có `type` và đường dẫn tương đối so với thư mục dataset:

- `missing_split`, `missing_class`, `unexpected_class` hoặc `empty_class`: kiểm tra lại cấu trúc thư mục và tên lớp theo `food_labels.py`.
- `unreadable_image` hoặc `unreadable_directory`: kiểm tra tệp, định dạng và quyền truy cập.
- `cross_split_duplicate`: trường `matches` chỉ ảnh có cùng nội dung trong tập khác. Kiểm tra và phân chia lại dữ liệu trước khi đánh giá.
- `symlink`: audit không theo liên kết để tránh bỏ sót hoặc lặp dữ liệu. Kiểm tra và thay bằng cấu trúc thư mục thật.

Chạy lại audit sau khi sửa; báo cáo có `issues: []` nghĩa là không phát hiện các vấn đề thuộc phạm vi kiểm tra này.

## Đo chất lượng của checkpoint

```bash
python evaluate.py --data-dir dataset --weights models/food_classifier.pth --strict
```

Dùng tập `test` độc lập với huấn luyện. Báo cáo mặc định là `models/eval_report.json`, gồm SHA-256 của trọng số, Top-1/Top-3, số mẫu từng lớp, kích thước mô hình và thời gian chạy CPU. Latency đo phần chạy mô hình với batch 1, sau ba lượt làm nóng mặc định. Để nghiệm thu thời gian phản hồi API, cần đo riêng qua HTTP vì số đo này chưa bao gồm giải mã ảnh hay truyền dữ liệu. `--strict` vẫn ghi báo cáo và trả mã 1 nếu có tiêu chí không đạt.

Để thử nghiệm mà giữ riêng trọng số đang phục vụ, chạy `python train.py --data_dir dataset --weights models/experiment.pth` và đánh giá bằng cách truyền cùng đường dẫn vào `--weights`.

## Chạy dịch vụ và kiểm thử

```bash
python app.py
python -m unittest discover -s tests -v
```

Dịch vụ đọc checkpoint mặc định từ `models/food_classifier.pth`. Dùng biến môi trường `AI_MODEL_PATH` để chọn checkpoint khác. ImageNet vẫn là chế độ dự phòng mặc định. Đặt `AI_ALLOW_IMAGENET_FALLBACK=0` khi chạy ngoại tuyến để tránh tải trọng số ImageNet. `GET /health` trả 503 khi cả hai mô hình đều chưa sẵn sàng. `POST /predict` nhận multipart với trường `image`, trả 400 cho file ảnh không đọc được và 413 nếu request vượt 6 MiB.

### Kiểm tra API cục bộ

Trong một terminal khác, sau khi khởi động dịch vụ, có thể kiểm tra trạng thái và thử gửi một ảnh:

```bash
curl -i http://127.0.0.1:8000/health
curl -sS -F "image=@/duong/dan/anh.jpg" http://127.0.0.1:8000/predict
```

Thay đường dẫn bằng ảnh có sẵn trên máy. Với mô hình sẵn sàng, phản hồi dự đoán có các trường `success`, `class_name` và `confidence`. Nếu `/health` trả 503, kiểm tra checkpoint và cấu hình ImageNet fallback trước khi thử dự đoán. Lệnh trên chỉ kiểm tra phản hồi của dịch vụ; cần dataset kiểm thử để đo độ chính xác.

Bộ kiểm thử tạo ảnh và trọng số mẫu cục bộ để kiểm tra pipeline và hợp đồng API, không cần Gemini, Firestore hoặc dataset của nhóm. Dùng dataset và checkpoint thật để cung cấp [bằng chứng nghiệm thu WBS](../docs/10_WBS_AI_Verification.md).
