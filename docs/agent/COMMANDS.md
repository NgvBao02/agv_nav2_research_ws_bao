# Lệnh chuẩn

Chạy từ root workspace. Chỉ dùng nhóm lệnh phù hợp với task.

## Môi trường và bootstrap

```bash
source /opt/ros/jazzy/setup.bash
./tools/bootstrap_workspace.bash
source install/setup.bash
```

Trong terminal đã build, chỉ cần source hai setup file:

```bash
source /opt/ros/jazzy/setup.bash
source install/setup.bash
```

## Build và test có chọn lọc

```bash
colcon build --symlink-install --packages-select <package...>
colcon test --packages-select <package...> --event-handlers console_direct+
colcon test-result --verbose
```

Quan hệ package thường gặp:

- Lõi PSTMO: `adaptive_pivot_g2`.
- Plugin PSTMO: `adaptive_pivot_g2 adaptive_pivot_g2_nav2`.
- Tích hợp đầy đủ: thêm `adaptive_pivot_g2_benchmark`,
  `adaptive_pivot_g2_rviz`, `vacuum_robot_gazebo`.

## VS Code

Mở thư mục gốc workspace. Tiện ích C/C++ dùng cơ sở dữ liệu biên dịch
`build/compile_commands.json` mà colcon tổng hợp từ các gói CMake.
Sau khi xóa build hoặc di chuyển workspace, chạy bootstrap hoặc tạo lại
dữ liệu cho ba gói C++ khi đã cài đủ thư viện:

```bash
source /opt/ros/jazzy/setup.bash
colcon build --symlink-install --packages-select \
  adaptive_pivot_g2 adaptive_pivot_g2_nav2 adaptive_pivot_g2_rviz \
  --cmake-args -DCMAKE_EXPORT_COMPILE_COMMANDS=ON
```

Nếu VS Code vẫn hiển thị chẩn đoán cũ, chạy **Developer: Reload Window**
trong Command Palette. CMake Tools dùng riêng `build/vscode-core` cho gói lõi.

## Mô phỏng

Phiên có thể đổi môi trường trong RViz2:

```bash
ros2 launch vacuum_robot_gazebo switchable_simulation.launch.py \
  gui:=true execute_method:=pstmo
```

Phiên cố định, headless và không thực thi đường:

```bash
ros2 launch vacuum_robot_gazebo simulation.launch.py \
  gui:=false rviz:=false execute:=false
```

Kiểm tra launch argument mà không chạy mô phỏng:

```bash
ros2 launch vacuum_robot_gazebo simulation.launch.py --show-args
ros2 launch adaptive_pivot_g2_benchmark planner_benchmark.launch.py --show-args
```

## Benchmark có giới hạn phạm vi

Một scenario, các smoother được chọn:

```bash
ros2 launch adaptive_pivot_g2_benchmark planner_benchmark.launch.py \
  scenario_file:=$PWD/src/adaptive_pivot_g2_benchmark/config/open_arena_scenarios.yaml \
  scenario_names:=center_block_detour \
  smoothers:=simple,savitzky_golay,constrained,pstmo \
  output_csv:=$PWD/results/<experiment>/open_arena.csv \
  output_json:=$PWD/results/<experiment>/open_arena_summary.json
```

Không ghi vào thư mục dataset đã tồn tại. Xem `DATA_POLICY.md` trước khi tạo
ma trận mới.

## Cohort lặp cho bài journal

Chạy 5 lần lặp PSTMO–Constrained trên 5 tuyến × 5 planner bằng bốn dải ROS
domain tách biệt:

```bash
source /opt/ros/jazzy/setup.bash
source install/setup.bash
python3 tools/run_journal_repeatability_study.py \
  --output-root results/pstmo_journal_repeatability_<YYYYMMDD> \
  --repetitions 5 --workers 4
```

Tiếp tục đúng cohort sau khi tiến trình điều phối bị ngắt:

```bash
python3 tools/run_journal_repeatability_study.py \
  --output-root results/pstmo_journal_repeatability_<YYYYMMDD> \
  --repetitions 5 --workers 4 --resume
```

Chế độ `--resume` kiểm tra manifest/fingerprint, giữ trial đã hoàn tất và lưu
attempt chưa có metadata hoàn chỉnh vào `interrupted_attempts/`. Nếu gặp một
trial thất bại đã được runner chốt trong khối còn dở, script dừng để tránh tự
động chạy lại kết quả thuật toán không thuận lợi.

Nếu audit xác nhận một trial đã chốt là lỗi khởi tạo hạ tầng, retry riêng job
đó bằng wrapper an toàn (đối số output là thư mục planner, wrapper tự thêm tên
scenario):

```bash
python3 tools/run_cross_aisle_study.py <scenario> <base-domain-id> \
  results/pstmo_journal_repeatability_<YYYYMMDD>/<planner-slug> \
  --planners <PlannerID> --methods constrained pstmo --repetitions 5 \
  --retry-infrastructure-only
```

Wrapper chuyển JSON/log/diagnostics của attempt hạ tầng sang
`infrastructure_attempts/`, giữ SHA-256, tái sử dụng mọi trial thành công và
thất bại thuật toán đã chốt, rồi chỉ chạy trial hạ tầng bị thiếu.

Phân tích chỉ được chạy khi `study_manifest.json` có trạng thái `complete`:

```bash
PYTHONNOUSERSITE=1 python3 tools/analyze_journal_repeatability.py \
  --cohort results/pstmo_journal_repeatability_<YYYYMMDD>
```

Phân tích dùng 25 khối tuyến–planner làm đơn vị thống kê và lấy trung bình các
lần lặp trong khối. Giao thức hiện không phát lộ seed ngẫu nhiên; không gọi
cohort này là multi-seed hoặc kiểm tra độ bền trước nhiễu. Chạy song song có
thể ảnh hưởng thời gian xử lý CPU, nên `smoothing_time_s` là chỉ số phụ.

## Kiểm tra tài liệu

Sau khi sửa README hoặc AGENTS:

```bash
python3 tools/check_repository_docs.py
git diff --check
```

## Đọc dữ liệu lớn có mục tiêu

```bash
jq '{audit, failures, protocol}' path/to/aggregate.json
rg -n 'error|failed|timeout' path/to/log
sed -n 'START,ENDp' path/to/text-file
```

Không dùng `cat` với trace JSON/log lớn và không render PDF/DOCX nếu task không
liên quan tới bố cục tài liệu.

## Tái lập journal VER16

Sau khi build mã hiện tại, lệnh chạy mới dùng three_new_ground_truth_stamps_v2. Để đối chiếu với dữ liệu v1, dùng bản lưu hoặc build ef21273 tách biệt. Không tiếp tục một bộ v1 bằng runner v2. Xem [hồ sơ VER16](../../Viet_bao/journal/ver16/README.md).
