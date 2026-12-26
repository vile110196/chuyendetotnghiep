# Chuyên đề TAMB-DGNN · Tuần 1–4

Bốn notebook đi từ khảo sát TGN, TGAT, DIF-SR và DGSR đến dữ liệu Taobao, kiến trúc TAMB-DGNN Base (M0), kiểm thử, huấn luyện và demo Top-K. M0 chạy cùng ba baseline theo đề cương gồm LightGCN, TGN-style và MBGCN rút gọn. Demo chạy trong notebook hoặc bằng Python CLI.

## 1. Cài đặt

Dùng Python 3.11 và chạy các lệnh từ thư mục chứa `README.md`. Cấu hình mặc định chạy trên CPU. Sau khi cài các gói, chế độ demo chạy ngoại tuyến.

```powershell
git clone https://github.com/vile110196/chuyendetotnghiep.git
cd chuyendetotnghiep
py -3.11 -m venv .venv
$py = '.\.venv\Scripts\python.exe'
& $py -m pip install -r requirements.txt
& $py -m ipykernel install --prefix .venv --name chuyendetotnghiep --display-name 'Python (Chuyen de TAMB)'
& $py -m jupyterlab
```

Trên Linux hoặc macOS, dùng `python3.11 -m venv .venv` và thay `$py` bằng `.venv/bin/python`. Trong JupyterLab, chọn kernel **Python (Chuyen de TAMB)**. PyCharm cũng có thể mở `.ipynb` với interpreter `.venv`.

## 2. Chạy theo checklist

Mở lần lượt từng notebook và chọn **Run All**. Dùng chung các biến môi trường cho cả bốn notebook. Khởi động lại JupyterLab sau khi đổi biến ở PowerShell để kernel nhận cấu hình mới.

| Tuần | Notebook | Việc kiểm tra |
| --- | --- | --- |
| 1 | [Khảo sát](notebooks/01_Tuan_1_Khao_sat.ipynb) | Bốn công trình, RQ, một ví dụ tính tay Top-K. |
| 2 | [Dữ liệu và baseline](notebooks/02_Tuan_2_Du_lieu_va_baseline.ipynb) | CSV, số dòng hợp lệ, ba split, Parquet, 6/12/24 giờ, mapping từ Train, OOV và kết quả tham chiếu. |
| 3 | [Kiến trúc M0](notebooks/03_Tuan_3_M0.ipynb) | Mã hóa thời gian, truyền tin, attention theo hành vi, GRU và Adaptive Gate. |
| 4 | [Huấn luyện và demo](notebooks/04_Tuan_4_Huan_luyen_va_demo.ipynb) | BPR, pytest, checkpoint tốt nhất theo Validation, điểm Test, Top-10 và fallback. |

### Chạy nhanh bằng dữ liệu tổng hợp

Với cấu hình mặc định, Notebook 02 sinh CSV kiểm thử có 12 người Train, 36 sản phẩm Train, dòng lặp, dòng sai và đích OOV. Notebook 04 chạy bốn mô hình với một epoch và seed 13. Các chỉ số của chế độ này minh họa luồng thực thi. Dùng đầu ra Taobao để báo cáo chất lượng mô hình.

Chạy cùng quy trình trong PowerShell khi cần kiểm tra nhanh.

```powershell
& $py -m tools.chuyende prepare
& $py -m pytest -q
& $py -m tools.chuyende train
& $py -m cdtn.demo outputs/notebook/demo/models/M0_13 --data outputs/notebook/demo/prepared --user 1 --day 6 -k 10
```

### Dùng CSV Taobao gốc

