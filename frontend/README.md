# LegalAI Contract Analyzer - Flutter Web

Ứng dụng web Flutter phân tích rủi ro pháp lý trong hợp đồng lao động và bảo vệ dữ liệu cá nhân theo pháp luật Việt Nam.

## 🎯 Tính năng chính

- ✅ **Dashboard tổng quan** - Xem thống kê và biểu đồ phân tích
- 📤 **Upload hợp đồng** - Drag & drop, hỗ trợ PDF/DOCX/TXT
- 🔍 **Phân tích chi tiết** - Highlight điều khoản theo mức độ rủi ro
- 📚 **Tra cứu pháp luật** - Tìm kiếm văn bản pháp luật liên quan
- 📊 **Xuất báo cáo** - Export PDF/DOCX với tùy chỉnh nội dung
- 🔐 **Quản lý quy tắc** - Admin quản lý bộ quy tắc phân tích
- 📱 **Responsive Design** - Tối ưu cho desktop, tablet, mobile

## 🛠 Tech Stack

- **Framework**: Flutter 3.38.5 (Web)
- **UI**: Material 3 + Google Fonts (Inter)
- **Navigation**: GoRouter 14.x
- **State Management**: Riverpod 2.x
- **Charts**: FL Chart + Syncfusion Charts
- **File Handling**: File Picker + Flutter Dropzone

## 📁 Cấu trúc dự án

```
lib/
├── core/
│   ├── router/
│   │   └── app_router.dart          # GoRouter configuration
│   └── theme/
│       └── app_theme.dart           # Material 3 theme
├── models/
│   └── contract_model.dart          # Data models
├── screens/
│   ├── dashboard/
│   │   └── dashboard_screen.dart    # UC07: Tổng quan
│   ├── upload/
│   │   └── upload_screen.dart       # UC01: Upload hợp đồng
│   ├── contract_detail/
│   │   └── contract_detail_screen.dart  # UC06+07: Chi tiết
│   ├── history/
│   │   └── history_screen.dart      # UC09: Lịch sử
│   ├── search_law/
│   │   └── search_law_screen.dart   # UC08: Tra cứu luật
│   ├── admin/
│   │   └── rules_management_screen.dart  # UC10: Quản lý quy tắc
│   ├── report/
│   │   └── report_screen.dart       # UC11: Xuất báo cáo
│   └── login/
│       └── login_screen.dart        # Đăng nhập
├── widgets/
│   ├── layout/
│   │   ├── main_layout.dart         # Layout chính
│   │   └── sidebar.dart             # Sidebar navigation
│   └── common/
│       ├── stat_card.dart           # Card thống kê
│       ├── risk_badge.dart          # Badge rủi ro
│       └── recent_contracts_list.dart  # Danh sách hợp đồng
└── main.dart                        # Entry point
```

## 🚀 Cài đặt và chạy

### 1. Cài đặt dependencies

```bash
cd legalai_flutter_web
flutter pub get
```

### 2. Chạy ứng dụng

```bash
flutter run -d chrome
```

Hoặc chạy trên edge:

```bash
flutter run -d edge
```

### 3. Build production

```bash
flutter build web --release
```

Output sẽ ở folder `build/web/`

## 🎨 Theme & Colors

### Primary Colors
- **Primary**: `#1E40AF` (Xanh dương đậm)
- **Secondary**: `#3B82F6` (Xanh dương)
- **Background**: `#F8FAFC` (Xám nhạt)
- **Surface**: `#FFFFFF` (Trắng)

### Risk Colors
- **Low (An toàn)**: `#22C55E` (Xanh lá) ✅
- **Medium (Trung bình)**: `#F59E0B` (Vàng) ⚠️
- **High (Cao)**: `#EF4444` (Đỏ) ❌

### Typography
- **Font**: Inter (Google Fonts)
- **Display Large**: 32px, Bold
- **Display Medium**: 28px, Bold
- **Title Large**: 18px, SemiBold
- **Body Large**: 16px, Regular
- **Body Medium**: 14px, Regular

## 📱 Responsive Breakpoints

- **Desktop**: ≥ 1024px (Sidebar cố định)
- **Tablet**: 768px - 1023px (Drawer)
- **Mobile**: < 768px (Drawer)

## 🗺 Routes

| Route | Screen | Use Case |
|-------|--------|----------|
| `/` | Dashboard | UC07 - Tổng quan |
| `/login` | Login | Đăng nhập |
| `/upload` | Upload | UC01 - Tải lên hợp đồng |
| `/contracts/:id` | Contract Detail | UC06+07 - Chi tiết phân tích |
| `/history` | History | UC09 - Lịch sử |
| `/search-law` | Search Law | UC08 - Tra cứu luật |
| `/admin/rules` | Rules Management | UC10 - Quản lý quy tắc |
| `/report/:contractId` | Report | UC11 - Xuất báo cáo |

## 📦 Dependencies chính

```yaml
dependencies:
  flutter:
    sdk: flutter
  
  # Navigation
  go_router: ^14.6.2
  
  # State Management
  flutter_riverpod: ^2.6.1
  
  # UI
  google_fonts: ^6.2.1
  
  # Charts
  fl_chart: ^0.69.2
  syncfusion_flutter_charts: ^27.2.5
  
  # File Handling
  file_picker: ^8.1.4
  flutter_dropzone: ^4.0.2
  
  # HTTP
  dio: ^5.7.0
```

## 🔧 Tích hợp Backend

Để kết nối với backend FastAPI:

1. Cập nhật base URL trong `lib/services/api_service.dart`
2. Implement các API calls sử dụng Dio
3. Cập nhật models theo response từ backend

## 📝 TODO - Tính năng cần hoàn thiện

- [ ] Implement API integration với backend
- [ ] Thêm authentication flow (JWT)
- [ ] Implement real-time upload progress
- [ ] Thêm PDF viewer cho preview hợp đồng
- [ ] Implement search & filter trong History
- [ ] Thêm export PDF/DOCX functionality
- [ ] Implement admin CRUD cho rules
- [ ] Thêm notifications system
- [ ] Implement dark mode
- [ ] Thêm unit tests & widget tests

## 🎯 Use Cases đã implement

- ✅ **UC01**: Upload hợp đồng (drag & drop, file picker)
- ✅ **UC07**: Dashboard tổng quan (stats, charts)
- ✅ **UC06**: Chi tiết phân tích (clauses, risk badges)
- ✅ **UC08**: Tra cứu pháp luật (search UI)
- ✅ **UC09**: Lịch sử phân tích (list view)
- ✅ **UC10**: Quản lý quy tắc (admin table)
- ✅ **UC11**: Xuất báo cáo (format selection, preview)

## 📄 License

MIT License - Đồ án tốt nghiệp CNTT

## 👨‍💻 Author

LegalAI Team - 2026
