# Kiểm tra dữ liệu, bảng và hình

## Quy trình kiểm tra

[validate.py](scripts/validate.py) đọc 125 nguồn theo chỉ mục khảo sát và 250 JSON đã chốt. Đối chiếu SHA-256 của 125 tệp khảo sát với manifest, tính lại hash XY đã chọn, so tọa độ với danh sách pose. Các bản ghi lặp có hash đường gốc và tọa độ đường sau hậu xử lý. Không có đủ XY đường gốc trong từng JSON để tự tái tạo mọi raw hash từ đầu. Vì vậy đối chiếu raw hash lưu trong từng lượt với bản ghi Raw cùng nhóm và kiểm thêm bằng phát lại PSTMO.

Từ ground truth, dựng lại chuỗi điểm sau ngưỡng 10⁻⁴ m, lấy mẫu lại 0,05 m và làm mượt giữ đầu cuối. Xác nhận toàn bộ tọa độ quỹ đạo xử lý với sai số tuyệt đối 10⁻¹⁰ m. Tính lại độ cong, RMSE, cực đại lỗi, vận tốc, gia tốc, độ giật, quãng đường, dấu quay, khoảng hở và các thành phần thời gian có thể cộng từ JSON. Dùng bản đồ tĩnh và độ phân giải float32 như OccupancyGrid. Đối chiếu từng trường số lưu với sai số 10⁻⁸ trước khi sửa định nghĩa sai số cuối. Các hàm đo được dùng lại từ benchmark, vì vậy kiểm tra này phát hiện sai đầu vào, sai ghép và sai tổng hợp nhưng có thể lặp lại lỗi nội bộ của một hàm. Phép đo đích, kiểm tra thống kê, vét cạn và tích phân độc lập bổ sung cho giới hạn đó.

| Bộ | Lượt | Đối chiếu trường số | Sai khác ngoài dung sai khi dùng định nghĩa cũ | Thay đổi sai số cuối | Đổi phân loại |
|---|---:|---:|---:|---:|---:|
| Khảo sát | 125 | 5.500 | 0 | 100 | 0 |
| Lặp | 250 | 11.000 | 0 | 198 | 0 |

Các biến trạng thái controller, thời gian do server trả, cờ dừng và can thiệp Collision Monitor lấy từ bản ghi, không thể dựng lại mọi sự kiện chỉ từ tọa độ. Kiểm tra nhãn thành công bằng status 4, error code 0, cờ dừng và dung sai 0,10 m, 0,15 rad. Sai số cuối mới lấy từ XY ground truth cuối cùng và đích nhiệm vụ. Hướng dùng trị tuyệt đối độ lệch quy về [0, π]. Đối chiếu chi tiết ở [CSV](evidence/archive.csv), [sai khác](evidence/archive_issues.json) và [thống kê](evidence/statistics.json).

## Điểm phải sửa

- A9 làm trung bình thay đổi từ +3,3797857 lên +3,3808375 mm, khi in ba số lẻ chuyển từ +3,380 thành +3,381 mm. Cận dưới bootstrap tăng từ +1,077 lên +1,078 mm. R04/Theta*/Constrained lần 4 đổi từ 0,100358 thành 0,100332 m. Độ lệch lớn nhất của một lượt là 0,08629 mm. Nhãn không đổi vì biến dùng khi chấm đạt đã đúng.
- A8 ảnh hưởng diễn giải tất cả phép đo dừng. 125/125 lượt khảo sát và 247/250 lượt lặp có cờ dừng cũ. Không lượt nào trong 375 có ba mẫu cuối khác dấu thời gian cùng đạt ngưỡng vận tốc. Trace kết thúc quá sớm để suy ra kết quả nếu đợi thêm. Dữ liệu cũ hỗ trợ giao thức ba vòng đọc. Chưa thể hiệu chỉnh thời gian chờ bằng một hằng số hoặc đổi cờ cũ thành kết quả v2.
- Tách 118 cặp cùng đạt cho các chỉ số liên tục. Ghi 121/125 P và 122/125 C trên tất cả lượt. ΔT −2,857 s, ΔRMSE −2,985 mm, ΔEκ,exec −1,038 m⁻¹, Δc −35,161 mm, Δτ +71,220 ms và 18/25 nhóm đồng giảm T và RMSE đều được xác nhận. [Báo cáo thống kê](STATISTICAL_ANALYSIS_REPORT.md) tách dữ liệu lặp khỏi so sánh một lần và thí nghiệm bổ sung.

## Đối chiếu 23 bảng

[check_manuscript.py](scripts/check_manuscript.py) đọc hai Word, kiểm tra 419 ô dữ liệu mỗi bản ở các bảng V–XXIII, dùng độ chính xác hiển thị khi làm tròn. [Sổ đối chiếu](evidence/tables.json) ghi giá trị, chỉ số bảng, hàng, cột và ba ô thay đổi. Các bảng cấu hình không được tính vào 419 ô.

