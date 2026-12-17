# Tái lập thí nghiệm và bản thảo

Thao tác từ gốc workspace trên Ubuntu, ROS 2 Jazzy, Gazebo, Nav2. Cần lịch sử Git, dữ liệu nguồn, bộ font và các phụ thuộc ở [lệnh workspace](../../../docs/agent/COMMANDS.md). Dùng bản sao làm việc riêng khi tái tạo evidence hoặc Word. Script ghi mới đầu ra dẫn xuất, không ghi vào JSON của trial. Dùng Python hệ thống cho ROS, NumPy, SciPy, Pillow, lxml và pytest. Cần g++, gtest, nlohmann-json, cppcheck, Poppler và colcon. Dùng tên thư mục chưa tồn tại cho lần chạy mới.

## Kiểm chứng từ bản lưu

Trong shell Bash đã build workspace hiện tại theo hướng dẫn ở trên, đặt các biến sau. Các shell khác cũng cần đặt biến đường dẫn.

```bash
o=Viet_bao/journal/ver16
s="$o/scripts"
e=results/pstmo_simple_ver16_20261217
w=results/pstmo_theta_ver16_20261217
v=results/pstmo_pilot_ver16_20261217
T=$(mktemp -d)
export OPENBLAS_NUM_THREADS=1 PYTHONNOUSERSITE=1 PYTHONDONTWRITEBYTECODE=1
export ROS_AUTOMATIC_DISCOVERY_RANGE=LOCALHOST
source /opt/ros/jazzy/setup.bash
source install/setup.bash
for b in "$e" "$w" "$v"; do python3 "$s/archive.py" unpack "$b" || exit 1; done
python3 "$s/validate.py"
python3 "$s/statistics16.py"
python3 "$s/validate.py" simple "$e"
python3 "$s/validate.py" theta "$w"
python3 "$s/supplement.py" simple "$e"
python3 "$s/supplement.py" pilot "$v"
python3 "$s/sources.py"
python3 "$s/verify_snapshot.py"
```

unpack kiểm tra SHA-256 của bản nén và từng tệp, bổ sung tệp thiếu và dừng khi tệp đã có khác nội dung. check chỉ đọc. pack dùng một lần khi lập snapshot mới đúng tên. Bảng evidence/archive.csv chứa đường dẫn, băm bản ghi, đầu vào, cấu hình và từng đại lượng. Các cột chuyển động hậu tố 0 dùng protocol.json, tiếp đến hai kịch bản chung và thay từng ngưỡng. sources.py nhận diện nguồn bằng Git và dùng lại metadata Crossref đã có cho trích dẫn trùng. Nếu cần tra mới, tách riêng bản sao references.json trước khi chạy. Không bật Python -O vì có điều kiện kiểm tra bằng assert.

## Lõi và phát lại

Trong shell mới chỉ nạp /opt/ros/jazzy/setup.bash, giữ đường dẫn s và T tuyệt đối hoặc chạy ở gốc. Bộ kiểm tra package tải hai XSD từ ros-infrastructure/rep để giải quyết tra cứu schema XML. Không cần Gazebo ở bước này.

```bash
export ROS_DOMAIN_ID=102
bash "$s/regression.sh"
bash "$s/check_cpp.sh"
bash "$s/check_packages.sh" "$T/check"
for rev in before after; do python3 "$s/replay.py" "$rev" "$T/$rev" badpose; done
python3 "$s/replay.py" after "$T/fault" fault
python3 "$s/synthetic.py" "$T/fault" "$T"/{before,after}.{nan,quat}
python3 "$s/ablate.py" "$T/before" "$T/after"
python3 "$s/geometry.py" "$T/after"
```

before lấy ef21273. after dùng cây nguồn hiện tại, đối chiếu với 5c114e9. Dùng các đường Raw khảo sát và bản đồ 240 × 160 lưu tại evidence/costmap.json. capture.py là bộ đọc thụ động chạy trong cùng miền ROS khi có mô phỏng, xuất costmap.json tại thư mục mới. Không có snapshot costmap ở từng thời điểm cũ. Đối chiếu với quyết định PSTMO và tọa độ lưu giúp xác nhận phép phát lại. Thời gian bộ chọn phụ thuộc máy, cần giữ kết quả riêng của mỗi lần đo.

## Chạy mới trên Gazebo

