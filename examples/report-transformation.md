# VÍ DỤ CHUYỂN ĐỔI BÁO CÁO (TRƯỚC VÀ SAU KHI CHUẨN HÓA)

Tài liệu minh họa cách chuyển đổi văn bản mang dấu vết AI sang văn phong chuẩn `vn-report-master`.

---

## VÍ DỤ 1: BÁO CÁO VẬN HÀNH HỆ THỐNG

### ❌ Văn bản vi phạm (Mùi AI đậm đặc)
> Trong bối cảnh chuyển đổi số diễn ra mạnh mẽ, việc tối ưu hóa cơ sở dữ liệu đóng vai trò vô cùng then chốt đối với doanh nghiệp. Vừa qua, đội ngũ kỹ thuật đã triển khai cụm cơ sở dữ liệu mới — một cột mốc mang tính bước ngoặt, đánh dấu sự chuyển dịch sang tự động hóa toàn diện.
>
> Hệ thống này không chỉ nâng cao tốc độ truy vấn, mà còn tái định hình cách các phòng ban xử lý dữ liệu:
> * **Hiệu năng đột phá**: Giảm thời gian chờ đợi của người dùng cuối.
> * **Độ tin cậy vững chắc**: Đảm bảo an toàn dữ liệu tuyệt đối (High Availability).
> * **Tích hợp linh hoạt**: Kết nối liền mạch với nhiều dịch vụ bên ngoài (ví dụ: cổng thanh toán, kho vận).
>
> Ngoài ra, giải pháp mới giúp tối ưu quy trình làm việc, qua đó khẳng định vị thế tiên phong của công ty. Tóm lại, hệ thống đã hoàn thành trọn vẹn 100% các mục tiêu đề ra.

### ✅ Văn bản chuẩn mực (Zero-AI + Dash-Bullet)
> Ngày 15 tháng 10, phòng Kỹ thuật đã hoàn tất việc chuyển đổi toàn bộ dữ liệu người dùng sang cụm máy chủ PostgreSQL 16.
>
> Kết quả đo lường sau hai tuần vận hành ghi nhận độ trễ truy vấn trung bình giảm từ 420 ms xuống 85 ms. Mức tiêu thụ RAM duy trì ở ngưỡng 62%, thấp hơn 18% so với phiên bản trước. Hệ thống mang lại hai cải thiện đo đạc được trên môi trường sản xuất:
> - Giảm tải CPU giờ cao điểm xuống dưới 45% khi xử lý đồng thời 1.200 kết nối;
> - Tự động hóa quy trình sao lưu định kỳ lúc 02:00 sáng hàng ngày kèm cảnh báo trạng thái qua email nội bộ.
>
> Hiện tại, 45 nhân sự vận hành đã hoàn thành hướng dẫn sử dụng giao diện quản trị mới và chuyển sang theo dõi lịch sao lưu hàng tuần.

---

## VÍ DỤ 2: LỜI MỞ ĐẦU ĐỒ ÁN KỸ THUẬT

### ❌ Văn bản vi phạm (Nhiều đoạn, mở đầu "Trong bối cảnh...", lạm dụng `()`)
> Trong bối cảnh kỷ nguyên số hóa và sự bùng nổ của các dịch vụ trực tuyến, ứng dụng web đang đối mặt với nhiều mối đe dọa an ninh mạng tinh vi (cyber threats).
>
> Các đợt tấn công không chỉ làm gián đoạn dịch vụ mà còn gây cạn kiệt tài nguyên máy chủ (CPU và RAM). Ngoài ra, hệ thống phòng thủ truyền thống (IDS) không thể ngăn chặn trực tiếp lưu lượng độc hại.
>
> Tóm lại, nhóm thực hiện đề tài nghiên cứu hệ thống phòng thủ chủ động nhằm giải quyết vấn đề trên.

### ✅ Văn bản chuẩn mực (1 đoạn duy nhất, không mở bằng "Trong...", khai báo `()` đúng 1 lần)
> Hạ tầng ứng dụng web hiện nay thường xuyên đối mặt với các đợt tấn công khai thác lỗ hổng OWASP Top 10 cùng lưu lượng quét cổng và dò mật khẩu tự động gây gián đoạn dịch vụ. Các hệ thống phát hiện xâm nhập thụ động (IDS) chỉ nhận bản sao lưu lượng nên không thể ngăn chặn kịp thời gói tin độc hại đang đi qua cổng mạng, trong khi tường lửa tầng ứng dụng tiêu tốn lượng lớn CPU và RAM trước lưu lượng tần suất cao. Nhằm khắc phục hạn chế này, đề tài xây dựng giải pháp ngăn chặn xâm nhập dựa trên luật kết hợp trung tâm giám sát an ninh thời gian thực. Hệ thống can thiệp trực tiếp gói tin tại tầng mạng nhân Linux qua Netfilter Hooks và hàng đợi NFQUEUE, sử dụng bảng băm ipset tra cứu ở độ phức tạp O(1) cùng thuật toán Aho-Corasick quét đồng thời tập chữ ký ở độ phức tạp O(N+M). Toàn bộ kịch bản kiểm thử đối kháng được thực hiện giữa máy tấn công và máy chủ phòng thủ qua địa chỉ IP thử nghiệm 203.0.113.10 nhằm đo đạc tỷ lệ chặn và độ trễ xử lý thực tế.

---

## VÍ DỤ 3: DANH SÁCH KIẾN TRÚC PHẦN MỀM

### ❌ Văn bản vi phạm (Dấu chấm tròn `•` + Nhồi `()` tiếng Anh)
> • **Tầng Xử Lý Nghiệp Vụ**: Máy chủ Backend (Node.js API) lắng nghe tại cổng 5001 (Port 5001), quản lý bằng PM2 (Production Process Manager) để đạt tính sẵn sàng cao (High Availability).
> • **Tầng Giao Diện Client**: Xây dựng theo kiến trúc ứng dụng đơn trang (Single Page Application) bằng React 18 và Vite (Vite Bundler).

### ✅ Văn bản chuẩn mực (Dấu gạch ngang `- `, dấu `;` / `.` chuẩn Việt Nam)
> - Tầng xử lý nghiệp vụ: Máy chủ backend Node.js lắng nghe nội bộ tại cổng 5001, sử dụng trình quản lý tiến trình PM2 để tự động khởi động lại khi phát sinh lỗi;
> - Tầng giao diện client: Ứng dụng đơn trang xây dựng trên React 18 và công cụ đóng gói Vite, kết nối trực tiếp với API nghiệp vụ qua giao thức HTTP.
