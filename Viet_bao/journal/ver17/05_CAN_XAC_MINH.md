# Những vấn đề khoa học cần xác minh thêm

Các mục dưới đây là câu hỏi mở và gợi ý thiết kế kiểm chứng. VER17 chỉ sử dụng các phép đo đã lưu. Không có phép chạy mới nào trong đợt biên tập.

## Những vấn đề ảnh hưởng trực tiếp đến cách hiểu kết quả

| Câu hỏi | Bằng chứng hiện có và giới hạn | Phép kiểm chứng còn cần |
|---|---|---|
| Kết quả chính có bền vững với quy tắc xác nhận dừng mới? | Khảo sát và thí nghiệm chính dùng ba lần đọc. Một mẫu có thể được đọc nhiều lần. Bản ghi kết thúc sớm nên thiếu dữ liệu để tính lại đầy đủ thời gian theo ba mẫu mới. | Lặp toàn bộ so sánh với dấu thời gian tăng nghiêm ngặt, lưu cả chuỗi sau khi tác vụ kết thúc và báo riêng thời gian chờ. |
| Riêng DP có cải thiện khả năng bám đường? | So với chia đều, chênh lệch RMSE là −0,043 mm trên 17 cặp đủ thông tin, +2,030 mm trên sáu cặp khác tọa độ và +0,422 mm khi mở rộng thành 23 cặp. Tám bản ghi thiếu mã băm cấu hình. | Lặp theo từng đầu vào, đổi thứ tự thử, ghi cấu hình và toàn bộ tư thế. So sánh riêng nhóm thay đổi đường với biến thiên khi phát lại cùng một đường. |
| Dấu quay có tạo ra chuyển động quay đúng vị trí? | Mười dấu trên một đầu vào lặp năm lần chưa trùng với đợt xoay theo tiêu chí đã dùng. RPP quyết định lệnh từ trạng thái robot. | Đồng bộ tư thế tham chiếu, quỹ đạo, lệnh và trạng thái của bộ điều khiển. Phân tích độ nhạy theo bán kính, vận tốc và thời lượng nhận diện. |
| Khoảng hở thực tế thay đổi thế nào? | Mức giảm 35,161 mm đo trên đường tham chiếu, với hình bao danh nghĩa và bản đồ tĩnh. Phép kiểm tra hình bao có bước lấy mẫu hữu hạn. | Tính khoảng hở từ tư thế thực thi đồng bộ, kiểm tra phần diện tích quét qua giữa hai mẫu và đối chiếu sai số bản đồ, định vị, hình bao trước khi áp dụng trong kho. |
| Vì sao có năm lượt trên R05 kết thúc khi robot còn xa đích? | Cả hai phương pháp đều có trường hợp này. Sai số cuối chỉ xác định khoảng cách còn lại. | Đối chiếu theo thời gian các lệnh, trạng thái điều hướng, tình trạng cảm biến và nhật ký hệ thống. Đo thời gian phục hồi và thực hiện lại trên toàn bộ nhiệm vụ. |
| Tỷ lệ hoàn thành có khác biệt thực tế hay tương đương? | Có bảy cặp bất đồng trong 125 cặp. Giá trị p = 1,0 của kiểm định McNemar chưa xác lập tương đương. | Xác định mức chênh lệch có ý nghĩa vận hành trước khi thử và ước lượng cỡ mẫu trên các nhiệm vụ độc lập. |
| So sánh với Simple có ổn định qua các đợt thu? | Hai tập có 100 và 19 cặp hoàn thành cho chiều thay đổi thời gian khác nhau. Một lượt PSTMO thiếu bản đồ chi phí trước khi tạo đường. | Thử xen kẽ các phương pháp trong cùng đợt trên cùng đường, cùng cấu hình và một giao thức dừng. Ghi riêng lỗi hạ tầng và lỗi khi đang di chuyển. |

## Phạm vi thuật toán và khả năng triển khai

| Câu hỏi | Lý do chưa xác định và phép kiểm chứng tiếp theo |
|---|---|
| Giá trị của bước so sánh thời gian đến đâu? | Cả 260 phương án đại diện đều qua sàng lọc ở cấu hình gốc. Hạ ngưỡng xuống 0 s không đổi chuỗi, tăng lên 0,5 s đổi ba đường. Cần khảo sát thêm các tình huống hai thao tác có thời gian gần nhau và đối chiếu thời gian dự đoán với chuyển động quan sát giữa cùng hai mốc. |
| Tập chiều dài cắt, hệ số hình dạng và trọng số có đủ cho các bố trí kệ khác? | Vét cạn chỉ kiểm tra những trạng thái đã sinh. Cần kiểm tra độ nhạy trên tập hiệu chỉnh riêng, cố định tham số rồi đánh giá trên bản đồ giữ lại. Theo dõi cả trường hợp đường ghép bị loại ở bước kiểm tra cuối. |
| Lựa chọn đối chứng ảnh hưởng tới độ lớn chênh lệch ra sao? | Cấu hình Constrained không phạt trực tiếp độ cong và độ lệch khỏi đường gốc. RPP dùng một cấu hình cụ thể. Cần so sánh với ngân sách hiệu chỉnh tương đương và kiểm tra tương tác với bộ điều khiển. |
| Tốc độ bánh suy từ chuyển động thân xe sát với tốc độ bánh thực đến mức nào? | Khoảng cách hình học 0,2548 m khác khoảng cách hiệu dụng 0,2834 m. Cần đối chiếu tốc độ từng bánh và trượt với trạng thái thân xe, nhất là khi quay hoặc đổi chiều. |
| Hậu xử lý có đáp ứng chu kỳ cập nhật trên máy đích? | Thời lượng tác vụ tính theo đồng hồ mô phỏng. Cần đo riêng thời gian CPU, thời gian thực trôi qua và các phân vị độ trễ dưới tải khi lập lại đường. |
| Các chênh lệch có khái quát sang nhiệm vụ mới? | 25 nhóm cùng dùng một bản đồ và chia sẻ tuyến hoặc bộ lập kế hoạch. Cần thêm bản đồ, hướng vào đích, tải trọng và robot thực. Khi có đủ bản đồ, ước lượng biến thiên theo từng cấp thay vì xem mỗi lần lặp là một đầu vào mới. |

## Hồ sơ đối chiếu trong VER16

- [Thiết kế và giao thức đo](../ver16/EXPERIMENT_REPRODUCIBILITY.md) và [quy ước tính chỉ số](../ver16/protocol.json).
- [Đối chứng thành phần và độ nhạy](../ver16/ABLATION_STUDY_REPORT.md) và [phân tích thống kê](../ver16/STATISTICAL_ANALYSIS_REPORT.md).
- [Xác minh dữ liệu lịch sử](../ver16/DATA_VALIDATION_REPORT.md) và [hành vi mã nguồn](../ver16/PSTMO_SOURCE_CODE_AUDIT.md).