Tải `UserBehavior.csv` từ [Alibaba Tianchi](https://tianchi.aliyun.com/dataset/649), giải nén và lưu dưới `data/taobao.csv`. CSV gồm `user_id,item_id,category_id,behavior,timestamp` theo đúng thứ tự, với timestamp Unix tính bằng giây. Sau đó cấu hình và mở JupyterLab từ cùng cửa sổ.

```powershell
$env:CDTN_CSV = 'data/taobao.csv'
$env:CDTN_WORK = 'outputs/notebook/taobao_5k'
$env:CDTN_USERS = '5000'
$env:CDTN_EPOCHS = '2'
$env:CDTN_SEEDS = '13,42,73'
& $py -m jupyterlab
```

| Biến môi trường | Mặc định | Công dụng |
| --- | --- | --- |
| `CDTN_CSV` | CSV tổng hợp tạo tại chỗ | Đường dẫn CSV chính thức để dùng chế độ Taobao. |
| `CDTN_WORK` | `outputs/notebook/demo` hoặc `outputs/notebook/taobao` | Thư mục đầu ra. Đặt đường dẫn mới khi đổi nguồn, mẫu hoặc cấu hình huấn luyện. |
| `CDTN_USERS` | `0` với dữ liệu tổng hợp, `5000` với Taobao | Cohort chọn từ Train. `0` giữ toàn bộ, gồm người ngoài Train. Danh mục rất lớn khi dùng toàn nguồn. |
| `CDTN_ETL` | `duckdb` | Dùng `spark` sau khi cài `requirements-spark.txt`. |
| `CDTN_EPOCHS` | `1` với dữ liệu tổng hợp, `2` với Taobao | Tối đa epoch mỗi lượt. |
| `CDTN_SEEDS` | `13` | Các seed cách nhau bằng dấu phẩy. Với `13,42,73`, mỗi mô hình có ba lượt và xuất SD mẫu. |

Với CSV chính thức, có thể chạy kiểm chứng PySpark toàn nguồn và đối chiếu số lần xuất hiện từng bản ghi bằng DuckDB trước khi lấy mẫu. Cần đủ dung lượng chứa CSV và các Parquet trung gian. Trên Windows, Spark ghi Arrow theo lô qua PyArrow nếu thiếu Hadoop writer.

```powershell
& $py -m pip install -r requirements-spark.txt
& $py -m cdtn.prepare data/taobao.csv outputs/taobao_spark_audit --engine spark --users 0 --strict
& $py -m cdtn.verify_full data/taobao.csv outputs/taobao_spark_audit outputs/taobao_spark_audit.json
```

## 3. Giao thức đánh giá

| Tập | Ngày theo UTC+8 | Mục đích |
| --- | --- | --- |
| Train | 25–30/11/2017 | Chọn cohort, tạo mapping và danh mục, học bằng BPR. |
| Validation | 01/12/2017 | Chọn epoch có NDCG@20 cao nhất. Bằng điểm giữ epoch sớm hơn. |
| Test | 02–03/12/2017 | Nạp checkpoint đã chọn và chấm từng ngày với trọng số cố định. |

Mỗi truy vấn có một người dùng và một ngày. Tập nhãn là các sản phẩm họ mua trong ngày. Danh mục xếp hạng gồm sản phẩm từng xuất hiện trong Train. Đích ngoài danh mục giữ nguyên trong mẫu số và điểm lý tưởng. ID người dùng ngoài mapping Train dùng độ phổ biến từ lịch sử quan sát được. Trong Test, chấm ngày `d` trước rồi mới cập nhật lịch sử cho ngày `d+1`.

## 4. Mã nguồn và đầu ra

- `cdtn/prepare.py`, `cdtn/verify_full.py`, `cdtn/data.py` xử lý dữ liệu, kiểm tra và tạo snapshot từ Parquet.
- `cdtn/model.py` giữ các thành phần hoạt động của M0. `cdtn/baselines.py` có ba mô hình đối chiếu.
- `cdtn/run.py`, `cdtn/ranking.py`, `cdtn/demo.py` huấn luyện, chấm và nạp checkpoint để gợi ý.
- `tools/chuyende.py` tạo CSV tổng hợp và chia sẻ cấu hình giữa notebook với CLI. `tests/` chứa kiểm thử dữ liệu, BPR, xếp hạng và checkpoint.
- `outputs/notebook/<chế độ>/prepared/` chứa manifest và ba tập Parquet. `models/` chứa `protocol.json`, `mapping.npz`, `best.pt`, điểm theo mô hình và theo truy vấn. Notebook 04 ghi `comparison.csv` và `demo.json`.

## 5. Kết quả kiểm tra bản chuyên đề

- Cả bốn notebook đã chạy tuần tự trong kernel Jupyter với dữ liệu tổng hợp. Đối chiếu CSV và Parquet có 0 sai khác. Bộ pytest đạt 6 bài và 4 subtest. Demo Top-10 chạy được cho cả hai ca trong và ngoài Train.
- Chạy lại từ CSV Taobao gốc bằng DuckDB và đúng biên 6/1/2. Mẫu 500 người có 31.409, 5.689 và 14.022 sự kiện. Huấn luyện CPU với một epoch, seed 13 và kích thước embedding 16. Cả bốn mô hình chấm cùng 65 truy vấn Validation và 185 truy vấn Test. Demo M0 nạp được checkpoint mới ở đầu ngày 01/12/2017.

| Mô hình | NDCG@20 Validation | NDCG@20 Test |
| --- | ---: | ---: |
| M0 | 0,005952 | 0,002703 |
| LightGCN | 0 | 0,003414 |
| TGN-style | 0 | 0 |
| MBGCN rút gọn | 0,009433 | 0 |

Bảng là kiểm tra vận hành với một seed trên mẫu 500 người. Bảng tham chiếu 5.000 người của đồ án nằm trong [đối chiếu baseline cũ](docs/TUAN_02_DOI_CHIEU.md).

Xem [CHECKLIST.md](CHECKLIST.md) và [kịch bản demo](KICH_BAN_DEMO.md). Mã được tách từ commit [`0394b64` của đồ án TAMB-DGNN](https://github.com/vile110196/-vile110196-doantonnghiep/tree/0394b64464deed270b4a231bf1a77478ef1ff566). Cần huấn luyện lại để tạo checkpoint cho bản chuyên đề, vì kiến trúc lưu tham số đã được thu gọn về M0.
