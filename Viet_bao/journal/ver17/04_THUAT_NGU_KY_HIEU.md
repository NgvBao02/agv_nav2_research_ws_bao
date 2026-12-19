# Thuật ngữ và ký hiệu dùng trong VER17

## Phương pháp, công cụ và đối chứng

**PSTMO** (Path Smoothing and Turning-Maneuver Optimization) là phương pháp hậu xử lý đang được nghiên cứu. Nó nhận đường đã lập, tạo và sàng lọc các phương án tại từng góc, chọn chuỗi và kiểm tra đường ghép. **DP** (Dynamic Programming, quy hoạch động) là kỹ thuật được dùng cho bước chọn chuỗi. Đóng góp được đánh giá là cách mô hình hóa các thao tác, chi phí và quan hệ ghép trên cạnh chung.

**RPP** (Regulated Pure Pursuit) là bộ điều khiển bám đường có sẵn của Nav2, dùng chung khi thử nghiệm. **Gazebo** cung cấp môi trường mô phỏng và trạng thái thực của robot mô phỏng để đánh giá. `NavFn A*`, **NavFn Dijkstra**, `Theta*`, **Smac 2D** và **Smac Hybrid** tạo đường đầu vào.

| Đối chứng hoặc phép kiểm tra | Quy ước |
|---|---|
| Đường gốc | Chuyển đường đã lập trực tiếp cho bộ điều khiển. |
| Simple Smoother (Simple) | Điều chỉnh lặp vị trí điểm, có xét độ lệch khỏi đường ban đầu. |
| Savitzky–Golay (SG) | Lọc tọa độ trên lân cận bằng đa thức cục bộ. |
| Constrained Smoother (Constrained) | Làm trơn bằng tối ưu nhiều tiêu chí. Hai trọng số dành cho độ cong và độ lệch khỏi đường gốc bằng 0 trong cấu hình đánh giá. |
| Chọn độc lập | Chọn chi phí nhỏ nhất ở từng góc, sau đó đếm xung đột. |
| Tham lam (Greedy) | Lần lượt chọn phương án có chi phí nhỏ nhất còn tương thích với góc trước, không quay lại. |
| Chia đều | Giới hạn cho mỗi đầu tối đa một nửa chiều dài cạnh chung sau dự phòng. Hai đầu có thể dùng ít hơn hạn mức. |
| Quy hoạch động | Tối thiểu hóa tổng chi phí trong các chuỗi tương thích trên đồ thị đã sinh. |
| Vét cạn | Liệt kê các chuỗi để đối chiếu giá trị nhỏ nhất với quy hoạch động. |
| Loại quay | Giữ điểm đi qua, loại phương án quay chủ động rồi giải lại bài toán chọn chuỗi. |
| Độ nhạy theo thời gian | Thay ngưỡng δ_T trong (12) và giữ các tham số khác cố định. |

## Hai mươi ranh giới cần giữ khi diễn giải

