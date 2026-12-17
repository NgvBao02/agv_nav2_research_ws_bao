# PSTMO Journal ver13

**Phối hợp các thao tác chuyển hướng liên tiếp cho robot vi sai trong kho bằng PSTMO**

- [Bản Word có thể biên tập](PSTMO_JOURNAL_VER13_FULL_MANUSCRIPT.docx)
- [Bản PDF 21 trang](PSTMO_JOURNAL_VER13_FULL_MANUSCRIPT.pdf)

Bản này dùng [Word ver12](../ver12/PSTMO_JOURNAL_VER12_FULL_MANUSCRIPT.docx)
làm nguồn. Tên Việt và Anh đều được đổi để nêu trực tiếp quyết định mà PSTMO
giải quyết. Giữ tóm tắt và từ khóa tiếng Việt, hai cột A4, 23 bảng, chín công
thức đánh số và [54 tài liệu theo thứ tự ver12](../../../REFERENCES/VER12/README.md).
Hai hình mới đưa tổng số hình lên 20. Hình 1–17 cũ thành 2–18, hình 18 cũ
thành 20. Vị trí dẫn nguồn trong hồ sơ ver12 chỉ áp dụng cho ver12.

## Cách đọc các thay đổi

| Vị trí trong PDF | Điều cần kiểm tra |
| --- | --- |
| Trang 1, Hình 1 | Hai phần cắt ưu tiên có thể chồng lấn dù từng chuyển tiếp được giữ ở mỗi góc. Hai phần cắt ngắn hơn giữ được cả hai đường cong. |
| Trang 2 và 4–5, I-E và II-E | Biến quyết định, giới hạn chiều dài, lý do giữ nhiều phương án và phạm vi tối ưu của DP. |
| Trang 8–16, III-B đến III-G | Khi nào lợi ích thời gian đi kèm giảm khoảng hở hoặc tăng RMSE, mức chênh so với Simple và Constrained. |
| Trang 17–18, III-H | Tần suất loại cặp trạng thái, kết quả lặp và Hình 19 về thay đổi đồng thời của các chỉ số. |
| Trang 19–20, III-I và IV | Chín lượt không đạt, ý nghĩa đối với giao nhận hàng, khoảng hở khi chạy và chi phí phục hồi còn phải đo. |

