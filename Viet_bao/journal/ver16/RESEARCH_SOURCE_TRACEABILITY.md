# Nguồn gốc nghiên cứu và giới hạn truy nguyên

Đầu vào là [Word VER15](../ver15/PSTMO_JOURNAL_VER15_FULL_MANUSCRIPT.docx). Nhánh `research/pstmo-ver16-review` tách từ `main` tại `ef2127356546645a89a72fab1fa706927fe1b00d`. [Biên bản đầu kỳ](initial_workspace.txt) ghi các thay đổi chưa commit, trong đó có VER13–15. Giữ nguyên nội dung các phiên bản trước. Nhận xét của giảng viên trong trao đổi yêu cầu nêu **ý nghĩa của phương pháp và lợi ích khi áp dụng**. Bản này tách kết quả về khả năng ghép, chi phí và thực thi.

## Hai bộ bằng chứng của VER15

| Bộ | Khoảng phát sinh bản ghi UTC | Dấu vết có thể xác minh |
|---|---|---|
| 25 lượt R01 | 02/08/2026, 11:25:32–19:49:14 | Nguồn từng lượt trong [chỉ mục khảo sát](../../../docs/warehouse_cross_aisles_5_routes/all_125_trials.csv). Mốc lưu báo cáo c13caa9 và 63e9c9b |
| 100 lượt R02–05 | 03/10/2026, 03:46:53–04:22:21 | Nhóm tuyến công bố tại 7602317. Hồ sơ kiểm toán tháng 10 chứa SHA-256 từng tệp |
| 250 lượt P/C | 11/10/2026 16:29:06 đến 12/10 04:49:33 | [Manifest gốc](../../../results/pstmo_journal_repeatability_20261011/study_manifest.json) ghi 1a1164e878bbe98e98cebefc009c4fe129174e9c. Tách bốn bản ghi gián đoạn, 14 lượt có thử lại do hạ tầng. Mốc cuối theo JSON sau phục hồi, muộn hơn mốc kết thúc điều phối |

Hai SHA-256 cấu hình được tính lại bằng `configuration_sha256` của [trình chạy](../../../tools/run_journal_repeatability_study.py), nối nhãn và nội dung byte của YAML Nav2 và YAML tuyến. R01 dùng `src/adaptive_pivot_g2_benchmark/config/warehouse_cross_aisles_scenarios.yaml` cho `8050d70d124d226bc612ac70acc69c22690a8a70f995b2d9aeb85eba09aff005`. Các tuyến còn lại và bộ lặp dùng `docs/warehouse_cross_aisles_5_routes/scenarios.yaml` cho `23ec3a4d3aac8e2af3f4c0d59971557b802e77b51d96efb1a81b6a6fae074bba`. Hash khác nhau ở tệp kịch bản. Trong từng khối so sánh, các mã đường gốc khớp. Tọa độ XY đầu ra PSTMO khớp khi phát lại trên cả 150 lượt.

**Giới hạn định danh.** Bản ghi khảo sát thiếu SHA của binary khi chạy. Commit thêm dữ liệu và HEAD trong manifest kiểm toán chỉ chứng minh nơi lưu và thời điểm kiểm toán. Chưa thể quy chính xác bản binary tạo từng lượt R01–05 cho một commit. Ngay cả bộ lặp có HEAD cũng thiếu ảnh môi trường bất biến. [Bảng blob Git](evidence/sources.csv) so sánh 103 đường dẫn ở năm mốc và bản làm việc. Từ 1a1164e tới ef21273, trong src chỉ khác điều phối khôi phục ở execution_matrix.py và test_path_metrics.py. Kết quả đối chiếu và phát lại hỗ trợ tính tương thích trên các đầu vào này.

## Chuỗi tạo và tiêu thụ

