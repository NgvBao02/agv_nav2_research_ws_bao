# Tách đóng góp của quy tắc lựa chọn

## A. Giữ nguyên đồ thị

Mỗi đầu vào chỉ được tính một lần. 25 đường Raw khác nhau có 141 đỉnh trong, 401 trạng thái, 946 cặp nối có thể xét và 633 cạnh tương thích. Chọn điểm rẻ nhất ở từng đỉnh mà không nhìn đỉnh kế gây 78 xung đột trên 25/25 đường. Đếm tất cả cặp loại 313/946, tương ứng 1.565/4.730 khi lặp năm lần. Đây là ba mẫu số khác nhau. Xem [đồ thị](evidence/graphs.json) và [đối chiếu](evidence/ablation.json).

[Điều kiện thử](protocol.json) và [mã C++](scripts/replay.cpp) cố định tiền xử lý, trạng thái đã lọc, chi phí và bộ kiểm tra cuối. Equal cho mỗi đầu tối đa một nửa phần cạnh còn lại sau dự phòng. Greedy chọn chi phí cục bộ thấp nhất trong các trạng thái vừa phần dư sau tiền tố. Cả hai duyệt theo thứ tự lớp, lấy phương án đầu nếu bằng điểm và dừng khi tập rỗng, không quay lui hay tự động thay bằng DP. DP xét mọi cặp khả dụng, truy vết từ lớp cuối. Mỗi phương án thành công phải qua kiểm tra đường ghép. Không thay thất bại bằng chi phí 0.

| Bộ chọn | Đủ chuỗi và qua kiểm tra | Tổng J trên chuỗi thành công | J của DP cùng tập | Dấu quay | Đường khác DP | Trạng thái / phần cắt khác | Trung vị µs |
|---|---:|---:|---:|---:|---:|---:|---:|
| Equal | 25/25 | 52,6345 | 50,1036 | 5 | 10 | 11 / 11 | 0,138 |
| Greedy | 4/25 | 8,6564 | 5,5257 | 4 | 2 | 9 / 9 | 0,059 |
| DP | 25/25 | 50,1036 | 50,1036 | 2 | 0 | 0 / 0 | 0,664 |
| DP cấm quay | 24/25 | 46,0357 | 46,0357 | 0 | 0 | 0 / 0 | 0,708 |

Thời gian trên đồng hồ steady_clock là trung vị của 25 trung bình 500 lần gọi bộ chọn mỗi đầu vào, gồm cả dừng sớm và sao chép đồ thị khi cấm quay. Xem [mã đo](scripts/probe.inc). Không bao gồm tìm hình, dựng đường và Gazebo. Thứ tự và tải máy chưa cân bằng. Không suy ra thời gian CPU của cả plugin. Vét cạn độc lập 35.487 chuỗi có 3.126 chuỗi hợp lệ và đạt cùng cực tiểu với DP trên từng đường trong 10⁻¹². Có thêm 512 đồ thị sinh trong test C++. Đóng góp quan sát được so với Equal là giảm 4,81% tổng điểm tại cùng tỷ lệ tạo được đường.

## B. Bỏ quay

Giữ điểm đi qua. Chỉ đổi điểm của trạng thái quay chủ động thành vô cùng. R04/NavFnAStar mất chuỗi, 24 đầu vào còn lại giữ nguyên quyết định. Không thể gán thời gian bám đường cho trường hợp mất chuỗi. Hai dấu trên đầu vào đó lặp năm lần không trùng đợt quay theo tiêu chí phát hiện trong [phân tích](STATISTICAL_ANALYSIS_REPORT.md). Kết quả xác nhận vai trò phương án dự phòng ở khâu lập đường, chưa chứng minh robot xoay đúng vị trí đánh dấu.

## C. Bổ sung Simple trong Gazebo

[Simple](../../../results/pstmo_simple_ver16_20261217/README.md) đạt 124/125 theo giao thức v1. R03/Theta* lần 4 lệch 0,103579 m. Có 105 khóa cùng hash đường và cấu hình với P đã lưu. 20 khóa thuộc R01, R02, R04, R05 với Theta* khác đường nên chạy [thêm 20 lượt P](../../../results/pstmo_theta_ver16_20261217/README.md) theo v1. Giữ R04 lần 3 thất bại dịch vụ khi chưa có costmap, không có trace hoặc hash đường để ghép. 19 khóa còn lại khớp. [Bảng phép ghép](evidence/simple.json) tính P trừ Simple, lấy trung bình các cặp cùng đạt trong từng khối trước khi cho các khối trọng số bằng nhau.

| Nguồn P | Khối | Cặp cùng đạt | ΔT (s) | ΔRMSE (mm) | Δc (mm) | Δsai số đích (mm) | Khối giảm T / giảm RMSE |
|---|---:|---:|---:|---:|---:|---:|---:|
| Đợt tháng 10 | 21 | 100 | −1,443 | −2,363 | −22,175 | +1,305 | 15 / 18 |
| Theta* bổ sung | 4 | 19 | +0,791 | −2,098 | −32,439 | +1,499 | 1 / 2 |
| Mô tả kết hợp | 25 | 119 | −1,086 | −2,321 | −23,817 | +1,336 | 16 / 20 |