| Bảng | Phạm vi kiểm tra |
|---|---|
| I–II | So thủ công với URDF/SDF, cấu hình Nav2, giới hạn lõi và tiêu chí trong execution_trial. Phân biệt b hình học và hiệu dụng, hình bao danh nghĩa và có đệm, ba vòng và ba mẫu |
| III | Năm tọa độ đầu–đích theo YAML tuyến. Hướng được trình bày riêng trong văn bản |
| IV | Plugin, số vòng, tinh chỉnh và trọng số đối chứng. Constrained tắt hai trọng số, chưa được chỉnh tối ưu riêng |
| V–XIV | Mỗi tuyến có hai bảng. T, e, D, emax tính trên lượt đạt. L, κmax, E tham chiếu, c và τ theo tập đường như chú thích |
| XV–XVI | Khảo sát 123/125 đạt. So sánh theo từng đầu vào có 23 cặp Raw và 24 cặp với mỗi đối chứng còn lại |
| XVII–XX | Kiểm tra lại lấy mẫu phần tịnh tiến, số điểm, dấu quay, sai số, cực đại vận tốc và gia tốc. XVIII giữ nguyên sau làm tròn, XX giải thích giới hạn tiêu chí dừng |
| XXI–XXII | Xác nhận ba p Holm, chín khoảng tin cậy và trị trung bình tương ứng. XXII đổi hai ô ở hàng sai số đích |
| XXIII | Đối chiếu đúng từng lượt không đạt. Bốn lượt sát ngưỡng và năm lượt kết thúc xa đích. Đổi một ô |

## Đối chiếu 18 hình và phần văn

Chạy kiểm tra nguồn VER15 bằng --check, kiểm tra các nhóm Word DrawingML, so mã băm XML chuẩn hóa của từng nhóm ở VER16. 17 nhóm giữ nguyên. Hình 18 được dựng lại bằng các Shape từ 250 giá trị đã sửa, giữ thang logarit và ngưỡng 0,10 m.

| Hình | Đối tượng kiểm tra |
|---|---|
| 1–3 | Vị trí plugin và RPP, tiếp tuyến và sáu điểm Bézier, hướng bánh và trục robot. Sửa chú thích Hình 3 để chỉ rõ kích thước danh nghĩa |
| 4 | Đường gốc Theta* ở năm tuyến và lưới bản đồ |
| 5, 7, 9, 11, 13 | Đường khảo sát cùng đầu vào, vùng rẽ phóng to, điểm đầu, đích và hướng |
| 6, 8, 10, 12, 14 | Thời gian và RMSE từng planner, phân biệt ô không đạt |
| 15 | Số cặp hợp lệ và chiều hiệu theo từng đối chứng, hàng E tham chiếu dùng đủ 25 đầu vào |
| 16 | Vị trí và ω trên cùng bản ghi R02/Theta*. Không đồng nhất ω với dấu quay |
| 17 | 25 hiệu nhóm của từng chỉ số chính, không bị ảnh hưởng bởi A9 |
| 18 | Sai số đích ground truth, bảy lượt không đạt trong 250 lượt lặp |

Tóm tắt và III-H dùng cùng mẫu số. Kết luận giữ cả bất lợi và điều kiện áp dụng. Ví dụ R01/Theta* lần 1 có hai đỉnh (−1,675, −1,075) và (−0,975, −0,575) m sau tiền xử lý. Từ tọa độ đã làm tròn, L = 0,860232527 m. Đồ thị phát lại cho 0,860232540 m. Với m xấp xỉ 0,05 m, hai phần cắt ưu tiên 0,8 m chồng 0,73976746 m, vượt ngân sách có dự phòng 0,78976746 m. Hai phần cắt đã chọn bằng 0,405116269 m, α = 0,32. Xem [R01](evidence/ablation.json).

## Ba bộ bổ sung

Kiểm tra theo từng bản ghi với cùng quy trình. [Simple](evidence/simple.csv) có 125 trace. [Theta*](evidence/theta.csv) có 19 trace và một bản ghi lỗi trước làm trơn. Không tính trạng thái thiếu như số 0. [Pilot](evidence/pilot.csv) có 59 trace, 2.596 đối chiếu trường số và 59/59 chuỗi ba mẫu cuối tăng thời gian, đạt ngưỡng tốc độ. Chỉ 51 bản ghi có xác nhận đầy đủ từ điều phối. Phép kiểm trace xác nhận ba mẫu cuối. Kiểm tra chúng mới hơn thời điểm hoàn tất dựa thêm vào mã và test callback. Báo cáo [tách thành phần](ABLATION_STUDY_REPORT.md) giải thích quy tắc ghép và kiểm tra khi thiếu dữ liệu.
