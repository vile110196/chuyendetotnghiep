# Tuần 2 · Rà soát dữ liệu và ba baseline

Đề cương nêu LightGCN, TGN và MBGCN. Bảng dưới đây giữ riêng số liệu xếp hạng từng sự kiện trong hai báo cáo tiến độ và số liệu mua hàng theo ngày của lần tái lập đồ án. Hai cột dùng tập đích và danh mục ứng viên khác nhau.

| Baseline | Báo cáo tiến độ, Recall@20 / NDCG@20 theo sự kiện | Taobao 5.000 người, Recall@20 / NDCG@20 theo ngày |
| --- | --- | --- |
| LightGCN | 0,00347720 / 0,00127833 | 0,004707 / 0,002461 |
| TGN-style | 0,00114216 / 0,00043868 | 0,000622 / 0,000196 |
| MBGCN rút gọn | Bảng báo cáo tiến độ chưa ghi dòng MBGCN | 0,002202 / 0,001460 |

- **Theo sự kiện.** Đọc bảng mô hình và giao thức trong `Bao_cao_1_TGN_TGAT.docx` và `Bao_cao_2_DIF_SR_DGSR.docx` đã cung cấp. Mỗi sự kiện có một sản phẩm đích, xếp hạng trên 3.490.684 ứng viên Train. Đích ngoài danh mục đóng góp 0 và vẫn thuộc mẫu số.
- **Theo ngày.** Giá trị làm tròn sáu chữ số từ `evidence/repro_e2e/taobao_full5k/test.csv` trong hồ sơ tái lập đồ án. Mỗi seed có 1.741 truy vấn Test, danh mục 169.226 sản phẩm Train. Dùng trung bình seed 13, 42 và 73. Notebook 04 ghi kết quả mới theo cấu hình của lần chạy.
- **Triển khai.** `lightgcn` lan truyền trên đồ thị tiền tố. `tgn` cập nhật GRU trên nhóm timestamp với embedding đối tác tĩnh. `mbgcn` lan truyền từng kênh hành vi và gộp có trọng số. Hai biến thể sau được ghi nhãn rút gọn theo mã đồ án.

## Kiểm tra ở Notebook 02

1. Đếm dòng trước và sau lọc. Giữ ID dương, bốn hành vi và chín ngày UTC+8. Các tương tác hợp lệ lặp được bảo toàn.
2. Xuất ba tập Parquet. Với cohort lấy mẫu, danh sách người được chọn từ sáu ngày Train rồi áp dụng cho ba tập.
3. Tạo mapping, danh mục và đồ thị Train. Kiểm tra độ phủ đích mua và đếm OOV trên Validation và Test.
4. Xuất thống kê hành vi từ Train và snapshot 6, 12, 24 giờ. Loại nhóm đồng timestamp khỏi phân tích chuyển hướng giữa các hành vi khi thứ tự thực tế không xác định được.

Mốc toàn nguồn trong hồ sơ đồ án gồm 100.150.807 dòng CSV, giữ 100.095.231. Số sự kiện Train/Validation/Test lần lượt là 61.795.767, 10.859.436 và 27.440.028. Khi chạy Taobao chính thức, `--strict` xác nhận các mốc này. Dùng dữ liệu tổng hợp để kiểm chứng đường chạy độc lập.
