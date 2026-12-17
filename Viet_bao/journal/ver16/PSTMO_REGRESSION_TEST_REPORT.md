# Kiểm thử hồi quy VER16

So sánh ef21273 với phần sửa ở 5c114e9. Cùng bộ kiểm tra mới được áp vào hai cây nguồn. Đường dẫn lệnh và điều kiện chạy trong [hướng dẫn](EXPERIMENT_REPRODUCIBILITY.md). Không cộng số phép kiểm giữa các hàng vì có chạy lặp.

| Phép thử | Trước sửa | Sau sửa |
|---|---|---|
| Lõi C++ có UBSan, ép kiểu float, chia 0 | [71/77 đạt](evidence/pre.txt), sáu test hỏng. Có ép số bước vượt miền int và phép chia 0 | [77/77 đạt](evidence/post.txt), không có báo lỗi sanitizer trong bộ này |
| Giao thức dừng, callback lặp rồi xe lại di chuyển | [Dừng ở 0, 1, 1](evidence/pybefore.txt) | [44/44 test Python](evidence/pyafter.txt), bao gồm ca phải đọc đến 0, 1, 1, 2, 3, 4, 5 |
| Điểm NaN giữa đường và quaternion đích toàn 0 | Plugin nhận cả hai | [Loại cả hai](evidence/invalid_poses.json), phân biệt lỗi vị trí và hướng |
| Phát lại 25 đường × 14 cấu hình | Đối chiếu đầu ra của hai cây biên dịch riêng | [350 trường hợp trùng](evidence/ablation.json) sau khi loại thông tin thời gian tính toán |
| Ba package, build và test tách biệt | Không có lần colcon gốc tương đương đã lưu | [244 mục](evidence/colcon.txt), 0 lỗi, 0 hỏng, 34 bỏ qua. Chạy pytest riêng để xác nhận thu đủ test Python |

## Phạm vi

- A1–A6 kiểm tra cấu trúc đồ thị, số bước, vận tốc biên, đoạn suy biến, giới hạn bánh khi quay và miền cửa sổ. So sánh DP với vét cạn trên đồ thị tổng hợp và đồ thị lưu. Dùng [báo cáo tách thành phần](ABLATION_STUDY_REPORT.md) để đối chiếu mẫu số. Kiểm tra hội tụ năng lượng ở [geometry.json](evidence/geometry.json).
- A7 có cả test helper và phép chèn đầu vào sai khi phát lại plugin. A8 dùng callback giả lập và kiểm tra mẫu cuối ở thí nghiệm vòng kín mới. A9 đối chiếu trực tiếp sai số từ tọa độ cuối của 375 trace, gồm 298 trường cũ bị ghi đè. Các lượt v2 có trace được so tự động với sai số đích lưu. Xem [đối chiếu](DATA_VALIDATION_REPORT.md).
- 34 mục bỏ qua liên quan cơ chế tự bỏ cppcheck của ament với bản 2.13.0. Chạy [cppcheck riêng](scripts/check_cpp.sh) có nạp googletest. [Cảnh báo](evidence/cppcheck.txt) ở path_optimization.cpp dòng 169 là so thứ tự khi hòa điểm. Vòng lặp chặn index bằng kích thước mảng chi phí, mảng số lần quay cùng kích thước. Điều kiện index < selected không dùng để bảo vệ truy cập mảng. Chưa có bằng chứng vượt biên ở đây.
- Ca từ chối giả lập chỉ kiểm tra cơ chế thoát của plugin. Không tính là va chạm tự nhiên. Kiểm tra số học không bao phủ mọi số thực, mọi lịch callback, mọi bản đồ động hay thiết bị thật. Không suy ra v1 và v2 có thời gian thực thi bằng nhau từ phát lại hình học.
