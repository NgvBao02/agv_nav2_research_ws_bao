# Rà soát lập luận khoa học từ VER16 đến VER17

Nhận xét của giảng viên đặt ra hai yêu cầu. Người đọc cần hiểu vì sao phương pháp có ý nghĩa và có thể kỳ vọng lợi ích gì khi áp dụng. Bản sửa lấy việc hai lần rẽ cùng sử dụng một đoạn thẳng làm điểm xuất phát. Người đọc có thể kiểm tra riêng lợi ích khi chọn đường và lợi ích khi robot thực hiện nhiệm vụ.

## Những chỗ lập luận cần bổ sung hoặc sắp xếp lại

Các nhận xét dưới đây phân biệt thiếu bước giải thích với sai sót về dữ liệu. Nhiều điều kiện đã có trong VER16 nhưng nằm sau câu cần dùng chúng.

| Vị trí trong VER16 | Điều người đọc còn phải tự suy ra | Cách xử lý trong VER17 |
|---|---|---|
| Tóm tắt | Mẫu số của tỷ lệ xung đột có thể bị hiểu là số nhiệm vụ. | Gọi rõ đơn vị là cặp phương án tại hai góc. Nêu số lượt của từng phương pháp và số cặp hoàn thành bên cạnh kết quả thực thi. |
| I, đoạn 2 và II-E | Cùng ví dụ R01 xuất hiện hai lần trước khi có bản đồ, quy ước lượt lặp và cấu hình. | I mô tả hai lần rẽ. II đặt điều kiện tổng quát. III-B trình bày một ví dụ sau Hình 5 và phân biệt đường ở thí nghiệm lặp với dữ liệu khảo sát. |
| I-B đến I-C | Việc nối trơn ở một góc chưa giải thích vì sao phải chọn thao tác ở nhiều góc. | Tách điều kiện tại mối nối khỏi chiều dài dọc cạnh. Giải thích hai cách sử dụng đoạn thẳng khi rẽ theo cung hoặc dừng và quay. |
| I-D đến I-E | Đóng góp của khâu lựa chọn dễ lẫn với hiệu quả toàn quy trình. | RQ1 xét đồ thị. RQ2 và RQ3 xét nhiệm vụ trong vòng kín. Phần IV trả lời theo thứ tự đó. |
| II-A | Chưa rõ đỉnh nào được dùng để đo cạnh trong (1) khi đường gốc có nhiều điểm. | Đưa tiền xử lý lên trước khi đánh số đỉnh, giải thích chiều dài cắt trên từng cạnh và đoạn dự phòng. |
| II-B | Việc đặt sáu điểm điều khiển dễ bị xem là một lựa chọn hình thức. | Xuất phát từ các điều kiện vị trí, tiếp tuyến và đạo hàm bậc hai ở mỗi đầu. Nêu điều kiện đạo hàm khác không bên trong trước khi tính độ cong. |
| II-B, III-D | Một chỉ số độ cong nhỏ có thể bị hiểu là mọi đoạn đều ít uốn hơn. | Giải thích vai trò cực đại và tích phân. Trên R03, PSTMO có cực đại cao hơn Simple nhưng tích phân thấp hơn. |
| II-C | Điều kiện G² chưa trả lời liệu hai bánh có thể đi tiến. | Dẫn từ khả năng đảo chiều bánh đến (5), (6), rồi xét hình bao và độ phân giải lấy mẫu. |
| II-D | So sánh riêng thời gian đi trên hai cung có thể bỏ sót phần thẳng khác nhau. | Dùng chung hai mốc, cùng vận tốc biên. Diễn giải riêng các pha đi vào, quay và đi ra trong (9)–(11). |
| II-D | Chưa rõ vai trò riêng của sàng lọc theo thời gian và xếp hạng bằng chi phí. | (12) quyết định khi nào tiếp tục xét các đường cong. (13) xếp hạng theo ba tỷ số. Giải thích trọng số kinh nghiệm và trường hợp chỉ có thể quay. |
| II-E | Quy tắc giữ một tiền tố cho mỗi trạng thái cần một lý do. | Hai chuỗi cùng kết thúc ở một trạng thái để lại cùng chiều dài cho góc sau. Dùng tính chất này để dẫn đến (14), nêu giới hạn của đồ thị sau sàng lọc và bước kiểm tra cuối. |
| III-A | Một lệnh điều hướng thành công có thể vẫn vượt dung sai đánh giá. | Tách ngưỡng Nav2 khỏi sai số cuối đo trong Gazebo. Tách ba lần đọc khỏi ba mẫu mới có dấu thời gian tăng. |
| III-B đến III-F | Nhìn trung bình theo tuyến dễ che khuất khác biệt giữa các đường. | Đối chiếu từng bộ lập kế hoạch. Ở R02, thời gian trung bình của PSTMO thấp hơn Simple nhưng chỉ hai trong năm đầu vào có thời gian ngắn hơn. |
| III-D, III-E, III-G | Trung bình trên các lượt hoàn thành riêng có thể sử dụng hai tập đường khác nhau. | Nêu mẫu số tại bảng và so sánh ghép cặp. Giữ sai số vượt ngưỡng của PSTMO trên R03 và của đường gốc trên R04. |
| III-G | Đợt Simple có bốn nhóm Theta* khác đường. Một trung bình gộp sẽ che mất sự đảo chiều về thời gian. | Tách 100 cặp ở 21 nhóm khỏi 19 cặp ở bốn nhóm mới. Giữ trường hợp thiếu bản đồ trước khi làm trơn. |
| III-H | Các quy tắc chọn, phép vét cạn và việc loại quay xuất hiện sát các con số. | Giới thiệu điều kiện được thay đổi và cách đo trước mỗi phép thử. Tách số lần xét hình dạng, số cặp trạng thái và số chuỗi. |
| III-H | Chi phí nhỏ hơn có thể bị suy rộng thành RMSE nhỏ hơn. | Đặt kết quả 17 cặp bên cạnh sáu cặp khác tọa độ và phép phân tích độ nhạy trên 23 cặp. Hướng chênh lệch RMSE thay đổi. |
| III-H, III-I | So sánh thời gian trên các cặp hoàn thành có thể che khuất nhiệm vụ bị gián đoạn. | Giữ 118 cặp cho chênh lệch có điều kiện và đủ 125 cặp cho tỷ lệ hoàn thành. Hình 18 đặt bảy lượt chưa hoàn thành trong phân bố của 250 lượt. |
| IV | Lợi ích khi chuyển lối chưa gắn với điều kiện sử dụng. | Nêu 18/25 nhóm cùng giảm thời gian và RMSE, trong đó 11 nhóm có khoảng hở tham chiếu nhỏ hơn. Đặt kết quả cạnh dung sai giao nhận và chi phí phục hồi chưa đo. |

