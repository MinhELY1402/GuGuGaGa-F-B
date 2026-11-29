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
- [Tài liệu dự án](#tài-liệu-dự-án)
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
| [Backend](Backend/) | Node.js, Express, Firebase Admin SDK | Cung cấp REST API và xác thực JWT cho khách, tài xế và quản trị viên. Lưu dữ liệu trong Firestore, quản lý trạng thái đơn và nhận đơn đồng thời, kiểm tra dữ liệu khi tạo hoặc cập nhật tài xế, xử lý webhook và xác minh chuyển khoản qua Casso, chuyển tiếp yêu cầu AI. |
| [AI Service](AI_Service/) | Flask, PyTorch, MobileNetV2 | `POST /predict` nhận trường multipart `image` và trả kết quả phân loại. Mô hình riêng phân loại 30 lớp món Việt và trả Top-3. Dịch vụ mặc định thử ImageNet nếu chưa nạp được mô hình riêng. `GET /health` báo mô hình đang dùng và trả HTTP 503 khi chưa có mô hình sẵn sàng. |

## Chạy local

### Điều kiện cần

| Thành phần | Công cụ |
|---|---|
| Backend và Admin Web | Node.js 20 từ bản 20.19, hoặc Node.js từ 22.12, kèm npm. |
| Hai app Flutter | Flutter kênh stable, Android SDK và thiết bị hoặc trình giả lập. Lockfile yêu cầu Flutter từ 3.38.0 và Dart `>=3.11.0-0 <4.0.0`. Kiểm tra công cụ bằng `flutter doctor -v`. |
| AI Service (tùy chọn) | Python 3.12, `venv` và `pip`. |
| Firestore Emulator | JDK 21+ và `npx`. Có thể dùng Firebase project phát triển riêng thay cho emulator. |

Mở một terminal cho mỗi tiến trình. Các lệnh có `cd Backend`, `cd Admin`, `cd gugugaga` hoặc `cd AI_Service` bắt đầu từ thư mục gốc của repo.

### Firestore Emulator (cổng 8085)

Chạy trong terminal riêng. Cấu hình tạm chỉ mở cổng trên máy local và dùng cùng project ID với script demo.

```bash
EMULATOR_DIR="$(mktemp -d)"
printf '%s\n' '{"emulators":{"firestore":{"host":"127.0.0.1","port":8085},"ui":{"enabled":false}}}' > "$EMULATOR_DIR/firebase.json"
cd "$EMULATOR_DIR"
npx --yes firebase-tools@13 emulators:start --only firestore --project demo-gugugaga
```

### Backend (cổng 5000)

Tạo `Backend/.env` từ mẫu và đặt `JWT_SECRET` riêng cho môi trường phát triển. Chọn một trong hai cách kết nối Firestore trước khi chạy. [Mẫu cấu hình](Backend/.env.example)

- **Emulator** — thêm `FIRESTORE_EMULATOR_HOST=127.0.0.1:8085` và `FIREBASE_PROJECT_ID=demo-gugugaga` vào `Backend/.env`.
- **Firebase project phát triển** — bỏ `FIRESTORE_EMULATOR_HOST` khỏi `.env` và môi trường shell. Đặt `FIREBASE_SERVICE_ACCOUNT_PATH` trỏ tới tệp service account, ví dụ `./serviceAccountKey.json` tính từ `Backend/`.

Giữ `.env` và tệp service account ngoài Git. Điền các biến tương ứng với tích hợp cần dùng.

| Tích hợp | Biến cấu hình |
|---|---|
| Ảnh sản phẩm và combo | `CLOUD_NAME`, `CLOUD_KEY`, `CLOUD_SECRET` |
| Đăng nhập Google | `FIREBASE_AUTH_PROJECT_ID` khớp project Firebase của app |
| Chat, OCR và nhận diện ảnh qua Gemini | `GEMINI_API_KEY`; có thể chọn model bằng `GEMINI_CHAT_MODEL` và `GEMINI_VISION_MODEL` |
| Nhận diện ảnh qua Flask | `AI_SERVICE_URL=http://127.0.0.1:8000` |
| VietQR và Casso | `BANK_ID`, `BANK_ACCOUNT_NO`, `BANK_ACCOUNT_NAME`, `CASSO_API_KEY`, `CASSO_SECURE_TOKEN` |
| Thanh toán thử | `PAYMENT_SIMULATOR=1` chỉ cho demo. Mẫu cũng có nhóm biến `MOMO_*` cho MoMo sandbox. |

```bash
cd Backend
test -f .env || cp .env.example .env
npm ci
# Điền .env theo hướng dẫn trước khi chạy Backend.
npm run dev
```

Kiểm tra Backend từ terminal khác bằng `curl -fsS http://localhost:5000/health`.

Nếu cần dữ liệu mẫu, chạy lệnh sau từ `Backend/` sau khi Firestore Emulator đã sẵn sàng.

```bash
FIRESTORE_EMULATOR_HOST=127.0.0.1:8085 FIREBASE_PROJECT_ID=demo-gugugaga npm run seed
```

### Admin Web

```bash
cd Admin
npm ci
npm run dev
```

Mở địa chỉ Vite in trong terminal, thường là `http://localhost:5173`. Admin gọi API tại `http://localhost:5000/api/admin`. [Cấu hình Axios](Admin/src/lib/axios.js)

### Ứng dụng Flutter

Mỗi app cần một tệp `.env` trong thư mục của nó. Ví dụ dưới đây dùng cho trình giả lập Android.

```dotenv
BASE_URL=http://10.0.2.2:5000/api
MAPBOX_ACCESS_TOKEN=
```

Trên điện thoại thật, dùng địa chỉ LAN của máy chạy Backend hoặc URL HTTPS của server demo. Địa chỉ đã lưu trong app được ưu tiên hơn `BASE_URL`. Có thể đặt token Mapbox công khai (`pk.…`) hoặc để trống để dùng nền bản đồ OpenStreetMap. Tệp `.env` được đóng gói vào APK, vì vậy hãy giữ khóa bí mật như Gemini và OpenCage ngoài tệp này.

```bash
cd gugugaga  # Hoặc từ thư mục gốc: cd 'gugugaga shipper'
flutter pub get
flutter run
```

### AI Service (tùy chọn, cổng 8000)

```bash
cd AI_Service
python3.12 -m venv "$HOME/.venvs/gugugaga-ai"
source "$HOME/.venvs/gugugaga-ai/bin/activate"
python -m pip install -r requirements.txt
python app.py
```

Kiểm tra trạng thái bằng `curl -i http://localhost:8000/health`. Checkpoint mặc định nằm ở `AI_Service/models/food_classifier.pth`. Dùng `AI_MODEL_PATH` để chọn checkpoint khác. Lần đầu dùng ImageNet có thể cần tải trọng số. Khi chạy ngoại tuyến, đặt `AI_ALLOW_IMAGENET_FALLBACK=0` trước khi khởi động Flask. Để Backend gọi Flask, đặt `AI_SERVICE_URL=http://127.0.0.1:8000` và khởi động lại Backend. [Hướng dẫn trọng số](AI_Service/models/README.md)

Khi có bộ dữ liệu của nhóm và checkpoint đã huấn luyện, kiểm tra các tập `train`, `val`, `test` rồi đánh giá trên tập `test` độc lập. Chạy từ `AI_Service/` trong môi trường Python đã kích hoạt.

```bash
python audit_dataset.py --data-dir /duong/dan/dataset --out models/audit_report.json
python evaluate.py --data-dir /duong/dan/dataset --strict
```

Báo cáo `models/eval_report.json` ghi SHA-256 của checkpoint, số mẫu từng lớp, Top-1, Top-3 và độ trễ suy luận CPU. Số đo CPU chỉ tính lượt chạy mô hình. Đo riêng qua HTTP để nghiệm thu độ trễ API.

Xem [hướng dẫn kiểm tra dữ liệu và đánh giá AI](AI_Service/README.md) để tạo báo cáo nghiệm thu.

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
- **Thanh toán thử nghiệm trong app:** chọn "Thanh toán online" khi đặt hàng. Cổng này là **mô phỏng** (không trừ tiền thật), bật bằng `PAYMENT_SIMULATOR=1` trong `Backend/.env`. Thẻ test `4111 1111 1111 1111` dùng hạn `12/30`, CVV `123` và OTP `123456`. Mã thẻ `4000 0000 0000 0002` dùng để thử giao dịch bị từ chối. Mọi số thẻ khác bị chặn. [CR-02, mục 6](docs/06_Scope_Change_Control_Record.md#6-điều-chỉnh-phương-án-ngày-22112026-sau-khi-thử-thực-tế-trên-điện-thoại)
- **Tài khoản mẫu** (mật khẩu `123456`): khách `0912345671`, tài xế `0911111111`, admin `0900000000`.
- **Đăng nhập Google (Android)** dùng project Firebase `guga-27d3f`. APK phải được ký bằng khoá có SHA-1 đã thêm vào Firebase (Project settings → app `com.example.GuGuGaGa` → Add fingerprint); build trên máy khác cần thêm SHA-1 của máy đó.

## Kiểm thử và CI

### Bộ kiểm thử trong repo

Các số lượng dưới đây được đếm từ mã kiểm thử tại commit `d5e6139`.

| Thành phần | Phạm vi hiện có | Lệnh từ thư mục thành phần |
|---|---|---|
| [Backend](Backend/test/) | 81 ca trong 13 tệp, gồm API Supertest, phân quyền, AI, luồng đơn, điều phối tài xế, kiểm tra dữ liệu tài xế, Casso và thanh toán. Suite dùng `NODE_ENV=test` và chạy được mà không cần Firestore thật. | `npm ci`, sau đó `npm test` |
| [Customer App](gugugaga/test/) | 11 ca trong 3 tệp, gồm màn thanh toán mô phỏng, mô hình đơn hàng và màn Trợ giúp. | `flutter pub get`, sau đó `flutter test` |
| [Shipper App](gugugaga%20shipper/test/) | 1 widget test cho màn hình đăng nhập. | `flutter pub get`, sau đó `flutter test` |
| Admin Web | CI kiểm tra khả năng build. | `npm ci`, sau đó `npm run build` |
| [AI Service](AI_Service/tests/) | 10 ca trong 4 tệp, kiểm tra dữ liệu, đánh giá checkpoint, API Flask và khả năng giữ checkpoint khi lưu bị gián đoạn. Suite dùng ảnh và trọng số tạo cục bộ. | `python -m unittest discover -s tests -v` |

CI dùng Node.js 20 cho Backend và Admin Web. Lệnh `npm test` chỉ định `test/*.test.js` để Node.js 24 cũng tìm được các tệp kiểm thử. Với Flutter, CI tạo tệp `.env` rỗng và chạy `flutter analyze --no-fatal-infos --no-fatal-warnings` cho cả hai app. Job **AI Verification (CPU)** dùng Python 3.12 và PyTorch CPU. Workflow chạy khi push hoặc mở hay cập nhật PR nhắm vào `develop` hoặc `main`. [GitHub Actions](.github/workflows/ci.yml)

### Kết quả lịch sử

| Ngày | Kết quả ghi trong báo cáo |
|---|---|
| 15/11/2026 | Backend **22/22**, Shipper App **1/1**, Admin build thành công. Phân tích Flutter ghi 0 lỗi, với 27 cảnh báo/thông tin ở Customer App và 21 ở Shipper App. |
| 22–23/11/2026 | Backend **80/80**, Customer App **11/11**, Admin build thành công. Hồ sơ cũng ghi nhận kiểm thử qua API với Firestore Emulator và demo luồng đặt món, thanh toán, giao hàng trên thiết bị thật. |

Xem mục 6.2, 6.3 và 6.5 để biết bối cảnh từng đợt. [Báo cáo kỹ thuật](docs/01_Final_Technical_Report.md) · [Danh mục bằng chứng](docs/09_Evidence_Package_Checklist.md)

Hồ sơ UAT hiện mới có kịch bản, chưa có kết quả nghiệm thu và chữ ký. [Hồ sơ UAT](docs/07_Stakeholder_Acceptance_Signoff.md)

## Quy trình làm việc

- Nhánh: `main` (release) ← `develop` (tích hợp) ← `feature/*`, `fix/*`, `docs/*`.
- Mọi thay đổi vào `develop` qua **Pull Request**, ≥ 1 reviewer khác tác giả, CI xanh.
- Commit theo Conventional Commits: `feat(...)`, `fix(...)`, `test(...)`, `docs(...)`.
- Khi tạo issue, dùng mẫu phù hợp. [User Story](.github/ISSUE_TEMPLATE/user-story.md) · [Bug Report](.github/ISSUE_TEMPLATE/bug-report.md)

## Tài liệu dự án

### Tài liệu kỹ thuật

| Tài liệu | Nội dung |
|---|---|
| [Đặc tả hệ thống](SPEC.md) | Cấu trúc hệ thống, chức năng và quy ước kỹ thuật. Phiên bản công cụ và lệnh chạy hiện hành ở phần [Chạy local](#chạy-local). |
| [Báo cáo kỹ thuật tổng kết](docs/01_Final_Technical_Report.md) | Kiến trúc, tiến độ, chất lượng, kiểm thử và tiêu chí nghiệm thu. |
| [Các luồng giao diện Customer App](chuc_nang_giao_dien.md) | Mã tham khảo cho nhận diện món, chatbot và thanh toán VietQR/Casso. |
| [Thông số AI trong mã nguồn](vi_tri_thong_so_ai.md) | Vị trí cấu hình huấn luyện, suy luận và ngưỡng tin cậy. |
| [Hướng dẫn kiểm chứng AI](AI_Service/README.md) · [Trọng số mô hình AI](AI_Service/models/README.md) | Kiểm tra dữ liệu, đánh giá và chạy dịch vụ với checkpoint MobileNetV2. |
| [Script Cloudflare Quick Tunnel](scripts/serve-demo.sh) · [Script Tailscale Funnel](scripts/install-demo-services.sh) | Hai cách chạy server demo với Firestore Emulator. |

### Hồ sơ quản trị và nghiệm thu

| Tài liệu | Nội dung |
|---|---|
| [Điều lệ dự án](Project-Charter.md) · [Lịch sử dự án](docs/00_Project_History.md) | Mục tiêu, phạm vi, tổ chức nhóm và quá trình chuyển từ ĐACN1 sang repo QTDA. |
| [Kế hoạch quản lý dự án](docs/02_Project_Management_Plan.md) | Kế hoạch phạm vi, tiến độ, chất lượng và phối hợp. |
| [WBS và kế hoạch công việc](WBS_Project_Management.md) · [Từ điển WBS](docs/03_WBS_and_WBS_Dictionary.md) | Phân rã công việc, MoSCoW, RACI, PERT/CPM và Gantt. |
| [Phụ lục WBS về kiểm chứng AI](docs/10_WBS_AI_Verification.md) | Tác vụ kiểm chứng bộ phân loại và bằng chứng cần có khi nghiệm thu. |
| [Sổ đăng ký rủi ro](docs/04_Risk_Register_Evolution.md) · [Biên bản sprint](docs/05_Sprint_Retrospectives.md) | Rủi ro, cách xử lý và nội dung họp rút kinh nghiệm. |
| [Hồ sơ kiểm soát thay đổi](docs/06_Scope_Change_Control_Record.md) | CR-01 về dự phòng đối soát, CR-02 về thanh toán và CR-03 về luồng đơn, điều phối tài xế. |
| [Hồ sơ UAT](docs/07_Stakeholder_Acceptance_Signoff.md) · [Danh mục bằng chứng](docs/09_Evidence_Package_Checklist.md) | Kịch bản nghiệm thu, trạng thái bằng chứng và mục cần bổ sung. |

### Bản nộp và tài liệu bảo vệ

| Tài liệu | Nội dung |
|---|---|
| [Major Assignment (Word)](docs/Major_Assignment_SPM_GuGuGaGa_v2.docx) | Báo cáo theo mẫu VKU. |
| [Báo cáo tổng kết QTDA (Word)](docs/Bao_cao_tong_ket_QTDA_GuGuGaGa.docx) | Bản báo cáo tổng kết riêng ở thư mục `docs/`. |
| [Dàn ý slide](docs/08_Presentation_Slide_Deck.md) · [Slide bảo vệ (PowerPoint)](docs/GuGuGaGa_Slide_Bao_Ve.pptx) | Nội dung thuyết trình và bản PowerPoint có ghi chú người nói. |
| [Các bản Word xuất từ Markdown](docs/word/) · [Script xuất Word](tools/md2docx/export-all.sh) | Chạy `bash tools/md2docx/export-all.sh` từ thư mục gốc để xuất lại. |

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
