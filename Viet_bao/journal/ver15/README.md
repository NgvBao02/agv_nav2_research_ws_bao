# PSTMO Journal ver15

[Bản Word với 18 hình chỉnh sửa được](PSTMO_JOURNAL_VER15_FULL_MANUSCRIPT.docx) ·
[Bản PDF 21 trang](PSTMO_JOURNAL_VER15_FULL_MANUSCRIPT.pdf)

Bản này giữ đúng chủ đề và thứ tự 18 hình của [ver12](../ver12/README.md).
Phần văn kế thừa [ver13](../ver13/README.md), được biên tập lại để giải thích
các ký hiệu, cơ chế phân bổ chiều dài cạnh chung, lợi ích và giới hạn quan sát
được trong mô phỏng. Ví dụ hai góc đầu R01 và phân tích 18/25 nhóm cùng
giảm thời gian và RMSE nằm trong văn bản. Hai hình riêng của ver13 dành cho
các phân tích này đã được bỏ để khớp danh mục ver12.

Mỗi hình là một nhóm Shape trong dòng. Trong Word, chọn nhóm rồi chọn
đối tượng bên trong để sửa nhãn hoặc nét vẽ. Các đường dữ liệu là đường
gấp khúc vector theo mẫu đo. Muốn thay đổi số liệu, cập nhật nguồn và dựng
lại hình để bảo toàn tỷ lệ. Lưu bản chỉnh tay riêng nếu cần dựng lại.

## Đối chiếu hình và dữ liệu

| Hình | Trang PDF | Nội dung |
| --- | --- | --- |
| 1 | 2 | Vị trí PSTMO giữa bộ lập kế hoạch và RPP. Khung nét đứt bao quanh các bước hậu xử lý. |
| 2 | 3 | Bézier bậc năm theo (1)–(2). Ví dụ góc 90°, α = 0,30 và hai hướng tiếp tuyến 27° và 117°. Đây là hình minh họa hình học. |
| 3 | 5 | Hình bao, trục bánh, hướng thân xe và chiều các vận tốc. Khoảng cách bánh của PSTMO là 0,2548 m. Bảng I ghi cả giá trị hiệu dụng trong mô phỏng. |
| 4 | 6 | Đường gốc Theta* trên bản đồ 0,05 m/ô. Hai ô tách các tuyến chung điểm đầu hoặc đích. |
| 5–14 | 8–14 | R01–R05, mỗi tuyến có một hình đường tham chiếu và một hình kết quả theo bộ lập kế hoạch. Dấu × và gạch chéo giữ lại hai lượt không đạt trong khảo sát. |
| 15 | 15 | Hiệu PSTMO trừ từng đối chứng. Thời gian và RMSE chỉ dùng cặp cùng đạt. Độ cong tham chiếu dùng 25 cặp cho mỗi đối chứng. |
| 16 | 16 | R02 với Theta*. Từng hàng ghép vùng rẽ 0,7–2,8 m theo x và 0,4–1,4 m theo y với vận tốc góc chưa lọc trên toàn hành trình. |
| 17 | 18 | Mỗi chỉ số có 25 điểm theo tuyến và bộ lập kế hoạch. Tính hiệu PSTMO trừ Constrained theo cặp cùng đạt rồi lấy trung bình từng nhóm. |
| 18 | 19 | Sai số cuối trên thang logarit của 250 lượt lặp. Vị trí ngang trong mỗi cột chỉ để tránh chồng điểm. Bảng XXIII phân biệt bảy lượt không đạt của bộ lặp với hai lượt trong khảo sát. |

Hình 4–16 dùng [khảo sát 125 lượt](../../../docs/warehouse_cross_aisles_5_routes/README.md).
Ở các hình đường tham chiếu, mũi tên đen tại A và B lấy hướng từ trường
`start` và `goal`, đo từ chiều dương trục x. Mũi tên màu trong vùng phóng
to lấy chiều tăng thứ tự mẫu `selected_path_xy`. Cửa sổ 2,30 × 1,44 m
đặt tại mẫu PSTMO xa đỉnh đường gốc gần nhất theo quy tắc của ver12.
Các đường đi trùng nhau ở những đoạn có tọa độ gần nhau. Hình 16 dùng
`ground_truth_state_trace` để đối chiếu quỹ đạo đo với đường tham chiếu.

Hình 17–18 dùng [bộ lặp 250 lượt](../../../results/pstmo_journal_repeatability_20261011/README.md),
cụ thể là [hiệu theo nhóm](../../../results/pstmo_journal_repeatability_20261011/analysis/block_differences.csv)
và [kết quả từng lượt](../../../results/pstmo_journal_repeatability_20261011/analysis/trial_metrics.csv).
Xem [phân tích ver13](../ver13/README.md) về 118 cặp cùng đạt, khoảng hở
tham chiếu và cách đếm 1.565 cặp trạng thái không tương thích. Không chạy
thêm mô phỏng hay kiểm định.

## Dựng và kiểm tra

[Script dựng](../../../tools/build_journal_full_v15.py) dùng Word ver13,
Word ver12 để đối chiếu, các hàm DrawingML của [ver14](../../../tools/build_journal_full_v14.py)
và các tệp có mã băm trong [hồ sơ kiểm tra](verification.json).
Từ gốc repo, dùng Python có lxml, NumPy và Pillow.

```bash
export PYTHONNOUSERSITE=1 PYTHONDONTWRITEBYTECODE=1
P="$HOME/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/bin/python"
"$P" tools/build_journal_full_v15.py --check
python3 tools/check_repository_docs.py
git diff --check
```

Bỏ `--check` để dựng Word và hồ sơ mới. Script dừng khi phát hiện bản
Word đã thay đổi ngoài lần dựng cuối. Để xuất PDF kiểm tra bằng LibreOffice
và phông Times New Roman trong môi trường Documents, chạy tiếp như sau.

```bash
S=$(find "$HOME/.codex/plugins/cache/openai-primary-runtime/documents" -name render_docx.py | sort -V | tail -1)
Q=$(mktemp -d)
FONTCONFIG_FILE="$PWD/Viet_bao/journal/ver12/render_fonts.conf" \
  "$P" "$S" Viet_bao/journal/ver15/PSTMO_JOURNAL_VER15_FULL_MANUSCRIPT.docx \
  --output_dir "$Q" --width 820 --height 1160 --emit_pdf
```

Đã xem 21 trang, kiểm tra riêng các góc và nhãn khi phóng to. Bản Word có
18 nhóm với 1.905 Shape, trong đó có 504 hộp chữ. PDF không có ảnh raster.
Đã so sánh XML của 23 bảng và các biểu thức toán với cả ver12 và ver13,
kiểm tra chín công thức đánh số, 54 tài liệu và thứ tự trích dẫn.
Chưa mở trực tiếp trong Microsoft Word. Phân trang có thể thay đổi theo
phông cài trên máy và trình đọc.

SHA-256 của PDF đã kiểm tra là
`cf0a1acca144aa6db7453d0537f6be3e0f2755a5aa663ffd11b30ef4c5842489`.