| STT | Khái niệm | Cách phân biệt trong bài |
|---|---|---|
| 1 | Đường đi và quỹ đạo | Đường diễn tả hình học. Quỹ đạo gắn trạng thái với thời điểm. |
| 2 | Đường đầu vào và đường sau tiền xử lý | Q do bộ lập kế hoạch tạo. Các đỉnh Cᵢ được lấy sau khi loại trùng và rút gọn đường. |
| 3 | Đường tham chiếu và quỹ đạo thực thi | RPP nhận đường tham chiếu. Gazebo ghi chuyển động của robot khi bám đường đó. |
| 4 | Khả thi hình học và khả thi chuyển động | Điều kiện ghép và không gian cho thân xe khác với giới hạn vận tốc, gia tốc và khả năng đi tiến của hai bánh. |
| 5 | Khả thi theo mô hình và thực thi | Một phương án có thể qua kiểm tra dự đoán nhưng robot vẫn có thể vượt dung sai khi giao nhận. |
| 6 | Liên tục G² và liên tục theo thời gian | G² yêu cầu khớp vị trí, hướng tiếp tuyến và độ cong tại mối nối. Vận tốc và gia tốc còn phụ thuộc cách đi qua đường đó. |
| 7 | Độ cong cực đại và tích phân bình phương độ cong | Chỉ số thứ nhất giữ cực trị. Chỉ số thứ hai tích lũy dọc theo chiều dài đường. |
| 8 | Tích phân bình phương độ cong và năng lượng | Eκ có đơn vị m⁻¹. Để đánh giá công hoặc năng lượng cần thêm đại lượng vật lý của hệ truyền động. |
| 9 | Chi phí bản đồ và khoảng hở | Giá trị ô bản đồ được dùng khi sàng lọc và chấm điểm. Khoảng hở được tính từ hình bao đến vật cản và có đơn vị chiều dài. |
| 10 | Thời gian dự đoán và thực thi | Chỉ số dự đoán xét cửa sổ cục bộ có thể chồng lấn. T bao trùm điều hướng và chờ xác nhận dừng của cả nhiệm vụ. |
| 11 | Hậu xử lý, CPU, thời gian thực và mô phỏng | τ đo riêng tác vụ hậu xử lý theo đồng hồ mô phỏng. Thời gian CPU đo phần xử lý của bộ xử lý. Thời gian thực trôi qua đo theo đồng hồ máy chủ. |
| 12 | Dấu quay và đợt xoay thực tế | Dấu quay là hai tư thế gần trùng vị trí nhưng khác hướng trên đường. Đợt xoay được nhận diện từ chuỗi vận tốc và thời lượng. |
| 13 | Tìm được chuỗi và hoàn thành nhiệm vụ | Thuật toán cần ghép được phương án tại mọi góc. Robot còn phải hoàn tất tác vụ, đáp ứng dung sai và tiêu chí dừng. |
| 14 | Chi phí và hiệu năng | Tổng J dùng để chọn chuỗi. T và RMSE được đo khi robot thực thi. |
| 15 | Tối ưu hữu hạn và tối ưu liên tục | (14) xét đúng tập phương án đã sàng lọc. Các hình dạng chưa sinh nằm ngoài miền tối ưu. |
| 16 | Toàn bộ PSTMO và riêng DP | So với Constrained đo chênh lệch của quy trình. Thay quy tắc chọn trên cùng đồ thị giúp khảo sát riêng DP. |
| 17 | Phát lại ngoại tuyến và vòng kín | Phát lại tính quyết định trên đường lưu sẵn. Trong vòng kín, lệnh của RPP phụ thuộc trạng thái robot đang di chuyển. |
| 18 | Lần lặp và đầu vào phân biệt | Năm lần lặp trên một đường mô tả biến thiên thực thi. 25 nhóm dùng chung bản đồ, tuyến hoặc bộ lập kế hoạch nên tính độc lập thống kê còn hạn chế. |
| 19 | Sai số bám và sai số định vị | Sai số bám đo khoảng cách đến đường tham chiếu. Sai số định vị cần so sánh trạng thái ước lượng với trạng thái thật cùng thời điểm. |
| 20 | Quan sát va chạm và bảo đảm liên tục | Số mẫu giao vật cản và số lần bộ giám sát can thiệp chỉ mô tả phạm vi quan sát. Giữa hai mẫu còn có phần chuyển động chưa được kiểm tra liên tục. |

## Ký hiệu theo thứ tự xuất hiện

Dấu gạch dưới biểu thị chỉ số dưới khi cần viết tên biến bằng văn bản. Dấu phẩy thập phân dùng trong phần lời. Hệ số thập phân trong các phương trình Word giữ nguyên theo VER16.

