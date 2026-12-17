# Thử nghiệm bộ chọn, giao thức v2

59 trace từ overlay riêng, 51 bản ghi chốt và 8 thiếu thông tin điều phối. Chỉ ghép chính khi có cả mã băm đường và mã băm cấu hình. Không gán mã cấu hình cho lượt thiếu. Ba lần gián đoạn trước đó được giữ riêng trong interrupted_attempts. plan.json xác định danh sách thử, sources.json xác định nội dung nguồn. Các tệp Python và C++ ở gốc là bản lưu để đối chiếu. Chạy script từ thư mục journal theo [quy trình](../../Viet_bao/journal/ver16/EXPERIMENT_REPRODUCIBILITY.md). Xem [phân tích tách thành phần](../../Viet_bao/journal/ver16/ABLATION_STUDY_REPORT.md).
