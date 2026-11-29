# 🍜 GuGuGaGa — Hệ thống đặt món ăn tích hợp AI

## Mục lục

- [Tổng quan](#tổng-quan)
- [Đội ngũ](#đội-ngũ)
- [Kiến trúc](#kiến-trúc)
- [Chức năng theo phân hệ](#chức-năng-theo-phân-hệ)
- [Chạy local](#chạy-local)
- [Bản chạy thử (APK)](#bản-chạy-thử-apk)
- [Kiểm thử và CI](#kiểm-thử-và-ci)
- [Quy trình làm việc](#quy-trình-làm-việc)
- [Tài liệu quản trị dự án](#tài-liệu-quản-trị-dự-án)
- [Chạy server demo với link công khai cố định](#chạy-server-demo-với-link-công-khai-cố-định)

## Tổng quan

GuGuGaGa là hệ thống đặt món trực tuyến dành cho các cửa hàng ăn uống Việt Nam. Hệ thống kết nối khách hàng, cửa hàng và tài xế từ lúc chọn món, đặt hàng và thanh toán đến khi giao hàng. Đây là đồ án học phần **Quản trị Dự án Phần mềm** tại VKU, do TS. Nguyễn Thanh Tuấn hướng dẫn. Sản phẩm kế thừa từ Đồ án chuyên ngành 1 theo **Pathway 1**. [Lịch sử dự án](docs/00_Project_History.md)

### Mục tiêu và giá trị

- **Cửa hàng** có kênh bán hàng trực tiếp, quản lý thực đơn, đơn hàng và tài xế, đồng thời tự động đối soát các giao dịch chuyển khoản khớp mã đơn và số tiền.
- **Khách hàng** có thể đặt món, theo dõi đơn và khám phá món Việt bằng tính năng nhận diện ảnh hoặc trợ lý tư vấn thực đơn.
- **Tài xế** có thể nhận đơn, xem đường giao, cập nhật trạng thái giao hàng và theo dõi thông tin thu hộ (COD).

### Phạm vi

Phạm vi gồm hai ứng dụng Flutter, Admin Web, Backend API và AI Service. Các luồng chính gồm xác thực theo vai trò, quản lý thực đơn và chi nhánh, đặt món, thanh toán COD hoặc chuyển khoản VietQR/Casso, giao hàng, nhận diện món qua ảnh và tư vấn thực đơn. Trợ lý giọng nói hai chiều và tích hợp cổng thẻ quốc tế nằm ngoài phạm vi đồ án. [Điều lệ dự án](Project-Charter.md)

## Đội ngũ

| Thành viên | Vai trò chính thức | Trách nhiệm |
|---|---|---|
| Võ Nhật Huy | Project Lead / PM & QA Lead | Chịu trách nhiệm chung, phê duyệt PR, lập Test Matrix. |
| Trần Phan Minh Tiến | Technical Lead & System Architect | Phụ trách kiến trúc hệ thống, Firestore Schema và CI/CD. |
| Nguyễn Bảo Quang Minh | Frontend Engineer | Phụ trách hai ứng dụng di động Flutter và Web Admin. |
| Nguyễn Gia Bảo | Backend & AI Engineer | Phụ trách Express API, VietQR, Casso và Flask AI. |

## Kiến trúc

```mermaid
flowchart TD
    customer["Customer App · Flutter"]
    shipper["Shipper App · Flutter"]
    admin["Admin Web · React"]
    backend["Backend API · Express"]
    firestore["Firestore / Firestore Emulator"]
    cloudinary["Cloudinary"]
    vietqr["VietQR"]
    casso["Casso"]
    gemini["Gemini API"]
    ai["AI Service · Flask và PyTorch"]
    routing["Mapbox / OSRM"]

    customer -->|"/api, /api/user, /api/ai"| backend
    shipper -->|"/api/shipper"| backend
    admin -->|"/api/admin"| backend
    customer -->|"Tải ảnh QR chuyển khoản"| vietqr
    shipper -->|"Tìm đường giao"| routing
    backend -->|"Đọc và ghi dữ liệu"| firestore
    backend -->|"Tải ảnh sản phẩm và combo"| cloudinary
    casso -->|"Webhook giao dịch"| backend
    backend -->|"Tra cứu giao dịch"| casso
    backend -->|"Chat, OCR biên lai, nhận diện ảnh dự phòng"| gemini
    backend -->|"POST /predict khi cấu hình AI_SERVICE_URL"| ai
```

Backend gắn các nhóm route trong [ứng dụng Express](Backend/src/app.js). Luồng nhận diện món thử gọi Flask khi đã cấu hình `AI_SERVICE_URL` và dùng Gemini Vision khi chưa cấu hình hoặc khi Flask không trả kết quả hợp lệ. [Bộ xử lý AI](Backend/src/controllers/ai.controller.js)

## Chức năng theo phân hệ

| Phân hệ | Công nghệ | Chức năng |
|---|---|---|
| [Customer App](gugugaga/) | Flutter | Chọn chi nhánh, xem thực đơn và combo, quản lý giỏ hàng, đặt món, thanh toán COD hoặc chuyển khoản VietQR. Theo dõi đơn, nhận thông báo, đánh giá món, tìm món trong thực đơn bằng ảnh và hỏi chatbot để được tư vấn. |
| [Shipper App](gugugaga%20shipper/) | Flutter | Xem đơn khả dụng hoặc được gán, nhận đơn, xem điểm giao và tuyến đường qua Mapbox/OSRM. Xem số tiền cần thu hộ với đơn COD, cập nhật trạng thái giao và xem lịch sử. |
| [Admin Web](Admin/) | React, Vite, Tailwind CSS | Theo dõi đơn hàng và doanh thu trên dashboard. Quản lý thực đơn, danh mục, combo, chi nhánh, người dùng và tài xế. Xác nhận đơn, phân công tài xế và cập nhật trạng thái theo quyền. |
| [Backend](Backend/) | Node.js, Express, Firebase Admin SDK | Cung cấp REST API và xác thực JWT cho khách, tài xế và quản trị viên. Lưu dữ liệu trong Firestore, quản lý trạng thái đơn và nhận đơn đồng thời, xử lý webhook và xác minh chuyển khoản qua Casso, chuyển tiếp yêu cầu AI. |
| [AI Service](AI_Service/) | Flask, PyTorch, MobileNetV2 | `POST /predict` nhận ảnh và trả kết quả phân loại. Mô hình riêng có 30 lớp món Việt và trả thêm Top-3 khi nạp được trọng số. Dịch vụ dùng mô hình ImageNet dự phòng khi thiếu trọng số hoặc khi nạp thất bại. `GET /health` báo trạng thái nạp mô hình riêng. |

## Chạy local

### Backend (cổng 5000)
```bash
cd Backend
cp .env.example .env          # điền JWT_SECRET, Firebase, Cloudinary, Gemini, Casso... (xem chú thích trong file)
# đặt serviceAccountKey.json (Firebase Admin SDK) theo FIREBASE_SERVICE_ACCOUNT_PATH
# (hoặc chạy không cần service account: FIRESTORE_EMULATOR_HOST=127.0.0.1:8085 — xem scripts/serve-demo.sh)
npm install
npm run seed                  # (tuỳ chọn) dữ liệu mẫu Firestore
npm run dev
```

### Admin Web
```bash
cd Admin && npm install && npm run dev     # gọi API tại http://localhost:5000/api/admin
```

### Mobile apps
```bash
cd gugugaga            # hoặc "gugugaga shipper"
# tạo file .env: BASE_URL=http://10.0.2.2:5000/api, MAPBOX_ACCESS_TOKEN=pk.... (token public, để trống thì dùng OpenStreetMap)
# KHÔNG đặt key bí mật (Gemini, OpenCage...) vào .env của app: file này được đóng gói vào APK
flutter pub get && flutter run
```

### AI Service (cổng 8000)
```bash
cd AI_Service
pip install -r requirements.txt
python app.py                                   # tự fallback ImageNet nếu chưa có models/food_classifier.pth
python evaluate.py --data-dir <dataset>         # đo Top-1/Top-3/latency → models/eval_report.json
```

## Bản chạy thử (APK)

- **Tải APK:** [Releases → v1.1.0-beta](https://github.com/MinhELY1402/GuGuGaGa-F-B/releases/tag/v1.1.0-beta): `GuGuGaGa-KhachHang-*.apk`, `GuGuGaGa-TaiXe-*.apk` (Android 7.0+, arm64).
- **Bật server demo trên máy nhóm** (Firestore Emulator + Backend + Cloudflare Quick Tunnel):
  ```bash
  # Cần Node 20+, JDK 21+, cloudflared. Dữ liệu demo lưu ở .demo-data/ (không commit).
  bash scripts/serve-demo.sh                 # in ra URL https://xxxx.trycloudflare.com
  # Hoặc chạy nền, không phụ thuộc terminal:
  systemd-run --user --unit=gugugaga-demo --property=KillSignal=SIGINT --property=KillMode=mixed \
    --property=TimeoutStopSec=120 --working-directory="$PWD" --setenv=PATH="$HOME/.local/bin:$PATH" \
    bash scripts/serve-demo.sh
  cat .demo-data/current-url.txt             # URL hiện tại
  systemctl --user stop gugugaga-demo        # tắt (dữ liệu được lưu trước khi tắt)
  ```
- **URL tunnel đổi mỗi lần bật lại.** Trong app: lần đầu mở sẽ hỏi "Địa chỉ server"; muốn đổi sau đó thì **nhấn giữ chữ "GuGuGaGa"** ở màn hình đăng nhập.
- **Thanh toán thử nghiệm trong app:** chọn "Thanh toán online" khi đặt hàng. Cổng này là **mô phỏng** (không trừ tiền thật), bật bằng `PAYMENT_SIMULATOR=1` trong `Backend/.env`. Thẻ test: `4111 1111 1111 1111`, hạn `12/30`, CVV `123`, OTP `123456`; thẻ bị từ chối: `4000 0000 0000 0002`. Mọi số thẻ khác bị chặn. Xem CR-02 trong `docs/06`.
- **Tài khoản mẫu** (mật khẩu `123456`): khách `0912345671`, tài xế `0911111111`, admin `0900000000`.
- **Đăng nhập Google (Android)** dùng project Firebase `guga-27d3f`. APK phải được ký bằng khoá có SHA-1 đã thêm vào Firebase (Project settings → app `com.example.GuGuGaGa` → Add fingerprint); build trên máy khác cần thêm SHA-1 của máy đó.

## Kiểm thử và CI

```bash
cd Backend && npm test        # 22 test: API (supertest), phân quyền, Casso, AI chat, nhận dạng ảnh — không cần Firestore thật
```

GitHub Actions ([.github/workflows/ci.yml](.github/workflows/ci.yml)) chạy trên mọi PR vào `develop`/`main`:
- Backend: `npm test`
- Admin: `npm run build`
- 2 app Flutter: `flutter analyze` + `flutter test`

## Quy trình làm việc

- Nhánh: `main` (release) ← `develop` (tích hợp) ← `feature/*`, `fix/*`, `docs/*`.
- Mọi thay đổi vào `develop` qua **Pull Request**, ≥ 1 reviewer khác tác giả, CI xanh.
- Commit theo Conventional Commits: `feat(...)`, `fix(...)`, `test(...)`, `docs(...)`.
- Issue dùng mẫu User Story / Bug Report trong `.github/ISSUE_TEMPLATE/`.

## Tài liệu quản trị dự án

| Tài liệu | Nội dung |
|---|---|
| [Project-Charter.md](Project-Charter.md) | Điều lệ dự án |
| [docs/00_Project_History.md](docs/00_Project_History.md) | Lịch sử dự án (ĐACN1 → repo QTDA) |
| [docs/01_Final_Technical_Report.md](docs/01_Final_Technical_Report.md) | Báo cáo tổng kết |
| [docs/02_Project_Management_Plan.md](docs/02_Project_Management_Plan.md) | Kế hoạch quản lý dự án |
| [WBS_Project_Management.md](WBS_Project_Management.md), [docs/03](docs/03_WBS_and_WBS_Dictionary.md) | WBS, MoSCoW, RACI, PERT/CPM, Gantt |
| [docs/04](docs/04_Risk_Register_Evolution.md) | Sổ đăng ký rủi ro |
| [docs/05](docs/05_Sprint_Retrospectives.md) | Biên bản sprint / retro |
| [docs/06](docs/06_Scope_Change_Control_Record.md) | Kiểm soát thay đổi CR-01 |
| [docs/07](docs/07_Stakeholder_Acceptance_Signoff.md) | Kịch bản & biên bản UAT |
| [docs/08](docs/08_Presentation_Slide_Deck.md) | Slide bảo vệ |
| [docs/GuGuGaGa_Slide_Bao_Ve.pptx](docs/GuGuGaGa_Slide_Bao_Ve.pptx) | Slide bảo vệ (PowerPoint, có ghi chú người nói) |
| [docs/Major_Assignment_SPM_GuGuGaGa_v2.docx](docs/Major_Assignment_SPM_GuGuGaGa_v2.docx) | Báo cáo Major Assignment theo mẫu VKU |
| [docs/09](docs/09_Evidence_Package_Checklist.md) | Gói bằng chứng kiểm toán (Evidence Package Checklist) |
| [docs/word/](docs/word/) | Bản Word của các tài liệu trên. Xuất lại: `bash tools/md2docx/export-all.sh` |

## Chạy server demo với link công khai cố định

Dùng Firestore Emulator (không cần tài khoản Firebase) và **Tailscale Funnel** để có link HTTPS cố định
(dạng `https://<máy>.<tailnet>.ts.net`), không đổi khi khởi động lại.

1. Cài và đăng nhập Tailscale: `sudo systemctl enable --now tailscaled && sudo tailscale up`
2. Cho phép Funnel khi được hỏi (trang quản trị Tailscale), và `sudo tailscale set --operator=$USER`
3. Cài service: `bash scripts/install-demo-services.sh` — tạo `gugugaga-emulator`, `gugugaga-backend`,
   bật `tailscale funnel` cho cổng 5000 và lưu dữ liệu emulator mỗi 5 phút.
4. Link công khai nằm ở `.demo-data/current-url.txt`; kiểm tra `<link>/health`.

Lưu ý: máy phải đang bật và có mạng. Muốn tự chạy cả khi chưa đăng nhập máy: `sudo loginctl enable-linger $USER`.
Gói Tailscale miễn phí chỉ dành cho mục đích phi thương mại, băng thông Funnel có giới hạn.
`scripts/serve-demo.sh` (Cloudflare Quick Tunnel, link đổi mỗi lần chạy) vẫn dùng được khi không có Tailscale.