Cách tổ chức phần mở đầu tham khảo cách [Ratliff và cộng sự, CHOMP, mục I](https://www.cs.cmu.edu/~mzucker/icra09-chomp.pdf)
đặt vấn đề từ một hạn chế cụ thể của đường đầu vào và cách
[Macenski và cộng sự, Regulated Pure Pursuit, mục 1](https://arxiv.org/pdf/2305.20026)
nối một quyết định của thuật toán với điều kiện sử dụng.
[Blažič và cộng sự về đường Bézier trong kho](https://doi.org/10.1016/j.ifacol.2023.10.578)
là đối chiếu về biến quyết định và vai trò của thời gian. Các nguồn này
đã có trong danh mục ở [20], [31] và [27]. Bằng chứng về PSTMO đến từ dữ liệu
của dự án.

## Dữ liệu và giới hạn

Giữ riêng [khảo sát năm tuyến](../../../docs/warehouse_cross_aisles_5_routes/README.md)
và [bộ lặp 250 lượt](../../../results/pstmo_journal_repeatability_20261011/README.md).
Không chạy lại mô phỏng hay các kiểm định. Hai phân tích mô tả bổ sung dùng
dữ liệu đã lưu, không tạo quan sát mới.

- [Nhật ký dùng cho Hình 1](../../../results/pstmo_journal_repeatability_20261011/thetastar/cross_aisle_transfer/cross_aisle_transfer_pstmo_r01.diagnostics.json)
  là R01, Theta*, lần thứ nhất của bộ lặp. Hai góc đầu có ba trạng thái mỗi góc.
  Phần cắt ưu tiên là 0,800 m, phần cắt được chọn là 0,405116 m mỗi bên.
  Đồ thị phía trên chỉ minh họa ghép hai phần cắt ưu tiên, chưa có thí nghiệm
  chạy bộ chọn tham lam.
- Trên 125 nhật ký PSTMO chính thức, cộng tích số trạng thái của từng cặp lớp
  liền kề rồi trừ tổng `compatible_edges`. Có 1.565 trong 4.730 cặp không
  tương thích. Đây là số tổ hợp giữa hai lớp, bao gồm đầu vào lặp. Nó không
  đo số thất bại tránh được hay hiệu quả nhân quả của DP. Xem
  [cách đếm cạnh](../../../src/adaptive_pivot_g2/src/path_optimization.cpp)
  và [nguồn nhật ký](../../../src/adaptive_pivot_g2_nav2/src/adaptive_pivot_g2_smoother.cpp).
- Hình 19 ghép từng nhóm theo khóa tuyến và bộ lập kế hoạch trong
  [bảng chênh lệch](../../../results/pstmo_journal_repeatability_20261011/analysis/block_differences.csv).
  Trong 18 nhóm có cả hai hiệu âm, khoảng hở giảm ở 11, tăng ở 5 và giữ nguyên
  ở 2. Sáu nhóm chỉ giảm thời gian, một nhóm chỉ giảm RMSE. So sánh dấu
  trên số gốc, không áp ngưỡng ý nghĩa thực tiễn và không suy rộng thành
  xác suất cho kho mới.
- Trung bình riêng của từng phương án ở Tóm tắt và III-H dùng 118 cặp
  cùng đạt, tính trong từng nhóm rồi lấy trung bình đều 25 nhóm theo (9).
  Vì số cặp hợp lệ mỗi nhóm khác nhau, các giá trị này khác trung bình gộp
  từng phương án trong README của bộ lặp. Hiệu khớp số liệu nhóm ở Bảng XXI.
  Khoảng hở đo trên đường tham chiếu. Không suy ra độ an toàn liên tục,
  năng suất đội xe hay ưu thế tỷ lệ đạt.

## Tái tạo và kiểm tra

[Nguồn chỉnh sửa](revision.md) thay các đoạn có chỉ số cố định của ver12.
Các khóa có hậu tố dùng cho đoạn bổ sung, khóa `figure` ghi chú thích mới.
[Script dựng](../../../tools/build_journal_full_v13.py) xác minh hash đầu vào,
ghép lại dữ liệu, dựng hai hình, kiểm tra XML bảng, công thức, hình cũ,
bố cục section và thứ tự trích dẫn. [Hồ sơ kiểm tra](verification.json)
lưu các phép đếm, trung bình và hash. Dùng Python 3.12 với python-docx 1.2.0,
lxml 6.1.1, Pillow 13.0.0 và bộ Times New Roman trong
`~/.local/share/fonts/pstmo-times/` của môi trường dựng.

Từ gốc repo, kiểm tra mà không ghi tệp bằng các lệnh sau.

```bash
export PYTHONNOUSERSITE=1
P="$HOME/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/bin/python"
"$P" tools/build_journal_full_v13.py --check
python3 tools/check_repository_docs.py
git diff --check
```

Khi chủ động biên tập, bỏ `--check` để tạo lại Word và hồ sơ kiểm tra.
Script từ chối thay Word có sửa tay khác hash đã lưu. Để xuất PDF sau khi
dựng lại, dùng môi trường Documents có LibreOffice đi kèm và cấu hình font
của ver12. Điều chỉnh đường dẫn theo phiên bản runtime nếu cần.

```bash
S="$HOME/.codex/plugins/cache/openai-primary-runtime/documents/26.1116.12020/skills/documents"
Q=$(mktemp -d)
FONTCONFIG_FILE="$PWD/Viet_bao/journal/ver12/render_fonts.conf" \
  "$P" "$S/render_docx.py" Viet_bao/journal/ver13/*.docx \
  --output_dir "$Q" --width 845 --height 1195 --emit_pdf
```

Kiểm tra các trang trong thư mục tạm trước khi cập nhật PDF đi kèm Word.
Bản giao ngày 17/12/2026 đã xem các trang 1–21, kiểm tra nhãn và bố cục
hai hình mới, bảng, công thức và tài liệu tham khảo. Phân trang có thể thay
đổi khi mở bằng Microsoft Word hoặc thiếu font. SHA-256 của PDF đã xem
là `f98903cfa5a027d338f12a17d6f8314aeb8daf06770c811b0d602bb285a0c5df`.
