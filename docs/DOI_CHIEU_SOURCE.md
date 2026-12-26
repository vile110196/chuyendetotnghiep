# Đối chiếu mã chuyên đề với đồ án

Mã Python dùng trong các notebook lấy trực tiếp từ commit [`0394b64` của đồ án TAMB-DGNN](https://github.com/vile110196/-vile110196-doantonnghiep/tree/0394b64464deed270b4a231bf1a77478ef1ff566). Hai bộ mã dùng cùng cách đọc CSV, lọc, chia theo thời gian, ánh xạ ID, khởi tạo mô hình, huấn luyện, đánh giá và nạp checkpoint. Notebook, cấu hình trình diễn và checklist giới hạn công việc ở tuần 1–4.

| Notebook | Mã gốc gọi từ notebook | Phần phục vụ chuyên đề |
| --- | --- | --- |
| 01 | `cdtn/ranking.py` | Khảo sát bốn công trình và bài tập nhỏ về Recall, HR và NDCG. |
| 02 | `cdtn/prepare.py`, `cdtn/data.py`, `cdtn/verify_full.py`, `tools/cdtn_snapshots.py`, `tools/cdtn_temporal_eda.py` | Chọn hồ sơ dữ liệu tổng hợp hoặc Taobao, hiển thị đếm dòng, độ phủ và số cạnh snapshot. |
| 03 | `cdtn/model.py`, `cdtn/data.py`, `cdtn/run.py` | Chỉ định M0 và minh họa forward qua một snapshot Train. |
| 04 | `cdtn/run.py`, `cdtn/model.py`, `cdtn/baselines.py`, `cdtn/ranking.py`, `cdtn/demo.py` | Gọi bốn mô hình với `--models M0 lightgcn tgn mbgcn`, tổng hợp bảng và hiển thị Top-10. |

`cdtn/reader.py` và `cdtn/intent.py` là phụ thuộc trực tiếp của mã gốc. `tools/chuyende.py` đặt phạm vi chạy, tạo CSV tổng hợp và kiểm tra dữ liệu minh họa. Với dữ liệu Taobao, mã đọc, lọc và chia tập nằm trong `cdtn/prepare.py`, cùng tệp và cùng điều kiện như đồ án.

Đối chiếu nội dung 14 module với commit gốc sau khi chuẩn hóa ký tự xuống dòng. Trên cùng mẫu Taobao 500 người với seed 13, một epoch và embedding 16 chiều, hai source cho cùng danh mục ứng viên và cùng kết quả theo từng truy vấn của bốn mô hình trên 65 truy vấn Validation và 185 truy vấn Test. Demo M0 trả cùng Top-10 và thứ tự. Chênh lệch tuyệt đối lớn nhất giữa các trọng số khi huấn luyện lại trên CPU khoảng `2,12e-7`. Bảng điểm nằm trong [README](../README.md#5-kết-quả-kiểm-tra-bản-chuyên-đề).
