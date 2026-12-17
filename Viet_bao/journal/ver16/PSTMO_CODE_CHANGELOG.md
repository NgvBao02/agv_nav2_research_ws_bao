# Thay đổi mã nguồn VER16

Mốc gốc là ef21273. Xem các vị trí, mức độ và tác động trong [kiểm toán](PSTMO_SOURCE_CODE_AUDIT.md).

## A · Chín nhóm lỗi

| Nhóm | Tệp sửa | Hành vi mới |
|---|---|---|
| A1 | path_optimization.cpp | Đồ thị không lớp chỉ hợp lệ khi không có cạnh và dự phòng thừa |
| A2 | quintic_transition.cpp, time_parameterization.cpp, adaptive_pivot_g2_smoother.cpp, footprint_safety.cpp | Chặn trước khi ép số bước sang int. Từ chối khi cần hơn 262.144 khoảng trong một phép chia hoặc tinh chỉnh vượt ngân sách |
| A3 | time_parameterization.cpp | Δt hữu hạn dương cho đoạn dài dương, loại trường hợp không thể di chuyển |
| A4 | cùng tệp | Tách chiều dài đúng bằng 0 khỏi quãng cực nhỏ. Hai tốc độ biên bằng nhau được phép ở độ dài 0 |
| A5 | cùng tệp và plugin | Chặn quay theo cả tốc độ góc và bánh |
| A6 | time_parameterization.cpp | Chỉ nhận phần cắt và cửa sổ hữu hạn dương |
| A7 | plugin và footprint_safety.cpp | Loại tọa độ không hữu hạn, quaternion đích ngoài mô hình phẳng hoặc không đơn vị, kiểm tra miền lưới trước chuyển chỉ số |
| A8 | execution_trial.py | Dùng ba dấu thời gian ground truth mới, tăng nghiêm ngặt sau tác vụ. Ghi trường settling_protocol |
| A9 | execution_trial.py | Không cho metrics của đường đã lọc ghi đè sai số đích của mẫu thật |

## B · Chất lượng phần mềm

Thêm test biên, đối chiếu độc lập bằng vét cạn, log giao thức dừng, kiểm tra nguồn và trình xây dựng tách biệt. Sửa chú thích API hình bao nhận từ bên ngoài. Dùng cùng kiểm tra số bước cho nội suy chuyển tiếp và kiểm tra đường ghép. Giữ nguyên tham số mặc định, giới hạn lỗi, định nghĩa chi phí và thứ tự chọn trạng thái. Bằng chứng tương đương giới hạn ở 350 phép phát lại hình học. A8 thay đổi phép đo và A9 thay đổi chỉ số nên không thuộc tuyên bố tương đương.

## C · Biến thể nghiên cứu

[Trình phát lại](scripts/replay.py) chỉ biên dịch bản sao tạm. [Overlay thử nghiệm](scripts/pilot_overlay.py) đưa bộ chọn vào plugin riêng để chạy vòng kín. Biến môi trường PSTMO_V16_SELECTOR chỉ hoạt động trong overlay này. Không thay plugin mặc định bằng biến thể. Mọi khác biệt của bộ chọn, ngưỡng và thành phần điểm được báo riêng trong [thí nghiệm tách thành phần](ABLATION_STUDY_REPORT.md).
