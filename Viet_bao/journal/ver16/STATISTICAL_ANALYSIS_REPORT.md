# Phân tích ghép cặp và biến thiên theo thời gian

## Đại lượng cần ước lượng

So sánh lịch sử dùng 125 cặp PSTMO (P) và Constrained (C). Khóa là tuyến, planner và lần lặp. Kiểm tra duy nhất một lượt mỗi bên, cấu hình và hash XY của đường gốc. 25 nhóm tuyến–planner, mỗi nhóm lặp 5 lần nhưng chỉ một đầu vào hình học. Mỗi nhóm còn ít nhất một cặp cùng đạt. Trung bình **hiệu từng cặp trong nhóm** trước khi lấy trung bình đều 25 nhóm. Trung bình riêng trên mọi lượt đạt của từng bên có thể khác giá trị biên trên cặp cùng đạt. Ví dụ cột trung bình tại README dữ liệu lặp dùng mẫu số khác. Mức phần trăm dưới đây lấy chênh lệch chia trung bình C theo đúng 25 nhóm.

| Chỉ số | P | C | Hiệu P − C | Khoảng 95% | p hai phía | p Holm |
|---|---:|---:|---:|---:|---:|---:|
| T, s | 44,380 | 47,237 | −2,857 | [−3,716 đến −2,039] | 5,96 × 10⁻⁷ | 1,19 × 10⁻⁶ |
| RMSE, mm | 22,710 | 25,695 | −2,985 | [−4,487 đến −1,506] | 4,89 × 10⁻⁴ | 4,89 × 10⁻⁴ |
| Eκ,exec, m⁻¹ | 2,193 | 3,231 | −1,038 | [−1,332 đến −0,767] | 1,79 × 10⁻⁷ | 5,36 × 10⁻⁷ |

Giảm T 6,05%, RMSE 11,62%. T giảm ở 24 nhóm, RMSE giảm ở 19, cùng giảm ở 18. Trong 18 nhóm này, c giảm 11, tăng 5, không đổi 2. Sáu nhóm giảm T nhưng tăng RMSE và một nhóm theo chiều ngược lại. Bỏ lần lượt từng tuyến, hiệu T còn từ −3,109 tới −2,613 s, RMSE từ −3,845 tới −2,478 mm, Eκ,exec từ −1,116 tới −0,928 m⁻¹. Đây là kiểm tra độ nhạy theo tuyến trong cùng bản đồ.

**Suy luận.** Bootstrap phân vị 20.000 lần lấy lại nguyên nhóm, seed 20261011 cộng chỉ số metric bắt đầu ở 0 theo METRICS. Sai số cuối mới dùng lại seed cũ. Kiểm tra Wilcoxon hạng có dấu hai phía với ngưỡng loại 10⁻¹². Ba chỉ số chính không có hiệu 0 hoặc trùng hạng. Phép đếm độc lập các tổng hạng từ 2²⁵ cách đổi dấu bằng truy hồi số nguyên cho cùng p. Holm trên ba p theo thứ tự tăng, hệ số 3, 2, 1 và cực đại tích lũy. Các khoảng tin cậy chỉ ứng với từng chỉ số. Kiểm định hạng dựa trên tính đối xứng của hiệu dưới giả thuyết không, không trực tiếp kiểm định kỳ vọng. Cùng tuyến, cùng planner và cùng bản đồ tạo phụ thuộc chéo dù đã gom nhóm. Khoảng và p mô tả độ ổn định có điều kiện theo thiết kế này. Không suy rộng 25 khối thành 25 kho độc lập.

| Kết quả ghép | C đạt | C không đạt |
|---|---:|---:|
| P đạt | 118 | 3 |
| P không đạt | 4 | 0 |

P đạt 121/125 và C đạt 122/125. McNemar nhị thức chính xác hai phía trên 3 và 4 cặp bất đồng cho p = 1. Số bất đồng ít và có phụ thuộc trong nhóm. Chưa chứng minh tương đương. Bốn trường hợp sát ngưỡng tính cả hai tập, năm trường hợp kết thúc xa đích trong tập lặp. Giữ tất cả trong mẫu số hoàn thành. Loại khỏi chênh lệch liên tục nếu một bên không đạt. Tác động lên chi phí một nhiệm vụ có phục hồi chưa xác định được.

## Phân rã mô tả ngoài ba chỉ số chính

