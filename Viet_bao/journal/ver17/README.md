# PSTMO · Journal VER17

**Hậu xử lý đường đi có xét tính khả thi chuyển động cho robot vi sai trong môi trường kho**

[Bản Word hai cột](PSTMO_JOURNAL_VER17_FULL_MANUSCRIPT.docx) · [Bản PDF tương ứng](PSTMO_JOURNAL_VER17_FULL_MANUSCRIPT.pdf)

VER17 biên tập nội dung từ [VER16](../ver16/README.md). Bản Word trong thư mục này là bản gốc để tiếp tục biên tập VER17. Bản PDF được xuất từ Word bằng LibreOffice với [cấu hình phông chữ của journal](../ver12/render_fonts.conf). Các chương trình dựng bản thảo ở thư mục VER16 chỉ tạo phiên bản cũ.

## Hồ sơ biên tập

| Tài liệu | Nội dung |
|---|---|
| [01 · Lập luận](01_LAP_LUAN.md) | Các bước giải thích còn thiếu, phép tính trên R01 và mười lượt tự kiểm tra. |
| [02 · Câu văn](02_CAU_VAN.md) | 48 trường hợp cần làm rõ đối tượng, điều kiện, đại lượng hoặc mẫu số. |
| [03 · Bảng đối chiếu](03_DOI_CHIEU.md) | Trích câu trước và sau, đánh số tương ứng với báo cáo 02. |
| [04 · Thuật ngữ và ký hiệu](04_THUAT_NGU_KY_HIEU.md) | Vai trò các phương pháp, 20 cặp khái niệm, ký hiệu và đơn vị. |
| [05 · Câu hỏi mở](05_CAN_XAC_MINH.md) | Những giới hạn của bằng chứng hiện có và đề xuất kiểm chứng. |

## Kiểm tra bản thảo

- Giữ hai dòng tên bài tiếng Việt, tên tiếng Anh, bốn phần chính, 18 nhóm hình Word, 23 bảng, 16 công thức đánh số và 54 tài liệu tham khảo. Các hình, công thức và cấu hình chia cột được đối chiếu với XML của VER16.
- Trong 696 ô của 23 bảng, chỉ tám ô tiêu đề thay đổi ký hiệu. Đối chiếu D_exec, N_ref, a_x và β theo báo cáo 04. Số liệu trong thân bảng được giữ nguyên.
- Khi thay đổi lời văn hoặc vị trí hình, kiểm tra lại các dẫn chiếu và xuất lại PDF từ Word. Xem riêng Hình 5 và ví dụ tính chiều dài cạnh chung ngay sau hình, các bảng có mẫu số khác nhau và Hình 18 trên thang logarit.

## Phạm vi dữ liệu

Không phát sinh thử nghiệm mới. Xem [quy trình tái lập](../ver16/EXPERIMENT_REPRODUCIBILITY.md), [kiểm chứng dữ liệu](../ver16/DATA_VALIDATION_REPORT.md), [phân tích thống kê](../ver16/STATISTICAL_ANALYSIS_REPORT.md) và [đối chứng thành phần](../ver16/ABLATION_STUDY_REPORT.md).

Khảo sát 125 lượt, thí nghiệm lặp chính 250 lượt và so sánh bổ sung với Simple dùng tiêu chí dừng theo ba lần đọc. Thí nghiệm vòng kín thay quy tắc chọn chuỗi dùng ba mẫu mới có dấu thời gian tăng. Giữ hai giao thức riêng. Chênh lệch thực thi của PSTMO so với Constrained được tính trên 118 cặp hoàn thành, lấy trung bình đều theo 25 nhóm. Tỷ lệ hoàn thành dùng đủ 125 cặp. Kết quả phát lại trên đồ thị chỉ đánh giá bước lựa chọn.