So sánh cuối pha trộn các đợt thu, có thể chịu ảnh hưởng thời điểm chạy, thay đổi đầu vào và lịch CPU. Không ghép với phép kiểm P–Constrained. Kết quả theo nhóm Theta* làm yếu lập luận đổi từ Simple chỉ để giảm thời gian. Các hàng có điều kiện cùng đạt, chưa bao gồm chi phí phục hồi.

## D. Độ nhạy và tính đầy đủ

[Phân tích tham số](PSTMO_ALGORITHM_IMPROVEMENT_REPORT.md) thay từng ngưỡng thời gian, từng trọng số, giá quay và đệm hình bao. Thay bộ lọc có thể thay cả tập ứng viên. Không xếp hạng các J khác thang đo. [Ca chèn từ chối](evidence/injected_veto.json) trên R01/Smac2D cho thấy một lần kiểm tra chuỗi J = 2,18188 thất bại là đủ để dừng, dù Equal với J = 2,27454 còn qua. Đây là phép thử nhân tạo về giới hạn của tìm kiếm. Không có lần từ chối cuối tự nhiên trong bảng A.

## E. Thử nghiệm bộ chọn vòng kín với giao thức dừng mới

[Danh sách](../../../results/pstmo_pilot_ver16_20261217/plan.json) định trước 25 DP, 25 Equal, bốn Greedy hoàn tất được trên đồ thị cũ và năm Constrained, mỗi tuyến một đầu vào kiểm tra. Kết quả có tại [bảng từng lượt](evidence/pilot.csv) và [bảng ghép](evidence/pilot.json). Hai lần điều phối dừng với mã 143 trong lúc các tiến trình con vẫn ghi dữ liệu. Tám trace có đầy đủ đầu ra điều khiển nhưng thiếu xác nhận cấu hình, bốn thuộc DP và bốn thuộc Equal. Giữ riêng khi phân tích. Không điền hash theo suy đoán. Không thay lượt không đạt bằng lượt chạy lại.

| Bộ chọn | Đạt / đủ siêu dữ liệu | Đạt / tất cả trace | Đầu vào so sánh với DP đủ metadata | Cặp cùng đạt | ΔT (s) | ΔRMSE (mm) | Δc (mm) |
|---|---:|---:|---:|---:|---:|---:|---:|
| DP | 20/21 | 24/25 | — | — | — | — | — |
| Equal | 19/21 | 23/25 | 19 | 17 | −0,201 | −0,043 | +2,941 |
| Greedy | 4/4 | 4/4 | 4 | 4 | −0,279 | −0,405 | −8,211 |
| Constrained | 5/5 | 5/5 | 5 | 5 | −1,254 | −4,010 | −43,119 |

Hiệu là DP trừ đối chứng trên cặp cùng đạt. Tất cả so sánh chính khớp hash cấu hình và đường gốc trong đợt. Riêng R01, R02, R04 và R05 với Theta* khác hash đầu vào đợt cũ. Dùng log ghi quyết định thực tế, không suy chuỗi từ dữ liệu khác đợt. Mỗi tổ hợp chạy một lần. Các nhóm Greedy và Constrained đã chọn có chủ đích, không đại diện toàn bộ đầu vào. Ba lần không đạt đều ở R04, lỗi đích DP/Hybrid 0,101717 m, Equal/Hybrid 0,105512 m và Equal/Theta* 0,100083 m.

- **Kiểm tra biến thiên.** Trong 17 cặp DP–Equal cùng đạt, chỉ 7 giảm thời gian và 6 giảm RMSE. Sáu cặp khác hash XY đường tham chiếu có hiệu −0,358 s và +2,030 mm. Mười một cặp trùng hash có hiệu −0,115 s và −1,173 mm. Hash không xác nhận hướng. Chỉ một trong bốn cặp Greedy có XY khác. Không suy ra giảm J đảm bảo giảm RMSE.
- **Tính nhạy với việc thiếu thông tin.** Bổ sung tám trace chỉ khớp hash đường tạo 23 cặp cùng đạt DP–Equal. Hiệu thời gian −0,225 s và RMSE +0,422 mm. RMSE đổi dấu so với 17 cặp, nên chưa thể kết luận hướng ảnh hưởng của DP. Các cặp thiếu cấu hình không vào ước lượng chính.
- **Gián đoạn và thử lại.** Trước đó 23 lượt đã chốt khi phiên máy ngắt. Ba kết quả sơ bộ phát sinh cách nhau dưới 0,04 s quanh 09:49:56 UTC có lỗi context, timeout và shutdown, chưa có repetition hay mã cấu hình. Lưu riêng trong interrupted_attempts cùng SHA-256 trước khi chạy tiếp khóa chưa chốt. Không thể loại trừ timeout thật trong một lần gián đoạn. Trong 51 lượt chốt, một lượt có thử lại hạ tầng. Số lần thử lại trong tám trace còn lại không được suy từ trường vắng.