## Kiểm tra riêng ví dụ cạnh chung

Hai đoạn cắt 0,800 m trên cạnh dài 0,860 m chồng lấn hình học 0,740 m. Nếu phải giữ 0,050 m thẳng, phần có thể dùng là 0,810 m. Khi đó tổng chiều dài cắt vượt mức cho phép 0,790 m. Hai con số trả lời hai câu hỏi khác nhau. Nếu giữ 0,800 m ở đầu thứ nhất thì còn 0,010 m cho đầu kia, dưới ngưỡng 0,020 m. Hai phần 0,405 m để lại đúng 0,050 m. Ví dụ này minh họa điều kiện ghép. Cả chia đều lẫn DP đều có thể thỏa mãn điều kiện này.

## Mười lượt tự rà soát theo tiêu chí riêng

| Lượt | Phép đọc và kết quả |
|---|---|
| 1. Mạch chính | Đọc theo trật tự vấn đề, mô hình, bằng chứng và ứng dụng. Bỏ ví dụ lặp giữa I và II. |
| 2. Tiền đề | Dò lần xuất hiện đầu của tên tuyến, phương pháp so sánh và tham số. Các mã R01–R05 bắt đầu ở III-A. |
| 3. Câu văn | Kiểm tra tác nhân, hành động và đối tượng. Tách việc thuật toán tìm thấy đường khỏi việc robot đến đích. Các câu tiêu biểu nằm trong báo cáo 02. |
| 4. Ký hiệu | Đối chiếu công thức với tiêu đề và chú thích bảng. Sửa tám ô tiêu đề để tách bốn trường hợp trùng ký hiệu. |
| 5. Công thức | Đọc phần dẫn và hệ quả của (1)–(16). Đối chiếu từng đối tượng toán Word với VER16. |
| 6. Hình và bảng | Dò lời dẫn của 18 hình và 23 bảng. Xem bố cục hai cột, các vùng phóng to, tiêu đề bảng và chú thích trên PDF. |
| 7. Câu hỏi nghiên cứu | Đối chiếu RQ1 với III-H.1–4, RQ2 với III-B–H, RQ3 với III-G–I và ba đoạn kết luận. |
| 8. Lặp ý và giọng văn | Gom quy tắc đo về III-A, thay lời nhắc người đọc bằng lý do chọn mẫu hoặc giới hạn của phép đo. |
| 9. Phản biện kỹ thuật | Xét trường hợp chia đều cũng tìm được 25 đường, ngưỡng thời gian ít tác động, 8 bản ghi thiếu thông tin, chênh lệch đổi dấu và 5 lần kết thúc xa đích. |
| 10. Đọc độc lập | Theo văn bản từ tình huống chuyển lối đến cách tính 0,405 m, đọc bảng theo chú thích rồi lần lại mẫu số 118. Làm rõ vai trò của RPP, đường đại diện và hai nhóm thử nghiệm. Đối chiếu mô tả hướng tiếp cận của R03 và R04 với Hình 4. |

Đây là các lượt tự kiểm tra biên tập trên cùng bản thảo. Chưa có đánh giá của một người đọc độc lập bên ngoài nhóm nghiên cứu.
