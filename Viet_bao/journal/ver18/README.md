# PSTMO · Journal VER18

**Hậu xử lý đường đi có xét tính khả thi chuyển động cho robot vi sai trong môi trường kho**

[Bản Word để biên tập](PSTMO_JOURNAL_VER18_FULL_MANUSCRIPT.docx) · [Bản PDF 22 trang](PSTMO_JOURNAL_VER18_FULL_MANUSCRIPT.pdf)

VER18 được biên tập trực tiếp từ [Word VER17](../ver17/README.md). Bản Word trong thư mục này là nguồn cho các lần sửa VER18. Bản PDF được xuất bằng LibreOffice với [cấu hình phông chữ của journal](../ver12/render_fonts.conf). Khi sửa văn bản, xuất lại PDF và kiểm tra vị trí ngắt cột ở phần tài liệu tham khảo.

## Mạch trình bày

| Vị trí | Nội dung đã làm rõ |
|---|---|
| Tóm tắt và I | Khoảng cách giữa hai vị trí chuyển hướng quyết định phần đường có thể dùng chung. Robot là chủ thể thực hiện nhiệm vụ. Các phép đếm chi tiết được trình bày ở phần thực nghiệm. |
| II-A đến II-C | Giới thiệu đi qua đỉnh và quay tại chỗ trước khi quy ước chiều dài cắt bằng không. Phân biệt độ cong ở điểm nối G² với độ cong trong đoạn và điều kiện đảo chiều bánh. |
| II-D, II-E, III-A | Phân biệt dự đoán thời gian, phương án được chọn, dãy tư thế gửi cho RPP và chuyển động của robot trong Gazebo. |
| III-B đến III-F | R01 minh họa cạnh chung. R02 đối chiếu thời gian với sai số bám. R03 phân tích ảnh hưởng của tập lượt hoàn thành. R04 so sánh độ chính xác trên từng đầu vào. R05 tách thời lượng hậu xử lý khỏi thời gian thực thi. |
| III-H.3, III-H.6 và IV | Đối chiếu vai trò của phương án quay khi ghép đường với vị trí xảy ra đợt xoay. Đề xuất kiểm chứng cơ chế phối hợp giữa bộ hậu xử lý và bộ điều khiển. |

## Đối chiếu riêng thao tác quay

Trong [thí nghiệm lặp chính](../../../results/pstmo_journal_repeatability_20261011/README.md), chỉ đường R04 do NavFn A* tạo ra có dấu quay khi dùng PSTMO. Mỗi lần lặp có hai dấu quay và hai đợt xoay theo ngưỡng cơ sở. Cả năm lần lặp dùng cùng đường gốc. Mười dấu tương ứng với hai vị trí lặp lại năm lần.

- Dấu quay trên đường tham chiếu được nhận diện khi hai tư thế liên tiếp cách nhau tối đa 0,0001 m và lệch hướng ít nhất 5°.
- Một đợt xoay được nhận diện khi trị tuyệt đối của vận tốc tịnh tiến không quá 0,01 m/s và của vận tốc góc ít nhất 0,10 rad/s trong cùng khoảng liên tục dài ít nhất 0,30 s.
- Để khớp một dấu quay, ít nhất một mẫu vị trí trong đợt xoay phải cách dấu đó không quá 0,15 m. Kết quả là 0/10 dấu khớp. Không có dấu khớp trong cả 17 cấu hình ngưỡng đã khảo sát.
- Kết quả xác định sự khác biệt về vị trí theo tiêu chí đo trên một đầu vào. Các chuyển động xoay chậm hoặc còn dịch chuyển có thể nằm ngoài tiêu chí này. Dữ liệu chưa xác định nguyên nhân và chưa đủ để suy rộng sang các đường khác.

Đã đối chiếu mã băm SHA-256 của năm bản ghi gốc với [bảng dữ liệu VER16](../ver16/evidence/archive.csv), sau đó kiểm tra lại các trường `marks`, `spin_i` và `matched_i` bằng dãy tư thế tham chiếu và trạng thái Gazebo. Quy tắc nhận diện nằm trong [giao thức đo](../ver16/protocol.json) và [mã xử lý](../ver16/scripts/validate.py). Xem thêm [kết quả thống kê](../ver16/evidence/statistics.json), [phân tích chuyển động](../ver16/STATISTICAL_ANALYSIS_REPORT.md) và [thử nghiệm loại phương án quay](../ver16/ABLATION_STUDY_REPORT.md).

## Kiểm tra tính toàn vẹn

Giữ nguyên tên bài, bố cục hai cột, bốn phần chính, 18 nhóm hình Word, 23 bảng với 696 ô, 16 công thức đánh số và 54 tài liệu tham khảo của VER17. Không thay đổi mã nguồn, tham số hoặc dữ liệu. Không chạy thêm mô phỏng. Tiếp tục phân biệt ba lần đọc trong khảo sát và thí nghiệm lặp chính với ba mẫu mới trong thử nghiệm thay quy tắc chọn chuỗi theo [hồ sơ tái lập](../ver16/EXPERIMENT_REPRODUCIBILITY.md).