Định nghĩa thăm dò đóng băng tại [protocol.json](protocol.json) ở 14eaf5b trước khi trích các đại lượng này, sau khi đã biết kết quả VER15. Không phải đăng ký trước một nghiên cứu độc lập. Giữ vận tốc đầu khoảng tới mẫu kế tiếp, không kéo dài sau trace. Dùng |v| vì mục tiêu là mức tốc độ tịnh tiến. Các hàng phân dải tốc độ rời nhau. Chỉ số quay có thể giao với từng dải.

| Đại lượng bình quân trên cặp cùng đạt | P | C | Hiệu |
|---|---:|---:|---:|
| Tác vụ điều khiển, s | 43,430 | 46,137 | −2,706 |
| Chờ sau tác vụ, s | 0,950 | 1,100 | −0,151 |
| Dài trace, s | 44,357 | 47,217 | −2,859 |
| Gần đứng yên, ≤0,01 m/s, s | 3,611 | 3,870 | −0,259 |
| Chậm, trên 0,01 và dưới 0,10 m/s, s | 8,762 | 9,728 | −0,967 |
| Trung gian, từ 0,10 đến dưới 0,25 m/s, s | 11,783 | 15,519 | −3,736 |
| Cao, ≥0,25 m/s, s | 20,201 | 18,099 | +2,102 |
| Tốc độ trung bình, m/s | 0,18953 | 0,18032 | +0,00921 |
| Đổi hướng, tốc độ góc tuyệt đối ≥0,10 rad/s, s | 11,293 | 13,282 | −1,989 |
| Tổng biến thiên ω, rad/s | 2,469 | 3,246 | −0,777 |
| Lần giảm tốc | 2,312 | 3,066 | −0,754 |
| Đợt xoay quan sát | 1,432 | 1,820 | −0,388 |
| Thời gian vừa gần đứng yên vừa đổi hướng, s | 2,410 | 2,672 | −0,262 |

Tổng biến thiên là tổng trị tuyệt đối sai phân ω chưa lọc. Mỗi lần giảm ít nhất 0,10 m/s từ đỉnh đang theo dõi chỉ được đếm thêm sau khi đã tăng lại ít nhất 0,10 m/s từ đáy. Đợt xoay cần đồng thời gần đứng yên và đổi hướng ít nhất 0,30 s liên tục. Hàng cuối tính cả các khoảng ngắn hơn. Ghép một dấu quay tham chiếu khi có mẫu thuộc một đợt trong bán kính 0,15 m của dấu. Không có dấu nào trong 10 dấu khớp. Cả 10 tập trung vào một đầu vào lặp. Bộ điều khiển vẫn xoay ở chỗ khác. Phép nhận diện có thể bỏ qua xoay chậm, xoay khi còn trôi hoặc xa vị trí đánh dấu.

Với 17 bộ ngưỡng (cơ sở, hai biến thiên đồng thời và 14 biến thiên từng ngưỡng), thời gian chạy nhanh tăng 1,548–2,468 s, thời gian chậm giảm 0,750–1,296 s, thời gian quay giảm 1,989–2,415 s, số lần giảm tốc giảm 0,660–0,790 và số đợt xoay giảm 0,328–0,460. Số dấu khớp vẫn bằng 0. Thời lượng trace hơi khác đồng hồ tác vụ do thời điểm đầu và cuối mẫu.

**Vì sao chênh 2,857 s dù chỉ ngắn hơn 0,089 m?** Nếu chỉ thay quãng đường ở mức vận tốc trung bình của C thì 0,089/0,1803 ≈ 0,49 s. Đây là phép đối chiếu thang đo. Trên 25 hiệu nhóm, tương quan hạng của ΔT với ΔD là 0,585, với ΔEκ,exec là 0,776, với thay đổi thời gian chạy chậm là 0,808, với thay đổi tốc độ trung bình là −0,945. Vận tốc, chiều dài và thời gian có quan hệ định nghĩa. Chênh lệch chủ yếu xuất hiện trong tác vụ và đi cùng dịch chuyển phân bố tốc độ. Chưa nhận dạng quan hệ nhân quả hay phần đóng góp riêng của DP.

[Tệp thống kê](evidence/statistics.json) lưu seed theo thứ tự hàm tính, hiệu từng phép bỏ tuyến và độ nhạy. [Mã](scripts/statistics16.py) kiểm tra số cũ với aggregate gốc trước khi thay biến sai số đích.