Cấu hình tác vụ nằm trong docs/warehouse_cross_aisles_5_routes/scenarios.yaml và src/vacuum_robot_gazebo/config/nav2_params.yaml. Một lượt khởi động stack riêng. Không chạy hai runner dùng miền ROS trùng nhau. Chạy hai lệnh đầu dưới đây trong cây ef21273 đã build và nạp đúng install/setup.bash của nó. Dùng mã định danh mới ở mỗi lần chạy. Bản bổ sung Theta* thực tế dùng benchmark ef21273 trong overlay trên các gói mô phỏng gốc. Đối chiếu hash từng cặp sau chạy, không giả định đường Theta* ổn định.

```bash
id=$(date -u +%Y%m%dT%H%M%SZ)
python3 tools/run_journal_repeatability_study.py --output-root "results/simple_$id" \
  --repetitions 5 --workers 4 --methods simple
python3 tools/run_journal_repeatability_study.py --output-root "results/theta_$id" \
  --repetitions 5 --workers 4 --methods pstmo --planners ThetaStar \
  --scenarios cross_aisle_transfer wide_diagonal_transfer reverse_diagonal_transfer cross_to_picking_turn
```

Trong cây mới với Jazzy, dùng lệnh dưới đây để chạy riêng thí nghiệm bộ chọn. Lúc build chưa nạp overlay cũ. Sau đó nạp workspace và overlay theo đúng thứ tự. Số miền ROS khởi đầu là 30. So khớp nội dung sources.json của thư mục dựng với bản lưu, bỏ qua thứ tự khóa JSON.

```bash
python3 "$s/pilot_overlay.py" "$T/pilot"
source install/setup.bash
source "$T/pilot/install/local_setup.bash"
id=$(date -u +%Y%m%dT%H%M%SZ)
python3 "$s/run_pilot.py" "results/pilot_$id" "$T/pilot" --workers 4
```

plan.json ghi HEAD tại lúc thiết kế, khi có thay đổi chưa commit. sources.json ghi băm từng tệp thực sự được biên dịch. Kiểm tra selector từ log PILOT16. Không dùng số trạng thái DP trong diagnostics cho Equal và Greedy. missing_pilot.py chỉ chạy việc chưa có thư mục. recover_pilot.py là biên bản thao tác cho ba lượt gián đoạn cụ thể, không dùng để chạy mới. Các assertion đối chiếu của supplement.py dành cho snapshot trong repo. Nếu mẫu thiếu hay đầu vào khác ở một lần chạy mới, lập bảng ghép mới theo hash, không sửa dữ liệu để vượt kiểm tra.

Muốn kiểm định chính sách mới trên toàn bộ bộ lặp, dùng một shell không nạp overlay nghiên cứu, nạp bản build 5c114e9 rồi chạy lệnh sau. **Chưa chạy đủ đợt này**. Không ghép với 250 lượt cũ. Muốn phân tích A9 phải dùng sai số mẫu cuối trong lần chạy mới.

```bash
python3 tools/run_journal_repeatability_study.py \
  --output-root "results/repeat_v2_$(date -u +%Y%m%dT%H%M%SZ)" \
  --methods pstmo constrained --repetitions 5 --workers 4
```

## Dựng tài liệu

Dùng môi trường Python riêng có python-docx, lxml, NumPy, Pillow, latex2mathml 3.81.1 và mathml2omml 0.0.2. Dùng Word VER15 làm khuôn, dữ liệu đã kiểm tra để sửa các ô và dựng lại Hình 18 bằng hàm vẽ trong tools. Cần LibreOffice và font tương ứng. Có thể dùng render_docx.py với --emit_pdf để xuất cả ảnh rà trang như lần kiểm tra này.

```bash
export FONTCONFIG_FILE="$PWD/Viet_bao/journal/ver12/render_fonts.conf"
python tools/build_journal_full_v15.py --check
python "$s/manuscript.py"
python "$s/check_manuscript.py"
libreoffice -env:UserInstallation=file://"$T"/lo --headless --convert-to pdf --outdir "$T" "$o"/*.docx
pdftotext -layout "$T"/*.pdf "$T/readback.txt"
python3 tools/check_repository_docs.py
git diff --check
```

Thời gian ROS, tải CPU, thứ tự callback và bố cục trên bản Word khác máy có thể thay đổi. So sánh số liệu, nguồn, số ô và nhóm hình, không đòi tệp Word mới có cùng băm nhị phân.