| Phạm vi | Ký hiệu | Ý nghĩa và đơn vị |
|---|---|---|
| (1) | Q, Cᵢ, n, Sᵢ, kᵢ | Đường gốc, đỉnh sau tiền xử lý, số đỉnh bên trong, tập phương án tại đỉnh và trạng thái được chọn. |
| (1) | dᵢ(kᵢ), Lᵢ, m, Jᵢ(kᵢ) | Chiều dài cắt trên mỗi cạnh kề, chiều dài cạnh chung, dự phòng thẳng (m) và chi phí cục bộ không thứ nguyên. |
| (2) | C, A, B, u, w, θ_A, θ_B, Δθ | Đỉnh, điểm nối vào và ra, hai vectơ đơn vị và các góc hướng, góc đổi hướng có dấu. Trong bản đồ tuyến, A và B chỉ đầu và đích. |
| (2)–(3) | d, q, α, P₀…P₅, r(t), j | Chiều dài cắt, bước điểm điều khiển q = αd (m), hệ số hình dạng, sáu điểm điều khiển, vị trí trên đường và chỉ số tổng Bernstein. t chạy từ 0 đến 1. |
| (4) | x(t), y(t), s, κ, Eκ | Tọa độ và chiều dài cung (m), độ cong có dấu (m⁻¹), tích phân bình phương độ cong (m⁻¹). Đạo hàm theo tham số t. |
| (5)–(6) | b, v, ω, v_L, v_R, f_max | Khoảng cách hình học hai vệt bánh (m), vận tốc tịnh tiến (m/s), vận tốc góc (rad/s), vận tốc dài của hai bánh (m/s), hệ số lớn nhất theo trị tuyệt đối. |
| (6) | v_max, ω_max, a_lat,max, v_wheel,max | Giới hạn tốc độ tịnh tiến (m/s), tốc độ góc (rad/s), gia tốc ngang (m/s²) và tốc độ dài bánh (m/s). |
| (7) | ℓ₋, ℓ₊, h, d_max, d_p, d_c | Chiều dài cạnh vào, cạnh ra, hạn mức ở một đầu cạnh, mức cắt lớn nhất, chiều dài cắt ưu tiên và chiều dài cắt tương thích (m). |
| (8) | D, j, Δs, vⱼ, a, g, Δt | Nửa cửa sổ (m), chỉ số mẫu, dây cung (m), tốc độ (m/s), độ lớn gia tốc và giảm tốc dọc (m/s²), thời gian (s). |
| (8) | Δ(vκ), Aⱼ, A | Chênh vận tốc góc (rad/s), độ lớn gia tốc góc trung bình trên khoảng và giới hạn cho phép (rad/s²). |
| (9) | x, y, z, V, ℓ₀, t_s | Tốc độ đầu, cuối, đỉnh và tối đa trên đoạn thẳng (m/s), chiều dài đi đều (m), thời gian đi thẳng (s). |
| (10)–(11) | φ, W, Ω, t_r, v₋, v₊, T_p | Độ lớn góc quay (rad), tốc độ góc giới hạn và đỉnh (rad/s), thời gian quay (s), tốc độ hai biên (m/s), tổng thời gian dự đoán với thao tác quay (s). |
| (12) | T_min, δ_T, S | Thời gian đi theo cung ngắn nhất trong cửa sổ, ngưỡng tiết kiệm và khoảng chênh cho phép (s). |
| (13) | c_max, ω_peak, E_scale, ρ_c, ρ_ω, ρ_E, J | Chi phí ô lớn nhất, tốc độ góc đỉnh (rad/s), mốc độ cong tích lũy (m⁻¹), ba tỷ số và chi phí không thứ nguyên. |
| (14) | Aᵢ(k), j, k, Fᵢ(k), Kᵢ | Tập trạng thái trước tương thích, trạng thái trước và hiện tại, chi phí tích lũy nhỏ nhất, số trạng thái ở lớp i. |
| (15) | P, xₖ, N, dist, e, e_max | Đường tham chiếu, vị trí thực thi đã xử lý, số mẫu, khoảng cách ngắn nhất đến đường, RMSE và sai số bám cực đại (m hoặc mm theo bảng). |
| III-A, III-G | L, D_exec, N_ref, κ_max, κ_t,max | Chiều dài tham chiếu và quãng đường thực thi (m), số điểm tham chiếu trung bình trước lấy mẫu lại, độ cong cực đại ban đầu và trên phần tịnh tiến đã lấy mẫu lại (m⁻¹). |
| III-G | Eκ,ref, Eκ,t, Eκ,exec | Tích phân trên đường tham chiếu, phần tịnh tiến đã lấy mẫu lại và quỹ đạo thực thi đã xử lý (m⁻¹). |
| III-A, III-G | T, τ, c, e_p, e_ψ | Thời gian thực thi (s), thời lượng hậu xử lý (ms), khoảng hở nhỏ nhất trên đường tham chiếu (cm hoặc mm), sai số vị trí cuối (m hoặc mm), sai số hướng cuối (rad). |
| III-G | v_b, a_⊥, a_x, β, j₉₅ | Vận tốc bánh tương đương (m/s), gia tốc ngang và tịnh tiến (m/s²), gia tốc góc (rad/s²), phân vị 95% của độ lớn độ giật tịnh tiến (m/s³). |
| (16) | b, r, R_b, y_P,br, y_C,br, d_b, Δ | Chỉ số nhóm, lần lặp, tập lần cả hai hoàn thành, hai giá trị đo, hiệu trung bình trong nhóm và trung bình đều của 25 hiệu. Hiệu lấy PSTMO trừ Constrained, cùng đơn vị với chỉ số gốc. |

## Những ký hiệu được giới hạn theo ngữ cảnh

- Các Bảng VI, VIII, X, XII, XIV dùng D_exec cho quãng đường thực thi để dành D cho nửa cửa sổ. Bảng XVII dùng N_ref để tránh nhầm với mẫu số N trong (15). Bảng XIX dùng a_x và β cho gia tốc quan sát, còn a và α thuộc mô hình.
- Trong công thức giữ nguyên, b là khoảng cách hai vệt bánh ở (5) và là chỉ số nhóm ở (16). A là điểm nối ở (2) và giới hạn gia tốc góc ở (8). x, y là tọa độ ở (4) và tốc độ ở (9). Chữ t ở trục thời gian Hình 16 có đơn vị giây.
- Trong Bảng XXIII, KS là khảo sát, G là đường gốc, P là PSTMO và C là Constrained. Các số đi kèm ký tự phương pháp trong thí nghiệm lặp chỉ thứ tự lặp.
