# Đánh giá các hướng cải tiến PSTMO

## Kết luận thiết kế

Giữ phương pháp chính và bộ trọng số cũ. Bằng chứng xác nhận DP giải đúng mục tiêu đã định và so sánh được việc phân bổ giữa các góc. Chưa đủ bằng chứng thay hàm chi phí, ngưỡng hay chiến lược quay trong chính sách mặc định. Các biến thể chỉ tồn tại trong [phát lại](scripts/replay.py), [bộ chọn C++](scripts/replay.cpp) và [overlay tạm](scripts/pilot_overlay.py). Đồ thị cơ sở có 25 đường, 141 đỉnh trong, 401 trạng thái, gồm 260 chuyển tiếp, 138 lựa chọn quay và ba điểm đi qua. Điều kiện va chạm, tham số hóa và kiểm tra cuối giữ nguyên khi đổi bộ chọn.

## Kết quả định lượng

| Câu hỏi | Biến thay đổi độc lập | Quan sát | Hệ quả |
|---|---|---|---|
| Cần tối ưu chuỗi ở đâu? | Chia đều hoặc tham lam thay DP | Chia đều hoàn tất 25, tham lam hoàn tất 4. DP giảm tổng điểm 4,81% so với chia đều | Nêu rõ khả năng tạo chuỗi và chất lượng chuỗi là hai đại lượng khác nhau |
| Có thể bỏ quay? | Gán vô cùng cho trạng thái quay có chủ đích | Mất R04/NavFnAStar. 24 nghiệm khác không đổi | Giữ quyền quay ở đỉnh. Tách chỉ thị tham chiếu khỏi chuyển động thực |
| Nên giảm giá quay? | Nhân chi phí quay với 0,5 | Số dấu từ 2 lên 37, thay 20 đường | Phạt quay chi phối trực tiếp loại thao tác. Điểm tổng ở thang mới không chứng minh nhanh hơn |
| Ngưỡng δ có hoạt động? | 0, 0,5 và 1 s so với 0,15 s | Thay lần lượt 0, 3 và 18 đường. Ở 1 s có 49 dấu quay | 0,15 s không phân biệt thêm trên bộ này, tránh khẳng định tối ưu |
| Khoảng S có hoạt động? | 0 hoặc 0,5 s so với 10 s | Thay 25 và 22 đường, số dấu lên 102 và 74 | Chỉ giữ ứng viên nhanh nhất dễ làm mất chiều dài có thể phối hợp |
| Thành phần nào quyết định? | Lần lượt đặt một trọng số bằng 0, chuẩn hóa các trọng số còn lại | Bỏ E thay một đường. Bỏ chi phí bản đồ hoặc tốc độ góc không đổi chuỗi | Không suy ra vô dụng vì sàng lọc, chọn α và hình bao vẫn còn |
| Đệm hình bao có ảnh hưởng? | Thay hình bao 0,46 × 0,36 bằng 0,44 × 0,34 m | Không đổi lựa chọn, tổng điểm thay từ 50,104 thành 49,652 | Đệm có thể ảnh hưởng giá trị rủi ro dù đường giữ nguyên |
| Nếu đường ghép bị loại? | Chỉ chèn từ chối sau các kiểm tra nguyên bản | Trên ca giả lập R01/Smac2D, thuật toán dừng sau một lần kiểm dù lựa chọn chia đều còn hợp lệ | Cần tìm tiếp chuỗi khác nếu muốn giải bài toán có cả kiểm tra đầu ra |

Điểm thành phần trung bình đã nhân trọng số trên 260 trạng thái là 0,09335 cho bản đồ, 0,03223 cho tốc độ góc và 0,19131 cho độ cong. Độ lệch chuẩn tương ứng 0,04486, 0,02070 và 0,13504. Có 16 giá trị rủi ro bão hòa. Hệ số 0,75 không đồng nghĩa độ cong quyết định 75% thay đổi chuỗi. Cùng E còn tham gia chọn α, và nhiều cạnh đã bị loại vì thiếu chiều dài trước khi so điểm. [Số liệu đầy đủ](evidence/ablation.json) và [đồ thị từng đầu vào](evidence/graphs.json) cho phép kiểm tra lại.

## Thứ tự ưu tiên nghiên cứu

1. Khi kiểm tra cuối từ chối, ghi lý do và vị trí mối nối. Nếu chứng minh được sai ở một cặp cục bộ, cấm đúng cạnh rồi chạy lại DP. Nếu lỗi phụ thuộc toàn chuỗi, duyệt theo thứ tự tăng chi phí với ngân sách kiểm tra và thời gian rõ ràng. Chỉ cấm một cạnh trong trường hợp thứ hai có thể xóa nghiệm tốt. Chưa đưa cơ chế tìm tiếp vào plugin. Đã kiểm tra phép chèn lỗi, chưa có ca tự nhiên để đánh giá lợi ích.
2. Đo khoảng hở thực thi với bản đồ và trạng thái đồng bộ. Thử ràng buộc khoảng hở tối thiểu theo yêu cầu vận hành trước khi đổi trọng số ρc. Giá trị phụ thuộc hình bao, sai số định vị và vật cản. Không có ngưỡng an toàn kho thực nào được suy ra từ những số đo này.
3. Trên tập phát triển khác, thay riêng lưới chiều dài hoặc lưới α, đo số đánh giá, tỷ lệ mất nghiệm và mức giảm J ở cùng cấu hình chuẩn. Kiểm tra giả thuyết thiên lệch do dùng E hai lần bằng cách giữ nhiều hình dạng ở mỗi d. Sau đó mới xét thêm vận tốc biên vào trạng thái nếu mục tiêu được mở rộng sang thời gian toàn tuyến. Đây là các đề xuất chưa chạy.
4. Thiết kế đối chứng với ngân sách tinh chỉnh ngang nhau, xoay thứ tự chạy theo khối và dùng tập bản đồ đánh giá tách biệt. Đo wall time, CPU, phần trăm chu kỳ trễ, hồi phục và tỷ lệ nhiệm vụ hoàn tất. Chỉ điều chỉnh quy tắc quay sau khi xác nhận bộ điều khiển thực thi được yêu cầu tại các dấu quay.

Không chọn giá trị tốt nhất trên 25 đầu vào để báo như kết quả ngoài mẫu. Thí nghiệm bổ sung được phân loại là thăm dò trong [báo cáo tách đóng góp](ABLATION_STUDY_REPORT.md).
