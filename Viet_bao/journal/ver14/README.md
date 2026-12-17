# PSTMO Journal ver14

[Word có năm nhóm Shape](PSTMO_JOURNAL_VER14_FULL_MANUSCRIPT.docx) ·
[PDF 17 trang](PSTMO_JOURNAL_VER14_FULL_MANUSCRIPT.pdf)

Bản này dùng [Word ver13](../ver13/PSTMO_JOURNAL_VER13_FULL_MANUSCRIPT.docx)
và dữ liệu đã lưu. Mỗi hình là một nhóm DrawingML đặt trong dòng. Đường, điểm,
mũi tên và hộp chữ đều là đối tượng Word. Để sửa nhãn, chọn nhóm rồi chọn
hộp chữ bên trong. Các đường thực nghiệm là đường gấp khúc vector dựng từ
mẫu đo. Nếu cần cập nhật dữ liệu, nên dựng lại thay vì kéo điểm bằng tay.

## Năm hình trong bài

| Hình | Trang PDF | Phạm vi và cách đọc |
| --- | --- | --- |
| 1 | 1 | R01, Theta*, lần lặp 1. Hai chiều dài cắt ưu tiên và hai đường cong được chọn. Xoay hệ tọa độ để cạnh chung nằm ngang, giữ góc và tỷ lệ. Ô (a) minh họa xung đột chiều dài, chưa chạy đối chứng tham lam. |
| 2 | 3 | Góc vuông với α = 0,30. Các điểm điều khiển theo (1), đường cong theo (2), tích κd theo (3) từ đạo hàm bậc một và bậc hai. Đây là ví dụ hình học. |
| 3 | 6 | Năm đường gốc Theta* của ma trận khảo sát. Hai ô tách các tuyến trùng đầu hoặc đích. Tường và kệ khớp ô chiếm chỗ trên bản đồ 240 × 160, độ phân giải 0,05 m. |
| 4 | 13 | R02, Theta*, một lượt mỗi phương án. So sánh Constrained và PSTMO trên vùng 0,8 ≤ x ≤ 2,8 m. Trục x và y của ô (a) có tỷ lệ khác nhau. Ô (b) dùng vận tốc góc chưa lọc của chính các mẫu ở ô (a), theo đồng hồ riêng của từng lượt. |
| 5 | 14 | Mỗi điểm là một trong 25 nhóm tuyến–bộ lập kế hoạch của bộ lặp. Chênh lệch bằng PSTMO trừ Constrained. Các ký hiệu khác nhau phân biệt chiều thay đổi của khoảng hở tham chiếu ngay cả khi in đen trắng. |

Các hình 1, 3, 5, 17 và 19 của ver13 là cơ sở cho năm hình mới. Đã bỏ
lưu đồ, sơ đồ kích thước đã có trong Bảng I, các biểu đồ lặp theo tuyến và
những hình tổng hợp trùng thông tin. Các bảng vẫn giữ số liệu đủ năm phương án
và toàn bộ chín lượt không đạt. Chú thích, số hình và phần diễn giải liên quan
được cập nhật. Văn bản và công thức còn lại kế thừa ver13.

## Nguồn số liệu

- Hình 1 dùng [nhật ký R01](../../../results/pstmo_journal_repeatability_20261011/thetastar/cross_aisle_transfer/cross_aisle_transfer_pstmo_r01.diagnostics.json).
- Hình 3 và 4 dùng [ma trận 125 lượt](../../../docs/warehouse_cross_aisles_5_routes/README.md).
  Đường và chuỗi thời gian lấy từ các JSON được đối chiếu với manifest.
  Trong đoạn rẽ của Hình 4 có 189 mẫu Constrained và 188 mẫu PSTMO.
  Cực đại trị tuyệt đối vận tốc góc tương ứng 0,112 và 0,053 rad/s chỉ
  mô tả đoạn trên. Đối chiếu cả năm phương án dùng các Bảng VII, VIII
  và XV–XX. Không dùng cực đại cục bộ thay số liệu toàn tuyến ở Bảng XIX.
- Hình 5 dùng [chênh lệch nhóm](../../../results/pstmo_journal_repeatability_20261011/analysis/block_differences.csv)
  của [bộ lặp](../../../results/pstmo_journal_repeatability_20261011/README.md).
  Tham khảo [phân tích ở ver13](../ver13/README.md) về 118 cặp cùng đạt
  và trung bình đều 25 nhóm. Không chạy thêm thí nghiệm hay kiểm định.

## Dựng và xác minh

[Script dựng](../../../tools/build_journal_full_v14.py) chứa hình và phần
biên tập theo chỉ số đoạn của Word nguồn đã khóa hash.
[Hồ sơ kiểm tra](verification.json) ghi hash các nguồn, số nhóm và số Shape.
Từ gốc repo, dùng Python 3.12 của môi trường Documents với lxml và Pillow.

```bash
export PYTHONNOUSERSITE=1
P="$HOME/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/bin/python"
"$P" tools/build_journal_full_v14.py --check
python3 tools/check_repository_docs.py
git diff --check
```

Chạy không có `--check` để tạo Word và hồ sơ mới. Script dừng nếu Word đã
được sửa tay khác hash lần dựng cuối. Để render lại với Times New Roman
trong môi trường đã dùng, chạy tiếp các lệnh sau và xem lại từng trang
trước khi cập nhật PDF.

```bash
S="$HOME/.codex/plugins/cache/openai-primary-runtime/documents/26.1116.12020/skills/documents"
Q=$(mktemp -d)
FONTCONFIG_FILE="$PWD/Viet_bao/journal/ver12/render_fonts.conf" \
  "$P" "$S/render_docx.py" Viet_bao/journal/ver14/*.docx \
  --output_dir "$Q" --width 845 --height 1195 --emit_pdf
```

Đã xem 17 trang của bản xuất bằng LibreOffice đi kèm runtime, kiểm tra
nhãn, chú thích và khoảng cách giữa các ký hiệu. Cấu trúc Word có 5 nhóm,
335 Shape, gồm 121 hộp chữ. Không có hình raster. XML của 23 bảng và
các biểu thức toán được đối chiếu với ver13, giữ chín công thức đánh số,
54 tài liệu và thứ tự trích dẫn. Chưa kiểm tra trực tiếp trong Microsoft Word.
Font hoặc trình đọc khác có thể làm thay đổi phân trang.

SHA-256 của PDF đã kiểm tra là
`6d4211aea9aa1c09a187946960b37326d0d61f08ff8112d1128575990ef4352b`.