| Lớp | Nguồn trong workspace | Nội dung kiểm tra |
|---|---|---|
| Lõi | [include và src](../../../src/adaptive_pivot_g2/) | path_conditioning, hierarchical_shape_search, quintic_transition, time_parameterization, candidate_selection, path_optimization, các chế độ tìm kiếm cũ và kiểm thử |
| Plugin | [Nav2](../../../src/adaptive_pivot_g2_nav2/) | đăng ký, configure, smooth_pipeline, footprint_safety và kiểm tra mối nối. Tách adapter hybrid khỏi PSTMO độc lập |
| Robot | [Mô hình](../../../src/vacuum_robot_gazebo/models/vacuum_robot/model.sdf), [cấu hình](../../../src/vacuum_robot_gazebo/config/nav2_params.yaml) | URDF, SDF, bánh, costmap, planner, RPP, velocity smoother, collision monitor, năm phương án hậu xử lý và launch |
| Đo | [Benchmark](../../../src/adaptive_pivot_g2_benchmark/adaptive_pivot_g2_benchmark/) | execution_matrix → execution_trial → compare_paths, velocity_metrics, clearance_metrics. Kiểm tra trạng thái, pose đích và hàm băm |
| Thống kê | [Phân tích bộ lặp](../../../tools/analyze_journal_repeatability.py), [kho khảo sát](../../../docs/warehouse_cross_aisles_5_routes/) | ghép khối, bootstrap, kiểm định, hồ sơ kiểm toán. [Danh sách 375 lượt](evidence/archive.csv) có đường dẫn, hash và dữ liệu tính lại |
| Xuất bản | [VER12](../ver12/README.md), [VER13](../ver13/README.md), [VER14](../ver14/README.md), [VER15](../ver15/README.md) | nguồn Word, ghi chú sửa bài, dòng kế thừa DrawingML, script build_journal_full_v13–15, kiểm tra lại VER15 bằng --check |

## Tài liệu và cài đặt bên ngoài

[Danh mục](evidence/references.json) đối chiếu 54 mục VER15 với hồ sơ cục bộ. Kiểm tra hash khi manifest cung cấp, lấy lớp chữ tối đa ba trang đầu đối với PDF, đối chiếu được cả 27 DOI ghi tường minh với metadata Crossref. Các bước này xác nhận định danh ở các mức khác nhau, chưa phải thẩm định độc lập toàn văn cả 54 mục.

- [Blažič và cộng sự](https://doi.org/10.1016/j.ifacol.2023.10.578) dùng đường Bézier và hồ sơ vận tốc. [Choi](https://journals.sagepub.com/doi/10.5772/58683) dùng trạng thái điểm để tìm đường trong hành lang. Đối chiếu hai công trình ở biến quyết định. [CHOMP](https://www.cs.cmu.edu/~mzucker/icra09-chomp.pdf) cung cấp đối chiếu về tối ưu quỹ đạo.
- [Bài báo RPP](https://arxiv.org/abs/2305.20026) mô tả điều khiển. [Mã RPP 1.3.14](https://github.com/ros-navigation/navigation2/blob/1.3.14/nav2_regulated_pure_pursuit_controller/src/regulated_pure_pursuit_controller.cpp#L189-L270) quyết định cách xử lý lệnh thực trong cấu hình tái lập. [Costmap](https://github.com/ros-navigation/navigation2/blob/1.3.14/nav2_costmap_2d/src/costmap_2d_ros.cpp) và [Smoother Server](https://github.com/ros-navigation/navigation2/blob/1.3.14/nav2_smoother/src/nav2_smoother.cpp#L263-L291) xác định đệm hình bao và đồng hồ. Sửa [49] vì tên tệp trong VER15 sai.
- Đối chiếu [Simple](https://github.com/ros-navigation/navigation2/blob/1.3.14/nav2_smoother/src/simple_smoother.cpp), [Savitzky–Golay](https://github.com/ros-navigation/navigation2/blob/1.3.14/nav2_smoother/src/savitzky_golay_smoother.cpp), [Constrained](https://github.com/ros-navigation/navigation2/blob/1.3.14/nav2_constrained_smoother/src/constrained_smoother.cpp) với khối smoother_server trong YAML. Các liên kết phiên bản mô tả phần mềm tái lập. Không có bằng chứng riêng về binary Nav2 cũ ở từng lượt khảo sát.

## Các đợt bổ sung

Hai manifest [Simple](../../../results/pstmo_simple_ver16_20261217/study_manifest.json) và [Theta*](../../../results/pstmo_theta_ver16_20261217/study_manifest.json) lưu các đợt dùng giao thức cũ. Đợt Theta* dùng để ghép cặp được chạy trong cây ef21273 riêng. Các lần khởi chạy thử trong vùng tạm trước gián đoạn máy không còn đủ bản ghi để kiểm toán và không được tính vào 20 lượt này. Không thể ước lượng tỷ lệ lỗi hạ tầng toàn phiên từ riêng manifest. Với bộ chọn v2, [mã băm nguồn](../../../results/pstmo_pilot_ver16_20261217/sources.json) và [kế hoạch](../../../results/pstmo_pilot_ver16_20261217/plan.json) đi kèm. Số liệu chỉ dùng theo phạm vi ghi trong [báo cáo thí nghiệm](ABLATION_STUDY_REPORT.md).
