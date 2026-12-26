# Checklist chuyên đề tuần 1–4

| Tuần | Hạng mục | Notebook và bằng chứng |
| --- | --- | --- |
| 1 | Khảo sát TGN, TGAT, DIF-SR và DGSR. Chốt câu hỏi nghiên cứu và đầu vào dự đoán. | [Notebook 01](notebooks/01_Tuan_1_Khao_sat.ipynb) và [bảng khảo sát](docs/TUAN_01_KHAO_SAT.md). |
| 2 | Rà soát LightGCN, TGN và MBGCN theo đề cương. Đọc CSV, lọc, chia theo thời gian, xuất Parquet, tạo mapping từ Train và đo độ phủ đích. | [Notebook 02](notebooks/02_Tuan_2_Du_lieu_va_baseline.ipynb) và [đối chiếu giao thức](docs/TUAN_02_DOI_CHIEU.md). |
| 3 | Dựng Time2Vec, Temporal GATv2, Behavior Attention, Dynamic GRU và Adaptive Gate cho M0. | [Notebook 03](notebooks/03_Tuan_3_M0.ipynb), [mã kiến trúc](cdtn/model.py) và [kiểm thử](tests/test_chuyende.py). |
| 4 | BPR đa hành vi, huấn luyện M0 và ba baseline, chọn checkpoint theo Validation, chấm Test và trình diễn Top-K. | [Notebook 04](notebooks/04_Tuan_4_Huan_luyen_va_demo.ipynb), [mã huấn luyện](cdtn/run.py) và [kịch bản demo](KICH_BAN_DEMO.md). |

## Điều kiện nghiệm thu khi chạy lại

- [ ] Notebook 02 cho thấy số dòng trước và sau lọc, số sự kiện ba tập, phân bố hành vi và độ phủ danh mục. Snapshot 6/12/24 giờ giữ đủ sự kiện Train.
- [ ] Notebook 03 chạy forward qua snapshot và cho thấy hai tensor biểu diễn hữu hạn, trọng số attention và giá trị cổng.
- [ ] Notebook 04 chạy kiểm thử trước khi huấn luyện, tạo checkpoint và báo cáo cho đủ bốn mô hình. Validation và Test dùng chung tập truy vấn giữa các mô hình.
- [ ] Notebook 04 nạp lại checkpoint M0, in mốc dự đoán và Top-10. Ca ID ngoài Train bật cờ dự phòng.

Tick các mục sau khi hoàn tất trên máy dùng để trình bày. Lệnh cài đặt, cấu hình Taobao và vị trí đầu ra nằm trong [README](README.md).
