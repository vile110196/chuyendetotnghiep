# Kịch bản demo chuyên đề · 6 phút

Chạy trước Notebook 02 và 04 ở chế độ dữ liệu tổng hợp. Mở sẵn bốn notebook trên máy đã cài Python và các gói yêu cầu. Giữ kernel dùng chung cấu hình đầu ra. Nếu trình bày bảng Taobao, mở thêm [bảng đối chiếu](docs/TUAN_02_DOI_CHIEU.md) để giải thích khác biệt giao thức.

| Mốc | Mở và thao tác | Lời trình bày gợi ý |
| --- | --- | --- |
| 00:00–00:45 | Notebook 01, bảng bốn công trình | “TGN gợi ý cách lưu bộ nhớ. TGAT gợi ý cách dùng độ trễ trong attention. DIF-SR và DGSR cho hai hướng thử tiếp về thông tin phụ và ngữ cảnh liên chuỗi.” |
| 00:45–02:00 | Notebook 02, chạy cell manifest và bảng ba tập | “CSV có bốn loại hành vi. Nhóm dùng sáu ngày Train, một ngày Validation và hai ngày Test. Mapping dựng từ Train. Đích mua ngoài danh mục vẫn vào mẫu số Recall.” Chỉ các hàng `sample` và độ phủ đích. |
| 02:00–03:15 | Notebook 03, mở phần kiến trúc và chạy forward | “Time2Vec mã hóa độ trễ. GATv2 gom thông điệp từng hành vi, rồi attention kết hợp các hành vi. GRU cập nhật bộ nhớ và cổng trộn bộ nhớ với biểu diễn mới.” Chỉ `gate` và kích thước hai tensor đầu ra. |
| 03:15–04:45 | Notebook 04, mở bảng so sánh và `best_epoch` | “BPR đặt điểm mẫu dương cao hơn mẫu âm. Nhóm lấy epoch có NDCG@20 Validation cao nhất. Khi chấm Test, nhóm giữ trọng số cố định và cập nhật lịch sử sau mỗi ngày.” Đọc tên cả bốn mô hình và nói rõ chế độ dữ liệu đang chiếu. |
| 04:45–05:40 | Notebook 04, chạy cell Top-10 cho người trong Train và người ngoài Train | “Đây là danh sách của M0 lúc đầu ngày 01/12/2017, lấy từ checkpoint vừa chọn. Ở ca ngoài Train, cờ fallback bật và danh sách xếp theo độ phổ biến từ lịch sử đã quan sát.” Chỉ `cutoff`, `items` và `fallback`. |
| 05:40–06:00 | Kết luận | “Chuyên đề hoàn thành kiến trúc M0 và quy trình tái lập. Chất lượng trên Taobao cần đọc kèm độ phủ, số truy vấn và cấu hình huấn luyện.” |

## Mở lại kết quả khi kernel chậm

Mở `outputs/notebook/demo/comparison.csv` và `outputs/notebook/demo/demo.json` đã tạo lúc tập thử. Có thể chạy lại truy vấn từ chế độ tổng hợp bằng lệnh dưới đây.

```powershell
.\.venv\Scripts\python.exe -m cdtn.demo outputs/notebook/demo/models/M0_13 --data outputs/notebook/demo/prepared --user 1 --day 6 -k 10
```

Nếu đổi mô hình hoặc dữ liệu, ghi lại mốc thời gian và mã ID từ JSON của lần chạy đó. Giá trị Top-1 của các mô hình và cohort có thể khác nhau.
